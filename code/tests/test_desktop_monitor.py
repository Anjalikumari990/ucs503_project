import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import desktop_monitor
from src.authentication.decision import (
    DECISION_ALLOW,
    DECISION_LOCK_SESSION,
    DECISION_PROMPT_REAUTH,
    STATUS_REJECT,
    STATUS_TRUSTED,
    STATUS_VERIFY,
)


class FakeEngine:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def process_window(self, features):
        self.calls.append(features)
        return self.responses.pop(0)


class DesktopMonitorTests(unittest.TestCase):
    def _build_monitor(self, responses, cooldown_seconds=15.0, enable_popup=True):
        notifier = MagicMock()
        alerter = MagicMock()
        engine = FakeEngine(responses)

        with tempfile.TemporaryDirectory() as temp_dir:
            secret_file = Path(temp_dir) / "key_hash_secret.bin"
            with (
                patch("collectors.keyboard_logger.DATA_DIR", Path(temp_dir)),
                patch("collectors.keyboard_logger.SECRET_FILE", str(secret_file)),
            ):
                monitor = desktop_monitor.DesktopAuthMonitor(
                    cooldown_seconds=cooldown_seconds,
                    enable_popup=enable_popup,
                    notifier=notifier,
                    alerter=alerter,
                    engine=engine,
                )
        return monitor, notifier, alerter, engine

    def test_idle_window_does_not_notify(self):
        monitor, notifier, alerter, _ = self._build_monitor(
            [
                {
                    "is_active": False,
                    "trust_score": 100.0,
                    "status": STATUS_TRUSTED,
                    "decision": DECISION_ALLOW,
                }
            ]
        )
        result = monitor.evaluate_current_window(now=10.0)
        self.assertFalse(result["is_active"])
        notifier.assert_not_called()
        alerter.assert_not_called()

    def test_trusted_window_does_not_notify(self):
        monitor, notifier, alerter, _ = self._build_monitor(
            [
                {
                    "is_active": True,
                    "trust_score": 88.5,
                    "status": STATUS_TRUSTED,
                    "decision": DECISION_ALLOW,
                }
            ]
        )
        from pynput import keyboard

        base = monitor._window_start
        key = keyboard.KeyCode.from_char("a")
        for i in range(6):
            monitor.record_key_event("press", key, now=base + i * 0.2)
            monitor.record_key_event("release", key, now=base + i * 0.2 + 0.08)

        result = monitor.evaluate_current_window(now=base + 10.0)
        self.assertEqual(result["status"], STATUS_TRUSTED)
        self.assertEqual(result["character_count"], 6)
        notifier.assert_not_called()
        alerter.assert_not_called()

    def test_verify_triggers_toast_without_popup(self):
        monitor, notifier, alerter, _ = self._build_monitor(
            [
                {
                    "is_active": True,
                    "trust_score": 55.0,
                    "status": STATUS_VERIFY,
                    "decision": DECISION_PROMPT_REAUTH,
                }
            ]
        )
        monitor.record_key_event("press", "a", now=1.0)
        monitor.evaluate_current_window(now=10.0)

        notifier.assert_called_once()
        self.assertFalse(notifier.call_args.kwargs["is_critical"])
        alerter.assert_not_called()

    def test_reject_triggers_critical_toast_and_popup_with_cooldown(self):
        reject_payload = {
            "is_active": True,
            "trust_score": 18.0,
            "status": STATUS_REJECT,
            "decision": DECISION_LOCK_SESSION,
        }
        monitor, notifier, alerter, _ = self._build_monitor(
            [dict(reject_payload), dict(reject_payload), dict(reject_payload)],
            cooldown_seconds=15.0,
            enable_popup=True,
        )

        # First mismatch at t=10s should notify and pop up
        monitor.evaluate_current_window(now=10.0)
        self.assertEqual(notifier.call_count, 1)
        self.assertTrue(notifier.call_args.kwargs["is_critical"])
        self.assertEqual(alerter.call_count, 1)

        # Second mismatch at t=20s (within 15s cooldown) should be suppressed
        monitor.evaluate_current_window(now=20.0)
        self.assertEqual(notifier.call_count, 1)
        self.assertEqual(alerter.call_count, 1)

        # Third mismatch at t=26s (after cooldown) should fire again
        monitor.evaluate_current_window(now=26.0)
        self.assertEqual(notifier.call_count, 2)
        self.assertEqual(alerter.call_count, 2)

    def test_profile_trainer_builds_active_windows_and_trains_model(self):
        from pynput import keyboard

        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            secret_file = data_dir / "key_hash_secret.bin"
            dataset_path = data_dir / "processed.csv"
            model_path = data_dir / "model.pkl"

            with (
                patch("collectors.keyboard_logger.DATA_DIR", data_dir),
                patch("collectors.keyboard_logger.SECRET_FILE", str(secret_file)),
            ):
                trainer = desktop_monitor.ProfileTrainer(window_ms=10000)
                base = trainer._start_time
                key = keyboard.KeyCode.from_char("a")

                # Simulate 2 active 10-second windows (6 chars each)
                for win_offset in (0.5, 10.5):
                    for i in range(6):
                        trainer.record_key_event("press", key, now=base + win_offset + i * 0.3)
                        trainer.record_key_event("release", key, now=base + win_offset + i * 0.3 + 0.08)

                trained_count = trainer.train_and_save_profile(
                    dataset_path=dataset_path,
                    model_path=model_path,
                    min_active_windows=2,
                )

            self.assertEqual(trained_count, 2)
            self.assertTrue(dataset_path.is_file())
            self.assertTrue(model_path.is_file())


if __name__ == "__main__":
    unittest.main()
