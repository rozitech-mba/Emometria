"""
Emometria — Descriptive Visualisations
======================================

Generates publication-quality figures from experiment results.

Usage:
  python visualise_results.py --results-dir ./results --output-dir ./figures
  python visualise_results.py --results-dir ./results --output-dir ./figures --format pdf

Produces:
  1. grouped_accuracy.{ext}       — Grouped bar chart: accuracy per culture × condition
  2. marginal_gains.{ext}         — Heatmap of accuracy deltas between adjacent conditions
  3. accuracy_trend.{ext}         — Line chart: accuracy trend across conditions per culture
  4. confusion_cond1.{ext} etc.   — Confusion matrix heatmaps per condition
  5. error_severity.{ext}         — Stacked bar: mild vs severe errors per condition
  6. per_emotion_accuracy.{ext}   — Accuracy by emotion label across conditions
  7. summary_table.{ext}          — Clean summary table as a figure
"""

import argparse
from pathlib import Path
from collections import defaultdict
from run_experiment import read_json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import Rectangle
import numpy as np

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CULTURES_ORDER = ["english", "german", "arabic", "amharic", "hindi", "spanish"]
CULTURE_LABELS = {
    "english": "USA",
    "german": "Germany",
    "arabic": "UAE",
    "amharic": "Ethiopia",
    "hindi": "India",
    "spanish": "Mexico",
}

CONDITION_LABELS = {
    1: "No context",
    2: "Country label",
    3: "Rich prompt",
    4: "Rich + cited",
}

CONDITION_COLOURS = {
    1: "#bdc3c7",
    2: "#5dade2",
    3: "#2e86c1",
    4: "#1a5276",
}

EMOTIONS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]

SENTIMENT_MAP = {
    "joy": "positive",
    "anger": "negative",
    "fear": "negative",
    "sadness": "negative",
    "guilt": "negative",
    "neutral": "neutral",
}

EXPECTED_ITEMS = 400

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
        "legend.fontsize": 9.5,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
    })


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_results(results_dir: Path) -> dict:
    results = defaultdict(dict)
    for culture_key in CULTURES_ORDER:
        for condition in range(1, 5):
            filepath = results_dir / f"{culture_key}_condition{condition}.json"
            if filepath.exists():
                data = read_json(filepath)
                if len(data) > 0:
                    results[culture_key][condition] = data
    return dict(results)


def validate_results(results: dict) -> tuple[bool, list[str]]:
    """
    Check completeness and return (all_ok, list of warning strings).
    Returns False if any data is missing or incomplete.
    """
    warnings = []
    all_ok = True

    for culture in CULTURES_ORDER:
        if culture not in results:
            warnings.append(f"MISSING: No data at all for {CULTURE_LABELS[culture]}")
            all_ok = False
            continue

        for cond in range(1, 5):
            if cond not in results[culture]:
                warnings.append(
                    f"MISSING: {CULTURE_LABELS[culture]} condition {cond} ({CONDITION_LABELS[cond]})"
                )
                all_ok = False
            else:
                n = len(results[culture][cond])
                if n < EXPECTED_ITEMS:
                    warnings.append(
                        f"INCOMPLETE: {CULTURE_LABELS[culture]} condition {cond} "
                        f"has {n}/{EXPECTED_ITEMS} items"
                    )
                    all_ok = False

                invalid = sum(1 for r in results[culture][cond] if not r.get("valid", False))
                if invalid > 0:
                    warnings.append(
                        f"INVALID: {CULTURE_LABELS[culture]} condition {cond} "
                        f"has {invalid} predictions outside valid emotion set"
                    )

    return all_ok, warnings


def has_condition(results: dict, culture: str, condition: int) -> bool:
    """Check if a specific culture × condition has complete data."""
    return (culture in results
            and condition in results[culture]
            and len(results[culture][condition]) > 0)


def accuracy(items: list) -> float:
    if not items:
        return 0.0
    return sum(1 for r in items if r["correct"]) / len(items)


def per_emotion_acc(items: list) -> dict:
    counts = defaultdict(lambda: {"correct": 0, "total": 0})
    for r in items:
        g = r["gold_emotion"]
        counts[g]["total"] += 1
        if r["correct"]:
            counts[g]["correct"] += 1
    return {e: (c["correct"] / c["total"] if c["total"] > 0 else 0) for e, c in counts.items()}


def error_severity_counts(items: list) -> tuple:
    mild = severe = 0
    for r in items:
        if r["correct"] or r["predicted_emotion"] not in EMOTIONS:
            continue
        gs = SENTIMENT_MAP.get(r["gold_emotion"])
        ps = SENTIMENT_MAP.get(r["predicted_emotion"])
        if gs == ps:
            mild += 1
        else:
            severe += 1
    return mild, severe


def confusion_counts(items: list) -> np.ndarray:
    matrix = np.zeros((len(EMOTIONS), len(EMOTIONS)), dtype=int)
    eidx = {e: i for i, e in enumerate(EMOTIONS)}
    for r in items:
        g = r["gold_emotion"]
        p = r["predicted_emotion"]
        if g in eidx and p in eidx:
            matrix[eidx[g]][eidx[p]] += 1
    return matrix


# ---------------------------------------------------------------------------
# Figure 1: Grouped bar chart
# ---------------------------------------------------------------------------

def plot_grouped_accuracy(results: dict, output_path: Path):
    fig, ax = plt.subplots(figsize=(10, 5.5))

    cultures = [c for c in CULTURES_ORDER if c in results]
    conditions = sorted(set(c for cd in results.values() for c in cd.keys()))
    n_cultures = len(cultures)
    n_conditions = len(conditions)

    if n_cultures == 0 or n_conditions == 0:
        print(f"  SKIPPED {output_path.name}: no data available")
        plt.close(fig)
        return

    bar_width = 0.18
    x = np.arange(n_cultures)

    for j, cond in enumerate(conditions):
        accs = []
        has_data = []
        for culture in cultures:
            if has_condition(results, culture, cond):
                accs.append(accuracy(results[culture][cond]))
                has_data.append(True)
            else:
                accs.append(0)
                has_data.append(False)

        offset = (j - (n_conditions - 1) / 2) * bar_width
        bars = ax.bar(x + offset, accs, bar_width * 0.88,
                      label=CONDITION_LABELS[cond],
                      color=CONDITION_COLOURS[cond],
                      edgecolor="white", linewidth=0.5)

        # Value labels (only for present data)
        for k, (bar, val) in enumerate(zip(bars, accs)):
            if has_data[k] and val > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.008,
                        f"{val:.0%}", ha="center", va="bottom", fontsize=7.5)
            elif not has_data[k]:
                # Mark missing with a hatch pattern
                bar.set_hatch("///")
                bar.set_facecolor("#f0f0f0")
                bar.set_edgecolor("#cccccc")

    ax.set_xlabel("Culture")
    ax.set_ylabel("Accuracy")
    ax.set_title("Emotion Prediction Accuracy by Culture and Context Depth")
    ax.set_xticks(x)
    ax.set_xticklabels([CULTURE_LABELS[c] for c in cultures])
    ax.set_ylim(0, 1.0)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.legend(loc="upper right", frameon=True, framealpha=0.9)

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 2: Marginal gains heatmap
# ---------------------------------------------------------------------------

def plot_marginal_gains(results: dict, output_path: Path):
    cultures = [c for c in CULTURES_ORDER if c in results]
    steps = [(1, 2), (2, 3), (3, 4)]
    step_labels = ["None → Country", "Country → Rich", "Rich → Cited"]

    if not cultures:
        print(f"  SKIPPED {output_path.name}: no data available")
        return

    data = np.full((len(cultures), len(steps)), np.nan)
    for i, culture in enumerate(cultures):
        for j, (c1, c2) in enumerate(steps):
            if has_condition(results, culture, c1) and has_condition(results, culture, c2):
                a1 = accuracy(results[culture][c1])
                a2 = accuracy(results[culture][c2])
                data[i, j] = a2 - a1

    fig, ax = plt.subplots(figsize=(7, 5))

    # Mask NaN for colourmap
    masked = np.ma.masked_invalid(data)
    im = ax.imshow(masked, cmap="RdYlGn", aspect="auto", vmin=-0.15, vmax=0.15)

    ax.set_xticks(range(len(step_labels)))
    ax.set_xticklabels(step_labels, rotation=0)
    ax.set_yticks(range(len(cultures)))
    ax.set_yticklabels([CULTURE_LABELS[c] for c in cultures])

    # Annotate cells
    for i in range(len(cultures)):
        for j in range(len(steps)):
            if np.isnan(data[i, j]):
                ax.text(j, i, "N/A", ha="center", va="center",
                        fontsize=10, fontstyle="italic", color="#888888")
                # Grey out missing cells
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1,
                             fill=True, facecolor="#f0f0f0", edgecolor="#cccccc"))
            else:
                val = data[i, j]
                colour = "white" if abs(val) > 0.08 else "black"
                ax.text(j, i, f"{val:+.1%}", ha="center", va="center",
                        fontsize=10, fontweight="bold", color=colour)

    ax.set_title("Marginal Accuracy Gain Between Adjacent Conditions")
    fig.colorbar(im, ax=ax, label="Accuracy change (pp)", shrink=0.8)

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 3: Accuracy trend lines
# ---------------------------------------------------------------------------

def plot_accuracy_trend(results: dict, output_path: Path):
    fig, ax = plt.subplots(figsize=(8, 5))

    cultures = [c for c in CULTURES_ORDER if c in results]
    conditions = sorted(set(c for cd in results.values() for c in cd.keys()))

    if not cultures or not conditions:
        print(f"  SKIPPED {output_path.name}: no data available")
        plt.close(fig)
        return

    x = np.arange(len(conditions))

    culture_colours = {
        "english": "#e74c3c",
        "german": "#3498db",
        "arabic": "#2ecc71",
        "amharic": "#e67e22",
        "hindi": "#9b59b6",
        "spanish": "#1abc9c",
    }

    # Aggregate line (only from conditions where all cultures have data)
    agg_accs = []
    agg_x = []
    for i, cond in enumerate(conditions):
        all_items = []
        any_missing = False
        for culture in cultures:
            if has_condition(results, culture, cond):
                all_items.extend(results[culture][cond])
            else:
                any_missing = True
        if all_items:
            agg_accs.append(accuracy(all_items))
            agg_x.append(i)

    if agg_accs:
        ax.plot(agg_x, agg_accs, "k-o", linewidth=2.5, markersize=8,
                label="All cultures", zorder=10)

    # Per-culture lines — use NaN for missing points to break the line
    for culture in cultures:
        accs = []
        xs = []
        for i, cond in enumerate(conditions):
            if has_condition(results, culture, cond):
                accs.append(accuracy(results[culture][cond]))
                xs.append(i)
        if accs:
            ax.plot(xs, accs, "-o", linewidth=1.3, markersize=5, alpha=0.7,
                    color=culture_colours.get(culture, "gray"),
                    label=CULTURE_LABELS[culture])

    ax.set_xticks(list(range(len(conditions))))
    ax.set_xticklabels([CONDITION_LABELS[c] for c in conditions], rotation=15, ha="right")
    ax.set_ylabel("Accuracy")
    ax.set_title("Accuracy Trend Across Context Depth Levels")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.set_ylim(0, 1.0)
    ax.legend(loc="lower right", frameon=True, framealpha=0.9, ncol=2)

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 4: Confusion matrices
# ---------------------------------------------------------------------------

def plot_confusion_matrix(results: dict, condition: int, output_path: Path):
    all_items = []
    for culture in CULTURES_ORDER:
        if has_condition(results, culture, condition):
            all_items.extend(results[culture][condition])

    if not all_items:
        print(f"  SKIPPED {output_path.name}: no data for condition {condition}")
        return

    matrix = confusion_counts(all_items)

    # Normalise by row (gold label)
    row_sums = matrix.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1
    norm_matrix = matrix / row_sums

    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(norm_matrix, cmap="Blues", vmin=0, vmax=1, aspect="auto")

    ax.set_xticks(range(len(EMOTIONS)))
    ax.set_xticklabels(EMOTIONS, rotation=45, ha="right")
    ax.set_yticks(range(len(EMOTIONS)))
    ax.set_yticklabels(EMOTIONS)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Gold")
    ax.set_title(f"Confusion Matrix — {CONDITION_LABELS[condition]}")

    # Annotate
    for i in range(len(EMOTIONS)):
        for j in range(len(EMOTIONS)):
            val = norm_matrix[i, j]
            count = matrix[i, j]
            colour = "white" if val > 0.5 else "black"
            ax.text(j, i, f"{val:.0%}\n({count})", ha="center", va="center",
                    fontsize=8, color=colour)

    fig.colorbar(im, ax=ax, label="Row-normalised proportion", shrink=0.8)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 5: Error severity
# ---------------------------------------------------------------------------

def plot_error_severity(results: dict, output_path: Path):
    conditions = sorted(set(c for cd in results.values() for c in cd.keys()))

    mild_counts = []
    severe_counts = []
    labels = []
    has_data_flags = []

    for cond in conditions:
        all_items = []
        for culture in CULTURES_ORDER:
            if has_condition(results, culture, cond):
                all_items.extend(results[culture][cond])
        m, s = error_severity_counts(all_items)
        mild_counts.append(m)
        severe_counts.append(s)
        labels.append(CONDITION_LABELS[cond])
        has_data_flags.append(len(all_items) > 0)

    if not any(has_data_flags):
        print(f"  SKIPPED {output_path.name}: no data available")
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(labels))
    w = 0.5

    ax.bar(x, severe_counts, w, label="Severe (wrong sentiment)", color="#e74c3c")
    ax.bar(x, mild_counts, w, bottom=severe_counts,
           label="Mild (correct sentiment, wrong emotion)", color="#f5b041")

    # Total labels
    for i in range(len(labels)):
        total = mild_counts[i] + severe_counts[i]
        ax.text(x[i], total + 8, str(total), ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Number of errors")
    ax.set_title("Error Severity by Condition")
    ax.legend(loc="upper right", frameon=True)

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 6: Per-emotion accuracy across conditions
# ---------------------------------------------------------------------------

def plot_per_emotion_accuracy(results: dict, output_path: Path):
    conditions = sorted(set(c for cd in results.values() for c in cd.keys()))

    fig, axes = plt.subplots(2, 3, figsize=(13, 8), sharey=True)
    axes = axes.flatten()

    emotion_colours = {
        "anger": "#e74c3c",
        "fear": "#8e44ad",
        "sadness": "#3498db",
        "joy": "#f1c40f",
        "guilt": "#e67e22",
        "neutral": "#95a5a6",
    }

    for idx, emotion in enumerate(EMOTIONS):
        ax = axes[idx]
        accs_by_culture = {}

        for culture in CULTURES_ORDER:
            if culture not in results:
                continue
            accs = []
            has_any = False
            for cond in conditions:
                if has_condition(results, culture, cond):
                    ea = per_emotion_acc(results[culture][cond])
                    accs.append(ea.get(emotion, 0))
                    has_any = True
                else:
                    accs.append(0)
            if has_any:
                accs_by_culture[culture] = accs

        x = np.arange(len(conditions))
        n = len(accs_by_culture)
        if n == 0:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    transform=ax.transAxes, fontsize=10, color="#888")
            ax.set_title(emotion.capitalize(), fontweight="bold",
                         color=emotion_colours.get(emotion, "black"))
            continue
        w = 0.12

        for j, (culture, accs) in enumerate(accs_by_culture.items()):
            offset = (j - (n - 1) / 2) * w
            ax.bar(x + offset, accs, w * 0.9, label=CULTURE_LABELS[culture], alpha=0.85)

        ax.set_title(emotion.capitalize(), fontweight="bold",
                     color=emotion_colours.get(emotion, "black"))
        ax.set_xticks(x)
        ax.set_xticklabels([CONDITION_LABELS[c] for c in conditions],
                           rotation=40, ha="right", fontsize=7)
        ax.set_ylim(0, 1.0)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0))

        if idx == 0:
            ax.set_ylabel("Accuracy")
        if idx == 2:
            ax.legend(loc="upper left", fontsize=7, frameon=True, ncol=2)

    fig.suptitle("Per-Emotion Accuracy by Culture and Condition", fontweight="bold", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 7: Summary table
# ---------------------------------------------------------------------------

def plot_summary_table(results: dict, output_path: Path):
    cultures = [c for c in CULTURES_ORDER if c in results]
    conditions = sorted(set(c for cd in results.values() for c in cd.keys()))

    # Build table data
    col_labels = ["Culture"] + [CONDITION_LABELS[c] for c in conditions] + ["Best gain"]
    rows = []
    cell_colours = []

    for culture in cultures:
        row = [CULTURE_LABELS[culture]]
        accs = []
        for cond in conditions:
            if has_condition(results, culture, cond):
                a = accuracy(results[culture][cond])
                accs.append(a)
                row.append(f"{a:.1%}")
            else:
                accs.append(None)
                row.append("—")

        # Best gain (only from adjacent pairs where both exist)
        valid_accs = [(accs[i], accs[i+1], i) for i in range(len(accs)-1)
                      if accs[i] is not None and accs[i+1] is not None]
        if valid_accs:
            gains = [(a2 - a1, idx) for a1, a2, idx in valid_accs]
            best_gain, best_step = max(gains, key=lambda x: x[0])
            step_labels = ["→ Country", "→ Rich", "→ Cited"]
            row.append(f"{step_labels[best_step]} ({best_gain:+.1%})")
        else:
            row.append("—")

        rows.append(row)

        # Colour coding
        row_colours = ["#f8f9fa"]
        for a in accs:
            if a is None:
                row_colours.append("#f0f0f0")
            elif a >= 0.6:
                row_colours.append("#d5f5e3")
            elif a >= 0.45:
                row_colours.append("#fdebd0")
            else:
                row_colours.append("#fadbd8")
        row_colours.append("#f8f9fa")
        cell_colours.append(row_colours)

    # Aggregate row
    agg_row = ["ALL"]
    agg_accs = []
    for cond in conditions:
        all_items = []
        for culture in cultures:
            all_items.extend(results.get(culture, {}).get(cond, []))
        a = accuracy(all_items)
        agg_accs.append(a)
        agg_row.append(f"{a:.1%}")

    if len(agg_accs) >= 2:
        gains = [(agg_accs[i+1] - agg_accs[i], i) for i in range(len(agg_accs)-1)]
        best_gain, best_step = max(gains, key=lambda x: x[0])
        step_labels = ["→ Country", "→ Rich", "→ Cited"]
        agg_row.append(f"{step_labels[best_step]} ({best_gain:+.1%})")
    else:
        agg_row.append("—")
    rows.append(agg_row)

    agg_colours = ["#d5dbdb"] + ["#d5dbdb"] * len(conditions) + ["#d5dbdb"]
    cell_colours.append(agg_colours)

    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.axis("off")
    ax.set_title("Summary: Emotion Prediction Accuracy", fontweight="bold", fontsize=13, pad=20)

    table = ax.table(
        cellText=rows,
        colLabels=col_labels,
        cellColours=cell_colours,
        colColours=["#2c3e50"] * len(col_labels),
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.6)

    # Style header
    for j in range(len(col_labels)):
        cell = table[0, j]
        cell.set_text_props(color="white", fontweight="bold")

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    from __about__ import BANNER
    print(BANNER)

    parser = argparse.ArgumentParser(description="Emometria — descriptive visualisations")
    parser.add_argument("--results-dir", required=True, help="Directory with result JSON files")
    parser.add_argument("--output-dir", required=True, help="Directory for output figures")
    parser.add_argument("--format", default="png", choices=["png", "pdf", "svg"],
                        help="Output format (default: png)")

    args = parser.parse_args()
    results_dir = Path(args.results_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    ext = args.format

    setup_style()

    print("Loading results...")
    results = load_results(results_dir)
    cultures_found = [c for c in CULTURES_ORDER if c in results]
    conditions_found = sorted(set(c for cd in results.values() for c in cd.keys()))
    print(f"  Cultures: {', '.join(CULTURE_LABELS[c] for c in cultures_found)}")
    print(f"  Conditions: {conditions_found}")

    # Validate
    all_ok, warnings = validate_results(results)
    if warnings:
        print(f"\n  DATA WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"    WARNING: {w}")

    if not cultures_found:
        print("\n  ERROR: No result files found. Nothing to visualise.")
        return

    if not all_ok:
        print(f"\n  Data is incomplete. Figures will reflect available data only.")
        print(f"  Missing conditions will be shown as hatched/greyed out.")
        print(f"  Marginal gains will show N/A for missing comparisons.\n")

    total_items = sum(
        len(results[c][cond])
        for c in results for cond in results[c]
    )
    expected_total = len(CULTURES_ORDER) * 4 * EXPECTED_ITEMS
    print(f"  Total data points: {total_items:,} / {expected_total:,} expected "
          f"({total_items/expected_total:.0%} complete)")

    print("\nGenerating figures...")

    plot_grouped_accuracy(results, output_dir / f"grouped_accuracy.{ext}")
    plot_marginal_gains(results, output_dir / f"marginal_gains.{ext}")
    plot_accuracy_trend(results, output_dir / f"accuracy_trend.{ext}")
    plot_error_severity(results, output_dir / f"error_severity.{ext}")
    plot_per_emotion_accuracy(results, output_dir / f"per_emotion_accuracy.{ext}")
    plot_summary_table(results, output_dir / f"summary_table.{ext}")

    for cond in conditions_found:
        plot_confusion_matrix(results, cond, output_dir / f"confusion_cond{cond}.{ext}")

    print(f"\nDone. {len(list(output_dir.glob(f'*.{ext}')))} figures saved to {output_dir}/")


if __name__ == "__main__":
    main()