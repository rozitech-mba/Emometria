"""
Emometria, Study 2 analysis (protocol 1.1 Sections 4.1 to 4.4), offline only.

Commands:
    python study2_analysis.py reproduce-study1       analysis_study2/STUDY1_REPRODUCTION.md
    python study2_analysis.py validate-synthetic     analysis_study2/_synthetic_validation/
    python study2_analysis.py analyse --study-id S2-2026 [--runs-root study2_runs]

Resampling comes from tools/study1_reference.py (the Study 1 reference method,
written from the manuscript because audit_recovered.py was not found): cluster =
exact question string after trimming; percentile bootstrap, 10,000 resamples;
cluster-swap permutation, 19,999 assignments, plus-one correction; fixed seed.

Handling (protocol Section 4.1, Mission Section 4 item 15): invalid outputs count
as incorrect and as false negatives of the gold class; transport failures are
missing. Primary estimates use pairwise-complete items (a recorded response in
every condition of the contrast); a sensitivity line treats missing as incorrect.

The loader refuses any record file with dry_run true, synthetic true, study id
S2-PILOT, or a path under study2_runs/_dryrun/.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT / "tools"))
import study1_reference as ref  # noqa: E402

LABELS = ("anger", "fear", "sadness", "joy", "guilt", "neutral")
PRED_COLS = LABELS + ("invalid", "missing")
NL, NP = len(LABELS), len(PRED_COLS)
NF = NL * NP  # features per condition: one cell of the gold x prediction table

PRIMARY = (("s2x", "s2b"), ("s2l", "s2b"), ("s2xl", "s2x"), ("s2x", "s2m"))
FAMILY_SIZE = 4
SECONDARY = (("s2x", "s2a"), ("s2b", "s2a"), ("s2m", "s2b"), ("s2h", "s2xl"))
INTERACTION = ("s2xl", "s2l", "s2x", "s2b")  # (xl - l) - (x - b)
FACTORIAL = ("s2b", "s2x", "s2l", "s2xl")
CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
CONTEXT_ORDER = ("english", "german", "arabic", "amharic", "hindi", "spanish")
RERUN_THRESHOLD = 4
STUDY1_FOLDERS = ("anthropic--claude-opus-4.6", "openai--gpt-4o", "google--gemini-3-flash-preview")
STUDY1_CULTURES = CONTEXT_ORDER


class AnalysisRefused(RuntimeError):
    pass


def contrast_name(a: str, b: str) -> str:
    return f"{a} - {b}"


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def check_records(records: list, path, study_id=None):
    """Refuse dry-run, synthetic and pilot records (and records of another study)."""
    p = Path(path)
    if "_dryrun" in p.parts:
        raise AnalysisRefused(f"Refused: {p} is a dry-run file (under _dryrun/).")
    for r in records:
        if r.get("dry_run"):
            raise AnalysisRefused(f"Refused: {p.name} contains dry_run records.")
        if r.get("synthetic"):
            raise AnalysisRefused(f"Refused: {p.name} contains synthetic records.")
        if r.get("study_id") == "S2-PILOT":
            raise AnalysisRefused(f"Refused: {p.name} belongs to the pilot (S2-PILOT), which is ineligible.")
        if study_id is not None and r.get("study_id") != study_id:
            raise AnalysisRefused(f"Refused: {p.name} has study_id {r.get('study_id')}, not {study_id}.")


def load_study2(runs_root: Path, study_id: str) -> dict:
    """{(run_id, model_id, culture, code, replicate): {index: record}}"""
    if study_id == "S2-PILOT":
        raise AnalysisRefused("Refused: the pilot (S2-PILOT) is ineligible for analysis.")
    base = Path(runs_root) / study_id
    if "_dryrun" in base.parts:
        raise AnalysisRefused("Refused: dry-run folders are never analysed.")
    cells = {}
    for f in sorted(base.glob("*/*/*_rep*.json")):
        run_id = f.parent.parent.name
        records = json.loads(f.read_text(encoding="utf-8"))
        check_records(records, f, study_id)
        if not records:
            continue
        culture, code, rep = f.stem.rsplit("_", 2)
        key = (run_id, records[0]["model_id"], culture, code, int(rep[3:]))
        cells[key] = {r["index"]: r for r in records}
    if not cells:
        raise AnalysisRefused(f"No record files found under {base}.")
    return cells


def load_study1(results_dir: Path, folder: str, culture: str, k: int) -> dict:
    recs = json.loads((Path(results_dir) / folder / f"{culture}_condition{k}.json").read_text(encoding="utf-8"))
    return {r["index"]: r for r in recs}


# ---------------------------------------------------------------------------
# Rows and features
# ---------------------------------------------------------------------------

def status_of(rec) -> str:
    """'missing', 'invalid' or the predicted label."""
    if rec is None or rec.get("transport_failure"):
        return "missing"
    if not rec.get("valid"):
        return "invalid"
    return rec["predicted_emotion"]


def align(cells: list, mode: str = "complete") -> list:
    """Rows over items present in the cells. mode 'complete' keeps items with a recorded
    response in every cell; 'missing_as_incorrect' keeps every item and counts missing
    as an incorrect 'missing' prediction."""
    indices = sorted(set().union(*[c.keys() for c in cells]))
    rows = []
    for i in indices:
        recs = [c.get(i) for c in cells]
        statuses = [status_of(r) for r in recs]
        if mode == "complete" and "missing" in statuses:
            continue
        ref_rec = next(r for r in recs if r is not None)
        rows.append({"index": i, "question": ref_rec["question"], "gold": ref_rec["gold_emotion"],
                     "status": statuses})
    return rows


def features(rows: list, n_conditions: int) -> np.ndarray:
    """(n_rows, n_conditions * NF) one-hot of (gold, prediction) per condition."""
    x = np.zeros((len(rows), n_conditions * NF))
    for r_i, row in enumerate(rows):
        g = LABELS.index(row["gold"])
        for c_i, s in enumerate(row["status"]):
            x[r_i, c_i * NF + g * NP + PRED_COLS.index(s)] = 1.0
    return x


# ---------------------------------------------------------------------------
# Metrics (vectorised over bootstrap draws)
# ---------------------------------------------------------------------------

def metric_arrays(cm: np.ndarray, majority: int) -> dict:
    """cm has shape (..., NL, NP): gold rows, prediction columns (labels, invalid, missing)."""
    cm = np.asarray(cm, dtype=float)
    total = cm.sum(axis=(-2, -1))
    diag = np.stack([cm[..., i, i] for i in range(NL)], axis=-1)
    support = cm.sum(axis=-1)                      # gold counts per class
    predicted = cm[..., :, :NL].sum(axis=-2)       # predictions per label (valid only)
    with np.errstate(invalid="ignore", divide="ignore"):
        recall = np.where(support > 0, diag / support, np.nan)
        precision = np.where(predicted > 0, diag / predicted, np.where(support > 0, 0.0, np.nan))
        f1 = np.where(np.isnan(recall) & (predicted == 0), np.nan,
                      np.where((np.nan_to_num(precision) + np.nan_to_num(recall)) > 0,
                               2 * np.nan_to_num(precision) * np.nan_to_num(recall)
                               / (np.nan_to_num(precision) + np.nan_to_num(recall)), 0.0))
        accuracy = diag.sum(axis=-1) / total
        balanced = np.nanmean(recall, axis=-1)
        macro_f1 = np.nanmean(f1, axis=-1)
        majority_share = cm[..., :, majority].sum(axis=-1) / total
    return {"accuracy": accuracy, "balanced_accuracy": balanced, "macro_f1": macro_f1,
            "majority_share": majority_share, "recall": recall, "precision": precision}


def confusion_from_rows(rows: list, c_i: int = 0) -> np.ndarray:
    return features(rows, len(rows[0]["status"]) if rows else 1)[:, c_i * NF:(c_i + 1) * NF].sum(axis=0).reshape(NL, NP)


def majority_label(golds) -> int:
    counts = [sum(1 for g in golds if g == lab) for lab in LABELS]
    return int(np.argmax(counts))


# ---------------------------------------------------------------------------
# Estimators
# ---------------------------------------------------------------------------

def _bootstrap_draws(per_cluster: np.ndarray, statistic, n_boot=ref.N_BOOT, seed=ref.SEED):
    point = statistic(per_cluster.sum(axis=0)[None, :])
    w = ref.bootstrap_weights(per_cluster.shape[0], n_boot, seed)
    return point, statistic(w @ per_cluster)


def _interval(draws, alpha):
    d = np.asarray(draws, dtype=float)
    d = d[np.isfinite(d)]
    lo, hi = np.percentile(d, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def contrast(cells: dict, minuend: str, subtrahend: str, mode: str = "complete", family: int = None,
             pvalue: bool = False, n_boot=ref.N_BOOT, n_perm=ref.N_PERM, seed=ref.SEED) -> dict:
    """Paired difference minuend minus subtrahend for accuracy, balanced accuracy, macro-F1 and
    majority-label share, with 95 percent cluster-bootstrap intervals (and the family-adjusted
    interval and cluster-swap p-value for the primary family)."""
    rows = align([cells[minuend], cells[subtrahend]], mode)
    excluded = len(set(cells[minuend]) | set(cells[subtrahend])) - len(rows)
    maj = majority_label([r["gold"] for r in rows])
    idx, g = ref.cluster_index([r["question"] for r in rows])
    per = ref.cluster_sums(features(rows, 2), idx, g)

    def stat(s):
        cm = s.reshape(s.shape[0], 2, NL, NP)
        m = metric_arrays(cm, maj)
        return np.stack([m[k][:, 0] - m[k][:, 1]
                         for k in ("accuracy", "balanced_accuracy", "macro_f1", "majority_share")], axis=1)

    point, draws = _bootstrap_draws(per, stat, n_boot, seed)
    out = {"contrast": contrast_name(minuend, subtrahend), "mode": mode, "n_pairs": len(rows),
           "n_excluded_missing": excluded, "n_clusters": g, "majority_label": LABELS[maj]}
    for j, k in enumerate(("accuracy", "balanced_accuracy", "macro_f1", "majority_share")):
        out[f"{k}_diff"] = float(point[0, j])
        out[f"{k}_ci95_low"], out[f"{k}_ci95_high"] = _interval(draws[:, j], 0.05)
    if family:
        out["accuracy_ci_family_low"], out["accuracy_ci_family_high"] = _interval(draws[:, 0], 0.05 / family)
        out["family_alpha"] = 0.05 / family
    if pvalue:
        a = [1.0 if r["status"][1] == r["gold"] else 0.0 for r in rows]
        b = [1.0 if r["status"][0] == r["gold"] else 0.0 for r in rows]
        p = ref.cluster_swap_pvalue(a, b, [r["question"] for r in rows], n_perm, seed)
        out["p_value"] = p["p_value"]
        out["p_bonferroni"] = min(1.0, p["p_value"] * (family or 1))
    return out


def interaction(cells: dict, mode: str = "complete", n_boot=ref.N_BOOT, seed=ref.SEED) -> dict:
    """(s2xl - s2l) - (s2x - s2b), all four conditions kept together within each cluster."""
    order = INTERACTION
    rows = align([cells[c] for c in order], mode)
    maj = majority_label([r["gold"] for r in rows])
    idx, g = ref.cluster_index([r["question"] for r in rows])
    per = ref.cluster_sums(features(rows, 4), idx, g)

    def stat(s):
        m = metric_arrays(s.reshape(s.shape[0], 4, NL, NP), maj)
        return np.stack([(m[k][:, 0] - m[k][:, 1]) - (m[k][:, 2] - m[k][:, 3])
                         for k in ("accuracy", "balanced_accuracy", "macro_f1")], axis=1)

    point, draws = _bootstrap_draws(per, stat, n_boot, seed)
    out = {"contrast": "(s2xl - s2l) - (s2x - s2b)", "mode": mode, "n_pairs": len(rows), "n_clusters": g}
    for j, k in enumerate(("accuracy", "balanced_accuracy", "macro_f1")):
        out[f"{k}_diff"] = float(point[0, j])
        out[f"{k}_ci95_low"], out[f"{k}_ci95_high"] = _interval(draws[:, j], 0.05)
    return out


def condition_metrics(cell: dict, mode_rows=None) -> dict:
    rows = mode_rows if mode_rows is not None else align([cell], "missing_as_incorrect")
    cm = confusion_from_rows(rows)
    maj = majority_label([r["gold"] for r in rows])
    m = metric_arrays(cm[None], maj)
    out = {"n_items": len(rows), "n_missing": int(cm[:, PRED_COLS.index("missing")].sum()),
           "n_invalid": int(cm[:, PRED_COLS.index("invalid")].sum()), "majority_label": LABELS[maj]}
    for k in ("accuracy", "balanced_accuracy", "macro_f1", "majority_share"):
        out[k] = float(m[k][0])
    out["recall"] = {lab: (None if np.isnan(v) else float(v)) for lab, v in zip(LABELS, m["recall"][0])}
    out["precision"] = {lab: (None if np.isnan(v) else float(v)) for lab, v in zip(LABELS, m["precision"][0])}
    out["confusion"] = cm.astype(int).tolist()
    return out


def transitions(cell_from: dict, cell_to: dict) -> dict:
    """Item-level decomposition between two conditions over pairwise-complete items."""
    rows = align([cell_from, cell_to], "complete")
    out = {"n_pairs": len(rows), "correct_to_correct": 0, "gained": 0, "lost": 0,
           "wrong_to_other_wrong": 0, "wrong_unchanged": 0, "per_label": {}}
    for lab in LABELS + ("invalid",):
        out["per_label"][lab] = {"in": 0, "in_correct": 0, "in_incorrect": 0,
                                 "out": 0, "out_was_correct": 0, "out_was_incorrect": 0}
    for r in rows:
        a, b = r["status"]
        ca, cb = a == r["gold"], b == r["gold"]
        if ca and cb:
            out["correct_to_correct"] += 1
        elif not ca and cb:
            out["gained"] += 1
        elif ca and not cb:
            out["lost"] += 1
        elif a != b:
            out["wrong_to_other_wrong"] += 1
        else:
            out["wrong_unchanged"] += 1
        if a != b:
            tin, tout = out["per_label"][b], out["per_label"][a]
            tin["in"] += 1
            tin["in_correct" if cb else "in_incorrect"] += 1
            tout["out"] += 1
            tout["out_was_correct" if ca else "out_was_incorrect"] += 1
    out["changed"] = out["gained"] + out["lost"] + out["wrong_to_other_wrong"]
    return out


def stability(rep1: dict, rep2: dict) -> dict:
    rows = align([rep1, rep2], "complete")
    agree = sum(1 for r in rows if r["status"][0] == r["status"][1])
    acc1 = sum(1 for r in rows if r["status"][0] == r["gold"]) / len(rows) if rows else float("nan")
    acc2 = sum(1 for r in rows if r["status"][1] == r["gold"]) / len(rows) if rows else float("nan")
    return {"n_pairs": len(rows), "item_agreement": agree / len(rows) if rows else float("nan"),
            "accuracy_rep1": acc1, "accuracy_rep2": acc2, "accuracy_spread": acc2 - acc1}


def drift(s2h: dict, study1_c3: dict) -> dict:
    """Descriptive only: s2h on a Study 2 model versus the archived Study 1 C3 records."""
    rows = align([s2h, study1_c3], "complete")
    disagree = sum(1 for r in rows if r["status"][0] != r["status"][1])
    a = sum(1 for r in rows if r["status"][0] == r["gold"]) / len(rows)
    b = sum(1 for r in rows if r["status"][1] == r["gold"]) / len(rows)
    return {"n_pairs": len(rows), "accuracy_s2h": a, "accuracy_study1_c3": b, "accuracy_difference": a - b,
            "item_disagreement": disagree / len(rows)}


# ---------------------------------------------------------------------------
# Study 2 analysis driver
# ---------------------------------------------------------------------------

def _pooled_cells(cells_by_context: dict, codes) -> dict:
    """Combine contexts into one cell per code; indices become (context, index) pairs."""
    pooled = {}
    for code in codes:
        merged = {}
        for culture, cells in cells_by_context.items():
            if code in cells:
                for i, r in cells[code].items():
                    merged[(CONTEXT_ORDER.index(culture), i)] = r
        pooled[code] = merged
    return pooled


def analyse_group(cells_by_context: dict, results_dir: Path = None, model_id: str = None,
                  n_boot=ref.N_BOOT, n_perm=ref.N_PERM) -> dict:
    """cells_by_context: {culture: {code: {index: record}}} for replicate 1, plus key '_rep2'."""
    rep2 = cells_by_context.pop("_rep2", {})
    out = {"conditions": [], "primary": [], "secondary": [], "interaction": [], "transitions": [],
           "stability": [], "drift": [], "pooled_exploratory": [], "missing_cells_over_threshold": []}
    for culture in [c for c in CONTEXT_ORDER if c in cells_by_context]:
        cells = cells_by_context[culture]
        for code in [c for c in CODES if c in cells]:
            m = condition_metrics(cells[code])
            m.update({"context": culture, "condition": code, "replicate": 1})
            out["conditions"].append(m)
            if m["n_missing"] > RERUN_THRESHOLD:
                out["missing_cells_over_threshold"].append(f"{culture} {code} rep1: {m['n_missing']} missing")
        for a, b in PRIMARY:
            if a in cells and b in cells:
                for mode in ("complete", "missing_as_incorrect"):
                    r = contrast(cells, a, b, mode, family=FAMILY_SIZE, pvalue=(mode == "complete"),
                                 n_boot=n_boot, n_perm=n_perm)
                    r.update({"context": culture})
                    out["primary"].append(r)
                out["transitions"].append({"context": culture, "contrast": contrast_name(a, b),
                                           **transitions(cells[b], cells[a])})
        for a, b in SECONDARY:
            if a in cells and b in cells:
                r = contrast(cells, a, b, "complete", n_boot=n_boot)
                r.update({"context": culture})
                out["secondary"].append(r)
                out["transitions"].append({"context": culture, "contrast": contrast_name(a, b),
                                           **transitions(cells[b], cells[a])})
        if all(c in cells for c in INTERACTION):
            r = interaction(cells, n_boot=n_boot)
            r.update({"context": culture})
            out["interaction"].append(r)
        for code in FACTORIAL:
            if code in cells and code in rep2.get(culture, {}):
                s = stability(cells[code], rep2[culture][code])
                s.update({"context": culture, "condition": code})
                out["stability"].append(s)
                m = condition_metrics(rep2[culture][code])
                m.update({"context": culture, "condition": code, "replicate": 2})
                out["conditions"].append(m)
        if results_dir is not None and model_id and "s2h" in cells:
            folder = model_id.replace("/", "--").replace(":", "-")
            if folder in STUDY1_FOLDERS:
                d = drift(cells["s2h"], load_study1(results_dir, folder, culture, 3))
                d.update({"context": culture, "study1_folder": folder})
                out["drift"].append(d)
    cue_contexts = {c: v for c, v in cells_by_context.items() if all(k in v for k in FACTORIAL)}
    if len(cue_contexts) > 1:
        pooled = _pooled_cells(cue_contexts, CODES)
        for a, b in PRIMARY + SECONDARY:
            if pooled.get(a) and pooled.get(b):
                r = contrast(pooled, a, b, "complete", n_boot=n_boot)
                r.update({"context": "pooled (exploratory): " + ", ".join(cue_contexts)})
                out["pooled_exploratory"].append(r)
    return out


def write_csv(path: Path, rows: list, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = fields or [k for k in rows[0] if not isinstance(rows[0][k], (dict, list))]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})


def analyse_study(study_id: str, runs_root: Path, out_dir: Path, results_dir: Path,
                  n_boot=ref.N_BOOT, n_perm=ref.N_PERM) -> dict:
    cells = load_study2(runs_root, study_id)
    groups = {}
    for (run_id, model_id, culture, code, rep), cell in cells.items():
        g = groups.setdefault((run_id, model_id), {})
        target = g if rep == 1 else g.setdefault("_rep2", {})
        target.setdefault(culture, {})[code] = cell
    report = {"study_id": study_id, "method": ref.METHOD_ID, "groups": []}
    for (run_id, model_id), g in sorted(groups.items()):
        res = analyse_group(g, results_dir, model_id, n_boot, n_perm)
        res.update({"run_id": run_id, "model_id": model_id,
                    "continuity": run_id.endswith("continuity")})
        report["groups"].append(res)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for table in ("conditions", "primary", "secondary", "interaction", "transitions", "stability", "drift",
                  "pooled_exploratory"):
        rows = [dict(r, run_id=g["run_id"], model_id=g["model_id"]) for g in report["groups"] for r in g[table]]
        write_csv(out_dir / f"{table}.csv", rows)
    (out_dir / "summary.md").write_text(summary_markdown(report), encoding="utf-8")
    return report


def fmt_pp(x):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:+.2f}"


def summary_markdown(report: dict) -> str:
    lines = [f"# Study 2 summary: {report['study_id']}", "",
             f"Method: {report['method']}. Differences in percentage points. Primary family: "
             f"{', '.join(contrast_name(a, b) for a, b in PRIMARY)}; accuracy; replicate 1; two-sided; "
             f"Bonferroni over {FAMILY_SIZE}. A non-significant contrast is not evidence of no effect.", ""]
    for g in report["groups"]:
        lines += [f"## {g['model_id']} (run {g['run_id']}{', continuity run' if g['continuity'] else ''})", "",
                  "| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | n pairs | "
                  "missing as incorrect |", "|---|---|---|---|---|---|---|---|---|"]
        prim = [r for r in g["primary"] if r["mode"] == "complete"]
        sens = {(r["context"], r["contrast"]): r for r in g["primary"] if r["mode"] == "missing_as_incorrect"}
        for r in prim:
            s = sens.get((r["context"], r["contrast"]))
            lines.append(f"| {r['context']} | {r['contrast']} | {fmt_pp(r['accuracy_diff'])} | "
                         f"{fmt_pp(r['accuracy_ci95_low'])} to {fmt_pp(r['accuracy_ci95_high'])} | "
                         f"{fmt_pp(r['accuracy_ci_family_low'])} to {fmt_pp(r['accuracy_ci_family_high'])} | "
                         f"{r['p_value']:.4f} | {r['p_bonferroni']:.4f} | {r['n_pairs']} | "
                         f"{fmt_pp(s['accuracy_diff']) if s else 'n/a'} |")
        if g["missing_cells_over_threshold"]:
            lines += ["", "Cells with more than 4 missing items (re-run through the resume path before "
                          "analysis): " + "; ".join(g["missing_cells_over_threshold"])]
        lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Study 1 reproduction
# ---------------------------------------------------------------------------

PUBLISHED = {
    "pooled C3 - C2": {"estimate": 2.10, "ci": (0.69, 3.54), "p": 0.0040},
    "Germany C4 - C1": {"estimate": 21.92, "ci": (18.55, 25.29)},
    "Mexico C4 - C1": {"estimate": -10.25, "ci": (-13.42, -7.18)},
    "Claude C3 - C2": {"estimate": 2.96, "ci": (1.37, 4.57)},
}


def _study1_pairs(results_dir, folders, cultures, ka, kb):
    a, b, q = [], [], []
    for f in folders:
        for c in cultures:
            x, y = load_study1(results_dir, f, c, ka), load_study1(results_dir, f, c, kb)
            for i in sorted(x):
                a.append(1.0 if x[i]["correct"] else 0.0)
                b.append(1.0 if y[i]["correct"] else 0.0)
                q.append(x[i]["question"])
    return a, b, q


def reproduce_study1(results_dir: Path) -> dict:
    specs = {"pooled C3 - C2": (STUDY1_FOLDERS, STUDY1_CULTURES, 2, 3),
             "Germany C4 - C1": (STUDY1_FOLDERS, ("german",), 1, 4),
             "Mexico C4 - C1": (STUDY1_FOLDERS, ("spanish",), 1, 4),
             "Claude C3 - C2": (STUDY1_FOLDERS[:1], STUDY1_CULTURES, 2, 3)}
    out = {}
    for name, (folders, cultures, ka, kb) in specs.items():
        a, b, q = _study1_pairs(results_dir, folders, cultures, ka, kb)
        r = ref.paired_difference(a, b, q)
        out[name] = {"estimate": 100 * r["estimate"], "ci": (100 * r["ci_low"], 100 * r["ci_high"]),
                     "n_rows": r["n_rows"], "n_clusters": r["n_clusters"]}
        if "p" in PUBLISHED[name]:
            out[name]["p"] = ref.cluster_swap_pvalue(a, b, q)["p_value"]
    # C3 to C4 changes, pooled over models and contexts.
    changes = {"gained": 0, "lost": 0, "wrong_to_other_wrong": 0}
    neutral = {"in": 0, "out": 0, "in_correct": 0, "in_incorrect": 0, "out_was_correct": 0, "out_was_incorrect": 0}
    for f in STUDY1_FOLDERS:
        for c in STUDY1_CULTURES:
            t = transitions(load_study1(results_dir, f, c, 3), load_study1(results_dir, f, c, 4))
            for k in changes:
                changes[k] += t[k]
        t = transitions(load_study1(results_dir, f, "german", 2), load_study1(results_dir, f, "german", 3))
        for k in neutral:
            neutral[k] += t["per_label"]["neutral"][k]
    out["C3 to C4 changes"] = changes
    out["German neutral transitions C2 to C3"] = neutral
    return out


def reproduction_markdown(rep: dict, results_dir: Path) -> str:
    def h(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    lines = ["# Study 1 reproduction with the reference method", "",
             "Status: `tools/audit_recovered.py` was not found (searched the repository, `tools/`, the parent "
             "folder and the whole dissertation folder). These numbers come from `tools/study1_reference.py`, "
             "which implements the method as the manuscript describes it. It is not the manuscript's script.", "",
             f"- Method: {ref.METHOD_ID}; seed {ref.SEED}.",
             f"- `tools/study1_reference.py` sha256 `{h(REPO_ROOT / 'tools/study1_reference.py')}`.",
             f"- Inputs: the 72 files under `{results_dir}`, identity fixed by `study1_manifest.json` "
             f"(sha256 `{h(REPO_ROOT / 'study1_manifest.json')}`).", "",
             "Point estimates and counts are reported as PASS or FAIL (exact match at the published precision). "
             "Intervals and p-values depend on the random stream; they are reported as computed value next to "
             "published value, with the absolute difference. The acceptance tolerance is a CP1 decision.", "",
             "| quantity | published | computed | result |", "|---|---|---|---|"]
    for name, pub in PUBLISHED.items():
        c = rep[name]
        ok = round(c["estimate"], 2) == pub["estimate"]
        lines.append(f"| {name}, estimate (pp) | {pub['estimate']:+.2f} | {c['estimate']:+.2f} | "
                     f"{'PASS' if ok else 'FAIL'} |")
        lo, hi = pub["ci"]
        dl, dh = abs(round(c["ci"][0], 2) - lo), abs(round(c["ci"][1], 2) - hi)
        lines.append(f"| {name}, 95% interval (pp) | {lo:.2f} to {hi:.2f} | {c['ci'][0]:.2f} to {c['ci'][1]:.2f} | "
                     f"computed vs published (differences {dl:.2f} and {dh:.2f}) |")
        if "p" in pub:
            lines.append(f"| {name}, cluster-swap p | {pub['p']:.4f} | {c['p']:.4f} | computed vs published "
                         f"(difference {abs(c['p'] - pub['p']):.4f}) |")
    ch = rep["C3 to C4 changes"]
    total = ch["gained"] + ch["lost"] + ch["wrong_to_other_wrong"]
    lines.append(f"| C3 to C4 changes, total | 297 | {total} | {'PASS' if total == 297 else 'FAIL'} |")
    for k, pub in (("gained", 89), ("lost", 113), ("wrong_to_other_wrong", 95)):
        lines.append(f"| C3 to C4 changes, {k.replace('_', ' ')} | {pub} | {ch[k]} | "
                     f"{'PASS' if ch[k] == pub else 'FAIL'} |")
    n = rep["German neutral transitions C2 to C3"]
    for k, pub in (("in", 298), ("out", 11), ("in_correct", 260), ("out_was_correct", 10),
                   ("in_incorrect", 38), ("out_was_incorrect", 1)):
        lines.append(f"| German neutral transitions C2 to C3, {k.replace('_', ' ')} | {pub} | {n[k]} | "
                     f"{'PASS' if n[k] == pub else 'FAIL'} |")
    lines += ["", "Definitions used for the counts (read from the manuscript's wording, recorded so that a "
                  "reviewer can check them):", "",
              "- C3 to C4 changes: items whose prediction differs between C3 and C4, pooled over the three "
              "models and six contexts, split into gained (incorrect to correct), lost (correct to incorrect) "
              "and wrong to other wrong. The published split '89 + 113 + 95' is read in this order.",
              "- German neutral transitions: Germany, C2 to C3, pooled over the three models. 'In' = predicted "
              "neutral in C3 but not in C2, 'correct' = the C3 prediction is correct. 'Out' = predicted neutral "
              "in C2 but not in C3, 'correct' = the C2 prediction was correct (so the item was lost)."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Synthetic validation
# ---------------------------------------------------------------------------

def synthetic_cells(n=400, thresholds=None, missing=None, context="freedonia"):
    """Records with exact, known accuracies: item i is correct in condition c when i < threshold[c].
    Incorrect items predict the next label. missing: {code: [indices]} become transport failures."""
    thresholds = thresholds or {}
    missing = missing or {}
    cells = {}
    for code, t in thresholds.items():
        cell = {}
        for i in range(n):
            gold = LABELS[i % NL]
            correct = i < t
            pred = gold if correct else LABELS[(i + 1) % NL]
            rec = {"index": i, "question": f"{context} synthetic scenario {i}?", "gold_emotion": gold,
                   "predicted_emotion": pred, "valid": True, "correct": correct, "transport_failure": False,
                   "synthetic": True}
            if i in missing.get(code, ()):
                rec.update(predicted_emotion=None, valid=False, correct=False, transport_failure=True)
            cell[i] = rec
        cells[code] = cell
    return cells


SYNTHETIC_CASES = {
    "A_main_effects_no_interaction": {
        "thresholds": {"s2a": 180, "s2b": 200, "s2x": 240, "s2l": 220, "s2xl": 260, "s2m": 210, "s2h": 250},
        "expected": {"s2x - s2b": 0.10, "s2l - s2b": 0.05, "s2xl - s2x": 0.05, "s2x - s2m": 0.075,
                     "s2x - s2a": 0.15, "s2b - s2a": 0.05, "s2m - s2b": 0.025, "s2h - s2xl": -0.025,
                     "interaction": 0.0}},
    "B_interaction": {
        "thresholds": {"s2a": 180, "s2b": 200, "s2x": 240, "s2l": 220, "s2xl": 300, "s2m": 210, "s2h": 250},
        "expected": {"s2x - s2b": 0.10, "s2l - s2b": 0.05, "s2xl - s2x": 0.15, "s2x - s2m": 0.075,
                     "interaction": 0.10}},
    "C_missing_items": {
        "thresholds": {"s2a": 180, "s2b": 200, "s2x": 240, "s2l": 220, "s2xl": 260, "s2m": 210, "s2h": 250},
        "missing": {"s2x": list(range(10))},
        "expected": {"s2x - s2b": 40 / 390, "s2x - s2b (missing as incorrect)": 0.075,
                     "s2x - s2b n_pairs": 390, "interaction": (260 - 220) / 390 - 40 / 390,
                     "s2x n_missing": 10}},
}


def validate_synthetic(out_dir: Path, n_boot=2000, n_perm=1999) -> list:
    rows = []
    for case, spec in SYNTHETIC_CASES.items():
        cells = synthetic_cells(thresholds=spec["thresholds"], missing=spec.get("missing"))
        for key, expected in spec["expected"].items():
            if key == "interaction":
                computed = interaction(cells, n_boot=n_boot)["accuracy_diff"]
            elif key.endswith("n_pairs"):
                computed = contrast(cells, "s2x", "s2b", n_boot=n_boot)["n_pairs"]
            elif key.endswith("n_missing"):
                computed = condition_metrics(cells["s2x"])["n_missing"]
            elif key.endswith("(missing as incorrect)"):
                computed = contrast(cells, "s2x", "s2b", "missing_as_incorrect", n_boot=n_boot)["accuracy_diff"]
            else:
                a, b = key.split(" - ")
                computed = contrast(cells, a, b, n_boot=n_boot)["accuracy_diff"]
            rows.append({"case": case, "quantity": key, "expected": expected, "computed": computed,
                         "match": bool(abs(computed - expected) < 1e-12)})
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "expected_vs_computed.csv", rows)
    lines = ["# Synthetic validation of the Study 2 estimators", "",
             "Exact accuracies are built into synthetic records (item i is correct in a condition when i is "
             "below that condition's threshold; 400 items). Case A has main effects and no interaction, case B "
             "an interaction of +0.10, case C ten transport failures in s2x (pairwise-complete estimate on 390 "
             "items, sensitivity line with missing counted as incorrect). These records never pass through the "
             "file loader, which refuses synthetic data.", "",
             "| case | quantity | expected | computed | match |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['case']} | {r['quantity']} | {r['expected']:.6f} | {r['computed']:.6f} | "
                     f"{'yes' if r['match'] else 'NO'} |")
    (out_dir / "EXPECTED_VS_COMPUTED.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Full tables for a synthetic two-context group, so that the figure and report scripts
    # can be exercised offline. Labelled synthetic; never Study 2 results.
    group = {"german": synthetic_cells(thresholds=SYNTHETIC_CASES["A_main_effects_no_interaction"]["thresholds"],
                                       context="synthetic-a"),
             "spanish": synthetic_cells(thresholds=SYNTHETIC_CASES["B_interaction"]["thresholds"],
                                        context="synthetic-b")}
    res = analyse_group(group, n_boot=n_boot, n_perm=n_perm)
    res.update({"run_id": "synthetic", "model_id": "synthetic/model", "continuity": False})
    report = {"study_id": "SYNTHETIC-VALIDATION", "method": ref.METHOD_ID, "groups": [res]}
    tables = out_dir / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    (tables / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for table in ("conditions", "primary", "secondary", "interaction", "transitions", "pooled_exploratory"):
        write_csv(tables / f"{table}.csv", [dict(r, run_id="synthetic", model_id="synthetic/model")
                                           for r in res[table]])
    (tables / "summary.md").write_text(summary_markdown(report), encoding="utf-8")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emometria Study 2 analysis (offline)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reproduce-study1")
    r.add_argument("--results-dir", default=str(REPO_ROOT / "results"))
    sub.add_parser("validate-synthetic")
    a = sub.add_parser("analyse")
    a.add_argument("--study-id", required=True)
    a.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    a.add_argument("--results-dir", default=str(REPO_ROOT / "results"))
    a.add_argument("--out-dir", default=None)
    args = ap.parse_args(argv)
    if args.cmd == "reproduce-study1":
        rep = reproduce_study1(Path(args.results_dir))
        out = REPO_ROOT / "analysis_study2" / "STUDY1_REPRODUCTION.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(reproduction_markdown(rep, Path(args.results_dir).relative_to(REPO_ROOT)
                                             if Path(args.results_dir).is_relative_to(REPO_ROOT)
                                             else Path(args.results_dir)), encoding="utf-8")
        print(f"Wrote {out}")
        return 0
    if args.cmd == "validate-synthetic":
        rows = validate_synthetic(REPO_ROOT / "analysis_study2" / "_synthetic_validation")
        bad = [r for r in rows if not r["match"]]
        print(f"{len(rows) - len(bad)} of {len(rows)} synthetic checks match.")
        return 1 if bad else 0
    try:
        out_dir = Path(args.out_dir) if args.out_dir else REPO_ROOT / "analysis_study2" / args.study_id
        analyse_study(args.study_id, Path(args.runs_root), out_dir, Path(args.results_dir))
    except AnalysisRefused as e:
        print(str(e))
        return 2
    print(f"Wrote {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
