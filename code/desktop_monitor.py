import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import sys
import threading
import time
import xml.sax.saxutils as saxutils

from pynput import keyboard

CODE_ROOT = Path(__file__).resolve().parent
if str(CODE_ROOT) not in sys.path:
    sys.path.insert(0, str(CODE_ROOT))

from collectors.keyboard_logger import get_key_identifier, get_key_type, get_or_create_secret
from engine_adapter import keyboard_features, model
import pandas as pd
from src.authentication.decision import STATUS_REJECT, STATUS_VERIFY
from src.authentication.engine import AuthenticationEngine
from src.features.keystroke_features import calculate_key_timings, create_behavior_windows
from src.models.config import DATASET_PATH, MODEL_PATH
from src.models.train_model import train_and_save

DEFAULT_WINDOW_SECONDS = 10.0
DEFAULT_COOLDOWN_SECONDS = 15.0
APP_ID = "Adaptive Continuous Auth"


def send_windows_notification(title: str, message: str, is_critical: bool = False) -> None:
    """Display a non-blocking Windows desktop notification using Toast API with BalloonTip fallback."""
    safe_title = saxutils.escape(title)
    safe_message = saxutils.escape(message)
    icon_kind = "Error" if is_critical else "Warning"

    ps_script = f"""
$ErrorActionPreference = 'Stop'
try {{
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
    [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
    $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
    $xml.LoadXml("<toast><visual><binding template='ToastText02'><text id='1'>{safe_title}</text><text id='2'>{safe_message}</text></binding></visual></toast>")
    $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{APP_ID}').Show($toast)
}} catch {{
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    $notify = New-Object System.Windows.Forms.NotifyIcon
    $notify.Icon = [System.Drawing.SystemIcons]::{icon_kind}
    $notify.BalloonTipIcon = [System.Windows.Forms.ToolTipIcon]::{icon_kind}
    $notify.BalloonTipTitle = '{title.replace("'", "''")}'
    $notify.BalloonTipText = '{message.replace("'", "''")}'
    $notify.Visible = $true
    $notify.ShowBalloonTip(5000)
    Start-Sleep -Seconds 6
    $notify.Dispose()
}}
""".strip()

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.Popen(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )


def show_alert_dialog(title: str, message: str) -> None:
    """Open a lightweight topmost warning dialog in a separate process without blocking monitoring."""
    dialog_code = (
        "import sys, tkinter as tk; from tkinter import messagebox; "
        "root = tk.Tk(); root.withdraw(); root.attributes('-topmost', True); "
        "messagebox.showwarning(sys.argv[1], sys.argv[2], parent=root); root.destroy()"
    )
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.Popen(
        [sys.executable, "-c", dialog_code, title, message],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )


class DesktopAuthMonitor:
    """Background keystroke monitor that evaluates 10-second windows locally and alerts on mismatch."""

    def __init__(
        self,
        window_seconds: float = DEFAULT_WINDOW_SECONDS,
        cooldown_seconds: float = DEFAULT_COOLDOWN_SECONDS,
        enable_popup: bool = True,
        esc_stop: bool = False,
        notifier=send_windows_notification,
        alerter=show_alert_dialog,
        engine: AuthenticationEngine | None = None,
    ) -> None:
        self.window_seconds = window_seconds
        self.cooldown_seconds = cooldown_seconds
        self.enable_popup = enable_popup
        self.esc_stop = esc_stop
        self.notifier = notifier
        self.alerter = alerter

        self.secret = get_or_create_secret()
        self.engine = engine if engine is not None else AuthenticationEngine(model=model())

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._window_start = time.perf_counter()
        self._events: list[dict] = []
        self._last_alert_time = -float("inf")
        self._listener = None

    def start_listener(self) -> None:
        """Start the global keyboard listener if it is not already running."""
        if self._listener is not None:
            return
        self._window_start = time.perf_counter()
        self._listener = keyboard.Listener(on_press=self._on_press, on_release=self._on_release)
        self._listener.start()

    def stop_listener(self) -> None:
        """Stop the global keyboard listener cleanly."""
        if self._listener is None:
            return
        self._listener.stop()
        self._listener.join(timeout=2.0)
        self._listener = None

    def pending_press_count(self) -> int:
        """Return the number of key presses buffered in the current window."""
        with self._lock:
            return sum(1 for event in self._events if event["event"] == "press")

    def record_key_event(self, event_type: str, key, now: float | None = None) -> None:
        """Hash keystroke with HMAC-SHA256 and append timing event to the active window buffer."""
        timestamp = time.perf_counter() if now is None else now
        key_id = get_key_identifier(key, self.secret)
        key_type = get_key_type(key)

        with self._lock:
            elapsed_ms = min(9999.998, max(0.0, round((timestamp - self._window_start) * 1000.0, 3)))
            self._events.append(
                {
                    "elapsed_ms": elapsed_ms,
                    "event": event_type,
                    "key_id": key_id,
                    "key_type": key_type,
                }
            )

    def flush_window(self, now: float | None = None) -> list[dict]:
        """Atomically swap out the current window buffer and reset the window start timer."""
        timestamp = time.perf_counter() if now is None else now
        with self._lock:
            events = self._events
            self._events = []
            self._window_start = timestamp
        return events

    def evaluate_current_window(self, now: float | None = None) -> dict:
        """Extract features from the buffered window, run ML inference, and trigger alerts on mismatch."""
        timestamp = time.perf_counter() if now is None else now
        events = self.flush_window(now=timestamp)
        features = keyboard_features(events)
        result = self.engine.process_window(features)
        result["character_count"] = int(features.get("character_count") or 0)
        result["metrics"] = {
            name: features.get(name)
            for name in (
                "characters_per_second",
                "mean_hold_ms",
                "std_hold_ms",
                "mean_flight_ms",
                "pause_count",
                "character_count",
            )
        }

        if result["is_active"] and result["status"] in (STATUS_VERIFY, STATUS_REJECT):
            self._notify_mismatch(result, now=timestamp)

        return result

    def _notify_mismatch(self, result: dict, now: float) -> None:
        """Send desktop notification (and optional alert dialog on REJECT) respecting cooldown."""
        if (now - self._last_alert_time) < self.cooldown_seconds:
            return
        self._last_alert_time = now

        score = result["trust_score"]
        status = result["status"]
        if status == STATUS_REJECT:
            title = "Authentication Alert: Typing Mismatch"
            message = (
                f"Typing pattern does not match the authorized user (Trust Score: {score:.1f}%). "
                "Session lock recommended."
            )
            self.notifier(title, message, is_critical=True)
            if self.enable_popup:
                self.alerter(title, message)
        else:
            title = "Verification Notice: Unusual Typing Rhythm"
            message = (
                f"Slight deviation detected in typing pattern (Trust Score: {score:.1f}%). "
                "Please verify identity if unexpected."
            )
            self.notifier(title, message, is_critical=False)

    def _on_press(self, key):
        if self.esc_stop and key == keyboard.Key.esc:
            self._stop_event.set()
            return False
        self.record_key_event("press", key)

    def _on_release(self, key):
        if self.esc_stop and key == keyboard.Key.esc:
            return
        self.record_key_event("release", key)

    def run(self) -> None:
        """Start global keyboard monitoring and evaluate windows continuously until stopped."""
        print("=" * 60)
        print(" Adaptive Continuous Authentication - Local Desktop Monitor")
        print("=" * 60)
        print(f"Window size:   {self.window_seconds:.0f}s | Cooldown: {self.cooldown_seconds:.0f}s")
        print(f"Popup alerts:  {'Enabled' if self.enable_popup else 'Toast only'}")
        print("Privacy:       HMAC-SHA256 hashing active (no plaintext keys stored)")
        stop_hint = "Press Ctrl+C or ESC to stop." if self.esc_stop else "Press Ctrl+C in this window to stop."
        print(f"Status:        Running in background... {stop_hint}\n")

        listener = keyboard.Listener(on_press=self._on_press, on_release=self._on_release)
        listener.start()
        try:
            while not self._stop_event.wait(self.window_seconds):
                result = self.evaluate_current_window()
                stamp = datetime.now().strftime("%H:%M:%S")
                score_str = f"{result['trust_score']:5.1f}%" if result["trust_score"] is not None else "  N/A "
                print(
                    f"[{stamp}] chars={result['character_count']:3d} | "
                    f"trust={score_str} | status={result['status']:<8} | decision={result['decision']}"
                )
        except KeyboardInterrupt:
            print("\nStopping local desktop monitor...")
        finally:
            self._stop_event.set()
            listener.stop()
            listener.join(timeout=2.0)


class ProfileTrainer:
    """Collects user keystroke windows during enrollment and trains the local Isolation Forest model."""

    def __init__(self, window_ms: int = 10000) -> None:
        self.window_ms = window_ms
        self.secret = get_or_create_secret()
        self._lock = threading.Lock()
        self._start_time = time.perf_counter()
        self._events: list[dict] = []
        self._listener = None

    def start(self) -> None:
        """Reset buffers and start capturing keystrokes for enrollment."""
        with self._lock:
            self._events = []
            self._start_time = time.perf_counter()
        if self._listener is None:
            self._listener = keyboard.Listener(
                on_press=lambda key: self.record_key_event("press", key),
                on_release=lambda key: self.record_key_event("release", key),
            )
            self._listener.start()

    def stop(self) -> None:
        """Stop capturing enrollment keystrokes."""
        if self._listener is None:
            return
        self._listener.stop()
        self._listener.join(timeout=2.0)
        self._listener = None

    def record_key_event(self, event_type: str, key, now: float | None = None) -> None:
        """Hash keystroke with HMAC-SHA256 and record elapsed time since enrollment start."""
        timestamp = time.perf_counter() if now is None else now
        key_id = get_key_identifier(key, self.secret)
        key_type = get_key_type(key)
        with self._lock:
            elapsed_ms = max(0.0, round((timestamp - self._start_time) * 1000.0, 3))
            self._events.append(
                {
                    "elapsed_ms": elapsed_ms,
                    "event": event_type,
                    "key_id": key_id,
                    "key_type": key_type,
                }
            )

    def build_windows(self) -> pd.DataFrame:
        """Convert captured enrollment keystrokes into 10-second behavioral windows."""
        with self._lock:
            snapshot = list(self._events)

        if not snapshot:
            return pd.DataFrame()

        frame = pd.DataFrame(snapshot).sort_values("elapsed_ms", kind="stable").reset_index(drop=True)
        holds, flights = calculate_key_timings(frame)
        if holds.empty:
            holds = pd.DataFrame(columns=["press_time", "hold_time_ms"])
        if flights.empty:
            flights = pd.DataFrame(columns=["press_time", "flight_time_ms"])

        return create_behavior_windows(frame, holds, flights, window_size_ms=self.window_ms)

    def stats(self) -> dict[str, int | float]:
        """Return live enrollment progress metrics (elapsed seconds, character presses, active windows)."""
        with self._lock:
            char_presses = sum(
                1 for e in self._events if e["event"] == "press" and e["key_type"] == "character"
            )
            elapsed_s = max(0.0, time.perf_counter() - self._start_time)

        windows = self.build_windows()
        active_count = int(windows["is_active"].sum()) if not windows.empty else 0
        return {
            "elapsed_seconds": elapsed_s,
            "character_count": char_presses,
            "active_windows": active_count,
        }

    def train_and_save_profile(
        self,
        dataset_path: Path | str | None = None,
        model_path: Path | str | None = None,
        min_active_windows: int = 2,
    ) -> int:
        """Save collected windows, fit the Isolation Forest pipeline, and refresh cached model."""
        windows = self.build_windows()
        active_count = int(windows["is_active"].sum()) if not windows.empty else 0
        if active_count < min_active_windows:
            raise ValueError(
                f"Need at least {min_active_windows} active 10-second windows to train (currently {active_count})."
            )

        target_dataset = (
            Path(dataset_path)
            if dataset_path is not None
            else CODE_ROOT / "data/processed/desktop_profile_windows.csv"
        )
        target_model = Path(model_path) if model_path is not None else CODE_ROOT / MODEL_PATH
        target_dataset.parent.mkdir(parents=True, exist_ok=True)
        windows.to_csv(target_dataset, index=False)

        train_and_save(target_dataset, target_model)
        model.cache_clear()
        return active_count


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run local background keystroke authentication with desktop mismatch notifications."
    )
    parser.add_argument(
        "--window-seconds",
        type=float,
        default=DEFAULT_WINDOW_SECONDS,
        help="Evaluation window duration in seconds (default: 10).",
    )
    parser.add_argument(
        "--cooldown",
        type=float,
        default=DEFAULT_COOLDOWN_SECONDS,
        help="Minimum seconds between mismatch notifications (default: 15).",
    )
    parser.add_argument(
        "--no-popup",
        action="store_true",
        help="Only show Windows toast notifications (disable modal popup on REJECT).",
    )
    parser.add_argument(
        "--esc-stop",
        action="store_true",
        help="Allow pressing ESC anywhere to stop the monitor.",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    monitor = DesktopAuthMonitor(
        window_seconds=args.window_seconds,
        cooldown_seconds=args.cooldown,
        enable_popup=not args.no_popup,
        esc_stop=args.esc_stop,
    )
    monitor.run()


if __name__ == "__main__":
    main()
