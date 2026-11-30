"""
Emometria, Study 2 sensitivity analysis before the run (protocol 1.1 Section 4.5).

What the design can and cannot resolve: the smallest paired accuracy difference
detectable with 80 percent power at the family-adjusted two-sided alpha
(0.05 / 4 = 0.0125) for 400 rows per cell, and for the pooled five-context case
(2,000 rows per model), using Study 1 as assumptions only.

Assumptions (all stated in the output):
  1. Normal approximation: MDE = (z(1 - alpha/2) + z(0.80)) x SE.
  2. For a paired difference near zero, SE = sqrt(d / n), d = share of items whose
     correctness differs between the two conditions (discordance).
  3. Scenarios d = 0.10, 0.20, 0.30; Study 1's observed discordance and its cluster-bootstrap
     standard errors for analogous paired contrasts are shown beside them.
  4. Clustering: within one context a question string is close to one row, so the per-cell
     design effect is about 1; for pooled contexts the design effect is taken from Study 1
     (ratio of the pooled cluster-bootstrap SE to sqrt(d / n)).

    python study2_sensitivity.py
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

import study2_analysis as sa

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT / "tools"))
import study1_reference as ref  # noqa: E402

FAMILY = 4
ALPHA = 0.05
POWER = 0.80
N_CELL = 400
CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
SCENARIOS = (0.10, 0.20, 0.30)
# Study 1 contrasts used as analogues: (label, from condition, to condition, Study 2 analogue)
ANALOGUES = (("C3 - C2", 2, 3, "s2xl - s2b (content and cues over the matched base)"),
             ("C2 - C1", 1, 2, "s2b - s2a (country identification over the anchor)"),
             ("C4 - C3", 3, 4, "a small change at full length, such as s2xl - s2x"))


def multiplier(alpha: float, power: float = POWER) -> float:
    return norm.ppf(1 - alpha / 2) + norm.ppf(power)


def mde(se: float, alpha: float) -> float:
    return multiplier(alpha) * se


def study1_inputs(results_dir: Path) -> list:
    rows = []
    for folder in sa.STUDY1_FOLDERS:
        for label, ka, kb, analogue in ANALOGUES:
            for culture in sa.STUDY1_CULTURES:
                a, b, q = sa._study1_pairs(results_dir, (folder,), (culture,), ka, kb)
                r = ref.paired_difference(a, b, q)
                d = float(np.mean(np.asarray(a) != np.asarray(b)))
                rows.append({"model": folder, "contrast": label, "context": culture, "n": r["n_rows"],
                             "estimate": r["estimate"], "bootstrap_se": r["se"], "discordance": d,
                             "analytic_se": math.sqrt(d / r["n_rows"])})
            a, b, q = sa._study1_pairs(results_dir, (folder,), CUE_CONTEXTS, ka, kb)
            r = ref.paired_difference(a, b, q)
            d = float(np.mean(np.asarray(a) != np.asarray(b)))
            rows.append({"model": folder, "contrast": label, "context": "pooled five cue contexts",
                         "n": r["n_rows"], "estimate": r["estimate"], "bootstrap_se": r["se"], "discordance": d,
                         "analytic_se": math.sqrt(d / r["n_rows"])})
    return rows


def build(results_dir: Path, out_dir: Path) -> dict:
    s1 = study1_inputs(results_dir)
    alpha_f = ALPHA / FAMILY
    per_cell = [r for r in s1 if r["context"] != "pooled five cue contexts"]
    pooled = [r for r in s1 if r["context"] == "pooled five cue contexts"]
    deff = float(np.median([r["bootstrap_se"] / r["analytic_se"] for r in pooled if r["analytic_se"] > 0]))
    deff_cell = float(np.median([r["bootstrap_se"] / r["analytic_se"] for r in per_cell if r["analytic_se"] > 0]))
    scen = []
    for d in SCENARIOS:
        se_cell = math.sqrt(d / N_CELL)
        se_pool = math.sqrt(d / (N_CELL * len(CUE_CONTEXTS))) * deff
        scen.append({"discordance": d, "se_cell": se_cell, "mde_cell_family": mde(se_cell, alpha_f),
                     "mde_cell_unadjusted": mde(se_cell, ALPHA), "se_pooled": se_pool,
                     "mde_pooled_family": mde(se_pool, alpha_f)})
    emp = []
    for label, _, _, analogue in ANALOGUES:
        rs = [r for r in per_cell if r["contrast"] == label]
        ps = [r for r in pooled if r["contrast"] == label]
        emp.append({"contrast": label, "analogue": analogue,
                    "discordance_median": float(np.median([r["discordance"] for r in rs])),
                    "discordance_range": (min(r["discordance"] for r in rs), max(r["discordance"] for r in rs)),
                    "se_median": float(np.median([r["bootstrap_se"] for r in rs])),
                    "se_range": (min(r["bootstrap_se"] for r in rs), max(r["bootstrap_se"] for r in rs)),
                    "mde_cell_family_median": mde(float(np.median([r["bootstrap_se"] for r in rs])), alpha_f),
                    "pooled_se_median": float(np.median([r["bootstrap_se"] for r in ps])),
                    "mde_pooled_family_median": mde(float(np.median([r["bootstrap_se"] for r in ps])), alpha_f)})
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "sensitivity_study1_inputs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(s1[0]))
        w.writeheader()
        for r in s1:
            w.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in r.items()})
    p = lambda x: f"{100 * x:.1f}"
    lines = ["# Study 2 sensitivity analysis (before the run)", "",
             "What the design can and cannot resolve, from Study 1 used as assumptions only (protocol 1.1 "
             "Section 4.5). Values in percentage points of accuracy.", "",
             "## Assumptions", "",
             f"1. Two-sided test of a paired accuracy difference at the family-adjusted alpha {ALPHA} / {FAMILY} = "
             f"{alpha_f:.4f}, power {POWER:.0%}; normal approximation, MDE = (z(1 - alpha/2) + z(0.80)) x SE = "
             f"{multiplier(alpha_f):.3f} x SE (at alpha 0.05 the multiplier is {multiplier(ALPHA):.3f}).",
             "2. For a difference near zero the SE of a paired difference is sqrt(d / n), d = discordance "
             "(share of items whose correctness differs between the two conditions).",
             f"3. 400 rows per cell (one model, one context, one contrast). Pooled case: five cue contexts, "
             f"2,000 rows per model, SE inflated by the Study 1 design effect for pooled contexts "
             f"({deff:.3f}, median ratio of cluster-bootstrap SE to sqrt(d / n); per cell the ratio is "
             f"{deff_cell:.3f}).",
             "4. Study 1 conditions are analogues, not the Study 2 conditions: discordance in Study 2 may be "
             "higher or lower. s2x - s2m (matched against mismatched content) has no Study 1 analogue; the "
             "scenario rows apply to it. The pooled case is exploratory in the analysis plan; it is shown for "
             "scale only.",
             "", "## Scenarios", "",
             "| discordance d | SE per cell | MDE per cell, family alpha | MDE per cell, alpha 0.05 | SE pooled | MDE pooled, family alpha |",
             "|---|---|---|---|---|---|"]
    for s in scen:
        lines.append(f"| {s['discordance']:.2f} | {p(s['se_cell'])} | {p(s['mde_cell_family'])} | "
                     f"{p(s['mde_cell_unadjusted'])} | {p(s['se_pooled'])} | {p(s['mde_pooled_family'])} |")
    lines += ["", "## Study 1 analogues (cluster bootstrap, 10,000 resamples, seed 42)", "",
              "| Study 1 contrast | Study 2 analogue | discordance, median (range) | bootstrap SE per cell, median (range) | MDE per cell, family alpha | MDE pooled, family alpha |",
              "|---|---|---|---|---|---|"]
    for e in emp:
        lines.append(f"| {e['contrast']} | {e['analogue']} | {e['discordance_median']:.3f} "
                     f"({e['discordance_range'][0]:.3f} to {e['discordance_range'][1]:.3f}) | "
                     f"{p(e['se_median'])} ({p(e['se_range'][0])} to {p(e['se_range'][1])}) | "
                     f"{p(e['mde_cell_family_median'])} | {p(e['mde_pooled_family_median'])} |")
    lines += ["", "## Reading", "",
              f"Per cell, with discordance between {SCENARIOS[0]:.2f} and {SCENARIOS[-1]:.2f}, the design detects "
              f"paired differences of about {p(scen[0]['mde_cell_family'])} to {p(scen[-1]['mde_cell_family'])} "
              "points with 80 percent power at the family-adjusted alpha. Smaller differences can occur and remain "
              "unresolved; an interval that spans zero is then reported as such and is not evidence of no effect.",
              "", "Per-model, per-context inputs: `analysis_study2/sensitivity_study1_inputs.csv`."]
    (out_dir / "SENSITIVITY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"scenarios": scen, "empirical": emp, "design_effect_pooled": deff}


def main() -> int:
    res = build(REPO_ROOT / "results", REPO_ROOT / "analysis_study2")
    for s in res["scenarios"]:
        print(f"d={s['discordance']:.2f}: MDE per cell {100 * s['mde_cell_family']:.1f} pp, pooled "
              f"{100 * s['mde_pooled_family']:.1f} pp")
    return 0


if __name__ == "__main__":
    sys.exit(main())
