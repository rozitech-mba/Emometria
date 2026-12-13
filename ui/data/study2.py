"""
Study 2, read only (specification Sections 6.4 and 6.5).

Everything comes from files: docs/STUDY2_FREEZE.md, docs/STUDY2_PREREGISTRATION.md,
study2_runs/S2-2026/PROGRESS.md, study2_config.py, prompts/study2/PROMPT_MANIFEST.json,
prompts/study2/CUE_DOSE.md and the tables that study2_analysis.py writes under
analysis_study2/S2-2026/. Nothing here computes a result. A missing file is
reported by name; no file is ever created.
"""

from __future__ import annotations

import csv
import importlib.util
import re
from pathlib import Path

from ui.data import APP_DIR

STUDY_ID = "S2-2026"
FREEZE = Path("docs/STUDY2_FREEZE.md")
PREREG = Path("docs/STUDY2_PREREGISTRATION.md")
PROGRESS = Path(f"study2_runs/{STUDY_ID}/PROGRESS.md")
ANALYSIS = Path(f"analysis_study2/{STUDY_ID}")
CUE_DOSE = Path("prompts/study2/CUE_DOSE.md")

# C5: the primary confirmatory family exactly as registered: the names and order of the registration
# (docs/STUDY2_PREREGISTRATION.md, Section 8, line 103) and the descriptions of protocol Section 4.3
# (docs/STUDY2_PROTOCOL.md, lines 119 to 122).
FAMILY_TITLE = "Primary confirmatory family"
FAMILY_SCOPE = ("Per cue context (Germany, UAE, Ethiopia, India, Mexico) and per confirmatory model, replicate 1, "
                "accuracy, two-sided, Bonferroni over four contrasts.")
FAMILY_SOURCE = "Registration Section 8; protocol Section 4.3"
QUESTIONS = (
    ("s2x - s2b", "S2-X minus S2-B", "cultural content without cues versus the matched base (the first question)."),
    ("s2l - s2b", "S2-L minus S2-B", "label cues alone versus the matched base."),
    ("s2xl - s2x", "S2-XL minus S2-X", "what adding cues to content changes."),
    ("s2x - s2m", "S2-X minus S2-M", "matched versus mismatched cultural content (whether a content effect is "
                                     "specific to the right cultural exposition)."),
)

CONDITION_CARDS = (
    ("s2a", "S2-A", "Anchor", "REFERENCE", (("Wrapper", "on"), ("Country", "off"), ("Content", "off"), ("Cues", "off"))),
    ("s2b", "S2-B", "Matched base", "CORE 2 x 2", (("Wrapper", "on"), ("Country", "on"), ("Content", "off"), ("Cues", "off"))),
    ("s2x", "S2-X", "Content only", "CORE 2 x 2", (("Wrapper", "on"), ("Country", "on"), ("Content", "on"), ("Cues", "off"))),
    ("s2l", "S2-L", "Cues only", "CORE 2 x 2", (("Wrapper", "on"), ("Country", "on"), ("Content", "off"), ("Cues", "on"))),
    ("s2xl", "S2-XL", "Content and cues", "CORE 2 x 2", (("Wrapper", "on"), ("Country", "on"), ("Content", "on"), ("Cues", "on"))),
    ("s2m", "S2-M", "Mismatched content", "CONTROL", (("Wrapper", "on"), ("Country", "on"), ("Content", "other"), ("Cues", "off"))),
    ("s2h", "S2-H", "Historical bridge", "LINK TO STUDY 1", (("Original text", "on"), ("Country", "on"), ("Content", "on"), ("Cues", "on"))),
)
SUB_LINES = {"s2h": "the original Study 1 prompt"}   # C3

ROLE_NOTES = (
    ("Confirmatory", "carries the four tests."),
    ("Continuity", "the Study 1 model on the new prompts."),
    ("Generalisation", "a current model that no longer accepts a fixed temperature."),
)


def _read(rel: Path, root: Path):
    p = Path(root) / rel
    return p.read_text(encoding="utf-8") if p.is_file() else None


def freeze_tag(root: Path = APP_DIR) -> dict:
    text = _read(FREEZE, root)
    if text is None:
        return {"ok": False, "value": f"{FREEZE.as_posix()} is missing"}
    m = re.search(r"^Code tag:\s*(\S+)", text, re.M)
    return {"ok": bool(m), "value": m.group(1) if m else f"No code tag in {FREEZE.as_posix()}"}


_DATE = r"(\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})"


def registration(root: Path = APP_DIR) -> dict:
    """C1: the registration record (Section 11 of the registration text) as the tile states it.

    Both filled forms are read: "Registered on OSF on 28 November 2026, ... DOI 10.17605/OSF.IO/HETK3 (...)" (Study 2)
    and "URL ...; DOI 10.17605/OSF.IO/NXRA9; registered 29 November 2026, 10:25 UTC" (Study 2b). A placeholder or a
    missing record reads "Not registered yet".
    """
    text = _read(PREREG, root)
    if text is None:
        return {"ok": False, "value": f"{PREREG.as_posix()} is missing"}
    m = re.search(r"^##\s*\d*\.?\s*Registration record\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    record = m.group(1) if m else text
    doi = re.search(r"\bDOI\s+(10\.\d{4,9}/[^\s;,()]+)", record)
    date = re.search(r"[Rr]egistered(?: on OSF)?(?: on)? " + _DATE, record)
    if not doi:
        return {"ok": False, "value": "Not registered yet"}
    value = f"Registered {date.group(1)}, DOI {doi.group(1)}" if date else f"Registered, DOI {doi.group(1)}"
    return {"ok": True, "value": value, "doi": doi.group(1), "date": date.group(1) if date else None}


def ceilings(root: Path = APP_DIR) -> dict:
    """Per-model ceilings from the Budget table of the freeze file: {model: (ceiling, pause at)}."""
    text = _read(FREEZE, root) or ""
    out = {}
    for m in re.finditer(r"^\|\s*([\w./-]+)\s*\|\s*(confirmatory|continuity|generalisation)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|",
                         text, re.M):
        out[m.group(1)] = (float(m.group(3)), float(m.group(4)))
    return out


def _rep2_rule():
    """Replicate 2 cells (cue contexts x REP2 codes), as tools/pilot_summary.py counts the research run."""
    spec = importlib.util.spec_from_file_location("_pilot_summary", APP_DIR / "tools" / "pilot_summary.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CUE_CONTEXTS, mod.REP2


def planned_calls(root: Path = APP_DIR, items: int = 400) -> dict:
    """Calls per model of the research run: built cells x items (replicate 1), plus replicate 2 where it applies."""
    from study2_config import MODELS, REPLICATE_2_CODES
    from ui.data.prompts import load_manifest
    manifest = load_manifest(Path(root) / "prompts" / "study2")
    if not manifest:
        return {}
    cue_contexts, rep2 = _rep2_rule()
    rep1 = sum(len(e.get("built_conditions", [])) for e in manifest.get("contexts", {}).values())
    rep2_cells = sum(1 for c, e in manifest.get("contexts", {}).items() if c in cue_contexts
                     for code in e.get("built_conditions", []) if code in rep2 and code in REPLICATE_2_CODES)
    out = {}
    for model, entry in MODELS.items():
        n = rep1 + (0 if entry["role"] == "continuity" else rep2_cells)
        out[model] = n * items
    return out


def progress(root: Path = APP_DIR) -> dict:
    """Research run progress from PROGRESS.md: items done, cost so far, run state and ceiling per model."""
    text = _read(PROGRESS, root)
    if text is None:
        return {"started": False, "done": 0, "cost": {}, "states": {}, "ceilings": {}, "done_by_model": {}}
    done = 0
    cost, states, ceils, by_model = {}, {}, {}, {}
    for m in re.finditer(r"^- run `[^`]*`, model `([^`]+)`.*?state \*\*(\w+)\*\*.*?cost so far ([\d.]+) USD"
                         r"(?:, ceiling ([\d.]+))?", text, re.M):
        cost[m.group(1)] = cost.get(m.group(1), 0.0) + float(m.group(3))
        states[m.group(1)] = m.group(2)
        if m.group(4):
            ceils[m.group(1)] = float(m.group(4))
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 14 and cells[4].isdigit():
            done += int(cells[4])
            by_model[cells[0]] = by_model.get(cells[0], 0) + int(cells[4])
    return {"started": True, "done": done, "cost": cost, "states": states, "ceilings": ceils,
            "done_by_model": by_model}


def run_state(prog: dict, planned: int) -> str:
    """C1: not started, running, paused or complete, from the run states of PROGRESS.md and the counts."""
    if not prog.get("started"):
        return "not started"
    states = set(prog.get("states", {}).values())
    if "running" in states:
        return "running"
    if "paused" in states or "stopped" in states:
        return "paused"
    if planned and prog.get("done", 0) >= planned:
        return "complete"
    return "paused"


def analysis_dir(root: Path = APP_DIR) -> Path:
    return Path(root) / ANALYSIS


def analysis_exists(root: Path = APP_DIR) -> bool:
    return analysis_dir(root).is_dir()


def status(root: Path = APP_DIR) -> dict:
    """The three status tiles and the rail state."""
    tag, reg, prog = freeze_tag(root), registration(root), progress(root)
    planned = sum(planned_calls(root).values())
    state = run_state(prog, planned)
    if state == "not started":
        run_text = f"{planned:,} calls planned, not started" if planned else "Not started"
    else:
        run_text = f"{prog['done']:,} of {planned:,} calls, {state}" if planned else f"{prog['done']:,} calls, {state}"
    pct = int(100 * prog["done"] / planned) if planned and prog["started"] else 0
    if analysis_exists(root):
        rail = {"state": "analysed", "pct": 100}
    elif state == "complete":
        rail = {"state": "run complete", "pct": 100}
    elif state == "paused":
        rail = {"state": "paused", "pct": pct}
    elif state == "running":
        rail = {"state": "running", "pct": pct}
    elif reg["ok"]:
        rail = {"state": "registered", "pct": None}
    elif tag["ok"]:
        rail = {"state": "frozen", "pct": None}
    else:
        rail = {"state": "not started", "pct": None}
    return {"freeze": tag, "registration": reg, "run": {"ok": state == "complete", "value": run_text, "state": state},
            "progress": prog, "planned": planned, "rail": rail, "run_state": state}


def footer(st: dict) -> str:
    """C1: the line under the screen; it only repeats what the tiles say, so it never contradicts them."""
    reg = st["registration"]
    if reg["ok"] and reg.get("date"):                # round 3, E3: the wording of the list
        first = f"Study 2 was registered on {reg['date']} before the research run (DOI {reg['doi']})."
    elif reg["ok"]:
        first = f"Study 2 was registered before the research run (DOI {reg['doi']})."
    else:
        first = "Study 2 is not registered yet; the research run starts only after the registration."
    return (first + " It runs from the command line (run_study2.py; docs/STUDY2_RUNBOOK.md); this screen only reads "
            "its files.")


def decoding_text(decoding: dict) -> str:
    parts = ["Provider default sampling" if decoding.get("temperature") is None
             else f"Temperature {decoding['temperature']}"]
    reasoning = (decoding.get("extra") or {}).get("reasoning")
    if reasoning and reasoning.get("effort"):
        parts.append(f"reasoning {reasoning['effort']}")
    return ", ".join(parts)


def models(root: Path = APP_DIR) -> list:
    from study2_config import MODELS
    calls = planned_calls(root)
    ceil = ceilings(root)
    prog = progress(root)
    spent = prog["cost"]
    order = {"confirmatory": 0, "continuity": 1, "generalisation": 2}
    rows = []
    for mid, e in sorted(MODELS.items(), key=lambda kv: order.get(kv[1]["role"], 9)):
        c = ceil.get(mid, (e.get("budget_ceiling_usd"), None))[0]
        rows.append({"role": e["role"].capitalize(), "id": mid, "decoding": decoding_text(e["decoding"]),
                     "calls": calls.get(mid), "ceiling": c, "spent": spent.get(mid),
                     "state": prog["states"].get(mid)})
    return rows


def total_ceiling(root: Path = APP_DIR):
    c = ceilings(root)
    return sum(v[0] for v in c.values()) if c else None


# ---------------------------------------------------------------------------
# Analysis tables (written by study2_analysis.py)
# ---------------------------------------------------------------------------
def read_csv(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def primary_contrasts(adir: Path) -> list:
    """Rows of primary.csv in the complete-case mode (the pre-registered estimand)."""
    p = Path(adir) / "primary.csv"
    if not p.is_file():
        p = Path(adir) / "tables" / "primary.csv"
    if not p.is_file():
        return []
    return [r for r in read_csv(p) if r.get("mode") == "complete"]


def scenario_table(adir: Path):
    for p in (Path(adir) / "SCENARIO_TABLE.md", Path(adir) / "tables" / "SCENARIO_TABLE.md"):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    return None


def cue_dose(root: Path = APP_DIR) -> dict:
    """{context: {"units", "ids", "tokens"}} from prompts/study2/CUE_DOSE.md."""
    text = _read(CUE_DOSE, root)
    out = {}
    if not text:
        return out
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 9 and cells[1].isdigit():
            out[cells[0]] = {"units": int(cells[1]), "ids": cells[5],
                             "tokens": cells[8] if cells[8] != "n/a" else cells[7]}
    return out
