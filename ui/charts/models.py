"""Models tab: Compare Models M1 to M8 and F1 to F9, in the shared style."""

from __future__ import annotations

import math

import numpy as np

import compare_models as C
from ui import chart_style as CS, tokens as T
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, grouped_bars, heatmap, no_data, sign_colour
from ui.data.tables import Table

STEPS = [(1, 2, "No context to country"), (2, 3, "Country to rich"), (3, 4, "Rich to cited")]


def _cmp(d, model=None):
    c = d.comparison()
    return None if c.get("empty") else c


def _models(c):
    return sorted(c["per_model"].keys())


def _name(d, m):
    return d.name(m)


def _acc(pm, culture, cond):
    return pm["per_culture"].get(culture, {}).get(cond, {}).get("accuracy")


# F1
def draw_grid(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    rows, cols = C._grid_dims(len(models))
    axes = CS.subplots(fig, rows, cols, sharey=True)
    for idx, m in enumerate(models):
        ax = axes.flat[idx]
        grouped_bars(ax, [C.CULTURE_LABELS[x] for x in C.CULTURES_ORDER],
                     [(COND_NAME[k], [_acc(c["per_model"][m], x, k) for x in C.CULTURES_ORDER], T.RAMP[k - 1])
                      for k in C.CONDITIONS], labels=False)
        ax.set_title(_name(d, m), loc="left")
        ax.tick_params(axis="x", labelsize=7.5)
    for idx in range(len(models), rows * cols):
        axes.flat[idx].set_visible(False)
    h, l = axes.flat[0].get_legend_handles_labels()
    CS.fig_legend(fig, h, l, ncol=4)


def table_grid(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            for x in C.CULTURES_ORDER:
                rows.append([_name(d, m), C.CULTURE_LABELS[x]] + [_acc(c["per_model"][m], x, k) for k in C.CONDITIONS])
    return Table("accuracy_grid", "Accuracy by culture and condition, per model",
                 ["Model", "Culture"] + [COND_NAME[k] for k in C.CONDITIONS], rows)


# F2
def draw_by_condition(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    axes = CS.subplots(fig, 1, 4, sharey=True)
    for i, k in enumerate(C.CONDITIONS):
        ax = axes[0][i]
        grouped_bars(ax, [C.CULTURE_LABELS[x] for x in C.CULTURES_ORDER],
                     [(_name(d, m), [_acc(c["per_model"][m], x, k) for x in C.CULTURES_ORDER], col)
                      for m, col in zip(models, CS.series(len(models)))], labels=False)
        ax.set_title(COND_NAME[k], loc="left")
        ax.tick_params(axis="x", labelsize=7, rotation=45)
    h, l = axes[0][0].get_legend_handles_labels()
    CS.fig_legend(fig, h, l)


def table_by_condition(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for k in C.CONDITIONS:
            for x in C.CULTURES_ORDER:
                rows.append([COND_NAME[k], C.CULTURE_LABELS[x]] + [_acc(c["per_model"][m], x, k) for m in _models(c)])
    return Table("model_by_condition", "Model comparison by condition", ["Condition", "Culture"] +
                 ([_name(d, m) for m in _models(c)] if c else []), rows)


# F3
def draw_enrichment(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    ax = CS.subplots(fig)[0][0]
    x = np.arange(len(models))
    n = len(C.CULTURES_ORDER)
    bw = 0.8 / n
    for j, (cu, colour) in enumerate(zip(C.CULTURES_ORDER, CS.contexts_palette(n))):
        vals = [100 * (c["per_model"][m]["enrichment_gain"].get(cu) or 0) for m in models]
        bars = ax.bar(x + (j - (n - 1) / 2) * bw, vals, bw * 0.88, color=colour, label=C.CULTURE_LABELS[cu], linewidth=0)
        CS.bar_labels(ax, bars, vals, "{:+.0f}", size=6.5)
    ax.axhline(0, color=T.MUTED, linewidth=1.0)
    ax.set_xticks(x)
    ax.set_xticklabels([_name(d, m) for m in models])
    ax.set_ylabel("C3 minus C1, percentage points")
    CS.legend(ax)


def table_enrichment(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            rows.append([_name(d, m)] + [c["per_model"][m]["enrichment_gain"].get(cu) for cu in C.CULTURES_ORDER])
    return Table("enrichment_gain", "Enrichment gain: accuracy C3 minus accuracy C1",
                 ["Model"] + [C.CULTURE_LABELS[cu] for cu in C.CULTURES_ORDER], rows)


# F4
def draw_slope(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    ax = CS.subplots(fig)[0][0]
    markers = ["o", "s", "D", "^", "v", "<", ">"]
    for i, (m, colour) in enumerate(zip(models, CS.series(len(models)))):
        pts = [(k, c["per_model"][m]["per_condition"].get(k, {}).get("accuracy")) for k in C.CONDITIONS]
        pts = [(k, 100 * v) for k, v in pts if v is not None]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=markers[i % 7], color=colour, label=_name(d, m))
        if pts:
            ax.annotate(f"{pts[-1][1]:.1f}", pts[-1], xytext=(6, 0), textcoords="offset points", va="center",
                        fontsize=8, color=T.TEXT)
    ax.set_xticks(list(C.CONDITIONS))
    ax.set_xticklabels([COND_NAME[k] for k in C.CONDITIONS])
    ax.set_ylabel("Accuracy, percent")
    CS.legend(ax)


def table_slope(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            rows.append([_name(d, m)] + [c["per_model"][m]["per_condition"].get(k, {}).get("accuracy") for k in C.CONDITIONS])
    return Table("slope_chart", "Accuracy across conditions, all cultures together", ["Model"] +
                 [COND_NAME[k] for k in C.CONDITIONS], rows)


# F5 (fig4_slope_chart_cultures)
def draw_slope_cultures(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    axes = CS.subplots(fig, 2, 3, sharey=True)
    for i, cu in enumerate(C.CULTURES_ORDER):
        ax = axes.flat[i]
        for m, colour in zip(models, CS.series(len(models))):
            pts = [(k, _acc(c["per_model"][m], cu, k)) for k in C.CONDITIONS]
            pts = [(k, 100 * v) for k, v in pts if v is not None]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", markersize=4, linewidth=1.5, color=colour,
                    label=_name(d, m))
        ax.set_title(C.CULTURE_LABELS[cu], loc="left")
        ax.set_xticks(list(C.CONDITIONS))
        ax.set_xticklabels([COND_SHORT[k] for k in C.CONDITIONS])
        if i % 3 == 0:
            ax.set_ylabel("Accuracy, percent")
    h, l = axes.flat[0].get_legend_handles_labels()
    CS.fig_legend(fig, h, l)


def table_slope_cultures(d, model=None):
    t = table_grid(d)
    return Table("slope_chart_cultures", "Accuracy across conditions, per culture", t.columns, t.rows)


# F6
def _marginal(c):
    models = _models(c)
    m = np.full((len(models), 3), np.nan)
    for i, mo in enumerate(models):
        for j, (a, b, _) in enumerate(STEPS):
            fa = c["per_model"][mo]["per_condition"].get(a, {}).get("accuracy")
            fb = c["per_model"][mo]["per_condition"].get(b, {}).get("accuracy")
            if fa is not None and fb is not None:
                m[i, j] = (fb - fa) * 100
    return models, m


def draw_marginal(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models, m = _marginal(c)
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="")
    vmax = max(5.0, float(np.nanmax(np.abs(m))) if not np.all(np.isnan(m)) else 5.0)
    im = heatmap(ax, m, [_name(d, mo) for mo in models], [s[2] for s in STEPS], lambda v: f"{v:+.1f}",
                 CS.diverging_cmap(), norm=CS.diverging_norm(vmax))
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cb.set_label("Change in accuracy, pp", color=T.MUTED)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=T.MUTED, labelsize=8, length=0)


def table_marginal(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        models, m = _marginal(c)
        rows = [[_name(d, mo)] + [None if np.isnan(v) else round(float(v), 6) for v in m[i]]
                for i, mo in enumerate(models)]
    return Table("marginal_heatmap", "Marginal accuracy gains by step (percentage points)",
                 ["Model"] + [s[2] for s in STEPS], rows)


# F7 / M5
def draw_agreement(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = sorted(c["all_results"].keys())
    n = len(models)
    m = np.eye(n) * 100
    for i, a in enumerate(models):
        for j, b in enumerate(models):
            if i != j:
                key = f"{a}|{b}" if f"{a}|{b}" in c["agree"] else f"{b}|{a}"
                if key in c["agree"]:
                    m[i, j] = c["agree"][key]["agreement_pct"] * 100
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="")
    names = [_name(d, x) for x in models]
    heatmap(ax, m, names, names, lambda v: f"{v:.1f}%", CS.sequential_cmap(), vmin=0, vmax=100)


def table_agreement(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for key, v in sorted(c["agree"].items()):
            a, b = key.split("|")
            rows.append([_name(d, a), _name(d, b), v["agreement_pct"], v["both_correct_pct"], v["only_m1_correct_pct"],
                         v["only_m2_correct_pct"], v["both_wrong_pct"], v["n_compared"]])
    return Table("model_agreement", "Model agreement", ["Model A", "Model B", "Same prediction", "Both correct",
                                                        "Only A correct", "Only B correct", "Both wrong", "Compared"],
                 rows)


# F8 / M6
def draw_difficulty(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    axes = CS.subplots(fig, 1, 4, sharey=True)
    for i, k in enumerate(C.CONDITIONS):
        ax = axes[0][i]
        dd = c["difficulty"].get(k)
        if not dd or dd["n_items"] == 0:
            ax.text(0.5, 0.5, "No data", ha="center", transform=ax.transAxes, color=T.MUTED)
            continue
        x = list(range(len(dd["distribution"])))
        bars = ax.bar(x, dd["distribution"], 0.7, color=T.RAMP[k - 1], linewidth=0)
        CS.bar_labels(ax, bars, dd["distribution"], "{:,}", size=7)
        ax.set_xticks(x)
        ax.set_title(COND_NAME[k], loc="left")
        ax.set_xlabel("Models correct")
    axes[0][0].set_ylabel("Items")


def table_difficulty(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for k in C.CONDITIONS:
            dd = c["difficulty"].get(k)
            if dd:
                for n_correct, items in enumerate(dd["distribution"]):
                    rows.append([COND_NAME[k], n_correct, items, dd["n_items"]])
    return Table("item_difficulty", "Item difficulty: number of models correct per item",
                 ["Condition", "Models correct", "Items", "Items in total"], rows)


# F9
def _summary_rows(d, c):
    rows = []
    for m in _models(c):
        rep = c["per_model"][m]
        overall = rep["overall_accuracy"]
        best = max([v["accuracy"] for v in rep["per_condition"].values() if v.get("accuracy") is not None], default=None)
        gains = rep["enrichment_gain"]
        enrich = sum(gains.values()) / len(gains) if gains else None
        ca = {cu: sum(v["accuracy"] for v in cd.values()) / len(cd) for cu, cd in rep["per_culture"].items() if cd}
        bc = max(ca, key=ca.get) if ca else None
        wc = min(ca, key=ca.get) if ca else None
        rows.append([_name(d, m), overall, best, enrich, f"{C.CULTURE_LABELS[bc]} ({ca[bc]:.0%})" if bc else "none",
                     f"{C.CULTURE_LABELS[wc]} ({ca[wc]:.0%})" if wc else "none"])
    return rows


SUMMARY_COLS = ["Model", "Overall accuracy", "Best accuracy", "Enrichment (C3 minus C1)", "Best culture", "Worst culture"]


def draw_summary(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    rows = _summary_rows(d, c)
    ax = fig.add_subplot(111)
    ax.axis("off")
    text = [[r[0], f"{r[1]:.1%}" if r[1] is not None else "n/a", f"{r[2]:.1%}" if r[2] is not None else "n/a",
             f"{r[3]:+.1%}" if r[3] is not None else "n/a", r[4], r[5]] for r in rows]
    tab = ax.table(cellText=text, colLabels=SUMMARY_COLS, loc="center", cellLoc="center")
    tab.auto_set_font_size(False)
    tab.set_fontsize(8.5)
    tab.scale(1, 1.7)
    for (i, j), cell in tab.get_celld().items():
        cell.set_edgecolor(T.HAIRLINE)
        cell.set_linewidth(0.6)
        if i == 0:
            cell.set_facecolor(T.INK)
            cell.get_text().set_color(T.WHITE)
            cell.get_text().set_fontweight("semibold")
        else:
            cell.set_facecolor(T.WHITE)
            cell.get_text().set_color(T.TEXT)


def table_summary(d, model=None):
    c = _cmp(d)
    return Table("model_summary", "Model comparison summary", SUMMARY_COLS, _summary_rows(d, c) if c else [])


# M1 to M4, M7, M8, A10
def table_completeness(d, model=None):
    c = _cmp(d)
    cols = ["Model"] + [f"{C.CULTURE_LABELS[x]} {COND_SHORT[k]}" for x in C.CULTURES_ORDER for k in C.CONDITIONS]
    rows = []
    if c:
        for m, res in sorted(c["all_results"].items()):
            rows.append([_name(d, m)] + [len(res.get(x, {}).get(k, [])) for x in C.CULTURES_ORDER for k in C.CONDITIONS])
    return Table("completeness_grid", f"Completeness grid (items per cell; {C.EXPECTED_ITEMS} is complete)", cols, rows)


def table_tokens(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m, u in sorted(c["usage"].items()):
            rows.append([_name(d, m), u["input"], u["output"], u["cache_write"], u["cache_read"]])
        for m in _models(c):
            a = d.analysis(m)
            if not a.get("empty"):
                for label, v in a["report"]["per_condition"].items():
                    t = v["tokens"]
                    rows.append([f"{_name(d, m)}, {label}", t["input"], t["output"], t["cache_write"], t["cache_read"]])
    return Table("token_usage", "Cost summary in tokens", ["Model or condition", "Input", "Output", "Cache write",
                                                           "Cache read"], rows)


def table_rankings(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        ranked = sorted([(m, c["per_model"][m]["overall_accuracy"]) for m in _models(c)
                         if c["per_model"][m]["overall_accuracy"] is not None], key=lambda x: x[1], reverse=True)
        for i, (m, acc) in enumerate(ranked, 1):
            rows.append(["By overall accuracy", i, _name(d, m), acc, c["per_model"][m]["overall_f1"]])
        enrich = [(m, sum(g.values()) / len(g)) for m in _models(c) for g in [c["per_model"][m]["enrichment_gain"]] if g]
        for i, (m, g) in enumerate(sorted(enrich, key=lambda x: x[1], reverse=True), 1):
            rows.append(["By average enrichment gain (C3 minus C1)", i, _name(d, m), g, None])
    return Table("rankings", "Rankings", ["Ranking", "Rank", "Model", "Value", "Macro-F1"], rows)


def table_per_model(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            rep = c["per_model"][m]
            rows.append([_name(d, m), "all", "all", rep["overall_accuracy"], rep["overall_f1"], None])
            for k, v in rep["per_condition"].items():
                rows.append([_name(d, m), "all", COND_NAME[k], v["accuracy"], v["macro_f1"], v["n_items"]])
            for cu, cd in rep["per_culture"].items():
                for k, v in cd.items():
                    rows.append([_name(d, m), C.CULTURE_LABELS[cu], COND_NAME[k], v["accuracy"], v["macro_f1"],
                                 v["n_items"]])
    return Table("per_model_analysis", "Per-model analysis", ["Model", "Culture", "Condition", "Accuracy", "Macro-F1",
                                                              "Items"], rows)


def table_interaction(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for step, gains in c["interaction"].items():
            for i, g in enumerate(gains, 1):
                rows.append([step, i, _name(d, g["model"]), g["gain"]])
    return Table("condition_interaction", "Condition interaction: models ranked by gain at each step",
                 ["Step", "Rank", "Model", "Gain"], rows)


def table_best(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for cu, cd in c["best"].items():
            for k, v in cd.items():
                rows.append([C.CULTURE_LABELS[cu], COND_NAME[k], _name(d, v["model"]), v["accuracy"]])
    return Table("best_model_per_slot", "Best model per culture and condition", ["Culture", "Condition", "Model",
                                                                                   "Accuracy"], rows)


def models_tab(**kw):
    kw.setdefault("per_model", False)
    return kw


CARDS = [
    CardSpec("mod_accuracy_grid", "models", "Accuracy by culture and condition, per model", "One panel per model",
             draw_grid, table_grid, per_model=False, legacy=("compare_models.fig_accuracy_grid",), height=360),
    CardSpec("mod_by_condition", "models", "Models side by side, per condition", "One panel per condition",
             draw_by_condition, table_by_condition, per_model=False, legacy=("compare_models.fig_model_by_condition",),
             height=330),
    CardSpec("mod_slope", "models", "Accuracy across conditions", "All cultures together", draw_slope, table_slope,
             per_model=False, legacy=("compare_models.fig_slope_chart",), height=300, span=1),
    CardSpec("mod_enrichment", "models", "Enrichment gain", "C3 minus C1, per model and culture", draw_enrichment,
             table_enrichment, per_model=False, legacy=("compare_models.fig_enrichment_gain",), height=300, span=1),
    CardSpec("mod_slope_cultures", "models", "Accuracy across conditions, per culture", "One panel per culture",
             draw_slope_cultures, table_slope_cultures, per_model=False,
             legacy=("compare_models.fig_slope_chart (per culture)",), height=420),
    CardSpec("mod_marginal", "models", "Marginal gains by step", "Change in accuracy in percentage points",
             draw_marginal, table_marginal, per_model=False, legacy=("compare_models.fig_marginal_heatmap",),
             height=260, span=1),
    CardSpec("mod_agreement", "models", "How often the models agree", "Share of identical predictions",
             draw_agreement, table_agreement, per_model=False,
             legacy=("compare_models.fig_agreement_matrix", "compare_models.model_agreement"), height=260, span=1),
    CardSpec("mod_difficulty", "models", "Item difficulty", "How many models answered each item correctly",
             draw_difficulty, table_difficulty, per_model=False,
             legacy=("compare_models.fig_item_difficulty", "compare_models.item_difficulty"), height=280),
    CardSpec("mod_summary", "models", "Model comparison summary", "Overall, best, enrichment, best and worst culture",
             draw_summary, table_summary, per_model=False, legacy=("compare_models.fig_summary_table",), height=170),
    CardSpec("mod_rankings", "models", "Rankings", "By overall accuracy and by enrichment gain", None, table_rankings,
             per_model=False, legacy=("compare_models.print_rankings",), span=1),
    CardSpec("mod_completeness", "models", "Completeness grid", "Items per model, culture and condition", None,
             table_completeness, per_model=False, legacy=("compare_models.print_completeness_grid",), span=1),
    CardSpec("mod_tokens", "models", "Cost and token usage", "Tokens per model, and per condition", None,
             table_tokens, per_model=False,
             legacy=("compare_models.print_cost_summary", "analyse_results.token_usage"), span=1),
    CardSpec("mod_per_model", "models", "Per-model analysis", "Accuracy and macro-F1 by condition and culture", None,
             table_per_model, per_model=False, legacy=("compare_models.analyse_per_model",), span=1),
    CardSpec("mod_interaction", "models", "Condition interaction", "Models ranked by the gain at each step", None,
             table_interaction, per_model=False, legacy=("compare_models.condition_interaction",), span=1),
    CardSpec("mod_best_slot", "models", "Best model per culture and condition", "", None, table_best,
             per_model=False, legacy=("compare_models.best_model_per_slot",), span=1),
]
