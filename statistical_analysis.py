"""
Emometria — Statistical Analysis
================================

Implements the inferential statistics described in thesis section 5.6:
  1. One-way repeated-measures ANOVA (or Friedman's test if assumptions violated)
  2. Planned contrasts between adjacent conditions (1->2, 2->3, 3->4)
  3. Monotonic trend analysis across the four ordered conditions
  4. Per-culture analyses repeating the above structure
  5. Effect sizes (Cohen's d for contrasts, eta-squared for ANOVA)
  6. 95% confidence intervals for accuracy differences

Usage:
  python statistical_analysis.py --results-dir ./results
  python statistical_analysis.py --results-dir ./results --output stats_report.json

Requirements:
  pip install scipy numpy
"""

import argparse
import json
import sys
from pathlib import Path
from collections import defaultdict

import numpy as np
from scipy import stats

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

CONDITION_LABELS = {1: "No context", 2: "Country label", 3: "Rich prompt", 4: "Rich + cited"}
CONDITIONS = [1, 2, 3, 4]
EXPECTED_ITEMS = 400

SENTIMENT_MAP = {
    "joy": "positive", "anger": "negative", "fear": "negative",
    "sadness": "negative", "guilt": "negative", "neutral": "neutral",
}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_results(results_dir: Path) -> dict:
    results = defaultdict(dict)
    for culture_key in CULTURES_ORDER:
        for condition in CONDITIONS:
            filepath = results_dir / f"{culture_key}_condition{condition}.json"
            if filepath.exists():
                data = json.loads(filepath.read_text(encoding="utf-8"))
                if len(data) > 0:
                    results[culture_key][condition] = data
    return dict(results)


def validate_complete(results: dict) -> bool:
    """Check all 24 cells are present and full."""
    ok = True
    for culture in CULTURES_ORDER:
        for cond in CONDITIONS:
            items = results.get(culture, {}).get(cond, [])
            if len(items) < EXPECTED_ITEMS:
                print(f"  WARNING: {CULTURE_LABELS.get(culture, culture)} condition {cond}: "
                      f"{len(items)}/{EXPECTED_ITEMS} items", file=sys.stderr)
                ok = False
    return ok


# ---------------------------------------------------------------------------
# Per-item scoring
# ---------------------------------------------------------------------------

def score_items(items: list) -> np.ndarray:
    """Return binary array: 1 = correct, 0 = incorrect."""
    return np.array([1 if r["correct"] else 0 for r in items], dtype=float)


def accuracy(items: list) -> float:
    if not items:
        return 0.0
    return sum(1 for r in items if r["correct"]) / len(items)


# ---------------------------------------------------------------------------
# Bootstrap confidence interval for accuracy difference
# ---------------------------------------------------------------------------

def bootstrap_ci_diff(scores_a: np.ndarray, scores_b: np.ndarray,
                      n_boot: int = 10000, alpha: float = 0.05) -> dict:
    """
    Bootstrap 95% CI for the accuracy difference (b - a).
    Uses paired resampling since both arrays correspond to the same items.
    """
    n = len(scores_a)
    assert len(scores_b) == n, "Arrays must have same length for paired bootstrap"

    rng = np.random.default_rng(seed=42)
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        diffs[i] = scores_b[idx].mean() - scores_a[idx].mean()

    observed_diff = scores_b.mean() - scores_a.mean()
    ci_low = np.percentile(diffs, 100 * alpha / 2)
    ci_high = np.percentile(diffs, 100 * (1 - alpha / 2))

    return {
        "diff": round(float(observed_diff), 4),
        "ci_low": round(float(ci_low), 4),
        "ci_high": round(float(ci_high), 4),
        "significant": bool(ci_low > 0 or ci_high < 0),  # CI excludes zero
    }


# ---------------------------------------------------------------------------
# Effect size: Cohen's h for proportions
# ---------------------------------------------------------------------------

def cohens_h(p1: float, p2: float) -> float:
    """Cohen's h effect size for difference between two proportions."""
    return float(2 * (np.arcsin(np.sqrt(p2)) - np.arcsin(np.sqrt(p1))))


# ---------------------------------------------------------------------------
# Normality test (Shapiro-Wilk on per-item residuals)
# ---------------------------------------------------------------------------

def test_normality(score_arrays: list[np.ndarray]) -> dict:
    """
    Test normality assumption for repeated-measures ANOVA.
    Tests residuals from the grand mean of per-item differences.
    """
    # Compute per-item mean across conditions
    stacked = np.column_stack(score_arrays)  # shape: (n_items, n_conditions)
    item_means = stacked.mean(axis=1)
    residuals = stacked - item_means[:, np.newaxis]

    # Shapiro-Wilk on flattened residuals (sample if > 5000)
    flat = residuals.flatten()
    if len(flat) > 5000:
        rng = np.random.default_rng(42)
        flat = rng.choice(flat, 5000, replace=False)

    stat, p = stats.shapiro(flat)
    return {
        "shapiro_stat": round(float(stat), 4),
        "shapiro_p": round(float(p), 6),
        "normal": bool(p > 0.05),
    }


# ---------------------------------------------------------------------------
# Cochran's Q test (non-parametric for binary repeated measures)
# ---------------------------------------------------------------------------

def cochrans_q(score_arrays: list[np.ndarray]) -> dict:
    """
    Cochran's Q test for k related samples of binary data.
    This is the appropriate non-parametric alternative for binary outcomes
    in a repeated-measures design (more suitable than Friedman for 0/1 data).
    """
    k = len(score_arrays)
    n = len(score_arrays[0])
    X = np.column_stack(score_arrays)  # n x k

    row_sums = X.sum(axis=1)       # L_i
    col_sums = X.sum(axis=0)       # T_j
    grand_total = X.sum()           # N

    numerator = (k - 1) * (k * (col_sums ** 2).sum() - grand_total ** 2)
    denominator = k * grand_total - (row_sums ** 2).sum()

    if denominator == 0:
        return {"Q": 0, "p": 1.0, "df": k - 1, "significant": False}

    Q = numerator / denominator
    df = k - 1
    p = float(1 - stats.chi2.cdf(Q, df))

    return {
        "Q": round(float(Q), 4),
        "p": round(p, 6),
        "df": int(df),
        "significant": bool(p < 0.05),
    }


# ---------------------------------------------------------------------------
# McNemar's test (planned contrasts between adjacent conditions)
# ---------------------------------------------------------------------------

def mcnemar_test(scores_a: np.ndarray, scores_b: np.ndarray) -> dict:
    """
    McNemar's test for paired binary data.
    Tests whether the proportion correct differs between two conditions
    applied to the same items.
    """
    # Count discordant pairs
    b_correct_a_wrong = int(((scores_b == 1) & (scores_a == 0)).sum())  # b > a
    a_correct_b_wrong = int(((scores_a == 1) & (scores_b == 0)).sum())  # a > b

    n_discordant = b_correct_a_wrong + a_correct_b_wrong

    if n_discordant == 0:
        return {
            "chi2": 0.0, "p": 1.0,
            "b_gains": 0, "b_losses": 0,
            "significant": False,
            "exact_p": 1.0,
        }

    # Use exact binomial test if discordant pairs < 25, otherwise chi-squared
    if n_discordant < 25:
        exact = stats.binomtest(b_correct_a_wrong, n_discordant, 0.5)
        p_exact = float(exact.pvalue)
        chi2 = float((b_correct_a_wrong - a_correct_b_wrong) ** 2 / n_discordant)
        return {
            "chi2": round(chi2, 4),
            "p": round(p_exact, 6),
            "b_gains": b_correct_a_wrong,
            "b_losses": a_correct_b_wrong,
            "significant": bool(p_exact < 0.05),
            "method": "exact_binomial",
        }
    else:
        # McNemar with continuity correction
        chi2 = (abs(b_correct_a_wrong - a_correct_b_wrong) - 1) ** 2 / n_discordant
        p = float(1 - stats.chi2.cdf(chi2, 1))
        return {
            "chi2": round(float(chi2), 4),
            "p": round(p, 6),
            "b_gains": b_correct_a_wrong,
            "b_losses": a_correct_b_wrong,
            "significant": bool(p < 0.05),
            "method": "mcnemar_cc",
        }


# ---------------------------------------------------------------------------
# Trend analysis (Page's L test for ordered alternatives)
# ---------------------------------------------------------------------------

def page_trend_test(score_arrays: list[np.ndarray]) -> dict:
    """
    Page's L test for monotonically increasing trend across ordered conditions.
    Uses item-level accuracy ranks across conditions.
    """
    k = len(score_arrays)
    n = len(score_arrays[0])
    X = np.column_stack(score_arrays)  # n x k

    # Rank within each item (row), averaging ties
    from scipy.stats import rankdata
    ranks = np.apply_along_axis(rankdata, 1, X)  # n x k

    # Page's L = sum over j of j * R_j where R_j is the column sum of ranks
    # j = 1, 2, ..., k (the predicted order)
    col_rank_sums = ranks.sum(axis=0)  # length k
    predicted_order = np.arange(1, k + 1)
    L = float((predicted_order * col_rank_sums).sum())

    # For large n, L is approximately normal
    # E(L) = n * k * (k+1)^2 / 4
    # Var(L) = n * k^2 * (k+1) * (k^2 - 1) / 144
    E_L = n * k * (k + 1) ** 2 / 4
    Var_L = n * k ** 2 * (k + 1) * (k ** 2 - 1) / 144

    if Var_L == 0:
        return {"L": L, "z": 0.0, "p": 1.0, "significant": False}

    z = (L - E_L) / np.sqrt(Var_L)
    p = float(1 - stats.norm.cdf(z))  # one-tailed (testing increasing trend)

    return {
        "L": round(L, 2),
        "z": round(float(z), 4),
        "p": round(p, 6),
        "significant": bool(p < 0.05),
        "direction": "increasing" if z > 0 else "decreasing",
    }


# ---------------------------------------------------------------------------
# Bonferroni correction
# ---------------------------------------------------------------------------

def bonferroni_correct(p_values, n_tests=None):
    """Apply Bonferroni correction to a list of p-values."""
    if n_tests is None:
        n_tests = len(p_values)
    return [
        {
            "p_original": round(p, 6),
            "p_corrected": round(min(p * n_tests, 1.0), 6),
            "significant_corrected": bool(min(p * n_tests, 1.0) < 0.05),
        }
        for p in p_values
    ]


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def run_analysis(results: dict) -> dict:
    """Run the full statistical analysis as described in thesis section 5.6."""

    report = {
        "aggregate": {},
        "per_culture": {},
        "summary": {},
    }

    # ==================================================================
    # AGGREGATE ANALYSIS (all cultures pooled)
    # ==================================================================
    print("\n" + "=" * 70)
    print("AGGREGATE ANALYSIS (all cultures pooled)")
    print("=" * 70)

    # Build per-item score arrays aligned across conditions
    # Items are matched by culture + index
    all_scores = {c: [] for c in CONDITIONS}
    for culture in CULTURES_ORDER:
        if culture not in results:
            continue
        for cond in CONDITIONS:
            items = results.get(culture, {}).get(cond, [])
            all_scores[cond].extend(score_items(items))

    score_arrays = [np.array(all_scores[c]) for c in CONDITIONS]
    n_items = len(score_arrays[0])

    # Accuracies
    accs = {CONDITION_LABELS[c]: round(float(score_arrays[i].mean()), 4)
            for i, c in enumerate(CONDITIONS)}
    print(f"\n  Accuracies: {accs}")

    # --- Normality check ---
    normality = test_normality(score_arrays)
    print(f"\n  Normality (Shapiro-Wilk): W={normality['shapiro_stat']}, "
          f"p={normality['shapiro_p']}, normal={'yes' if normality['normal'] else 'no'}")

    # --- Omnibus test: Cochran's Q (appropriate for binary repeated measures) ---
    omnibus = cochrans_q(score_arrays)
    print(f"\n  Omnibus test (Cochran's Q): Q={omnibus['Q']}, df={omnibus['df']}, "
          f"p={omnibus['p']}, significant={'yes' if omnibus['significant'] else 'no'}")

    # --- Planned contrasts (McNemar's test between adjacent conditions) ---
    print(f"\n  Planned contrasts (McNemar's test):")
    contrasts = []
    contrast_labels = []
    for i, (c1, c2) in enumerate([(1, 2), (2, 3), (3, 4)]):
        label = f"{CONDITION_LABELS[c1]} -> {CONDITION_LABELS[c2]}"
        contrast_labels.append(label)
        mc = mcnemar_test(score_arrays[c1 - 1], score_arrays[c2 - 1])
        acc1 = float(score_arrays[c1 - 1].mean())
        acc2 = float(score_arrays[c2 - 1].mean())
        h = cohens_h(acc1, acc2)
        ci = bootstrap_ci_diff(score_arrays[c1 - 1], score_arrays[c2 - 1])
        mc["label"] = label
        mc["acc_from"] = round(acc1, 4)
        mc["acc_to"] = round(acc2, 4)
        mc["delta"] = round(acc2 - acc1, 4)
        mc["cohens_h"] = round(h, 4)
        mc["ci_95"] = ci
        contrasts.append(mc)
        print(f"    {label}: d={mc['delta']:+.1%}, X2={mc['chi2']}, p={mc['p']}, "
              f"h={mc['cohens_h']}, CI=[{ci['ci_low']:+.4f}, {ci['ci_high']:+.4f}], "
              f"sig={'yes' if mc['significant'] else 'no'}")

    # Bonferroni correction for 3 contrasts
    p_vals = [c["p"] for c in contrasts]
    bonf = bonferroni_correct(p_vals, n_tests=3)
    for i, b in enumerate(bonf):
        contrasts[i]["bonferroni"] = b
    print(f"\n  Bonferroni-corrected p-values: "
          f"{[b['p_corrected'] for b in bonf]}")

    # --- Trend analysis (Page's L) ---
    trend = page_trend_test(score_arrays)
    print(f"\n  Trend analysis (Page's L): L={trend['L']}, z={trend['z']}, "
          f"p={trend['p']}, direction={trend['direction']}, "
          f"significant={'yes' if trend['significant'] else 'no'}")

    report["aggregate"] = {
        "n_items": n_items,
        "accuracies": accs,
        "normality": normality,
        "omnibus": omnibus,
        "contrasts": contrasts,
        "trend": trend,
    }

    # ==================================================================
    # PER-CULTURE ANALYSES
    # ==================================================================
    print(f"\n{'=' * 70}")
    print("PER-CULTURE ANALYSES")
    print("=" * 70)

    for culture in CULTURES_ORDER:
        if culture not in results:
            continue

        country = CULTURE_LABELS[culture]
        print(f"\n  --- {country} ---")

        c_scores = []
        for cond in CONDITIONS:
            items = results.get(culture, {}).get(cond, [])
            c_scores.append(score_items(items))

        c_accs = {CONDITION_LABELS[c]: round(float(c_scores[i].mean()), 4)
                  for i, c in enumerate(CONDITIONS)}
        print(f"    Accuracies: {c_accs}")

        # Omnibus
        c_omnibus = cochrans_q(c_scores)
        print(f"    Cochran's Q: Q={c_omnibus['Q']}, p={c_omnibus['p']}, "
              f"sig={'yes' if c_omnibus['significant'] else 'no'}")

        # Contrasts
        c_contrasts = []
        for c1, c2 in [(1, 2), (2, 3), (3, 4)]:
            label = f"{CONDITION_LABELS[c1]} -> {CONDITION_LABELS[c2]}"
            mc = mcnemar_test(c_scores[c1 - 1], c_scores[c2 - 1])
            acc1 = float(c_scores[c1 - 1].mean())
            acc2 = float(c_scores[c2 - 1].mean())
            h = cohens_h(acc1, acc2)
            ci = bootstrap_ci_diff(c_scores[c1 - 1], c_scores[c2 - 1])
            mc["label"] = label
            mc["acc_from"] = round(acc1, 4)
            mc["acc_to"] = round(acc2, 4)
            mc["delta"] = round(acc2 - acc1, 4)
            mc["cohens_h"] = round(h, 4)
            mc["ci_95"] = ci
            c_contrasts.append(mc)
            print(f"    {label}: d={mc['delta']:+.1%}, p={mc['p']}, "
                  f"h={mc['cohens_h']}, sig={'yes' if mc['significant'] else 'no'}")

        # Bonferroni for this culture's 3 contrasts
        c_pvals = [c["p"] for c in c_contrasts]
        c_bonf = bonferroni_correct(c_pvals, n_tests=3)
        for i, b in enumerate(c_bonf):
            c_contrasts[i]["bonferroni"] = b

        # Trend
        c_trend = page_trend_test(c_scores)
        print(f"    Trend: z={c_trend['z']}, p={c_trend['p']}, "
              f"direction={c_trend['direction']}, "
              f"sig={'yes' if c_trend['significant'] else 'no'}")

        report["per_culture"][country] = {
            "n_items": len(c_scores[0]),
            "accuracies": c_accs,
            "omnibus": c_omnibus,
            "contrasts": c_contrasts,
            "trend": c_trend,
        }

    # ==================================================================
    # SUMMARY
    # ==================================================================
    print(f"\n{'=' * 70}")
    print("SUMMARY")
    print("=" * 70)

    agg = report["aggregate"]
    print(f"\n  Omnibus effect: {'SIGNIFICANT' if agg['omnibus']['significant'] else 'NOT SIGNIFICANT'} "
          f"(Q={agg['omnibus']['Q']}, p={agg['omnibus']['p']})")
    print(f"  Monotonic trend: {'SIGNIFICANT' if agg['trend']['significant'] else 'NOT SIGNIFICANT'} "
          f"(z={agg['trend']['z']}, p={agg['trend']['p']})")

    print(f"\n  Contrast summary (Bonferroni-corrected):")
    for c in agg["contrasts"]:
        b = c["bonferroni"]
        sig = "***" if b["p_corrected"] < 0.001 else "**" if b["p_corrected"] < 0.01 else "*" if b["p_corrected"] < 0.05 else "ns"
        print(f"    {c['label']}: d={c['delta']:+.1%}, p_corr={b['p_corrected']}, "
              f"h={c['cohens_h']}, [{c['ci_95']['ci_low']:+.4f}, {c['ci_95']['ci_high']:+.4f}] {sig}")

    print(f"\n  Cultures with significant monotonic trend:")
    for country, data in report["per_culture"].items():
        if data["trend"]["significant"]:
            print(f"    + {country} (z={data['trend']['z']}, p={data['trend']['p']})")
        else:
            print(f"    - {country} (z={data['trend']['z']}, p={data['trend']['p']})")

    report["summary"] = {
        "omnibus_significant": agg["omnibus"]["significant"],
        "trend_significant": agg["trend"]["significant"],
        "contrasts_significant": {
            c["label"]: c["bonferroni"]["significant_corrected"]
            for c in agg["contrasts"]
        },
        "cultures_with_significant_trend": [
            country for country, data in report["per_culture"].items()
            if data["trend"]["significant"]
        ],
    }

    return report


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    from __about__ import BANNER
    print(BANNER)

    parser = argparse.ArgumentParser(
        description="Emometria — inferential statistical analysis"
    )
    parser.add_argument("--results-dir", required=True, help="Directory with result JSON files")
    parser.add_argument("--output", default=None, help="Save full report as JSON")

    args = parser.parse_args()
    results_dir = Path(args.results_dir)

    print("Loading results...")
    results = load_results(results_dir)

    cultures_found = [c for c in CULTURES_ORDER if c in results]
    print(f"  Cultures: {', '.join(CULTURE_LABELS[c] for c in cultures_found)}")

    complete = validate_complete(results)
    if not complete:
        print("\n  WARNING: Incomplete data. Statistical tests will use available items only.")
        print("    Results should be interpreted with caution.\n")

    report = run_analysis(results)

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
        print(f"\nFull statistical report saved to {out_path}")


if __name__ == "__main__":
    main()