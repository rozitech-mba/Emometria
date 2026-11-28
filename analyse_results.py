"""
Emometria — Results Analyser
============================

Reads result JSON files produced by run_experiment.py and generates
summary statistics, per-culture breakdowns, and condition comparisons.

Usage:
  python analyse_results.py --results-dir ./results
  python analyse_results.py --results-dir ./results --output report.json
"""

import argparse
import json
from pathlib import Path
from run_experiment import read_json
from collections import defaultdict

CULTURES = {
    "amharic":  "Ethiopia",
    "arabic":   "UAE",
    "english":  "USA",
    "german":   "Germany",
    "hindi":    "India",
    "spanish":  "Mexico",
}

CONDITION_LABELS = {
    1: "No context",
    2: "Country label",
    3: "Rich prompt (uncited)",
    4: "Rich prompt (cited)",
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


EXPECTED_ITEMS_PER_CULTURE = 400


def load_results(results_dir: Path) -> dict:
    """Load all result files into a nested dict: results[culture][condition] = [items]"""
    results = defaultdict(dict)
    warnings = []

    for culture_key in CULTURES:
        for condition in range(1, 5):
            filepath = results_dir / f"{culture_key}_condition{condition}.json"
            if not filepath.exists():
                warnings.append(f"MISSING: {filepath.name}")
                continue

            data = read_json(filepath)

            if len(data) == 0:
                warnings.append(f"EMPTY: {filepath.name} (0 items)")
                continue

            if len(data) < EXPECTED_ITEMS_PER_CULTURE:
                warnings.append(
                    f"INCOMPLETE: {filepath.name} ({len(data)}/{EXPECTED_ITEMS_PER_CULTURE} items)"
                )

            # Check for invalid predictions
            invalid = sum(1 for r in data if not r.get("valid", False))
            if invalid > 0:
                warnings.append(
                    f"INVALID PREDICTIONS: {filepath.name} has {invalid}/{len(data)} "
                    f"predictions outside the valid emotion set"
                )

            results[culture_key][condition] = data

    if warnings:
        print("\n  DATA WARNINGS:")
        for w in warnings:
            print(f"    WARNING:{w}")
        print()

    return dict(results)


def check_completeness(results: dict) -> dict:
    """Return a completeness report: which cultures x conditions are present and full."""
    report = {}
    for culture_key in CULTURES:
        culture_report = {}
        for condition in range(1, 5):
            items = results.get(culture_key, {}).get(condition, [])
            n = len(items)
            if n == 0:
                status = "missing"
            elif n < EXPECTED_ITEMS_PER_CULTURE:
                status = f"partial ({n}/{EXPECTED_ITEMS_PER_CULTURE})"
            else:
                status = "complete"
            culture_report[condition] = {"n": n, "status": status}
        report[culture_key] = culture_report
    return report


def accuracy(items: list) -> float:
    if not items:
        return 0.0
    return sum(1 for r in items if r["correct"]) / len(items)


def validity_rate(items: list) -> float:
    if not items:
        return 0.0
    return sum(1 for r in items if r["valid"]) / len(items)


def macro_f1(items: list) -> float:
    """Compute macro-averaged F1 across all emotion classes."""
    if not items:
        return 0.0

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

    f1_scores = []
    for emotion in EMOTIONS:
        precision = tp[emotion] / (tp[emotion] + fp[emotion]) if (tp[emotion] + fp[emotion]) > 0 else 0
        recall = tp[emotion] / (tp[emotion] + fn[emotion]) if (tp[emotion] + fn[emotion]) > 0 else 0
        if precision + recall > 0:
            f1_scores.append(2 * precision * recall / (precision + recall))
        else:
            f1_scores.append(0.0)

    return sum(f1_scores) / len(f1_scores) if f1_scores else 0.0


def sentiment_accuracy(items: list) -> float:
    """Derive sentiment from predicted emotion and compare to gold sentiment."""
    if not items:
        return 0.0
    correct = 0
    for r in items:
        pred_sentiment = SENTIMENT_MAP.get(r["predicted_emotion"])
        if pred_sentiment == r["gold_sentiment"]:
            correct += 1
    return correct / len(items)


def confusion_matrix(items: list) -> dict:
    """Build emotion confusion matrix."""
    matrix = defaultdict(lambda: defaultdict(int))
    for r in items:
        gold = r["gold_emotion"]
        pred = r["predicted_emotion"]
        if pred in EMOTIONS:
            matrix[gold][pred] += 1
        else:
            matrix[gold]["INVALID"] += 1
    return {g: dict(preds) for g, preds in matrix.items()}


def per_emotion_accuracy(items: list) -> dict:
    """Accuracy broken down by gold emotion label."""
    counts = defaultdict(lambda: {"correct": 0, "total": 0})
    for r in items:
        gold = r["gold_emotion"]
        counts[gold]["total"] += 1
        if r["correct"]:
            counts[gold]["correct"] += 1
    return {
        emotion: {
            "accuracy": c["correct"] / c["total"] if c["total"] > 0 else 0,
            "correct": c["correct"],
            "total": c["total"],
        }
        for emotion, c in counts.items()
    }


def error_severity(items: list) -> dict:
    """Categorise errors as mild (same sentiment) or severe (different sentiment)."""
    mild = 0
    severe = 0
    total_errors = 0
    for r in items:
        if r["correct"] or r["predicted_emotion"] not in EMOTIONS:
            continue
        total_errors += 1
        gold_sent = SENTIMENT_MAP.get(r["gold_emotion"])
        pred_sent = SENTIMENT_MAP.get(r["predicted_emotion"])
        if gold_sent == pred_sent:
            mild += 1
        else:
            severe += 1
    return {"mild": mild, "severe": severe, "total_errors": total_errors}


def token_usage(items: list) -> dict:
    """Aggregate token usage."""
    totals = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
    for r in items:
        u = r.get("usage", {})
        totals["input"] += u.get("input_tokens", 0)
        totals["output"] += u.get("output_tokens", 0)
        totals["cache_write"] += u.get("cache_creation_input_tokens", 0)
        totals["cache_read"] += u.get("cache_read_input_tokens", 0)
    return totals


def analyse(results: dict) -> dict:
    """Run full analysis and return structured report."""
    report = {
        "summary": {},
        "per_culture": {},
        "per_condition": {},
        "marginal_gains": {},
        "confusion_matrices": {},
    }

    # --- Per-condition aggregate across all cultures ---
    for condition in range(1, 5):
        all_items = []
        for culture_key in CULTURES:
            if culture_key in results and condition in results[culture_key]:
                all_items.extend(results[culture_key][condition])

        if not all_items:
            continue

        report["per_condition"][CONDITION_LABELS[condition]] = {
            "accuracy": round(accuracy(all_items), 4),
            "macro_f1": round(macro_f1(all_items), 4),
            "sentiment_accuracy": round(sentiment_accuracy(all_items), 4),
            "validity_rate": round(validity_rate(all_items), 4),
            "n_items": len(all_items),
            "per_emotion": per_emotion_accuracy(all_items),
            "error_severity": error_severity(all_items),
            "tokens": token_usage(all_items),
        }

    # --- Per-culture, per-condition ---
    for culture_key, country in CULTURES.items():
        if culture_key not in results:
            continue

        culture_report = {}
        for condition in range(1, 5):
            if condition not in results[culture_key]:
                continue

            items = results[culture_key][condition]
            culture_report[CONDITION_LABELS[condition]] = {
                "accuracy": round(accuracy(items), 4),
                "macro_f1": round(macro_f1(items), 4),
                "sentiment_accuracy": round(sentiment_accuracy(items), 4),
                "validity_rate": round(validity_rate(items), 4),
                "n_items": len(items),
                "per_emotion": per_emotion_accuracy(items),
                "error_severity": error_severity(items),
            }

        report["per_culture"][country] = culture_report

    # --- Marginal gains between adjacent conditions ---
    for culture_key, country in CULTURES.items():
        if culture_key not in results:
            continue

        gains = {}
        for c1, c2 in [(1, 2), (2, 3), (3, 4)]:
            if c1 in results[culture_key] and c2 in results[culture_key]:
                acc1 = accuracy(results[culture_key][c1])
                acc2 = accuracy(results[culture_key][c2])
                gains[f"{CONDITION_LABELS[c1]} -> {CONDITION_LABELS[c2]}"] = {
                    "from": round(acc1, 4),
                    "to": round(acc2, 4),
                    "delta": round(acc2 - acc1, 4),
                    "delta_pct": f"{(acc2 - acc1) * 100:+.1f}pp",
                }

        report["marginal_gains"][country] = gains

    # --- Confusion matrices for each condition (aggregated) ---
    for condition in range(1, 5):
        all_items = []
        for culture_key in CULTURES:
            if culture_key in results and condition in results[culture_key]:
                all_items.extend(results[culture_key][condition])
        if all_items:
            report["confusion_matrices"][CONDITION_LABELS[condition]] = confusion_matrix(all_items)

    # --- Overall summary ---
    condition_accs = {}
    for condition in range(1, 5):
        all_items = []
        for culture_key in CULTURES:
            if culture_key in results and condition in results[culture_key]:
                all_items.extend(results[culture_key][condition])
        if all_items:
            condition_accs[CONDITION_LABELS[condition]] = round(accuracy(all_items), 4)

    report["summary"] = {
        "condition_accuracies": condition_accs,
        "cultures_loaded": [CULTURES[k] for k in results.keys()],
        "conditions_loaded": sorted(set(
            c for culture_data in results.values() for c in culture_data.keys()
        )),
    }

    return report


def print_report(report: dict):
    """Print a human-readable summary to stdout."""
    print("\n" + "=" * 70)
    print("EXPERIMENT RESULTS SUMMARY")
    print("=" * 70)

    # Overall accuracies and F1
    print("\nOverall accuracy and macro-F1 by condition:")
    print("-" * 60)
    for label, cdata in report["per_condition"].items():
        acc = cdata["accuracy"]
        f1 = cdata["macro_f1"]
        bar = "#" * int(acc * 40)
        print(f"  {label:<28} acc={acc:.1%}  F1={f1:.3f}  {bar}")

    # Marginal gains
    print("\nMarginal gains by culture:")
    print("-" * 70)
    header = f"  {'Culture':<14}"
    steps = ["No context -> Country label",
             "Country label -> Rich prompt (uncited)",
             "Rich prompt (uncited) -> Rich prompt (cited)"]
    short = ["-> Country", "-> Rich", "-> Cited"]
    print(f"  {'Culture':<14} {'-> Country':>10} {'-> Rich':>10} {'-> Cited':>10}")
    print(f"  {'-'*14} {'-'*10} {'-'*10} {'-'*10}")

    for country, gains in report["marginal_gains"].items():
        vals = []
        for step in steps:
            if step in gains:
                vals.append(gains[step]["delta_pct"])
            else:
                vals.append("n/a")
        print(f"  {country:<14} {vals[0]:>10} {vals[1]:>10} {vals[2]:>10}")

    # Per-culture accuracy table
    print("\nAccuracy by culture x condition:")
    col_w = 22
    print("-" * (16 + col_w * 4))
    cond_labels = list(CONDITION_LABELS.values())
    header = f"  {'Culture':<14}" + "".join(f" {l:>{col_w}}" for l in cond_labels)
    print(header)
    print(f"  {'-'*14}" + (" " + "-"*col_w) * 4)

    for country, culture_data in report["per_culture"].items():
        row = f"  {country:<14}"
        for label in cond_labels:
            if label in culture_data:
                row += f" {culture_data[label]['accuracy']:>{col_w}.1%}"
            else:
                row += f" {'n/a':>{col_w}}"
        print(row)

    # Error severity
    print("\nError severity by condition (mild = same sentiment, severe = crossed sentiment):")
    print("-" * 70)
    for label, cdata in report["per_condition"].items():
        es = cdata["error_severity"]
        total = es["total_errors"]
        if total > 0:
            print(f"  {label:<28} mild={es['mild']} ({es['mild']/total:.0%})  "
                  f"severe={es['severe']} ({es['severe']/total:.0%})  total_errors={total}")


def main():
    from __about__ import BANNER
    print(BANNER)

    parser = argparse.ArgumentParser(description="Emometria — analyse experiment results")
    parser.add_argument("--results-dir", required=True, help="Directory containing result JSON files")
    parser.add_argument("--output", default=None, help="Save full report as JSON")

    args = parser.parse_args()
    results_dir = Path(args.results_dir)

    print("Loading results...")
    results = load_results(results_dir)

    cultures_found = list(results.keys())
    conditions_found = set()
    for culture_data in results.values():
        conditions_found.update(culture_data.keys())

    print(f"  Cultures: {', '.join(CULTURES[k] for k in cultures_found)}")
    print(f"  Conditions: {sorted(conditions_found)}")

    report = analyse(results)

    # Print completeness grid
    completeness = check_completeness(results)
    print("\nData completeness:")
    print("-" * 70)
    header = f"  {'Culture':<14}"
    for c in range(1, 5):
        header += f" {'C' + str(c):>12}"
    print(header)
    all_complete = True
    for culture_key in CULTURES:
        row = f"  {CULTURES[culture_key]:<14}"
        for c in range(1, 5):
            info = completeness[culture_key][c]
            if info["status"] == "complete":
                row += f" {'+ 400':>12}"
            elif info["status"] == "missing":
                row += f" {'x missing':>12}"
                all_complete = False
            else:
                row += f" {info['status']:>12}"
                all_complete = False
        print(row)

    if not all_complete:
        print("\n  WARNING: Results are incomplete. Figures and statistics below")
        print("    reflect only available data and may not be directly comparable.")
        print("    Missing conditions will show 0% accuracy in comparisons.")

    print_report(report)

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
        print(f"\nFull report saved to {out_path}")


if __name__ == "__main__":
    main()