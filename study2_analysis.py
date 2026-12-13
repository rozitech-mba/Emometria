"""
Emometria, Study 2 analysis (protocol 1.2 Sections 4.1 to 4.4), offline only.

Commands:
    python study2_analysis.py reproduce-study1 [--check]   analysis_study2/STUDY1_REPRODUCTION.md (+ .json)
    python study2_analysis.py validate-synthetic           analysis_study2/_synthetic_validation/
    python study2_analysis.py analyse --study-id S2-2026 [--runs-root study2_runs]

Resampling comes from tools/study1_reference.py (protocol 1.2 Section 4.3, decision 14): cluster =
exact question string after trimming; percentile bootstrap, 10,000 resamples; cluster-swap
permutation, 19,999 assignments, plus-one correction; seed 42.

Handling (protocol Section 4.1; Mission Section 4 item 15; PI rulings at CP1):
- The expected item set of a cell is the archived data rows of its context (400 per context). Missing
  (no record, or a transport failure) is counted against that set.
- Cell accuracy uses the recorded responses and shows the missing count; missing-as-incorrect appears
  only in the sensitivity line. Invalid outputs count as incorrect and as false negatives of the gold class.
- Primary estimates use pairwise-complete items; family-adjusted intervals and p-values belong to those
  rows only.
- A cell with more than 4 missing items is refused until its run manifest records the resume pass.
- Balanced accuracy and macro-F1 always divide by six; a label without gold support in the evaluated
  sample (or bootstrap draw) contributes recall 0 and F1 0, and the number of such draws is reported.
- The majority-label measure is the share of neutral predictions, in every context and subset.
- At every index, every record must carry the same trimmed question and gold label as the data file.

The loaders refuse records with dry_run true, synthetic true or study id S2-PILOT, and paths under
study2_runs/_dryrun/, for Study 2 files and for the Study 1 archive side alike.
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
NEUTRAL = LABELS.index("neutral")

PRIMARY = (("s2x", "s2b"), ("s2l", "s2b"), ("s2xl", "s2x"), ("s2x", "s2m"))
FAMILY_SIZE = 4
SECONDARY = (("s2x", "s2a"), ("s2b", "s2a"), ("s2m", "s2b"), ("s2h", "s2xl"))
USA_CHECK = (("s2x", "s2b"),)
INTERACTION = ("s2xl", "s2l", "s2x", "s2b")  # (xl - l) - (x - b)
FACTORIAL = ("s2b", "s2x", "s2l", "s2xl")
CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
CONTEXT_ORDER = ("english", "german", "arabic", "amharic", "hindi", "spanish")
CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
ROLE_ORDER = ("confirmatory", "generalisation", "continuity", "unassigned")
RERUN_THRESHOLD = 4
STUDY1_FOLDERS = ("anthropic--claude-opus-4.6", "openai--gpt-4o", "google--gemini-3-flash-preview")
STUDY1_CULTURES = CONTEXT_ORDER
METRICS = ("accuracy", "balanced_accuracy", "macro_f1", "neutral_share")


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
        culture, code, rep = f.stem.rsplit("_", 2)
        model_id = records[0]["model_id"] if records else None
        if model_id is None:
            manifest = f.parent.parent / "run_manifest.json"
            model_id = json.loads(manifest.read_text(encoding="utf-8"))["model_id"] if manifest.is_file() else f.parent.name
        cells[(run_id, model_id, culture, code, int(rep[3:]))] = {r["index"]: r for r in records}
    if not cells:
        raise AnalysisRefused(f"No record files found under {base}.")
    return cells


def load_manifests(runs_root: Path, study_id: str) -> dict:
    out = {}
    for p in sorted((Path(runs_root) / study_id).glob("*/run_manifest.json")):
        out[p.parent.name] = json.loads(p.read_text(encoding="utf-8"))
    return out


def load_items(data_dir: Path, culture: str, expected_sha256: str = None) -> dict:
    """{index: (trimmed question, gold label)} for the archived data rows of a context."""
    p = Path(data_dir) / f"{culture}_eng.json"
    raw = p.read_bytes()
    if expected_sha256 and hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise AnalysisRefused(f"Refused: {p} does not match the data hash recorded in the run manifest.")
    rows = json.loads(raw.decode("utf-8"))
    return {i: (r["text_eng"].strip(), r["emotion_eng"].strip().lower()) for i, r in enumerate(rows)}


def load_study1(results_dir: Path, folder: str, culture: str, k: int) -> dict:
    """Archived Study 1 records; the same eligibility checks as for Study 2 files (Codex finding 11)."""
    p = Path(results_dir) / folder / f"{culture}_condition{k}.json"
    recs = json.loads(p.read_text(encoding="utf-8"))
    check_records(recs, p)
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


def item_table(cells: list, items: dict = None) -> dict:
    """The reference identity of every index; every record must agree with it (Codex finding 10)."""
    table = dict(items) if items is not None else {}
    for cell in cells:
        for i, r in cell.items():
            ident = (r["question"].strip(), r["gold_emotion"].strip().lower())
            if i not in table:
                if items is not None:
                    raise AnalysisRefused(f"Refused: a record has index {i}, which is not an archived row.")
                table[i] = ident
            elif table[i] != ident:
                raise AnalysisRefused(f"Refused: conflicting question or gold label at index {i} "
                                      f"({table[i][0][:50]!r} against {ident[0][:50]!r}).")
    return table


def align(cells: list, mode: str = "complete", items: dict = None) -> list:
    """Rows over the expected item set (the archived rows when items is given). mode 'complete' keeps
    items with a recorded response in every cell; 'missing_as_incorrect' keeps every expected item."""
    table = item_table(cells, items)
    rows = []
    for i in sorted(table):
        statuses = [status_of(c.get(i)) for c in cells]
        if mode == "complete" and "missing" in statuses:
            continue
        q, gold = table[i]
        rows.append({"index": i, "question": q, "gold": gold, "status": statuses})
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

def metric_arrays(cm: np.ndarray) -> dict:
    """cm has shape (..., NL, NP): gold rows, prediction columns (labels, invalid, missing).

    Balanced accuracy and macro-F1 divide by six in every sample and draw; a label without gold
    support contributes recall 0 and F1 0 (Codex finding 12). The majority-label measure is the
    share of neutral predictions (finding 13)."""
    cm = np.asarray(cm, dtype=float)
    total = cm.sum(axis=(-2, -1))
    diag = np.stack([cm[..., i, i] for i in range(NL)], axis=-1)
    support = cm.sum(axis=-1)
    predicted = cm[..., :, :NL].sum(axis=-2)
    with np.errstate(invalid="ignore", divide="ignore"):
        recall = np.where(support > 0, diag / np.where(support > 0, support, 1), 0.0)
        precision = np.where(predicted > 0, diag / np.where(predicted > 0, predicted, 1), 0.0)
        denom = precision + recall
        f1 = np.where(denom > 0, 2 * precision * recall / np.where(denom > 0, denom, 1), 0.0)
        accuracy = np.where(total > 0, diag.sum(axis=-1) / np.where(total > 0, total, 1), np.nan)
        neutral_share = np.where(total > 0, cm[..., :, NEUTRAL].sum(axis=-1) / np.where(total > 0, total, 1), np.nan)
    return {"accuracy": accuracy, "balanced_accuracy": recall.sum(axis=-1) / NL, "macro_f1": f1.sum(axis=-1) / NL,
            "neutral_share": neutral_share, "recall": recall, "precision": precision, "support": support,
            "unsupported": (support == 0).any(axis=-1)}


def confusion(rows: list, c_i: int = 0, n_conditions: int = None) -> np.ndarray:
    n = n_conditions if n_conditions is not None else (len(rows[0]["status"]) if rows else 1)
    return features(rows, n)[:, c_i * NF:(c_i + 1) * NF].sum(axis=0).reshape(NL, NP)


# ---------------------------------------------------------------------------
# Estimators
# ---------------------------------------------------------------------------

def _bootstrap(per_cluster: np.ndarray, statistic, n_boot=ref.N_BOOT, seed=ref.SEED):
    point = statistic(per_cluster.sum(axis=0)[None, :])
    w = ref.bootstrap_weights(per_cluster.shape[0], n_boot, seed)
    return point, statistic(w @ per_cluster), w


def _interval(draws, alpha):
    d = np.asarray(draws, dtype=float)
    d = d[np.isfinite(d)]
    if d.size == 0:
        return None, None
    lo, hi = np.percentile(d, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def _num(x):
    return None if x is None or not np.isfinite(x) else float(x)


def contrast(cells: dict, minuend: str, subtrahend: str, mode: str = "complete", family: int = None,
             pvalue: bool = False, items: dict = None, n_boot=ref.N_BOOT, n_perm=ref.N_PERM,
             seed=ref.SEED) -> dict:
    """Paired difference minuend minus subtrahend for accuracy, balanced accuracy, macro-F1 and
    neutral share, with 95 percent cluster-bootstrap intervals. Family-adjusted intervals and the
    cluster-swap p-value are attached only to pairwise-complete rows (Codex finding 14)."""
    expected = align([cells[minuend], cells[subtrahend]], "missing_as_incorrect", items)
    rows = align([cells[minuend], cells[subtrahend]], mode, items)
    out = {"contrast": contrast_name(minuend, subtrahend), "mode": mode, "n_expected": len(expected),
           "n_pairs": len(rows), "n_excluded_missing": len(expected) - len(rows), "majority_label": "neutral"}
    if not rows:
        out.update({"note": "no pairs with a recorded response in both conditions",
                    **{f"{k}_diff": None for k in METRICS},
                    **{f"{k}_ci95_{e}": None for k in METRICS for e in ("low", "high")}})
        return out
    idx, g = ref.cluster_index([r["question"] for r in rows])
    per = ref.cluster_sums(features(rows, 2), idx, g)

    def stat(s):
        m = metric_arrays(s.reshape(s.shape[0], 2, NL, NP))
        return np.stack([m[k][:, 0] - m[k][:, 1] for k in METRICS] + [m["unsupported"][:, 0].astype(float)], axis=1)

    point, draws, _ = _bootstrap(per, stat, n_boot, seed)
    out["n_clusters"] = g
    for j, k in enumerate(METRICS):
        out[f"{k}_diff"] = _num(point[0, j])
        out[f"{k}_ci95_low"], out[f"{k}_ci95_high"] = _interval(draws[:, j], 0.05)
    out["labels_without_gold_support"] = ",".join(
        lab for lab, s in zip(LABELS, metric_arrays(confusion(rows, 0, 2))["support"]) if s == 0)
    out["draws_with_label_without_gold_support"] = int(draws[:, len(METRICS)].sum())
    out["n_boot"] = n_boot
    if family and mode == "complete":
        out["accuracy_ci_family_low"], out["accuracy_ci_family_high"] = _interval(draws[:, 0], 0.05 / family)
        out["family_alpha"] = 0.05 / family
    if pvalue and mode == "complete":
        a = [1.0 if r["status"][1] == r["gold"] else 0.0 for r in rows]
        b = [1.0 if r["status"][0] == r["gold"] else 0.0 for r in rows]
        p = ref.cluster_swap_pvalue(a, b, [r["question"] for r in rows], n_perm, seed)
        out["p_value"] = p["p_value"]
        out["p_bonferroni"] = min(1.0, p["p_value"] * (family or 1))
        out["n_perm"] = n_perm
    return out


def interaction(cells: dict, mode: str = "complete", items: dict = None, n_boot=ref.N_BOOT, seed=ref.SEED) -> dict:
    """(s2xl - s2l) - (s2x - s2b), all four conditions kept together within each cluster, with the
    neutral-share interaction and the transitions of both component changes on the common sample
    (Codex finding 15)."""
    rows = align([cells[c] for c in INTERACTION], mode, items)
    out = {"contrast": "(s2xl - s2l) - (s2x - s2b)", "mode": mode, "n_pairs": len(rows)}
    if not rows:
        out.update({"note": "no items with a recorded response in all four conditions",
                    **{f"{k}_diff": None for k in METRICS}})
        return out
    idx, g = ref.cluster_index([r["question"] for r in rows])
    per = ref.cluster_sums(features(rows, 4), idx, g)

    def stat(s):
        m = metric_arrays(s.reshape(s.shape[0], 4, NL, NP))
        return np.stack([(m[k][:, 0] - m[k][:, 1]) - (m[k][:, 2] - m[k][:, 3]) for k in METRICS]
                        + [m["unsupported"][:, 0].astype(float)], axis=1)

    point, draws, _ = _bootstrap(per, stat, n_boot, seed)
    out["n_clusters"] = g
    for j, k in enumerate(METRICS):
        out[f"{k}_diff"] = _num(point[0, j])
        out[f"{k}_ci95_low"], out[f"{k}_ci95_high"] = _interval(draws[:, j], 0.05)
    out["draws_with_label_without_gold_support"] = int(draws[:, len(METRICS)].sum())
    out["n_boot"] = n_boot
    out["component_transitions"] = {
        "s2l to s2xl": _transitions_from_rows([{**r, "status": [r["status"][1], r["status"][0]]} for r in rows]),
        "s2b to s2x": _transitions_from_rows([{**r, "status": [r["status"][3], r["status"][2]]} for r in rows]),
    }
    return out


def condition_metrics(cell: dict, items: dict = None) -> dict:
    """Metrics on recorded responses, with the missing count against the expected set and the
    missing-as-incorrect accuracy for the sensitivity line only (Codex findings 6 and 9)."""
    all_rows = align([cell], "missing_as_incorrect", items)
    recorded = [r for r in all_rows if r["status"][0] != "missing"]
    out = {"n_expected": len(all_rows), "n_recorded": len(recorded), "n_missing": len(all_rows) - len(recorded),
           "majority_label": "neutral"}
    out["n_items"] = out["n_recorded"]
    if not recorded:
        out.update({k: None for k in METRICS})
        out.update({"n_invalid": 0, "accuracy_missing_as_incorrect": 0.0 if all_rows else None,
                    "recall": {}, "precision": {}, "confusion": [], "gold_support": {}})
        return out
    cm = confusion(recorded, 0, 1)
    m = metric_arrays(cm[None])
    out["n_invalid"] = int(cm[:, PRED_COLS.index("invalid")].sum())
    for k in METRICS:
        out[k] = float(m[k][0])
    out["accuracy_missing_as_incorrect"] = float(np.trace(cm[:, :NL])) / len(all_rows)
    out["recall"] = {lab: float(v) for lab, v in zip(LABELS, m["recall"][0])}
    out["precision"] = {lab: float(v) for lab, v in zip(LABELS, m["precision"][0])}
    out["gold_support"] = {lab: int(v) for lab, v in zip(LABELS, m["support"][0])}
    out["confusion"] = cm.astype(int).tolist()
    return out


def _transitions_from_rows(rows: list) -> dict:
    """rows carry status [from, to]."""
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
            out["per_label"][b]["in"] += 1
            out["per_label"][b]["in_correct" if cb else "in_incorrect"] += 1
            out["per_label"][a]["out"] += 1
            out["per_label"][a]["out_was_correct" if ca else "out_was_incorrect"] += 1
    out["changed"] = out["gained"] + out["lost"] + out["wrong_to_other_wrong"]
    return out


def transitions(cell_from: dict, cell_to: dict, items: dict = None) -> dict:
    """Item-level decomposition between two conditions over pairwise-complete items."""
    return _transitions_from_rows(align([cell_from, cell_to], "complete", items))


def stability(rep1: dict, rep2: dict, items: dict = None, n_boot=ref.N_BOOT, seed=ref.SEED) -> dict:
    """Item agreement and accuracy spread between replicates, with cluster-bootstrap intervals
    (Codex finding 16)."""
    rows = align([rep1, rep2], "complete", items)
    out = {"n_pairs": len(rows)}
    if not rows:
        out.update({"note": "no items recorded in both replicates", "item_agreement": None, "accuracy_rep1": None,
                    "accuracy_rep2": None, "accuracy_spread": None})
        return out
    x = np.array([[float(r["status"][0] == r["status"][1]), float(r["status"][0] == r["gold"]),
                   float(r["status"][1] == r["gold"]), 1.0] for r in rows])
    idx, g = ref.cluster_index([r["question"] for r in rows])
    per = ref.cluster_sums(x, idx, g)

    def stat(s):
        return np.stack([s[:, 0] / s[:, 3], (s[:, 2] - s[:, 1]) / s[:, 3]], axis=1)

    point, draws, _ = _bootstrap(per, stat, n_boot, seed)
    s = per.sum(axis=0)
    out.update({"item_agreement": float(point[0, 0]), "accuracy_rep1": float(s[1] / s[3]),
                "accuracy_rep2": float(s[2] / s[3]), "accuracy_spread": float(point[0, 1]), "n_clusters": g,
                "n_boot": n_boot})
    out["item_agreement_ci95_low"], out["item_agreement_ci95_high"] = _interval(draws[:, 0], 0.05)
    out["accuracy_spread_ci95_low"], out["accuracy_spread_ci95_high"] = _interval(draws[:, 1], 0.05)
    return out


def drift(s2h: dict, study1_c3: dict, items: dict = None) -> dict:
    """Descriptive only: s2h on a Study 2 model versus the archived Study 1 C3 records."""
    rows = align([s2h, study1_c3], "complete", items)
    if not rows:
        return {"n_pairs": 0, "note": "no items recorded in both", "accuracy_s2h": None,
                "accuracy_study1_c3": None, "accuracy_difference": None, "item_disagreement": None}
    a = sum(1 for r in rows if r["status"][0] == r["gold"]) / len(rows)
    b = sum(1 for r in rows if r["status"][1] == r["gold"]) / len(rows)
    disagree = sum(1 for r in rows if r["status"][0] != r["status"][1])
    return {"n_pairs": len(rows), "accuracy_s2h": a, "accuracy_study1_c3": b, "accuracy_difference": a - b,
            "item_disagreement": disagree / len(rows)}


# ---------------------------------------------------------------------------
# Study 2 analysis driver
# ---------------------------------------------------------------------------

def _pooled(cells_by_context: dict, items_by_context: dict, codes) -> tuple:
    """Combine contexts into one cell per code; indices become (context number, index)."""
    pooled, items = {}, {}
    for culture, cells in cells_by_context.items():
        k = CONTEXT_ORDER.index(culture)
        for i, ident in (items_by_context.get(culture) or item_table(list(cells.values()))).items():
            items[(k, i)] = ident
        for code in codes:
            if code in cells:
                pooled.setdefault(code, {}).update({(k, i): r for i, r in cells[code].items()})
    return pooled, items


def analyse_group(cells_by_context: dict, role: str = "confirmatory", items_by_context: dict = None,
                  results_dir: Path = None, model_id: str = None, n_boot=ref.N_BOOT, n_perm=ref.N_PERM) -> dict:
    """cells_by_context: {culture: {code: {index: record}}} for replicate 1, plus key '_rep2'."""
    items_by_context = items_by_context or {}
    rep2 = cells_by_context.pop("_rep2", {})
    out = {"role": role, "stability": [], "conditions": [], "primary": [], "secondary": [], "interaction": [],
           "transitions": [], "drift": [], "pooled_exploratory": []}
    for culture in [c for c in CONTEXT_ORDER if c in cells_by_context]:
        cells, items = cells_by_context[culture], items_by_context.get(culture)
        for code in [c for c in CODES if c in cells]:
            m = condition_metrics(cells[code], items)
            m.update({"context": culture, "condition": code, "replicate": 1})
            out["conditions"].append(m)
        confirmatory_cell = role == "confirmatory" and culture in CUE_CONTEXTS
        main = PRIMARY if culture in CUE_CONTEXTS else USA_CHECK
        for a, b in main:
            if a in cells and b in cells:
                for mode in ("complete", "missing_as_incorrect"):
                    r = contrast(cells, a, b, mode, family=FAMILY_SIZE if confirmatory_cell else None,
                                 pvalue=confirmatory_cell, items=items, n_boot=n_boot, n_perm=n_perm)
                    if confirmatory_cell:
                        r.update({"context": culture, "role": role, "estimand": "primary family"})
                        out["primary"].append(r)
                    else:
                        label = ("USA content check (secondary)" if culture not in CUE_CONTEXTS
                                 else f"primary contrast on a {role} model (secondary)")
                        r.update({"context": culture, "role": role, "estimand": label})
                        out["secondary"].append(r)
                out["transitions"].append({"context": culture, "role": role, "contrast": contrast_name(a, b),
                                           **transitions(cells[b], cells[a], items)})
        for a, b in SECONDARY:
            if a in cells and b in cells:
                r = contrast(cells, a, b, "complete", items=items, n_boot=n_boot)
                r.update({"context": culture, "role": role,
                          "estimand": "anchor" if b == "s2a" else ("mismatched content" if a == "s2m"
                                                                   else "wrapper rebuild")})
                out["secondary"].append(r)
                out["transitions"].append({"context": culture, "role": role, "contrast": contrast_name(a, b),
                                           **transitions(cells[b], cells[a], items)})
        if all(c in cells for c in INTERACTION):
            r = interaction(cells, items=items, n_boot=n_boot)
            r.update({"context": culture, "role": role})
            out["interaction"].append(r)
        for code in FACTORIAL:
            if code in cells and code in rep2.get(culture, {}):
                s = stability(cells[code], rep2[culture][code], items, n_boot)
                s.update({"context": culture, "condition": code, "role": role})
                out["stability"].append(s)
                m = condition_metrics(rep2[culture][code], items)
                m.update({"context": culture, "condition": code, "replicate": 2})
                out["conditions"].append(m)
        if results_dir is not None and model_id and "s2h" in cells:
            folder = model_id.replace("/", "--").replace(":", "-")
            if folder in STUDY1_FOLDERS:
                d = drift(cells["s2h"], load_study1(results_dir, folder, culture, 3), items)
                d.update({"context": culture, "study1_folder": folder, "role": role,
                          "estimand": "direct drift comparison" if role == "continuity" else "drift"})
                out["drift"].append(d)
    cue = {c: v for c, v in cells_by_context.items() if c in CUE_CONTEXTS and all(k in v for k in FACTORIAL)}
    if len(cue) > 1:
        pooled, items = _pooled(cue, items_by_context, CODES)
        for a, b in PRIMARY + SECONDARY:
            if pooled.get(a) and pooled.get(b):
                r = contrast(pooled, a, b, "complete", items=items, n_boot=n_boot)
                r.update({"context": "pooled (exploratory): " + ", ".join(cue), "role": role})
                out["pooled_exploratory"].append(r)
    return out


def role_of(model_id: str, manifest: dict = None) -> str:
    if manifest and manifest.get("role"):
        return manifest["role"]
    import study2_config as s2cfg
    return (s2cfg.MODELS.get(model_id) or {}).get("role") or "unassigned"


def write_csv(path: Path, rows: list, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = fields or list(dict.fromkeys(k for r in rows for k in r if not isinstance(r[k], (dict, list))))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})


TABLES = ("stability", "conditions", "primary", "secondary", "interaction", "transitions", "drift",
          "pooled_exploratory")


def check_missing_gate(cells: dict, manifests: dict, items_by_context: dict):
    """Refuse a cell with more than 4 missing items unless its manifest records the resume pass
    (PI ruling on Codex finding 7)."""
    for (run_id, model_id, culture, code, rep), cell in cells.items():
        items = items_by_context[culture]
        missing = sum(1 for i in items if status_of(cell.get(i)) == "missing")
        if missing > RERUN_THRESHOLD:
            key = f"{culture}|{code}|rep{rep}"
            done = (((manifests.get(run_id) or {}).get("cells") or {}).get(key) or {}).get("resume_pass", {}).get("done")
            if not done:
                raise AnalysisRefused(
                    f"Refused: {model_id} {key} has {missing} missing items of {len(items)} and the run manifest "
                    f"records no resume pass for it. Run the same run_study2.py command again (resume) first.")


def analyse_study(study_id: str, runs_root: Path, out_dir: Path, results_dir: Path, data_dir: Path = None,
                  n_boot=ref.N_BOOT, n_perm=ref.N_PERM) -> dict:
    data_dir = Path(data_dir) if data_dir else REPO_ROOT / "data"
    cells = load_study2(runs_root, study_id)
    manifests = load_manifests(runs_root, study_id)
    items_by_context = {}
    for (run_id, _, culture, _, _) in cells:
        if culture not in items_by_context:
            sha = (((manifests.get(run_id) or {}).get("data_files") or {}).get(culture) or {}).get("sha256")
            items_by_context[culture] = load_items(data_dir, culture, sha)
    check_missing_gate(cells, manifests, items_by_context)
    groups = {}
    for (run_id, model_id, culture, code, rep), cell in cells.items():
        g = groups.setdefault((run_id, model_id), {})
        target = g if rep == 1 else g.setdefault("_rep2", {})
        target.setdefault(culture, {})[code] = cell
    report = {"study_id": study_id, "method": ref.METHOD_ID,
              "resampling": {"n_boot": n_boot, "n_perm": n_perm, "seed": ref.SEED}, "groups": []}
    for (run_id, model_id), g in sorted(groups.items(), key=lambda kv: (ROLE_ORDER.index(
            role_of(kv[0][1], manifests.get(kv[0][0]))) if role_of(kv[0][1], manifests.get(kv[0][0])) in ROLE_ORDER
            else 9, kv[0])):
        role = role_of(model_id, manifests.get(run_id))
        res = analyse_group(g, role, items_by_context, results_dir, model_id, n_boot, n_perm)
        res.update({"run_id": run_id, "model_id": model_id})
        report["groups"].append(res)
    write_outputs(report, out_dir)
    return report


def write_outputs(report: dict, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for table in TABLES:
        rows = [dict(r, run_id=g["run_id"], model_id=g["model_id"], role=g["role"])
                for g in report["groups"] for r in g[table]]
        write_csv(out_dir / f"{table}.csv", rows)
    (out_dir / "summary.md").write_text(summary_markdown(report), encoding="utf-8")
    (out_dir / "SCENARIO_TABLE.md").write_text(scenario_table(report), encoding="utf-8")


def fmt_pp(x):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:+.2f}"


def _ci(r, k="accuracy"):
    return f"{fmt_pp(r.get(f'{k}_ci95_low'))} to {fmt_pp(r.get(f'{k}_ci95_high'))}"


def summary_markdown(report: dict) -> str:
    rs = report.get("resampling", {})
    lines = [f"# Study 2 summary: {report['study_id']}", "",
             f"Resampling actually used for these tables: cluster bootstrap with {rs.get('n_boot')} resamples and "
             f"cluster-swap permutation with {rs.get('n_perm')} assignments, seed {rs.get('seed')} "
             f"({'the registered counts' if (rs.get('n_boot'), rs.get('n_perm')) == (ref.N_BOOT, ref.N_PERM) else 'NOT the registered 10,000 and 19,999'}). "
             f"Differences in percentage points. Primary family: confirmatory models, five cue contexts, "
             f"{', '.join(contrast_name(a, b) for a, b in PRIMARY)}; accuracy; replicate 1; two-sided; Bonferroni "
             f"over {FAMILY_SIZE}. Every other row is secondary and carries no p-value. A non-significant contrast "
             "is not evidence of no effect.", ""]
    for role in ROLE_ORDER:
        for g in [g for g in report["groups"] if g["role"] == role]:
            lines += [f"## {g['model_id']} ({role}, run {g['run_id']})", ""]
            if role == "generalisation" and g["stability"]:
                lines += ["Replicate agreement (shown first for models at the provider default sampling):", "",
                          "| context | condition | items | agreement | 95% CI | spread | 95% CI |", "|---|---|---|---|---|---|---|"]
                for s in g["stability"]:
                    lines.append(f"| {s['context']} | {s['condition']} | {s['n_pairs']} | {fmt_pp(s.get('item_agreement'))} | "
                                 f"{fmt_pp(s.get('item_agreement_ci95_low'))} to {fmt_pp(s.get('item_agreement_ci95_high'))} | "
                                 f"{fmt_pp(s.get('accuracy_spread'))} | {fmt_pp(s.get('accuracy_spread_ci95_low'))} to "
                                 f"{fmt_pp(s.get('accuracy_spread_ci95_high'))} |")
                lines.append("")
            if g["primary"]:
                lines += ["| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | "
                          "missing as incorrect |", "|---|---|---|---|---|---|---|---|---|"]
                sens = {(r["context"], r["contrast"]): r for r in g["primary"] if r["mode"] == "missing_as_incorrect"}
                for r in [r for r in g["primary"] if r["mode"] == "complete"]:
                    s = sens.get((r["context"], r["contrast"]))
                    p = f"{r['p_value']:.4f}" if r.get("p_value") is not None else "n/a"
                    pb = f"{r['p_bonferroni']:.4f}" if r.get("p_bonferroni") is not None else "n/a"
                    lines.append(f"| {r['context']} | {r['contrast']} | {fmt_pp(r['accuracy_diff'])} | {_ci(r)} | "
                                 f"{fmt_pp(r.get('accuracy_ci_family_low'))} to {fmt_pp(r.get('accuracy_ci_family_high'))} | "
                                 f"{p} | {pb} | {r['n_pairs']} | {fmt_pp(s['accuracy_diff']) if s else 'n/a'} |")
                lines.append("")
            sec = [r for r in g["secondary"] if r["mode"] == "complete"]
            if sec:
                lines += ["| context | estimand | contrast | accuracy diff | 95% CI | pairs |", "|---|---|---|---|---|---|"]
                for r in sec:
                    lines.append(f"| {r['context']} | {r['estimand']} | {r['contrast']} | {fmt_pp(r['accuracy_diff'])} | "
                                 f"{_ci(r)} | {r['n_pairs']} |")
                lines.append("")
            over = [f"{m['context']} {m['condition']} rep{m['replicate']}: {m['n_missing']} missing"
                    for m in g["conditions"] if m["n_missing"] > 0]
            if over:
                lines += ["Missing items (against the archived rows): " + "; ".join(over), ""]
    return "\n".join(lines)


def scenario_table(report: dict) -> str:
    """Observed patterns for each competing scenario (protocol Section 4.6), per model, grouped by role.
    Numbers and criterion checks only; no verdict sentence."""
    def excl(r):
        lo, hi = r.get("accuracy_ci95_low"), r.get("accuracy_ci95_high")
        return None if lo is None else (lo > 0 or hi < 0)

    def yn(x):
        return "n/a" if x is None else ("yes" if x else "no")

    lines = ["# Scenario table", "", f"Study {report['study_id']}. For each competing scenario of protocol Section 4.6, "
             "the criteria with the observed numbers (accuracy differences in percentage points, 95% cluster-bootstrap "
             "intervals) and whether each criterion holds. Grouped by role; no verdict is given.", ""]
    for role in ROLE_ORDER:
        for g in [g for g in report["groups"] if g["role"] == role]:
            # The run id names the group: two reasoning arms of one model are two runs (Study 2b merge note 5).
            lines += [f"## {g['model_id']} ({role}, run {g['run_id']})", ""]
            rows = {(r["context"], r["contrast"]): r for r in g["primary"] + g["secondary"] if r["mode"] == "complete"}
            inter = {r["context"]: r for r in g["interaction"]}
            for culture in [c for c in CONTEXT_ORDER if any(k[0] == c for k in rows)]:
                x_b, l_b, xl_x = rows.get((culture, "s2x - s2b")), rows.get((culture, "s2l - s2b")), rows.get((culture, "s2xl - s2x"))
                x_m, m_b = rows.get((culture, "s2x - s2m")), rows.get((culture, "s2m - s2b"))
                cond = {m["condition"]: m for m in g["conditions"] if m["context"] == culture and m["replicate"] == 1}
                xl_b = (cond["s2xl"]["accuracy"] - cond["s2b"]["accuracy"]
                        if "s2xl" in cond and "s2b" in cond and cond["s2xl"]["accuracy"] is not None
                        and cond["s2b"]["accuracy"] is not None else None)
                lines += [f"### {culture}", "", "| scenario | criterion | observed | holds |", "|---|---|---|---|"]
                if x_b:
                    lines.append(f"| matched content helps | s2x - s2b positive, interval excludes zero | "
                                 f"{fmt_pp(x_b['accuracy_diff'])} ({_ci(x_b)}) | {yn(excl(x_b) and x_b['accuracy_diff'] > 0)} |")
                    lines.append(f"| matched content helps | balanced accuracy s2x - s2b not falling | "
                                 f"{fmt_pp(x_b['balanced_accuracy_diff'])} ({_ci(x_b, 'balanced_accuracy')}) | "
                                 f"{yn(None if x_b['balanced_accuracy_diff'] is None else x_b['balanced_accuracy_diff'] >= 0)} |")
                if x_m:
                    lines.append(f"| matched content helps | s2x - s2m positive, interval excludes zero | "
                                 f"{fmt_pp(x_m['accuracy_diff'])} ({_ci(x_m)}) | {yn(excl(x_m) and x_m['accuracy_diff'] > 0)} |")
                if x_b and m_b and x_m:
                    lines.append(f"| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m "
                                 f"interval spans zero | {fmt_pp(x_b['accuracy_diff'])}; {fmt_pp(m_b['accuracy_diff'])}; "
                                 f"{_ci(x_m)} | {yn(x_b['accuracy_diff'] > 0 and m_b['accuracy_diff'] > 0 and excl(x_m) is False)} |")
                if l_b:
                    lines.append(f"| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition "
                                 f"accuracies); s2x - s2b near zero | {fmt_pp(l_b['accuracy_diff'])} vs {fmt_pp(xl_b)}; "
                                 f"s2x - s2b {fmt_pp(x_b['accuracy_diff']) if x_b else 'n/a'} | see numbers |")
                    shares = "; ".join(f"{r['contrast']} {fmt_pp(r['neutral_share_diff'])}"
                                       for r in (x_b, l_b, xl_x) if r)
                    lines.append(f"| cues account for most of the change | neutral share change where cues are added "
                                 f"vs where content is added | {shares} | see numbers |")
                if culture in inter:
                    i = inter[culture]
                    lines.append(f"| content and cues interact | interaction interval excludes zero | "
                                 f"{fmt_pp(i['accuracy_diff'])} ({_ci(i)}) | {yn(excl(i))} |")
                prim = [r for r in (x_b, l_b, xl_x, x_m) if r]
                lines.append(f"| nothing detectable | every primary-contrast interval spans zero | "
                             f"{len(prim)} contrasts | {yn(all(excl(r) is False for r in prim) if prim else None)} |")
                lines.append("")
    lines += ["Model-dependent: compare the blocks above across models of the same role.", ""]
    return "\n".join(lines)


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
             "published value, with the absolute difference. Accepted by the PI at Checkpoint 1 (CP1 reply "
             "Section 2; protocol 1.2 Section 4.3): every later re-run must give the published point estimates "
             "and counts and exactly these intervals and p-values (recorded in STUDY1_REPRODUCTION.json); "
             "anything else is a stop.", "",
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
            # The computed p is a permutation p-value, (1 + exceedances) / (19,999 + 1), printed exactly with five
            # decimals (0.00505, not 0.0050; UI merge note line 70); the published value as published.
            lines.append(f"| {name}, cluster-swap p | {pub['p']:.4f} | {c['p']:.5f} | computed vs published "
                         f"(difference {abs(c['p'] - pub['p']):.5f}) |")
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


REPRODUCTION_RECORD = REPO_ROOT / "analysis_study2" / "STUDY1_REPRODUCTION.json"


def check_reproduction(rep: dict, record_path: Path = REPRODUCTION_RECORD) -> list:
    """Differences between a re-run and the accepted record (CP1 reply Section 2); empty means equal."""
    record = json.loads(Path(record_path).read_text(encoding="utf-8"))
    current = json.loads(json.dumps(rep))
    return [k for k in sorted(set(record) | set(current)) if record.get(k) != current.get(k)]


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
                     "s2x n_missing": 10, "s2x accuracy on recorded responses": 230 / 390}},
}


def validate_synthetic(out_dir: Path, n_boot=ref.N_BOOT, n_perm=ref.N_PERM) -> list:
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
            elif key.endswith("recorded responses"):
                computed = condition_metrics(cells["s2x"])["accuracy"]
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
             "items, cell accuracy on the 390 recorded responses, sensitivity line with missing counted as "
             "incorrect). These records never pass through the file loader, which refuses synthetic data. "
             f"Resampling used: {n_boot} bootstrap resamples, {n_perm} permutation assignments, seed {ref.SEED}.", "",
             "| case | quantity | expected | computed | match |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['case']} | {r['quantity']} | {r['expected']:.6f} | {r['computed']:.6f} | "
                     f"{'yes' if r['match'] else 'NO'} |")
    (out_dir / "EXPECTED_VS_COMPUTED.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Full tables for a synthetic two-context confirmatory group, so that the figure and report scripts
    # can be exercised offline. Labelled synthetic; never Study 2 results.
    group = {"german": synthetic_cells(thresholds=SYNTHETIC_CASES["A_main_effects_no_interaction"]["thresholds"],
                                       context="synthetic-a"),
             "spanish": synthetic_cells(thresholds=SYNTHETIC_CASES["B_interaction"]["thresholds"],
                                        context="synthetic-b")}
    res = analyse_group(group, "confirmatory", n_boot=n_boot, n_perm=n_perm)
    res.update({"run_id": "synthetic", "model_id": "synthetic/model"})
    report = {"study_id": "SYNTHETIC-VALIDATION", "method": ref.METHOD_ID,
              "resampling": {"n_boot": n_boot, "n_perm": n_perm, "seed": ref.SEED}, "groups": [res]}
    write_outputs(report, out_dir / "tables")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emometria Study 2 analysis (offline)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reproduce-study1")
    r.add_argument("--results-dir", default=str(REPO_ROOT / "results"))
    r.add_argument("--check", action="store_true", help="compare with the accepted record; exit 1 on any difference")
    sub.add_parser("validate-synthetic")
    a = sub.add_parser("analyse")
    a.add_argument("--study-id", required=True)
    a.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    a.add_argument("--results-dir", default=str(REPO_ROOT / "results"))
    a.add_argument("--data-dir", default=str(REPO_ROOT / "data"))
    a.add_argument("--out-dir", default=None)
    args = ap.parse_args(argv)
    if args.cmd == "reproduce-study1":
        from study2_guard import verify_study1_manifest
        problems = verify_study1_manifest(REPO_ROOT, Path(args.results_dir))
        if problems:
            print("Refused: the Study 1 archive does not match study1_manifest.json: " + "; ".join(problems[:5]))
            return 2
        rep = reproduce_study1(Path(args.results_dir))
        if args.check:
            diff = check_reproduction(rep)
            if diff:
                print("STOP: the Study 1 reproduction differs from the accepted record in: " + ", ".join(diff))
                return 1
            print("Study 1 reproduction equals the accepted record exactly.")
            return 0
        out = REPO_ROOT / "analysis_study2" / "STUDY1_REPRODUCTION.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(reproduction_markdown(rep, Path(args.results_dir).relative_to(REPO_ROOT)
                                             if Path(args.results_dir).is_relative_to(REPO_ROOT)
                                             else Path(args.results_dir)), encoding="utf-8")
        REPRODUCTION_RECORD.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out} and {REPRODUCTION_RECORD.name}")
        return 0
    if args.cmd == "validate-synthetic":
        rows = validate_synthetic(REPO_ROOT / "analysis_study2" / "_synthetic_validation")
        bad = [r for r in rows if not r["match"]]
        print(f"{len(rows) - len(bad)} of {len(rows)} synthetic checks match.")
        return 1 if bad else 0
    try:
        out_dir = Path(args.out_dir) if args.out_dir else REPO_ROOT / "analysis_study2" / args.study_id
        analyse_study(args.study_id, Path(args.runs_root), out_dir, Path(args.results_dir), Path(args.data_dir))
    except AnalysisRefused as e:
        print(str(e))
        return 2
    print(f"Wrote {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
