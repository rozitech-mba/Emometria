"""Statistics tab: Statistical Analysis S1 to S9 and Statistical Plots P1 to P5, in the shared style."""

from __future__ import annotations

import numpy as np

import statistical_visualization as SV
from ui import chart_style as CS, tokens as T
from ui.charts.base import CardSpec, no_data, ref_line, sign_colour
from ui.data.tables import Table

CONTRASTS = ["No context to country label", "Country label to rich prompt", "Rich prompt to rich and cited"]
SHORT = ["To country", "To rich", "To cited"]


def _rep(d, model):
    s = d.stats(model)
    return None if s.get("empty") else s["report"]


def _cultures(rep):
    return [c for c in SV.CULTURES_ORDER if c in rep["per_culture"]]


def _stars(p):
    return " ***" if p < 0.001 else " **" if p < 0.01 else " *" if p < 0.05 else ""


# P1 / S5
def draw_forest(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    cultures = _cultures(rep)
    axes = CS.subplots(fig, 1, 3, sharey=True)
    for col in range(3):
        ax = axes[0][col]
        CS.style_axes(ax, grid_axis="x")
        entries = [("All", rep["aggregate"]["contrasts"][col])] + \
                  [(c, rep["per_culture"][c]["contrasts"][col]) for c in cultures]
        y = np.arange(len(entries))[::-1]
        labels = []
        for yi, (name, c) in zip(y, entries):
            delta, ci = 100 * c["delta"], c["ci_95"]
            colour = T.INK if name == "All" else sign_colour(delta)
            ax.plot([100 * ci["ci_low"], 100 * ci["ci_high"]], [yi, yi], color=colour, linewidth=2.5,
                    solid_capstyle="round")
            ax.scatter([delta], [yi], marker="D" if name == "All" else "o", s=46 if name == "All" else 30,
                       color=colour, zorder=4, edgecolor=T.WHITE, linewidth=1)
            labels.append(f"{name}{_stars(c['bonferroni']['p_corrected'])}")
        ax.axvline(0, color=T.MUTED, linewidth=1.0, linestyle="--")
        ax.set_yticks(y)
        ax.set_yticklabels(labels)
        ax.set_title(SHORT[col], loc="left")
        ax.set_xlabel("Accuracy difference, pp")


def table_forest(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for col in range(3):
            for name, c in [("All", rep["aggregate"]["contrasts"][col])] + \
                           [(cu, rep["per_culture"][cu]["contrasts"][col]) for cu in _cultures(rep)]:
                rows.append([CONTRASTS[col], name, c["delta"], c["ci_95"]["ci_low"], c["ci_95"]["ci_high"],
                             c["bonferroni"]["p_corrected"]])
    return Table("forest_plot", "Planned contrasts: accuracy difference with 95% bootstrap interval",
                 ["Contrast", "Scope", "Difference", "CI low", "CI high", "Bonferroni p"], rows)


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
        bars = ax.bar(x + (j - 1) * bw, vals, bw * 0.88, color=T.RAMP[j + 1], label=SHORT[j], linewidth=0)
        CS.bar_labels(ax, bars, vals, "{:.2f}", size=6.5)
    top = max([abs(c["cohens_h"]) for cu in cultures for c in rep["per_culture"][cu]["contrasts"]] + [0.85])
    ax.set_ylim(0, top * 1.12)
    for v, lab in ((0.2, "Small"), (0.5, "Medium"), (0.8, "Large")):
        ref_line(ax, v, lab, vertical=False, style=":")
    ax.set_xticks(x)
    ax.set_xticklabels(cultures)
    ax.set_ylabel("|Cohen's h|")
    CS.legend(ax)


def table_effect(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for c in _cultures(rep):
            rows.append([c] + [rep["per_culture"][c]["contrasts"][j]["cohens_h"] for j in range(3)])
        rows.append(["All"] + [rep["aggregate"]["contrasts"][j]["cohens_h"] for j in range(3)])
    return Table("effect_sizes", "Effect sizes (Cohen's h) by culture and contrast", ["Scope"] + CONTRASTS, rows)


# P3, P4 / S3, S7
def _hbars(fig, entries, value_key, crit, crit_label, xlabel, fmt):
    ax = CS.subplots(fig)[0][0]
    CS.style_axes(ax, grid_axis="x")
    y = np.arange(len(entries))[::-1]
    vals = [e[1] for e in entries]
    colours = [(T.INK if e[0] == "All" else T.PRIMARY) if e[3] else T.OFF_LINE for e in entries]
    bars = ax.barh(y, vals, height=0.6, color=colours, linewidth=0)
    lo = min(0, min(vals))
    hi = max(max(vals), crit) * 1.35
    ax.set_xlim(lo * 1.2 if lo < 0 else 0, hi)
    for yi, (name, v, p, sig) in zip(y, entries):
        ax.annotate(f"{fmt(v)}, {CS.fmt_p(p)}, {'significant' if sig else 'not significant'}", (max(v, 0), yi),
                    xytext=(5, 0), textcoords="offset points", va="center", fontsize=7.5, color=T.TEXT, zorder=5,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": T.WHITE, "edgecolor": "none"})
    ref_line(ax, crit, crit_label, at_bottom=True)
    ax.set_yticks(y)
    ax.set_yticklabels([e[0] for e in entries])
    ax.set_xlabel(xlabel)


def draw_trend(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    t = rep["aggregate"]["trend"]
    entries = [("All", t["z"], t["p"], t["significant"])] + \
              [(c, rep["per_culture"][c]["trend"]["z"], rep["per_culture"][c]["trend"]["p"],
                rep["per_culture"][c]["trend"]["significant"]) for c in _cultures(rep)]
    _hbars(fig, entries, "z", 1.645, "p = .05 (one-sided)", "Page's L, z-score", lambda v: f"z = {v:.2f}")


def table_trend(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, t in [("All", rep["aggregate"]["trend"])] + [(c, rep["per_culture"][c]["trend"]) for c in _cultures(rep)]:
            rows.append([name, t.get("L"), t["z"], t["p"], t.get("direction"), t["significant"]])
    return Table("trend_test", "Monotonic trend test (Page's L)", ["Scope", "L", "z", "p", "Direction", "Significant"],
                 rows)


def draw_omnibus(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    o = rep["aggregate"]["omnibus"]
    entries = [("All", o["Q"], o["p"], o["significant"])] + \
              [(c, rep["per_culture"][c]["omnibus"]["Q"], rep["per_culture"][c]["omnibus"]["p"],
                rep["per_culture"][c]["omnibus"]["significant"]) for c in _cultures(rep)]
    _hbars(fig, entries, "Q", 7.815, "critical value, df = 3", "Cochran's Q", lambda v: f"Q = {v:.1f}")


def table_omnibus(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, o in [("All", rep["aggregate"]["omnibus"])] + [(c, rep["per_culture"][c]["omnibus"]) for c in _cultures(rep)]:
            rows.append([name, o["Q"], o.get("df"), o["p"], o["significant"]])
    return Table("omnibus_test", "Omnibus test (Cochran's Q)", ["Scope", "Q", "df", "p", "Significant"], rows)


# P5
def draw_detail(fig, d, model):
    rep = _rep(d, model)
    if rep is None:
        return no_data(fig, d.stats(model).get("error", "No data"))
    cultures = _cultures(rep)
    axes = CS.subplots(fig, 1, 3, sharey=True)
    for col in range(3):
        ax = axes[0][col]
        CS.style_axes(ax, grid_axis="x")
        entries = [("All", rep["aggregate"]["contrasts"][col])] + \
                  [(c, rep["per_culture"][c]["contrasts"][col]) for c in cultures]
        y = np.arange(len(entries))[::-1]
        gains = [e[1]["b_gains"] for e in entries]
        losses = [e[1]["b_losses"] for e in entries]
        ax.barh(y + 0.18, gains, 0.34, color=T.PRIMARY, label="Gained: wrong to correct", linewidth=0)
        ax.barh(y - 0.18, [-v for v in losses], 0.34, color=T.ACCENT, label="Lost: correct to wrong", linewidth=0)
        m = max(gains + losses + [1])
        for yi, g, l in zip(y, gains, losses):
            ax.annotate(f"+{g}", (g, yi + 0.18), xytext=(3, 0), textcoords="offset points", va="center",
                        fontsize=7, color=T.TEXT)
            ax.annotate(f"-{l}", (-l, yi - 0.18), xytext=(-3, 0), textcoords="offset points", va="center",
                        ha="right", fontsize=7, color=T.TEXT)
        ax.set_xlim(-m * 1.35, m * 1.35)
        ax.axvline(0, color=T.MUTED, linewidth=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels([e[0] for e in entries])
        ax.set_title(SHORT[col], loc="left")
        ax.set_xlabel("Items")
        if col == 0:
            handles = ax.get_legend_handles_labels()
    CS.fig_legend(fig, *handles, ncol=2)


def table_detail(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for col in range(3):
            for name, c in [("All", rep["aggregate"]["contrasts"][col])] + \
                           [(cu, rep["per_culture"][cu]["contrasts"][col]) for cu in _cultures(rep)]:
                rows.append([CONTRASTS[col], name, c["b_gains"], c["b_losses"]])
    return Table("contrast_detail", "McNemar contrast detail: items gained and lost at each step",
                 ["Contrast", "Scope", "Gained", "Lost"], rows)


# S4, S8
def table_tests(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, block in [("All", rep["aggregate"])] + [(c, rep["per_culture"][c]) for c in _cultures(rep)]:
            for c in block["contrasts"]:
                rows.append([name, c["label"], c["acc_from"], c["acc_to"], c["delta"], c["chi2"], c["p"],
                             c["bonferroni"]["p_corrected"], c["bonferroni"]["significant_corrected"], c["cohens_h"],
                             c["ci_95"]["ci_low"], c["ci_95"]["ci_high"], c["b_gains"], c["b_losses"]])
    return Table("planned_contrasts", "Planned contrasts (McNemar), Bonferroni, Cohen's h, bootstrap interval",
                 ["Scope", "Contrast", "Accuracy from", "Accuracy to", "Difference", "Chi-square", "p",
                  "Bonferroni p", "Significant after correction", "Cohen's h", "CI low", "CI high", "Gained", "Lost"],
                 rows)


# S1
def table_accuracies(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        for name, block in [("All", rep["aggregate"])] + [(c, rep["per_culture"][c]) for c in _cultures(rep)]:
            rows.append([name] + list(block["accuracies"].values()) + [block["n_items"]])
    labels = list(rep["aggregate"]["accuracies"].keys()) if rep else []
    return Table("accuracies", "Accuracy per condition", ["Scope"] + labels + ["Items"], rows)


# S2
def table_normality(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        n = rep["aggregate"]["normality"]
        rows = [[k, v] for k, v in n.items()]
    return Table("normality", "Normality check (Shapiro-Wilk)", ["Quantity", "Value"], rows)


# S9
def table_summary(d, model):
    rep = _rep(d, model)
    rows = []
    if rep:
        s = rep["summary"]
        rows.append(["Omnibus effect significant", s["omnibus_significant"]])
        rows.append(["Monotonic trend significant", s["trend_significant"]])
        for label, sig in s["contrasts_significant"].items():
            rows.append([f"Contrast {label} significant after correction", sig])
        rows.append(["Cultures with a significant trend", ", ".join(s["cultures_with_significant_trend"]) or "none"])
    return Table("statistical_summary", "Summary of the statistical analysis", ["Finding", "Value"], rows)


CARDS = [
    CardSpec("stat_forest", "statistics", "Planned contrasts with 95% bootstrap intervals",
             "Difference in percentage points; diamonds pool all cultures; stars: Bonferroni p below .05, .01, .001", draw_forest, table_forest,
             legacy=("statistical_visualization.plot_forest", "statistical_analysis.bootstrap_ci_diff"), height=320),
    CardSpec("stat_effect", "statistics", "Effect sizes", "Cohen's h by culture and contrast", draw_effect,
             table_effect, legacy=("statistical_visualization.plot_effect_sizes", "statistical_analysis.cohens_h"),
             height=300),
    CardSpec("stat_trend", "statistics", "Does accuracy rise with more context?",
             "Page's trend test, z-scores; dark bars are significant", draw_trend, table_trend,
             legacy=("statistical_visualization.plot_trend_significance", "statistical_analysis.page_trend_test"),
             height=300, span=1),
    CardSpec("stat_omnibus", "statistics", "Do the conditions differ?", "Cochran's Q; dark bars are significant",
             draw_omnibus, table_omnibus,
             legacy=("statistical_visualization.plot_omnibus_summary", "statistical_analysis.cochrans_q"),
             height=300, span=1),
    CardSpec("stat_contrast_detail", "statistics", "Items gained and lost at each step",
             "The discordant pairs behind each McNemar test: lost to the left, gained to the right", draw_detail, table_detail,
             legacy=("statistical_visualization.plot_contrast_detail", "statistical_analysis.mcnemar_test"),
             height=320),
    CardSpec("stat_tests", "statistics", "The tests", "McNemar, Bonferroni, Cohen's h and the bootstrap interval",
             None, table_tests, legacy=("statistical_analysis.mcnemar_test", "statistical_analysis.bonferroni_correct")),
    CardSpec("stat_accuracies", "statistics", "Accuracies", "Per condition, pooled and per culture", None,
             table_accuracies, legacy=("statistical_analysis.run_analysis accuracies",), span=1),
    CardSpec("stat_normality", "statistics", "Normality check", "Shapiro-Wilk on the per-item scores", None,
             table_normality, legacy=("statistical_analysis.test_normality",), span=1),
    CardSpec("stat_summary", "statistics", "Summary", "What the statistical analysis concludes", None, table_summary,
             legacy=("statistical_analysis.run_analysis summary",)),
]
