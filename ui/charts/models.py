"""Models tab: Compare Models M1 to M8 and F1 to F9, in the shared style.

Round 2: models in the fixed order with the three model colours and their own markers (never orange); contexts in
the order of the house standard and never told apart by colour; "Change from C1 to C3" for the 1.0 enrichment gain;
no superlatives in names; the wide tables reshaped for the screen.
"""

from __future__ import annotations

import numpy as np

import compare_models as C
from ui import chart_style as CS, format as F, tokens as T
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, diff_exact, grouped_bars, heatmap, no_data, sign_colour
from ui.data.contexts import contrast_name, ctx_short, order_contexts, order_models, step_name
from ui.data.tables import Table

STEPS = [(1, 2), (2, 3), (3, 4)]
CTX = order_contexts(C.CULTURES_ORDER)


def _cmp(d, model=None):
    c = d.comparison()
    return None if c.get("empty") else c


def _models(c):
    return order_models(c["per_model"].keys())


def _name(d, m):
    return d.name(m)


def _items(c, m, cu=None, k=None):
    """The records of a model, of one context and condition, or pooled over the contexts for a condition."""
    res = c["all_results"].get(m, {})
    if cu is not None:
        return res.get(cu, {}).get(k, [])
    return [r for cd in res.values() for r in cd.get(k, [])]


def _enrich(c, m, cu):
    """C3 minus C1 in one context, exact from the counts (E9); the 1.0.0 enrichment gain, without float noise."""
    a, b = _items(c, m, cu, 1), _items(c, m, cu, 3)
    return diff_exact(b, a) if a and b else None


def _enrich_mean(c, m):
    vals = [g for g in (_enrich(c, m, cu) for cu in CTX) if g is not None]
    return sum(vals) / len(vals) if vals else None


def _step(c, m, a, b):
    x, y = _items(c, m, None, a), _items(c, m, None, b)
    return diff_exact(y, x) if x and y else None


def _acc(pm, culture, cond):
    return pm["per_culture"].get(culture, {}).get(cond, {}).get("accuracy")


def _n_cell(c):
    sizes = sorted({v.get("n_items") for pm in c["per_model"].values() for cd in pm["per_culture"].values()
                    for v in cd.values() if v.get("n_items")})
    return sizes


def _n_text(c, what="scenarios per bar"):
    sizes = _n_cell(c) if c else []
    if not sizes:
        return ""
    return F.n_line(sizes[0], what) if len(sizes) == 1 else F._rec(f"n = {F.count(sizes[0])} to "
                                                                   f"{F.count(sizes[-1])} {what}")


# F1
def draw_grid(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    axes = CS.subplots(fig, len(models), 1, sharey=True)
    for idx, m in enumerate(models):
        ax = axes.flat[idx]
        series = []
        for k in C.CONDITIONS:
            vals = [_acc(c["per_model"][m], x, k) for x in CTX]
            series.append((COND_NAME[k], [None if v is None else 100 * v for v in vals], T.RAMP[k - 1],
                           [F.share(v) if v is not None else None for v in vals]))
        grouped_bars(ax, [ctx_short(x) for x in CTX], series, label_size=5.5)
        ax.set_title(_name(d, m), loc="left", fontsize=8.5)
        ax.tick_params(axis="x", labelsize=7.5)
        ax.set_ylabel("Accuracy (%)", fontsize=7.5)
    h, lab = axes.flat[0].get_legend_handles_labels()
    CS.fig_legend(fig, h, lab, ncol=4)


def table_grid(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            for x in CTX:
                rows.append([_name(d, m), ctx_short(x)] + [_acc(c["per_model"][m], x, k) for k in C.CONDITIONS])
    cols = ["Model", "Context"] + [COND_NAME[k] for k in C.CONDITIONS]
    return Table("accuracy_grid", "Accuracy by context and condition, per model", cols, rows,
                 kinds={COND_NAME[k]: "share" for k in C.CONDITIONS}, meta={"unit": "percent", "n": _n_text(c)})


# F2: one panel per condition; the models take the three model colours
def draw_by_condition(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    axes = CS.subplots(fig, 2, 2, sharey=True)
    for i, k in enumerate(C.CONDITIONS):
        ax = axes.flat[i]
        x = np.arange(len(CTX))
        bw = 0.8 / len(models)
        for j, m in enumerate(models):
            st = CS.model_style(j)
            vals = [_acc(c["per_model"][m], cu, k) for cu in CTX]
            bars = ax.bar(x + (j - (len(models) - 1) / 2) * bw, [0 if v is None else 100 * v for v in vals],
                          bw * 0.86, color=st["color"], edgecolor=st["edgecolor"], linewidth=0.8, label=_name(d, m))
            CS.bar_labels(ax, bars, vals, lambda v: F.share(v), size=5.0, rotation=90, offset=2)
        ax.set_xticks(x)
        ax.set_xticklabels([ctx_short(cu) for cu in CTX], fontsize=7)
        CS.pct_axis(ax, 100)
        ax.set_ylim(0, 128)
        ax.set_yticks([0, 50, 100])
        ax.set_title(COND_NAME[k], loc="left", fontsize=8.5)
    h, lab = axes.flat[0].get_legend_handles_labels()
    CS.fig_legend(fig, h, lab)


def table_by_condition(d, model=None):
    c = _cmp(d)
    rows = []
    names = [_name(d, m) for m in _models(c)] if c else []
    if c:
        for k in C.CONDITIONS:
            for x in CTX:
                rows.append([COND_NAME[k], ctx_short(x)] + [_acc(c["per_model"][m], x, k) for m in _models(c)])
    return Table("model_by_condition", "Model comparison by condition", ["Condition", "Context"] + names, rows,
                 kinds={n: "share" for n in names}, meta={"unit": "percent", "n": _n_text(c)})


# F3: "Change from C1 to C3" (B7): one panel per model, the six contexts on the axis, bars coloured by sign
def draw_enrichment(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    axes = CS.subplots(fig, 1, len(models), sharey=True)
    vals_all = [100 * float(_enrich(c, m, cu) or 0) for m in models for cu in CTX]
    lim = max(abs(min(vals_all + [0])), abs(max(vals_all + [0]))) * 1.5 + 1
    for ax, m in zip(axes[0], models):
        gains = [_enrich(c, m, cu) for cu in CTX]
        x = np.arange(len(CTX))
        vals = [0 if g is None else 100 * float(g) for g in gains]
        bars = ax.bar(x, vals, 0.66, color=[sign_colour(v) for v in vals], linewidth=0)
        for b, g in zip(bars, gains):
            if g is None:
                continue
            h = b.get_height()
            ax.annotate(F.points_from(g, unit=False), (b.get_x() + b.get_width() / 2, h),
                        xytext=(0, 3 if h >= 0 else -3), textcoords="offset points", ha="center",
                        va="bottom" if h >= 0 else "top", fontsize=6, color=T.TEXT, rotation=90)
        ax.axhline(0, color=T.MUTED, linewidth=1.0)
        ax.set_xticks(x)
        ax.set_xticklabels([ctx_short(cu) for cu in CTX], fontsize=7, rotation=90)
        ax.set_title(_name(d, m), loc="left", fontsize=8.5)
        ax.set_ylim(-lim, lim)
        ax.yaxis.set_major_formatter(F.axis_points())
    axes[0][0].set_ylabel("C3 minus C1 (points)")


def table_enrichment(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            rows.append([_name(d, m)] + [_enrich(c, m, cu) for cu in CTX])
    cols = ["Model"] + [ctx_short(cu) for cu in CTX]
    return Table("change_c1_to_c3", "Change from C1 to C3: accuracy C3 minus accuracy C1", cols, rows,
                 kinds={x: "points_prop" for x in cols[1:]}, meta={"unit": "percentage points",
                                                                    "n": _n_text(c, "scenarios per condition")})


# F4: the axis does not start at zero, and the chart says so (C7)
def draw_slope(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    ax = CS.subplots(fig)[0][0]
    lows, ends = [], []
    for i, m in enumerate(models):
        st = CS.model_style(i)
        pts = [(k, c["per_model"][m]["per_condition"].get(k, {}).get("accuracy")) for k in C.CONDITIONS]
        pts = [(k, v) for k, v in pts if v is not None]
        ax.plot([p[0] for p in pts], [100 * p[1] for p in pts], marker=st["marker"], color=st["color"],
                markeredgecolor=st["edgecolor"], markersize=6, linewidth=1.8, label=_name(d, m))
        lows += [100 * p[1] for p in pts]
        if pts:
            ends.append((pts[-1][0], 100 * pts[-1][1], F.share(pts[-1][1])))
    ax.set_xticks(list(C.CONDITIONS))
    ax.set_xticklabels([COND_SHORT[k] for k in C.CONDITIONS])
    ax.set_xlim(0.7, 4.7)
    if lows:
        import math
        from matplotlib.ticker import MultipleLocator
        lo, hi = 5 * math.floor((min(lows) - 2) / 5), 5 * math.ceil((max(lows) + 2) / 5)
        ax.set_ylim(max(0, lo), hi)
        ax.yaxis.set_major_locator(MultipleLocator(5))        # E1: ticks on whole values, never rounded labels
    CS.end_labels(ax, ends)
    ax.yaxis.set_major_formatter(F.axis_percent())
    ax.set_ylabel("Accuracy (%)")
    ax.annotate("The axis does not start at zero.", (0.0, 0.0), xycoords="axes fraction", xytext=(4, 4),
                textcoords="offset points", fontsize=7, color=T.MUTED, ha="left", va="bottom")
    CS.legend(ax)


def table_slope(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            rows.append([_name(d, m)] + [c["per_model"][m]["per_condition"].get(k, {}).get("accuracy")
                                         for k in C.CONDITIONS])
    cols = ["Model"] + [COND_NAME[k] for k in C.CONDITIONS]
    return Table("slope_chart", "Accuracy across conditions, all contexts together", cols, rows,
                 kinds={x: "share" for x in cols[1:]}, meta={"unit": "percent",
                                                             "n": _n_text(c, "scenarios per context")})


# F5: one panel per context; the models in the model colours
def draw_slope_cultures(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = _models(c)
    axes = CS.subplots(fig, 2, 3, sharey=True)
    for i, cu in enumerate(CTX):
        ax = axes.flat[i]
        for j, m in enumerate(models):
            st = CS.model_style(j)
            pts = [(k, _acc(c["per_model"][m], cu, k)) for k in C.CONDITIONS]
            pts = [(k, 100 * v) for k, v in pts if v is not None]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=st["marker"], markersize=4,
                    markeredgecolor=st["edgecolor"], linewidth=1.5, color=st["color"], label=_name(d, m))
        ax.set_title(ctx_short(cu), loc="left", fontsize=8.5)
        ax.set_xticks(list(C.CONDITIONS))
        ax.set_xticklabels([COND_SHORT[k] for k in C.CONDITIONS], fontsize=7)
        CS.pct_axis(ax, 100)
        ax.set_yticks([0, 50, 100])
        if i % 3 == 0:
            ax.set_ylabel("Accuracy (%)")
    h, lab = axes.flat[0].get_legend_handles_labels()
    CS.fig_legend(fig, h, lab)


def table_slope_cultures(d, model=None):
    t = table_grid(d)
    return Table("slope_chart_contexts", "Accuracy across conditions, per context", t.columns, t.rows,
                 kinds=t.kinds, meta=t.meta)


# F6
def _marginal(c):
    models = _models(c)
    m = np.full((len(models), 3), np.nan)
    exact = [[None] * 3 for _ in models]
    for i, mo in enumerate(models):
        for j, (a, b) in enumerate(STEPS):
            g = _step(c, mo, a, b)
            if g is not None:
                exact[i][j] = g
                m[i, j] = float(g)
    return models, m, exact


def draw_marginal(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models, m, exact = _marginal(c)
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="")
    pp = m * 100
    vmax = max(5.0, float(np.nanmax(np.abs(pp))) if not np.all(np.isnan(pp)) else 5.0)
    texts = [[F.points_from(v) if v is not None else "n/a" for v in row] for row in exact]
    im = heatmap(ax, pp, [_name(d, mo) for mo in models], [step_name(a, b) for a, b in STEPS], None,
                 CS.diverging_cmap(), norm=CS.diverging_norm(vmax), size=8, texts=texts)
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02, format=F.axis_points())
    cb.set_label("Change (points)", color=T.MUTED)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=T.MUTED, labelsize=8, length=0)


def table_marginal(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        models, m, exact = _marginal(c)
        rows = [[_name(d, mo)] + list(exact[i]) for i, mo in enumerate(models)]
    cols = ["Model"] + [step_name(a, b) for a, b in STEPS]
    return Table("marginal_heatmap", "Change in accuracy between adjacent conditions, per model", cols, rows,
                 kinds={x: "points_prop" for x in cols[1:]}, meta={"unit": "percentage points",
                                                                    "n": _n_text(c, "scenarios per condition")})


# F7 / M5
def draw_agreement(fig, d, model=None):
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    models = order_models(c["all_results"].keys())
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
    texts = [[F.share_pct(v) for v in row] for row in m]
    heatmap(ax, m, names, names, None, CS.sequential_cmap(), vmin=0, vmax=100, size=8, texts=texts)


def table_agreement(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        order = {m: i for i, m in enumerate(order_models(c["all_results"].keys()))}
        for key, v in sorted(c["agree"].items(), key=lambda kv: tuple(order.get(x, 9) for x in kv[0].split("|"))):
            a, b = key.split("|")
            rows.append([_name(d, a), _name(d, b), v["agreement_pct"], v["both_correct_pct"], v["only_m1_correct_pct"],
                         v["only_m2_correct_pct"], v["both_wrong_pct"], v["n_compared"]])
    cols = ["Model A", "Model B", "Same prediction", "Both correct", "Only A correct", "Only B correct", "Both wrong",
            "Compared"]
    return Table("model_agreement", "Model agreement", cols, rows,
                 kinds={**{x: "share" for x in cols[2:7]}, "Compared": "count"},
                 meta={"unit": "percent", "n": "scenarios compared in the last column"})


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
        CS.bar_labels(ax, bars, dd["distribution"], F.count, size=6.5)
        ax.set_xticks(x)
        ax.set_xticklabels([F.count(v) for v in x])
        ax.set_title(COND_NAME[k], loc="left", fontsize=8)
        ax.set_xlabel("Models correct", fontsize=7.5)
        ax.yaxis.set_major_formatter(F.axis_count())
        top = max(dd["distribution"])
        ax.set_ylim(0, top * 1.2)
    axes[0][0].set_ylabel("Scenarios")


def table_difficulty(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for k in C.CONDITIONS:
            dd = c["difficulty"].get(k)
            if dd:
                for n_correct, items in enumerate(dd["distribution"]):
                    rows.append([COND_NAME[k], n_correct, items, dd["n_items"]])
    cols = ["Condition", "Models correct", "Scenarios", "Scenarios in total"]
    return Table("item_difficulty", "Item difficulty: number of models correct per scenario", cols, rows,
                 kinds={"Models correct": "count", "Scenarios": "count", "Scenarios in total": "count"},
                 meta={"unit": "scenarios", "n": "scenarios in total in the last column"})


# F9 (B6, F4): exact values in their own columns; no superlatives
SUMMARY_COLS = ["Model", "Overall accuracy", "Highest accuracy (condition)", "Change from C1 to C3",
                "Context with the highest accuracy", "Highest context accuracy", "Context with the lowest accuracy",
                "Lowest context accuracy"]
SUMMARY_KINDS = {"Overall accuracy": "share", "Highest accuracy (condition)": "share",
                 "Change from C1 to C3": "points_prop", "Highest context accuracy": "share",
                 "Lowest context accuracy": "share"}


def _summary_rows(d, c):
    rows = []
    for m in _models(c):
        rep = c["per_model"][m]
        overall = rep["overall_accuracy"]
        best = max([v["accuracy"] for v in rep["per_condition"].values() if v.get("accuracy") is not None], default=None)
        enrich = _enrich_mean(c, m)
        ca = {cu: sum(v["accuracy"] for v in cd.values()) / len(cd) for cu, cd in rep["per_culture"].items() if cd}
        hi = max(order_contexts(ca), key=ca.get) if ca else None
        lo = min(order_contexts(ca), key=ca.get) if ca else None
        rows.append([_name(d, m), overall, best, enrich, ctx_short(hi) if hi else "none", ca.get(hi),
                     ctx_short(lo) if lo else "none", ca.get(lo)])
    return rows


def draw_summary(fig, d, model=None):
    from ui.charts.accuracy import draw_table_picture
    c = _cmp(d)
    if c is None:
        return no_data(fig)
    rows = _summary_rows(d, c)
    t = Table("model_summary", "", SUMMARY_COLS, rows, kinds=SUMMARY_KINDS)
    cols = [x.replace("Context with the ", "Context, ").replace(" context accuracy", "") for x in t.headers()]
    draw_table_picture(fig, cols, t.display_rows(), last_row_bold=False)


def table_summary(d, model=None):
    c = _cmp(d)
    return Table("model_summary", "Model comparison summary", SUMMARY_COLS, _summary_rows(d, c) if c else [],
                 kinds=SUMMARY_KINDS, meta={"unit": "percent; change in points", "n": _n_text(c, "scenarios per cell")})


# M1 to M4, M7, M8, A10 (D1: reshaped, contexts as rows)
def table_completeness(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in order_models(c["all_results"].keys()):
            res = c["all_results"][m]
            for x in CTX:
                rows.append([_name(d, m), ctx_short(x)] + [len(res.get(x, {}).get(k, [])) for k in C.CONDITIONS])
    cols = ["Model", "Context"] + [COND_SHORT[k] for k in C.CONDITIONS]
    return Table("completeness_grid", f"Completeness grid (scenarios per cell; {F.count(C.EXPECTED_ITEMS)} is "
                 "complete)", cols, rows, kinds={x: "count" for x in cols[2:]},
                 meta={"unit": "scenarios", "n": f"{F.count(C.EXPECTED_ITEMS)} per cell"})


def table_tokens(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for m in order_models(c["usage"].keys()):
            u = c["usage"][m]
            rows.append([_name(d, m), "all", u["input"], u["output"], u["cache_write"], u["cache_read"]])
        for m in _models(c):
            a = d.analysis(m)
            if not a.get("empty"):
                from ui.data.contexts import cond_number
                for label, v in sorted(a["report"]["per_condition"].items(), key=lambda kv: cond_number(kv[0]) or 9):
                    t = v["tokens"]
                    rows.append([_name(d, m), COND_SHORT.get(cond_number(label), label), t["input"], t["output"],
                                 t["cache_write"], t["cache_read"]])
    cols = ["Model", "Condition", "Input tokens", "Output tokens", "Cache write", "Cache read"]
    return Table("token_usage", "Token usage per model and condition", cols, rows,
                 kinds={x: "count" for x in cols[2:]}, meta={"unit": "tokens", "n": "tokens per model and condition"})


def table_rankings(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        ranked = sorted([(m, c["per_model"][m]["overall_accuracy"]) for m in _models(c)
                         if c["per_model"][m]["overall_accuracy"] is not None], key=lambda x: x[1], reverse=True)
        for i, (m, acc) in enumerate(ranked, 1):
            rows.append(["By overall accuracy", i, _name(d, m), acc, None, c["per_model"][m]["overall_f1"]])
        enrich = [(m, _enrich_mean(c, m)) for m in _models(c) if _enrich_mean(c, m) is not None]
        for i, (m, g) in enumerate(sorted(enrich, key=lambda x: x[1], reverse=True), 1):
            rows.append(["By average change from C1 to C3", i, _name(d, m), None, g, None])
    cols = ["Ranking", "Rank", "Model", "Overall accuracy", "Change from C1 to C3", "Macro-F1"]
    return Table("rankings", "Rankings", cols, rows,
                 kinds={"Rank": "count", "Overall accuracy": "share", "Change from C1 to C3": "points_prop",
                        "Macro-F1": "share"}, meta={"unit": "percent; change in points", "n": _n_text(c, "per cell")})


def table_per_model(d, model=None):
    from ui.data.contexts import cond_number
    c = _cmp(d)
    rows = []
    if c:
        for m in _models(c):
            rep = c["per_model"][m]
            total = sum(v.get("n_items") or 0 for v in rep["per_condition"].values())   # B3: 9,600, not empty
            rows.append([_name(d, m), "All contexts", "All conditions", rep["overall_accuracy"], rep["overall_f1"],
                         total])
            for k, v in sorted(rep["per_condition"].items(), key=lambda kv: cond_number(kv[0]) or 9):
                rows.append([_name(d, m), "All contexts", COND_NAME.get(cond_number(k), k), v["accuracy"],
                             v["macro_f1"], v["n_items"]])
            for cu in order_contexts(rep["per_culture"].keys()):
                for k, v in sorted(rep["per_culture"][cu].items(), key=lambda kv: cond_number(kv[0]) or 9):
                    rows.append([_name(d, m), ctx_short(cu), COND_NAME.get(cond_number(k), k), v["accuracy"],
                                 v["macro_f1"], v["n_items"]])
    cols = ["Model", "Context", "Condition", "Accuracy", "Macro-F1", "Scenarios"]
    return Table("per_model_analysis", "Per-model analysis", cols, rows,
                 kinds={"Accuracy": "share", "Macro-F1": "share", "Scenarios": "count"},
                 meta={"unit": "percent", "n": "scenarios per row in the last column"})


def table_interaction(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        import re as _re
        for step, gains in c["interaction"].items():
            nums = [int(x) for x in _re.findall(r"C([1-4])", contrast_name(step))]
            b, a = (nums + [None, None])[:2]
            for i, g in enumerate(gains, 1):
                exact = _step(c, g["model"], a, b) if a and b else None      # E9: from the counts
                rows.append([contrast_name(step), i, _name(d, g["model"]), exact if exact is not None else g["gain"]])
    cols = ["Step", "Rank", "Model", "Change"]
    return Table("condition_interaction", "Condition interaction: models ranked by the change at each step", cols,
                 rows, kinds={"Rank": "count", "Change": "points_prop"},
                 meta={"unit": "percentage points", "n": _n_text(c, "scenarios per condition")})


def table_best(d, model=None):
    c = _cmp(d)
    rows = []
    if c:
        for cu in order_contexts(c["best"].keys()):
            for k, v in sorted(c["best"][cu].items()):
                rows.append([ctx_short(cu), COND_NAME[k], _name(d, v["model"]), v["accuracy"]])
    cols = ["Context", "Condition", "Model", "Accuracy"]
    return Table("best_model_per_slot", "Model with the highest accuracy per context and condition", cols, rows,
                 kinds={"Accuracy": "share"}, meta={"unit": "percent", "n": _n_text(c, "scenarios per cell")})


def _sub(text, what=None):
    """The subtitle text; the n is added from ui/charts/ncount.py, computed from the data drawn (round 3, B2)."""
    return text


CARDS = [
    CardSpec("mod_accuracy_grid", "models", "Accuracy by context and condition, per model",
             _sub("Percent correct; one panel per model"), draw_grid, table_grid, per_model=False,
             legacy=("compare_models.fig_accuracy_grid",), height=560),
    CardSpec("mod_by_condition", "models", "Models side by side, per condition",
             _sub("Percent correct; one panel per condition; the models in their fixed order and colours"),
             draw_by_condition, table_by_condition, per_model=False, legacy=("compare_models.fig_model_by_condition",),
             height=440),
    CardSpec("mod_slope", "models", "Accuracy across conditions",
             _sub("Percent correct, all contexts together", "scenarios per point"), draw_slope,
             table_slope, per_model=False, legacy=("compare_models.fig_slope_chart",), height=300, span=1),
    CardSpec("mod_enrichment", "models", "Change from C1 to C3",
             _sub("C3 minus C1 in percentage points, per model and context; orange is a loss",
                  "scenarios per condition"), draw_enrichment,
             table_enrichment, per_model=False, legacy=("compare_models.fig_enrichment_gain",), height=300, span=1),
    CardSpec("mod_slope_cultures", "models", "Accuracy across conditions, per context",
             _sub("Percent correct; one panel per context; one shared scale from zero", "scenarios per point"),
             draw_slope_cultures, table_slope_cultures, per_model=False,
             legacy=("compare_models.fig_slope_chart (per culture)",), height=420),
    CardSpec("mod_marginal", "models", "Change between adjacent conditions",
             _sub("Change in accuracy in percentage points, all contexts together", "scenarios per condition"),
             draw_marginal, table_marginal, per_model=False, legacy=("compare_models.fig_marginal_heatmap",),
             height=260, span=1),
    CardSpec("mod_agreement", "models", "How often the models agree",
             _sub("Share of identical predictions, percent", "scenarios per cell"),
             draw_agreement, table_agreement, per_model=False,
             legacy=("compare_models.fig_agreement_matrix", "compare_models.model_agreement"), height=260, span=1),
    CardSpec("mod_difficulty", "models", "Item difficulty",
             _sub("Number of scenarios by how many models answered them correctly", "scenarios per cell"),
             draw_difficulty, table_difficulty, per_model=False,
             legacy=("compare_models.fig_item_difficulty", "compare_models.item_difficulty"), height=280),
    CardSpec("mod_summary", "models", "Model comparison summary",
             _sub("Overall and highest accuracy (percent), change from C1 to C3 (points), contexts with the highest and "
                  "lowest accuracy", "scenarios per cell"),
             draw_summary, table_summary, per_model=False, legacy=("compare_models.fig_summary_table",), height=150),
    CardSpec("mod_rankings", "models", "Rankings", "By overall accuracy and by the change from C1 to C3", None,
             table_rankings, per_model=False, legacy=("compare_models.print_rankings",)),
    CardSpec("mod_completeness", "models", "Completeness grid", "Scenarios per model, context and condition", None,
             table_completeness, per_model=False, legacy=("compare_models.print_completeness_grid",)),
    CardSpec("mod_tokens", "models", "Token usage", "Tokens per model, and per condition", None,
             table_tokens, per_model=False,
             legacy=("compare_models.print_cost_summary", "analyse_results.token_usage")),
    CardSpec("mod_per_model", "models", "Per-model analysis", "Accuracy and macro-F1 by condition and context (%)",
             None, table_per_model, per_model=False, legacy=("compare_models.analyse_per_model",),
             extra={"chart_of": "mod_slope"}),
    CardSpec("mod_interaction", "models", "Condition interaction", "Models ranked by the change at each step (points)",
             None, table_interaction, per_model=False, legacy=("compare_models.condition_interaction",), span=1,
             extra={"chart_of": "mod_marginal"}),
    CardSpec("mod_best_slot", "models", "Model with the highest accuracy per context and condition", "Accuracy (%)",
             None, table_best, per_model=False, legacy=("compare_models.best_model_per_slot",), span=1),
]
