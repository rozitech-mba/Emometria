"""Statistics tab: Statistical Analysis S1 to S9 and Statistical Plots P1 to P5, in the shared style.

Round 2: the analysis of Emometria 1.0.0 per model, stated as such (D5); differences in percentage points with two
decimals; p-values with four decimals and never 0; test statistics with their names; "significant" with the test
and the level; one shared scale per figure; contexts in the order of the house standard.
"""

from __future__ import annotations

import numpy as np

import statistical_visualization as SV
from ui import chart_style as CS, format as F, tokens as T
from ui.charts.base import CardSpec, no_data, sign_colour
from ui.data.contexts import cond_name, contrast_name, ctx_short, order_contexts
from ui.data.tables import Table

STEP_TITLES = ["C2 minus C1", "C3 minus C2", "C4 minus C3"]
NOTE_1_0 = ("Analysis of Emometria 1.0.0 (statistical_analysis.py), per model. The reference figures of Study 1 are "
            "those of tools/study1_reference.py, shown on Overview.")
LEVEL_MCNEMAR = "McNemar test, Bonferroni-adjusted over three contrasts, 0.05 level"
LEVEL_TREND = "Page's trend test, one-sided, 0.05 level"
LEVEL_OMNIBUS = "Cochran's Q test, 0.05 level"


def _rep(d, model):
    s = d.stats(model)
    return None if s.get("empty") else s["report"]


def _cultures(rep):
    return order_contexts([c for c in SV.CULTURES_ORDER if c in rep["per_culture"]])


def _entries(rep, col):
    return [("All contexts", rep["aggregate"]["contrasts"][col])] + \
        [(ctx_short(c), rep["per_culture"][c]["contrasts"][col]) for c in _cultures(rep)]


def _n(rep):
    """Scenarios per context (the n of one row of the per-context contrasts)."""
    sizes = sorted({v.get("n_items") for v in rep["per_culture"].values() if v.get("n_items")})
    return sizes[0] if sizes else rep["aggregate"].get("n_items")


# P1 / S5: one row per contrast, one shared scale, each row with its estimate and interval as text (C4, C5)
def draw_forest(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    axes = CS.subplots(fig, 3, 2, sharex="col", gridspec_kw={"width_ratios": [3.2, 1.6], "hspace": 0.25,
                                                             "wspace": 0.02})
    mono = CS.register_fonts()["mono"]
    allv = [100 * v for col in range(3) for _, c in _entries(rep, col)
            for v in (c["ci_95"]["ci_low"], c["ci_95"]["ci_high"])]
    lim = max(abs(min(allv)), abs(max(allv))) * 1.15
    for col in range(3):
        ax, side = axes[col]
        CS.style_axes(ax, grid_axis="x")
        side.axis("off")
        entries = _entries(rep, col)
        y = np.arange(len(entries))[::-1]
        for yi, (name, c) in zip(y, entries):
            delta, ci = 100 * c["delta"], c["ci_95"]
            colour = T.INK if name == "All contexts" else sign_colour(delta)
            ax.plot([100 * ci["ci_low"], 100 * ci["ci_high"]], [yi, yi], color=colour, linewidth=2.5,
                    solid_capstyle="round")
            ax.scatter([delta], [yi], marker="D" if name == "All contexts" else "o",
                       s=40 if name == "All contexts" else 26, color=colour, zorder=4, edgecolor=T.WHITE, linewidth=1)
            side.text(0.02, yi, F.points_with_interval(delta, 100 * ci["ci_low"], 100 * ci["ci_high"]),
                      va="center", fontsize=6.5, color=T.TEXT, family=mono, transform=side.transData)
        side.set_ylim(-0.6, len(entries) - 0.4)
        side.set_xlim(0, 1)
        ax.axvline(0, color=T.MUTED, linewidth=1.0, linestyle="--")
        ax.set_ylim(-0.6, len(entries) - 0.4)
        ax.set_yticks(y)
        ax.set_yticklabels([e[0] for e in entries], fontsize=7)
        ax.set_title(STEP_TITLES[col], loc="left", fontsize=8.5)
        ax.set_xlim(-lim, lim)
        ax.xaxis.set_major_formatter(F.axis_points())
    axes[2][0].set_xlabel("Difference in accuracy (points)")


def table_forest(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for col in range(3):
            for name, c in _entries(rep, col):
                rows.append([STEP_TITLES[col], name, c["delta"], c["ci_95"]["ci_low"], c["ci_95"]["ci_high"],
                             c["bonferroni"]["p_corrected"]])
    cols = ["Contrast", "Scope", "Difference", "CI low", "CI high", "Bonferroni p"]
    return Table("contrasts_ci", "Planned contrasts: difference in accuracy with 95% bootstrap interval", cols, rows,
                 kinds={"Difference": "points_prop", "CI low": "points_prop", "CI high": "points_prop",
                        "Bonferroni p": "p"},
                 meta={"unit": "percentage points", "n": F.n_line(_n(rep), "scenarios per context") if rep else ""})


# P2 / S6
def draw_effect(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    cultures = _cultures(rep)
    ax = CS.subplots(fig)[0][0]
    x = np.arange(len(cultures))
    bw = 0.26
    for j in range(3):
        vals = [abs(rep["per_culture"][c]["contrasts"][j]["cohens_h"]) for c in cultures]
        bars = ax.bar(x + (j - 1) * bw, vals, bw * 0.88, color=T.RAMP[j + 1], label=STEP_TITLES[j], linewidth=0)
        CS.bar_labels(ax, bars, vals, F.number, size=6.0, rotation=90)
    top = max([abs(c["cohens_h"]) for cu in cultures for c in rep["per_culture"][cu]["contrasts"]] + [0.85])
    ax.set_ylim(0, top * 1.3)
    n = len(cultures)
    ax.set_xlim(-0.6, n + 0.1)
    for v, lab in ((0.2, f"Small, {F.number(0.2)}"), (0.5, f"Medium, {F.number(0.5)}"),
                   (0.8, f"Large, {F.number(0.8)}")):
        # reference marks in the right margin only, never through a bar or its label (round 2, C6)
        ax.hlines(v, n - 0.45, n + 0.1, color=T.MUTED, linewidth=0.9, linestyle=":", zorder=1)
        ax.annotate(lab, (1.0, v), xycoords=("axes fraction", "data"), xytext=(4, 0), textcoords="offset points",
                    va="center", ha="left", fontsize=7, color=T.MUTED)
    ax.set_xticks(x)
    ax.set_xticklabels([ctx_short(c) for c in cultures])
    ax.yaxis.set_major_formatter(F.axis_number(1))
    ax.set_ylabel("Cohen's h, absolute value")
    CS.legend(ax)


def table_effect(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for c in _cultures(rep):
            rows.append([ctx_short(c)] + [rep["per_culture"][c]["contrasts"][j]["cohens_h"] for j in range(3)])
        rows.append(["All contexts"] + [rep["aggregate"]["contrasts"][j]["cohens_h"] for j in range(3)])
    cols = ["Scope"] + [f"Cohen's h, {s}" for s in STEP_TITLES]
    return Table("effect_sizes", "Effect sizes (Cohen's h) by context and contrast", cols, rows,
                 kinds={c: "stat" for c in cols[1:]},
                 meta={"unit": "Cohen's h", "n": F.n_line(_n(rep), "scenarios per context") if rep else ""})


# P3, P4 / S3, S7: labels beside the bars, never over another label or the reference line (C6)
def _hbars(fig, entries, crit, xlabel, name):
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="x")
    y = np.arange(len(entries))[::-1]
    vals = [e[1] for e in entries]
    colours = [(T.INK if e[0] == "All contexts" else T.PRIMARY) if e[3] else T.OFF_LINE for e in entries]
    ax.barh(y, vals, height=0.6, color=colours, linewidth=0)
    lo = min(0, min(vals))
    hi = max(max(vals), crit)
    ax.set_xlim(lo * 1.2 if lo < 0 else 0, hi * 2.3)
    for yi, (label, v, p, sig) in zip(y, entries):
        ax.annotate(f"{F.stat(name, v)}, {F.p(p)}, {'significant' if sig else 'not significant'}",
                    (max(v, crit), yi), xytext=(6, 0), textcoords="offset points", va="center", fontsize=7,
                    color=T.TEXT, zorder=5)
    ax.axvline(crit, color=T.MUTED, linewidth=1.0, linestyle="--", zorder=1)
    ax.set_yticks(y)
    ax.set_yticklabels([e[0] for e in entries], fontsize=7.5)
    ax.set_ylim(-0.6, len(entries) - 0.4)
    ax.xaxis.set_major_formatter(F.axis_number(0))
    ax.set_xlabel(xlabel)


def draw_trend(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    t = rep["aggregate"]["trend"]
    entries = [("All contexts", t["z"], t["p"], t["significant"])] + \
              [(ctx_short(c), rep["per_culture"][c]["trend"]["z"], rep["per_culture"][c]["trend"]["p"],
                rep["per_culture"][c]["trend"]["significant"]) for c in _cultures(rep)]
    _hbars(fig, entries, 1.645, f"z of Page's L; dashed line: critical value {F.number(1.645, 3)} (one-sided, "
                                "0.05 level)", "z")


def table_trend(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, t in [("All contexts", rep["aggregate"]["trend"])] + \
                       [(ctx_short(c), rep["per_culture"][c]["trend"]) for c in _cultures(rep)]:
            rows.append([name, t.get("L"), t["z"], t["p"], t.get("direction"), t["significant"]])
    cols = ["Scope", "Page's L", "z", "p", "Direction", f"Significant ({LEVEL_TREND})"]
    whole = all(r[1] is None or float(r[1]).is_integer() for r in rows)       # E7: a count is a whole number
    return Table("trend_test", "Monotonic trend test (Page's L)", cols, rows,
                 kinds={"Page's L": "count" if whole else "stat", "z": "stat", "p": "p"},
                 meta={"unit": "z", "n": F.n_line(_n(rep), "scenarios per context") if rep else ""})


def draw_omnibus(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    o = rep["aggregate"]["omnibus"]
    entries = [("All contexts", o["Q"], o["p"], o["significant"])] + \
              [(ctx_short(c), rep["per_culture"][c]["omnibus"]["Q"], rep["per_culture"][c]["omnibus"]["p"],
                rep["per_culture"][c]["omnibus"]["significant"]) for c in _cultures(rep)]
    _hbars(fig, entries, 7.815, f"Cochran's Q; dashed line: critical value {F.number(7.815)} (df = 3, 0.05 level)",
           "Q")


def table_omnibus(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, o in [("All contexts", rep["aggregate"]["omnibus"])] + \
                       [(ctx_short(c), rep["per_culture"][c]["omnibus"]) for c in _cultures(rep)]:
            rows.append([name, o["Q"], o.get("df"), o["p"], o["significant"]])
    cols = ["Scope", "Cochran's Q", "df", "p", f"Significant ({LEVEL_OMNIBUS})"]
    return Table("omnibus_test", "Omnibus test (Cochran's Q)", cols, rows,
                 kinds={"Cochran's Q": "stat", "df": "count", "p": "p"},
                 meta={"unit": "Q", "n": F.n_line(_n(rep), "scenarios per context") if rep else ""})


# P5: one shared scale (C4)
def draw_detail(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    axes = CS.subplots(fig, 1, 3, sharey=True, sharex=True)
    m = max([max(c["b_gains"], c["b_losses"]) for col in range(3) for _, c in _entries(rep, col)] + [1])
    handles = None
    for col in range(3):
        ax = axes[0][col]
        CS.style_axes(ax, grid_axis="x")
        entries = _entries(rep, col)
        y = np.arange(len(entries))[::-1]
        gains = [e[1]["b_gains"] for e in entries]
        losses = [e[1]["b_losses"] for e in entries]
        ax.barh(y + 0.19, gains, 0.34, color=T.PRIMARY, label="Gained: wrong to correct", linewidth=0)
        ax.barh(y - 0.19, [-v for v in losses], 0.34, color=T.ACCENT, label="Lost: correct to wrong", linewidth=0)
        for yi, g, l in zip(y, gains, losses):
            ax.annotate(F.signed_count(g), (g, yi + 0.19), xytext=(3, 0), textcoords="offset points", va="center",
                        fontsize=6.5, color=T.TEXT)
            ax.annotate(F.signed_count(-l), (-l, yi - 0.19), xytext=(-3, 0), textcoords="offset points",
                        va="center", ha="right", fontsize=6.5, color=T.TEXT)
        ax.set_xlim(-m * 1.45, m * 1.45)
        from matplotlib.ticker import MaxNLocator
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4, symmetric=True, steps=[1, 2, 5, 10]))
        ax.axvline(0, color=T.MUTED, linewidth=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels([e[0] for e in entries], fontsize=7)
        ax.set_title(STEP_TITLES[col], loc="left", fontsize=8.5)
        ax.xaxis.set_major_formatter(F.axis_count())
        ax.set_xlabel("Scenarios")
        if col == 0:
            handles = ax.get_legend_handles_labels()
    CS.fig_legend(fig, *handles, ncol=2)


def table_detail(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for col in range(3):
            for name, c in _entries(rep, col):
                rows.append([STEP_TITLES[col], name, c["b_gains"], c["b_losses"]])
    cols = ["Contrast", "Scope", "Gained", "Lost"]
    return Table("contrast_detail", "McNemar contrast detail: scenarios gained and lost at each step", cols, rows,
                 kinds={"Gained": "count", "Lost": "count"},
                 meta={"unit": "scenarios", "n": F.n_line(_n(rep), "scenarios per context") if rep else ""})


# S4, S8
TEST_COLS = ["Scope", "Contrast", "Accuracy from", "Accuracy to", "Difference", "Chi-square", "p", "Bonferroni p",
             "Significant after correction", "Cohen's h", "CI low", "CI high", "Gained", "Lost"]
TEST_KINDS = {"Accuracy from": "share", "Accuracy to": "share", "Difference": "points_prop", "Chi-square": "stat",
              "p": "p", "Bonferroni p": "p", "Cohen's h": "stat", "CI low": "points_prop", "CI high": "points_prop",
              "Gained": "count", "Lost": "count"}


def table_tests(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, block in [("All contexts", rep["aggregate"])] + \
                           [(ctx_short(c), rep["per_culture"][c]) for c in _cultures(rep)]:
            for c in block["contrasts"]:
                rows.append([name, contrast_name(c["label"]), c["acc_from"], c["acc_to"], c["delta"], c["chi2"],
                             c["p"], c["bonferroni"]["p_corrected"], c["bonferroni"]["significant_corrected"],
                             c["cohens_h"], c["ci_95"]["ci_low"], c["ci_95"]["ci_high"], c["b_gains"], c["b_losses"]])
    return Table("planned_contrasts", f"Planned contrasts ({LEVEL_MCNEMAR}), Cohen's h, bootstrap interval",
                 TEST_COLS, rows, kinds=TEST_KINDS,
                 meta={"unit": "percent and percentage points", "n": F.n_line(_n(rep), "scenarios per context")
                       if rep else ""})


def tests_display(d, model):
    """D1: the tests reshaped for the screen: one row per contrast and scope, units in the header."""
    t = table_tests(d, model)
    cols = ["Scope", "Contrast", "Difference", "95% interval", "p", "Bonferroni p", "Cohen's h"]
    rows = []
    for r in t.rows:
        rows.append([r[0], r[1], F.points_from(r[4], unit=False), F.interval(100 * r[10], 100 * r[11]),
                     F.p_value(r[6]), F.p_value(r[7]), F.number(r[9])])
    return Table("planned_contrasts", "", cols, rows, kinds={"p": "p", "Bonferroni p": "p", "Cohen's h": "stat",
                                                             "Difference": "points", "95% interval": "points"})


# S1
def table_accuracies(d, model):
    rep = _rep(d, model)
    rows = []
    labels = [cond_name(lab) for lab in rep["aggregate"]["accuracies"].keys()] if rep else []
    if rep:
        for name, block in [("All contexts", rep["aggregate"])] + \
                           [(ctx_short(c), rep["per_culture"][c]) for c in _cultures(rep)]:
            rows.append([name] + list(block["accuracies"].values()) + [block["n_items"]])
    cols = ["Scope"] + labels + ["Items"]
    return Table("accuracies", "Accuracy per condition", cols, rows,
                 kinds={**{c: "share" for c in labels}, "Items": "count"},
                 meta={"unit": "percent", "n": "items per scope in the last column"})


def accuracies_display(d, model):
    t = table_accuracies(d, model)
    cols = ["Scope", "C1", "C2", "C3", "C4", "n"]
    return Table("accuracies", "", cols, [r for r in t.rows],
                 kinds={c: "share_shown" for c in cols[1:5]} | {"n": "count"})   # the unit in the card subtitle


# S2
NORMALITY_NAMES = {"shapiro_stat": ("Shapiro-Wilk W", "stat"), "shapiro_p": ("p", "p"),
                   "normal": ("Normally distributed (0.05 level)", "text")}


def table_normality(d, model):
    rep = _rep(d, model)
    n = rep["aggregate"]["normality"] if rep else {}
    cols = ["Test"] + [NORMALITY_NAMES.get(k, (k.replace("_", " ").capitalize(), "text"))[0] for k in n]
    kinds = {NORMALITY_NAMES[k][0]: NORMALITY_NAMES[k][1] for k in n if k in NORMALITY_NAMES}
    rows = [["Shapiro-Wilk"] + list(n.values())] if n else []          # E2: a short first cell
    return Table("normality", "Normality check (Shapiro-Wilk)", cols, rows, kinds=kinds,
                 meta={"unit": "W and p", "n": "per-item residuals (at most 5,000, seed 42)"})


def normality_display(d, model):
    """E2: the normality check on the screen as two lines of label and value (the download keeps its columns)."""
    rep = _rep(d, model)
    n = rep["aggregate"]["normality"] if rep else {}
    rows = []
    for k, v in n.items():
        name, kind = NORMALITY_NAMES.get(k, (k.replace("_", " ").capitalize(), "text"))
        rows.append([f"Shapiro-Wilk {name}" if name == "p" else name, F.cell(v, kind)])
    return Table("normality", "", ["Quantity", "Value"], rows)


# S9
def table_summary(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        s = rep["summary"]
        rows.append([f"Conditions differ ({LEVEL_OMNIBUS})", s["omnibus_significant"]])
        rows.append([f"Monotonic trend ({LEVEL_TREND})", s["trend_significant"]])
        for label, sig in s["contrasts_significant"].items():
            rows.append([f"{contrast_name(label)} ({LEVEL_MCNEMAR})", sig])
        ctx = order_contexts(s["cultures_with_significant_trend"])
        rows.append([f"Contexts with a significant trend ({LEVEL_TREND})", ", ".join(ctx_short(c) for c in ctx)
                     or "none"])
    return Table("stat_summary", "Summary of the statistical analysis (Emometria 1.0.0)", ["Finding", "Significant"],
                 rows, meta={"unit": "yes or no", "n": F.n_line(_n(rep), "scenarios per context") if rep else ""})


def _sub(text, what=None):
    """The subtitle text; the n is added from ui/charts/ncount.py, computed from the data drawn (round 3, B2)."""
    return text


CARDS = [
    CardSpec("stat_forest", "statistics", "Planned contrasts with 95% bootstrap intervals",
             _sub("Difference in accuracy in percentage points; diamonds pool all contexts; one shared scale"),
             draw_forest, table_forest,
             legacy=("statistical_visualization.plot_forest", "statistical_analysis.bootstrap_ci_diff"), height=600),
    CardSpec("stat_effect", "statistics", "Effect sizes", _sub("Cohen's h (absolute value) by context and contrast"),
             draw_effect, table_effect,
             legacy=("statistical_visualization.plot_effect_sizes", "statistical_analysis.cohens_h"), height=320),
    CardSpec("stat_trend", "statistics", "Does accuracy rise with more context?",
             _sub(f"z of Page's L; dark bars are significant ({LEVEL_TREND})"), draw_trend, table_trend,
             legacy=("statistical_visualization.plot_trend_significance", "statistical_analysis.page_trend_test"),
             height=300, span=1),
    CardSpec("stat_omnibus", "statistics", "Do the conditions differ?",
             _sub(f"Cochran's Q; dark bars are significant ({LEVEL_OMNIBUS})"),
             draw_omnibus, table_omnibus,
             legacy=("statistical_visualization.plot_omnibus_summary", "statistical_analysis.cochrans_q"),
             height=300, span=1),
    CardSpec("stat_contrast_detail", "statistics", "Scenarios gained and lost at each step",
             _sub("The discordant pairs behind each McNemar test: lost to the left, gained to the right; one shared "
                  "scale"), draw_detail, table_detail,
             legacy=("statistical_visualization.plot_contrast_detail", "statistical_analysis.mcnemar_test"),
             height=330),
    CardSpec("stat_tests", "statistics", "The tests",
             _sub(f"{LEVEL_MCNEMAR}; differences in points, interval in points; the download has every column"),
             None, table_tests, legacy=("statistical_analysis.mcnemar_test", "statistical_analysis.bonferroni_correct"),
             extra={"display": tests_display, "chart_of": "stat_forest"}),
    CardSpec("stat_accuracies", "statistics", "Accuracies", "Accuracy per condition (%), pooled and per context",
             None, table_accuracies, legacy=("statistical_analysis.run_analysis accuracies",),
             extra={"display": accuracies_display, "chart_of": "acc_by_condition"}),
    CardSpec("stat_normality", "statistics", "Normality check",
             "Shapiro-Wilk on the residuals of the per-item scores (at most 5,000, seed 42)",
             None, table_normality, legacy=("statistical_analysis.test_normality",), span=1,
             extra={"display": normality_display}),
    CardSpec("stat_summary", "statistics", "Summary", "What the statistical analysis of Emometria 1.0.0 concludes",
             None, table_summary, legacy=("statistical_analysis.run_analysis summary",)),
]
