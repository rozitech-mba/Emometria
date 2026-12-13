"""Card specifications and drawing helpers shared by the renderers (no Qt)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np

from ui import chart_style as CS, tokens as T
from ui.data.contexts import COND_NAMES

COND_SHORT = {1: "C1", 2: "C2", 3: "C3", 4: "C4"}
COND_NAME = dict(COND_NAMES)     # C1 No context; C2 Country label; C3 Rich prompt; C4 Rich prompt, cited


@dataclass
class CardSpec:
    id: str
    tab: str
    title: str
    subtitle: str = ""
    draw: Optional[Callable] = None      # draw(fig, data, model)
    table: Optional[Callable] = None     # table(data, model) -> Table
    per_model: bool = True
    legacy: tuple = ()                   # legacy functions this card presents (inventory)
    height: int = 360
    span: int = 2                        # 1 = half width, 2 = full width
    sources: tuple = ("archive", "run")  # source kinds where the card applies
    needs_study1: bool = False
    extra: dict = field(default_factory=dict)


def counts(items) -> tuple:
    """(correct, total) of a list of records, as the 1.0.0 accuracy counts them."""
    return sum(1 for r in items if r["correct"]), len(items)


def share_exact(c, n):
    """A share as an exact fraction of its counts (None without data)."""
    from fractions import Fraction
    return Fraction(int(c), int(n)) if n else None


def diff_exact(items_to, items_from):
    """Accuracy of items_to minus accuracy of items_from, exactly, from the counts (round 3, E9)."""
    a, b = share_exact(*counts(items_from)), share_exact(*counts(items_to))
    return None if a is None or b is None else b - a


def pct(c, n):
    return 100.0 * c / n if n else None


def grouped_bars(ax, groups, series, width=0.8, rounded=True, label_size=6.5, rotation=90, top=100.0):
    """groups: x labels; series: [(name, values in percent, colour, label texts)]; None values are left out.

    Label texts come from ui.format; bars start at zero; the axis is a percent axis to `top`.
    """
    n = len(series)
    x = np.arange(len(groups))
    bw = width / max(n, 1)
    for j, (name, values, colour, texts) in enumerate(series):
        offs = (j - (n - 1) / 2) * bw
        vals = [0 if v is None else v for v in values]
        bars = ax.bar(x + offs, vals, bw * 0.86, color=colour, label=name, linewidth=0)
        if rounded:
            CS.rounded_bars(ax, bars, 2.0)
        if texts:
            for b, v, t in zip(bars, values, texts):
                if v is None or not t:
                    continue
                ax.annotate(t, (b.get_x() + b.get_width() / 2, b.get_height()), xytext=(0, 2),
                            textcoords="offset points", ha="center", va="bottom", fontsize=label_size,
                            color=T.TEXT, rotation=rotation)
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    CS.pct_axis(ax, top)
    ax.set_ylim(0, top * (1.22 if rotation else 1.1))
    ax.set_yticks([v for v in (0, 20, 40, 60, 80, 100) if v <= top])
    return x


def heatmap(ax, matrix, rows, cols, fmt, cmap, norm=None, vmin=None, vmax=None, sub=None, size=8.5, texts=None):
    """Annotated heatmap; text in ink or white by cell darkness (never a series colour)."""
    m = np.asarray(matrix, dtype=float)
    im = ax.imshow(np.ma.masked_invalid(m), cmap=cmap, norm=norm, vmin=None if norm else vmin,
                   vmax=None if norm else vmax, aspect="auto")
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows)
    ax.grid(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            if np.isnan(v):
                ax.text(j, i, "n/a", ha="center", va="center", fontsize=size, color=T.MUTED)
                continue
            rgba = im.cmap(im.norm(v))
            lum = 0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]
            colour = T.WHITE if lum < 0.5 else T.INK
            text = texts[i][j] if texts is not None else (fmt(v) if sub is None else f"{fmt(v)}\n{sub[i][j]}")
            ax.text(j, i, text, ha="center", va="center", fontsize=size, color=colour)
    return im


def ref_line(ax, value, label="", vertical=True, style="--", at_bottom=False):
    if vertical:
        ax.axvline(value, color=T.MUTED, linewidth=1.0, linestyle=style, zorder=1)
        if label:
            ax.annotate(label, (value, 0.0 if at_bottom else 1.0), xycoords=("data", "axes fraction"),
                        xytext=(4, 3 if at_bottom else -2), textcoords="offset points", fontsize=7.5,
                        color=T.MUTED, va="bottom" if at_bottom else "top")
    else:
        ax.axhline(value, color=T.MUTED, linewidth=1.0, linestyle=style, zorder=1)
        if label:
            ax.annotate(label, (1.0, value), xycoords=("axes fraction", "data"), xytext=(-2, 3),
                        textcoords="offset points", fontsize=7.5, color=T.MUTED, ha="right")


def sign_colour(v):
    """Positive effects in primary, negative in accent (sign and position also show it)."""
    return T.CHART_POSITIVE if v >= 0 else T.CHART_NEGATIVE


def no_data(fig, text="No data for this view"):
    ax = fig.add_subplot(111)
    ax.axis("off")
    ax.text(0.5, 0.5, text, ha="center", va="center", color=T.MUTED, fontsize=10, transform=ax.transAxes)
