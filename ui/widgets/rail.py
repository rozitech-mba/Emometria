"""The fixed navigation rail (specification Sections 4.2 and 4.3; Sidebar mock-up, version 3)."""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QAbstractButton, QFrame, QLabel, QSizePolicy, QWidget

from ui import theme, tokens as T
from ui.widgets.base import ThinBar, button, hbox, label, vbox

STEPS = [
    ("setup", "1", "Setup", "setup"),
    ("prompts", "2", "Prompts", "prompts"),
    ("run", "3", "Run", "run"),
    ("results", "4", "Results", "results"),
    ("study2", "5", "Studies", "study2"),          # W2_002 D2: the screen holds Study 2 and Study 2b
    ("export", "6", "Export", "download"),
]


class StepButton(QAbstractButton):
    """One rail entry: numbered circle, name, state mark (check, percentage or word) and icon."""

    def __init__(self, key: str, number: str, text: str, icon: str, parent=None):
        super().__init__(parent)
        self.key, self.number, self.text_, self.icon_name = key, number, text, icon
        self.current = False
        self.state = "todo"          # done | active | todo | attention | not_needed
        self.badge = ""              # "44%", "Key missing", "Not needed"
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)      # D13: focus ring for keyboard focus only
        self.setMinimumHeight(46)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setObjectName(f"nav_{key}")
        self._update_accessible()

    def sizeHint(self):
        return QSize(204, 46)

    def set_state(self, state: str, badge: str = ""):
        self.state, self.badge = state, badge
        self._update_accessible()
        self.update()

    def set_current(self, on: bool):
        self.current = on
        self.setChecked(on)
        self.update()

    def _update_accessible(self):
        words = {"done": "done", "active": "in progress", "todo": "to do", "attention": "needs attention",
                 "not_needed": "not needed"}[self.state]
        extra = f", {self.badge}" if self.badge and self.badge not in words else ""
        name = f"Step {self.number}, {self.text_}, {words}{extra}" if self.number.isdigit() else self.text_
        self.setAccessibleName(name)
        self.setToolTip(name)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        if self.current:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(T.INK_ACTIVE))
            p.drawRoundedRect(r, 10, 10)
        if self.hasFocus():
            p.setPen(QPen(QColor(T.ACCENT), 2))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(r.adjusted(1, 1, -1, -1), 10, 10)
        fg = QColor(T.WHITE if self.current else T.ON_INK_MUTED)
        # Number circle
        c = QRectF(12, (r.height() - 24) / 2, 24, 24)
        if self.current:
            p.setPen(QPen(QColor(T.ACCENT), 1.5))
            p.setBrush(QColor(T.ACCENT))
            num_fg = QColor(T.INK)
        else:
            p.setPen(QPen(QColor(T.ON_INK_RING), 1.5))
            p.setBrush(Qt.NoBrush)
            num_fg = QColor(T.ON_INK_MUTED)
        p.drawEllipse(c.adjusted(0.75, 0.75, -0.75, -0.75))
        p.setPen(num_fg)
        if self.number.isdigit():
            p.setFont(theme.font("sans", 12, 700))
        else:
            p.setFont(theme.font("serif", 14, 700))
        p.drawText(c, Qt.AlignCenter, self.number)
        # Name
        name_font = theme.font("sans", 14.5, 600)
        p.setFont(name_font)
        p.setPen(fg)
        x = 48
        fm = QFontMetrics(name_font)
        text_w = fm.horizontalAdvance(self.text_)
        p.drawText(QRectF(x, 0, text_w + 2, r.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text_)
        x += text_w + 7
        # State mark: check for done, percentage chip for in progress, word for attention
        if self.state == "done":
            p.drawPixmap(int(x), int((r.height() - 14) / 2), theme.icon_pixmap("check", T.ACCENT_ON_DARK, 14))
        elif self.badge:
            f = theme.font("sans", 10.5, 700)
            p.setFont(f)
            bw = QFontMetrics(f).horizontalAdvance(self.badge) + 12
            br = QRectF(x, (r.height() - 18) / 2, bw, 18)
            if self.state == "active":
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(T.ACCENT))
                p.drawRoundedRect(br, 5, 5)
                p.setPen(QColor(T.INK))
            elif self.state == "attention":
                p.setPen(QPen(QColor(T.ACCENT_ON_DARK), 1.2))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(br.adjusted(0.5, 0.5, -0.5, -0.5), 5, 5)
                p.setPen(QColor(T.ACCENT_ON_DARK))
            else:
                p.setPen(QPen(QColor(T.ON_INK_RING), 1.0))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(br.adjusted(0.5, 0.5, -0.5, -0.5), 5, 5)
                p.setPen(QColor(T.ON_INK_SUBTLE))
            p.drawText(br, Qt.AlignCenter, self.badge)
        # Icon at the right (left out when a long state word needs the room)
        badge_end = x + (QFontMetrics(theme.font("sans", 10.5, 700)).horizontalAdvance(self.badge) + 12
                         if self.badge and self.state != "done" else 14)
        if self.icon_name and badge_end < r.width() - 12 - 17 - 4:
            p.drawPixmap(int(r.width() - 12 - 17), int((r.height() - 17) / 2),
                         theme.icon_pixmap(self.icon_name, T.WHITE if self.current else T.ON_INK_MUTED, 17))


class SegmentBar(QWidget):
    """The six-part workflow bar under the WORKFLOW label."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.states = ["todo"] * 6
        self.setFixedHeight(5)

    def set_states(self, states):
        self.states = list(states)
        words = ", ".join(f"step {i + 1} {s.replace('_', ' ')}" for i, s in enumerate(self.states))
        self.setAccessibleName("Workflow progress: " + words)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        gap = 4
        w = (self.width() - gap * 5) / 6
        for i, s in enumerate(self.states):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(T.STEP_SEGMENT.get(s, T.INK_LINE)))
            p.drawRoundedRect(QRectF(i * (w + gap), 0, w, 5), 2.5, 2.5)


class RunCard(QFrame):
    """Run card in the rail, visible on every screen while a run is active, paused or just ended."""

    clicked = Signal()
    dismissed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("bandRaised")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)   # D13: keyboard focus only
        lay = vbox(self, 8, (14, 14, 14, 14))
        top = hbox(spacing=8)
        # wraps, so a long state ("PAUSED AFTER A FAILED CALL") is never cut off in the 232 px rail
        self.state = label("RUN IN PROGRESS", 11, 600, T.ACCENT_ON_DARK, letter_spacing=1.0, wrap=True)
        self.pct = label("", 22, 600, T.WHITE, kind="serif")
        self.close = button("", "onInk", icon="close", name="run_card_dismiss", tip="Dismiss the run card")
        self.close.setFixedSize(28, 28)
        self.close.setMinimumHeight(28)
        self.close.setStyleSheet("min-height: 28px; padding: 0; border: none;")
        self.close.clicked.connect(self.dismissed.emit)
        top.addWidget(self.state, 1, Qt.AlignVCenter)
        top.addWidget(self.pct, 0, Qt.AlignRight | Qt.AlignVCenter)
        top.addWidget(self.close, 0, Qt.AlignRight | Qt.AlignTop)
        lay.addLayout(top)
        self.bar = ThinBar(6, T.ACCENT, T.INK_LINE)
        lay.addWidget(self.bar)
        self.lines = label("", 12, colour=T.ON_INK_TEXT, wrap=True)
        lay.addWidget(self.lines)
        self.setObjectName("run_card")
        self.setVisible(False)

    def show_state(self, info: dict):
        """info: {"title", "pct", "fraction", "lines": [...], "ended": bool}"""
        self.state.setText(info.get("title", "").upper())
        self.pct.setText(info.get("pct", ""))
        self.bar.set_value(info.get("fraction", 0.0))
        self.lines.setText("<br>".join(info.get("lines", [])))
        self.close.setVisible(bool(info.get("ended")))
        self.setAccessibleName(f"{info.get('title', '')}, {info.get('pct', '')}. Open the Run screen")
        self.setToolTip("Open the Run screen")
        self.setVisible(True)
        rail = self.parentWidget()
        if hasattr(rail, "fit_height"):
            rail.fit_height()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.clicked.emit()
        else:
            super().keyPressEvent(e)


class NavRail(QFrame):
    navigate = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(T.RAIL_WIDTH)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"NavRail {{ background: {T.INK}; }}")
        lay = vbox(self, 0, (14, 24, 14, 18))
        # Logo tile and name
        from ui.widgets.base import RoundedPixmap
        head = hbox(spacing=10, margins=(4, 0, 0, 0))
        head.addWidget(RoundedPixmap(48, 13, 40))
        names = vbox(spacing=1)
        names.addWidget(label("Emometria", 22, 600, T.WHITE, kind="serif"))
        from __about__ import VERSION
        major_minor = ".".join(VERSION.split("-")[0].split(".")[:2])
        names.addWidget(label(f"RESEARCH PLATFORM {major_minor}", 11, 400, T.ON_INK_SUBTLE, letter_spacing=0.3))
        head.addLayout(names, 1)
        lay.addLayout(head)
        lay.addSpacing(28)
        # Workflow group
        g = label("WORKFLOW", 11, 600, T.ON_INK_GROUP, letter_spacing=1.4)
        g.setContentsMargins(12, 0, 12, 8)
        lay.addWidget(g)
        seg_wrap = QWidget()
        sw = hbox(seg_wrap, 0, (12, 0, 12, 0))
        self.segments = SegmentBar()
        self.segments.setObjectName("workflow_bar")
        sw.addWidget(self.segments)
        lay.addWidget(seg_wrap)
        self.sentence = label("", 12, colour=T.ON_INK_MUTED, wrap=True, name="workflow_sentence")
        self.sentence.setContentsMargins(12, 6, 12, 10)
        lay.addWidget(self.sentence)
        self.buttons = {}
        for key, num, text, ic in STEPS:
            b = StepButton(key, num, text, ic)
            b.clicked.connect(lambda _=False, k=key: self.navigate.emit(k))
            self.buttons[key] = b
            lay.addWidget(b)
            lay.addSpacing(3)
        lay.addSpacing(25)
        g2 = label("PLATFORM", 11, 600, T.ON_INK_GROUP, letter_spacing=1.4)
        g2.setContentsMargins(12, 0, 12, 8)
        lay.addWidget(g2)
        about = StepButton("about", "i", "About", "")
        about.clicked.connect(lambda: self.navigate.emit("about"))
        about.set_state("not_needed")
        self.buttons["about"] = about
        lay.addWidget(about)
        lay.addStretch(1)
        self.run_card = RunCard()
        self.run_card.clicked.connect(lambda: self.navigate.emit("run"))
        self.run_card.dismissed.connect(lambda: self.run_card.setVisible(False))
        lay.addWidget(self.run_card)
        lay.addSpacing(12)
        # D14: an outline button on ink, so that each screen keeps its own single accent action.
        self.download = button("Download project", "onInk", icon="download", name="rail_download_project",
                               tip="Download the whole project as one file (opens Export)")
        self.download.clicked.connect(lambda: self.navigate.emit("export"))
        lay.addWidget(self.download)
        lay.addSpacing(14)
        lock = QWidget()
        lr = hbox(lock, 9, (6, 0, 6, 0))
        ic = QLabel()
        ic.setPixmap(theme.icon_pixmap("lock", T.ACCENT_ON_DARK, 15))
        lr.addWidget(ic, 0, Qt.AlignTop)
        lr.addWidget(label("Study 1 archive is locked. New runs are saved separately.", 12,
                           colour=T.ON_INK_SUBTLE, wrap=True), 1)
        lay.addWidget(lock)
        self.lock = lock

    def resizeEvent(self, e):  # noqa: N802 (Qt name)
        super().resizeEvent(e)
        self.fit_height()

    def fit_height(self):
        """D2: at a short window the rail gives way in steps, so the run card is never squeezed: first the lock
        note goes, then the lines of the run card (its state, percentage and bar stay)."""
        lay = self.layout()

        def need():
            lay.invalidate()
            return lay.totalHeightForWidth(self.width()) if lay.hasHeightForWidth() else lay.totalSizeHint().height()
        self.lock.setVisible(True)
        self.run_card.lines.setVisible(True)
        if need() > self.height():
            self.lock.setVisible(False)
            if self.run_card.isVisible() and need() > self.height():
                self.run_card.lines.setVisible(False)

    def set_current(self, key: str):
        for k, b in self.buttons.items():
            b.set_current(k == key)

    def set_progress(self, steps: list, sentence: str):
        """steps: [{"key", "state", "badge"}] for the six workflow steps (ui/data/progress.py)."""
        for s in steps:
            self.buttons[s["key"]].set_state(s["state"], s.get("badge", ""))
        self.segments.set_states([s["state"] for s in steps])
        self.sentence.setText(sentence)
