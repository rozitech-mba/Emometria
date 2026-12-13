"""The main window: navigation rail and seven screens in a stacked widget (Section 4.2)."""

from __future__ import annotations

import importlib

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QWidget

from __about__ import APP_NAME, VERSION
from ui import tokens as T
from ui.app_state import AppState
from ui.data import progress as P
from ui.widgets.rail import NavRail

def newest_run_complete(output_dir, data_dir) -> bool:
    """D2: the Run tick comes from the files: every cell of the newest run folder is complete."""
    from ui.data.runs import latest_run_complete, run_folders
    folders = run_folders(output_dir)
    return bool(folders) and latest_run_complete(folders[0].parent, folders[0].name.replace("--", "/"), data_dir) \
        if folders else False


PAGES = [
    ("setup", "ui.pages.setup", "SetupPage"),
    ("prompts", "ui.pages.prompts", "PromptsPage"),
    ("run", "ui.pages.run", "RunPage"),
    ("results", "ui.pages.results", "ResultsPage"),
    ("study2", "ui.pages.study2", "Study2Page"),
    ("export", "ui.pages.export", "ExportPage"),
    ("about", "ui.pages.about", "AboutPage"),
]


class MainWindow(QMainWindow):
    # The 1.0.0 run entry point, kept by name: the run engine's loop, which checks the archive guard first
    # (tests/test_study2_runner.py::test_legacy_gui_refuses_archive_output calls it directly).
    @staticmethod
    def _run_experiment(self, config):
        from ui.run_engine import RunController
        return RunController._run_experiment(self, config)

    def __init__(self, parent=None):
        super().__init__(parent)
        from ui import settings as S
        self.imported_settings = S.import_from_1_0_0()   # once, into this application's own store
        self.setMinimumSize(*T.WINDOW_MIN)
        self.resize(*T.WINDOW_DEFAULT)
        self.state = AppState(self)
        self._attach_run_controller()

        central = QWidget()
        self.setCentralWidget(central)
        row = QHBoxLayout(central)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        self.rail = NavRail()
        row.addWidget(self.rail)
        self.stack = QStackedWidget()
        row.addWidget(self.stack, 1)

        self.pages = {}
        for key, module, cls in PAGES:
            page = getattr(importlib.import_module(module), cls)(self.state)
            page.setObjectName(f"page_{key}")
            self.pages[key] = page
            self.stack.addWidget(page)

        self.rail.navigate.connect(self.show_page)
        self.state.navigate.connect(self.show_page)
        for i, (key, _, _) in enumerate(PAGES[:6], start=1):
            sc = QShortcut(QKeySequence(f"Ctrl+{i}"), self)
            sc.activated.connect(lambda k=key: self.show_page(k))

        self._results_change = 0.0
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.refresh_progress)
        self.timer.start()
        self.state.changed.connect(self.refresh_progress)
        self.show_page("setup")
        self.stack.setFocus()
        self.refresh_progress()

    def _attach_run_controller(self):
        try:
            from ui.run_engine import RunController
        except ImportError:
            return
        self.state.run = RunController(self.state, self)
        self.state.run.updated.connect(self.refresh_progress)

    def current_key(self) -> str:
        w = self.stack.currentWidget()
        for k, p in self.pages.items():
            if p is w:
                return k
        return ""

    def show_page(self, key: str):
        page = self.pages.get(key)
        if page is None:
            return
        self.stack.setCurrentWidget(page)
        self.rail.set_current(key)
        page.on_show()

    STUDY2_EVERY = 10.0      # seconds between two readings of the Study 2 files

    def _refresh_study2_state(self, force: bool = False):
        """E4: the Study 2 badge is read from the Study 2 files on start and every ten seconds after, never from a
        visit to a screen (ui/data/study2.status, the same rule the Study 2 screen shows)."""
        import time as _t
        now = _t.monotonic()
        if not force and now - getattr(self, "_study2_read", -1e9) < self.STUDY2_EVERY:
            return
        self._study2_read = now
        try:
            from ui.data import APP_DIR, study2 as D2
            page = self.pages.get("study2") if hasattr(self, "pages") else None
            self.state.study2_state = D2.status(getattr(page, "root", None) or APP_DIR)["rail"]
        except Exception:  # noqa: BLE001 (a missing file must never stop the rail)
            pass

    def refresh_progress(self):
        try:
            from ui.data.runs import results_last_change
            from ui import settings as S
            change = results_last_change([S.output_dir()])
            if change != self._results_change or not hasattr(self, "_run_done_checked"):
                self._results_change = change
                self._run_done_checked = True
                self.state.latest_run_complete = newest_run_complete(S.output_dir(), S.get(S.DATA_DIR))
        except Exception:  # noqa: BLE001 (a missing folder must never stop the rail)
            pass
        self._refresh_study2_state()
        snap = self.state.snapshot(self._results_change)
        steps = P.step_states(snap)
        self.rail.set_progress(steps, P.sentence(steps))
        run = self.state.run
        info = run.card_info() if run is not None else None
        if info:
            self.rail.run_card.show_state(info)
        elif run is not None and not run.card_visible():
            self.rail.run_card.setVisible(False)
        title = f"{APP_NAME} {VERSION}"
        if run is not None and run.status().get("state") in ("running", "paused"):
            title += f", run {run.status().get('pct', 0)}%"
        self.setWindowTitle(title)
