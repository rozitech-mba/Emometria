"""
Error-severity breakdown for Chapter 4.

Reads the same per-item results used by build_dissertation_export.py, classifies
every incorrect (but in-vocabulary) prediction into MILD / MODERATE / SEVERE per
valence-group rules, and writes:
  - dissertation_ch4_export/error_severity.csv             (72 rows)
  - dissertation_ch4_export/error_severity_aggregate.csv   (4 rows)
  - dissertation_ch4_export/figures/fig6_error_severity.png

Severity rules (see spec):
  - MILD     : both predicted and gold are in NEGATIVE = {anger, fear, sadness, guilt}
  - MODERATE : exactly one of {predicted, gold} is NEUTRAL (other is not)
  - SEVERE   : one of {predicted, gold} is POSITIVE (joy) and the other is in NEGATIVE
  - Correct items are excluded (not errors).
  - Out-of-vocabulary predictions counted separately as INVALID (no severity).
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Re-use the constants from the main export script so labels stay consistent.
from build_dissertation_export import (
    EXPORT_DIR, FIGURES_DIR, RESULTS_DIR,
    MODELS, MODEL_LABELS,
    CULTURES_ORDER, CULTURE_LABEL,
    CONDITIONS, COND_SHORT,
    PALETTE,
)

# ---------------------------------------------------------------------------
# Valence groups
# ---------------------------------------------------------------------------

NEGATIVE = {"anger", "fear", "sadness", "guilt"}
POSITIVE = {"joy"}
NEUTRAL  = {"neutral"}
VOCAB    = NEGATIVE | POSITIVE | NEUTRAL  # 6 labels


def classify_error(pred: str, gold: str) -> str:
    """
    Classify an incorrect (pred != gold) pair where BOTH are in-vocabulary.
    Returns one of: "mild", "moderate", "severe".
    Raises ValueError if either label is out of vocabulary (caller must handle
    invalid items separately).
    """
    if pred not in VOCAB or gold not in VOCAB:
        raise ValueError(f"Out-of-vocab label: pred={pred!r}, gold={gold!r}")

    # SEVERE: one positive, the other negative
    if (pred in POSITIVE and gold in NEGATIVE) or \
       (gold in POSITIVE and pred in NEGATIVE):
        return "severe"

    # MODERATE: exactly one is neutral
    if (pred in NEUTRAL) ^ (gold in NEUTRAL):
        return "moderate"

    # MILD: both negative (only remaining case for an incorrect pair within vocab)
    if pred in NEGATIVE and gold in NEGATIVE:
        return "mild"

    # Defensive: shouldn't reach here given the 6-label vocabulary
    raise ValueError(f"Unclassified pair: pred={pred!r}, gold={gold!r}")

# ---------------------------------------------------------------------------
# Load + tally
# ---------------------------------------------------------------------------

def tally():
    """
    Returns:
      per_cell[(model, culture, cond)] = {"mild":n, "moderate":n, "severe":n, "invalid":n}
      totals = {"errors_classified":N, "invalid":N, "unclassifiable":N}
    """
    per_cell = {}
    totals = {"errors_classified": 0, "invalid": 0, "unclassifiable": 0}
    unclassifiable_examples = []

    for model in MODELS:
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                fp = RESULTS_DIR / model / f"{culture}_condition{cond}.json"
                data = json.loads(fp.read_text())
                counts = {"mild": 0, "moderate": 0, "severe": 0, "invalid": 0}

                for r in data:
                    if r.get("correct"):
                        continue  # not an error
                    if not r.get("valid"):
                        # OOV prediction — counted as invalid, no severity
                        counts["invalid"] += 1
                        totals["invalid"] += 1
                        continue

                    pred = r.get("predicted_emotion")
                    gold = r.get("gold_emotion")
                    # In-vocab but incorrect
                    try:
                        sev = classify_error(pred, gold)
                        counts[sev] += 1
                        totals["errors_classified"] += 1
                    except ValueError:
                        totals["unclassifiable"] += 1
                        if len(unclassifiable_examples) < 5:
                            unclassifiable_examples.append(
                                (model, culture, cond, pred, gold)
                            )

                per_cell[(model, culture, cond)] = counts

    return per_cell, totals, unclassifiable_examples

# ---------------------------------------------------------------------------
# CSV outputs
# ---------------------------------------------------------------------------

def fmt_pct(num, denom):
    if denom == 0:
        return "0.0"
    return f"{(num / denom) * 100:.1f}"

def write_per_cell_csv(per_cell):
    rows = []
    for model in MODELS:
        for culture in CULTURES_ORDER:
            for cond in CONDITIONS:
                c = per_cell[(model, culture, cond)]
                n_err = c["mild"] + c["moderate"] + c["severe"]
                rows.append([
                    MODEL_LABELS[model],
                    CULTURE_LABEL[culture],
                    COND_SHORT[cond],
                    n_err,
                    c["mild"], c["moderate"], c["severe"],
                    c["invalid"],
                    fmt_pct(c["mild"], n_err),
                    fmt_pct(c["moderate"], n_err),
                    fmt_pct(c["severe"], n_err),
                ])
    path = EXPORT_DIR / "error_severity.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "culture", "condition",
                    "n_errors", "n_mild", "n_moderate", "n_severe", "n_invalid",
                    "pct_mild", "pct_moderate", "pct_severe"])
        w.writerows(rows)
    return path

def write_aggregate_csv(per_cell):
    agg = {c: {"mild": 0, "moderate": 0, "severe": 0} for c in CONDITIONS}
    for (model, culture, cond), c in per_cell.items():
        for k in ("mild", "moderate", "severe"):
            agg[cond][k] += c[k]
    rows = []
    for cond in CONDITIONS:
        a = agg[cond]
        n_err = a["mild"] + a["moderate"] + a["severe"]
        rows.append([
            COND_SHORT[cond], n_err,
            a["mild"], a["moderate"], a["severe"],
            fmt_pct(a["mild"], n_err),
            fmt_pct(a["moderate"], n_err),
            fmt_pct(a["severe"], n_err),
        ])
    path = EXPORT_DIR / "error_severity_aggregate.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["condition", "n_errors",
                    "n_mild", "n_moderate", "n_severe",
                    "pct_mild", "pct_moderate", "pct_severe"])
        w.writerows(rows)
    return path, agg

# ---------------------------------------------------------------------------
# Figure 6
# ---------------------------------------------------------------------------

def fig6(agg):
    """
    Stacked bar chart: severity composition (% of errors) per condition.
    Colours: Okabe–Ito yellow / orange / pink for mild / moderate / severe.
    """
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

    conds = CONDITIONS
    mild_pct = []
    mod_pct = []
    sev_pct = []
    n_errs = []
    for c in conds:
        a = agg[c]
        n = a["mild"] + a["moderate"] + a["severe"]
        n_errs.append(n)
        if n == 0:
            mild_pct.append(0); mod_pct.append(0); sev_pct.append(0)
        else:
            mild_pct.append(a["mild"] / n * 100)
            mod_pct.append(a["moderate"] / n * 100)
            sev_pct.append(a["severe"] / n * 100)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    xs = np.arange(len(conds))
    width = 0.6

    c_mild = PALETTE["yellow"]   # #F0E442
    c_mod  = PALETTE["orange"]   # #D55E00
    c_sev  = PALETTE["pink"]     # #CC79A7

    b1 = ax.bar(xs, mild_pct, width, color=c_mild, edgecolor="black",
                linewidth=0.6, label="Mild (both negative)")
    b2 = ax.bar(xs, mod_pct, width, bottom=mild_pct,
                color=c_mod, edgecolor="black", linewidth=0.6,
                label="Moderate (one neutral)")
    bottoms_sev = [m + md for m, md in zip(mild_pct, mod_pct)]
    b3 = ax.bar(xs, sev_pct, width, bottom=bottoms_sev,
                color=c_sev, edgecolor="black", linewidth=0.6,
                label="Severe (joy ↔ negative)")

    # Label each segment with its rounded percentage
    for i, (m, md, s) in enumerate(zip(mild_pct, mod_pct, sev_pct)):
        if m > 4:
            ax.text(i, m / 2, f"{m:.1f}%", ha="center", va="center", fontsize=10)
        if md > 4:
            ax.text(i, m + md / 2, f"{md:.1f}%", ha="center", va="center",
                    fontsize=10, color="white")
        if s > 4:
            ax.text(i, m + md + s / 2, f"{s:.1f}%", ha="center", va="center",
                    fontsize=10, color="white")

    # n_errors annotation above each bar
    for i, n in enumerate(n_errs):
        ax.text(i, 101.5, f"n_errors = {n:,}", ha="center", fontsize=9,
                color="#555555")

    ax.set_xticks(xs)
    ax.set_xticklabels([COND_SHORT[c] for c in conds])
    ax.set_ylim(0, 108)
    ax.set_xlabel("Condition")
    ax.set_ylabel("Share of errors (%)")
    ax.set_title("Error-severity composition by condition\n"
                 "(pooled across 3 models × 6 cultures; correct and OOV items excluded)")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, -0.12), ncol=3)
    plt.tight_layout()
    out = FIGURES_DIR / "fig6_error_severity.png"
    plt.savefig(out, bbox_inches="tight")
    plt.close()
    return out

# ---------------------------------------------------------------------------
# Caption append
# ---------------------------------------------------------------------------

CAPTION_FIG6 = """\

Fig 6 — fig6_error_severity.png
Stacked bar chart of the severity composition of errors in each condition,
pooled across the three models and six cultures. Each error is classified as
MILD (both predicted and gold in the negative-valence group: anger / fear /
sadness / guilt), MODERATE (exactly one of {predicted, gold} is neutral and the
other is not), or SEVERE (one of {predicted, gold} is the positive label joy
while the other is in the negative-valence group). Correct predictions and
out-of-vocabulary predictions are excluded; the per-condition error totals are
annotated above each bar.
"""

def append_caption():
    path = EXPORT_DIR / "figure_captions.txt"
    existing = path.read_text() if path.exists() else ""
    if "Fig 6 — fig6_error_severity.png" in existing:
        return  # idempotent
    path.write_text(existing + CAPTION_FIG6)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    if not EXPORT_DIR.exists():
        sys.exit(f"Missing {EXPORT_DIR}; run build_dissertation_export.py first.")

    print("Classifying errors...")
    per_cell, totals, unclassifiable = tally()

    print(f"  Classified errors (mild + moderate + severe): {totals['errors_classified']:,}")
    print(f"  Invalid (out-of-vocab) items:                 {totals['invalid']:,}")
    print(f"  Unclassifiable items:                         {totals['unclassifiable']:,}")
    if unclassifiable:
        print("  Examples of unclassifiable items:")
        for m, c, cond, p, g in unclassifiable:
            print(f"    [{m} / {c} / C{cond}] pred={p!r} gold={g!r}")
    else:
        print("  (no unclassifiable items — every error fell into exactly one severity bucket)")

    print("Writing CSVs...")
    p1 = write_per_cell_csv(per_cell)
    print(f"  -> {p1}")
    p2, agg = write_aggregate_csv(per_cell)
    print(f"  -> {p2}")

    print("Drawing fig6...")
    p3 = fig6(agg)
    print(f"  -> {p3}")

    print("Appending caption...")
    append_caption()

    print("Done.")

if __name__ == "__main__":
    main()
