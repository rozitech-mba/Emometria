"""
One chart style for every chart of the interface and of the exports
(specification Section 6.4): built from ui/tokens.py; fonts as the interface;
thin marks, 2 px lines, rounded bar tops, recessive grid and axes, direct value
labels, a legend whenever there are two or more series, text in ink or muted
only, never two y-axes. No Qt: matplotlib Figure objects only, so the exports
and export_bundle.py can use it without a window.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg", force=False)
from matplotlib import font_manager  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from ui import tokens as T  # noqa: E402

FONT_DIR = Path(__file__).resolve().parent / "fonts"
_fonts = {"sans": "DejaVu Sans", "serif": "DejaVu Serif", "mono": "DejaVu Sans Mono"}
_registered = False

PX = 1 / 72  # one CSS pixel in points at 72 dpi (the interface sizes)


def register_fonts():
    global _registered
    if _registered:
        return _fonts
    for kind, folder, family in (("sans", "Inter", T.SANS), ("serif", "SourceSerif4", T.SERIF),
                                 ("mono", "JetBrainsMono", T.MONO)):
        files = sorted((FONT_DIR / folder).glob("*.ttf"))
        for f in files:
            try:
                font_manager.fontManager.addfont(str(f))
            except (OSError, RuntimeError):
                continue
        names = {font_manager.FontProperties(fname=str(f)).get_name() for f in files} if files else set()
        if family in names:
            _fonts[kind] = family
    _registered = True
    return _fonts


def rc() -> dict:
    f = register_fonts()
    return {
        "font.family": "sans-serif",
        "font.sans-serif": [f["sans"], "DejaVu Sans"],
        "font.size": 9.5,
        "text.color": T.TEXT,
        "axes.labelcolor": T.MUTED,
        "axes.edgecolor": T.CHART_AXIS,
        "axes.linewidth": 0.8,
        "axes.titlesize": 10.5,
        "axes.titleweight": "semibold",
        "axes.titlecolor": T.INK,
        "axes.titlelocation": "left",
        "axes.titlepad": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": T.CHART_GRID,
        "grid.linewidth": 0.7,
        "xtick.color": T.MUTED,
        "ytick.color": T.MUTED,
        "xtick.labelcolor": T.MUTED,
        "ytick.labelcolor": T.MUTED,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.frameon": False,
        "legend.fontsize": 8.5,
        "legend.labelcolor": T.TEXT,
        "lines.linewidth": 2.0,
        "lines.markersize": 5,
        "figure.facecolor": T.WHITE,
        "axes.facecolor": T.WHITE,
        "savefig.facecolor": T.WHITE,
        "svg.hashsalt": "emometria",
        "svg.fonttype": "path",
        "pdf.fonttype": 42,
    }


def figure(width_px: float = 760, height_px: float = 340) -> Figure:
    """A figure sized in interface pixels; constrained layout keeps labels inside."""
    with matplotlib.rc_context(rc()):
        fig = Figure(figsize=(width_px / 96, height_px / 96), dpi=96, layout="constrained")
    fig._emometria_rc = rc()
    return fig


def apply(fig: Figure):
    """Re-apply the style to every axes of a figure (axes made outside rc_context)."""
    for ax in fig.axes:
        style_axes(ax)


def subplots(fig: Figure, nrows=1, ncols=1, **kw):
    with matplotlib.rc_context(rc()):
        axes = fig.subplots(nrows, ncols, squeeze=False, **kw)
    for ax in axes.flat:
        style_axes(ax)
    return axes


def style_axes(ax, grid_axis: str = "y"):
    ax.set_facecolor(T.WHITE)
    ax.title.set_horizontalalignment("left")
    ax.title.set_x(0.0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(T.CHART_AXIS)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=T.MUTED, labelcolor=T.MUTED, length=0, labelsize=8.5)
    ax.grid(False)
    if grid_axis:
        ax.grid(True, axis=grid_axis, color=T.CHART_GRID, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.title.set_color(T.INK)
    ax.xaxis.label.set_color(T.MUTED)
    ax.yaxis.label.set_color(T.MUTED)


def axes_px(ax):
    """Width and height of an axes in pixels at 96 dpi, from its position (no renderer, so deterministic)."""
    root = ax.get_figure(root=True) if "root" in ax.get_figure.__code__.co_varnames else ax.figure
    while hasattr(root, "figure") and root.figure is not root and root.figure is not None:
        root = root.figure
    pos = ax.get_position()
    return max(1.0, pos.width * root.get_figwidth() * 96), max(1.0, pos.height * root.get_figheight() * 96)


def rounded_bars(ax, bars, radius_px: float = 3.0, horizontal: bool = False):
    """Give bars rounded outer ends (tops, or right/left ends of horizontal bars); the base stays square.

    Call after the axis limits are set; the radius is in screen pixels so that rounding
    looks the same on both axes.
    """
    from matplotlib.patches import Rectangle
    w_px, h_px = axes_px(ax)
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    dx = abs(x1 - x0) / w_px
    dy = abs(y1 - y0) / h_px
    out = []
    for b in bars:
        x, y, w, h = b.get_x(), b.get_y(), b.get_width(), b.get_height()
        colour, z = b.get_facecolor(), b.get_zorder()
        if w == 0 or h == 0:
            continue
        b.set_visible(False)
        if horizontal:
            r = min(radius_px * dx, abs(w) / 2, abs(h) / 2 / (dy / dx) if dy else abs(w))
            ax.add_patch(FancyBboxPatch((min(x, x + w), y), abs(w), h, boxstyle=f"round,pad=0,rounding_size={r}",
                                        mutation_aspect=dy / dx, linewidth=0.4, edgecolor=colour, facecolor=colour, zorder=z))
            half = abs(w) / 2
            base_x = x if w > 0 else x - half
            ax.add_patch(Rectangle((base_x, y), half, h, linewidth=0.4, edgecolor=colour, facecolor=colour, zorder=z))
        else:
            r = min(radius_px * dx, abs(w) / 2)
            ax.add_patch(FancyBboxPatch((x, min(y, y + h)), w, abs(h), boxstyle=f"round,pad=0,rounding_size={r}",
                                        mutation_aspect=dy / dx, linewidth=0.4, edgecolor=colour, facecolor=colour, zorder=z))
            half = abs(h) / 2
            base_y = y if h > 0 else y - half
            ax.add_patch(Rectangle((x, base_y), w, half, linewidth=0.4, edgecolor=colour, facecolor=colour, zorder=z))
        out.append(b)
    return out


def bar_labels(ax, bars, values, fmt="{:.1f}", inside=False, colour=T.TEXT, size=8, offset=3):
    for b, v in zip(bars, values):
        if v is None:
            continue
        h = b.get_height()
        x = b.get_x() + b.get_width() / 2
        va = "bottom" if h >= 0 else "top"
        ax.annotate(fmt.format(v), (x, h if not inside else h / 2), xytext=(0, offset if h >= 0 else -offset),
                    textcoords="offset points", ha="center", va=va, fontsize=size, color=colour)


def _proxies(handles):
    """Legend keys for bars drawn with rounded tops (the original rectangles are hidden)."""
    from matplotlib.patches import Patch, Rectangle
    out = []
    for h in handles:
        if isinstance(h, Rectangle) or (hasattr(h, "patches") and h.patches):
            src = h if isinstance(h, Rectangle) else h.patches[0]
            out.append(Patch(facecolor=src.get_facecolor(), linewidth=0))
        else:
            out.append(h)
    return out


def legend(ax_or_fig, handles=None, labels=None, loc="upper left", ncol=None, outside=True, **kw):
    """A legend above the axes (outside the plotting area), shown only for two or more series."""
    if handles is None:
        handles, labels = ax_or_fig.get_legend_handles_labels()
    if handles is None or len(handles) < 2:
        return None
    handles = _proxies(handles)
    if ncol is None and hasattr(ax_or_fig, "get_window_extent"):
        # As many columns as fit in the axes width, so the legend never squeezes the plot.
        width = axes_px(ax_or_fig)[0]
        entry = max(len(str(l)) for l in labels) * 5.6 + 26
        ncol = max(1, min(len(handles), int(width // entry)))
    args = {"frameon": False, "fontsize": 8.5, "labelcolor": T.TEXT, "ncol": ncol or min(len(handles), 6),
            "handlelength": 1.0, "handleheight": 0.9, "columnspacing": 1.2}
    args.update(kw)
    if outside and hasattr(ax_or_fig, "transAxes"):
        return ax_or_fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0, 1.01), borderaxespad=0.2, **args)
    return ax_or_fig.legend(handles, labels, loc=loc, **args)


def fig_legend(fig, handles, labels, ncol=None):
    """A legend for a multi-panel chart, above the panels."""
    handles = _proxies(handles)
    return fig.legend(handles, labels, loc="outside upper center", ncol=ncol or min(len(handles), 6), frameon=False,
                      fontsize=8.5, handlelength=1.0, labelcolor=T.TEXT)


def contexts_palette(n: int = 6):
    """Six context colours from the logo's hues, without ink (ink marks the pooled line)."""
    pal = (T.PRIMARY, T.ACCENT, T.RAMP[1], T.ACCENT_TEXT_ON_WHITE, T.RAMP[2], T.ACCENT_ON_DARK)
    return [pal[i % len(pal)] for i in range(n)]


MARKERS = ("o", "s", "D", "^", "v", "P", "X")


def fmt_p(p) -> str:
    if p is None:
        return "n/a"
    return "p < .001" if p < 0.001 else f"p = {p:.3f}"


def ramp(n: int):
    """Colours for ordered conditions (C1 to C4 and similar ordered series)."""
    return [T.RAMP[min(i, 3)] for i in range(n)] if n <= 4 else [T.RAMP[i * 3 // max(n - 1, 1)] for i in range(n)]


def series(n: int):
    """Colours for unordered categories (contexts, models)."""
    return [T.SERIES[i % len(T.SERIES)] for i in range(n)]


def sequential_cmap():
    return LinearSegmentedColormap.from_list("emometria_seq", list(T.SEQUENTIAL))


def diverging_cmap():
    return LinearSegmentedColormap.from_list("emometria_div", list(T.DIVERGING))


def diverging_norm(vmax: float):
    vmax = max(abs(vmax), 1e-9)
    return TwoSlopeNorm(vmin=-vmax, vcenter=0.0, vmax=vmax)


def text_on(value_fraction: float) -> str:
    """Ink or white text on a heatmap cell (never a series colour)."""
    return T.WHITE if value_fraction > 0.55 else T.INK


def pct_axis(ax, top=1.0):
    from matplotlib.ticker import PercentFormatter
    ax.set_ylim(0, top)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))


# ---------------------------------------------------------------------------
# Export: PNG (300 dpi), SVG, PDF, with title, subtitle and source line inside
# ---------------------------------------------------------------------------
def export(draw, path, fmt: str, title: str, subtitle: str = "", source: str = "", width_px=900, height_px=420,
           png_dpi: int = 300):
    """Draw a chart into a fresh figure with its card title, subtitle and source line, and save it.

    The figure has three stacked sub-figures (title, chart, source line), so legends and
    panel titles of the chart can never cover the title. draw(fig) draws the chart into the
    middle one. The output is deterministic for the same data (fixed SVG salt, no dates).
    """
    path = Path(path)
    _fresh_text_metrics()
    head = 70 if subtitle else 46
    foot = 24
    total = head + height_px + foot
    f = register_fonts()
    with matplotlib.rc_context(rc()):
        fig = Figure(figsize=(width_px / 96, total / 96), dpi=96, layout="constrained")
        top, main, bottom = fig.subfigures(3, 1, height_ratios=[head, height_px, foot], hspace=0)
        for sf in (top, main, bottom):
            sf.set_facecolor(T.WHITE)
        top.text(0.012, 1 - 12 / head, title, ha="left", va="top", fontsize=14, color=T.INK,
                 fontweight="semibold", family=f["serif"])
        if subtitle:
            top.text(0.012, 1 - 38 / head, subtitle, ha="left", va="top", fontsize=9.5, color=T.MUTED,
                     family=f["sans"])
        if source:
            bottom.text(0.012, 0.3, source, ha="left", va="bottom", fontsize=7.5, color=T.MUTED, family=f["sans"])
        draw(main)
        apply_fonts(fig)
        meta = {"png": {"Software": None}, "svg": {"Date": None, "Creator": None},
                "pdf": {"CreationDate": None, "Creator": None, "Producer": None}}[fmt]
        fig.savefig(path, format=fmt, dpi=png_dpi if fmt == "png" else 96, metadata=meta)
    if fmt == "svg":
        _stable_svg_ids(path)
    return path


def _stable_svg_ids(path: Path):
    """matplotlib derives clip-path ids partly from object identity; number them in order instead."""
    import re
    text = Path(path).read_text(encoding="utf-8")
    ids = []
    for m in re.finditer(r'id="(p[0-9a-f]{10})"', text):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    for i, old in enumerate(ids, start=1):
        text = text.replace(old, f"clip{i:04d}")
    Path(path).write_text(text, encoding="utf-8")


def _fresh_text_metrics():
    """Make text measurement independent of earlier figures.

    matplotlib caches text metrics per renderer in a WeakKeyDictionary; when an old
    renderer is collected late and a new one is created at the same address, the new
    figure can be laid out with stale metrics (of another dpi). Collecting garbage and
    clearing the cache first makes every export depend on its own content only.
    """
    import gc
    import matplotlib.text as mtext
    gc.collect()
    fn = getattr(mtext, "_get_text_metrics_function", None)
    defaults = getattr(fn, "__defaults__", None) or ()
    for d in defaults:
        if hasattr(d, "clear"):
            d.clear()
    from matplotlib import font_manager as fm
    if hasattr(fm, "_get_font") and hasattr(fm._get_font, "cache_clear"):
        fm._get_font.cache_clear()   # font objects keep size state between figures


def apply_fonts(fig):
    """Set the interface sans family on every text of a figure that has no explicit family."""
    f = register_fonts()
    for t in fig.findobj(match=lambda o: hasattr(o, "get_fontfamily") and hasattr(o, "set_fontfamily")):
        try:
            fam = t.get_fontfamily()
        except Exception:  # noqa: BLE001
            continue
        if fam and fam[0] in ("sans-serif", "DejaVu Sans"):
            t.set_fontfamily(f["sans"])
