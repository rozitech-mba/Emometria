"""
Emometria — Cross-Model Comparison
==================================

Auto-discovers model result directories, computes comparative statistics,
and generates publication-quality figures for multi-model analysis.

Usage:
  python compare_models.py --results-dir ./results --output-dir ./figures
  python compare_models.py --results-dir ./results --output-dir ./figures --format pdf
  python compare_models.py --results-dir ./results --output-dir ./figures --report comparison.json
"""

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.colors as mcolors
from matplotlib.patches import Rectangle
import numpy as np

from run_experiment import read_json

# ---------------------------------------------------------------------------
# Constants (shared with other modules)
# ---------------------------------------------------------------------------

CULTURES_ORDER = ["english", "german", "arabic", "amharic", "hindi", "spanish"]
CULTURE_LABELS = {
    "english": "USA", "german": "Germany", "arabic": "UAE",
    "amharic": "Ethiopia", "hindi": "India", "spanish": "Mexico",
}

CONDITIONS = [1, 2, 3, 4]
CONDITION_LABELS = {1: "No context", 2: "Country label", 3: "Rich prompt", 4: "Rich + cited"}
CONDITION_COLOURS = {1: "#bdc3c7", 2: "#5dade2", 3: "#2e86c1", 4: "#1a5276"}

EMOTIONS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]
SENTIMENT_MAP = {
    "joy": "positive", "anger": "negative", "fear": "negative",
    "sadness": "negative", "guilt": "negative", "neutral": "neutral",
}

EXPECTED_ITEMS = 400

# Wong's colourblind-friendly palette
WONG_PALETTE = [
    "#0072B2", "#E69F00", "#009E73", "#CC79A7",
    "#56B4E9", "#D55E00", "#F0E442", "#000000",
]

MARKERS = ["o", "s", "D", "^", "v", "<", ">", "p", "h", "*"]

# ---------------------------------------------------------------------------
# Style
# ---------------------------------------------------------------------------

def setup_style():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 9,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
    })


# ---------------------------------------------------------------------------
# Metrics (self-contained, no external imports)
# ---------------------------------------------------------------------------

def accuracy(items):
    if not items:
        return None
    return sum(1 for r in items if r["correct"]) / len(items)


def macro_f1(items):
    if not items:
        return None
    tp = defaultdict(int)
    fp = defaultdict(int)
    fn = defaultdict(int)
    for r in items:
        gold = r["gold_emotion"]
        pred = r["predicted_emotion"]
        if pred == gold:
            tp[gold] += 1
        else:
            fn[gold] += 1
            if pred in EMOTIONS:
                fp[pred] += 1
    f1s = []
    for e in EMOTIONS:
        p = tp[e] / (tp[e] + fp[e]) if (tp[e] + fp[e]) > 0 else 0
        r = tp[e] / (tp[e] + fn[e]) if (tp[e] + fn[e]) > 0 else 0
        f1s.append(2 * p * r / (p + r) if (p + r) > 0 else 0.0)
    return sum(f1s) / len(f1s)


def token_usage(items):
    totals = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
    for r in items:
        u = r.get("usage", {})
        totals["input"] += u.get("input_tokens", 0)
        totals["output"] += u.get("output_tokens", 0)
        totals["cache_write"] += u.get("cache_creation_input_tokens", 0)
        totals["cache_read"] += u.get("cache_read_input_tokens", 0)
    return totals


# ---------------------------------------------------------------------------
# Data loading & discovery
# ---------------------------------------------------------------------------

def discover_models(results_dir: Path) -> dict:
    """Auto-discover model directories and load results.

    Returns: {model_name: {culture_key: {condition_int: [items]}}}
    """
    all_results = {}

    # Check each subdirectory
    for subdir in sorted(results_dir.iterdir()):
        if not subdir.is_dir():
            continue
        model_results = _load_model_dir(subdir)
        if model_results:
            all_results[subdir.name] = model_results

    # Check root-level results (files directly in results_dir)
    root_results = _load_model_dir(results_dir)
    if root_results:
        all_results["(root)"] = root_results

    return all_results


def _load_model_dir(directory: Path) -> dict:
    """Load all result files from a single directory."""
    results = defaultdict(dict)
    for culture_key in CULTURES_ORDER:
        for condition in CONDITIONS:
            filepath = directory / f"{culture_key}_condition{condition}.json"
            if filepath.exists():
                data = read_json(filepath)
                if data and len(data) > 0:
                    results[culture_key][condition] = data
    return dict(results) if results else {}


def print_completeness_grid(all_results: dict):
    """Print a model x (culture x condition) completeness grid."""
    print("\n" + "=" * 70)
    print("COMPLETENESS GRID")
    print("=" * 70)

    # Header
    col_labels = []
    for c in CULTURES_ORDER:
        for cond in CONDITIONS:
            col_labels.append(f"{CULTURE_LABELS[c][:3]}C{cond}")

    header = f"  {'Model':<30}"
    for cl in col_labels:
        header += f" {cl:>6}"
    print(header)
    print("  " + "-" * (30 + 7 * len(col_labels)))

    for model, results in sorted(all_results.items()):
        row = f"  {model[:30]:<30}"
        for culture_key in CULTURES_ORDER:
            for cond in CONDITIONS:
                items = results.get(culture_key, {}).get(cond, [])
                n = len(items)
                if n == 0:
                    row += f" {'--':>6}"
                elif n < EXPECTED_ITEMS:
                    row += f" {n:>6}"
                else:
                    row += f" {'+400':>6}"
        print(row)
    print()


def print_cost_summary(all_results: dict):
    """Print token usage / cost summary per model."""
    print("COST SUMMARY (tokens)")
    print("-" * 70)
    print(f"  {'Model':<30} {'Input':>12} {'Output':>12} {'Cache W':>12} {'Cache R':>12}")
    print(f"  {'-'*30} {'-'*12} {'-'*12} {'-'*12} {'-'*12}")

    for model, results in sorted(all_results.items()):
        all_items = []
        for culture_data in results.values():
            for items in culture_data.values():
                all_items.extend(items)
        usage = token_usage(all_items)
        if usage["input"] > 0 or usage["output"] > 0:
            print(f"  {model[:30]:<30} {usage['input']:>12,} {usage['output']:>12,} "
                  f"{usage['cache_write']:>12,} {usage['cache_read']:>12,}")
    print()


# ---------------------------------------------------------------------------
# Per-model analysis
# ---------------------------------------------------------------------------

def analyse_per_model(all_results: dict) -> dict:
    """Compute per-model accuracy, F1, enrichment gain, best model per slot."""
    per_model = {}

    for model, results in all_results.items():
        model_report = {
            "overall_accuracy": None,
            "overall_f1": None,
            "per_condition": {},
            "per_culture": {},
            "enrichment_gain": {},
        }

        # Per-condition aggregated
        for cond in CONDITIONS:
            all_items = []
            for c in CULTURES_ORDER:
                all_items.extend(results.get(c, {}).get(cond, []))
            if all_items:
                model_report["per_condition"][cond] = {
                    "accuracy": accuracy(all_items),
                    "macro_f1": macro_f1(all_items),
                    "n_items": len(all_items),
                }

        # Per-culture per-condition
        for c in CULTURES_ORDER:
            culture_data = results.get(c, {})
            if not culture_data:
                continue
            model_report["per_culture"][c] = {}
            for cond in CONDITIONS:
                items = culture_data.get(cond, [])
                if items:
                    model_report["per_culture"][c][cond] = {
                        "accuracy": accuracy(items),
                        "macro_f1": macro_f1(items),
                        "n_items": len(items),
                    }

        # Enrichment gain: C3 - C1
        for c in CULTURES_ORDER:
            acc1 = model_report["per_culture"].get(c, {}).get(1, {}).get("accuracy")
            acc3 = model_report["per_culture"].get(c, {}).get(3, {}).get("accuracy")
            if acc1 is not None and acc3 is not None:
                model_report["enrichment_gain"][c] = acc3 - acc1

        # Overall (all data)
        all_items = []
        for culture_data in results.values():
            for items in culture_data.values():
                all_items.extend(items)
        if all_items:
            model_report["overall_accuracy"] = accuracy(all_items)
            model_report["overall_f1"] = macro_f1(all_items)

        per_model[model] = model_report

    return per_model


# ---------------------------------------------------------------------------
# Cross-model analysis
# ---------------------------------------------------------------------------

def model_agreement(all_results: dict) -> dict:
    """Compute pairwise model agreement and co-correctness."""
    models = sorted(all_results.keys())
    agreement = {}

    for i, m1 in enumerate(models):
        for j, m2 in enumerate(models):
            if j <= i:
                continue

            same_pred = 0
            both_correct = 0
            only_m1_correct = 0
            only_m2_correct = 0
            both_wrong = 0
            total = 0

            for c in CULTURES_ORDER:
                for cond in CONDITIONS:
                    items1 = all_results[m1].get(c, {}).get(cond, [])
                    items2 = all_results[m2].get(c, {}).get(cond, [])
                    if not items1 or not items2:
                        continue

                    # Align by index
                    map1 = {r["index"]: r for r in items1}
                    map2 = {r["index"]: r for r in items2}
                    common_idx = set(map1.keys()) & set(map2.keys())

                    for idx in common_idx:
                        r1, r2 = map1[idx], map2[idx]
                        total += 1
                        if r1["predicted_emotion"] == r2["predicted_emotion"]:
                            same_pred += 1
                        c1 = r1["correct"]
                        c2 = r2["correct"]
                        if c1 and c2:
                            both_correct += 1
                        elif c1 and not c2:
                            only_m1_correct += 1
                        elif not c1 and c2:
                            only_m2_correct += 1
                        else:
                            both_wrong += 1

            if total > 0:
                agreement[f"{m1}|{m2}"] = {
                    "agreement_pct": same_pred / total,
                    "both_correct_pct": both_correct / total,
                    "only_m1_correct_pct": only_m1_correct / total,
                    "only_m2_correct_pct": only_m2_correct / total,
                    "both_wrong_pct": both_wrong / total,
                    "n_compared": total,
                }

    return agreement


def item_difficulty(all_results: dict) -> dict:
    """For each condition, compute how many models got each item right."""
    models = sorted(all_results.keys())
    n_models = len(models)
    difficulty = {}

    for cond in CONDITIONS:
        counts = defaultdict(int)  # (culture, index) -> n_correct
        item_set = set()

        for model in models:
            for c in CULTURES_ORDER:
                items = all_results[model].get(c, {}).get(cond, [])
                for r in items:
                    key = (c, r["index"])
                    item_set.add(key)
                    if r["correct"]:
                        counts[key] += 1

        # Distribution: how many items had 0, 1, 2, ... models correct
        dist = [0] * (n_models + 1)
        for key in item_set:
            n_correct = counts[key]
            dist[n_correct] += 1

        difficulty[cond] = {
            "distribution": dist,
            "n_items": len(item_set),
            "n_models": n_models,
        }

    return difficulty


def condition_interaction(per_model: dict) -> dict:
    """Rank models by marginal gain for each condition step."""
    steps = [(1, 2), (2, 3), (3, 4)]
    interaction = {}

    for c_from, c_to in steps:
        label = f"C{c_from}->C{c_to}"
        gains = []
        for model, report in per_model.items():
            acc_from = report["per_condition"].get(c_from, {}).get("accuracy")
            acc_to = report["per_condition"].get(c_to, {}).get("accuracy")
            if acc_from is not None and acc_to is not None:
                gains.append({"model": model, "gain": acc_to - acc_from})
        gains.sort(key=lambda x: x["gain"], reverse=True)
        interaction[label] = gains

    return interaction


def best_model_per_slot(per_model: dict) -> dict:
    """Find the best model for each culture x condition."""
    best = {}
    for c in CULTURES_ORDER:
        best[c] = {}
        for cond in CONDITIONS:
            best_acc = -1
            best_m = None
            for model, report in per_model.items():
                acc = report["per_culture"].get(c, {}).get(cond, {}).get("accuracy")
                if acc is not None and acc > best_acc:
                    best_acc = acc
                    best_m = model
            if best_m is not None:
                best[c][cond] = {"model": best_m, "accuracy": best_acc}
    return best


# ---------------------------------------------------------------------------
# Console rankings
# ---------------------------------------------------------------------------

def print_rankings(per_model: dict):
    """Print plain-text rankings."""
    models = sorted(per_model.keys())

    # By overall accuracy
    ranked = [(m, per_model[m]["overall_accuracy"]) for m in models
              if per_model[m]["overall_accuracy"] is not None]
    ranked.sort(key=lambda x: x[1], reverse=True)

    print("RANKINGS")
    print("=" * 70)
    print("\nBy overall accuracy:")
    for i, (m, acc) in enumerate(ranked, 1):
        f1 = per_model[m]["overall_f1"]
        f1_str = f"F1={f1:.3f}" if f1 is not None else "F1=n/a"
        print(f"  {i}. {m:<35} {acc:.1%}  ({f1_str})")

    # By enrichment gain (C3-C1 aggregated)
    enrich = []
    for m in models:
        gains = per_model[m]["enrichment_gain"]
        if gains:
            avg_gain = sum(gains.values()) / len(gains)
            enrich.append((m, avg_gain))
    enrich.sort(key=lambda x: x[1], reverse=True)

    if enrich:
        print("\nBy avg enrichment gain (C3 - C1):")
        for i, (m, g) in enumerate(enrich, 1):
            print(f"  {i}. {m:<35} {g:+.1%}")

    # Best and worst culture per model
    print("\nBest / worst culture per model:")
    for m in models:
        cultures = per_model[m]["per_culture"]
        if not cultures:
            continue
        # Average accuracy across conditions per culture
        culture_accs = {}
        for c, cond_data in cultures.items():
            accs = [v["accuracy"] for v in cond_data.values() if v.get("accuracy") is not None]
            if accs:
                culture_accs[c] = sum(accs) / len(accs)
        if culture_accs:
            best_c = max(culture_accs, key=culture_accs.get)
            worst_c = min(culture_accs, key=culture_accs.get)
            print(f"  {m:<35} best={CULTURE_LABELS[best_c]} ({culture_accs[best_c]:.1%})"
                  f"  worst={CULTURE_LABELS[worst_c]} ({culture_accs[worst_c]:.1%})")
    print()


# ---------------------------------------------------------------------------
# JSON report
# ---------------------------------------------------------------------------

def build_report(per_model, agree, difficulty, interaction, best_slots):
    """Build full JSON-serialisable report."""

    def _round_dict(d, decimals=4):
        """Recursively round floats in nested dicts."""
        if isinstance(d, dict):
            return {k: _round_dict(v, decimals) for k, v in d.items()}
        if isinstance(d, float):
            return round(d, decimals)
        if isinstance(d, list):
            return [_round_dict(v, decimals) for v in d]
        return d

    report = {
        "models": sorted(per_model.keys()),
        "per_model": _round_dict(per_model),
        "model_agreement": _round_dict(agree),
        "item_difficulty": difficulty,
        "condition_interaction": _round_dict(interaction),
        "best_model_per_slot": _round_dict(best_slots),
    }

    # Rankings
    ranked_acc = [(m, per_model[m]["overall_accuracy"]) for m in per_model
                  if per_model[m]["overall_accuracy"] is not None]
    ranked_acc.sort(key=lambda x: x[1], reverse=True)
    report["rankings"] = {
        "by_accuracy": [{"model": m, "accuracy": round(a, 4)} for m, a in ranked_acc],
    }

    return report


# ---------------------------------------------------------------------------
# Helpers for plotting
# ---------------------------------------------------------------------------

def _model_colours(models):
    """Assign colourblind-friendly colours to models."""
    colours = {}
    for i, m in enumerate(models):
        colours[m] = WONG_PALETTE[i % len(WONG_PALETTE)]
    return colours


def _model_short_name(name, max_len=20):
    """Shorten model name for labels."""
    if len(name) <= max_len:
        return name
    # Try to keep the meaningful part after the provider prefix
    if "--" in name:
        parts = name.split("--", 1)
        return parts[1][:max_len] if len(parts[1]) <= max_len else parts[1][:max_len-2] + ".."
    return name[:max_len-2] + ".."


def _grid_dims(n):
    """Compute grid rows x cols for n panels."""
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    return rows, cols


def _savefig(fig, output_dir, name, fmt):
    path = output_dir / f"{name}.{fmt}"
    fig.savefig(path, format=fmt)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 1: Small multiples accuracy grid
# ---------------------------------------------------------------------------

def fig_accuracy_grid(per_model, all_results, output_dir, fmt):
    models = sorted(per_model.keys())
    n = len(models)
    rows, cols = _grid_dims(n)

    fig, axes = plt.subplots(rows, cols, figsize=(5 * cols, 4 * rows), squeeze=False)
    fig.suptitle("Accuracy by Culture and Condition — Per Model", fontsize=15, fontweight="bold")

    n_cultures = len(CULTURES_ORDER)
    n_conds = len(CONDITIONS)
    x = np.arange(n_cultures)
    bar_w = 0.8 / n_conds

    for idx, model in enumerate(models):
        r, c = divmod(idx, cols)
        ax = axes[r][c]
        report = per_model[model]

        for ci, cond in enumerate(CONDITIONS):
            vals = []
            hatches = []
            for culture in CULTURES_ORDER:
                acc = report["per_culture"].get(culture, {}).get(cond, {}).get("accuracy")
                if acc is not None:
                    vals.append(acc * 100)
                    hatches.append(None)
                else:
                    vals.append(0)
                    hatches.append("///")

            bars = ax.bar(x + ci * bar_w, vals, bar_w,
                          color=CONDITION_COLOURS[cond], label=CONDITION_LABELS[cond] if idx == 0 else "")
            # Hatch missing data
            for bi, h in enumerate(hatches):
                if h:
                    bars[bi].set_hatch(h)
                    bars[bi].set_edgecolor("grey")
                    bars[bi].set_facecolor("#f0f0f0")

        ax.set_title(_model_short_name(model), fontsize=11)
        ax.set_xticks(x + bar_w * (n_conds - 1) / 2)
        ax.set_xticklabels([CULTURE_LABELS[c] for c in CULTURES_ORDER], fontsize=8, rotation=30, ha="right")
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter())

    # Remove empty panels
    for idx in range(n, rows * cols):
        r, c = divmod(idx, cols)
        axes[r][c].set_visible(False)

    # Legend on first panel
    handles = [plt.Rectangle((0, 0), 1, 1, color=CONDITION_COLOURS[c]) for c in CONDITIONS]
    labels = [CONDITION_LABELS[c] for c in CONDITIONS]
    fig.legend(handles, labels, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.02))

    fig.tight_layout(rect=[0, 0.03, 1, 0.95])
    _savefig(fig, output_dir, "fig1_accuracy_grid", fmt)


# ---------------------------------------------------------------------------
# Figure 2: Model comparison by condition
# ---------------------------------------------------------------------------

def fig_model_by_condition(per_model, output_dir, fmt):
    models = sorted(per_model.keys())
    n_models = len(models)
    mcols = _model_colours(models)

    fig, axes = plt.subplots(1, 4, figsize=(5 * 4, 5), squeeze=False)
    fig.suptitle("Model Comparison by Condition", fontsize=15, fontweight="bold")

    n_cultures = len(CULTURES_ORDER)
    x = np.arange(n_cultures)
    bar_w = 0.8 / max(n_models, 1)

    for ci, cond in enumerate(CONDITIONS):
        ax = axes[0][ci]
        ax.set_title(CONDITION_LABELS[cond])

        for mi, model in enumerate(models):
            vals = []
            for culture in CULTURES_ORDER:
                acc = per_model[model]["per_culture"].get(culture, {}).get(cond, {}).get("accuracy")
                vals.append(acc * 100 if acc is not None else 0)

            ax.bar(x + mi * bar_w, vals, bar_w,
                   color=mcols[model], label=_model_short_name(model) if ci == 0 else "")

        ax.set_xticks(x + bar_w * (n_models - 1) / 2)
        ax.set_xticklabels([CULTURE_LABELS[c] for c in CULTURES_ORDER], fontsize=8, rotation=30, ha="right")
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter())

    handles = [plt.Rectangle((0, 0), 1, 1, color=mcols[m]) for m in models]
    labels = [_model_short_name(m) for m in models]
    fig.legend(handles, labels, loc="lower center", ncol=min(n_models, 4), bbox_to_anchor=(0.5, -0.05))
    fig.tight_layout(rect=[0, 0.05, 1, 0.95])
    _savefig(fig, output_dir, "fig2_model_by_condition", fmt)


# ---------------------------------------------------------------------------
# Figure 3: Enrichment gain comparison
# ---------------------------------------------------------------------------

def fig_enrichment_gain(per_model, output_dir, fmt):
    models = sorted(per_model.keys())
    n_models = len(models)
    n_cultures = len(CULTURES_ORDER)
    mcols = _model_colours(models)

    fig, ax = plt.subplots(figsize=(max(8, 2.5 * n_models), 5))
    ax.set_title("Enrichment Gain: Accuracy (C3) − Accuracy (C1)", fontweight="bold")

    x = np.arange(n_models)
    bar_w = 0.8 / max(n_cultures, 1)

    culture_colours = {}
    cmap = plt.cm.Set2
    for i, c in enumerate(CULTURES_ORDER):
        culture_colours[c] = cmap(i / max(len(CULTURES_ORDER) - 1, 1))

    for ci, culture in enumerate(CULTURES_ORDER):
        vals = []
        for model in models:
            gain = per_model[model]["enrichment_gain"].get(culture)
            vals.append(gain * 100 if gain is not None else 0)

        ax.bar(x + ci * bar_w, vals, bar_w,
               color=culture_colours[culture], label=CULTURE_LABELS[culture])

    ax.set_xticks(x + bar_w * (n_cultures - 1) / 2)
    ax.set_xticklabels([_model_short_name(m) for m in models], fontsize=9, rotation=30, ha="right")
    ax.axhline(0, color="black", linewidth=0.5)
    ax.set_ylabel("Accuracy change (pp)")
    ax.legend(loc="best", ncol=min(6, n_cultures))
    fig.tight_layout()
    _savefig(fig, output_dir, "fig3_enrichment_gain", fmt)


# ---------------------------------------------------------------------------
# Figure 4: Slope chart / spaghetti plot
# ---------------------------------------------------------------------------

def fig_slope_chart(per_model, output_dir, fmt):
    models = sorted(per_model.keys())
    mcols = _model_colours(models)

    # Aggregated version
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_title("Accuracy Across Conditions (Aggregated)", fontweight="bold")

    for mi, model in enumerate(models):
        x_vals = []
        y_vals = []
        for cond in CONDITIONS:
            acc = per_model[model]["per_condition"].get(cond, {}).get("accuracy")
            if acc is not None:
                x_vals.append(cond)
                y_vals.append(acc * 100)

        if x_vals:
            ax.plot(x_vals, y_vals, marker=MARKERS[mi % len(MARKERS)],
                    color=mcols[model], label=_model_short_name(model),
                    linewidth=2, markersize=8)

    ax.set_xticks(CONDITIONS)
    ax.set_xticklabels([CONDITION_LABELS[c] for c in CONDITIONS], fontsize=9)
    ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.legend(loc="best")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    _savefig(fig, output_dir, "fig4_slope_chart", fmt)

    # Per-culture small multiples
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), squeeze=False)
    fig.suptitle("Accuracy Across Conditions — Per Culture", fontsize=15, fontweight="bold")

    for ci, culture in enumerate(CULTURES_ORDER):
        r, c = divmod(ci, 3)
        ax = axes[r][c]
        ax.set_title(CULTURE_LABELS[culture])

        for mi, model in enumerate(models):
            x_vals = []
            y_vals = []
            for cond in CONDITIONS:
                acc = per_model[model]["per_culture"].get(culture, {}).get(cond, {}).get("accuracy")
                if acc is not None:
                    x_vals.append(cond)
                    y_vals.append(acc * 100)
            if x_vals:
                ax.plot(x_vals, y_vals, marker=MARKERS[mi % len(MARKERS)],
                        color=mcols[model], label=_model_short_name(model) if ci == 0 else "",
                        linewidth=1.5, markersize=6)

        ax.set_xticks(CONDITIONS)
        ax.set_xticklabels([f"C{c}" for c in CONDITIONS], fontsize=8)
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter())
        ax.grid(axis="y", alpha=0.3)

    handles = [plt.Line2D([0], [0], color=mcols[m], marker=MARKERS[i % len(MARKERS)],
               linewidth=1.5, markersize=6) for i, m in enumerate(models)]
    labels = [_model_short_name(m) for m in models]
    fig.legend(handles, labels, loc="lower center", ncol=min(len(models), 4), bbox_to_anchor=(0.5, -0.03))
    fig.tight_layout(rect=[0, 0.04, 1, 0.95])
    _savefig(fig, output_dir, "fig4_slope_chart_cultures", fmt)


# ---------------------------------------------------------------------------
# Figure 5: Marginal gains heatmap
# ---------------------------------------------------------------------------

def fig_marginal_heatmap(per_model, output_dir, fmt):
    models = sorted(per_model.keys())
    steps = [(1, 2, "None->Country"), (2, 3, "Country->Rich"), (3, 4, "Rich->Cited")]

    data = np.full((len(models), len(steps)), np.nan)
    for mi, model in enumerate(models):
        for si, (c_from, c_to, _) in enumerate(steps):
            acc_from = per_model[model]["per_condition"].get(c_from, {}).get("accuracy")
            acc_to = per_model[model]["per_condition"].get(c_to, {}).get("accuracy")
            if acc_from is not None and acc_to is not None:
                data[mi, si] = (acc_to - acc_from) * 100

    fig, ax = plt.subplots(figsize=(max(6, len(steps) * 2), max(4, len(models) * 0.6 + 1)))
    ax.set_title("Marginal Accuracy Gains by Step", fontweight="bold")

    # Red-green diverging colourmap
    vmax = max(abs(np.nanmin(data)) if not np.all(np.isnan(data)) else 5,
               abs(np.nanmax(data)) if not np.all(np.isnan(data)) else 5)
    cmap = plt.cm.RdYlGn
    norm = mcolors.TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax)

    im = ax.imshow(data, cmap=cmap, norm=norm, aspect="auto")

    # Annotations
    for mi in range(len(models)):
        for si in range(len(steps)):
            val = data[mi, si]
            if np.isnan(val):
                ax.text(si, mi, "N/A", ha="center", va="center", fontsize=9, color="grey")
            else:
                colour = "white" if abs(val) > vmax * 0.6 else "black"
                ax.text(si, mi, f"{val:+.1f}", ha="center", va="center", fontsize=10, color=colour)

    ax.set_xticks(range(len(steps)))
    ax.set_xticklabels([s[2] for s in steps], fontsize=10)
    ax.set_yticks(range(len(models)))
    ax.set_yticklabels([_model_short_name(m) for m in models], fontsize=9)

    fig.colorbar(im, ax=ax, label="Accuracy change (pp)", shrink=0.8)
    fig.tight_layout()
    _savefig(fig, output_dir, "fig5_marginal_heatmap", fmt)


# ---------------------------------------------------------------------------
# Figure 6: Model agreement matrix
# ---------------------------------------------------------------------------

def fig_agreement_matrix(agree, all_results, output_dir, fmt):
    models = sorted(all_results.keys())
    n = len(models)

    if n < 2:
        print("  Skipping agreement matrix (need >= 2 models)")
        return

    matrix = np.eye(n) * 100  # diagonal = 100%
    for i, m1 in enumerate(models):
        for j, m2 in enumerate(models):
            if i == j:
                continue
            key = f"{m1}|{m2}" if f"{m1}|{m2}" in agree else f"{m2}|{m1}"
            if key in agree:
                matrix[i, j] = agree[key]["agreement_pct"] * 100

    fig, ax = plt.subplots(figsize=(max(6, n * 1.2 + 2), max(5, n * 1.0 + 1)))
    ax.set_title("Model Agreement (% Same Prediction)", fontweight="bold")

    im = ax.imshow(matrix, cmap="YlOrRd", vmin=0, vmax=100, aspect="auto")

    for i in range(n):
        for j in range(n):
            colour = "white" if matrix[i, j] > 70 else "black"
            ax.text(j, i, f"{matrix[i, j]:.0f}%", ha="center", va="center",
                    fontsize=10, color=colour)

    short_names = [_model_short_name(m) for m in models]
    ax.set_xticks(range(n))
    ax.set_xticklabels(short_names, fontsize=9, rotation=45, ha="right")
    ax.set_yticks(range(n))
    ax.set_yticklabels(short_names, fontsize=9)

    fig.colorbar(im, ax=ax, label="Agreement %", shrink=0.8)
    fig.tight_layout()
    _savefig(fig, output_dir, "fig6_agreement_matrix", fmt)


# ---------------------------------------------------------------------------
# Figure 7: Item difficulty distribution
# ---------------------------------------------------------------------------

def fig_item_difficulty(difficulty, output_dir, fmt):
    n_models = None
    for cond_data in difficulty.values():
        n_models = cond_data["n_models"]
        break

    if n_models is None or n_models < 1:
        print("  Skipping item difficulty (no data)")
        return

    fig, axes = plt.subplots(1, len(CONDITIONS), figsize=(4 * len(CONDITIONS), 5), squeeze=False)
    fig.suptitle("Item Difficulty Distribution", fontsize=15, fontweight="bold")

    for ci, cond in enumerate(CONDITIONS):
        ax = axes[0][ci]
        ax.set_title(CONDITION_LABELS[cond])

        cond_data = difficulty.get(cond)
        if not cond_data or cond_data["n_items"] == 0:
            ax.text(0.5, 0.5, "No data", ha="center", va="center", transform=ax.transAxes)
            continue

        dist = cond_data["distribution"]
        x = list(range(len(dist)))
        ax.bar(x, dist, color=CONDITION_COLOURS[cond], edgecolor="white")
        ax.set_xlabel("# Models correct")
        ax.set_ylabel("# Items")
        ax.set_xticks(x)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    _savefig(fig, output_dir, "fig7_item_difficulty", fmt)


# ---------------------------------------------------------------------------
# Figure 8: Summary table
# ---------------------------------------------------------------------------

def fig_summary_table(per_model, output_dir, fmt):
    models = sorted(per_model.keys())

    columns = ["Model", "Overall Acc", "Best Acc", "Enrichment\n(C3-C1)", "Best Culture", "Worst Culture"]
    table_data = []

    cell_colours = []
    for model in models:
        report = per_model[model]

        # Overall accuracy
        overall = report["overall_accuracy"]
        overall_str = f"{overall:.1%}" if overall is not None else "N/A"

        # Best single condition accuracy
        best_acc = None
        for cond_data in report["per_condition"].values():
            a = cond_data.get("accuracy")
            if a is not None and (best_acc is None or a > best_acc):
                best_acc = a
        best_str = f"{best_acc:.1%}" if best_acc is not None else "N/A"

        # Enrichment gain
        gains = report["enrichment_gain"]
        if gains:
            avg_gain = sum(gains.values()) / len(gains)
            enrich_str = f"{avg_gain:+.1%}"
        else:
            avg_gain = None
            enrich_str = "N/A"

        # Best/worst culture
        culture_accs = {}
        for c, cond_data in report["per_culture"].items():
            accs = [v["accuracy"] for v in cond_data.values() if v.get("accuracy") is not None]
            if accs:
                culture_accs[c] = sum(accs) / len(accs)

        if culture_accs:
            best_c = max(culture_accs, key=culture_accs.get)
            worst_c = min(culture_accs, key=culture_accs.get)
            best_culture = f"{CULTURE_LABELS[best_c]} ({culture_accs[best_c]:.0%})"
            worst_culture = f"{CULTURE_LABELS[worst_c]} ({culture_accs[worst_c]:.0%})"
        else:
            best_culture = "N/A"
            worst_culture = "N/A"

        table_data.append([_model_short_name(model, 25), overall_str, best_str,
                           enrich_str, best_culture, worst_culture])

        # Colour coding
        row_colours = ["white"]  # model name
        # Overall acc colour
        if overall is not None:
            if overall >= 0.5:
                row_colours.append("#c6efce")  # green
            elif overall >= 0.3:
                row_colours.append("#ffeb9c")  # amber
            else:
                row_colours.append("#ffc7ce")  # red
        else:
            row_colours.append("#f0f0f0")

        # Best acc colour
        if best_acc is not None:
            if best_acc >= 0.55:
                row_colours.append("#c6efce")
            elif best_acc >= 0.35:
                row_colours.append("#ffeb9c")
            else:
                row_colours.append("#ffc7ce")
        else:
            row_colours.append("#f0f0f0")

        # Enrichment colour
        if avg_gain is not None:
            if avg_gain > 0.02:
                row_colours.append("#c6efce")
            elif avg_gain > -0.02:
                row_colours.append("#ffeb9c")
            else:
                row_colours.append("#ffc7ce")
        else:
            row_colours.append("#f0f0f0")

        row_colours.extend(["white", "white"])  # best/worst culture
        cell_colours.append(row_colours)

    fig_height = max(3, 0.5 * len(models) + 1.5)
    fig, ax = plt.subplots(figsize=(14, fig_height))
    ax.set_title("Model Comparison Summary", fontweight="bold", pad=20)
    ax.axis("off")

    table = ax.table(cellText=table_data, colLabels=columns,
                     cellColours=cell_colours, loc="center",
                     cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)

    # Style header
    for j in range(len(columns)):
        table[0, j].set_facecolor("#4472c4")
        table[0, j].set_text_props(color="white", fontweight="bold")

    fig.tight_layout()
    _savefig(fig, output_dir, "fig8_summary_table", fmt)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    from __about__ import BANNER
    print(BANNER)

    parser = argparse.ArgumentParser(
        description="Emometria — cross-model comparison and figures")
    parser.add_argument("--results-dir", required=True,
                        help="Root directory containing model subdirectories")
    parser.add_argument("--output-dir", required=True,
                        help="Where to save figures")
    parser.add_argument("--format", default="png", choices=["png", "pdf", "svg"],
                        help="Output format (default: png)")
    parser.add_argument("--report", default=None,
                        help="Optional path to save full JSON analysis report")
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # --- Discover and load ---
    print("Discovering models...")
    all_results = discover_models(results_dir)

    if not all_results:
        print("ERROR: No model results found in", results_dir, file=sys.stderr)
        sys.exit(1)

    print(f"  Found {len(all_results)} model(s): {', '.join(sorted(all_results.keys()))}")

    print_completeness_grid(all_results)
    print_cost_summary(all_results)

    # --- Analysis ---
    print("Running analysis...")
    per_model = analyse_per_model(all_results)
    agree = model_agreement(all_results)
    diff = item_difficulty(all_results)
    interaction = condition_interaction(per_model)
    best_slots = best_model_per_slot(per_model)

    print_rankings(per_model)

    # --- Figures ---
    print(f"Generating figures ({args.format})...")
    setup_style()

    fig_accuracy_grid(per_model, all_results, output_dir, args.format)
    fig_model_by_condition(per_model, output_dir, args.format)
    fig_enrichment_gain(per_model, output_dir, args.format)
    fig_slope_chart(per_model, output_dir, args.format)
    fig_marginal_heatmap(per_model, output_dir, args.format)
    fig_agreement_matrix(agree, all_results, output_dir, args.format)
    fig_item_difficulty(diff, output_dir, args.format)
    fig_summary_table(per_model, output_dir, args.format)

    print(f"\nAll figures saved to {output_dir}/")

    # --- JSON report ---
    if args.report:
        report = build_report(per_model, agree, diff, interaction, best_slots)
        report_path = Path(args.report)
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
        print(f"Full report saved to {report_path}")


if __name__ == "__main__":
    main()
