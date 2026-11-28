"""
Emometria — Statistical Visualisations
======================================

Generates publication-quality figures from the inferential statistics
produced by statistical_analysis.py. These complement the descriptive
figures from visualise_results.py.

Usage:
  python statistical_visualisation.py --stats-report stats_report.json --output-dir ./figures
  python statistical_visualisation.py --stats-report stats_report.json --output-dir ./figures --format pdf

Produces:
  1. forest_plot.{ext}            -- Forest plot of planned contrasts with 95% CIs
  2. effect_sizes.{ext}           -- Cohen's h effect sizes per contrast per culture
  3. trend_significance.{ext}     -- Per-culture trend test results (Page's L)
  4. omnibus_summary.{ext}        -- Cochran's Q results per culture with significance
  5. contrast_detail.{ext}        -- McNemar gain/loss counts per contrast

Requirements:
  pip install matplotlib numpy
"""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CULTURES_ORDER = ["USA", "Germany", "UAE", "Ethiopia", "India", "Mexico"]

CONTRAST_LABELS_SHORT = ["-> Country", "-> Rich", "-> Cited"]
CONTRAST_LABELS_FULL = [
    "No context -> Country label",
    "Country label -> Rich prompt",
    "Rich prompt -> Rich + cited",
]

CONTRAST_COLOURS = ["#5dade2", "#2e86c1", "#1a5276"]

CULTURE_COLOURS = {
    "USA": "#e74c3c",
    "Germany": "#3498db",
    "UAE": "#2ecc71",
    "Ethiopia": "#e67e22",
    "India": "#9b59b6",
    "Mexico": "#1abc9c",
}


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
# Figure 1: Forest plot of planned contrasts with 95% CIs
# ---------------------------------------------------------------------------

def plot_forest(report: dict, output_path: Path):
    """
    Forest plot showing accuracy differences and 95% bootstrap CIs
    for each planned contrast, both aggregate and per-culture.
    """
    fig, axes = plt.subplots(1, 3, figsize=(15, 7), sharey=True)

    agg_contrasts = report["aggregate"]["contrasts"]
    cultures = [c for c in CULTURES_ORDER if c in report["per_culture"]]

    for col, (contrast_idx, ax) in enumerate(zip(range(3), axes)):
        agg_c = agg_contrasts[contrast_idx]

        y_positions = []
        labels = []
        y = 0

        # Aggregate first
        diff = agg_c["delta"]
        ci = agg_c["ci_95"]
        bonf_sig = agg_c["bonferroni"]["significant_corrected"]

        ax.plot(diff, y, "kD", markersize=10, zorder=5)
        ax.plot([ci["ci_low"], ci["ci_high"]], [y, y], "k-", linewidth=2.5, zorder=4)
        sig_marker = " ***" if agg_c["bonferroni"]["p_corrected"] < 0.001 else \
                     " **" if agg_c["bonferroni"]["p_corrected"] < 0.01 else \
                     " *" if bonf_sig else ""
        labels.append(f"ALL{sig_marker}")
        y_positions.append(y)
        y += 1.5  # gap between aggregate and per-culture

        # Per-culture
        for culture in cultures:
            c_data = report["per_culture"][culture]
            c_contrast = c_data["contrasts"][contrast_idx]
            c_diff = c_contrast["delta"]
            c_ci = c_contrast["ci_95"]
            c_bonf_sig = c_contrast["bonferroni"]["significant_corrected"]

            colour = CULTURE_COLOURS.get(culture, "gray")
            ax.plot(c_diff, y, "o", color=colour, markersize=8, zorder=5)
            ax.plot([c_ci["ci_low"], c_ci["ci_high"]], [y, y],
                    "-", color=colour, linewidth=1.8, zorder=4)

            sig_marker = " *" if c_bonf_sig else ""
            labels.append(f"{culture}{sig_marker}")
            y_positions.append(y)
            y += 1

        # Zero line
        ax.axvline(0, color="#cccccc", linewidth=1, linestyle="--", zorder=1)

        ax.set_yticks(y_positions)
        ax.set_yticklabels(labels)
        ax.set_xlabel("Accuracy difference")
        ax.set_title(CONTRAST_LABELS_SHORT[col])
        ax.invert_yaxis()

        # Shade positive region
        xlim = ax.get_xlim()
        ax.axvspan(0, max(xlim[1], 0.01), alpha=0.04, color="green", zorder=0)
        ax.axvspan(min(xlim[0], -0.01), 0, alpha=0.04, color="red", zorder=0)

    fig.suptitle("Planned Contrasts: Accuracy Difference with 95% Bootstrap CI",
                 fontweight="bold", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 2: Effect sizes (Cohen's h) per contrast per culture
# ---------------------------------------------------------------------------

def plot_effect_sizes(report: dict, output_path: Path):
    """
    Grouped bar chart of Cohen's h effect sizes.
    Horizontal reference lines at conventional thresholds (0.2, 0.5, 0.8).
    """
    fig, ax = plt.subplots(figsize=(10, 5.5))

    cultures = [c for c in CULTURES_ORDER if c in report["per_culture"]]
    n_cultures = len(cultures)
    x = np.arange(n_cultures)
    bar_width = 0.22

    for j in range(3):
        h_vals = []
        for culture in cultures:
            c_contrast = report["per_culture"][culture]["contrasts"][j]
            h_vals.append(abs(c_contrast["cohens_h"]))

        offset = (j - 1) * bar_width
        bars = ax.bar(x + offset, h_vals, bar_width * 0.88,
                      label=CONTRAST_LABELS_SHORT[j],
                      color=CONTRAST_COLOURS[j],
                      edgecolor="white", linewidth=0.5)

        for bar, val in zip(bars, h_vals):
            if val > 0.02:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.008,
                        f"{val:.2f}", ha="center", va="bottom", fontsize=7.5)

    # Threshold lines
    for threshold, label, style in [(0.2, "Small", ":"), (0.5, "Medium", "--"), (0.8, "Large", "-.")]:
        ax.axhline(threshold, color="#aaaaaa", linewidth=0.8, linestyle=style, zorder=0)
        ax.text(n_cultures - 0.5 + 0.3, threshold + 0.01, label,
                fontsize=8, color="#888888", va="bottom")

    ax.set_xticks(x)
    ax.set_xticklabels(cultures)
    ax.set_xlabel("Culture")
    ax.set_ylabel("|Cohen's h|")
    ax.set_title("Effect Sizes (Cohen's h) by Culture and Contrast")
    ax.legend(loc="upper left", frameon=True, framealpha=0.9)
    ax.set_ylim(0, max(1.0, ax.get_ylim()[1]))

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 3: Trend significance per culture (Page's L)
# ---------------------------------------------------------------------------

def plot_trend_significance(report: dict, output_path: Path):
    """
    Horizontal bar chart showing Page's L z-scores per culture,
    with significance threshold marked.
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    cultures = [c for c in CULTURES_ORDER if c in report["per_culture"]]
    z_scores = []
    p_values = []
    colours = []

    # Include aggregate
    agg_z = report["aggregate"]["trend"]["z"]
    agg_p = report["aggregate"]["trend"]["p"]
    agg_sig = report["aggregate"]["trend"]["significant"]

    all_entries = [("ALL", agg_z, agg_p, agg_sig)]
    for culture in cultures:
        t = report["per_culture"][culture]["trend"]
        all_entries.append((culture, t["z"], t["p"], t["significant"]))

    labels = [e[0] for e in all_entries]
    zs = [e[1] for e in all_entries]
    sigs = [e[3] for e in all_entries]

    y = np.arange(len(labels))
    bar_colours = []
    for i, (label, z, p, sig) in enumerate(all_entries):
        if label == "ALL":
            bar_colours.append("#2c3e50" if sig else "#95a5a6")
        else:
            base = CULTURE_COLOURS.get(label, "#888888")
            bar_colours.append(base if sig else "#cccccc")

    bars = ax.barh(y, zs, color=bar_colours, edgecolor="white", height=0.6)

    # Significance threshold
    z_crit = 1.645  # one-tailed, alpha = 0.05
    ax.axvline(z_crit, color="#e74c3c", linewidth=1.2, linestyle="--", zorder=0)
    ax.text(z_crit + 0.05, len(labels) - 0.3, "p = .05", fontsize=8,
            color="#e74c3c", va="top")

    # Annotate bars with p-values
    for i, (bar, (label, z, p, sig)) in enumerate(zip(bars, all_entries)):
        sig_text = f"p = {p:.4f}" if p >= 0.0001 else f"p < .0001"
        if sig:
            sig_text += " *"
        x_pos = max(bar.get_width() + 0.08, 0.08)
        ax.text(x_pos, bar.get_y() + bar.get_height() / 2,
                sig_text, va="center", fontsize=9)

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Page's L z-score")
    ax.set_title("Monotonic Trend Test (Page's L) -- Does Accuracy Increase with Context?")
    ax.invert_yaxis()

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 4: Omnibus significance per culture (Cochran's Q)
# ---------------------------------------------------------------------------

def plot_omnibus_summary(report: dict, output_path: Path):
    """
    Summary chart showing Cochran's Q statistic and p-value per culture,
    indicating whether the four conditions differ significantly.
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    cultures = [c for c in CULTURES_ORDER if c in report["per_culture"]]

    all_entries = [("ALL",
                    report["aggregate"]["omnibus"]["Q"],
                    report["aggregate"]["omnibus"]["p"],
                    report["aggregate"]["omnibus"]["significant"])]
    for culture in cultures:
        o = report["per_culture"][culture]["omnibus"]
        all_entries.append((culture, o["Q"], o["p"], o["significant"]))

    labels = [e[0] for e in all_entries]
    qs = [e[1] for e in all_entries]
    sigs = [e[3] for e in all_entries]

    y = np.arange(len(labels))
    bar_colours = []
    for label, q, p, sig in all_entries:
        if label == "ALL":
            bar_colours.append("#2c3e50" if sig else "#95a5a6")
        else:
            bar_colours.append(CULTURE_COLOURS.get(label, "#888") if sig else "#cccccc")

    bars = ax.barh(y, qs, color=bar_colours, edgecolor="white", height=0.6)

    # Critical value line (df=3, alpha=0.05)
    chi2_crit = 7.815
    ax.axvline(chi2_crit, color="#e74c3c", linewidth=1.2, linestyle="--", zorder=0)
    ax.text(chi2_crit + 0.3, len(labels) - 0.3, "X2 crit = 7.815", fontsize=8,
            color="#e74c3c", va="top")

    for i, (bar, (label, q, p, sig)) in enumerate(zip(bars, all_entries)):
        sig_text = f"Q = {q:.1f}, p = {p:.4f}" if p >= 0.0001 else f"Q = {q:.1f}, p < .0001"
        if sig:
            sig_text += " *"
        x_pos = max(bar.get_width() + 0.3, 0.3)
        ax.text(x_pos, bar.get_y() + bar.get_height() / 2,
                sig_text, va="center", fontsize=9)

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Cochran's Q")
    ax.set_title("Omnibus Test -- Do Conditions Differ? (Cochran's Q, df = 3)")
    ax.invert_yaxis()

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Figure 5: McNemar gain/loss detail
# ---------------------------------------------------------------------------

def plot_contrast_detail(report: dict, output_path: Path):
    """
    For each planned contrast, show the number of items that switched
    from wrong->correct (gains) vs correct->wrong (losses), per culture.
    This is the raw data behind McNemar's test.
    """
    fig, axes = plt.subplots(1, 3, figsize=(15, 6), sharey=True)

    cultures = [c for c in CULTURES_ORDER if c in report["per_culture"]]

    for col, ax in enumerate(axes):
        gains = []
        losses = []

        # Aggregate
        agg_c = report["aggregate"]["contrasts"][col]
        gains.append(agg_c["b_gains"])
        losses.append(agg_c["b_losses"])

        # Per culture
        for culture in cultures:
            c_contrast = report["per_culture"][culture]["contrasts"][col]
            gains.append(c_contrast["b_gains"])
            losses.append(c_contrast["b_losses"])

        labels = ["ALL"] + cultures
        y = np.arange(len(labels))
        h = 0.35

        bars_gain = ax.barh(y - h / 2, gains, h, color="#27ae60", label="Gains (wrong -> correct)")
        bars_loss = ax.barh(y + h / 2, [-l for l in losses], h, color="#e74c3c", label="Losses (correct -> wrong)")

        # Annotate counts
        for i in range(len(labels)):
            if gains[i] > 0:
                ax.text(gains[i] + 1, y[i] - h / 2, str(gains[i]),
                        va="center", fontsize=8, color="#27ae60")
            if losses[i] > 0:
                ax.text(-losses[i] - 1, y[i] + h / 2, str(losses[i]),
                        va="center", ha="right", fontsize=8, color="#e74c3c")

        ax.axvline(0, color="#333333", linewidth=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels(labels)
        ax.set_xlabel("← Losses          Items          Gains ->")
        ax.set_title(CONTRAST_LABELS_SHORT[col])

        if col == 0:
            ax.legend(loc="lower right", fontsize=8, frameon=True)

    fig.suptitle("McNemar Contrast Detail: Items Gained vs Lost at Each Step",
                 fontweight="bold", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(output_path)
    plt.close(fig)
    print(f"  Saved: {output_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    from __about__ import BANNER
    print(BANNER)

    parser = argparse.ArgumentParser(
        description="Emometria — statistical visualisations"
    )
    parser.add_argument("--stats-report", required=True,
                        help="JSON report from statistical_analysis.py")
    parser.add_argument("--output-dir", required=True,
                        help="Directory for output figures")
    parser.add_argument("--format", default="png", choices=["png", "pdf", "svg"],
                        help="Output format (default: png)")

    args = parser.parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    ext = args.format

    setup_style()

    print("Loading statistical report...")
    report_path = Path(args.stats_report)
    if not report_path.exists():
        print(f"  ERROR: {report_path} not found.")
        print(f"  Run statistical_analysis.py --output {report_path} first.")
        return

    report = json.loads(report_path.read_text(encoding="utf-8"))

    # Validate report structure
    if "aggregate" not in report or "per_culture" not in report:
        print("  ERROR: Report missing required sections (aggregate, per_culture).")
        return

    if "contrasts" not in report["aggregate"]:
        print("  ERROR: Report missing aggregate contrasts. Was statistical_analysis.py run successfully?")
        return

    n_cultures = len(report["per_culture"])
    n_contrasts = len(report["aggregate"]["contrasts"])
    print(f"  Cultures: {n_cultures}, Contrasts: {n_contrasts}")

    if n_cultures == 0:
        print("  ERROR: No per-culture data in report. Nothing to visualise.")
        return

    print("\nGenerating statistical figures...")

    plot_forest(report, output_dir / f"forest_plot.{ext}")
    plot_effect_sizes(report, output_dir / f"effect_sizes.{ext}")
    plot_trend_significance(report, output_dir / f"trend_significance.{ext}")
    plot_omnibus_summary(report, output_dir / f"omnibus_summary.{ext}")
    plot_contrast_detail(report, output_dir / f"contrast_detail.{ext}")

    print(f"\nDone. {len(list(output_dir.glob(f'*.{ext}')))} figures in {output_dir}/")


if __name__ == "__main__":
    main()