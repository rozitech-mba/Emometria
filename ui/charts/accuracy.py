"""Accuracy tab: Visualize Results V1, V2, V3, V7 and Analyse Results A1 to A4, in the shared style.

Round 2: every number passes through ui.format; contexts in the order of the house standard; the four conditions
carry one name each; the trend is one small panel per context; the metrics are one panel each on 0 to 100.
"""

from __future__ import annotations

import numpy as np

import analyse_results as A
import visualize_results as V
from ui import chart_style as CS, format as F, tokens as T
from ui.charts.base import (
    COND_NAME, COND_SHORT, CardSpec, counts, diff_exact, grouped_bars, heatmap, no_data, pct,
)
from ui.data.contexts import cond_number, ctx_key, ctx_short, order_contexts, step_name
from ui.data.tables import Table

STEPS = [(1, 2), (2, 3), (3, 4)]
from statistical_analysis import EXPECTED_ITEMS as EXPECTED   # noqa: E402 (the design value of a full cell)
STEP_LABELS = [step_name(a, b) for a, b in STEPS]


def _res(d, model):
    return d.visual(model)["results"]


def _cultures(res):
    return order_contexts([c for c in V.CULTURES_ORDER if c in res])


def _conds(res):
    return sorted(set(c for cd in res.values() for c in cd.keys()))


def _cnt(res, c, k):
    return counts(res[c][k]) if V.has_condition(res, c, k) else None


def _acc(res, c, k):
    """Accuracy as a proportion (the exact value of the 1.0.0 functions)."""
    return V.accuracy(res[c][k]) if V.has_condition(res, c, k) else None


def _n(res):
    sizes = sorted({len(res[c][k]) for c in res for k in res[c] if res[c][k]})
    return sizes


def n_text(res, what="scenarios per bar"):
    sizes = _n(res)
    if not sizes:
        return ""
    return F.n_line(sizes[0], what) if len(sizes) == 1 else \
        F._rec(f"n = {F.count(sizes[0])} to {F.count(sizes[-1])} {what}")


# V1 / A4
def draw_grouped(fig, d, model):
    res = _res(d, model)
    cultures, conds = _cultures(res), _conds(res)
    if not cultures:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    series = []
    for k in conds:
        cn = [_cnt(res, c, k) for c in cultures]
        series.append((COND_NAME[k], [pct(*x) if x else None for x in cn], T.RAMP[k - 1],
                       [F.share(count=x[0], total=x[1]) if x else None for x in cn]))
    grouped_bars(ax, [ctx_short(c) for c in cultures], series, label_size=6.0)
    ax.set_ylabel("Accuracy (%)")
    CS.legend(ax)


def table_grouped(d, model):
    res = _res(d, model)
    conds = _conds(res)
    rows = [[ctx_short(c)] + [_acc(res, c, k) for k in conds] for c in _cultures(res)]
    cols = ["Context"] + [COND_NAME[k] for k in conds]
    return Table("acc_by_context", "Accuracy by context and condition", cols, rows,
                 kinds={c: "share" for c in cols[1:]}, meta={"unit": "percent", "n": n_text(res)})


# V2 / A3
def _gains(res):
    """The changes between adjacent conditions, exact from the counts (E9), and as floats for drawing."""
    cultures = _cultures(res)
    m = np.full((len(cultures), 3), np.nan)
    exact = [[None] * 3 for _ in cultures]
    for i, c in enumerate(cultures):
        for j, (a, b) in enumerate(STEPS):
            if V.has_condition(res, c, a) and V.has_condition(res, c, b):
                exact[i][j] = diff_exact(res[c][b], res[c][a])
                m[i, j] = float(exact[i][j])
    return cultures, m, exact


def draw_marginal(fig, d, model):
    res = _res(d, model)
    cultures, m, exact = _gains(res)
    if not cultures:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="")
    texts = [[F.points_from(v) if v is not None else "n/a" for v in row] for row in exact]
    im = heatmap(ax, m * 100, [ctx_short(c) for c in cultures], STEP_LABELS, None,
                 CS.diverging_cmap(), norm=CS.diverging_norm(15), size=8, texts=texts)
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02, format=F.axis_points())
    cb.set_label("Change (points)", color=T.MUTED)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=T.MUTED, labelsize=8, length=0)


def table_marginal(d, model):
    res = _res(d, model)
    cultures, m, exact = _gains(res)
    rows = [[ctx_short(c)] + list(exact[i]) for i, c in enumerate(cultures)]
    cols = ["Context"] + STEP_LABELS
    return Table("acc_steps", "Change in accuracy between adjacent conditions", cols, rows,
                 kinds={c: "points_prop" for c in STEP_LABELS}, meta={"unit": "percentage points",
                                                                     "n": n_text(res, "scenarios per condition")})


# V3: one small panel per context and one for all contexts, one line each, every point labelled, one scale
def _trend_series(res):
    cultures, conds = _cultures(res), _conds(res)
    out = []
    pooled = []
    for k in conds:
        items = [r for c in cultures if V.has_condition(res, c, k) for r in res[c][k]]
        pooled.append(counts(items) if items else None)
    out.append(("All contexts", pooled))
    for c in cultures:
        out.append((ctx_short(c), [_cnt(res, c, k) for k in conds]))
    return conds, out


def draw_trend(fig, d, model):
    res = _res(d, model)
    if not _cultures(res):
        return no_data(fig)
    conds, panels = _trend_series(res)
    axes = CS.subplots(fig, 2, 4, sharey=True)
    for idx, ax in enumerate(axes.flat):
        if idx >= len(panels):
            ax.set_visible(False)
            continue
        name, cn = panels[idx]
        pts = [(i, pct(*x), F.share(count=x[0], total=x[1])) for i, x in enumerate(cn) if x]
        colour = T.INK if idx == 0 else T.PRIMARY
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-o", color=colour, linewidth=2 if idx == 0 else 1.5,
                markersize=4.5)
        for n_, (i, v, t) in enumerate(pts):
            prev = pts[n_ - 1][1] if n_ > 0 else None
            nxt = pts[n_ + 1][1] if n_ + 1 < len(pts) else None
            up = [x for x in (prev, nxt) if x is not None and x > v]
            if not up:                                   # a peak or a flat end: above
                xy, ha, va = (0, 6), "center", "bottom"
            elif len(up) == 2 or (prev is None or nxt is None):
                xy, ha, va = (0, -7), "center", "top"    # a valley or a rising end: below
            elif nxt is not None and nxt > v:            # rising to the right: below and to the right
                xy, ha, va = (4, -6), "left", "top"
            else:                                        # rising to the left: below and to the left
                xy, ha, va = (-4, -6), "right", "top"
            ax.annotate(t, (i, v), xytext=xy, textcoords="offset points", ha=ha, va=va, fontsize=6.5,
                        color=T.TEXT)
        ax.set_title(name, loc="left", fontsize=8.5)
        ax.set_xticks(range(len(conds)))
        ax.set_xticklabels([COND_SHORT[k] for k in conds], fontsize=7)
        ax.set_xlim(-0.6, len(conds) - 0.4)
        CS.pct_axis(ax, 100)
        ax.set_yticks([0, 50, 100])
    axes[0][0].set_ylabel("Accuracy (%)")
    axes[1][0].set_ylabel("Accuracy (%)")


def table_trend(d, model):
    res = _res(d, model)
    conds, cultures = _conds(res), _cultures(res)
    rows = []
    for k in conds:
        items = [r for c in cultures if V.has_condition(res, c, k) for r in res[c][k]]
        rows.append([COND_NAME[k], V.accuracy(items) if items else None] + [_acc(res, c, k) for c in cultures])
    cols = ["Condition", "All contexts"] + [ctx_short(c) for c in cultures]
    return Table("acc_trend", "Accuracy across conditions, all contexts and each context", cols, rows,
                 kinds={c: "share" for c in cols[1:]}, meta={"unit": "percent", "n": n_text(res, "scenarios per point")})


# V7
def _summary(res):
    cultures, conds = _cultures(res), _conds(res)
    rows = []

    def largest_step(items):
        steps = [(diff_exact(items[i + 1], items[i]), i) for i in range(len(items) - 1)
                 if items[i] and items[i + 1]]
        best = max(steps, key=lambda x: x[0]) if steps else None
        if best is None or best[0] <= 0:
            return "none"
        a, b = conds[best[1]], conds[best[1] + 1]
        return f"{step_name(a, b)} ({F.points_from(best[0])})"

    for c in cultures:
        accs = [_acc(res, c, k) for k in conds]
        rows.append([ctx_short(c)] + accs + [largest_step([res[c].get(k, []) for k in conds])])
    agg, pooled = [], []
    for k in conds:
        items = [r for c in cultures for r in res.get(c, {}).get(k, [])]
        agg.append(V.accuracy(items))
        pooled.append(items)
    rows.append(["All contexts"] + agg + [largest_step(pooled)])
    return conds, rows


def _summary_cols(conds):
    return ["Context"] + [COND_NAME[k] for k in conds] + ["Largest step"]


def draw_table_picture(fig, cols, text_rows, last_row_bold=True):
    """A table drawn as a picture (export) in Inter, sized to the table (round 2, C9)."""
    import textwrap
    fonts = CS.register_fonts()
    ax = fig.add_subplot(111)
    ax.axis("off")
    width = max(12, int(110 / max(len(cols), 1)))           # headers wrap instead of running into each other
    heads = ["\n".join(textwrap.wrap(c, width)) for c in cols]
    lines = max(h.count("\n") + 1 for h in heads)
    tab = ax.table(cellText=text_rows, colLabels=heads, loc="center", cellLoc="center", bbox=[0, 0, 1, 1])
    tab.auto_set_font_size(False)
    tab.set_fontsize(7.5)
    n_rows = len(text_rows)
    for (i, j), cell in tab.get_celld().items():         # the header row is as tall as its lines
        cell.set_height(lines / (n_rows + lines) if i == 0 else 1 / (n_rows + lines))
    for (i, j), cell in tab.get_celld().items():
        cell.set_edgecolor(T.HAIRLINE)
        cell.set_linewidth(0.6)
        txt = cell.get_text()
        txt.set_fontfamily(fonts["sans"])
        if i == 0:
            cell.set_facecolor(T.INK)
            txt.set_color(T.WHITE)
            txt.set_fontweight("semibold")
        elif last_row_bold and i == len(text_rows):
            cell.set_facecolor(T.PRIMARY_SOFT)
            txt.set_fontweight("semibold")
            txt.set_color(T.INK)
        else:
            cell.set_facecolor(T.WHITE)
            txt.set_color(T.TEXT)
    return tab


def draw_summary(fig, d, model):
    res = _res(d, model)
    if not _cultures(res):
        return no_data(fig)
    conds, rows = _summary(res)
    text = [[r[0]] + [F.share(v) if v is not None else "missing" for v in r[1:-1]] + [r[-1]] for r in rows]
    draw_table_picture(fig, _summary_cols(conds), text)


def summary_display(d, model):
    conds, rows = _summary(_res(d, model))
    cols = _summary_cols(conds)
    return Table("acc_summary", "", cols, rows, kinds={c: "share" for c in cols[1:-1]})


def table_summary(d, model):
    res = _res(d, model)
    conds, rows = _summary(res)
    cols = _summary_cols(conds)
    return Table("acc_summary", "Summary: accuracy per context and condition, and the largest step", cols, rows,
                 kinds={c: "share" for c in cols[1:-1]}, meta={"unit": "percent; step in points", "n": n_text(res)})


# A2: one panel per metric, the four conditions as the ordered blues, all on 0 to 100 with one decimal
METRICS = (("accuracy", "Accuracy"), ("macro_f1", "Macro-F1"), ("sentiment_accuracy", "Sentiment accuracy"),
           ("validity_rate", "Validity rate"))


def _per_condition(a):
    pc = a["report"]["per_condition"]
    return sorted(((cond_number(lab), v) for lab, v in pc.items()), key=lambda x: x[0] or 9)


def draw_by_condition(fig, d, model):
    a = d.analysis(model)
    if a.get("empty"):
        return no_data(fig)
    pc = _per_condition(a)
    axes = CS.subplots(fig, 1, 4, sharey=True)
    for ax, (key, name) in zip(axes[0], METRICS):
        vals = [100 * v[key] for _, v in pc]
        x = np.arange(len(pc))
        bars = ax.bar(x, vals, 0.7, color=[T.RAMP[k - 1] for k, _ in pc], linewidth=0)
        CS.rounded_bars(ax, bars, 2.0)
        CS.bar_labels(ax, bars, [v[key] for _, v in pc], lambda p: F.share(p), size=6.5)
        ax.set_title(name, loc="left", fontsize=8.5)
        ax.set_xticks(x)
        ax.set_xticklabels([COND_SHORT[k] for k, _ in pc], fontsize=7)
        CS.pct_axis(ax, 100)
        ax.set_ylim(0, 112)
        ax.set_yticks([0, 25, 50, 75, 100])
    axes[0][0].set_ylabel("Percent")


def table_by_condition(d, model):
    a = d.analysis(model)
    pc = _per_condition(a) if not a.get("empty") else []
    cols = ["Condition"] + [n for _, n in METRICS] + ["Items"]
    rows = [[COND_NAME.get(k, k)] + [v[key] for key, _ in METRICS] + [v["n_items"]] for k, v in pc]
    return Table("metrics_by_cond", "Accuracy, macro-F1, sentiment accuracy and validity by condition", cols, rows,
                 kinds={**{n: "share" for _, n in METRICS}, "Items": "count"},
                 meta={"unit": "percent", "n": F._rec(f"n = {F.count(rows[0][-1])} scenarios per condition")
                       if rows else ""})


# A1 / V8: one row per context; one line per cell with replies outside the six labels (round 2, D4)
def completeness_rows(res, expected=None):
    cultures = order_contexts([c for c in V.CULTURES_ORDER if c in res])
    rows, notes = [], []
    for c in cultures:
        line = [ctx_short(c)]
        for k in (1, 2, 3, 4):
            items = res.get(c, {}).get(k, [])
            line.append(len(items))
            invalid = sum(1 for r in items if r.get("predicted_emotion") not in V.EMOTIONS)
            if items and invalid:
                notes.append(f"{ctx_short(c)}, {COND_SHORT[k]}: {F.count_of(invalid, len(items))} replies outside "
                             "the six labels")
            if expected and len(items) < expected:
                notes.append(f"{ctx_short(c)}, {COND_SHORT[k]}: {F.count_of(len(items), expected)} scenarios present")
        rows.append(line)
    return rows, notes


def table_completeness(d, model):
    res = _res(d, model)
    rows, notes = completeness_rows(res, EXPECTED)
    cols = ["Context"] + [COND_NAME[k] for k in (1, 2, 3, 4)]
    rows = rows + [["Note", n, None, None, None] for n in notes]
    return Table("completeness", f"Scenarios per cell ({F.count(EXPECTED)} is complete) and replies outside the six "
                 "labels", cols, rows, kinds={c: "count" for c in cols[1:]}, meta={"unit": "scenarios"})


def _sub(text, what=None):
    """The subtitle text; the n is added from ui/charts/ncount.py, computed from the data drawn (round 3, B2)."""
    return text


CARDS = [
    CardSpec("acc_grouped", "accuracy", "Accuracy by context and condition",
             _sub("Percent correct. Bars start at zero"), draw_grouped, table_grouped,
             legacy=("visualize_results.plot_grouped_accuracy", "analyse_results.analyse per_culture"), height=340),
    CardSpec("acc_marginal", "accuracy", "Change between adjacent conditions",
             _sub("Change in accuracy in percentage points; orange is a loss, blue a gain", "scenarios per condition"), draw_marginal,
             table_marginal, legacy=("visualize_results.plot_marginal_gains", "analyse_results.analyse marginal_gains"),
             height=300, span=1),
    CardSpec("acc_trend", "accuracy", "Accuracy across conditions",
             _sub("Percent correct; one panel per context and one for all contexts; one shared scale from zero",
                  "scenarios per point"),
             draw_trend, table_trend, legacy=("visualize_results.plot_accuracy_trend",), height=360),
    CardSpec("acc_summary", "accuracy", "Summary table",
             _sub("Accuracy per context and condition (percent), and the largest step (points)"),
             draw_summary, table_summary, legacy=("visualize_results.plot_summary_table",), height=210,
             extra={"display": summary_display}),
    CardSpec("acc_by_condition", "accuracy", "Accuracy, macro-F1, sentiment accuracy and validity",
             _sub("Per condition, all contexts together; percent on one scale from 0 to 100", "scenarios per context"), draw_by_condition,
             table_by_condition, legacy=("analyse_results.analyse per_condition", "analyse_results.print_report"),
             height=260),
    CardSpec("acc_completeness", "accuracy", "Completeness",
             "Scenarios per cell and the replies outside the six labels", None, table_completeness,
             legacy=("analyse_results.check_completeness", "visualize_results.validate_results")),
]
