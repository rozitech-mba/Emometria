"""Accuracy tab: Visualize Results V1, V2, V3, V7 and Analyse Results A1 to A4, in the shared style."""

from __future__ import annotations

import numpy as np

import analyse_results as A
import visualize_results as V
from ui import chart_style as CS, tokens as T
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, grouped_bars, heatmap, no_data
from ui.data.tables import Table

STEPS = [(1, 2), (2, 3), (3, 4)]
STEP_LABELS = ["No context to country", "Country to rich", "Rich to cited"]


def _res(d, model):
    return d.visual(model)["results"]


def _cultures(res):
    return [c for c in V.CULTURES_ORDER if c in res]


def _conds(res):
    return sorted(set(c for cd in res.values() for c in cd.keys()))


def _acc(res, c, k):
    return V.accuracy(res[c][k]) if V.has_condition(res, c, k) else None


# V1 / A4
def draw_grouped(fig, d, model):
    res = _res(d, model)
    cultures, conds = _cultures(res), _conds(res)
    if not cultures:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    grouped_bars(ax, [V.CULTURE_LABELS[c] for c in cultures],
                 [(COND_NAME[k], [_acc(res, c, k) for c in cultures], T.RAMP[k - 1]) for k in conds], label_size=6.5)
    ax.set_ylabel("Accuracy")
    CS.legend(ax)


def table_grouped(d, model):
    res = _res(d, model)
    conds = _conds(res)
    rows = [[V.CULTURE_LABELS[c]] + [_acc(res, c, k) for k in conds] for c in _cultures(res)]
    return Table("accuracy_by_culture", "Accuracy by culture and condition",
                 ["Culture"] + [COND_NAME[k] for k in conds], rows)


# V2 / A3
def _gains(res):
    cultures = _cultures(res)
    m = np.full((len(cultures), 3), np.nan)
    for i, c in enumerate(cultures):
        for j, (a, b) in enumerate(STEPS):
            if V.has_condition(res, c, a) and V.has_condition(res, c, b):
                m[i, j] = V.accuracy(res[c][b]) - V.accuracy(res[c][a])
    return cultures, m


def draw_marginal(fig, d, model):
    res = _res(d, model)
    cultures, m = _gains(res)
    if not cultures:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="")
    im = heatmap(ax, m * 100, [V.CULTURE_LABELS[c] for c in cultures], STEP_LABELS, lambda v: f"{v:+.1f}",
                 CS.diverging_cmap(), norm=CS.diverging_norm(15))
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cb.set_label("Change in accuracy, percentage points", color=T.MUTED)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=T.MUTED, labelsize=8, length=0)


def table_marginal(d, model):
    res = _res(d, model)
    cultures, m = _gains(res)
    rows = [[V.CULTURE_LABELS[c]] + [None if np.isnan(v) else round(float(v), 6) for v in m[i]]
            for i, c in enumerate(cultures)]
    return Table("marginal_gains", "Marginal gains between adjacent conditions (accuracy difference)",
                 ["Culture"] + STEP_LABELS, rows)


# V3
def draw_trend(fig, d, model):
    res = _res(d, model)
    cultures, conds = _cultures(res), _conds(res)
    if not cultures:
        return no_data(fig)
    ax = CS.subplots(fig)[0][0]
    x = np.arange(len(conds))
    for j, (colour, c) in enumerate(zip(CS.contexts_palette(len(cultures)), cultures)):
        pts = [(i, _acc(res, c, k)) for i, k in enumerate(conds) if _acc(res, c, k) is not None]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", marker=CS.MARKERS[j % 7], color=colour,
                linewidth=1.5, markersize=4.5, label=V.CULTURE_LABELS[c])
    agg = []
    for i, k in enumerate(conds):
        items = [r for c in cultures if V.has_condition(res, c, k) for r in res[c][k]]
        if items:
            agg.append((i, V.accuracy(items)))
    ax.plot([p[0] for p in agg], [p[1] for p in agg], "-o", color=T.INK, linewidth=3, markersize=7,
            label="All cultures", zorder=5)
    for i, v in agg:
        ax.annotate(f"All {v:.1%}", (i, v), xytext=(0, -14), textcoords="offset points", ha="center", fontsize=8,
                    color=T.INK, fontweight="semibold")
    ax.set_xticks(x)
    ax.set_xticklabels([COND_NAME[k] for k in conds])
    CS.pct_axis(ax, 1.0)
    ax.set_ylabel("Accuracy")
    CS.legend(ax)


def table_trend(d, model):
    res = _res(d, model)
    conds, cultures = _conds(res), _cultures(res)
    rows = []
    for k in conds:
        items = [r for c in cultures if V.has_condition(res, c, k) for r in res[c][k]]
        rows.append([COND_NAME[k], V.accuracy(items) if items else None] + [_acc(res, c, k) for c in cultures])
    return Table("accuracy_trend", "Accuracy trend across conditions",
                 ["Condition", "All cultures"] + [V.CULTURE_LABELS[c] for c in cultures], rows)


# V7
def _summary(res):
    cultures, conds = _cultures(res), _conds(res)
    step_labels = ["to Country", "to Rich", "to Cited"]
    rows = []
    for c in cultures:
        accs = [_acc(res, c, k) for k in conds]
        pairs = [(accs[i + 1] - accs[i], i) for i in range(len(accs) - 1) if accs[i] is not None and accs[i + 1] is not None]
        best = max(pairs, key=lambda x: x[0]) if pairs else None
        rows.append([V.CULTURE_LABELS[c]] + accs + [f"{step_labels[best[1]]} ({best[0]:+.1%})" if best else "none"])
    agg = []
    for k in conds:
        items = [r for c in cultures for r in res.get(c, {}).get(k, [])]
        agg.append(V.accuracy(items))
    pairs = [(agg[i + 1] - agg[i], i) for i in range(len(agg) - 1)]
    best = max(pairs, key=lambda x: x[0]) if pairs else None
    rows.append(["All"] + agg + [f"{step_labels[best[1]]} ({best[0]:+.1%})" if best else "none"])
    return conds, rows


def draw_summary(fig, d, model):
    res = _res(d, model)
    if not _cultures(res):
        return no_data(fig)
    conds, rows = _summary(res)
    ax = fig.add_subplot(111)
    ax.axis("off")
    cols = ["Culture"] + [COND_NAME[k] for k in conds] + ["Best gain"]
    text = [[r[0]] + [f"{v:.1%}" if v is not None else "missing" for v in r[1:-1]] + [r[-1]] for r in rows]
    tab = ax.table(cellText=text, colLabels=cols, loc="center", cellLoc="center")
    tab.auto_set_font_size(False)
    tab.set_fontsize(8.5)
    tab.scale(1, 1.55)
    for (i, j), cell in tab.get_celld().items():
        cell.set_edgecolor(T.HAIRLINE)
        cell.set_linewidth(0.6)
        if i == 0:
            cell.set_facecolor(T.INK)
            cell.get_text().set_color(T.WHITE)
            cell.get_text().set_fontweight("semibold")
        elif i == len(text):
            cell.set_facecolor(T.PRIMARY_SOFT)
            cell.get_text().set_fontweight("semibold")
            cell.get_text().set_color(T.INK)
        else:
            cell.set_facecolor(T.WHITE)
            cell.get_text().set_color(T.TEXT)


def table_summary(d, model):
    conds, rows = _summary(_res(d, model))
    return Table("summary_table", "Summary: accuracy per culture and condition",
                 ["Culture"] + [COND_NAME[k] for k in conds] + ["Best gain"], rows)


# A2
METRICS = (("accuracy", "Accuracy"), ("macro_f1", "Macro-F1"), ("sentiment_accuracy", "Sentiment accuracy"),
           ("validity_rate", "Validity rate"))


def draw_by_condition(fig, d, model):
    a = d.analysis(model)
    if a.get("empty"):
        return no_data(fig)
    pc = a["report"]["per_condition"]
    labels = list(pc.keys())
    ax = CS.subplots(fig)[0][0]
    grouped_bars(ax, labels, [(name, [pc[l][key] for l in labels], c)
                              for (key, name), c in zip(METRICS, CS.series(4))], fmt="{:.2f}", pct=False,
                 label_size=6.5)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Proportion (0 to 1)")
    CS.legend(ax)


def table_by_condition(d, model):
    a = d.analysis(model)
    pc = a["report"]["per_condition"] if not a.get("empty") else {}
    rows = [[l] + [v[k] for k, _ in METRICS] + [v["n_items"]] for l, v in pc.items()]
    return Table("accuracy_f1_by_condition", "Accuracy, macro-F1, sentiment accuracy and validity by condition",
                 ["Condition"] + [n for _, n in METRICS] + ["Items"], rows)


# A1 / V8
def table_completeness(d, model):
    a = d.analysis(model)
    vis = d.visual(model)
    rows = []
    if not a.get("empty"):
        for culture, cr in a["completeness"].items():
            rows.append([V.CULTURE_LABELS.get(culture, culture)] + [f"{cr[k]['n']} ({cr[k]['status']})" for k in (1, 2, 3, 4)])
    for w in (a.get("warnings") or []) + [w for w in vis["warnings"] if w not in (a.get("warnings") or [])]:
        rows.append(["Warning", w, "", "", ""])
    return Table("completeness", "Completeness of the cells and data warnings",
                 ["Culture"] + [COND_NAME[k] for k in (1, 2, 3, 4)], rows)


CARDS = [
    CardSpec("acc_grouped", "accuracy", "Accuracy by culture and condition",
             "Share of correct answers, 400 scenarios per bar. Bars start at zero.", draw_grouped, table_grouped,
             legacy=("visualize_results.plot_grouped_accuracy", "analyse_results.analyse per_culture"), height=330),
    CardSpec("acc_marginal", "accuracy", "Marginal gains between adjacent conditions",
             "Change in accuracy in percentage points; orange means a loss, blue a gain", draw_marginal,
             table_marginal, legacy=("visualize_results.plot_marginal_gains", "analyse_results.analyse marginal_gains"),
             height=300, span=1),
    CardSpec("acc_trend", "accuracy", "Accuracy trend across conditions", "All cultures (thick line) and each culture",
             draw_trend, table_trend, legacy=("visualize_results.plot_accuracy_trend",), height=300, span=1),
    CardSpec("acc_summary", "accuracy", "Summary table", "Accuracy per culture and condition, and the best gain",
             draw_summary, table_summary, legacy=("visualize_results.plot_summary_table",), height=260),
    CardSpec("acc_by_condition", "accuracy", "Accuracy, macro-F1, sentiment accuracy and validity",
             "Per condition, all cultures together", draw_by_condition, table_by_condition,
             legacy=("analyse_results.analyse per_condition", "analyse_results.print_report"), height=280),
    CardSpec("acc_completeness", "accuracy", "Completeness",
             "Items per cell and the data warnings of the 1.0 loaders", None, table_completeness,
             legacy=("analyse_results.check_completeness", "visualize_results.validate_results")),
]
