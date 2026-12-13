"""
Emometria 1.1 design tokens: the single source of every colour, type family and
size used by the interface and by the charts (docs/ui/UI_REDESIGN_SPEC.md Section 4.1).

No other module contains a colour literal; a test scans the sources. The core
tokens are those of the specification table. The supporting tints are the
lighter and darker steps of the same hues that the approved mock-ups use for
borders, tracks and text on dark bands (docs/ui/DECISIONS_LOG.md).
"""

# ---------------------------------------------------------------------------
# Core tokens (specification Section 4.1)
# ---------------------------------------------------------------------------
INK = "#041E42"            # navigation rail, dark hero bands, headings
PRIMARY = "#08376F"        # primary outline buttons, links, done, positive effects
PRIMARY_SOFT = "#EAF0F8"   # content tint, done cells
ACCENT = "#F07833"         # the one main action per screen, active step, running, negative effects
ACCENT_SOFT = "#FDE7D8"    # cue tint, running cells, paid mode
ACCENT_TEXT = "#7A3208"    # text on accent-soft
ACCENT_TEXT_ON_WHITE = "#B84E15"
ACCENT_ON_DARK = "#F4A16D"  # orange text on ink
GROUND = "#F3F5F8"         # window background
CARD = "#FFFFFF"
CARD_BORDER = "#E1E6EE"
LINE = "#C3CDDD"           # control borders
HAIRLINE = "#E6EAF1"
TEXT = "#14233B"
MUTED = "#51607A"
NEUTRAL_SOFT = "#F1F3F7"   # wrapper tint, queued cells
RAMP = ("#AFC3E0", "#7C9CCB", "#3F6AA8", "#08376F")  # ordered conditions C1 to C4
WHITE = "#FFFFFF"

# ---------------------------------------------------------------------------
# Supporting tints from the approved mock-ups (same hues as the core tokens)
# ---------------------------------------------------------------------------
# On ink (rail and dark bands)
INK_RAISED = "#0B2C5A"       # panels and inputs on ink
INK_ACTIVE = "#11396C"       # active rail item
INK_LINE = "#23467A"         # dividers and tracks on ink
INK_LINE_STRONG = "#3A5C8E"  # input border on ink
INK_ROW = "#0A3466"          # list rows on ink
INK_ROW_LINE = "#2A4C7C"
ON_INK_TEXT = "#DCE6F4"      # body text on ink
ON_INK_MUTED = "#C9D6EA"     # secondary text on ink, inactive rail item
ON_INK_SUBTLE = "#AFC1DC"    # small caps on ink, done segments
ON_INK_LABEL = "#B7C7DF"     # labels on ink
ON_INK_GROUP = "#8FA6C8"     # rail group labels
ON_INK_FAINT = "#C6D4E8"
ON_INK_RING = "#5C7AA6"      # inactive step ring
# On white and ground
SELECTED_BG = "#F5F8FC"      # selected card
SOFT_LINE = "#D5DDEA"        # card outline, pill outline
OFF_LINE = "#9AA8BF"         # "left out" outline, empty radio ring
PRIMARY_TINT = "#E3EAF4"     # free tags, tracks
PRIMARY_TINT_2 = "#DCE6F4"   # saved chip
TRACK = "#EEF1F6"            # bar tracks
NEUTRAL_LINE = "#DDE3EC"     # wrapper outline, queued track
NEUTRAL_BAR = "#C9D2E0"      # queued bar
NEUTRAL_CHIP = "#DCE3EE"     # neutral chip
CONTENT_LINE = "#C9D6EA"     # content outline, done track
CUE_LINE = "#F8CDB0"         # cue outline, running track
ACCENT_PALE = "#FDF1E8"      # notes and running activity row
ACCENT_CHIP = "#FBD5BC"      # running chip
HAIRLINE_2 = "#E3E8F0"

# Shadows (the mock-ups' soft card shadow, as RGBA tuples of INK)
SHADOW_RGBA = (4, 30, 66, 18)

# ---------------------------------------------------------------------------
# Type (Section 4.1)
# ---------------------------------------------------------------------------
SERIF = "Source Serif 4"
SANS = "Inter"
MONO = "JetBrains Mono"
SERIF_FALLBACK = "Georgia"
SANS_FALLBACK = ""          # the system sans
MONO_FALLBACK = ""          # the system monospace

SIZE_SCREEN_TITLE = 36
SIZE_CARD_TITLE = 21
SIZE_BODY = 14
SIZE_BODY_LARGE = 14.5
SIZE_SMALL = 12.5
SIZE_CAPS = 12

# Geometry
RAIL_WIDTH = 232
RADIUS_CARD = 16
RADIUS_CONTROL = 10
CONTROL_HEIGHT = 44
WINDOW_MIN = (1180, 760)
WINDOW_DEFAULT = (1360, 900)

# ---------------------------------------------------------------------------
# Semantic groups used by several screens
# ---------------------------------------------------------------------------
CELL_STATES = {
    # state: (background, text, bar, track)
    "Done": (PRIMARY_SOFT, PRIMARY, PRIMARY, CONTENT_LINE),
    "Running": (ACCENT_SOFT, ACCENT_TEXT, ACCENT, CUE_LINE),
    "Queued": (NEUTRAL_SOFT, MUTED, NEUTRAL_BAR, NEUTRAL_LINE),
    "Incomplete": (CARD, PRIMARY, RAMP[2], NEUTRAL_LINE),
    "Failed": (ACCENT_PALE, ACCENT_TEXT, ACCENT_TEXT_ON_WHITE, CUE_LINE),
    "Paused": (ACCENT_PALE, ACCENT_TEXT, ACCENT, CUE_LINE),
}

ACTIVITY_CHIPS = {
    # word: (row background, chip background, chip text)
    "RUNNING": (ACCENT_PALE, ACCENT_CHIP, ACCENT_TEXT),
    "WAITED": (GROUND, NEUTRAL_CHIP, TEXT),
    "RETRIED": (GROUND, NEUTRAL_CHIP, TEXT),
    "SAVED": (GROUND, PRIMARY_TINT_2, PRIMARY),
    "DONE": (GROUND, PRIMARY_TINT_2, PRIMARY),
    "STARTED": (GROUND, PRIMARY_TINT_2, PRIMARY),
    "SKIPPED": (GROUND, NEUTRAL_CHIP, TEXT),
    "PAUSED": (ACCENT_PALE, ACCENT_CHIP, ACCENT_TEXT),
    "FAILED": (ACCENT_PALE, ACCENT_CHIP, ACCENT_TEXT),
    "STOPPED": (GROUND, NEUTRAL_CHIP, TEXT),
    "RESUMED": (GROUND, PRIMARY_TINT_2, PRIMARY),
}

PROMPT_KINDS = {
    # kind: (background, outline, chip background, chip text)
    "wrapper": (NEUTRAL_SOFT, NEUTRAL_LINE, NEUTRAL_LINE, TEXT),
    "bridge": (CARD, LINE, CARD, MUTED),
    "content": (PRIMARY_SOFT, CONTENT_LINE, PRIMARY, WHITE),
    "cue": (ACCENT_SOFT, CUE_LINE, ACCENT, INK),
    "donor": (PRIMARY_SOFT, PRIMARY, CARD, PRIMARY),
    "text": (CARD, HAIRLINE, NEUTRAL_SOFT, MUTED),
}

# Rail step states (Section 4.3): (bar segment, number ring, number fill, number text)
STEP_SEGMENT = {
    "done": ON_INK_SUBTLE,
    "active": ACCENT,
    "attention": ACCENT_ON_DARK,
    "todo": INK_LINE,
    "not_needed": INK_LINE,
}

# Chart colours (ui/chart_style.py)
CHART_TEXT = TEXT
CHART_MUTED = MUTED
CHART_GRID = HAIRLINE
CHART_AXIS = LINE
CHART_POSITIVE = PRIMARY
CHART_NEGATIVE = ACCENT
CHART_NEUTRAL = OFF_LINE
# Models (house standard version 4, Section 1): up to three, in the fixed order, each with its own marker;
# the lightest carries an outline.
MODEL_SERIES = (INK, RAMP[2], RAMP[0])
MODEL_OUTLINE = (INK, RAMP[2], RAMP[1])
MODEL_MARKERS = ("o", "s", "^")
# Series palette for unordered categories (contexts, models, emotions): the
# ramp and accent hues of the logo, in an order that keeps neighbours distinct.
SERIES = (PRIMARY, ACCENT, RAMP[1], ACCENT_TEXT_ON_WHITE, INK, RAMP[0], ACCENT_ON_DARK, RAMP[2])
# Sequential map for heatmaps (white to primary) and diverging map (accent to primary)
SEQUENTIAL = (WHITE, PRIMARY_SOFT, RAMP[0], RAMP[1], RAMP[2], PRIMARY, INK)
DIVERGING = (ACCENT_TEXT, ACCENT, ACCENT_ON_DARK, ACCENT_SOFT, WHITE, PRIMARY_SOFT, RAMP[1], RAMP[2], PRIMARY)


def rgba(hex_colour: str, alpha: float) -> str:
    """CSS rgba() string for a token colour with transparency (Qt style sheets)."""
    h = hex_colour.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def stylesheet(icon_dir: str = "") -> str:
    """The application style sheet, generated from the tokens. icon_dir: absolute folder of ui/icons."""
    return f"""
* {{ color: {TEXT}; }}
QMainWindow, QWidget#page, QScrollArea#pageScroll, QWidget#pageBody {{ background: {GROUND}; }}
QScrollArea {{ border: none; background: transparent; }}
QToolTip {{ background: {INK}; color: {WHITE}; border: 1px solid {INK_LINE}; padding: 6px 8px; border-radius: 6px; }}

QFrame#card, QFrame[look="card"] {{ background: {CARD}; border: 1px solid {CARD_BORDER}; border-radius: {RADIUS_CARD}px; }}
QFrame#band, QFrame[look="band"] {{ background: {INK}; border: none; border-radius: 20px; }}
QFrame#bandSmall, QFrame[look="bandSmall"] {{ background: {INK}; border: none; border-radius: 14px; }}
QFrame#bandRaised {{ background: {INK_RAISED}; border: 1px solid {INK_LINE}; border-radius: 14px; }}
QFrame#bandRow {{ background: {INK_ROW}; border: 1px solid {INK_ROW_LINE}; border-radius: 10px; }}
QFrame#note {{ background: {ACCENT_PALE}; border: none; border-radius: 10px; }}
QFrame#noteInfo {{ background: {PRIMARY_SOFT}; border: none; border-radius: 10px; }}
QFrame#quote {{ background: {GROUND}; border: none; border-radius: 10px; }}
QFrame#empty {{ background: transparent; border: 1.5px dashed {LINE}; border-radius: 12px; }}
QFrame#hairline {{ background: {HAIRLINE}; border: none; max-height: 1px; min-height: 1px; }}
QFrame#hairlineDark {{ background: {INK_LINE}; border: none; max-width: 1px; min-width: 1px; }}
QFrame#rowTint {{ background: {GROUND}; border: none; border-radius: 10px; }}

QLabel {{ background: transparent; }}
QLabel[role="caps"] {{ color: {MUTED}; font-size: {SIZE_CAPS}px; font-weight: 600; letter-spacing: 0.8px; }}
QLabel[role="capsAccent"] {{ color: {ACCENT_TEXT_ON_WHITE}; font-size: {SIZE_CAPS}px; font-weight: 600; letter-spacing: 1.2px; }}
QLabel[role="muted"] {{ color: {MUTED}; }}
QLabel[role="onInk"] {{ color: {ON_INK_TEXT}; }}
QLabel[role="onInkMuted"] {{ color: {ON_INK_MUTED}; }}
QLabel[role="onInkLabel"] {{ color: {ON_INK_LABEL}; font-size: {SIZE_CAPS}px; font-weight: 600; letter-spacing: 0.8px; }}
QLabel[role="onInkAccent"] {{ color: {ACCENT_ON_DARK}; }}
QLabel[role="white"] {{ color: {WHITE}; }}
QLabel[role="link"] {{ color: {PRIMARY}; }}

QPushButton {{ font-size: 14px; font-weight: 600; border-radius: {RADIUS_CONTROL}px; min-height: {CONTROL_HEIGHT}px; padding: 0 16px; }}
QPushButton[kind="accent"] {{ background: {ACCENT}; color: {INK}; border: none; font-weight: 700; border-radius: 12px; }}
QPushButton[kind="accent"]:hover {{ background: {ACCENT_ON_DARK}; }}
QPushButton[kind="accent"]:disabled {{ background: {ACCENT_SOFT}; color: {MUTED}; }}
QPushButton[kind="outline"] {{ background: {CARD}; color: {PRIMARY}; border: 1.5px solid {PRIMARY}; }}
QPushButton[kind="outline"]:hover {{ background: {PRIMARY_SOFT}; }}
QPushButton[kind="outline"]:disabled {{ color: {OFF_LINE}; border-color: {LINE}; }}
QPushButton[kind="solid"] {{ background: {PRIMARY}; color: {WHITE}; border: none; }}
QPushButton[kind="solid"]:hover {{ background: {INK}; }}
QPushButton[kind="solid"]:disabled {{ background: {LINE}; color: {WHITE}; }}
QPushButton[kind="quiet"] {{ background: {CARD}; color: {PRIMARY}; border: 1.5px solid {LINE}; font-size: 13.5px; padding: 0 14px; }}
QPushButton[kind="icon"] {{ background: {CARD}; border: 1.5px solid {LINE}; padding: 0; min-height: 0; }}
QPushButton[kind="quiet"]:hover {{ border-color: {PRIMARY}; }}
QPushButton[kind="quiet"]:disabled {{ color: {OFF_LINE}; }}
QPushButton[kind="quiet"]::menu-indicator {{ image: none; width: 0; }}
QPushButton[kind="segment"] {{ background: {CARD}; color: {PRIMARY}; border: none; border-radius: 0; padding: 0 16px; }}
QPushButton[kind="segment"]:checked {{ background: {PRIMARY}; color: {WHITE}; }}
QPushButton[kind="segment"]:disabled {{ color: {OFF_LINE}; }}
QPushButton[kind="chip"] {{ background: {CARD}; color: {TEXT}; border: 1.5px solid {LINE}; border-radius: 10px; font-family: "{MONO}"; font-weight: 500; font-size: 13.5px; padding: 0 10px; min-width: 26px; }}
QPushButton[kind="chip"]:checked {{ background: {ACCENT}; color: {INK}; border-color: {ACCENT}; }}
QPushButton[kind="chip"]:disabled {{ color: {OFF_LINE}; border-color: {HAIRLINE}; }}
QPushButton[kind="context"] {{ background: {CARD}; color: {TEXT}; border: 1.5px solid {LINE}; border-radius: 12px; text-align: left; padding: 0 14px 0 10px; min-height: 46px; }}
QPushButton[kind="context"]:checked {{ background: {INK}; color: {WHITE}; border-color: {INK}; }}
QPushButton[kind="onInk"] {{ background: transparent; color: {ON_INK_TEXT}; border: 1.5px solid {INK_LINE_STRONG}; }}
QPushButton[kind="onInk"]:hover {{ border-color: {ON_INK_SUBTLE}; }}
QPushButton:focus {{ outline: none; }}
QPushButton[kind="outline"]:focus, QPushButton[kind="quiet"]:focus, QPushButton[kind="chip"]:focus,
QPushButton[kind="context"]:focus, QPushButton[kind="segment"]:focus {{ border: 2px solid {ACCENT}; }}
QPushButton[kind="accent"]:focus, QPushButton[kind="solid"]:focus {{ border: 2px solid {INK}; }}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background: {CARD}; border: 1px solid {LINE}; border-radius: {RADIUS_CONTROL}px;
    min-height: {CONTROL_HEIGHT - 2}px; padding: 0 12px; font-size: 14px; color: {TEXT};
    selection-background-color: {PRIMARY}; selection-color: {WHITE};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border: 2px solid {PRIMARY}; }}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{ background: {NEUTRAL_SOFT}; color: {MUTED}; }}
QLineEdit[mono="true"], QComboBox[mono="true"] {{ font-family: "{MONO}"; font-size: 13.5px; }}
QComboBox::drop-down {{ border: none; width: 30px; }}
QComboBox::down-arrow {{ image: url({icon_dir}/chevron-down-primary.svg); width: 14px; height: 14px; }}
QComboBox[onInk="true"]::down-arrow {{ image: url({icon_dir}/chevron-down-white.svg); }}
QComboBox QAbstractItemView {{ background: {CARD}; border: 1px solid {LINE}; selection-background-color: {PRIMARY_SOFT}; selection-color: {TEXT}; outline: none; }}
QComboBox[onInk="true"] {{ background: {INK_RAISED}; border: 1px solid {INK_LINE_STRONG}; color: {WHITE}; min-height: 44px; }}
QSpinBox, QDoubleSpinBox {{ padding-left: 12px; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 18px; border: none; }}

QCheckBox {{ font-size: 14px; color: {TEXT}; spacing: 10px; min-height: 36px; }}
QCheckBox::indicator {{ width: 18px; height: 18px; border: 1.5px solid {OFF_LINE}; border-radius: 4px; background: {CARD}; }}
QCheckBox::indicator:checked {{ background: {PRIMARY}; border-color: {PRIMARY}; image: url({icon_dir}/check-white.svg); }}
QCheckBox::indicator:disabled {{ background: {NEUTRAL_SOFT}; border-color: {LINE}; }}
QCheckBox::indicator:checked:disabled {{ background: {MUTED}; border-color: {MUTED}; image: url({icon_dir}/check-white.svg); }}
QCheckBox:focus {{ color: {INK}; }}
QCheckBox[onInk="true"] {{ color: {ON_INK_TEXT}; }}

QPlainTextEdit, QTextEdit, QTextBrowser {{ background: {CARD}; border: 1px solid {LINE}; border-radius: {RADIUS_CONTROL}px; padding: 8px; font-size: 13.5px; color: {TEXT}; selection-background-color: {PRIMARY}; selection-color: {WHITE}; }}
QPlainTextEdit[mono="true"], QTextEdit[mono="true"] {{ font-family: "{MONO}"; font-size: 12.5px; }}
QTextBrowser[flat="true"] {{ border: none; padding: 0; background: transparent; }}

QTableWidget, QTableView {{ background: {CARD}; border: none; gridline-color: {HAIRLINE}; font-size: 13px; selection-background-color: {PRIMARY_SOFT}; selection-color: {TEXT}; }}
QHeaderView::section {{ background: {CARD}; color: {MUTED}; border: none; border-bottom: 2px solid {INK}; padding: 6px 12px; font-weight: 600; font-size: 12px; }}
QTableWidget::item, QTableView::item {{ padding: 2px 12px; border-bottom: 1px solid {HAIRLINE}; }}

QProgressBar {{ background: {PRIMARY_TINT}; border: none; border-radius: 4px; max-height: 8px; min-height: 8px; text-align: center; color: transparent; }}
QProgressBar::chunk {{ background: {PRIMARY}; border-radius: 4px; }}
QProgressBar[tone="accent"]::chunk {{ background: {ACCENT}; }}
QProgressBar[tone="onInk"] {{ background: {INK_LINE}; max-height: 6px; min-height: 6px; border-radius: 3px; }}
QProgressBar[tone="onInk"]::chunk {{ background: {ACCENT}; border-radius: 3px; }}

QMenu {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 8px; padding: 4px; }}
QMenu::item {{ padding: 8px 18px; border-radius: 6px; color: {TEXT}; }}
QMenu::item:selected {{ background: {PRIMARY_SOFT}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {LINE}; border-radius: 4px; min-height: 30px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {LINE}; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QDialog {{ background: {GROUND}; }}
QMessageBox {{ background: {CARD}; }}
QMessageBox QLabel {{ font-size: 14px; }}
QProgressDialog {{ background: {CARD}; }}

QTabBar::tab {{ background: {CARD}; color: {PRIMARY}; border: 1.5px solid {PRIMARY}; padding: 10px 16px; font-weight: 600; }}
QTabBar::tab:selected {{ background: {PRIMARY}; color: {WHITE}; }}
"""
