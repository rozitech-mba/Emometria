"""
Study 2 and Study 2b, read only (specification Sections 6.4 and 6.5; release item C6).

Everything comes from tracked files, so that a fresh clone of the public repository shows both closed studies
as complete: the registration text with its registration record (Section 11), the freeze file, the run report
(docs/STUDY2_RUN_REPORT.md; for Study 2b the data-collection table of docs/CHECKPOINT_B2_REPORT.md), the deviation
records and the analysis folder under analysis_study2/. PROGRESS.md under study2_runs/ is read only while no run
report exists (a study still collecting). Nothing here computes a result. A missing file is reported by name; no
file is ever created.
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

STUDIES = {
    "S2": {"name": "Study 2", "id": "S2-2026", "prereg": PREREG, "freeze": FREEZE,
           "run_report": Path("docs/STUDY2_RUN_REPORT.md"), "progress": PROGRESS, "analysis": ANALYSIS,
           "deviations": Path("docs/DEVIATIONS.md"), "doi": "10.17605/OSF.IO/HETK3"},
    "S2B": {"name": "Study 2b", "id": "S2B-2026", "prereg": Path("docs/STUDY2B_PREREGISTRATION.md"),
            "freeze": Path("docs/STUDY2B_FREEZE.md"), "run_report": Path("docs/CHECKPOINT_B2_REPORT.md"),
            "progress": Path("study2_runs/S2B-2026/PROGRESS.md"), "analysis": Path("analysis_study2/S2B-2026"),
            "deviations": Path("docs/STUDY2B_DEVIATIONS.md"), "doi": "10.17605/OSF.IO/NXRA9"},
}

# C5: the primary confirmatory family exactly as registered: the names and order of the registration
# (docs/STUDY2_PREREGISTRATION.md, Section 8, line 103) and the descriptions of protocol Section 4.3
# (docs/STUDY2_PROTOCOL.md, lines 119 to 122). Study 2b tests the same four contrasts per model and per arm
# (docs/STUDY2B_PREREGISTRATION.md, Section 8, line 97).
FAMILY_TITLE = "Primary confirmatory family"
FAMILY_SCOPE = ("Per cue context (Germany, UAE, Ethiopia, India, Mexico) and per confirmatory model, replicate 1, "
                "accuracy, two-sided, Bonferroni over four contrasts.")
FAMILY_SCOPE_S2B = ("Per cue context (Germany, UAE, Ethiopia, India, Mexico), per model and per arm, replicate 1, "
                    "accuracy, two-sided, Bonferroni over the four contrasts of Study 2. The two arms of a model are "
                    "separate families.")
FAMILY_SOURCE = "Registration Section 8; protocol Section 4.3"
FAMILY_SOURCE_S2B = "Study 2b registration Section 8; protocol 1.3 Section 3.3"
QUESTIONS = (
    ("s2x - s2b", "S2-X minus S2-B", "cultural content without cues versus the matched base (the first question)."),
    ("s2l - s2b", "S2-L minus S2-B", "label cues alone versus the matched base."),
    ("s2xl - s2x", "S2-XL minus S2-X", "what adding cues to content changes."),
    ("s2x - s2m", "S2-X minus S2-M", "matched versus mismatched cultural content (whether a content effect is "
                                     "specific to the right cultural exposition)."),
)
# Plain names for the Results views (registered name, then plain name: "S2-X minus S2-B, cultural content alone").
PLAIN = {"s2x - s2b": "cultural content alone", "s2l - s2b": "label cues alone",
         "s2xl - s2x": "cues added to content", "s2x - s2m": "matched against mismatched content",
         # secondary estimands of the registration (Section 8), shown in the exploratory pooled table
         "s2x - s2a": "content against the anchor without a country", "s2b - s2a": "country named, against the anchor",
         "s2m - s2b": "mismatched content alone", "s2h - s2xl": "original Study 1 prompt against its rebuild"}


def registered_name(code: str) -> str:
    """"s2x - s2b" as registered: "S2-X minus S2-B"."""
    a, b = (c.strip().upper().replace("S2", "S2-", 1) for c in code.split(" - "))
    return f"{a} minus {b}"


def contrast_title(code: str) -> str:
    """The registered and the plain name: "S2-X minus S2-B, cultural content alone"."""
    return f"{registered_name(code)}, {PLAIN[code]}" if code in PLAIN else registered_name(code)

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
ROLE_NOTES_S2B = (
    ("Arm Low", "the smallest reasoning level the provider documents."),
    ("Arm High", "the level named high."),
    ("Each model and arm", "its own confirmatory family."),
)


def _cfg(study: str) -> dict:
    return STUDIES[study]


def _read(rel: Path, root: Path):
    p = Path(root) / rel
    return p.read_text(encoding="utf-8") if p.is_file() else None


def freeze_tag(root: Path = APP_DIR, study: str = "S2") -> dict:
    rel = _cfg(study)["freeze"]
    text = _read(rel, root)
    if text is None:
        return {"ok": False, "value": f"{rel.as_posix()} is missing"}
    m = re.search(r"^Code tag:\s*(\S+)", text, re.M)
    return {"ok": bool(m), "value": m.group(1) if m else f"No code tag in {rel.as_posix()}"}


_DATE = r"(\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})"


def registration(root: Path = APP_DIR, study: str = "S2") -> dict:
    """C1: the registration record (Section 11 of the registration text) as the tile states it.

    Both filled forms are read: "Registered on OSF on 28 November 2026, ... DOI 10.17605/OSF.IO/HETK3 (...)" (Study 2)
    and "URL ...; DOI 10.17605/OSF.IO/NXRA9; registered 29 November 2026, 10:25 UTC" (Study 2b). A placeholder or a
    missing record reads "Not registered yet".
    """
    rel = _cfg(study)["prereg"]
    text = _read(rel, root)
    if text is None:
        return {"ok": False, "value": f"{rel.as_posix()} is missing"}
    m = re.search(r"^##\s*\d*\.?\s*Registration record\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    record = m.group(1) if m else text
    doi = re.search(r"\bDOI\s+(10\.\d{4,9}/[^\s;,()]+)", record)
    date = re.search(r"[Rr]egistered(?: on OSF)?(?: on)? " + _DATE, record)
    if not doi:
        return {"ok": False, "value": "Not registered yet"}
    value = f"Registered {date.group(1)}, DOI {doi.group(1)}" if date else f"Registered, DOI {doi.group(1)}"
    return {"ok": True, "value": value, "doi": doi.group(1), "date": date.group(1) if date else None}


def _table(text: str, first_header: str) -> list:
    """The rows of the Markdown table whose header row starts with first_header, as {header: cell}."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and cells and cells[0] == first_header:
            heads = cells
            rows = []
            for row in lines[i + 2:]:
                if not row.lstrip().startswith("|"):
                    break
                vals = [c.strip().strip("`") for c in row.strip().strip("|").split("|")]
                rows.append(dict(zip(heads, vals)))
            return rows
    return []


def _num(text):
    try:
        return float(str(text).replace(",", ""))
    except (TypeError, ValueError):
        return None


def ceilings(root: Path = APP_DIR, study: str = "S2") -> dict:
    """Registered ceilings from the freeze file: Study 2 {model: (ceiling, pause at)}; Study 2b {(model, arm): ceiling}."""
    text = _read(_cfg(study)["freeze"], root) or ""
    out = {}
    if study == "S2":
        for m in re.finditer(r"^\|\s*([\w./-]+)\s*\|\s*(confirmatory|continuity|generalisation)\s*\|\s*([\d.]+)\s*\|"
                             r"\s*([\d.]+)\s*\|", text, re.M):
            out[m.group(1)] = (float(m.group(3)), float(m.group(4)))
        return out
    for r in _table(text, "model"):
        if "arm Low" in r and _num(r.get("arm Low")) is not None and "sum" not in r["model"]:
            out[(r["model"], "low")] = _num(r["arm Low"])
            out[(r["model"], "high")] = _num(r["arm High"])
    return out


def _long_date(iso: str) -> str:
    """2026-11-29 as 29 November 2026."""
    from datetime import date
    try:
        y, m, d = (int(x) for x in iso[:10].split("-"))
        return f"{d} {date(y, m, d).strftime('%B')} {y}"
    except ValueError:
        return iso


def ceiling_changes(root: Path = APP_DIR, study: str = "S2") -> dict:
    """Ceilings changed by a recorded deviation: {model or (model, arm): {"registered", "in_force", "deviation"}}."""
    text = _read(_cfg(study)["deviations"], root) or ""
    out = {}
    if study == "S2":
        m = re.search(r"Ceiling of ([\w./-]+) raised from the registered ([\d.]+) USD to ([\d.]+) USD", text)
        if m:
            row = next((ln for ln in text.splitlines() if m.group(0) in ln), "")
            date = re.match(r"^\|\s*([^|]+?)\s*\|", row)
            out[m.group(1)] = {"registered": float(m.group(2)), "in_force": float(m.group(3)),
                               "deviation": f"the deviation of {_long_date(date.group(1).split(' ')[0]) if date else 'the run'} in "
                                            f"{_cfg(study)['deviations'].as_posix()}"}
        return out
    for sec in re.split(r"^## ", text, flags=re.M)[1:]:
        dev = sec.split(".", 1)[0].strip()
        for r in _table("## " + sec, "run"):
            mm = re.match(r"([\w./-]+), arm (Low|High)", r.get("run", ""))
            new = _num(r.get("new ceiling (USD)"))
            if not mm or new is None:
                continue
            key = (mm.group(1), mm.group(2).lower())
            out[key] = {"registered": _num(r.get("old ceiling (USD)")), "in_force": new, "deviation": dev}
            again = re.search(r"ceiling raised once more, ([\d.]+) to ([\d.]+)", sec)
            if again and _num(again.group(1)) == new:
                out[key]["in_force"] = float(again.group(2))
    return out


def _rep2_rule():
    """Replicate 2 cells (cue contexts x REP2 codes), as tools/pilot_summary.py counts the research run."""
    spec = importlib.util.spec_from_file_location("_pilot_summary", APP_DIR / "tools" / "pilot_summary.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CUE_CONTEXTS, mod.REP2


def _cells_per_entry(root: Path):
    from study2_config import REPLICATE_2_CODES
    from ui.data.prompts import load_manifest
    manifest = load_manifest(Path(root) / "prompts" / "study2")
    if not manifest:
        return None, None
    cue_contexts, rep2 = _rep2_rule()
    rep1 = sum(len(e.get("built_conditions", [])) for e in manifest.get("contexts", {}).values())
    rep2_cells = sum(1 for c, e in manifest.get("contexts", {}).items() if c in cue_contexts
                     for code in e.get("built_conditions", []) if code in rep2 and code in REPLICATE_2_CODES)
    return rep1, rep2_cells


def frozen_limits(root: Path = APP_DIR) -> dict:
    """Study 2b: the frozen output limit per model ("Frozen output limit `model`: 2048" in the freeze file)."""
    text = _read(_cfg("S2B")["freeze"], root) or ""
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"Frozen output limit `([^`]+)`: (\d+)", text)}


def planned_calls(root: Path = APP_DIR, items: int = 400, study: str = "S2") -> dict:
    """Calls per model (Study 2) or per model and arm (Study 2b) of the research run: built cells x items for
    replicate 1, plus replicate 2 where it applies (every Study 2b entry; arm High at size full)."""
    from study2_config import MODELS, STUDY2B_ENTRIES
    rep1, rep2_cells = _cells_per_entry(root)
    if rep1 is None:
        return {}
    if study == "S2":
        return {m: (rep1 + (0 if e["role"] == "continuity" else rep2_cells)) * items for m, e in MODELS.items()}
    run_models = list(frozen_limits(root)) or sorted({e["model"] for e in STUDY2B_ENTRIES.values()})
    return {(m, arm): (rep1 + rep2_cells) * items for m in run_models for arm in ("low", "high")}


def progress(root: Path = APP_DIR, study: str = "S2") -> dict:
    """Research run progress from PROGRESS.md (a study still collecting): items done, cost so far, run state and
    ceiling per model."""
    text = _read(_cfg(study)["progress"], root)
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


def run_record(root: Path = APP_DIR, study: str = "S2") -> list:
    """The finished research run from the tracked run report, one row per run:
    {"model", "arm", "role", "calls", "valid", "invalid", "cost", "billed", "registered", "applied", "state"}.
    [] when the report is not there (a study still collecting, or a clone without it)."""
    text = _read(_cfg(study)["run_report"], root)
    if text is None:
        return []
    out = []
    if study == "S2":
        billed = {m.group(1): float(m.group(2)) for m in re.finditer(
            r"^- ([\w./-]+): measured cost [\d.]+ USD.*?provider-reported charge ([\d.]+) USD", text, re.M)}
        exact = {m.group(1): float(m.group(2)) for m in re.finditer(r"^- ([\w./-]+): measured cost ([\d.]+) USD",
                                                                     text, re.M)}
        for r in _table(text, "model"):
            if "calls" not in r or _num(r.get("calls")) is None:
                continue
            nums = [float(x) for x in re.findall(r"[\d.]+", r.get("ceiling registered / applied (USD)", ""))]
            out.append({"model": r["model"], "arm": None, "role": r.get("role", ""), "calls": int(_num(r["calls"])),
                        "valid": int(_num(r.get("valid")) or 0), "invalid": int(_num(r.get("invalid")) or 0),
                        "cost": exact.get(r["model"], _num(r.get("measured cost (USD)"))),
                        "billed": billed.get(r["model"]), "registered": nums[0] if nums else None,
                        "applied": nums[-1] if nums else None, "state": r.get("state", "")})
        return out
    for r in _table(text, "run id"):
        if not r.get("model") or _num(r.get("records")) is None:
            continue
        out.append({"model": r["model"], "arm": r.get("arm", "").lower(), "role": "confirmatory",
                    "calls": int(_num(r["records"])), "valid": int(_num(r.get("valid")) or 0),
                    "invalid": int(_num(r.get("invalid")) or 0),
                    "cost": _num(r.get("cost counted by the runner (USD)")),
                    "billed": _num(r.get("cost billed by the provider (USD)")), "registered": None, "applied": None,
                    "state": "finished"})
    return out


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


def analysis_dir(root: Path = APP_DIR, study: str = "S2") -> Path:
    return Path(root) / _cfg(study)["analysis"]


def analysis_exists(root: Path = APP_DIR, study: str = "S2") -> bool:
    return analysis_dir(root, study).is_dir()


def status(root: Path = APP_DIR, study: str = "S2") -> dict:
    """The three status tiles and the rail state of one study. A closed study (its run report is tracked) is read
    from the run report, so a clone without study2_runs/ shows the finished run; otherwise PROGRESS.md."""
    tag, reg = freeze_tag(root, study), registration(root, study)
    planned = sum(planned_calls(root, study=study).values())
    record = run_record(root, study)
    if record:
        done = sum(r["calls"] for r in record)
        finished = all(r["state"] in ("finished", "complete") for r in record)
        state = "complete" if finished and (not planned or done >= planned) else "paused"
        prog = {"started": True, "done": done, "cost": {}, "states": {}, "ceilings": {}, "done_by_model": {},
                "from": "run report"}
    else:
        prog = progress(root, study)
        prog["from"] = "progress" if prog["started"] else ""
        state = run_state(prog, planned)
    if state == "not started":
        run_text = f"{planned:,} calls planned, not started" if planned else "Not started"
    else:
        run_text = f"{prog['done']:,} of {planned:,} calls, {state}" if planned else f"{prog['done']:,} calls, {state}"
    pct = int(100 * prog["done"] / planned) if planned and prog["started"] else 0
    if analysis_exists(root, study):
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
            "progress": prog, "planned": planned, "rail": rail, "run_state": state, "study": study}


def rail_state(root: Path = APP_DIR) -> dict:
    """The rail's Study 2 step covers both studies: a tick when both are analysed; otherwise the state of the first
    study that is not."""
    states = [status(root, s)["rail"] for s in STUDIES]
    if all(st["state"] == "analysed" for st in states):
        return {"state": "analysed", "pct": 100}
    return next(st for st in states if st["state"] != "analysed")


def footer(st: dict) -> str:
    """C1: the line under the screen; it only repeats what the tiles say, so it never contradicts them."""
    reg = st["registration"]
    name = _cfg(st.get("study", "S2"))["name"]
    if reg["ok"] and reg.get("date"):                # round 3, E3: the wording of the list
        first = f"{name} was registered on {reg['date']} before the research run (DOI {reg['doi']})."
    elif reg["ok"]:
        first = f"{name} was registered before the research run (DOI {reg['doi']})."
    else:
        first = f"{name} is not registered yet; the research run starts only after the registration."
    if st.get("progress", {}).get("from") == "run report":
        return first + (" It ran from the command line (run_study2.py; docs/STUDY2_RUNBOOK.md); this screen only reads "
                        "its tracked records.")
    return first + (" It runs from the command line (run_study2.py; docs/STUDY2_RUNBOOK.md); this screen only reads "
                    "its files.")


def decoding_text(decoding: dict) -> str:
    parts = ["Provider default sampling" if decoding.get("temperature") is None
             else f"Temperature {decoding['temperature']}"]
    extra = decoding.get("extra") or {}
    reasoning = extra.get("reasoning")
    if reasoning and reasoning.get("effort"):
        parts.append(f"reasoning {reasoning['effort']}")
    effort = (extra.get("output_config") or {}).get("effort")
    if effort:
        parts.append(f"thinking {(extra.get('thinking') or {}).get('type', 'on')}, effort {effort}")
    return ", ".join(parts)


def _billed_differs(billed, spent) -> bool:
    """W2_003, PI decision of 13 December 2026: the provider's billed amount is shown only where it differs from the
    runner's count by one cent or more, on the unrounded values (165.555 against 165.55 shows the spend only)."""
    return billed is not None and abs(float(billed) - float(spent or 0)) >= 0.01 - 1e-9


def models(root: Path = APP_DIR, study: str = "S2") -> list:
    """One row per model (Study 2) or per model and arm (Study 2b): decoding, output limit, planned and done calls,
    the ceiling registered and in force (with the deviation that changed it), the runner's cost and, where it is
    recorded and differs, the provider's billed cost."""
    from study2_config import MODELS, STUDY2B_ENTRIES
    calls = planned_calls(root, study=study)
    record = {(r["model"], r["arm"]): r for r in run_record(root, study)}
    changes = ceiling_changes(root, study)
    prog = progress(root, study)
    rows = []
    if study == "S2":
        ceil = ceilings(root, study)
        order = {"confirmatory": 0, "continuity": 1, "generalisation": 2}
        for mid, e in sorted(MODELS.items(), key=lambda kv: order.get(kv[1]["role"], 9)):
            rec = record.get((mid, None), {})
            reg_c = rec.get("registered") or ceil.get(mid, (e.get("budget_ceiling_usd"), None))[0]
            in_force = rec.get("applied") or (changes.get(mid) or {}).get("in_force") or reg_c
            spent = rec.get("cost") if rec else prog["cost"].get(mid)
            billed = rec.get("billed")
            rows.append({"role": e["role"].capitalize(), "id": mid, "arm": None,
                         "decoding": decoding_text(e["decoding"]), "limit": e["decoding"].get("max_tokens"),
                         "calls": calls.get(mid), "done": rec.get("calls"), "ceiling": in_force, "registered": reg_c,
                         "spent": spent,
                         "billed": billed if _billed_differs(billed, spent) else None,
                         "deviation": (changes.get(mid) or {}).get("deviation") if in_force != reg_c else None,
                         "state": rec.get("state") or prog["states"].get(mid)})
        return rows
    ceil = ceilings(root, study)
    limits = frozen_limits(root)
    for mid in limits:
        for arm in ("low", "high"):
            e = STUDY2B_ENTRIES.get(f"{mid}@{arm}", {})
            rec = record.get((mid, arm), {})
            reg_c = ceil.get((mid, arm))
            ch = changes.get((mid, arm))
            in_force = ch["in_force"] if ch else reg_c
            spent, billed = rec.get("cost"), rec.get("billed")
            rows.append({"role": "Confirmatory", "id": mid, "arm": arm,
                         "decoding": decoding_text(e.get("decoding", {})), "limit": limits[mid],
                         "calls": calls.get((mid, arm)), "done": rec.get("calls"), "ceiling": in_force,
                         "registered": reg_c, "spent": spent,
                         "billed": billed if _billed_differs(billed, spent) else None,
                         "deviation": ch["deviation"] if ch and in_force != reg_c else None,
                         "state": rec.get("state")})
    return rows


def total_ceiling(root: Path = APP_DIR, study: str = "S2", in_force: bool = False):
    rows = models(root, study)
    vals = [r["ceiling" if in_force else "registered"] for r in rows if r["registered"] is not None]
    return sum(vals) if vals else None


def ceiling_note(root: Path = APP_DIR, study: str = "S2") -> str:
    """C6: the short note under the models table when a recorded deviation changed a ceiling."""
    rows = [r for r in models(root, study) if r["deviation"]]
    if not rows:
        return ""
    from ui import format as F
    if study == "S2":
        r = rows[0]
        return (f"Ceiling in force for {r['id']}: {F.money(r['ceiling'])} (registered {F.money(r['registered'])}), "
                f"raised by the PI under {r['deviation']}.")
    devs = sorted({r["deviation"] for r in rows})
    names = "; ".join(f"{r['id']} arm {r['arm'].capitalize()} {F.money(r['ceiling'])} (registered "
                      f"{F.money(r['registered'])})" for r in rows)
    return (f"Ceilings in force where a recorded deviation changed them: {names}; under "
            f"{' and '.join(devs)} of {_cfg(study)['deviations'].as_posix()}.")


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


ROLE_ORDER = ("confirmatory", "generalisation", "continuity", "unassigned")    # study2_analysis.ROLE_ORDER
_SCENARIO_HEADING = re.compile(r"^## (.+) \(([a-z]+)\)$", re.MULTILINE)


def scenario_runs(adir: Path) -> list:
    """The run of each section of SCENARIO_TABLE.md, in order: the groups of the committed results.json in the
    order study2_analysis.scenario_table writes them (roles in ROLE_ORDER). Empty when the model and role of any
    section do not match (then nothing is added). The section contents are checked against the records, run by
    run, by tests/test_release_reproduction.py."""
    import json
    md, res = scenario_table(adir), Path(adir) / "results.json"
    if not md or not res.is_file():
        return []
    groups = json.loads(res.read_text(encoding="utf-8")).get("groups") or []
    ordered = [g for role in ROLE_ORDER for g in groups if g.get("role") == role]
    heads = _SCENARIO_HEADING.findall(md)
    if len(heads) != len(ordered) or any((g.get("model_id"), g.get("role")) != h for g, h in zip(ordered, heads)):
        return []
    return [g.get("run_id") for g in ordered]


def scenario_table_with_runs(adir: Path):
    """SCENARIO_TABLE.md word for word, with one added line under each section heading naming its run and arm
    (Codex review of 1.1.0, section 3: the two arms of one model have the same heading in the registered file)."""
    md, runs = scenario_table(adir), scenario_runs(adir)
    if not md or not runs:
        return md
    it = iter(runs)

    def add(m):
        run = next(it)
        arm = next((a for a in ("high", "low") if str(run).endswith(f"-{a}")), None)
        # plain italic in the text view's own face (W2_005): a code span would fall back to a system typewriter font
        return f"{m.group(0)}\n\n*Run {run}" + (f", arm {arm.capitalize()}" if arm else "") + " (added by the interface)*"
    return _SCENARIO_HEADING.sub(add, md)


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
