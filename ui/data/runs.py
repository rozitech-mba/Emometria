"""
Run state from the result files (specification Section 6.3).

A cell is one context and one condition. Its count is the number of records in
its result file, which is exactly what the 1.0.0 resume logic uses as the next
start index (run_experiment.py and app.py _run_experiment); its total is the
number of scenarios in the context's data file.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from run_experiment import CULTURES, CONDITIONS, model_subdir, read_json

from ui.data.contexts import CONTEXTS


def data_counts(data_dir) -> dict:
    """{culture: number of scenarios} for every data file present."""
    out = {}
    for key, info in CULTURES.items():
        f = Path(data_dir) / info["file"]
        if f.is_file():
            try:
                out[key] = len(read_json(f))
            except (OSError, ValueError):
                continue
    return out


def cell_count(result_file: Path) -> int:
    """Records already saved in a result file (the 1.0.0 resume start index)."""
    if not Path(result_file).is_file():
        return 0
    try:
        return len(read_json(Path(result_file)))
    except (OSError, ValueError):
        return 0


def invalid_count(result_file: Path) -> int:
    if not Path(result_file).is_file():
        return 0
    try:
        return sum(1 for r in read_json(Path(result_file)) if not r.get("valid", False))
    except (OSError, ValueError):
        return 0


def model_folder(output_dir, model: str) -> Path:
    return Path(output_dir) / model_subdir(model)


def cell_state(count: int, total: int, running: bool = False, failed: bool = False) -> str:
    """One of Done, Running, Queued, Incomplete, Failed (always a word, never colour alone)."""
    if failed:
        return "Failed"
    if running:
        return "Running"
    if total and count >= total:
        return "Done"
    if count == 0:
        return "Queued"
    return "Incomplete"


def cell_matrix(output_dir, model: str, data_dir, cultures=None, conditions=None,
                running=None, failed=()) -> list:
    """Rows of the cell matrix: [{"key", "country", "language", "flag", "cells": [...]}]."""
    folder = model_folder(output_dir, model)
    totals = data_counts(data_dir)
    cultures = cultures or [c["key"] for c in CONTEXTS]
    conditions = conditions or list(CONDITIONS)
    rows = []
    for ctx in CONTEXTS:
        if ctx["key"] not in cultures:
            continue
        cells = []
        for k in conditions:
            n = cell_count(folder / f"{ctx['key']}_condition{k}.json")
            total = totals.get(ctx["key"], 0)
            is_running = running == (ctx["key"], k)
            state = cell_state(n, total, is_running, (ctx["key"], k) in set(failed))
            cells.append({"condition": k, "count": n, "total": total, "state": state,
                          "fraction": (min(n, total) / total) if total else 0.0})
        rows.append({"key": ctx["key"], "country": ctx["country"], "language": ctx["language"],
                     "flag": ctx["flag"], "cells": cells})
    return rows


def plan(output_dir, model: str, data_dir, cultures, conditions, max_items=None, overwrite=False,
         rerun_invalid=False) -> dict:
    """Calls planned and already done for a run selection, counted as the 1.0.0 runner counts its work.

    Returns {"planned", "already", "remaining", "cells": [(culture, condition)], "files": [Path]}.
    """
    folder = model_folder(output_dir, model)
    totals = data_counts(data_dir)
    planned = already = remaining = 0
    cells, files = [], []
    for culture in cultures:
        if culture not in totals:
            continue
        n = totals[culture]
        for k in conditions:
            f = folder / f"{culture}_condition{k}.json"
            cells.append((culture, k))
            if rerun_invalid:
                if f.is_file():
                    inv = invalid_count(f)
                    planned += inv
                    remaining += inv
                    if inv:
                        files.append(f)
                continue
            existing = 0 if overwrite else min(cell_count(f), n)
            todo = max(0, n - existing)
            if max_items is not None:
                todo = min(todo, max_items)
            already += existing
            planned += existing + todo
            remaining += todo
            if f.is_file():
                files.append(f)
    return {"planned": planned, "already": already, "remaining": remaining, "cells": cells, "files": files}


def latest_run_complete(output_dir, model: str, data_dir) -> bool:
    """Every cell of the model's run folder that has a file is complete, and there is at least one."""
    folder = model_folder(output_dir, model)
    totals = data_counts(data_dir)
    files = sorted(folder.glob("*_condition*.json")) if folder.is_dir() else []
    if not files:
        return False
    for f in files:
        culture = f.name.split("_condition")[0]
        if culture in totals and cell_count(f) < totals[culture]:
            return False
    return True


def run_folders(output_dir) -> list:
    """Model folders under the runs folder that hold at least one result file, newest first."""
    root = Path(output_dir)
    if not root.is_dir():
        return []
    found = []
    for d in root.iterdir():
        if d.is_dir():
            files = list(d.glob("*_condition*.json"))
            if files:
                found.append((max(f.stat().st_mtime for f in files), d))
    return [d for _, d in sorted(found, key=lambda x: (-x[0], x[1].name))]


def results_last_change(folders) -> float:
    """Latest modification time of any result file under the given folders (0 when none)."""
    latest = 0.0
    for folder in folders:
        root = Path(folder)
        if not root.is_dir():
            continue
        for dirpath, _, names in os.walk(root):
            for name in names:
                if name.endswith(".json"):
                    try:
                        latest = max(latest, os.stat(os.path.join(dirpath, name)).st_mtime)
                    except OSError:
                        continue
    return latest


def write_json(path: Path, records: list) -> None:
    """Same format as 1.0.0 (indent 2, UTF-8, no ASCII escaping)."""
    Path(path).write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")


PRACTICE_LABEL = "Practice run, no model was called"


_practice_cache = {}


def is_practice_folder(folder) -> bool:
    """E3: a run folder whose records all come from a dry run (predicted label DRYRUN, no tokens)."""
    files = sorted(Path(folder).glob("*_condition*.json")) if Path(folder).is_dir() else []
    key = (str(folder), tuple((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files))
    if key not in _practice_cache:
        _practice_cache.clear()
        _practice_cache[key] = _is_practice(files)
    return _practice_cache[key]


def _is_practice(files) -> bool:
    seen = False
    for f in files:
        try:
            recs = read_json(f)
        except (OSError, ValueError):
            continue
        for r in recs:
            seen = True
            if r.get("predicted_emotion") != "DRYRUN":
                return False
    return seen
