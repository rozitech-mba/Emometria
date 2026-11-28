"""
Emometria, desktop application (PySide6).

Thin entry point (docs/ui/UI_REDESIGN_SPEC.md Section 5): the application,
fonts, theme and the main window. The screens live under ui/pages/, shared
widgets under ui/widgets/, data access under ui/data/, and the run engine
(the 1.0.0 LogBridge, WorkItem, WorkResult and ApiWorker) in ui/run_engine.py.

    python app.py
"""

import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ui.run_engine import ApiWorker, LogBridge, WorkItem, WorkResult  # noqa: E402,F401  (1.0.0 names, kept importable)
from ui.main_window import MainWindow  # noqa: E402,F401


def main():
    from PySide6.QtWidgets import QApplication

    from __about__ import APP_NAME, VERSION
    from ui import theme

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(VERSION)
    app.setOrganizationName("Emometria")
    theme.apply(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
