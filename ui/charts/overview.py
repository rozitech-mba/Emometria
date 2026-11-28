"""Overview tab (specification Section 6.4 items 1 to 5): the mock-up screen."""

from __future__ import annotations

import numpy as np

from ui import chart_style as CS, tokens as T
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, no_data
from ui.data import study1
from ui.data.tables import Table


# ----- Same change, opposite directions -----
def draw_contrasts(fig, d, model=None):
    rows = study1.headline_texts(d.headlines()["values"])
    axes = CS.subplots(fig, 1, 2, gridspec_kw={"width_ratios": [4.2, 1.6], "wspace": 0.02})
    ax, side = axes[0]
    CS.style_axes(ax, grid_axis="x")
    side.axis("off")
    y = np.arange(len(rows))[::-1]
    mono = CS.register_fonts()["mono"]
    for yi, r in zip(y, rows):
        c = T.CHART_POSITIVE if r["estimate"] >= 0 else T.CHART_NEGATIVE
        ax.plot([r["lo"], r["hi"]], [yi, yi], color=c, linewidth=6, solid_capstyle="round", zorder=3)
        ax.scatter([r["estimate"]], [yi], s=80, color=c, edgecolor=T.WHITE, linewidth=2, zorder=4)
        side.text(0.0, yi, f"{r['estimate']:+.2f} [{r['lo']:.2f}, {r['hi']:.2f}]", va="center", fontsize=8.5,
                  color=T.TEXT, family=mono, transform=side.transData)
    side.set_ylim(-0.6, len(rows) - 0.4)
    side.set_xlim(0, 1)
    ax.axvline(0, color=T.MUTED, linewidth=1.5, zorder=2)
    ax.set_yticks(y)
    ax.set_yticklabels([r["short"] for r in rows])
    ax.set_xlim(-15, 30)
    ax.set_xticks([-15, 0, 15, 30])
    ax.set_xticklabels(["-15", "0, no change", "+15", "+30"])
    ax.set_xlabel("Change in accuracy, percentage points")
    ax.set_ylim(-0.6, len(rows) - 0.4)


def table_contrasts(d, model=None):
    v = d.headlines()["values"]
    rows = []
    for key, caption, _, _ in study1.HEADLINES:
        r = v[key]
        rows.append([caption, r["estimate"], r["ci"][0], r["ci"][1], r.get("p"), r["n_rows"], r["n_clusters"]])
    return Table("headline_contrasts", "Same change, opposite directions",
                 ["Contrast", "Estimate (pp)", "95% CI low (pp)", "95% CI high (pp)", "Cluster-swap p", "Rows",
                  "Clusters"], rows)


# ----- Germany: a shift to neutral -----
def draw_germany(fig, d, model=None):
    g = d.germany()
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="")
    vals = [g["neutral_c2"], g["neutral_c3"]]
    bars = ax.barh([1, 0], [g["n"], g["n"]], height=0.55, color=T.TRACK, linewidth=0)
    fill = ax.barh([1, 0], vals, height=0.55, color=[T.RAMP[1], T.PRIMARY], linewidth=0)
    ax.set_xlim(0, g["n"] * 1.02)
    ax.set_ylim(-0.6, 1.6)
    CS.rounded_bars(ax, bars, 4, horizontal=True)
    CS.rounded_bars(ax, fill, 4, horizontal=True)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["C2", "C3"])
    for yv, v in zip([1, 0], vals):
        ax.annotate(f"{v:,} of {g['n']:,}", (v, yv), xytext=(6, 0), textcoords="offset points", va="center",
                    fontsize=9, color=T.TEXT)
    ax.set_xlabel("Neutral predictions")
    ax.spines["left"].set_visible(False)
    ax.set_title(f"+{g['new_correct']} new neutral answers that were correct, +{g['new_wrong']} that were wrong\n"
                 f"-{g['lost_other']} correct answers lost on other emotions; net {g['net']:+d} correct answers",
                 fontsize=8.5, color=T.TEXT, fontweight="normal", loc="left")


def table_germany(d, model=None):
    g = d.germany()
    rows = [["Scenario pairs (3 models x 400)", g["n"]], ["Neutral predictions in C2", g["neutral_c2"]],
            ["Neutral predictions in C3", g["neutral_c3"]],
            ["New neutral answers that were correct", g["new_correct"]],
            ["New neutral answers that were wrong", g["new_wrong"]],
            ["Correct answers lost on other emotions", g["lost_other"]],
            ["Net change in correct answers (C3 minus C2)", g["net"]]]
    return Table("germany_neutral", "Germany: a shift to neutral", ["Quantity", "Value"], rows)


# ----- Accuracy by model and condition -----
def draw_accuracy(fig, d, model=None):
    t = d.accuracy_table()
    if not t["rows"]:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    n_m = len(t["rows"])
    width = 0.8 / 4
    xs, labels = [], []
    top = 0
    for i, r in enumerate(t["rows"]):
        for k in (1, 2, 3, 4):
            c, tot = r["cells"][k]
            v = 100 * c / tot if tot else None
            x = i + (k - 2.5) * width
            if v is not None:
                b = ax.bar([x], [v], width * 0.82, color=T.RAMP[k - 1], linewidth=0,
                           label=COND_NAME[k] if i == 0 else None)
                CS.bar_labels(ax, b, [v], "{:.1f}", size=6.0)
                top = max(top, v)
            xs.append(x)
            labels.append(COND_SHORT[k])
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5, family=CS.register_fonts()["mono"])
    for i, r in enumerate(t["rows"]):
        ax.annotate(r["name"], (i, 0), xycoords=("data", "axes fraction"), xytext=(0, -26),
                    textcoords="offset points", ha="center", va="top", fontsize=9, color=T.INK, fontweight="semibold")
    ax.set_ylim(0, max(60, top * 1.15))
    ax.set_ylabel("Percent correct")
    ax.set_xlim(-0.6, n_m - 0.4)
    CS.rounded_bars(ax, [p for p in ax.patches], 2.0)
    CS.legend(ax)


def table_numbers(d, model=None):
    t = d.accuracy_table()
    cols = ["Model"]
    for k in (1, 2, 3, 4):
        cols += [f"{COND_SHORT[k]} correct", f"{COND_SHORT[k]} of", f"{COND_SHORT[k]} percent"]
    rows = []
    for r in t["rows"]:
        line = [r["name"]]
        for k in (1, 2, 3, 4):
            c, tot = r["cells"][k]
            line += [c, tot, round(100 * c / tot, 2) if tot else None]
        rows.append(line)
    if len(t["rows"]) > 1:
        line = ["All models"]
        for k in (1, 2, 3, 4):
            c, tot = t["pooled"][k]
            line += [c, tot, round(100 * c / tot, 2) if tot else None]
        rows.append(line)
    return Table("accuracy_by_model_and_condition", "The numbers", cols, rows)


def numbers_display(d):
    """The on-screen form of the numbers (count and percent in one cell); the download keeps every column."""
    t = d.accuracy_table()
    rows = []
    for r in t["rows"]:
        rows.append([r["name"]] + [f"{c:,}  {100 * c / tot:.1f}%" if tot else "" for c, tot in
                                   (r["cells"][k] for k in (1, 2, 3, 4))])
    if len(t["rows"]) > 1:
        rows.append(["All models"] + [f"{c:,}  {100 * c / tot:.1f}%" if tot else "" for c, tot in
                                      (t["pooled"][k] for k in (1, 2, 3, 4))])
    note = f"Each model answered {t['rows'][0]['cells'][1][1]:,} scenarios per condition." if t["rows"] else ""
    return Table("numbers_display", note, ["Model", "C1", "C2", "C3", "C4"], rows)


CARDS = [
    CardSpec("ov_contrasts", "overview", "Same change, opposite directions",
             "Change in accuracy in percentage points, with 95% interval", draw_contrasts, table_contrasts,
             per_model=False, height=230, span=1, sources=("archive",), needs_study1=True,
             legacy=("tools/study1_reference.py via study2_analysis.reproduce_study1",)),
    CardSpec("ov_germany", "overview", 'Germany: a shift to "neutral"',
             "Neutral predictions out of 1,200, C2 then C3", draw_germany, table_germany, per_model=False,
             height=200, span=1, sources=("archive",), needs_study1=True),
    CardSpec("ov_accuracy", "overview", "Accuracy by model and condition",
             "Percent correct per bar, all contexts together. Bars start at zero.", draw_accuracy, None,
             per_model=False, height=300, span=1),
    CardSpec("ov_numbers", "overview", "The numbers", "Correct answers per condition", None, table_numbers,
             per_model=False, span=1, extra={"display": lambda d, m=None: numbers_display(d)}),
]
