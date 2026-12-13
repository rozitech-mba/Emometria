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
            ax.add_patch(Rectangle((base_x, y), half, h, linewidth=0, facecolor=colour, zorder=z))
        else:
            r = min(radius_px * dx, abs(w) / 2)
            ax.add_patch(FancyBboxPatch((x, min(y, y + h)), w, abs(h), boxstyle=f"round,pad=0,rounding_size={r}",
                                        mutation_aspect=dy / dx, linewidth=0.4, edgecolor=colour, facecolor=colour, zorder=z))
            half = abs(h) / 2
            base_y = y if h > 0 else y - half
            ax.add_patch(Rectangle((x, base_y), w, half, linewidth=0, facecolor=colour, zorder=z))
        out.append(b)
    return out


def bar_labels(ax, bars, values, fmt, inside=False, colour=T.TEXT, size=8, offset=3, rotation=0):
    """Value labels on bars; fmt is a function of ui.format (every number passes through it)."""
    out = []
    for b, v in zip(bars, values):
        if v is None:
            continue
        h = b.get_height()
        x = b.get_x() + b.get_width() / 2
        va = "bottom" if h >= 0 else "top"
        t = ax.annotate(fmt(v), (x, h if not inside else h / 2), xytext=(0, offset if h >= 0 else -offset),
                        textcoords="offset points", ha="center", va="center" if inside else va, fontsize=size,
                        color=colour, rotation=rotation)
        if inside:
            t.set_gid("inside")
        out.append(t)
    return out


def end_labels(ax, items, min_gap_pt: float = 10.0, x_offset_pt: float = 8.0, size: float = 7.5):
    """Labels at the end of lines, moved apart vertically so that no two touch (items: [(x, y, text)])."""
    if not items:
        return []
    fig = ax.figure
    fig.canvas.draw() if fig.canvas is not None and hasattr(fig.canvas, "draw") else None
    to_disp = ax.transData.transform
    pts = sorted(((to_disp((x, y))[1], x, y, t) for x, y, t in items))
    scale = fig.dpi / 72.0
    placed = []
    for yd, x, y, t in pts:
        if placed and yd - placed[-1][0] < min_gap_pt * scale:
            yd = placed[-1][0] + min_gap_pt * scale
        placed.append((yd, x, y, t))
    out = []
    for yd, x, y, t in placed:
        out.append(ax.annotate(t, (x, y), xytext=(x_offset_pt, (yd - to_disp((x, y))[1]) / scale),
                               textcoords="offset points", va="center", fontsize=size, color=T.TEXT))
    return out


def model_style(i: int) -> dict:
    """Colour, marker and outline of the i-th model in the fixed order (house standard Section 1)."""
    i = min(i, len(T.MODEL_SERIES) - 1)
    return {"color": T.MODEL_SERIES[i], "marker": T.MODEL_MARKERS[i], "edgecolor": T.MODEL_OUTLINE[i]}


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


def reading_order(handles, labels, ncol: int):
    """matplotlib fills a legend column by column; reorder so that the entries read row by row (C1, C2, C3, C4)
    at any number of columns. The first n % ncol columns are one entry longer, as matplotlib makes them."""
    n = len(handles)
    ncol = max(1, min(ncol, n))
    order = [r * ncol + c for c in range(ncol) for r in range(-(-n // ncol)) if r * ncol + c < n]
    return [handles[i] for i in order], [labels[i] for i in order]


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
    handles, labels = reading_order(list(handles), list(labels), args["ncol"])
    if outside and hasattr(ax_or_fig, "transAxes"):
        return ax_or_fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0, 1.01), borderaxespad=0.2, **args)
    return ax_or_fig.legend(handles, labels, loc=loc, **args)


def fig_legend(fig, handles, labels, ncol=None):
    """A legend for a multi-panel chart, above the panels."""
    handles = _proxies(handles)
    ncol = ncol or min(len(handles), 6)
    handles, labels = reading_order(list(handles), list(labels), ncol)
    return fig.legend(handles, labels, loc="outside upper center", ncol=ncol, frameon=False,
                      fontsize=8.5, handlelength=1.0, labelcolor=T.TEXT)


def contexts_palette(n: int = 6):
    """Six context colours from the logo's hues, without ink (ink marks the pooled line)."""
    pal = (T.PRIMARY, T.ACCENT, T.RAMP[1], T.ACCENT_TEXT_ON_WHITE, T.RAMP[2], T.ACCENT_ON_DARK)
    return [pal[i % len(pal)] for i in range(n)]


MARKERS = ("o", "s", "D", "^", "v", "P", "X")


def fmt_p(p) -> str:
    from ui import format as F
    return F.p(p)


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


def pct_axis(ax, top=100.0, axis="y"):
    """A percent axis from zero (values in percent)."""
    from ui import format as F
    if axis == "y":
        ax.set_ylim(0, top)
        ax.yaxis.set_major_formatter(F.axis_percent())
    else:
        ax.set_xlim(0, top)
        ax.xaxis.set_major_formatter(F.axis_percent())


# ---------------------------------------------------------------------------
# Export: PNG (300 dpi), SVG, PDF, with title, subtitle and source line inside
# ---------------------------------------------------------------------------
def export(draw, path, fmt: str, title: str, subtitle: str = "", source: str = "", width_px=900, height_px=420,
           png_dpi: int = 300, inspect=None):
    """Draw a chart into a fresh figure with its card title, subtitle and source line, and save it.

    The figure has three stacked sub-figures (title, chart, source line), so legends and
    panel titles of the chart can never cover the title. draw(fig) draws the chart into the
    middle one. The same data give the same drawing (fixed SVG salt, no dates); an SVG file is equal to the
    sixth decimal of its numbers across builds, not always byte for byte (docs/ui/DECISIONS_LOG.md, decision 14).
    """
    import textwrap
    path = Path(path)
    _fresh_text_metrics()
    sub_lines = textwrap.wrap(subtitle, 128) if subtitle else []
    src_lines = textwrap.wrap(source, 165) if source else []
    subtitle, source = "\n".join(sub_lines), "\n".join(src_lines)
    head = 46 + 16 * len(sub_lines) + (8 if sub_lines else 0)
    foot = 12 + 12 * max(1, len(src_lines))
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
            bottom.text(0.012, 4 / foot, source, ha="left", va="bottom", fontsize=7.5, color=T.MUTED,
                        family=f["sans"], linespacing=1.3)
        draw(main)
        apply_fonts(fig)
        if inspect is not None:
            inspect(fig)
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


# ---------------------------------------------------------------------------
# Layout check (round 2, C6): no label touches another label, a bar, a line or the frame
# ---------------------------------------------------------------------------
def drawn_texts(fig) -> list:
    """Every text a figure really draws: visible, not empty, and not a tick label of a hidden or switched-off axis."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.text import Text
    root = fig
    while getattr(root, "figure", root) is not root and hasattr(root, "figure"):
        root = root.figure
    if root.canvas is None or not isinstance(root.canvas, FigureCanvasAgg):
        FigureCanvasAgg(root)
    root.canvas.draw()
    r = root.canvas.get_renderer()
    drawn_ticks, tick_labels = set(), set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                tick_labels.update({tk.label1, tk.label2})
            if not ax.axison or not axis.get_visible() or not ax.get_visible():
                continue
            for tk in axis._update_ticks():
                drawn_ticks.update({tk.label1, tk.label2})
    out = []
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        if t in tick_labels and t not in drawn_ticks:
            continue
        if t.axes is not None and not t.axes.get_visible():
            continue
        bb = t.get_window_extent(r)
        if bb.width <= 0 or bb.height <= 0:
            continue
        out.append(t)
    return out


def text_collisions(fig, tolerance: float = 0.5) -> list:
    """Problems of a drawn figure: texts that overlap, leave the figure, or sit on a bar or a drawn line.

    Texts with gid "inside" are placed inside their own bar on purpose and are checked against texts and the frame
    only. Grid lines, tick marks, spines and legend handles are not data and are not checked.
    """
    import numpy as np
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.patches import Rectangle
    from matplotlib.text import Text
    if fig.canvas is None or not isinstance(fig.canvas, FigureCanvasAgg):
        FigureCanvasAgg(fig)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    fb = fig.bbox

    def visible(a):
        while a is not None:
            if hasattr(a, "get_visible") and not a.get_visible():
                return False
            a = getattr(a, "axes", None) if a is not getattr(a, "axes", None) else None
        return True

    texts = [(t, t.get_window_extent(r).expanded(1.0, 1.0)) for t in drawn_texts(fig)]
    problems = []

    def shrink(bb):
        return bb.from_extents(bb.x0 + tolerance, bb.y0 + tolerance, bb.x1 - tolerance, bb.y1 - tolerance)

    for i, (t, bb) in enumerate(texts):
        if bb.x0 < fb.x0 - 1 or bb.y0 < fb.y0 - 1 or bb.x1 > fb.x1 + 1 or bb.y1 > fb.y1 + 1:
            problems.append(("frame", t.get_text()))
        for t2, bb2 in texts[i + 1:]:
            if shrink(bb).overlaps(shrink(bb2)):
                problems.append(("text", t.get_text(), t2.get_text()))
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        from matplotlib.patches import FancyBboxPatch as _FB
        bars = [p for p in ax.patches if isinstance(p, (Rectangle, _FB)) and p.get_visible()
                and p is not ax.patch and p.get_window_extent(r).width > 0.5 and p.get_window_extent(r).height > 0.5]
        bar_boxes = [p.get_window_extent(r) for p in bars]
        lines = [ln for ln in ax.get_lines() if ln.get_visible() and ln not in ax.get_xgridlines()
                 and ln not in ax.get_ygridlines() and ln.get_linestyle() not in ("None", "")]
        pts = []
        for ln in lines:
            xy = ln.get_xydata()
            if len(xy) == 0:
                continue
            trans = ln.get_transform()
            disp = trans.transform(xy)
            for a, b in zip(disp[:-1], disp[1:]):
                for s_ in np.linspace(0, 1, 25):
                    pts.append(a + s_ * (b - a))
            pts.extend(disp)
        for ln in ax.get_lines():
            if ln.get_visible() and ln.get_marker() not in (None, "None", "", " ") and ln not in lines:
                pts.extend(ln.get_transform().transform(ln.get_xydata()))
        pts = np.array(pts) if pts else np.zeros((0, 2))
        for t, bb in texts:
            if t.axes is not ax or t in ax.get_xticklabels() or t in ax.get_yticklabels():
                continue
            if t is ax.title or t is getattr(ax, "_left_title", None) or t is getattr(ax, "_right_title", None):
                continue
            sb = shrink(bb)
            if t.get_gid() != "inside":
                for p, pb in zip(bars, bar_boxes):
                    if sb.overlaps(pb):
                        problems.append(("bar", t.get_text()))
                        break
            if len(pts):
                inside = (pts[:, 0] > sb.x0) & (pts[:, 0] < sb.x1) & (pts[:, 1] > sb.y0) & (pts[:, 1] < sb.y1)
                if inside.any():
                    problems.append(("line", t.get_text()))
    return problems
