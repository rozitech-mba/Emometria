"""Card specifications and drawing helpers shared by the renderers (no Qt)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np

from ui import chart_style as CS, tokens as T

COND_SHORT = {1: "C1", 2: "C2", 3: "C3", 4: "C4"}
COND_NAME = {1: "C1 No context", 2: "C2 Country label", 3: "C3 Rich prompt", 4: "C4 Rich prompt, cited"}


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


def grouped_bars(ax, groups, series, fmt=None, pct=True, label_size=7.0, width=0.8, rounded=True, labels=True):
    """groups: x labels; series: [(name, values, colour)]; values None are left out (not drawn as zero)."""
    n = len(series)
    x = np.arange(len(groups))
    bw = width / max(n, 1)
    all_bars = []
    for j, (name, values, colour) in enumerate(series):
        offs = (j - (n - 1) / 2) * bw
        vals = [0 if v is None else v for v in values]
        bars = ax.bar(x + offs, vals, bw * 0.88, color=colour, label=name, linewidth=0)
        all_bars.append((bars, values))
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    if pct:
        CS.pct_axis(ax, 1.0)
    if rounded:
        for bars, _ in all_bars:
            CS.rounded_bars(ax, bars, 2.0)
    if labels:
        for bars, values in all_bars:
            CS.bar_labels(ax, bars, values, fmt or ("{:.0%}" if pct else "{:.2f}"), size=label_size)
    return all_bars


def heatmap(ax, matrix, rows, cols, fmt, cmap, norm=None, vmin=None, vmax=None, sub=None, size=8.5):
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
            text = fmt(v) if sub is None else f"{fmt(v)}\n{sub[i][j]}"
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
