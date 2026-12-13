"""
Fonts, style sheet and icon loading for the interface (specification Section 4.1).

The three families are bundled under ui/fonts/ (SIL Open Font Licence) and
loaded with QFontDatabase. When a file cannot be loaded the fallbacks are used:
Georgia for the serif, the system sans and the system monospace.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QByteArray, QEvent, QObject, QRectF, QSize, Qt
from PySide6.QtWidgets import QAbstractButton, QAbstractSpinBox, QWidget
from PySide6.QtGui import QColor, QFont, QFontDatabase, QIcon, QImage, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from ui import tokens as T

UI_DIR = Path(__file__).resolve().parent
FONT_DIR = UI_DIR / "fonts"
ICON_DIR = UI_DIR / "icons"
FLAG_DIR = UI_DIR / "flags"
ASSET_DIR = UI_DIR / "assets"

_families = {"serif": T.SERIF_FALLBACK, "sans": T.SANS_FALLBACK, "mono": T.MONO_FALLBACK}
_loaded = {"serif": False, "sans": False, "mono": False}


def load_fonts() -> dict:
    """Register the bundled fonts. Returns {kind: loaded?}."""
    groups = {"serif": ("SourceSerif4", T.SERIF), "sans": ("Inter", T.SANS), "mono": ("JetBrainsMono", T.MONO)}
    for kind, (folder, family) in groups.items():
        ok = False
        for f in sorted((FONT_DIR / folder).glob("*.ttf")):
            fid = QFontDatabase.addApplicationFont(str(f))
            if fid >= 0 and family in QFontDatabase.applicationFontFamilies(fid):
                ok = True
        _loaded[kind] = ok
        if ok:
            _families[kind] = family
        elif kind == "sans":
            _families[kind] = QFontDatabase.systemFont(QFontDatabase.GeneralFont).family()
        elif kind == "mono":
            _families[kind] = QFontDatabase.systemFont(QFontDatabase.FixedFont).family()
    return dict(_loaded)


def fonts_loaded() -> dict:
    return dict(_loaded)


def family(kind: str) -> str:
    return _families[kind]


def font(kind: str = "sans", px: float = 14, weight: int = 400) -> QFont:
    f = QFont(family(kind))
    f.setPixelSize(max(1, int(round(px))))
    f.setWeight(QFont.Weight(weight))
    if kind == "mono":
        f.setStyleHint(QFont.Monospace)
        no_ligatures(f)
    elif kind == "serif":
        f.setStyleHint(QFont.Serif)
    return f


def no_ligatures(f: QFont) -> QFont:
    """Every character shown as typed: no ligatures and no contextual alternates (round 2, H7)."""
    for tag in ("liga", "calt", "dlig"):
        f.setFeature(QFont.Tag(tag), 0)
    return f


def stylesheet() -> str:
    qss = T.stylesheet(ICON_DIR.as_posix())
    # The style sheet names the bundled families; swap in the fallbacks when missing.
    for kind, name in (("serif", T.SERIF), ("sans", T.SANS), ("mono", T.MONO)):
        if not _loaded[kind]:
            qss = qss.replace(f'"{name}"', f'"{family(kind)}"')
    return qss


class _KeyboardFocusOnly(QObject):
    """D13: buttons take focus from the keyboard (Tab) only, so a focus ring never follows a mouse click."""

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Polish:
            if isinstance(obj, QAbstractButton) and obj.focusPolicy() != Qt.NoFocus:
                obj.setFocusPolicy(Qt.TabFocus)
            if isinstance(obj, QAbstractSpinBox) and obj.lineEdit() is not None:
                obj.lineEdit().setTextMargins(10, 0, 0, 0)   # H2: the style sheet padding does not reach the number
            if isinstance(obj, QWidget) and obj.font().family() == T.MONO:
                f = obj.font()
                if f.featureValue(QFont.Tag("liga")) != 0:      # H7: no ligature in JetBrains Mono anywhere
                    obj.setFont(no_ligatures(f))
        return False


_filter = None


def apply(app) -> None:
    global _filter
    app.setStyle("Fusion")
    load_fonts()
    app.setFont(font("sans", 14))
    app.setStyleSheet(stylesheet())
    if _filter is None:
        _filter = _KeyboardFocusOnly()
        app.installEventFilter(_filter)


@lru_cache(maxsize=512)
def _svg_pixmap(path: str, colour: str, w: int, h: int, dpr: float) -> QPixmap:
    data = Path(path).read_text(encoding="utf-8").replace("currentColor", colour)
    renderer = QSvgRenderer(QByteArray(data.encode("utf-8")))
    img = QImage(int(w * dpr), int(h * dpr), QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    renderer.render(p, QRectF(0, 0, w * dpr, h * dpr))
    p.end()
    pm = QPixmap.fromImage(img)
    pm.setDevicePixelRatio(dpr)
    return pm


def _dpr() -> float:
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication.instance()
    return max(2.0, float(app.devicePixelRatio())) if app else 2.0


def icon_pixmap(name: str, colour: str = T.PRIMARY, size: int = 18) -> QPixmap:
    return _svg_pixmap(str(ICON_DIR / f"{name}.svg"), colour, size, size, _dpr())


def icon(name: str, colour: str = T.PRIMARY, size: int = 18) -> QIcon:
    ic = QIcon()
    ic.addPixmap(icon_pixmap(name, colour, size), QIcon.Normal)
    ic.addPixmap(icon_pixmap(name, T.OFF_LINE, size), QIcon.Disabled)
    return ic


def flag_pixmap(flag: str, w: int = 30, h: int = 20) -> QPixmap:
    return _svg_pixmap(str(FLAG_DIR / f"{flag}.svg"), T.TEXT, w, h, _dpr())


def logo_pixmap(size: int, mark: bool = True) -> QPixmap:
    pm = QPixmap(str(ASSET_DIR / ("emometria_mark.png" if mark else "emometria_logo.png")))
    dpr = _dpr()
    pm = pm.scaled(QSize(int(size * dpr), int(size * dpr)), Qt.KeepAspectRatio, Qt.SmoothTransformation)
    pm.setDevicePixelRatio(dpr)
    return pm


def colour(hex_colour: str, alpha: int = 255) -> QColor:
    c = QColor(hex_colour)
    c.setAlpha(alpha)
    return c
