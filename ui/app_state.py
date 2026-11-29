"""State shared by the screens, and the snapshot the progress rail is computed from."""

from __future__ import annotations

import time

from PySide6.QtCore import QObject, Signal

from ui import settings as S


class AppState(QObject):
    changed = Signal()             # anything that can change a step state
    settings_changed = Signal()    # start mode, keys, model, ceiling, folders
    prompts_changed = Signal()     # prompt set switched or saved
    navigate = Signal(str)         # ask the window to show a screen
    export_done = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.run = None                     # RunController (ui/run_engine.py), set by the window
        self.prompts_unsaved = False
        self.prompts_complete = True
        self.prompts_missing = []
        self.results_shown = False          # kept for compatibility; the tick uses results_mark
        self.results_source = ""
        self.results_mark = None            # signature of the source whose results were last shown
        self.study2_state = {"state": "not started", "pct": None}
        self.latest_run_complete = False
        self.settings_changed.connect(self.changed.emit)
        self.prompts_changed.connect(self.changed.emit)
        self.export_done.connect(self.changed.emit)

    # Key test results are kept for the session and in the settings store (state words only, never keys).
    def key_state(self) -> str:
        provider = S.current_model()["provider"]
        if not S.api_key(provider):
            return "not set"
        status = S.get_json(S.KEY_STATUS, {}) or {}
        word = status.get(provider)
        return {"works": "works", "rejected": "rejected"}.get(word, "untested")

    @staticmethod
    def source_signature(source: dict):
        """What a results source is now: its folder, its models and the latest change of its files."""
        from ui.data.runs import results_last_change
        return (source.get("key"), str(source.get("root")), tuple(source.get("models") or ()),
                results_last_change([source.get("root")]) if source.get("models") else None)

    def mark_results_shown(self, source: dict):
        if source.get("models"):
            self.results_mark = (source, self.source_signature(source))
            self.results_shown = True

    def results_done(self) -> bool:
        """D2: true while the results last shown are still the same data on disk."""
        if not self.results_mark:
            return False
        source, sig = self.results_mark
        return self.source_signature(source) == sig

    def mark_exported(self):
        S.set(S.LAST_EXPORT, str(time.time()))
        self.export_done.emit()

    def snapshot(self, results_last_change: float = 0.0) -> dict:
        from ui.data.money import price_for
        model = S.current_model()
        run = self.run
        status = run.status() if run is not None else {}
        try:
            last_export = float(S.get(S.LAST_EXPORT, "0") or 0)
        except ValueError:
            last_export = 0.0
        return {
            "start_mode": str(S.get(S.START_MODE) or ""),
            "key_state": self.key_state(),
            "ceiling_set": S.ceiling() is not None,
            "price_known": price_for(model["provider"], model["model"], S.get_json(S.OPENROUTER_PRICING)) is not None,
            "prompts_complete": self.prompts_complete,
            "prompts_unsaved": self.prompts_unsaved,
            "run_active": status.get("state") == "running",
            "run_paused": status.get("state") == "paused",
            "run_pct": status.get("pct", 0),
            "run_pause_reason": status.get("pause_need", ""),
            "latest_run_complete": self.latest_run_complete,
            "results_shown": self.results_done(),
            "study2": self.study2_state,
            "exported_after_change": last_export > 0 and last_export >= results_last_change,
        }
