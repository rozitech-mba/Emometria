"""Base class of the seven screens: a scroll area with the screen's content column."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QScrollArea, QWidget

from ui.widgets.base import vbox


class _Body(QWidget):
    """The content column of a screen; its height is that of its content at its real width (round 2, H5).

    A wrapped label reports a minimum height for a narrow width; summed over many sentences that left about
    1,750 px of empty page below the content. The body therefore answers with the height for its width.
    """

    def _height(self, width: int) -> int:
        lay = self.layout()
        if lay is not None and lay.hasHeightForWidth():
            return lay.totalHeightForWidth(max(width, 1))
        return -1

    def minimumSizeHint(self):  # noqa: N802 (Qt name)
        h = self._height(self.width())
        base = super().minimumSizeHint()
        return QSize(base.width(), h) if h > 0 else base

    def sizeHint(self):  # noqa: N802 (Qt name)
        h = self._height(self.width())
        base = super().sizeHint()
        return QSize(base.width(), h) if h > 0 else base

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if e.oldSize().width() != e.size().width():
            self.updateGeometry()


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
        self.body = _Body()
        self.body.setObjectName("pageBody")
        self.body.setAttribute(Qt.WA_StyledBackground, True)
        self.lay = vbox(self.body, 18, (32, 26, 32, 28))
        self.setWidget(self.body)

    def on_show(self):
        """Called when the screen becomes visible."""

    def scroll_to(self, widget):
        self.ensureWidgetVisible(widget, 0, 40)
