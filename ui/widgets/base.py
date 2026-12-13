"""Shared building blocks of every screen, styled from ui/tokens.py."""

from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton, QSizePolicy,
    QVBoxLayout, QWidget,
)

from ui import theme, tokens as T


# ---------------------------------------------------------------------------
# Layout helpers
# ---------------------------------------------------------------------------
def vbox(parent=None, spacing=10, margins=(0, 0, 0, 0)) -> QVBoxLayout:
    lay = QVBoxLayout(parent) if parent is not None else QVBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    return lay


def hbox(parent=None, spacing=10, margins=(0, 0, 0, 0)) -> QHBoxLayout:
    lay = QHBoxLayout(parent) if parent is not None else QHBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    return lay


def clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        w = item.widget()
        if w is not None:
            w.hide()                  # a widget taken out is never shown as a window of its own before it is deleted
            w.setParent(None)
            w.deleteLater()
        elif item.layout() is not None:
            clear_layout(item.layout())


# ---------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------
def label(text: str = "", px: float = T.SIZE_BODY, weight: int = 400, colour: str = T.TEXT,
          kind: str = "sans", wrap: bool = False, selectable: bool = False, align=None,
          letter_spacing: float = 0.0, name: str = "") -> QLabel:
    lab = QLabel(text)
    lab.setFont(theme.font(kind, px, weight))
    if letter_spacing:
        f = lab.font()
        f.setLetterSpacing(f.SpacingType.AbsoluteSpacing, letter_spacing)
        lab.setFont(f)
    lab.setStyleSheet(f"color: {colour}; background: transparent;")
    lab.setWordWrap(wrap)
    if wrap:
        lab.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
    if selectable:
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.LinksAccessibleByMouse)
    if align is not None:
        lab.setAlignment(align)
    if name:
        lab.setObjectName(name)
    return lab


def caps(text: str, colour: str = T.MUTED, spacing: float = 0.8) -> QLabel:
    return label(text.upper(), T.SIZE_CAPS, 600, colour, letter_spacing=spacing)


def serif(text: str, px: float = T.SIZE_CARD_TITLE, colour: str = T.INK, weight: int = 600, wrap=False) -> QLabel:
    return label(text, px, weight, colour, kind="serif", wrap=wrap)


def mono(text: str, px: float = 13, colour: str = T.TEXT, weight: int = 400, wrap=False) -> QLabel:
    return label(text, px, weight, colour, kind="mono", wrap=wrap, selectable=True)


def set_label_colour(lab: QLabel, colour: str) -> None:
    lab.setStyleSheet(f"color: {colour}; background: transparent;")


# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------
class Card(QFrame):
    """White panel with border, radius 16 and the soft shadow of the mock-ups."""

    def __init__(self, parent=None, padding=(20, 18, 20, 20), spacing=14, shadow=True, name="card"):
        super().__init__(parent)
        self.setObjectName(name)
        self.setProperty("look", name)     # styling by property, so the object name stays free for tests
        self.setAttribute(Qt.WA_StyledBackground, True)
        if shadow:
            eff = QGraphicsDropShadowEffect(self)
            eff.setBlurRadius(28)
            eff.setOffset(0, 8)
            eff.setColor(QColor(*T.SHADOW_RGBA))
            self.setGraphicsEffect(eff)
        self.lay = vbox(self, spacing, padding)


class Band(Card):
    """Dark ink band (hero areas, headline findings)."""

    def __init__(self, parent=None, padding=(30, 26, 30, 26), spacing=16, small=False):
        super().__init__(parent, padding, spacing, shadow=not small, name="bandSmall" if small else "band")


def hairline(dark: bool = False, vertical: bool = False) -> QFrame:
    f = QFrame()
    f.setObjectName("hairlineDark" if dark else "hairline")
    f.setAttribute(Qt.WA_StyledBackground, True)
    if vertical:
        f.setFixedWidth(1)
    else:
        f.setFixedHeight(1)
    return f


def card_header(title: str, subtitle: str = "", title_px: float = T.SIZE_CARD_TITLE, actions=()) -> QWidget:
    w = QWidget()
    row = hbox(w, 10)
    col = vbox(spacing=3)
    t = serif(title, title_px)
    t.setWordWrap(True)
    t.setMinimumWidth(160)
    col.addWidget(t)
    if subtitle:
        col.addWidget(label(subtitle, 13, colour=T.MUTED, wrap=True))
    row.addLayout(col, 1)
    for a in actions:
        row.addWidget(a, 0, Qt.AlignTop)
    return w


class PageHeader(QWidget):
    """STEP n OF 6, the screen title and the line under it, with optional right-hand actions."""

    def __init__(self, step: str, title: str, subtitle: str = "", actions=(), parent=None):
        super().__init__(parent)
        row = hbox(self, 16)
        col = vbox(spacing=6)
        if step:
            col.addWidget(label(step, T.SIZE_CAPS, 600, T.ACCENT_TEXT_ON_WHITE, letter_spacing=1.2))
        self.title = serif(title, T.SIZE_SCREEN_TITLE)
        self.title.setObjectName("pageTitle")
        col.addWidget(self.title)
        # D17: always in the layout (a parentless label shown later became its own top-level window).
        self.subtitle = label(subtitle, 14.5, colour=T.MUTED, wrap=True)
        col.addWidget(self.subtitle)
        self.subtitle.setVisible(bool(subtitle))
        row.addLayout(col, 1)
        self.actions = hbox(spacing=10)
        for a in actions:
            self.actions.addWidget(a)
        row.addLayout(self.actions)
        row.setAlignment(self.actions, Qt.AlignBottom)


# ---------------------------------------------------------------------------
# Buttons
# ---------------------------------------------------------------------------
def button(text: str, kind: str = "outline", icon: str = "", name: str = "", tip: str = "",
           icon_colour: str = None, checkable=False) -> QPushButton:
    b = QPushButton(text)
    b.setProperty("kind", kind)
    b.setCursor(Qt.PointingHandCursor)
    b.setCheckable(checkable)
    if icon:
        colour = icon_colour or {"accent": T.INK, "solid": T.WHITE, "onInk": T.ON_INK_TEXT}.get(kind, T.PRIMARY)
        b.setIcon(theme.icon(icon, colour, 17))
        b.setIconSize(QSize(17, 17))
    if name:
        b.setObjectName(name)
    if tip:
        b.setToolTip(tip)
        b.setAccessibleName(tip if not text else text)
    else:
        b.setAccessibleName(text)
    if kind == "accent":
        b.setMinimumHeight(48)
    return b


# ---------------------------------------------------------------------------
# Small pieces
# ---------------------------------------------------------------------------
class Chip(QLabel):
    """Rounded tag such as FREE, OFFLINE or RUNNING (text is always present; never colour alone)."""

    def __init__(self, text: str, bg: str, fg: str, px: float = 11.5, weight: int = 700, radius: int = 6,
                 outline: str = "", parent=None):
        super().__init__(text, parent)
        self.setFont(theme.font("sans", px, weight))
        border = f"border: 1.5px solid {outline};" if outline else "border: none;"
        self.setStyleSheet(f"background: {bg}; color: {fg}; {border} border-radius: {radius}px; padding: 3px 8px;")
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

    def recolour(self, text: str, bg: str, fg: str):
        self.setText(text)
        self.setStyleSheet(f"background: {bg}; color: {fg}; border: none; border-radius: 6px; padding: 3px 8px;")


class Swatch(QWidget):
    """A small square or rounded swatch (legend keys, composition boxes)."""

    def __init__(self, fill: str, line: str = "", size: int = 12, radius: int = 3, parent=None):
        super().__init__(parent)
        self.fill, self.line, self.radius = fill, line, radius
        self.setFixedSize(size, size)

    def set_colours(self, fill: str, line: str = ""):
        self.fill, self.line = fill, line
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        p.setBrush(QColor(self.fill))
        p.setPen(QPen(QColor(self.line), 1.5) if self.line else Qt.NoPen)
        p.drawRoundedRect(r, self.radius, self.radius)


def legend_item(text: str, fill: str, line: str = "", size: int = 10) -> QWidget:
    w = QWidget()
    row = hbox(w, 6)
    row.addWidget(Swatch(fill, line, size, 3), 0, Qt.AlignVCenter)
    row.addWidget(label(text, T.SIZE_SMALL, colour=T.MUTED))
    return w


class FlagLabel(QLabel):
    """A flag at 3:2 with a hairline border."""

    def __init__(self, flag: str, w: int = 30, h: int = 20, border: str = T.LINE, parent=None):
        super().__init__(parent)
        self.setFixedSize(w + 2, h + 2)
        self.setPixmap(theme.flag_pixmap(flag, w, h))
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet(f"border: 1px solid {border}; border-radius: 3px; background: transparent;")


class ThinBar(QWidget):
    """Thin progress bar with an optional marker (the 90 percent mark of the spend tile)."""

    def __init__(self, height: int = 8, bar: str = T.PRIMARY, track: str = T.PRIMARY_TINT, marker=None,
                 parent=None):
        super().__init__(parent)
        self.value = 0.0
        self.bar, self.track, self.marker = bar, track, marker
        self.h = height
        self.setFixedHeight(height + (8 if marker is not None else 0))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_value(self, fraction: float, bar: str = None, track: str = None):
        self.value = max(0.0, min(1.0, float(fraction or 0.0)))
        if bar:
            self.bar = bar
        if track:
            self.track = track
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        top = (self.height() - self.h) / 2
        r = QRectF(0, top, self.width(), self.h)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(self.track))
        p.drawRoundedRect(r, self.h / 2, self.h / 2)
        if self.value > 0:
            p.setBrush(QColor(self.bar))
            p.drawRoundedRect(QRectF(0, top, max(self.h, self.width() * self.value), self.h), self.h / 2, self.h / 2)
        if self.marker is not None:
            x = self.width() * self.marker
            p.setBrush(QColor(T.TEXT))
            p.drawRect(QRectF(x - 1, 0, 2, self.height()))


class StatTile(Card):
    """Summary tile: caps label, a large serif figure with a unit, and extra lines."""

    def __init__(self, caption: str, dark: bool = False, parent=None):
        super().__init__(parent, padding=(18, 16, 18, 16), spacing=8, shadow=not dark,
                         name="bandSmall" if dark else "card")
        self.caption = caps(caption, T.ON_INK_LABEL if dark else T.MUTED)
        self.lay.addWidget(self.caption)
        row = hbox(spacing=8)
        self.figure = serif("", 32, T.WHITE if dark else T.INK)
        self.unit = label("", 13.5, colour=T.ON_INK_MUTED if dark else T.MUTED)
        row.addWidget(self.figure, 0, Qt.AlignBaseline)
        row.addWidget(self.unit, 1, Qt.AlignBaseline)
        self.lay.addLayout(row)
        self.extra = vbox(spacing=6)
        self.lay.addLayout(self.extra)
        self.lay.addStretch(1)


class EmptyState(QFrame):
    """Dashed box that says what is missing and where it is expected."""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName("empty")
        self.setAttribute(Qt.WA_StyledBackground, True)
        lay = vbox(self, 0, (20, 26, 20, 26))
        self.text = label(text, 14.5, colour=T.MUTED, wrap=True, align=Qt.AlignCenter, selectable=True)
        lay.addWidget(self.text)

    def set_text(self, text: str):
        self.text.setText(text)


class Note(QFrame):
    """A note with its icon on the line of the text.

    tone "info" (the default): information, in the primary tint with the info icon. tone "accent": a failure or a
    pause only, in the accent tint (round 3 closing point 4). tone "quote": a neutral grey box.
    """

    def __init__(self, text: str, icon: str = "", tone: str = "info", parent=None):
        super().__init__(parent)
        self.tone = tone
        self.setObjectName({"accent": "note", "quote": "quote"}.get(tone, "noteInfo"))
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        row = hbox(self, 10, (14, 11, 14, 11))
        icon = icon or ("alert" if tone == "accent" else "info")
        colour = {"accent": T.ACCENT_TEXT, "quote": T.PRIMARY}.get(tone, T.PRIMARY)
        ic = QLabel()
        ic.setPixmap(theme.icon_pixmap(icon, colour, 16))
        ic.setFixedSize(16, 20)
        ic.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        row.addWidget(ic, 0, Qt.AlignTop)
        self.text = label(text, 13, colour=T.ACCENT_TEXT if tone == "accent" else T.TEXT, wrap=True)
        self.text.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.text.setMinimumHeight(20)
        row.addWidget(self.text, 1, Qt.AlignTop)

    def hasHeightForWidth(self):  # noqa: N802 (Qt name)
        return True

    def heightForWidth(self, w):  # noqa: N802 (Qt name)
        m = self.layout().contentsMargins()
        text_w = max(40, w - m.left() - m.right() - 16 - self.layout().spacing())
        return max(20, self.text.heightForWidth(text_w)) + m.top() + m.bottom()

    def sizeHint(self):  # noqa: N802 (Qt name)
        from PySide6.QtCore import QSize
        hint = super().sizeHint()
        return QSize(hint.width(), self.heightForWidth(self.width() if self.width() > 100 else hint.width()))

    def set_text(self, text: str):
        self.text.setText(text)
        self.updateGeometry()


class TaskProgress(QWidget):
    """A visible step for every long task (Section 4.3 item 3).

    With a known length it shows a bar and "Building tables, 3 of 9"; otherwise
    an activity bar with the step in words.
    """

    def __init__(self, on_ink: bool = False, parent=None):
        super().__init__(parent)
        lay = vbox(self, 6)
        self.text = label("", T.SIZE_SMALL, colour=T.ON_INK_TEXT if on_ink else T.MUTED, wrap=True)
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        if on_ink:
            self.bar.setProperty("tone", "onInk")
        lay.addWidget(self.text)
        lay.addWidget(self.bar)
        self.setVisible(False)

    def step(self, text: str, done: int = None, total: int = None):
        self.setVisible(True)
        if total:
            self.bar.setRange(0, total)
            self.bar.setValue(min(done or 0, total))
            self.text.setText(f"{text}, {min(done or 0, total)} of {total}")
        else:
            self.bar.setRange(0, 0)  # activity indicator
            self.text.setText(text)

    def finish(self, text: str = ""):
        if text:
            self.bar.setRange(0, 1)
            self.bar.setValue(1)
            self.text.setText(text)
        else:
            self.setVisible(False)


class RoundedPixmap(QWidget):
    """Logo tile: a white rounded square with the mark centred."""

    def __init__(self, size: int, radius: int, logo: int, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.radius = radius
        self.pm = theme.logo_pixmap(logo)
        self.logo = logo

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), self.radius, self.radius)
        p.fillPath(path, QColor(T.WHITE))
        off = (self.width() - self.logo) / 2
        p.drawPixmap(int(off), int(off), self.pm)


def money(value, decimals: int = 2) -> str:
    """Currency sign and two decimals (clarity rule 1)."""
    if value is None:
        return "not available"
    return f"${value:,.{decimals}f}"


def fmt_int(n) -> str:
    return f"{int(n):,}"


class PathEdit(QLineEdit):
    """A folder field that is never cut in the middle of a letter (round 2, H1).

    While it is not being edited, a long path is shortened in the middle with an ellipsis; the full path is the
    tooltip and is what text() returns. While it has focus it shows the full path for editing.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._full = ""

    def setText(self, text):  # noqa: N802 (Qt name)
        self._full = text or ""
        self.setToolTip(self._full)
        self._show()

    def text(self):
        return QLineEdit.text(self) if self.hasFocus() else self._full

    def _show(self):
        if self.hasFocus():
            QLineEdit.setText(self, self._full)
            return
        m = self.textMargins()
        avail = max(20, self.width() - 24 - m.left() - m.right() - 8)
        QLineEdit.setText(self, self.fontMetrics().elidedText(self._full, Qt.ElideMiddle, avail))
        self.setCursorPosition(0)

    def focusInEvent(self, e):
        QLineEdit.setText(self, self._full)
        super().focusInEvent(e)

    def focusOutEvent(self, e):
        self._full = QLineEdit.text(self)
        self.setToolTip(self._full)
        super().focusOutEvent(e)
        self._show()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._show()
