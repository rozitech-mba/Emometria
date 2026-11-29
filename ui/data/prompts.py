"""
Prompt data for the Prompts screen (specification Section 6.2).

Study 2 conditions are shown from their sources of truth: the approved
decisions (prompts/study2/decisions.yaml, resolved by the builder's own
ContextParts) and the built files prompts/study2/<prefix>_<code>.txt. Study 1
conditions C3 and C4 are the files under the active prompts folder, tagged with
the same sentence tags where the unit text matches.

Every displayed prompt is a list of segments whose texts, joined, equal the
file byte for byte (align()); sentence units carry their id and tag, the text
between them (paragraph breaks) is kept as separator segments.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import yaml

from ui.data import APP_DIR
from ui.data.contexts import BY_KEY, STUDY2_CODES

PROMPTS_DIR = APP_DIR / "prompts"
STUDY2_DIR = PROMPTS_DIR / "study2"
PROMPT_SETS_DIR = APP_DIR / "prompt_sets"
STUDY1_VARIANTS = {3: "uncited", 4: "cited"}
BOUNDARY_FILE = STUDY2_DIR / "BOUNDARY_SENTENCES.md"
AGREEMENT_FILE = APP_DIR / "docs" / "review" / "PARTITION_AGREEMENT.md"

# D12: every tag carries the category name of the registered coding rules word for word
# (docs/STUDY2_PROTOCOL.md, Section 3.1 lines 28 to 32 and Section 3.2 line 41).
TAG_LABELS = {
    "wrapper/role": ("wrapper", "WRAPPER: role framing"),
    "wrapper/country_identification": ("wrapper", "WRAPPER: country identification"),
    "wrapper/task_instruction": ("wrapper", "WRAPPER: task instruction"),
    "wrapper/bridge": ("bridge", "BRIDGE"),
    "content": ("content", "CONTENT"),
    "cues/numeric": ("cue", "CUES: numeric"),
    "cues/directive": ("cue", "CUES: directive"),
    "cues/benchmark_reference": ("cue", "CUES: benchmark_reference"),
    "mixed": ("cue", "mixed"),
}
BRIDGE_LABELS = {"open": "BRIDGE opening", "close": "BRIDGE closing"}
DONOR_LABEL = "CONTENT: from another country"
BOUNDARY_WORD = "Boundary"

# D12b: one line per tag, taken from the coding rules (file and line given in RULES_SOURCE).
RULES_SOURCE = "docs/STUDY2_PROTOCOL.md, Section 3.1 (lines 28 to 32) and Section 3.2 (lines 41 and 45)"
LEGEND = (
    ("wrapper", "WRAPPER", "verbatim from the original profile: role framing, country identification, task "
                           "instruction"),
    ("bridge", "BRIDGE opening", "verbatim sentence that introduces the cultural knowledge; only where a slot is "
                                 "filled"),
    ("bridge", "BRIDGE closing", "verbatim sentence that refers back to the cultural knowledge; only where a slot is "
                                 "filled"),
    ("content", "CONTENT", "cultural exposition"),
    ("cue", "CUES: numeric", "explicit label or sentiment proportions"),
    ("cue", "CUES: directive", "instructions steering label choice, such as favouring neutral in borderline cases"),
    ("cue", "CUES: benchmark_reference", "references to the dataset, annotators or respondents that convey expected "
                                         "answers, with or without a number"),
    ("cue", "mixed", "sentences that mix content and cue, resolved by the PI"),
    ("boundary", BOUNDARY_WORD, "flagged by a coder or the detector, kept as content and listed as a boundary "
                                "sentence in the partition record, so that a reader can judge the line"),
)


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------
def study2_available(prompts_dir: Path = PROMPTS_DIR) -> bool:
    return (Path(prompts_dir) / "study2" / "PROMPT_MANIFEST.json").is_file()


def load_manifest(study2_dir: Path = STUDY2_DIR) -> dict:
    p = Path(study2_dir) / "PROMPT_MANIFEST.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def built_conditions(culture: str, study2_dir: Path = STUDY2_DIR) -> list:
    """Codes built for a context according to the manifest (the USA builds s2a, s2b, s2x only)."""
    entry = load_manifest(study2_dir).get("contexts", {}).get(culture, {})
    return list(entry.get("built_conditions", []))


def load_decisions(study2_dir: Path = STUDY2_DIR) -> dict:
    p = Path(study2_dir) / "decisions.yaml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else {}


def _row_tag(row: dict) -> str:
    tag = row.get("tag", "")
    if tag == "mixed":
        res = row.get("resolution") or {}
        if res.get("action") == "assign":
            return res.get("tag", "mixed")
    return tag


def _unit(uid: str, tag: str, text: str, donor: bool = False, position: str = None) -> dict:
    kind, lab = TAG_LABELS.get(tag, ("text", tag or "Sentence"))
    if tag == "wrapper/bridge" and position in BRIDGE_LABELS:
        lab = BRIDGE_LABELS[position]
    if donor and tag == "content":
        kind, lab = "donor", DONOR_LABEL
    return {"id": uid, "tag": tag, "kind": kind, "label": lab, "text": text,
            "boundary": uid in boundary_ids()}


# ---------------------------------------------------------------------------
# Alignment: units to the exact file text
# ---------------------------------------------------------------------------
def align(text: str, units: list) -> list:
    """Segments covering text exactly: units found in order, gaps kept as 'sep' or 'text' segments."""
    segs, pos = [], 0
    for u in units:
        t = u["text"]
        i = text.find(t, pos) if t else -1
        if i < 0:
            continue
        if i > pos:
            gap = text[pos:i]
            segs.append({"id": "", "tag": "", "kind": "sep" if not gap.strip() else "text",
                         "label": "" if not gap.strip() else "Sentence", "text": gap})
        segs.append(dict(u))
        pos = i + len(t)
    if pos < len(text):
        gap = text[pos:]
        segs.append({"id": "", "tag": "", "kind": "sep" if not gap.strip() else "text",
                     "label": "" if not gap.strip() else "Sentence", "text": gap})
    return segs


def joined(segments: list) -> str:
    return "".join(s["text"] for s in segments)


def units_only(segments: list) -> list:
    return [s for s in segments if s["kind"] != "sep"]


# ---------------------------------------------------------------------------
# Study 2 conditions
# ---------------------------------------------------------------------------
def study2_prompt(culture: str, code: str, study2_dir: Path = STUDY2_DIR, source_root: Path = APP_DIR):
    """{"file", "text", "segments", "donor"} for a built Study 2 prompt, or None when it was not built."""
    from build_study2_prompts import ContextParts
    ctx_info = BY_KEY[culture]
    path = Path(study2_dir) / f"{ctx_info['prefix']}_{code}.txt"
    if not path.is_file():
        return None
    text = path.read_bytes().decode("utf-8")
    decisions = load_decisions(study2_dir)
    contexts = decisions.get("contexts", {})
    ctx = contexts.get(culture)
    manifest_entry = load_manifest(study2_dir).get("contexts", {}).get(culture, {})
    donor = manifest_entry.get("s2m_donor")
    if not ctx:
        return {"file": path, "text": text, "segments": align(text, []), "donor": donor}
    if code == "s2h":
        units = [_unit(r["id"], _row_tag(r), r["text"], position=r.get("bridge_position")) for r in ctx["sentences"]]
        return {"file": path, "text": text, "segments": align(text, units), "donor": donor}
    parts = ContextParts(culture, ctx, source_root)
    donor_parts = ContextParts(donor, contexts[donor], source_root) if code == "s2m" and donor else None
    _, ids = parts.compose(code, donor_parts.content if donor_parts else None)
    pool = {}
    for u in parts.opening_for(code) + parts.bridge_open + parts.bridge_close + parts.closing + parts.cues:
        pool[u["id"]] = _unit(u["id"], u["tag"], u["text"], position=u.get("bridge_position"))
    for u in (donor_parts.content if donor_parts else parts.content):
        pool[u["id"]] = _unit(u["id"], u["tag"], u["text"], donor=bool(donor_parts))
    units = [pool[i] for i in ids if i in pool]
    return {"file": path, "text": text, "segments": align(text, units), "donor": donor}


# ---------------------------------------------------------------------------
# Study 1 conditions
# ---------------------------------------------------------------------------
def tag_study1_text(text: str, culture: str, study2_dir: Path = STUDY2_DIR) -> list:
    """Segments of a Study 1 prompt text, tagged where a unit matches the approved partition."""
    from prompt_audit import split_units
    ctx_info = BY_KEY[culture]
    rows = (load_decisions(study2_dir).get("contexts", {}).get(culture) or {}).get("sentences", [])
    by_text = {r["text"]: r for r in rows}
    units = []
    for u in split_units(text, ctx_info["cc"]):
        r = by_text.get(u["text"])
        if r is not None:
            units.append(_unit(r["id"], _row_tag(r), r["text"], position=r.get("bridge_position")))
        else:
            units.append({"id": "", "tag": "", "kind": "text", "label": "Not in the partition", "text": u["text"]})
    return align(text, units)


def study1_file(culture: str, condition: int, prompts_dir: Path = PROMPTS_DIR) -> Path:
    return Path(prompts_dir) / f"{BY_KEY[culture]['prefix']}_{STUDY1_VARIANTS[condition]}.txt"


def study1_prompt(culture: str, condition: int, prompts_dir: Path = PROMPTS_DIR, study2_dir: Path = STUDY2_DIR):
    """C3 and C4: the prompt file, tagged where unit texts match the approved partition. C1, C2: None."""
    if condition not in STUDY1_VARIANTS:
        return None
    path = study1_file(culture, condition, prompts_dir)
    if not path.is_file():
        return {"file": path, "text": None, "segments": [], "missing": True}
    text = path.read_bytes().decode("utf-8")
    return {"file": path, "text": text, "segments": tag_study1_text(text, culture, study2_dir), "missing": False}


def study1_user_message(culture: str, condition: int) -> str:
    """The message placed before the scenario in C1 and C2 (run_experiment.build_request)."""
    from run_experiment import build_request
    req = build_request(condition, culture, "<scenario>", BY_KEY[culture]["country_in_prompt"], {})
    return req["messages"][0]["content"]


# ---------------------------------------------------------------------------
# Side panel: composition, length, agreement
# ---------------------------------------------------------------------------
CONDITION_INFO = {
    "c1": ("C1 No context", "No system prompt. The model sees only the scenario."),
    "c2": ("C2 Country label", "No system prompt. One sentence naming the country is placed before the scenario."),
    "c3": ("C3 Rich prompt", "The full cultural profile used in Study 1."),
    "c4": ("C4 Rich prompt, cited", "The same profile with source citations added."),
    "s2a": ("S2-A Anchor", 'The fixed wrapper with no country named. The reference point for "no context".'),
    "s2b": ("S2-B Matched base", "Wrapper and country, nothing else. Every other condition is compared with this one."),
    "s2x": ("S2-X Content only", "Cultural exposition, with every label cue taken out."),
    "s2l": ("S2-L Cues only", "Label cues, with no cultural exposition."),
    "s2xl": ("S2-XL Content and cues", "Both parts together, inside the same fixed wrapper."),
    "s2m": ("S2-M Mismatched content", "Cultural exposition that belongs to another country. It shows whether the "
            "right culture matters, or whether any long text does the same."),
    "s2h": ("S2-H Historical bridge", "The original Study 1 prompt, unchanged byte for byte. It links Study 2 to "
            "Study 1."),
}


def composition(code: str) -> list:
    """What is inside: [(part, state)] with state Included, Left out, Another country or No system prompt."""
    has_system = code not in ("c1", "c2")
    country = code not in ("s2a", "c1")
    content = code in ("c3", "c4", "s2x", "s2xl", "s2h")
    cues = code in ("c3", "c4", "s2l", "s2xl", "s2h")
    return [
        ("Wrapper", "Included" if has_system else "No system prompt"),
        ("Country named", "Included" if country else "Left out"),
        ("Cultural content", "Another country" if code == "s2m" else ("Included" if content else "Left out")),
        ("Label cues", "Included" if cues else "Left out"),
    ]


def measured_tokens(culture: str, code: str, pilot_path: Path = APP_DIR / "docs" / "pilot_summary.json"):
    """(mean input tokens, model) measured in the pilot, or None. The pilot ran the German context only."""
    if culture != "german" or not Path(pilot_path).is_file():
        return None
    try:
        runs = json.loads(Path(pilot_path).read_text(encoding="utf-8"))
    except ValueError:
        return None
    for run in runs:
        pc = (run.get("per_code") or {}).get(code)
        if pc and pc.get("input_tokens_mean") is not None:
            return pc["input_tokens_mean"], run.get("model")
    return None


def partition_agreement(path: Path = AGREEMENT_FILE):
    """(agreed units, units) of the two independent blind coders, or None when the record is absent."""
    if not Path(path).is_file():
        return None
    m = re.search(r"^\|\s*advisor vs Codex\s*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|", Path(path).read_text(encoding="utf-8"),
                  re.M)
    if not m:
        return None
    n, pct = int(m.group(1)), float(m.group(2))
    return int(round(n * pct / 100)), n


def boundary_ids(path: Path = BOUNDARY_FILE) -> frozenset:
    """Unit ids listed in prompts/study2/BOUNDARY_SENTENCES.md (house standard Section 4: boundary sentences)."""
    p = Path(path)
    if not p.is_file():
        return frozenset()
    key = (str(p), p.stat().st_mtime_ns)
    if _boundary_cache.get("key") != key:
        ids = [m.group(1) for m in (re.match(r"^\|\s*([A-Z]{2}-\d+)\s*\|", line)
                                    for line in p.read_text(encoding="utf-8").splitlines()) if m]
        _boundary_cache.update(key=key, ids=frozenset(ids))
    return _boundary_cache["ids"]


_boundary_cache = {}


def boundary_count(path: Path = BOUNDARY_FILE):
    if not Path(path).is_file():
        return None
    return len(boundary_ids(path))


def coding_record(path: Path = AGREEMENT_FILE):
    """What the Prompts screen says about the coding (D12), read from the agreement record.

    Returns {"agreed", "units", "kappa", "contexts": {context: units}, "headings"} for the pair advisor vs Codex,
    or None when the record is absent.
    """
    p = Path(path)
    if not p.is_file():
        return None
    text = p.read_text(encoding="utf-8")
    agree = partition_agreement(p)
    if not agree:
        return None
    m = re.search(r"^\|\s*advisor vs Codex\s*\|\s*\d+\s*\|\s*[\d.]+\s*\|\s*([\d.]+)\s*\|", text, re.M)
    contexts = {c: int(n) for c, n in re.findall(r"^\|\s*advisor vs Codex\s*\|\s*([a-z]+)\s*\|\s*(\d+)\s*\|", text, re.M)}
    h = re.search(r"the (\d+) heading units", text)
    return {"agreed": agree[0], "units": agree[1], "kappa": m.group(1) if m else None, "contexts": contexts,
            "headings": int(h.group(1)) if h else None}


def coding_sentences(rec: dict, n_boundary) -> str:
    """D12: the coding in the words of the registration (docs/STUDY2_PREREGISTRATION.md on branch study2, lines 21
    to 23: "Two blind codings were made, each without knowledge of the automatic proposal and of the other coding:
    one by a model-assisted advisor, on its own segmentation of 221 units, before any proposal existed; one by
    Codex, from the unit list, under the definitions of protocol version 1.1.")."""
    six = len(rec["contexts"]) == 6 and sum(rec["contexts"].values()) == rec["units"]
    where = (f" (all six contexts, {min(rec['contexts'].values())} to {max(rec['contexts'].values())} units each)"
             if six else "")
    out = (f"{rec['agreed']} of {rec['units']} sentence units{where} were coded the same way by two blind coders, "
           "each without knowledge of the automatic proposal and of the other coding: a model-assisted advisor, on its "
           f"own segmentation of {rec['units']} units, before any proposal existed, and Codex, from the unit list, "
           "under the definitions of protocol version 1.1"
           + (f" (Cohen's kappa {rec['kappa']})." if rec.get("kappa") else "."))
    if rec.get("headings"):
        out += f" The {rec['headings']} heading units are left out."
    if n_boundary:
        out += (f" {n_boundary} boundary sentences are listed openly in prompts/study2/BOUNDARY_SENTENCES.md and "
                "carry the mark Boundary below.")
    return out


# ---------------------------------------------------------------------------
# Prompt sets (never under prompts/)
# ---------------------------------------------------------------------------
STUDY1_FILES = tuple(f"{BY_KEY[k]['prefix']}_{v}.txt" for k in BY_KEY for v in ("uncited", "cited"))
_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,59}$")


class PromptSetError(ValueError):
    pass


def list_prompt_sets(root: Path = None) -> list:
    root = Path(root or PROMPT_SETS_DIR)
    return sorted(d.name for d in root.iterdir() if d.is_dir()) if root.is_dir() else []


def missing_files(prompts_dir: Path) -> list:
    return [f for f in STUDY1_FILES if not (Path(prompts_dir) / f).is_file()]


def create_prompt_set(name: str, source_dir: Path = PROMPTS_DIR, root: Path = None,
                      app_dir: Path = APP_DIR) -> Path:
    """Copy the twelve Study 1 prompt files into prompt_sets/<name>/ (a new folder, never under prompts/)."""
    from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
    name = (name or "").strip()
    if not _NAME.match(name):
        raise PromptSetError("Use letters, numbers, spaces, hyphens or underscores for the name (up to 60).")
    dest = Path(root or PROMPT_SETS_DIR) / name
    try:
        refuse_protected_output(dest, app_dir)
    except ArchiveWriteRefused as e:
        raise PromptSetError(str(e)) from e
    if dest.exists():
        raise PromptSetError(f"A prompt set named {name} already exists. Choose another name.")
    missing = missing_files(source_dir)
    if missing:
        raise PromptSetError("These prompt files are missing, so no copy was made: " + ", ".join(missing))
    dest.mkdir(parents=True)
    for f in STUDY1_FILES:
        shutil.copyfile(Path(source_dir) / f, dest / f)
    return dest


def is_archived(prompts_dir: Path, app_dir: Path = APP_DIR) -> bool:
    """True when the folder is the archived prompts/ folder (or inside it): never editable."""
    p = Path(prompts_dir).resolve()
    a = (Path(app_dir) / "prompts").resolve()
    if p == a or a in p.parents:
        return True
    from ui.data.guard import is_protected
    return is_protected(p)   # prompts/ of any Emometria checkout


def save_prompt(prompts_dir: Path, filename: str, text: str, app_dir: Path = APP_DIR) -> Path:
    """Save one edited prompt of a prompt set; refused for the archived prompts."""
    from ui.data.guard import refuse_protected_output
    if is_archived(prompts_dir, app_dir):
        raise PromptSetError("Archived prompts are read only. Save as a new prompt set to edit.")
    target = Path(prompts_dir) / filename
    refuse_protected_output(target.parent, app_dir)
    target.write_text(text, encoding="utf-8")
    return target
