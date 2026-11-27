from datetime import datetime
import math
from pathlib import Path
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox
import traceback

CODE_ROOT = Path(__file__).resolve().parent
if str(CODE_ROOT) not in sys.path:
    sys.path.insert(0, str(CODE_ROOT))

from src.authentication.decision import STATUS_REJECT, STATUS_TRUSTED, STATUS_VERIFY
from src.models.config import MODEL_PATH

_backend_lock = threading.Lock()
_backend_module = None


def load_backend():
    """Import heavy ML/pandas modules lazily so the desktop window opens instantaneously."""
    global _backend_module
    with _backend_lock:
        if _backend_module is None:
            import desktop_monitor as dm
            _backend_module = dm
    return _backend_module

BG_ROOT = "#0f172a"
BG_CARD = "#1e293b"
BG_SUBCARD = "#0f172a"
BORDER = "#334155"
TEXT_PRIMARY = "#f8fafc"
TEXT_MUTED = "#94a3b8"
ACCENT_BLUE = "#3b82f6"
ACCENT_GREEN = "#10b981"

STATUS_COLORS = {
    STATUS_TRUSTED: "#10b981",
    STATUS_VERIFY: "#f59e0b",
    STATUS_REJECT: "#ef4444",
    "INACTIVE": "#64748b",
    "PAUSED": "#64748b",
}

MIN_TRAINING_WINDOWS = 2
RECOMMENDED_TRAINING_WINDOWS = 4


def format_metric(value, suffix: str = "", precision: int = 1) -> str:
    """Format numeric behavioral metrics safely, returning '--' when unavailable."""
    if value is None:
        return "--"
    try:
        num = float(value)
    except (TypeError, ValueError):
        return "--"
    if not math.isfinite(num):
        return "--"
    if precision == 0:
        return f"{int(round(num))}{suffix}"
    return f"{num:.{precision}f}{suffix}"


class DesktopAuthApp:
    """Native Windows desktop interface with mode selection, profile training, and live verification."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Adaptive Continuous Auth - Local Monitor")
        self.root.geometry("700x600")
        self.root.minsize(640, 540)
        self.root.configure(bg=BG_ROOT)

        self.container = tk.Frame(self.root, bg=BG_ROOT)
        self.container.pack(fill="both", expand=True)

        self.monitor = None
        self.trainer = None
        self.running = False
        self.next_eval_at = 0.0
        self.result_queue: queue.Queue[dict] = queue.Queue()
        self.worker_stop = threading.Event()
        self.worker: threading.Thread | None = None
        self.popup_var = tk.BooleanVar(value=True)
        self._poll_job: str | None = None

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_welcome_screen()
        self.root.after(50, lambda: threading.Thread(target=load_backend, daemon=True).start())

    def _clear_screen(self) -> None:
        if self._poll_job is not None:
            self.root.after_cancel(self._poll_job)
            self._poll_job = None

        self._stop_active_sessions()
        for child in self.container.winfo_children():
            child.destroy()

    def _stop_active_sessions(self) -> None:
        self.running = False
        self.worker_stop.set()
        if self.worker is not None and self.worker.is_alive():
            self.worker.join(timeout=1.0)
        self.worker = None

        if self.monitor is not None:
            self.monitor.stop_listener()
            self.monitor = None

        if self.trainer is not None:
            self.trainer.stop()
            self.trainer = None

    # ------------------------------------------------------------------
    # Screen 1: Mode Selection (Train Profile vs. Start Verifying)
    # ------------------------------------------------------------------
    def show_welcome_screen(self) -> None:
        self._clear_screen()

        wrapper = tk.Frame(self.container, bg=BG_ROOT, padx=32, pady=28)
        wrapper.pack(fill="both", expand=True)

        tk.Label(
            wrapper,
            text="Adaptive Continuous Authentication",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_ROOT,
        ).pack(anchor="w")
        tk.Label(
            wrapper,
            text="Choose whether to enroll your personal typing rhythm or start live verification.",
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_ROOT,
        ).pack(anchor="w", pady=(4, 24))

        # Option 1 Card: Train Profile
        train_card = tk.Frame(
            wrapper,
            bg=BG_CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=22,
            pady=20,
        )
        train_card.pack(fill="x", pady=(0, 16))

        tk.Label(
            train_card,
            text="1. Train App to Learn Your Typing",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w")
        tk.Label(
            train_card,
            text=(
                "Record a short 30-40 second typing sample so the Isolation Forest model learns "
                "your unique hold times, flight latency, and typing cadence."
            ),
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_CARD,
            wraplength=580,
            justify="left",
        ).pack(anchor="w", pady=(6, 14))
        tk.Button(
            train_card,
            text="Train My Typing Profile",
            command=self.show_training_screen,
            font=("Segoe UI", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg=ACCENT_BLUE,
            activebackground="#2563eb",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
        ).pack(anchor="w")

        # Option 2 Card: Start Verifying / Operating
        verify_card = tk.Frame(
            wrapper,
            bg=BG_CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=22,
            pady=20,
        )
        verify_card.pack(fill="x")

        model_exists = (CODE_ROOT / MODEL_PATH).is_file()
        model_note = (
            "Saved model ready — runs in background and pops up an alert if typing does not match."
            if model_exists
            else "No trained model found yet. Please run 'Train My Typing Profile' first."
        )

        tk.Label(
            verify_card,
            text="2. Start Verifying / Operating",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w")
        tk.Label(
            verify_card,
            text=model_note,
            font=("Segoe UI", 10),
            fg=TEXT_MUTED if model_exists else "#f59e0b",
            bg=BG_CARD,
            wraplength=580,
            justify="left",
        ).pack(anchor="w", pady=(6, 14))
        tk.Button(
            verify_card,
            text="Start Verifying",
            command=self.show_monitor_screen,
            state="normal" if model_exists else "disabled",
            font=("Segoe UI", 10, "bold"),
            fg="#0f172a" if model_exists else TEXT_MUTED,
            bg=ACCENT_GREEN if model_exists else "#334155",
            activebackground="#059669",
            activeforeground="#0f172a",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2" if model_exists else "arrow",
        ).pack(anchor="w")

        tk.Label(
            wrapper,
            text="Privacy: Key labels are hashed locally with HMAC-SHA256. No typed text is ever stored.",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_ROOT,
        ).pack(side="bottom", anchor="w")

    # ------------------------------------------------------------------
    # Screen 2: Profile Enrollment / Training
    # ------------------------------------------------------------------
    def show_training_screen(self) -> None:
        self._clear_screen()
        dm = load_backend()

        self.trainer = dm.ProfileTrainer(window_ms=int(dm.DEFAULT_WINDOW_SECONDS * 1000))
        self.trainer.start()

        wrapper = tk.Frame(self.container, bg=BG_ROOT, padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        header = tk.Frame(wrapper, bg=BG_ROOT)
        header.pack(fill="x", pady=(0, 12))
        tk.Label(
            header,
            text="Train Your Typing Profile",
            font=("Segoe UI", 16, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_ROOT,
        ).pack(side="left")
        tk.Button(
            header,
            text="Back",
            command=self.show_welcome_screen,
            font=("Segoe UI", 10),
            fg=TEXT_PRIMARY,
            bg="#334155",
            activebackground="#475569",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
        ).pack(side="right")

        info_card = tk.Frame(
            wrapper,
            bg=BG_CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=20,
            pady=18,
        )
        info_card.pack(fill="x", pady=(0, 14))
        tk.Label(
            info_card,
            text="BACKGROUND RECORDING ACTIVE",
            font=("Segoe UI", 9, "bold"),
            fg=ACCENT_GREEN,
            bg=BG_CARD,
        ).pack(anchor="w")
        tk.Label(
            info_card,
            text="Work normally anywhere on your laptop",
            font=("Segoe UI", 14, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(4, 6))
        tk.Label(
            info_card,
            text=(
                "Use your PC as usual — type in Chrome, Word, VS Code, or any app. "
                "You can minimize this window while working. When you're finished, come back and click 'Done Training'."
            ),
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_CARD,
            wraplength=600,
            justify="left",
        ).pack(anchor="w")

        # Live Training Stats Grid
        stats_row = tk.Frame(wrapper, bg=BG_ROOT, pady=4)
        stats_row.pack(fill="x", pady=(0, 14))
        self.train_stat_labels: dict[str, tk.Label] = {}
        for idx, (key, caption, initial) in enumerate(
            [
                ("elapsed", "Elapsed Time", "0s"),
                ("keys", "Keys Recorded", "0"),
                ("windows", "Active 10s Windows", f"0 / {RECOMMENDED_TRAINING_WINDOWS}"),
            ]
        ):
            card = tk.Frame(
                stats_row,
                bg=BG_CARD,
                highlightbackground=BORDER,
                highlightthickness=1,
                padx=14,
                pady=12,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))
            stats_row.grid_columnconfigure(idx, weight=1)
            tk.Label(card, text=caption, font=("Segoe UI", 9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
            lbl = tk.Label(card, text=initial, font=("Segoe UI", 16, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD)
            lbl.pack(anchor="w", pady=(4, 0))
            self.train_stat_labels[key] = lbl

        self.train_progress_label = tk.Label(
            wrapper,
            text=f"Keep working normally — need at least {MIN_TRAINING_WINDOWS} active 10-second windows.",
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_ROOT,
        )
        self.train_progress_label.pack(anchor="w", pady=(0, 16))

        btn_row = tk.Frame(wrapper, bg=BG_ROOT)
        btn_row.pack(fill="x", side="bottom")

        tk.Button(
            btn_row,
            text="Minimize Window",
            command=self.root.iconify,
            font=("Segoe UI", 10),
            fg=TEXT_PRIMARY,
            bg="#334155",
            activebackground="#475569",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
        ).pack(side="left")

        self.finish_train_btn = tk.Button(
            btn_row,
            text=f"Done Training (Need {MIN_TRAINING_WINDOWS}+ Windows)",
            command=self._complete_training,
            state="disabled",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT_MUTED,
            bg="#334155",
            activebackground="#059669",
            activeforeground="#0f172a",
            relief="flat",
            padx=18,
            pady=8,
            cursor="arrow",
        )
        self.finish_train_btn.pack(side="right")

        self._poll_training()

    def _poll_training(self) -> None:
        if self.trainer is None:
            return

        stats = self.trainer.stats()
        active = int(stats["active_windows"])
        chars = int(stats["character_count"])
        elapsed = int(stats["elapsed_seconds"])

        self.train_stat_labels["elapsed"].configure(text=f"{elapsed}s")
        self.train_stat_labels["keys"].configure(text=str(chars))
        self.train_stat_labels["windows"].configure(text=f"{active} / {RECOMMENDED_TRAINING_WINDOWS}")

        if active >= RECOMMENDED_TRAINING_WINDOWS:
            self.train_progress_label.configure(
                text="Great sample collected! Click 'Done Training' whenever you are ready.",
                fg=ACCENT_GREEN,
            )
        elif active >= MIN_TRAINING_WINDOWS:
            self.train_progress_label.configure(
                text=f"Ready to train! Working a bit longer ({RECOMMENDED_TRAINING_WINDOWS}+ windows) improves accuracy.",
                fg=TEXT_PRIMARY,
            )
        else:
            remaining = MIN_TRAINING_WINDOWS - active
            self.train_progress_label.configure(
                text=f"Keep working normally — need {remaining} more active 10-second window{'s' if remaining > 1 else ''}.",
                fg=TEXT_MUTED,
            )

        if active >= MIN_TRAINING_WINDOWS:
            self.finish_train_btn.configure(
                text=f"Done Training ({active} windows)",
                state="normal",
                bg=ACCENT_GREEN,
                fg="#0f172a",
                cursor="hand2",
            )
        else:
            remaining = MIN_TRAINING_WINDOWS - active
            self.finish_train_btn.configure(
                text=f"Done Training (Need {remaining} more)",
                state="disabled",
                bg="#334155",
                fg=TEXT_MUTED,
                cursor="arrow",
            )

        self._poll_job = self.root.after(400, self._poll_training)

    def _complete_training(self) -> None:
        if self.trainer is None:
            return

        try:
            self.trainer.stop()
            trained_windows = self.trainer.train_and_save_profile(min_active_windows=MIN_TRAINING_WINDOWS)
        except Exception as err:
            messagebox.showerror("Training Failed", str(err), parent=self.root)
            self.trainer.start()
            return

        messagebox.showinfo(
            "Profile Trained",
            f"Your typing model was trained on {trained_windows} active 10-second windows.\n\n"
            "Starting continuous verification now.",
            parent=self.root,
        )
        self.show_monitor_screen()

    # ------------------------------------------------------------------
    # Screen 3: Live Verification / Operating Dashboard
    # ------------------------------------------------------------------
    def show_monitor_screen(self) -> None:
        self._clear_screen()
        dm = load_backend()

        self.monitor = dm.DesktopAuthMonitor(
            window_seconds=dm.DEFAULT_WINDOW_SECONDS,
            cooldown_seconds=dm.DEFAULT_COOLDOWN_SECONDS,
            enable_popup=bool(self.popup_var.get()),
        )
        self.running = True
        self.next_eval_at = time.perf_counter() + self.monitor.window_seconds
        self.result_queue = queue.Queue()
        self.worker_stop = threading.Event()

        self._build_monitor_ui()
        self.monitor.start_listener()

        self.worker = threading.Thread(target=self._evaluation_loop, daemon=True)
        self.worker.start()
        self._poll_job = self.root.after(200, self._poll_ui)

    def _build_monitor_ui(self) -> None:
        header = tk.Frame(self.container, bg=BG_ROOT, padx=20, pady=14)
        header.pack(fill="x")

        title_col = tk.Frame(header, bg=BG_ROOT)
        title_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_col,
            text="Adaptive Continuous Authentication",
            font=("Segoe UI", 16, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_ROOT,
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text="Local Background Keystroke Biometrics  •  HMAC-SHA256 Privacy Active",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_ROOT,
        ).pack(anchor="w", pady=(2, 0))

        btn_row = tk.Frame(header, bg=BG_ROOT)
        btn_row.pack(side="right")

        tk.Button(
            btn_row,
            text="Home / Retrain",
            command=self.show_welcome_screen,
            font=("Segoe UI", 10),
            fg=TEXT_PRIMARY,
            bg="#334155",
            activebackground="#475569",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        self.toggle_btn = tk.Button(
            btn_row,
            text="Pause",
            command=self.toggle_monitoring,
            font=("Segoe UI", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg="#334155",
            activebackground="#475569",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        )
        self.toggle_btn.pack(side="left")

        # Trust Score Card
        trust_card = tk.Frame(
            self.container,
            bg=BG_CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        trust_card.pack(fill="x", padx=20)

        top_row = tk.Frame(trust_card, bg=BG_CARD)
        top_row.pack(fill="x")

        score_col = tk.Frame(top_row, bg=BG_CARD)
        score_col.pack(side="left")
        tk.Label(
            score_col,
            text="CURRENT TRUST SCORE",
            font=("Segoe UI", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w")
        self.score_label = tk.Label(
            score_col,
            text="100.0%",
            font=("Segoe UI", 32, "bold"),
            fg=STATUS_COLORS[STATUS_TRUSTED],
            bg=BG_CARD,
        )
        self.score_label.pack(anchor="w")

        badge_col = tk.Frame(top_row, bg=BG_CARD)
        badge_col.pack(side="right", anchor="ne")
        self.status_badge = tk.Label(
            badge_col,
            text="TRUSTED",
            font=("Segoe UI", 10, "bold"),
            fg="#0f172a",
            bg=STATUS_COLORS[STATUS_TRUSTED],
            padx=12,
            pady=4,
        )
        self.status_badge.pack(anchor="e")
        self.decision_label = tk.Label(
            badge_col,
            text="Decision: ALLOW",
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        )
        self.decision_label.pack(anchor="e", pady=(6, 0))

        self.bar_canvas = tk.Canvas(trust_card, height=10, bg=BG_SUBCARD, highlightthickness=0)
        self.bar_canvas.pack(fill="x", pady=(12, 8))
        self.bar_fill = self.bar_canvas.create_rectangle(0, 0, 0, 10, fill=STATUS_COLORS[STATUS_TRUSTED], width=0)
        self._last_score = 100.0
        self._last_color = STATUS_COLORS[STATUS_TRUSTED]
        self.bar_canvas.bind("<Configure>", lambda _e: self._draw_trust_bar(self._last_score, self._last_color))

        meta_row = tk.Frame(trust_card, bg=BG_CARD)
        meta_row.pack(fill="x")
        self.live_hint = tk.Label(
            meta_row,
            text="Monitoring active • Next check in 10s • 0 keys buffered",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        )
        self.live_hint.pack(side="left")

        tk.Checkbutton(
            meta_row,
            text="Popup alert on mismatch",
            variable=self.popup_var,
            command=self._toggle_popup,
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_CARD,
            selectcolor=BG_SUBCARD,
            activebackground=BG_CARD,
            activeforeground=TEXT_PRIMARY,
        ).pack(side="right")

        # Behavioral Metrics Grid
        metrics_row = tk.Frame(self.container, bg=BG_ROOT, pady=14)
        metrics_row.pack(fill="x", padx=20)

        self.metric_labels: dict[str, tk.Label] = {}
        metric_specs = [
            ("characters_per_second", "Typing Speed", "-- cps"),
            ("mean_hold_ms", "Mean Hold", "-- ms"),
            ("mean_flight_ms", "Mean Flight", "-- ms"),
            ("pause_count", "Pauses", "--"),
            ("character_count", "Window Chars", "0"),
        ]
        for idx, (key, caption, initial) in enumerate(metric_specs):
            card = tk.Frame(
                metrics_row,
                bg=BG_CARD,
                highlightbackground=BORDER,
                highlightthickness=1,
                padx=10,
                pady=10,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            metrics_row.grid_columnconfigure(idx, weight=1)

            tk.Label(card, text=caption, font=("Segoe UI", 8), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
            val_lbl = tk.Label(card, text=initial, font=("Segoe UI", 12, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD)
            val_lbl.pack(anchor="w", pady=(4, 0))
            self.metric_labels[key] = val_lbl

        # Activity Log Card
        log_card = tk.Frame(
            self.container,
            bg=BG_CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        log_card.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        log_header = tk.Frame(log_card, bg=BG_CARD)
        log_header.pack(fill="x", pady=(0, 8))
        tk.Label(
            log_header,
            text="EVALUATION HISTORY",
            font=("Segoe UI", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(side="left")
        tk.Button(
            log_header,
            text="Clear",
            command=self._clear_log,
            font=("Segoe UI", 8),
            fg=TEXT_MUTED,
            bg=BG_SUBCARD,
            activebackground="#334155",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
        ).pack(side="right")

        self.log_list = tk.Listbox(
            log_card,
            bg=BG_SUBCARD,
            fg=TEXT_PRIMARY,
            font=("Consolas", 9),
            borderwidth=0,
            highlightthickness=0,
            selectbackground="#334155",
        )
        self.log_list.pack(fill="both", expand=True)
        self._append_log("Verification active. Type in any app; evaluating every 10 seconds.")

    def _draw_trust_bar(self, score: float, color: str) -> None:
        width = max(1, self.bar_canvas.winfo_width())
        fill_width = max(0, min(width, int(width * (score / 100.0))))
        self.bar_canvas.coords(self.bar_fill, 0, 0, fill_width, 10)
        self.bar_canvas.itemconfig(self.bar_fill, fill=color)

    def _toggle_popup(self) -> None:
        if self.monitor is not None:
            self.monitor.enable_popup = bool(self.popup_var.get())

    def toggle_monitoring(self) -> None:
        if self.monitor is None:
            return
        if self.running:
            self.running = False
            self.monitor.stop_listener()
            self.monitor.flush_window()
            self.toggle_btn.configure(text="Resume", bg=ACCENT_GREEN, fg="#0f172a")
            self.status_badge.configure(text="PAUSED", bg=STATUS_COLORS["PAUSED"])
            self.live_hint.configure(text="Monitoring paused • Keystroke capture stopped")
            self._append_log("Monitoring paused by user.")
        else:
            self.running = True
            self.monitor.start_listener()
            self.next_eval_at = time.perf_counter() + self.monitor.window_seconds
            self.toggle_btn.configure(text="Pause", bg="#334155", fg=TEXT_PRIMARY)
            self._append_log("Monitoring resumed.")

    def _clear_log(self) -> None:
        self.log_list.delete(0, tk.END)

    def _append_log(self, line: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self.log_list.insert(0, f"[{stamp}] {line}")
        if self.log_list.size() > 60:
            self.log_list.delete(60, tk.END)

    def _evaluation_loop(self) -> None:
        while not self.worker_stop.is_set():
            if not self.running or self.monitor is None:
                time.sleep(0.25)
                continue

            now = time.perf_counter()
            if now >= self.next_eval_at:
                self.next_eval_at = now + self.monitor.window_seconds
                result = self.monitor.evaluate_current_window(now=now)
                self.result_queue.put(result)
            else:
                time.sleep(0.2)

    def _poll_ui(self) -> None:
        if self.monitor is None:
            return

        while not self.result_queue.empty():
            self._apply_result(self.result_queue.get_nowait())

        if self.running:
            remaining = max(0, int(math.ceil(self.next_eval_at - time.perf_counter())))
            buffered = self.monitor.pending_press_count()
            self.live_hint.configure(
                text=f"Monitoring active • Next check in {remaining}s • {buffered} keys buffered"
            )

        self._poll_job = self.root.after(200, self._poll_ui)

    def _apply_result(self, result: dict) -> None:
        score = result.get("trust_score")
        status = result.get("status", "INACTIVE")
        decision = result.get("decision", "HOLD")
        active = bool(result.get("is_active"))
        color = STATUS_COLORS.get(status if active else "INACTIVE", "#64748b")

        if score is not None:
            self._last_score = float(score)
            self.score_label.configure(text=f"{score:.1f}%", fg=color)
        else:
            self._last_score = 0.0
            self.score_label.configure(text="--.-%", fg=color)

        self._last_color = color
        badge_text = status if active else f"IDLE ({status})"
        self.status_badge.configure(text=badge_text, bg=color)
        self.decision_label.configure(text=f"Decision: {decision}")
        self._draw_trust_bar(self._last_score, color)

        metrics = result.get("metrics") or {}
        self.metric_labels["characters_per_second"].configure(
            text=format_metric(metrics.get("characters_per_second"), " cps", 2)
        )
        self.metric_labels["mean_hold_ms"].configure(
            text=format_metric(metrics.get("mean_hold_ms"), " ms", 1)
        )
        self.metric_labels["mean_flight_ms"].configure(
            text=format_metric(metrics.get("mean_flight_ms"), " ms", 1)
        )
        self.metric_labels["pause_count"].configure(
            text=format_metric(metrics.get("pause_count"), "", 0)
        )
        self.metric_labels["character_count"].configure(
            text=str(result.get("character_count", 0))
        )

        score_str = f"{score:5.1f}%" if score is not None else "  N/A "
        state_str = status if active else "INACTIVE"
        self._append_log(
            f"chars={result.get('character_count', 0):3d} | trust={score_str} | {state_str:<8} | {decision}"
        )

    def on_close(self) -> None:
        if self._poll_job is not None:
            self.root.after_cancel(self._poll_job)
            self._poll_job = None
        self._stop_active_sessions()
        self.root.destroy()


def main() -> None:
    try:
        root = tk.Tk()
        DesktopAuthApp(root)
        root.mainloop()
    except Exception as err:
        log_path = CODE_ROOT / "desktop_app_error.log"
        log_path.write_text(traceback.format_exc(), encoding="utf-8")
        try:
            err_root = tk.Tk()
            err_root.withdraw()
            messagebox.showerror("Adaptive Continuous Auth Error", f"Failed to start:\n{err}\n\nDetails saved to {log_path}")
            err_root.destroy()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    main()
