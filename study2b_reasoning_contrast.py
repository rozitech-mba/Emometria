"""
Emometria, Study 2b reasoning contrast (docs/STUDY2B_PROTOCOL.md version 1.1, Section 3.3).

Registered, secondary; intervals, no p-values. Per model and per cue context, replicate 1:

  1. for each of the four primary contrasts, its value in arm High minus its value in arm Low
     (accuracy, balanced accuracy, macro-F1, neutral share);
  2. for each condition present in both arms, the metric in arm High minus the metric in arm Low.

Intervals: percentile cluster bootstrap, 10,000 resamples, seed 42, through tools/study1_reference.py
(cluster_index, cluster_sums, bootstrap_weights), with every cell of a scenario cluster kept together
across conditions and arms (one row per item carries all the cells of the estimand). Next to every row:
the mean reasoning tokens billed per call in each arm and the replicate agreement within each arm (not
available for an arm High limited to replicate 1). A model whose arm High bills no more reasoning tokens
per call than its arm Low is marked uninformative about reasoning. Reasoning uptake (protocol 1.2): next to
every row, the share of calls that billed at least one reasoning token in each arm, over the replicate 1
calls of the cells the estimand uses; a row whose arm High share is below one half is marked "low reasoning
uptake" (exactly one half is not marked; the row is kept).

The study2_analysis functions used here (align, features, metric_arrays, stability, the loaders' record
checks) are imported unchanged. Refuses S2B-PILOT, every study other than S2B-2026, and every path of a
Study 2 study.

    python study2b_reasoning_contrast.py                  # writes analysis_study2/S2B-2026/reasoning_contrast*
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

import numpy as np

import study2_analysis as sa
import study2_config as s2cfg
import study2b_guard as s2b
from run_experiment import model_subdir

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT / "tools"))
import study1_reference as ref  # noqa: E402

METRICS = sa.METRICS
PRIMARY = sa.PRIMARY
CUE_CONTEXTS = sa.CUE_CONTEXTS
CODES = sa.CODES
FACTORIAL = sa.FACTORIAL


def check_request(study_id: str, paths) -> None:
    if study_id == s2cfg.STUDY2B_PILOT_ID:
        raise sa.AnalysisRefused("Refused: the pilot (S2B-PILOT) is ineligible for analysis (protocol Section 3.4).")
    if study_id != s2cfg.STUDY2B_RESEARCH_ID:
        raise sa.AnalysisRefused(f"Refused: the reasoning contrast is computed for {s2cfg.STUDY2B_RESEARCH_ID} only.")
    try:
        s2b.refuse_study2_paths(study_id, paths)
    except s2b.Study2PathRefused as e:
        raise sa.AnalysisRefused(str(e)) from e


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def load_arms(runs_root: Path, study_id: str) -> dict:
    """{model: {arm: {"run_id", "size", "manifest", "cells": {rep: {culture: {code: {index: rec}}}}}}}"""
    base = Path(runs_root) / study_id
    out = {}
    for mpath in sorted(base.glob("*/run_manifest.json")):
        m = json.loads(mpath.read_text(encoding="utf-8"))
        if m.get("study_id") != study_id or m.get("dry_run"):
            raise sa.AnalysisRefused(f"Refused: {mpath} is not a live {study_id} run.")
        arm, model = m.get("arm"), m.get("model_id")
        if arm not in s2cfg.STUDY2B_ARMS:
            raise sa.AnalysisRefused(f"Refused: {mpath} records no reasoning arm (not a protocol 1.1 run).")
        if arm in out.get(model, {}):
            raise sa.AnalysisRefused(f"Refused: two runs of {model} arm {arm} ({out[model][arm]['run_id']} and "
                                     f"{mpath.parent.name}); one run id per model and arm.")
        cells = {}
        for f in sorted((mpath.parent / model_subdir(model)).glob("*_rep*.json")):
            records = json.loads(f.read_text(encoding="utf-8"))
            sa.check_records(records, f, study_id)
            culture, code, rep = f.stem.rsplit("_", 2)
            cells.setdefault(int(rep[3:]), {}).setdefault(culture, {})[code] = {r["index"]: r for r in records}
        out.setdefault(model, {})[arm] = {"run_id": mpath.parent.name, "size": m.get("arm_high_size"),
                                          "manifest": m, "cells": cells}
    if not out:
        raise sa.AnalysisRefused(f"No Study 2b runs found under {base}.")
    return out


# ---------------------------------------------------------------------------
# Estimators
# ---------------------------------------------------------------------------

def _diff_rows(cells: list, stat_pairs, items, n_boot, seed) -> dict:
    """Bootstrap the metric differences defined by stat_pairs over items recorded in every cell.

    cells: list of {index: record}; stat_pairs: list of (sign, cell position) terms summed per metric."""
    rows = sa.align(cells, "complete", items)
    out = {"n_items": len(rows)}
    if not rows:
        out.update({"note": "no items with a recorded response in every cell", **{f"{k}_diff": None for k in METRICS}})
        return out
    n = len(cells)
    idx, g = ref.cluster_index([r["question"] for r in rows])
    per = ref.cluster_sums(sa.features(rows, n), idx, g)

    def stat(s):
        m = sa.metric_arrays(s.reshape(s.shape[0], n, sa.NL, sa.NP))
        return np.stack([sum(sign * m[k][:, pos] for sign, pos in stat_pairs) for k in METRICS], axis=1)

    point = stat(per.sum(axis=0)[None, :])
    draws = stat(ref.bootstrap_weights(g, n_boot, ref.SEED) @ per)
    out.update({"n_clusters": g, "n_boot": n_boot, "seed": ref.SEED})
    for j, k in enumerate(METRICS):
        out[f"{k}_diff"] = sa._num(point[0, j])
        out[f"{k}_ci95_low"], out[f"{k}_ci95_high"] = sa._interval(draws[:, j], 0.05)
    return out


def contrast_high_minus_low(high: dict, low: dict, a: str, b: str, items=None, n_boot=ref.N_BOOT) -> dict:
    """(a - b in arm High) - (a - b in arm Low); cells ordered High a, High b, Low a, Low b."""
    r = _diff_rows([high[a], high[b], low[a], low[b]], [(1, 0), (-1, 1), (-1, 2), (1, 3)], items, n_boot, ref.SEED)
    r["contrast"] = sa.contrast_name(a, b)
    return r


def condition_high_minus_low(high: dict, low: dict, code: str, items=None, n_boot=ref.N_BOOT) -> dict:
    r = _diff_rows([high[code], low[code]], [(1, 0), (-1, 1)], items, n_boot, ref.SEED)
    r["condition"] = code
    return r


LOW_UPTAKE = 0.5
LOW_UPTAKE_MARK = "low reasoning uptake"


def reasoning_share(cells):
    """Share of answered calls (transport failures excluded) that billed at least one reasoning token."""
    vals = [(r.get("usage") or {}).get("reasoning_tokens") for cell in cells for r in cell.values()
            if not r.get("transport_failure")]
    return float(sum(1 for v in vals if (v or 0) >= 1) / len(vals)) if vals else None


def uptake(high_cells: list, low_cells: list) -> dict:
    share_h, share_l = reasoning_share(high_cells), reasoning_share(low_cells)
    low = share_h is not None and share_h < LOW_UPTAKE
    return {"reasoning_share_high": share_h, "reasoning_share_low": share_l,
            "low_reasoning_uptake": low, "uptake_marking": LOW_UPTAKE_MARK if low else ""}


def mean_reasoning(cells) -> float:
    vals = [(r.get("usage") or {}).get("reasoning_tokens") for cell in cells for r in cell.values()
            if not r.get("transport_failure")]
    vals = [v for v in vals if v is not None]
    return float(statistics.mean(vals)) if vals else None


def replicate_agreement(arm: dict, culture: str, items=None, n_boot=ref.N_BOOT) -> dict:
    rep1 = (arm["cells"].get(1) or {}).get(culture, {})
    rep2 = (arm["cells"].get(2) or {}).get(culture, {})
    codes = [c for c in FACTORIAL if c in rep1 and c in rep2]
    if not codes:
        note = ("not available: arm High limited to replicate 1" if arm.get("size") in ("rep1", "primary")
                else "not available: no replicate 2")
        return {"item_agreement_mean": None, "accuracy_spread_mean": None, "codes": [], "note": note}
    st = [sa.stability(rep1[c], rep2[c], items, n_boot) for c in codes]
    return {"item_agreement_mean": float(np.mean([s["item_agreement"] for s in st])),
            "accuracy_spread_mean": float(np.mean([s["accuracy_spread"] for s in st])), "codes": codes,
            "per_code": dict(zip(codes, st)), "note": ""}


def analyse_model(model: str, arms: dict, items_by_context: dict = None, n_boot=ref.N_BOOT) -> dict:
    high, low = arms["high"], arms["low"]
    items_by_context = items_by_context or {}
    h1, l1 = high["cells"].get(1) or {}, low["cells"].get(1) or {}
    used_h = [cell for c in CUE_CONTEXTS for cell in (h1.get(c) or {}).values()]
    used_l = [cell for c in CUE_CONTEXTS for cell in (l1.get(c) or {}).values()]
    mean_h, mean_l = mean_reasoning(used_h), mean_reasoning(used_l)
    informative = mean_h is not None and mean_l is not None and mean_h > mean_l
    res = {"model_id": model, "run_high": high["run_id"], "run_low": low["run_id"], "arm_high_size": high["size"],
           "mean_reasoning_tokens_high": mean_h, "mean_reasoning_tokens_low": mean_l,
           "informative_about_reasoning": informative,
           "marking": "" if informative else "uninformative about reasoning: arm High bills no more reasoning "
                                             "tokens per call than arm Low (protocol 3.3)",
           "contrasts": [], "conditions": []}
    for culture in CUE_CONTEXTS:
        hc, lc = h1.get(culture) or {}, l1.get(culture) or {}
        if not hc or not lc:
            continue
        items = items_by_context.get(culture)
        agree_h, agree_l = replicate_agreement(high, culture, items, n_boot), replicate_agreement(low, culture, items, n_boot)
        side = {"context": culture, "model_id": model, "arm_high_size": high["size"],
                "mean_reasoning_tokens_high": mean_reasoning(hc.values()),
                "mean_reasoning_tokens_low": mean_reasoning(lc.values()),
                "replicate_agreement_high": agree_h["item_agreement_mean"],
                "replicate_agreement_low": agree_l["item_agreement_mean"],
                "replicate_agreement_note": "; ".join(x for x in (agree_h["note"] and f"High: {agree_h['note']}",
                                                                  agree_l["note"] and f"Low: {agree_l['note']}") if x),
                "informative_about_reasoning": informative, "marking": res["marking"]}
        for a, b in PRIMARY:
            if all(c in hc for c in (a, b)) and all(c in lc for c in (a, b)):
                res["contrasts"].append({**side, **uptake([hc[a], hc[b]], [lc[a], lc[b]]),
                                         **contrast_high_minus_low(hc, lc, a, b, items, n_boot)})
        for code in CODES:
            if code in hc and code in lc:
                res["conditions"].append({**side, **uptake([hc[code]], [lc[code]]),
                                          **condition_high_minus_low(hc, lc, code, items, n_boot)})
    return res


def analyse(arms_by_model: dict, items_by_context: dict = None, n_boot=ref.N_BOOT) -> dict:
    report = {"estimand": "reasoning contrast (protocol 1.1 Section 3.3; secondary, intervals only)",
              "method": ref.METHOD_ID, "resampling": {"n_boot": n_boot, "seed": ref.SEED}, "models": [],
              "models_without_both_arms": []}
    for model in sorted(arms_by_model):
        arms = arms_by_model[model]
        if set(arms) != set(s2cfg.STUDY2B_ARMS):
            report["models_without_both_arms"].append({"model_id": model, "arms": sorted(arms)})
            continue
        report["models"].append(analyse_model(model, arms, items_by_context, n_boot))
    return report


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def _pp(x):
    return "n/a" if x is None else f"{100 * x:+.1f}"


def _share(x):
    return "n/a" if x is None else f"{x:.3f}"


def markdown(report: dict) -> str:
    lines = ["# Reasoning contrast (Study 2b)", "",
             "Registered secondary estimand (protocol 1.1 Section 3.3): arm High minus arm Low, per model and cue "
             "context, replicate 1. Differences in percentage points with 95 percent cluster-bootstrap intervals "
             f"({report['resampling']['n_boot']} resamples, seed {report['resampling']['seed']}); no p-values.", ""]
    for m in report["models"]:
        lines += [f"## {m['model_id']}", "",
                  f"Runs: High `{m['run_high']}` (size {m['arm_high_size']}), Low `{m['run_low']}`. Mean reasoning "
                  f"tokens per call: High {m['mean_reasoning_tokens_high']}, Low {m['mean_reasoning_tokens_low']}."
                  + (f" **Marked: {m['marking']}.**" if m["marking"] else ""), "",
                  "| context | contrast | accuracy High - Low (95% CI) | n items | reasoning tokens High / Low | "
                  "share of calls with reasoning High / Low | replicate agreement High / Low | mark |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in m["contrasts"]:
            ci = (f"{_pp(r.get('accuracy_diff'))} ({_pp(r.get('accuracy_ci95_low'))} to {_pp(r.get('accuracy_ci95_high'))})")
            lines.append(f"| {r['context']} | {r['contrast']} | {ci} | {r['n_items']} | "
                         f"{r['mean_reasoning_tokens_high']} / {r['mean_reasoning_tokens_low']} | "
                         f"{_share(r['reasoning_share_high'])} / {_share(r['reasoning_share_low'])} | "
                         f"{r['replicate_agreement_high']} / {r['replicate_agreement_low']} | {r['uptake_marking']} |")
        lines += ["", "| context | condition | accuracy High - Low (95% CI) | balanced accuracy | macro-F1 | "
                      "neutral share | share of calls with reasoning High / Low | mark |", "|---|---|---|---|---|---|---|---|"]
        for r in m["conditions"]:
            lines.append(f"| {r['context']} | {r['condition']} | {_pp(r.get('accuracy_diff'))} "
                         f"({_pp(r.get('accuracy_ci95_low'))} to {_pp(r.get('accuracy_ci95_high'))}) | "
                         f"{_pp(r.get('balanced_accuracy_diff'))} | {_pp(r.get('macro_f1_diff'))} | "
                         f"{_pp(r.get('neutral_share_diff'))} | "
                         f"{_share(r['reasoning_share_high'])} / {_share(r['reasoning_share_low'])} | {r['uptake_marking']} |")
        lines.append("")
    for m in report["models_without_both_arms"]:
        lines.append(f"- {m['model_id']}: arms {', '.join(m['arms'])} only; no reasoning contrast.")
    return "\n".join(lines) + "\n"


def write_outputs(report: dict, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "reasoning_contrast.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    sa.write_csv(out_dir / "reasoning_contrast_primary.csv", [r for m in report["models"] for r in m["contrasts"]])
    sa.write_csv(out_dir / "reasoning_contrast_conditions.csv", [r for m in report["models"] for r in m["conditions"]])
    (out_dir / "REASONING_CONTRAST.md").write_text(markdown(report), encoding="utf-8")


def run(study_id: str, runs_root: Path, data_dir: Path, out_dir: Path, n_boot=ref.N_BOOT) -> dict:
    check_request(study_id, (runs_root, data_dir, out_dir))
    arms = load_arms(runs_root, study_id)
    items_by_context = {}
    for model in arms.values():
        for arm in model.values():
            for culture, f in (arm["manifest"].get("data_files") or {}).items():
                if culture not in items_by_context:
                    items_by_context[culture] = sa.load_items(data_dir, culture, f.get("sha256"))
    # The registered missing-data gate of the within-arm analysis, the same function (Codex review 1.3, W1_007):
    # a cell with more than four missing items and no recorded resume pass is refused.
    sa.check_missing_gate({(arm["run_id"], model_id, culture, code, rep): cell
                           for model_id, model in arms.items() for arm in model.values()
                           for rep, by_culture in arm["cells"].items() for culture, by_code in by_culture.items()
                           for code, cell in by_code.items()},
                          {arm["run_id"]: arm["manifest"] for model in arms.values() for arm in model.values()},
                          items_by_context)
    report = analyse(arms, items_by_context, n_boot)
    report["study_id"] = study_id
    write_outputs(report, out_dir)
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emometria Study 2b reasoning contrast (offline)")
    ap.add_argument("--study-id", default=s2cfg.STUDY2B_RESEARCH_ID)
    ap.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    ap.add_argument("--data-dir", default=str(REPO_ROOT / "data"))
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir) if args.out_dir else REPO_ROOT / "analysis_study2" / args.study_id
    try:
        run(args.study_id, Path(args.runs_root), Path(args.data_dir), out_dir)
    except sa.AnalysisRefused as e:
        print(str(e))
        return 2
    print(f"Wrote {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
