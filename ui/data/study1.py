"""
Study 1 results for the Results screen, Overview tab (specification Section 6.4).

The headline contrasts are computed from the records with tools/study1_reference.py
exactly as analysis_study2/STUDY1_REPRODUCTION.md does: through
study2_analysis.reproduce_study1 (seed 42). The result is cached next to the data
hash. Nothing here writes into the results folder.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ui import format as F

from ui.data import APP_DIR
from ui.data.contexts import model_display_name

STUDY1_FOLDERS = ("anthropic--claude-opus-4.6", "openai--gpt-4o", "google--gemini-3-flash-preview")
CULTURES = ("english", "german", "arabic", "amharic", "hindi", "spanish")
RECORD = APP_DIR / "analysis_study2" / "STUDY1_REPRODUCTION.json"
MANIFEST = APP_DIR / "study1_manifest.json"


def is_archive(results_dir) -> bool:
    """True when the folder holds the three Study 1 model folders."""
    root = Path(results_dir)
    return root.is_dir() and all((root / f).is_dir() for f in STUDY1_FOLDERS)


def model_folders(root) -> list:
    """Model folders of a results source that hold at least one result file, in a stable order."""
    root = Path(root)
    if not root.is_dir():
        return []
    found = [d.name for d in root.iterdir() if d.is_dir() and any(d.glob("*_condition*.json"))]
    order = {f: i for i, f in enumerate(STUDY1_FOLDERS)}
    return sorted(found, key=lambda f: (order.get(f, 99), f))


def data_hash(results_dir) -> str:
    """sha256 over the relative path and sha256 of every result file of the source, in sorted order."""
    from study2_guard import sha256_file
    root = Path(results_dir)
    lines = []
    for f in sorted(root.glob("*/*_condition*.json")):
        lines.append(f"{f.parent.name}/{f.name} {sha256_file(f)}")
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def manifest_matches(results_dir) -> bool:
    """True when the 72 archive files equal study1_manifest.json (study2_guard.verify_study1_manifest)."""
    from study2_guard import verify_study1_manifest
    problems = verify_study1_manifest(APP_DIR, Path(results_dir))
    return not [p for p in problems if p.startswith(("missing: results/", "hash changed: results/"))]


def compute_headlines(results_dir) -> dict:
    """The reproduction quantities, computed as study2_analysis reproduce-study1 does."""
    import study2_analysis
    rep = study2_analysis.reproduce_study1(Path(results_dir))
    return json.loads(json.dumps(rep))  # tuples to lists, as in STUDY1_REPRODUCTION.json


def headlines(results_dir, cache_dir=None, progress=None) -> dict:
    """{"values": reproduction dict, "hash": data hash, "cached": bool}."""
    if progress:
        progress("Checking the archive files")
    h = data_hash(results_dir)
    cache = Path(cache_dir) / f"study1_headlines_{h}.json" if cache_dir else None
    if cache and cache.is_file():
        try:
            return {"values": json.loads(cache.read_text(encoding="utf-8")), "hash": h, "cached": True}
        except ValueError:
            pass
    if progress:
        progress("Calculating intervals and the permutation test (10,000 and 19,999 resamples)")
    values = compute_headlines(results_dir)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(values, indent=2) + "\n", encoding="utf-8")
    return {"values": values, "hash": h, "cached": False}


def accepted_record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.is_file() else {}


HEADLINES = (
    ("pooled C3 - C2", "All contexts, rich prompt against country label", None, "All contexts, C3 vs C2"),
    ("Germany C4 - C1", "Germany, cited prompt against no context", "germany", "Germany, C4 vs C1"),
    ("Mexico C4 - C1", "Mexico, cited prompt against no context", "mexico", "Mexico, C4 vs C1"),
)


def headline_texts(values: dict) -> list:
    """Display strings of the three headline findings (what the Overview band shows)."""
    out = []
    for key, caption, flag, short in HEADLINES:
        v = values[key]
        est, lo, hi = v["estimate"], v["ci"][0], v["ci"][1]
        line = f"95% interval {F.interval(lo, hi)}"
        if "p" in v:
            line += f", {F.perm_p(v['p'])}"   # a permutation p, exactly as its fraction gives it (round 3, A2)
        out.append({"key": key, "caption": caption, "flag": flag, "short": short,
                    "estimate": est, "figure": F.points(est, unit=False), "interval": line, "lo": lo, "hi": hi,
                    "p": v.get("p"), "p_text": F.perm_p(v["p"]) if "p" in v else None,
                    "with_interval": F.points_with_interval(est, lo, hi)})
    return out


def _load(results_dir, folder, culture, k):
    import study2_analysis
    return study2_analysis.load_study1(Path(results_dir), folder, culture, k)


def germany_neutral(results_dir, folders=STUDY1_FOLDERS) -> dict:
    """Germany, C2 then C3, pooled over the models: neutral predictions and what changed.

    Every scenario pair is one scenario of one model, answered in C2 and in C3.

    Correct-answer account (each pair whose correctness changed is in exactly one line; the lines add up to net):
      new_correct: wrong in C2, correct in C3 with a new neutral answer (predicted neutral in C3, not in C2).
      gain_other:  wrong in C2, correct in C3 with an answer other than a new neutral answer.
      lost_other:  correct in C2 on an emotion other than neutral (gold not neutral), wrong in C3.
      lost_neutral: correct in C2 on neutral (gold neutral), wrong in C3.
      net: correct answers in C3 minus correct answers in C2 = new_correct + gain_other - lost_other - lost_neutral.
    Neutral-answer account (neutral_c2 + new_correct + new_wrong - left_neutral = neutral_c3):
      new_wrong: predicted neutral in C3 but not in C2, and wrong in C3.
      left_neutral: predicted neutral in C2 but not in C3.
    """
    n = neutral2 = neutral3 = new_correct = new_wrong = lost_other = c2 = c3 = 0
    gain_other = lost_neutral = left_neutral = 0
    for f in folders:
        a, b = _load(results_dir, f, "german", 2), _load(results_dir, f, "german", 3)
        for i in sorted(a):
            x, y = a[i], b[i]
            n += 1
            px, py = x.get("predicted_emotion"), y.get("predicted_emotion")
            neutral2 += px == "neutral"
            neutral3 += py == "neutral"
            c2 += bool(x["correct"])
            c3 += bool(y["correct"])
            if py == "neutral" and px != "neutral":
                if y["correct"]:
                    new_correct += 1
                else:
                    new_wrong += 1
            if x["correct"] and x.get("gold_emotion") != "neutral" and not y["correct"]:
                lost_other += 1
            if x["correct"] and x.get("gold_emotion") == "neutral" and not y["correct"]:
                lost_neutral += 1
            if not x["correct"] and y["correct"] and not (py == "neutral" and px != "neutral"):
                gain_other += 1
            if px == "neutral" and py != "neutral":
                left_neutral += 1
    return {"n": n, "neutral_c2": neutral2, "neutral_c3": neutral3, "new_correct": new_correct,
            "new_wrong": new_wrong, "lost_other": lost_other, "net": c3 - c2, "gain_other": gain_other,
            "lost_neutral": lost_neutral, "left_neutral": left_neutral, "correct_c2": c2, "correct_c3": c3}


def germany_accounts(g: dict) -> dict:
    """The two accounts of the Germany card, each adding up (round 2, G1)."""
    correct = [("Wrong in C2, correct in C3 with a new neutral answer", g["new_correct"]),
               ("Wrong in C2, correct in C3 with another answer", g["gain_other"]),
               ("Correct in C2 on an emotion other than neutral, wrong in C3", -g["lost_other"]),
               ("Correct in C2 on neutral, wrong in C3", -g["lost_neutral"])]
    neutral = [("Neutral answers in C2", g["neutral_c2"]),
               ("New neutral answers in C3 that were correct", g["new_correct"]),
               ("New neutral answers in C3 that were wrong", g["new_wrong"]),
               ("Neutral answers in C2 that were not neutral in C3", -g["left_neutral"])]
    assert sum(v for _, v in correct) == g["net"], "the correct-answer account does not add up"
    assert sum(v for _, v in neutral) == g["neutral_c3"], "the neutral-answer account does not add up"
    return {"correct": correct, "net": g["net"], "neutral": neutral, "neutral_c3": g["neutral_c3"]}


def accuracy_table(root, folders=None) -> dict:
    """Correct answers per model and condition, pooled over contexts, with an all-models row."""
    from run_experiment import read_json
    root = Path(root)
    folders = folders or model_folders(root)
    rows = []
    totals = {k: [0, 0] for k in (1, 2, 3, 4)}
    for f in folders:
        cells = {}
        for k in (1, 2, 3, 4):
            correct = total = 0
            for c in CULTURES:
                p = root / f / f"{c}_condition{k}.json"
                if p.is_file():
                    recs = read_json(p)
                    correct += sum(1 for r in recs if r.get("correct"))
                    total += len(recs)
            cells[k] = (correct, total)
            totals[k][0] += correct
            totals[k][1] += total
        rows.append({"folder": f, "name": model_display_name(f), "cells": cells})
    pooled = {k: tuple(v) for k, v in totals.items()}
    n_records = sum(t for _, t in pooled.values())
    return {"rows": rows, "pooled": pooled, "records": n_records}


def archive_size(results_dir) -> dict:
    """Predictions, models and contexts in the archive, counted from the files."""
    from run_experiment import read_json
    root = Path(results_dir)
    folders = model_folders(root)
    n, contexts = 0, set()
    for f in folders:
        for p in (root / f).glob("*_condition*.json"):
            contexts.add(p.name.split("_condition")[0])
            try:
                n += len(read_json(p))
            except (OSError, ValueError):
                continue
    return {"predictions": n, "models": len(folders), "contexts": len(contexts)}
