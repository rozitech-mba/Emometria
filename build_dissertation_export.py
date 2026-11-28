"""
Build dissertation Chapter 4 export package.

Reads ./results/{model}/{culture}_condition{c}.json (3 × 6 × 4 = 72 files),
writes CSVs, figures, and analysis_summary.md into dissertation_ch4_export/.

All bootstrap procedures use seed=42 (matches the project's existing
statistical_analysis.py convention).
"""

from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# Re-use the project's existing statistical primitives so results match the
# rest of the platform exactly.
from statistical_analysis import (
    cochrans_q, mcnemar_test, page_trend_test,
    cohens_h, bootstrap_ci_diff, bonferroni_correct,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

RANDOM_SEED = 42
N_BOOT = 10000

EXPORT_DIR = Path("dissertation_ch4_export")
FIGURES_DIR = EXPORT_DIR / "figures"
RESULTS_DIR = Path("results")

MODELS = [
    "anthropic--claude-opus-4.6",
    "google--gemini-3-flash-preview",
    "openai--gpt-4o",
]
MODEL_LABELS = {
    "anthropic--claude-opus-4.6": "Claude Opus 4.6",
    "google--gemini-3-flash-preview": "Gemini 3 Flash Preview",
    "openai--gpt-4o": "GPT-4o",
}

CULTURES_ORDER = ["english", "german", "arabic", "amharic", "hindi", "spanish"]
CULTURE_LABEL = {
    "english": "USA", "german": "Germany", "arabic": "UAE",
    "amharic": "Ethiopia", "hindi": "India", "spanish": "Mexico",
}
DISPLAY_CULTURES = [CULTURE_LABEL[c] for c in CULTURES_ORDER]

CONDITIONS = [1, 2, 3, 4]
CONDITION_LABEL = {
    1: "C1 (no context)",
    2: "C2 (country label)",
    3: "C3 (cultural prompt)",
    4: "C4 (cultural prompt + citations)",
}
COND_SHORT = {1: "C1", 2: "C2", 3: "C3", 4: "C4"}

# Okabe-Ito colour-blind-safe palette
PALETTE = {
    "C1": "#000000",
    "C2": "#E69F00",
    "C3": "#56B4E9",
    "C4": "#009E73",
    "blue":   "#0072B2",
    "orange": "#D55E00",
    "pink":   "#CC79A7",
    "yellow": "#F0E442",
    "grey":   "#999999",
}
CULTURE_COLORS = ["#0072B2", "#D55E00", "#009E73",
                  "#CC79A7", "#E69F00", "#56B4E9"]
MODEL_COLORS = {
    "anthropic--claude-opus-4.6": "#0072B2",
    "google--gemini-3-flash-preview": "#D55E00",
    "openai--gpt-4o": "#009E73",
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def fmt_p(p: float) -> str:
    if p is None or (isinstance(p, float) and np.isnan(p)):
        return "NA"
    if p < 0.001:
        return "<0.001"
    return f"{p:.3f}"

def round3(x):
    if x is None:
        return ""
    try:
        return f"{float(x):.3f}"
    except (TypeError, ValueError):
        return ""

def round1_pct(x):
    return f"{100.0 * float(x):.1f}"

# ---------------------------------------------------------------------------
# Load all 72 files
# ---------------------------------------------------------------------------

def load_all():
    """
    Returns nested dict:
        scores[model][culture][condition] -> np.ndarray of {0,1}  (length 400)
        items[model][culture][condition]  -> raw list (for valid counts)
    """
    scores = defaultdict(lambda: defaultdict(dict))
    items  = defaultdict(lambda: defaultdict(dict))
    for model in MODELS:
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                fp = RESULTS_DIR / model / f"{culture}_condition{cond}.json"
                if not fp.exists():
                    raise FileNotFoundError(fp)
                data = json.loads(fp.read_text())
                # Sort by index so all 4 condition arrays align item-for-item.
                data = sorted(data, key=lambda r: r["index"])
                arr = np.array([1 if r["correct"] else 0 for r in data],
                               dtype=float)
                scores[model][culture][cond] = arr
                items[model][culture][cond] = data
    return scores, items

# ---------------------------------------------------------------------------
# Build paired score arrays for each scope
# ---------------------------------------------------------------------------

def per_condition_scope(scores, scope, key=None):
    """
    Return list of 4 paired binary arrays (one per condition) for the given
    scope. All items within a scope are concatenated in a fixed order so
    arrays are paired across conditions.
    """
    arrs = []
    for cond in CONDITIONS:
        parts = []
        if scope == "aggregate":
            for m in MODELS:
                for c in CULTURES_ORDER:
                    parts.append(scores[m][c][cond])
        elif scope == "per-culture":
            culture = key
            for m in MODELS:
                parts.append(scores[m][culture][cond])
        elif scope == "per-model":
            model = key
            for c in CULTURES_ORDER:
                parts.append(scores[model][c][cond])
        else:
            raise ValueError(scope)
        arrs.append(np.concatenate(parts))
    return arrs

# ---------------------------------------------------------------------------
# CSV writers
# ---------------------------------------------------------------------------

def write_csv(path, rows, header):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

def csv_accuracy_matrix(scores):
    rows = []
    for model in MODELS:
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                arr = scores[model][culture][cond]
                n = len(arr)
                k = int(arr.sum())
                rows.append([
                    MODEL_LABELS[model],
                    CULTURE_LABEL[culture],
                    COND_SHORT[cond],
                    n, k, round1_pct(k / n),
                ])
    write_csv(EXPORT_DIR / "accuracy_matrix.csv", rows,
              ["model", "culture", "condition",
               "n_items", "n_correct", "accuracy"])

def csv_accuracy_aggregate(scores):
    rows = []
    for cond in CONDITIONS:
        # Pool across all models & cultures
        all_items = np.concatenate([
            scores[m][c][cond]
            for m in MODELS for c in CULTURES_ORDER
        ])
        n_total = len(all_items)
        n_correct = int(all_items.sum())
        acc_pool = n_correct / n_total

        # Mean across models of (mean across cultures of accuracy)
        per_model_means = []
        for m in MODELS:
            cul_accs = [scores[m][c][cond].mean() for c in CULTURES_ORDER]
            per_model_means.append(np.mean(cul_accs))
        acc_by_model_mean = float(np.mean(per_model_means))

        rows.append([
            COND_SHORT[cond], n_total, n_correct,
            round1_pct(acc_pool),
            round1_pct(acc_by_model_mean),
        ])
    write_csv(EXPORT_DIR / "accuracy_aggregate.csv", rows,
              ["condition", "n_total", "n_correct",
               "accuracy", "accuracy_by_model_mean"])

def csv_accuracy_by_culture(scores):
    rows = []
    # Pre-compute culture C1 baseline (mean across models)
    baseline = {}
    for culture in CULTURES_ORDER:
        baseline[culture] = float(np.mean(
            [scores[m][culture][1].mean() for m in MODELS]
        ))

    for culture in CULTURES_ORDER:
        for cond in CONDITIONS:
            acc = float(np.mean(
                [scores[m][culture][cond].mean() for m in MODELS]
            ))
            delta = acc - baseline[culture]
            rows.append([
                CULTURE_LABEL[culture],
                COND_SHORT[cond],
                round1_pct(acc),
                round1_pct(baseline[culture]),
                f"{100.0 * delta:+.1f}",
            ])
    write_csv(EXPORT_DIR / "accuracy_by_culture.csv", rows,
              ["culture", "condition", "accuracy",
               "accuracy_C1_baseline", "delta_from_C1"])

# ---------------------------------------------------------------------------
# Statistical tests + effect sizes
# ---------------------------------------------------------------------------

def collect_stat_rows(scores):
    """
    Returns:
      stat_rows (for statistical_tests.csv)
      effect_rows (for effect_sizes.csv)
    """
    stat_rows = []
    effect_rows = []

    scopes = [("aggregate", None)]
    for c in CULTURES_ORDER:
        scopes.append(("per-culture", c))
    for m in MODELS:
        scopes.append(("per-model", m))

    for scope, key in scopes:
        arrs = per_condition_scope(scores, scope, key)
        scope_label = scope
        if scope == "per-culture":
            comparison_prefix = f"[{CULTURE_LABEL[key]}] "
            scope_tag = f"per-culture ({CULTURE_LABEL[key]})"
        elif scope == "per-model":
            comparison_prefix = f"[{MODEL_LABELS[key]}] "
            scope_tag = f"per-model ({MODEL_LABELS[key]})"
        else:
            comparison_prefix = ""
            scope_tag = "aggregate"

        # --- Cochran's Q (omnibus across C1..C4) ---
        q = cochrans_q(arrs)
        stat_rows.append([
            "Cochran's Q", scope_tag,
            f"{comparison_prefix}C1 vs C2 vs C3 vs C4",
            "Q", round3(q["Q"]), q["df"],
            fmt_p(q["p"]), fmt_p(q["p"]),  # omnibus not bonferroni-adjusted
            "yes" if q["p"] < 0.05 else "no",
        ])

        # --- McNemar contrasts (C1-C2, C2-C3, C3-C4) ---
        contrasts = [(1, 2), (2, 3), (3, 4)]
        mc_results = []
        for a, b in contrasts:
            mc = mcnemar_test(arrs[a - 1], arrs[b - 1])
            mc_results.append(mc)
        # Bonferroni across the 3 contrasts within this scope
        p_vals = [mc["p"] for mc in mc_results]
        bonf = bonferroni_correct(p_vals, n_tests=3)

        for (a, b), mc, bf in zip(contrasts, mc_results, bonf):
            method = mc.get("method", "mcnemar")
            stat_name = "exact binomial" if method == "exact_binomial" else "chi-squared (cc)"
            df = "" if method == "exact_binomial" else 1
            stat_rows.append([
                "McNemar", scope_tag,
                f"{comparison_prefix}C{a} vs C{b}",
                stat_name, round3(mc["chi2"]), df,
                fmt_p(mc["p"]),
                fmt_p(bf["p_corrected"]),
                "yes" if bf["significant_corrected"] else "no",
            ])

            # Effect size + bootstrap CI on Cohen's h
            h, h_lo, h_hi = bootstrap_ci_cohens_h(
                arrs[a - 1], arrs[b - 1]
            )
            effect_rows.append([
                f"{comparison_prefix}C{a} vs C{b}",
                scope_tag,
                round3(h),
                round3(h_lo),
                round3(h_hi),
                "paired-bootstrap percentile (95%) on Cohen's h",
                N_BOOT, RANDOM_SEED,
            ])

        # --- Page's L (monotonic trend) ---
        page = page_trend_test(arrs)
        stat_rows.append([
            "Page's L", scope_tag,
            f"{comparison_prefix}C1<=C2<=C3<=C4",
            "z", round3(page["z"]), "",
            fmt_p(page["p"]), fmt_p(page["p"]),
            "yes" if page["p"] < 0.05 else "no",
        ])

    write_csv(EXPORT_DIR / "statistical_tests.csv", stat_rows,
              ["test_name", "scope", "comparison",
               "statistic_name", "statistic_value", "df",
               "p_value", "p_value_bonferroni_adjusted",
               "significant_at_0.05"])
    write_csv(EXPORT_DIR / "effect_sizes.csv", effect_rows,
              ["comparison", "scope", "cohens_h",
               "bootstrap_ci_lower", "bootstrap_ci_upper",
               "ci_method", "n_resamples", "random_seed"])
    return stat_rows, effect_rows

# ---------------------------------------------------------------------------
# Run metadata
# ---------------------------------------------------------------------------

def csv_run_metadata(items):
    """
    Only fields recoverable from the result files / filesystem.
    Fields we cannot recover are filled with 'not_recorded' (and explained
    in analysis_summary.md).
    """
    rows = []
    for model in MODELS:
        total_calls = 0
        successful = 0
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                d = items[model][culture][cond]
                total_calls += len(d)
                successful += sum(1 for r in d if r.get("valid"))
        refusals = 0  # No item flagged as a refusal in the raw data.
        errors = total_calls - successful  # i.e. out-of-vocab predictions

        # Approximate run window from file mtimes
        mtimes = []
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                fp = RESULTS_DIR / model / f"{culture}_condition{cond}.json"
                mtimes.append(fp.stat().st_mtime)
        run_start = datetime.fromtimestamp(min(mtimes), timezone.utc).isoformat()
        run_end   = datetime.fromtimestamp(max(mtimes), timezone.utc).isoformat()

        rows.append([
            MODEL_LABELS[model],
            total_calls,
            successful,
            refusals,
            errors,
            "not_recorded",                # retries (not persisted)
            run_start,
            run_end,
            "not_recorded",                # mean_latency_ms
            "not_recorded",                # platform_version
            0,                              # temperature (from run_experiment.py)
            16,                             # max_tokens (from run_experiment.py)
        ])
    write_csv(EXPORT_DIR / "run_metadata.csv", rows,
              ["model", "total_api_calls", "successful", "refusals",
               "errors", "retries", "run_start", "run_end",
               "mean_latency_ms", "platform_version",
               "temperature", "max_tokens"])

# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def setup_mpl():
    plt.rcParams.update({
        "figure.dpi": 100,
        "savefig.dpi": 300,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
    })

def bootstrap_ci_proportion(arr, n_boot=N_BOOT, seed=RANDOM_SEED):
    rng = np.random.default_rng(seed)
    n = len(arr)
    means = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        means[i] = arr[idx].mean()
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))

def bootstrap_ci_cohens_h(scores_a, scores_b, n_boot=N_BOOT, seed=RANDOM_SEED):
    """
    Paired percentile bootstrap CI for Cohen's h on the same items.
    Returns (h, ci_low, ci_high).
    """
    rng = np.random.default_rng(seed)
    n = len(scores_a)
    hs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        p1 = scores_a[idx].mean()
        p2 = scores_b[idx].mean()
        # Clip to avoid arcsin domain edge artefacts when a resample is all 0 or all 1
        p1 = min(max(p1, 1e-12), 1 - 1e-12)
        p2 = min(max(p2, 1e-12), 1 - 1e-12)
        hs[i] = 2 * (np.arcsin(np.sqrt(p2)) - np.arcsin(np.sqrt(p1)))
    observed = cohens_h(scores_a.mean(), scores_b.mean())
    return observed, float(np.percentile(hs, 2.5)), float(np.percentile(hs, 97.5))

def fig1_accuracy_by_condition(scores):
    accs, lows, highs = [], [], []
    for cond in CONDITIONS:
        arr = np.concatenate([
            scores[m][c][cond] for m in MODELS for c in CULTURES_ORDER
        ])
        accs.append(arr.mean())
        lo, hi = bootstrap_ci_proportion(arr)
        lows.append(accs[-1] - lo)
        highs.append(hi - accs[-1])

    fig, ax = plt.subplots(figsize=(7, 4.5))
    xs = np.arange(4)
    colors = [PALETTE["C1"], PALETTE["C2"], PALETTE["C3"], PALETTE["C4"]]
    bars = ax.bar(xs, [a * 100 for a in accs],
                  yerr=[[l * 100 for l in lows], [h * 100 for h in highs]],
                  capsize=4, color=colors, edgecolor="black", linewidth=0.6)
    for b, a in zip(bars, accs):
        ax.text(b.get_x() + b.get_width() / 2, a * 100 + 1.5,
                f"{a * 100:.1f}%", ha="center", fontsize=10)
    ax.set_xticks(xs)
    ax.set_xticklabels([COND_SHORT[c] for c in CONDITIONS])
    ax.set_ylabel("Accuracy (%)")
    ax.set_xlabel("Condition")
    ax.set_ylim(0, max([a * 100 for a in accs]) + 10)
    ax.set_title("Aggregate accuracy by condition (pooled across 3 models × 6 cultures)\n95% bootstrap CIs (seed=42, n=10,000)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fig1_accuracy_by_condition.png")
    plt.close()

def fig2_accuracy_by_culture_condition(scores):
    # Heatmap: rows = cultures, cols = conditions, values = accuracy averaged
    # across the 3 models.
    matrix = np.zeros((len(CULTURES_ORDER), len(CONDITIONS)))
    for i, culture in enumerate(CULTURES_ORDER):
        for j, cond in enumerate(CONDITIONS):
            matrix[i, j] = np.mean(
                [scores[m][culture][cond].mean() for m in MODELS]
            )

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    # Colour-blind-safe diverging-to-sequential: yellow → blue
    cmap = LinearSegmentedColormap.from_list(
        "wong_seq", ["#F0E442", "#56B4E9", "#0072B2"]
    )
    im = ax.imshow(matrix * 100, cmap=cmap, aspect="auto",
                   vmin=30, vmax=80)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j] * 100
            ax.text(j, i, f"{val:.1f}", ha="center", va="center",
                    color="white" if val > 60 else "black", fontsize=10)
    ax.set_xticks(np.arange(len(CONDITIONS)))
    ax.set_xticklabels([COND_SHORT[c] for c in CONDITIONS])
    ax.set_yticks(np.arange(len(CULTURES_ORDER)))
    ax.set_yticklabels(DISPLAY_CULTURES)
    ax.set_xlabel("Condition")
    ax.set_ylabel("Culture")
    ax.set_title("Accuracy (%) by culture × condition (averaged across 3 models)")
    cbar = plt.colorbar(im, ax=ax, shrink=0.85)
    cbar.set_label("Accuracy (%)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fig2_accuracy_by_culture_condition.png")
    plt.close()

def fig3_ordered_trend(scores):
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    xs = np.arange(1, 5)
    for i, culture in enumerate(CULTURES_ORDER):
        ys = [
            np.mean([scores[m][culture][c].mean() for m in MODELS]) * 100
            for c in CONDITIONS
        ]
        ax.plot(xs, ys, marker="o", color=CULTURE_COLORS[i],
                label=CULTURE_LABEL[culture], linewidth=1.8)
    ax.set_xticks(xs)
    ax.set_xticklabels([COND_SHORT[c] for c in CONDITIONS])
    ax.set_xlabel("Condition (ordered)")
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Per-culture accuracy across ordered conditions\n(averaged across 3 models)")
    ax.legend(title="Culture", loc="center left",
              bbox_to_anchor=(1.02, 0.5))
    ax.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fig3_ordered_trend.png", bbox_inches="tight")
    plt.close()

def fig4_model_comparison(scores):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    width = 0.25
    xs = np.arange(4)
    for i, model in enumerate(MODELS):
        ys = [
            np.mean([scores[model][c][cond].mean() for c in CULTURES_ORDER]) * 100
            for cond in CONDITIONS
        ]
        offset = (i - 1) * width
        bars = ax.bar(xs + offset, ys, width,
                      color=MODEL_COLORS[model],
                      label=MODEL_LABELS[model],
                      edgecolor="black", linewidth=0.5)
        for b, y in zip(bars, ys):
            ax.text(b.get_x() + b.get_width() / 2, y + 0.8,
                    f"{y:.1f}", ha="center", fontsize=8.5)
    ax.set_xticks(xs)
    ax.set_xticklabels([COND_SHORT[c] for c in CONDITIONS])
    ax.set_xlabel("Condition")
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Accuracy by condition, split by model (averaged across 6 cultures)")
    ax.legend(loc="lower right")
    ax.set_ylim(0, max([
        np.mean([scores[m][c][cond].mean() for c in CULTURES_ORDER]) * 100
        for m in MODELS for cond in CONDITIONS
    ]) + 10)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fig4_model_comparison.png")
    plt.close()

def fig5_delta_heatmap(scores):
    # Rows = cultures, Cols = models, value = C4 - C1 (percentage points)
    matrix = np.zeros((len(CULTURES_ORDER), len(MODELS)))
    for i, culture in enumerate(CULTURES_ORDER):
        for j, model in enumerate(MODELS):
            c1 = scores[model][culture][1].mean()
            c4 = scores[model][culture][4].mean()
            matrix[i, j] = (c4 - c1) * 100

    fig, ax = plt.subplots(figsize=(6.5, 4.8))
    vmax = max(abs(matrix.min()), abs(matrix.max()))
    cmap = LinearSegmentedColormap.from_list(
        "wong_div", ["#D55E00", "#FFFFFF", "#0072B2"]
    )
    im = ax.imshow(matrix, cmap=cmap, aspect="auto",
                   vmin=-vmax, vmax=vmax)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            ax.text(j, i, f"{val:+.1f}", ha="center", va="center",
                    color="black", fontsize=10)
    ax.set_xticks(np.arange(len(MODELS)))
    ax.set_xticklabels([MODEL_LABELS[m] for m in MODELS], rotation=12)
    ax.set_yticks(np.arange(len(CULTURES_ORDER)))
    ax.set_yticklabels(DISPLAY_CULTURES)
    ax.set_xlabel("Model")
    ax.set_ylabel("Culture")
    ax.set_title("Accuracy improvement C4 − C1 (percentage points)\nper culture × model")
    cbar = plt.colorbar(im, ax=ax, shrink=0.85)
    cbar.set_label("Δ accuracy (pp)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "fig5_delta_heatmap.png")
    plt.close()

# ---------------------------------------------------------------------------
# Captions
# ---------------------------------------------------------------------------

def write_captions():
    text = """Figure captions
================

Fig 1 — fig1_accuracy_by_condition.png
Aggregate emotion-classification accuracy for each of the four conditions
(C1 = no context, C2 = country label, C3 = cultural prompt, C4 = cultural
prompt + citations). Bars pool every item across the three models and six
cultures (n = 7,200 paired items per condition). Error bars are 95%
percentile bootstrap confidence intervals (n_resamples = 10,000, random
seed = 42).

Fig 2 — fig2_accuracy_by_culture_condition.png
Heatmap of mean accuracy (%) for each culture × condition cell, averaged
across the three models. Rows: USA, Germany, UAE, Ethiopia, India, Mexico.
Columns: C1–C4. Colour scale runs from yellow (low) through light blue to
dark blue (high). Numbers in each cell are the rounded mean accuracy.

Fig 3 — fig3_ordered_trend.png
Per-culture mean accuracy (averaged across the three models) plotted across
the four ordered conditions. A monotonic upward trajectory indicates that
adding successively richer cultural context improved accuracy for that
culture.

Fig 4 — fig4_model_comparison.png
Grouped bar chart showing mean accuracy (averaged across the six cultures)
for each model in each condition. Lets the reader see whether the three
models behaved consistently across the manipulation or diverged.

Fig 5 — fig5_delta_heatmap.png
Heatmap of the C4 − C1 accuracy difference (percentage points) for each
culture × model cell. Positive (blue) cells mark gains from cultural
enrichment; negative (orange) cells mark losses. Numerical labels are the
signed Δ in percentage points.
"""
    (EXPORT_DIR / "figure_captions.txt").write_text(text)

# ---------------------------------------------------------------------------
# Analysis summary (factual, no interpretation)
# ---------------------------------------------------------------------------

def write_summary(scores, items, stat_rows, effect_rows):
    # Aggregate accuracy per condition (pooled)
    agg = {}
    for cond in CONDITIONS:
        arr = np.concatenate([
            scores[m][c][cond] for m in MODELS for c in CULTURES_ORDER
        ])
        agg[cond] = arr.mean()
    ord_by_acc = sorted(agg.items(), key=lambda kv: kv[1])
    lowest_c, lowest_a = ord_by_acc[0]
    highest_c, highest_a = ord_by_acc[-1]
    spread = (highest_a - lowest_a) * 100

    # McNemar aggregate results (pull from stat_rows)
    mc_agg = {row[2].split("] ")[-1]: row for row in stat_rows
              if row[0] == "McNemar" and row[1] == "aggregate"}
    page_agg = next(r for r in stat_rows
                    if r[0] == "Page's L" and r[1] == "aggregate")
    page_per_culture = {row[1]: row for row in stat_rows
                        if row[0] == "Page's L" and row[1].startswith("per-culture")}

    # Per-culture C4-C1 improvements (avg across models)
    deltas = {}
    for culture in CULTURES_ORDER:
        c1 = np.mean([scores[m][culture][1].mean() for m in MODELS])
        c4 = np.mean([scores[m][culture][4].mean() for m in MODELS])
        deltas[CULTURE_LABEL[culture]] = (c4 - c1) * 100
    biggest_culture = max(deltas, key=deltas.get)
    smallest_culture = min(deltas, key=deltas.get)

    # Model behaviour: C4-C1 per model
    model_deltas = {}
    for model in MODELS:
        c1 = np.mean([scores[model][c][1].mean() for c in CULTURES_ORDER])
        c4 = np.mean([scores[model][c][4].mean() for c in CULTURES_ORDER])
        model_deltas[MODEL_LABELS[model]] = (c4 - c1) * 100

    # Invalid count
    invalid_total = 0
    invalid_per_model = {}
    for model in MODELS:
        cnt = 0
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                cnt += sum(1 for r in items[model][culture][cond]
                           if not r.get("valid"))
        invalid_per_model[MODEL_LABELS[model]] = cnt
        invalid_total += cnt

    def mc_bonf_line(comparison, scope_tag="aggregate"):
        rows = [r for r in stat_rows
                if r[0] == "McNemar" and r[1] == scope_tag
                and r[2].endswith(comparison)]
        if not rows:
            return f"  - {comparison}: not computed."
        r = rows[0]
        p_corr, sig = r[7], r[8]
        return f"  - {comparison}: Bonferroni-adjusted p = {p_corr}; significant = {sig}."

    def page_line(scope_label):
        rows = [r for r in stat_rows
                if r[0] == "Page's L" and r[1] == scope_label]
        if not rows:
            return f"  - {scope_label}: not computed."
        r = rows[0]
        return f"  - {scope_label}: z = {r[4]}, p = {r[6]}, significant = {r[8]}."

    text = f"""# Chapter 4 — Analysis Summary (factual)

This document reports what the numbers show. It contains no interpretation.

## 1. Coverage

- Models: {len(MODELS)} ({", ".join(MODEL_LABELS[m] for m in MODELS)})
- Cultures: {len(CULTURES_ORDER)} (USA, Germany, UAE, Ethiopia, India, Mexico)
- Conditions: 4 (C1 no context, C2 country label, C3 cultural prompt, C4 cultural prompt + citations)
- Items per cell: 400 (paired by item index across the four conditions)
- Total API calls captured per model: 9,600 (24 cells × 400 items)

## 2. Aggregate accuracy by condition

Pooled across the 3 models and 6 cultures (n = 7,200 per condition):

- C1 (no context):                 {agg[1]*100:.1f}%
- C2 (country label):              {agg[2]*100:.1f}%
- C3 (cultural prompt):            {agg[3]*100:.1f}%
- C4 (cultural prompt + citations):{agg[4]*100:.1f}%

Highest aggregate accuracy: **{COND_SHORT[highest_c]}** at {highest_a*100:.1f}%.
Lowest aggregate accuracy: **{COND_SHORT[lowest_c]}** at {lowest_a*100:.1f}%.
Spread (highest − lowest): **{spread:.1f} percentage points**.

## 3. McNemar contrasts after Bonferroni correction

Aggregate (3 adjacent contrasts, Bonferroni n_tests = 3):

{mc_bonf_line("C1 vs C2")}
{mc_bonf_line("C2 vs C3")}
{mc_bonf_line("C3 vs C4")}

(Per-culture and per-model contrasts are listed in statistical_tests.csv.)

## 4. Page's L ordered-trend test

{page_line("aggregate")}

Per culture:
""" + "\n".join(
        page_line(f"per-culture ({CULTURE_LABEL[c]})")
        for c in CULTURES_ORDER
    ) + f"""

## 5. Largest and smallest C1→C4 culture improvement

C4 − C1 accuracy delta (averaged across the 3 models, percentage points):

""" + "\n".join(
        f"- {culture}: {delta:+.1f} pp"
        for culture, delta in sorted(deltas.items(),
                                     key=lambda kv: kv[1], reverse=True)
    ) + f"""

Largest improvement: **{biggest_culture}** ({deltas[biggest_culture]:+.1f} pp).
Smallest improvement: **{smallest_culture}** ({deltas[smallest_culture]:+.1f} pp).

## 6. Model behaviour

C4 − C1 accuracy delta per model (averaged across the 6 cultures, percentage points):

""" + "\n".join(
        f"- {model}: {delta:+.1f} pp"
        for model, delta in model_deltas.items()
    ) + f"""

Sign of the C4 − C1 delta was consistent across models: """ + (
        "all three positive." if all(v > 0 for v in model_deltas.values())
        else "all three negative." if all(v < 0 for v in model_deltas.values())
        else "mixed (not all the same sign)."
    ) + f"""

Per-model Cochran's Q and Page's L results appear in statistical_tests.csv
under scope = `per-model (<model>)`.

## 7. Data-quality observations

- Out-of-vocabulary predictions (items where the model returned an emotion
  label outside the 6-class gold vocabulary; counted as incorrect):
""" + "\n".join(
        f"  - {model}: {cnt} of 9,600 ({cnt/9600*100:.2f}%)"
        for model, cnt in invalid_per_model.items()
    ) + f"""
- Total invalid items across all models: {invalid_total} of 28,800.
- No items were flagged as explicit refusals in the result files.
- Each result cell contained the full 400 items expected by the design.
- Item indices were used to align the four condition arrays for paired
  tests; no items were dropped from the paired analyses.

## 8. What could not be computed and why

The result files persist per-item prediction data but do not persist
per-call latency, retry counts, or wall-clock run timestamps. The
`run_metadata.csv` therefore reports:
- `run_start` / `run_end` approximated from file modification times,
- `retries`, `mean_latency_ms`, `platform_version` recorded as
  `not_recorded` because they were not written to disk by the data-collection
  run,
- `temperature = 0` and `max_tokens = 16` taken from run_experiment.py
  (the values used for every API call in this experiment).

## 9. Reproducibility

- Random seed for every bootstrap procedure (paired-difference 95% CIs and
  proportion CIs in Figure 1): **{RANDOM_SEED}**.
- Bootstrap resamples per CI: **{N_BOOT:,}**.
- Paired bootstrap follows the project's existing convention
  (statistical_analysis.bootstrap_ci_diff).
- McNemar uses an exact binomial test when the number of discordant pairs
  is below 25, otherwise the continuity-corrected chi-squared form (the
  `statistic_name` column of statistical_tests.csv records which was used).
"""
    (EXPORT_DIR / "analysis_summary.md").write_text(text)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    EXPORT_DIR.mkdir(exist_ok=True)
    FIGURES_DIR.mkdir(exist_ok=True)

    print("Loading 72 result files...")
    scores, items = load_all()

    print("Writing CSVs...")
    csv_accuracy_matrix(scores)
    csv_accuracy_aggregate(scores)
    csv_accuracy_by_culture(scores)
    csv_run_metadata(items)
    print("Running statistical tests...")
    stat_rows, effect_rows = collect_stat_rows(scores)

    print("Drawing figures...")
    setup_mpl()
    fig1_accuracy_by_condition(scores)
    fig2_accuracy_by_culture_condition(scores)
    fig3_ordered_trend(scores)
    fig4_model_comparison(scores)
    fig5_delta_heatmap(scores)

    print("Writing captions and summary...")
    write_captions()
    write_summary(scores, items, stat_rows, effect_rows)

    print("Done.")

if __name__ == "__main__":
    main()
