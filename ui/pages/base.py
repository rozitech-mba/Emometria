"""Base class of the seven screens: a scroll area with the screen's content column."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QWidget

from ui.widgets.base import vbox


class Page(QScrollArea):
    key = ""
    title = ""

    def __init__(self, app_state, parent=None):
        super().__init__(parent)
        self.state = app_state
        self.setObjectName("pageScroll")
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setFrameShape(QScrollArea.NoFrame)
        self.body = QWidget()
        self.body.setObjectName("pageBody")
        self.body.setAttribute(Qt.WA_StyledBackground, True)
        self.lay = vbox(self.body, 18, (32, 26, 32, 28))
        self.setWidget(self.body)

    def on_show(self):
        """Called when the screen becomes visible."""

    def scroll_to(self, widget):
        self.ensureWidgetVisible(widget, 0, 40)
