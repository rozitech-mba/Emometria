"""Overview tab (specification Section 6.4 items 1 to 5): the mock-up screen."""

from __future__ import annotations

import numpy as np

from ui import chart_style as CS, format as F, tokens as T
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, no_data
from ui.data import study1
from ui.data.tables import Table


# ----- Three headline contrasts -----
def draw_contrasts(fig, d, model=None):
    rows = study1.headline_texts(d.headlines()["values"])
    axes = CS.subplots(fig, 1, 2, gridspec_kw={"width_ratios": [3.6, 2.2], "wspace": 0.02})
    ax, side = axes[0]
    CS.style_axes(ax, grid_axis="x")
    side.axis("off")
    y = np.arange(len(rows))[::-1]
    mono = CS.register_fonts()["mono"]
    for yi, r in zip(y, rows):
        c = T.CHART_POSITIVE if r["estimate"] >= 0 else T.CHART_NEGATIVE
        ax.plot([r["lo"], r["hi"]], [yi, yi], color=c, linewidth=6, solid_capstyle="round", zorder=3)
        ax.scatter([r["estimate"]], [yi], s=80, color=c, edgecolor=T.WHITE, linewidth=2, zorder=4)
        text = r["with_interval"] + (f"\n{r['p_text']}" if r.get("p_text") else "")
        side.text(0.02, yi, text, va="center", fontsize=8, color=T.TEXT, family=mono, transform=side.transData,
                  linespacing=1.4)
    side.set_ylim(-0.6, len(rows) - 0.4)
    side.set_xlim(0, 1)
    ax.axvline(0, color=T.MUTED, linewidth=1.5, zorder=2)
    ax.set_yticks(y)
    ax.set_yticklabels([r["short"].replace(" vs ", " minus ").replace("C3 minus C2", "C3 minus C2")
                        for r in rows])
    ax.set_xlim(-15, 30)
    ax.set_xticks([-15, 0, 15, 30])
    ax.xaxis.set_major_formatter(F.axis_points())
    ax.set_xlabel("Change in accuracy (points)")
    ax.set_ylim(-0.6, len(rows) - 0.4)


def table_contrasts(d, model=None):
    v = d.headlines()["values"]
    rows = []
    for key, caption, _, _ in study1.HEADLINES:
        r = v[key]
        rows.append([caption, r["estimate"], r["ci"][0], r["ci"][1], r.get("p"), r["n_rows"], r["n_clusters"]])
    cols = ["Contrast", "Estimate", "95% CI low", "95% CI high", "Cluster-swap p", "Rows", "Clusters"]
    return Table("headline_contrasts", "Three headline contrasts", cols, rows,
                 kinds={"Estimate": "points", "95% CI low": "points", "95% CI high": "points", "Cluster-swap p": "perm_p",
                        "Rows": "count", "Clusters": "count"},
                 meta={"unit": "percentage points", "n": "rows and clusters per contrast"})


# ----- Germany: a shift to neutral; the account adds up (round 2, G1) -----
def draw_germany(fig, d, model=None):
    g = d.germany()
    acc = study1.germany_accounts(g)
    axes = CS.subplots(fig, 2, 1, gridspec_kw={"height_ratios": [1.0, 1.5], "hspace": 0.05})
    ax, tx = axes[0][0], axes[1][0]
    CS.style_axes(ax, grid_axis="")
    vals = [g["neutral_c2"], g["neutral_c3"]]
    bars = ax.barh([1, 0], [g["n"], g["n"]], height=0.55, color=T.TRACK, linewidth=0)
    fill = ax.barh([1, 0], vals, height=0.55, color=[T.RAMP[1], T.PRIMARY], linewidth=0)
    ax.set_xlim(0, g["n"] * 1.3)
    ax.set_ylim(-0.6, 1.6)
    CS.rounded_bars(ax, bars, 4, horizontal=True)
    CS.rounded_bars(ax, fill, 4, horizontal=True)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["C2", "C3"])
    for yv, v in zip([1, 0], vals):
        ax.annotate(F.count_of(v, g["n"]), (g["n"], yv), xytext=(6, 0), textcoords="offset points", va="center",
                    fontsize=8.5, color=T.TEXT)
    ax.set_xticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    tx.axis("off")
    lines = [("Correct answers, C3 against C2:", None)] + [(t, v) for t, v in acc["correct"]] + \
            [("Net", acc["net"])]
    for i, (t, v) in enumerate(lines):
        yy = 1 - i / (len(lines) - 0.2)
        if v is None:
            tx.text(0, yy, t, fontsize=8.5, color=T.INK, fontweight="semibold", va="top", transform=tx.transAxes)
            continue
        tx.text(0, yy, F.signed_count(v), fontsize=8.5, color=T.TEXT, va="top", transform=tx.transAxes,
                family=CS.register_fonts()["mono"], fontweight="semibold" if t == "Net" else "normal")
        tx.text(0.12, yy, t, fontsize=8.5, color=T.TEXT, va="top", transform=tx.transAxes,
                fontweight="semibold" if t == "Net" else "normal")


def table_germany(d, model=None):
    g = d.germany()
    acc = study1.germany_accounts(g)
    rows = [["Scenario pairs (3 models x 400)", g["n"]], ["Neutral predictions in C2", g["neutral_c2"]],
            ["Neutral predictions in C3", g["neutral_c3"]]]
    rows += [[f"Neutral account: {t}", v] for t, v in acc["neutral"][1:]]
    rows += [["Correct answers in C2", g["correct_c2"]], ["Correct answers in C3", g["correct_c3"]]]
    rows += [[f"Correct-answer account: {t}", v] for t, v in acc["correct"]]
    rows += [["Net change in correct answers (C3 minus C2)", g["net"]]]
    return Table("germany_neutral", "Germany: a shift to neutral, with both accounts", ["Quantity", "Value"], rows,
                 kinds={"Value": "count"}, meta={"unit": "scenario pairs", "n": F.n_line(g["n"], "scenario pairs")})


# ----- Accuracy by model and condition -----
def draw_accuracy(fig, d, model=None):
    t = d.accuracy_table()
    if not t["rows"]:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    n_m = len(t["rows"])
    width = 0.8 / 4
    xs, labels = [], []
    for i, r in enumerate(t["rows"]):
        for k in (1, 2, 3, 4):
            c, tot = r["cells"][k]
            x = i + (k - 2.5) * width
            if tot:
                b = ax.bar([x], [100 * c / tot], width * 0.82, color=T.RAMP[k - 1], linewidth=0,
                           label=COND_NAME[k] if i == 0 else None)
                CS.bar_labels(ax, b, [(c, tot)], lambda ct: F.share(count=ct[0], total=ct[1]), size=6.0,
                              rotation=90)
            xs.append(x)
            labels.append(COND_SHORT[k])
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7, family=CS.register_fonts()["mono"])
    for i, r in enumerate(t["rows"]):
        ax.annotate(r["name"], (i, 0), xycoords=("data", "axes fraction"), xytext=(0, -24),
                    textcoords="offset points", ha="center", va="top", fontsize=8.5, color=T.INK, fontweight="semibold")
    CS.pct_axis(ax, 100)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_ylabel("Accuracy (%)")
    ax.set_xlim(-0.6, n_m - 0.4)
    CS.rounded_bars(ax, [p for p in ax.patches], 2.0)
    CS.legend(ax)


def table_numbers(d, model=None):
    t = d.accuracy_table()
    cols = ["Model"]
    kinds = {}
    for k in (1, 2, 3, 4):
        cols += [f"{COND_SHORT[k]} correct", f"{COND_SHORT[k]} of", f"{COND_SHORT[k]} accuracy"]
        kinds.update({f"{COND_SHORT[k]} correct": "count", f"{COND_SHORT[k]} of": "count",
                      f"{COND_SHORT[k]} accuracy": "share"})
    rows = []
    for r in t["rows"]:
        line = [r["name"]]
        for k in (1, 2, 3, 4):
            c, tot = r["cells"][k]
            line += [c, tot, (c / tot) if tot else None]
        rows.append(line)
    if len(t["rows"]) > 1:
        line = ["All models"]
        for k in (1, 2, 3, 4):
            c, tot = t["pooled"][k]
            line += [c, tot, (c / tot) if tot else None]
        rows.append(line)
    return Table("accuracy_by_model_and_condition", "Accuracy by model and condition", cols, rows, kinds=kinds,
                 meta={"unit": "percent", "n": "correct answers of the scenarios answered"})


def numbers_display(d):
    """The on-screen form: one cell per model and condition, count and share (no table is cut; round 2, D1)."""
    t = d.accuracy_table()
    rows = []
    for r in t["rows"]:
        rows.append([r["name"]] + [F.share(count=c, total=tot, unit=False) if tot else "" for c, tot in
                                   (r["cells"][k] for k in (1, 2, 3, 4))])
    if len(t["rows"]) > 1:
        rows.append(["All models"] + [F.share(count=c, total=tot, unit=False) if tot else "" for c, tot in
                                      (t["pooled"][k] for k in (1, 2, 3, 4))])
    n = t["rows"][0]["cells"][1][1] if t["rows"] else 0
    note = f"Accuracy (%), {F.n_line(n, 'scenarios per model and condition')}." if t["rows"] else ""
    return Table("numbers_display", note, ["Model", "C1", "C2", "C3", "C4"], rows,
                 kinds={c: "share_shown" for c in ("C1", "C2", "C3", "C4")})   # right-aligned; the unit in the title


def _models_line(d):
    from ui.data.contexts import model_id
    return ", ".join(model_id(m) for m in d.models)


CARDS = [
    CardSpec("ov_contrasts", "overview", "Three headline contrasts",
             "Change in accuracy in percentage points, with 95% interval (tools/study1_reference.py, seed 42)",
             draw_contrasts, table_contrasts,
             per_model=False, height=230, span=1, sources=("archive",), needs_study1=True,
             legacy=("tools/study1_reference.py via study2_analysis.reproduce_study1",)),
    CardSpec("ov_germany", "overview", 'Germany: a shift to "neutral"',
             "Neutral predictions out of 1,200 scenario pairs, C2 then C3, and the account of correct answers",
             draw_germany, table_germany, per_model=False,
             height=300, span=1, sources=("archive",), needs_study1=True),
    CardSpec("ov_accuracy", "overview", "Accuracy by model and condition",
             "Percent correct, all contexts together. Bars start at zero",
             draw_accuracy, None, per_model=False, height=300, span=1),
    CardSpec("ov_numbers", "overview", "The numbers", "Accuracy (%) per model and condition", None, table_numbers,
             per_model=False, span=1, extra={"display": lambda d, m=None: numbers_display(d), "chart_of": "ov_accuracy"}),
]
