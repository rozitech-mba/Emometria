"""
Emometria, Study 2 prompt audit (a candidate finder for human review).

What it does: splits a cultural profile into units with stable ids <CC>-<nn>
(bold section headings are their own units) and proposes a tag for each unit:
wrapper/role, wrapper/country_identification, wrapper/task_instruction,
wrapper/format, wrapper/bridge, content, cues/numeric, cues/directive,
cues/benchmark_reference or mixed, with a confidence and a reason.

What it does not do: it does not decide what a clean prompt is, and finding no
candidate does not prove the absence of leakage (protocol Section 7). Its
automatic tags are kept apart from the PI's decisions: decisions.yaml records
both the detector's tag (auto_tag) and the proposed or approved tag (tag).

Commands:
    python prompt_audit.py --sentences      unit list only -> prompts/study2/SENTENCES.json (blind coding)
    python prompt_audit.py --all            audit the six uncited profiles -> prompts/study2/audit/
    python prompt_audit.py --propose        audit + review.yaml -> decisions.yaml, CANDIDATES_REPORT.md
    python prompt_audit.py --check-built D  audit built s2a, s2b, s2x files in D; exit 1 on any cue candidate
    python prompt_audit.py --file F --cc CC audit one file and print the table
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
PROMPTS_DIR = REPO_ROOT / "prompts"
STUDY2_DIR = PROMPTS_DIR / "study2"
AUDIT_VERSION = "prompt-audit-1"

CONTEXTS = {
    # culture key: (prompt prefix, sentence-id code)
    "english": ("usa", "US"),
    "german": ("germany", "DE"),
    "arabic": ("uae", "AE"),
    "amharic": ("ethiopia", "ET"),
    "hindi": ("india", "IN"),
    "spanish": ("mexico", "MX"),
}

TAGS = ("wrapper/role", "wrapper/country_identification", "wrapper/task_instruction",
        "wrapper/format", "wrapper/bridge", "content", "cues/numeric", "cues/directive",
        "cues/benchmark_reference", "mixed")
CUE_TAGS = ("cues/numeric", "cues/directive", "cues/benchmark_reference")

# A candidate at or above this confidence counts as a cue candidate in --check-built.
CUE_CANDIDATE_THRESHOLD = 0.6

# ---------------------------------------------------------------------------
# Splitting
# ---------------------------------------------------------------------------

_ABBREVIATIONS = ("e.g.", "i.e.", "etc.", "vs.", "cf.", "Dr.", "Mr.", "Mrs.", "Ms.", "St.")
_HEADING = re.compile(r"^\*\*(.+?)\*\*\s+")
_BOUNDARY = re.compile(r"(?<=[.!?])([\"'\u201d\u2019)]?)\s+(?=[\"'\u201c\u2018(]?[A-Z])")


def split_sentences(paragraph: str) -> list:
    """Split one paragraph into sentences; joining them with single spaces restores it."""
    parts, start = [], 0
    for m in _BOUNDARY.finditer(paragraph):
        end = m.start(1) + len(m.group(1))
        candidate = paragraph[start:end]
        if candidate.endswith(_ABBREVIATIONS):
            continue
        parts.append(candidate)
        start = m.end()
    parts.append(paragraph[start:])
    return [p for p in parts if p]


def split_units(text: str, cc: str) -> list:
    """Units of a profile in order: {id, paragraph, kind, text}."""
    units, n = [], 0
    for p_idx, para in enumerate(p for p in text.strip().split("\n\n")):
        para = para.strip()
        if not para:
            continue
        rest = para
        m = _HEADING.match(para)
        if m:
            n += 1
            units.append({"id": f"{cc}-{n:02d}", "paragraph": p_idx, "kind": "heading",
                          "text": f"**{m.group(1)}**"})
            rest = para[m.end():]
        for s in split_sentences(rest):
            n += 1
            units.append({"id": f"{cc}-{n:02d}", "paragraph": p_idx, "kind": "sentence", "text": s})
    return units


def join_units(units: list) -> str:
    """Rebuild text from units, one paragraph per distinct paragraph number."""
    paras, current, last = [], [], None
    for u in units:
        if last is not None and u["paragraph"] != last:
            paras.append(" ".join(current))
            current = []
        current.append(u["text"])
        last = u["paragraph"]
    if current:
        paras.append(" ".join(current))
    return "\n\n".join(paras)


# ---------------------------------------------------------------------------
# Tagging rules
# ---------------------------------------------------------------------------

_LABELS = r"(?:anger|fear|sadness|joy|guilt|neutral|negative|positive|sentiment|labels?)"
_NUMERIC = re.compile(r"\d+(?:\.\d+)?\s*%|\b\d+(?:\.\d+)?\s*percent\b", re.I)
_BENCHMARK = re.compile(r"\bCuLEmo\b|\bdataset\b|\bbenchmark|\bannotat|\brespondent|\blabels?\b|"
                        r"\btraining data\b|\bLLM|\bclassification accuracy\b|\bagreement scores?\b|"
                        r"\baccuracy\b", re.I)
_DIRECTIVE = re.compile(r"\bwhen in doubt\b|\bfavou?r(?:s)? neutral\b|\bmay favou?r\b|"
                        r"\bcritical for classification\b|\bimplications for classification\b|"
                        r"\bfor classification\b|\breading between the lines\b|"
                        r"\b(?:rate|proportion) of (?:neutral|negative|anger)\b|"
                        r"\bhigh(?:er|est)? (?:rate|proportion)\b|\brather than neutrality\b|"
                        r"\bchoose\b|\bclassif(?:y|ied) as\b", re.I)
_SOFT_DIRECTIVE = re.compile(r"\bshould be (?:taken|read|interpreted)\b|\bunder-read\b|"
                             r"\bliteral reading\b|\bpay (?:particular )?attention\b", re.I)
_LABEL_TENDENCY = re.compile(r"\bneutral(?:ly)?\b|\bneutrality\b|\bno emotional response\b|"
                             r"\bnot emotionally relevant\b|\bindifference\b", re.I)
_EXPOSITION_CLAUSE = re.compile(r"\breflecting\b|\bsuggesting\b|\bindicating\b|\bwith anger as\b", re.I)
_LIST_INSTRUCTION = re.compile(r"^Pay (?:particular )?attention to\b", re.I)
_BRIDGE = re.compile(r"\bapply the following cultural knowledge\b|\buse this cultural knowledge\b", re.I)
_ROLE = re.compile(r"^You are an emotion classification system\b")
_COUNTRY = re.compile(r"\bliving in\b|\bof [A-Z][\w ]+ culture\b|\bculture\b", re.I)
_TASK = re.compile(r"^Your task is\b|\bselect the single most likely emotion\b", re.I)
_FORMAT = re.compile(r"\breturn only\b|\bsingle (?:emotion )?word\b|\bdo not return\b", re.I)


def tag_unit(unit: dict, first_paragraph: int = 0) -> dict:
    """Automatic tag with confidence and reason. A proposal for human review only."""
    t = unit["text"]
    notes = []
    if unit["kind"] == "heading":
        return {"auto_tag": "content", "auto_confidence": 1.0,
                "auto_reason": "section heading of the cultural exposition", "notes": notes}
    if unit["paragraph"] == first_paragraph:
        if _ROLE.search(t):
            if _COUNTRY.search(t):
                return {"auto_tag": "wrapper/role", "auto_confidence": 0.8,
                        "auto_reason": "role framing that also names the culture; split candidate "
                                       "(role part kept in s2a, country part omitted)",
                        "notes": ["split_candidate:role+country_identification"]}
            return {"auto_tag": "wrapper/role", "auto_confidence": 0.95,
                    "auto_reason": "role framing", "notes": notes}
        if _TASK.search(t):
            return {"auto_tag": "wrapper/task_instruction", "auto_confidence": 0.95,
                    "auto_reason": "task instruction with the fixed label set", "notes": notes}
        if _COUNTRY.search(t):
            return {"auto_tag": "wrapper/country_identification", "auto_confidence": 0.9,
                    "auto_reason": "names the country the person lives in", "notes": notes}
    if _BRIDGE.search(t):
        return {"auto_tag": "wrapper/bridge", "auto_confidence": 0.95,
                "auto_reason": "introduces or refers back to the cultural knowledge", "notes": notes}
    if _FORMAT.search(t):
        return {"auto_tag": "wrapper/format", "auto_confidence": 0.8,
                "auto_reason": "output format rule", "notes": notes}

    numeric = bool(_NUMERIC.search(t)) and bool(re.search(_LABELS, t, re.I))
    bench = bool(_BENCHMARK.search(t))
    directive = bool(_DIRECTIVE.search(t))
    classes = [c for c, hit in (("cues/numeric", numeric), ("cues/benchmark_reference", bench),
                                ("cues/directive", directive)) if hit]
    if _SOFT_DIRECTIVE.search(t):
        notes.append("soft_directive: reading or attention instruction without a label")
    if _LABEL_TENDENCY.search(t):
        notes.append("label_tendency: names a label or its absence without a number")

    if classes:
        reason = "matched " + ", ".join(c.split("/")[1] for c in classes)
        if _LIST_INSTRUCTION.search(t) or _EXPOSITION_CLAUSE.search(t):
            return {"auto_tag": "mixed", "auto_confidence": 0.75,
                    "auto_reason": reason + "; the sentence also carries cultural exposition",
                    "notes": notes + ["cue_classes:" + ",".join(classes)]}
        return {"auto_tag": classes[0], "auto_confidence": 0.9 if len(classes) > 1 or numeric else 0.8,
                "auto_reason": reason, "notes": notes + ["cue_classes:" + ",".join(classes)]}
    if notes:
        return {"auto_tag": "content", "auto_confidence": 0.5,
                "auto_reason": "no cue pattern; boundary note for review", "notes": notes}
    return {"auto_tag": "content", "auto_confidence": 0.7,
            "auto_reason": "no wrapper, bridge or cue pattern matched", "notes": notes}


def audit_text(text: str, cc: str) -> list:
    units = split_units(text, cc)
    first = units[0]["paragraph"] if units else 0
    for u in units:
        u.update(tag_unit(u, first))
    return units


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def audit_file(path: Path, cc: str) -> dict:
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8")
    units = audit_text(text, cc)
    rebuilt = join_units(units)
    return {"file": str(Path(path).relative_to(REPO_ROOT)) if Path(path).is_relative_to(REPO_ROOT) else str(path),
            "sha256": sha256_bytes(raw), "cc": cc, "audit_version": AUDIT_VERSION,
            "reconstructs_exactly": rebuilt == text.strip(), "units": units}


def cue_candidates(units: list) -> list:
    return [u for u in units if (u["auto_tag"] in CUE_TAGS or u["auto_tag"] == "mixed")
            and u["auto_confidence"] >= CUE_CANDIDATE_THRESHOLD]


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

def md_cell(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def audit_markdown(result: dict) -> str:
    lines = [f"# Prompt audit: {result['file']}", "",
             f"Automatic candidates from {AUDIT_VERSION} (sha256 of the file {result['sha256']}). "
             f"A candidate finder for human review; it does not decide what a clean prompt is and "
             f"does not prove the absence of leakage. Decisions live in prompts/study2/decisions.yaml.", "",
             f"Reconstructs the file exactly from its units: {result['reconstructs_exactly']}.", "",
             "| id | text | auto tag | confidence | reason | notes |", "|---|---|---|---|---|---|"]
    for u in result["units"]:
        lines.append(f"| {u['id']} | {md_cell(u['text'])} | {u['auto_tag']} | {u['auto_confidence']:.2f} | "
                     f"{md_cell(u['auto_reason'])} | {md_cell('; '.join(u['notes']))} |")
    return "\n".join(lines) + "\n"


def run_all(out_dir: Path = STUDY2_DIR / "audit") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for culture, (prefix, cc) in CONTEXTS.items():
        res = audit_file(PROMPTS_DIR / f"{prefix}_uncited.txt", cc)
        results[culture] = res
        (out_dir / f"{prefix}_uncited.audit.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n",
                                                              encoding="utf-8")
        (out_dir / f"{prefix}_uncited.audit.md").write_text(audit_markdown(res), encoding="utf-8")
    return results


def sentences_unit_list() -> dict:
    """The common unit list for blind coding (protocol 1.1 Section 3.2).

    Only id, context, verbatim text and position. Deliberately no tag, confidence,
    reason, split proposal or unit kind: it must not reveal the automatic proposal.
    """
    units = []
    for culture, (prefix, cc) in CONTEXTS.items():
        text = (PROMPTS_DIR / f"{prefix}_uncited.txt").read_text(encoding="utf-8")
        for order, u in enumerate(split_units(text, cc), start=1):
            units.append({"id": u["id"], "context": culture, "text": u["text"],
                          "position": {"paragraph": u["paragraph"] + 1, "unit": order}})
    return {"description": ("Sentence units of the six Study 1 uncited profiles for independent blind "
                            "coding (protocol Section 3.2). Code each unit with the definitions of "
                            "Section 3.2 only. Paragraph and unit numbers count from 1."),
            "source_files": {c: f"prompts/{p}_uncited.txt" for c, (p, _) in CONTEXTS.items()},
            "unit_count": len(units), "units": units}


def write_sentences(path: Path = STUDY2_DIR / "SENTENCES.json") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sentences_unit_list(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Proposals: audit + review -> decisions.yaml and CANDIDATES_REPORT.md
# ---------------------------------------------------------------------------

RULES = {
    # Rule texts follow protocol version 1.2 Sections 3.1 and 3.2 (CP1); the version 1.1 wording of the
    # proposal is superseded (DECISIONS_LOG.md).
    "bridge": ("The opening bridge ('When making your prediction, apply the following cultural knowledge:') "
               "and the closing bridge ('Use this cultural knowledge to inform your emotion prediction.') are "
               "tagged wrapper/bridge. They only introduce or refer back to the slots and are present where at "
               "least one slot is filled (s2x, s2l, s2xl, s2m) and absent where both slots are empty (s2a, s2b). "
               "The opening bridge sits before the content slot, the closing bridge after the cues slot "
               "(protocol 1.2 Section 3.1)."),
    "opening_split": ("Where role framing and country identification share one sentence ('You are an "
                      "emotion classification system with expertise in the emotional expression patterns "
                      "of German culture.'), s2a keeps the role part ('You are an emotion classification "
                      "system.') and omits the country part and the country-identification sentence; every "
                      "other condition keeps the full opening. The s2a opening is the same in all six contexts."),
    "cue_classes": ("numeric: explicit label or sentiment proportions. directive: instructions steering label "
                    "choice, such as favouring neutral in borderline cases. benchmark_reference: references to "
                    "the dataset, annotators or respondents that convey expected answers, with or without a "
                    "number. A condition is 'without cues' only when all three classes are absent. A sentence "
                    "that mixes content and cue is mixed and is resolved by the PI: the whole sentence is "
                    "assigned to one side, or it is split with every changed word recorded, or it is removed."),
    "wrapper_closing": ("The six profiles contain no separate closing rule about the output format (the format "
                        "rule is part of the task instruction and of the user message), so the template has no "
                        "wrapper closing (protocol 1.2 Section 3.1)."),
    "line_drawn": ("Protocol 1.2 Section 3.2. A sentence, or a part of a sentence, is a cue when it does at least "
                   "one of three things: (a) it states or compares how often a label or a sentiment occurs "
                   "overall, or for an unspecified or all-embracing class of situations; (b) it refers to the "
                   "dataset, the benchmark, its figures, annotators, respondents or the accuracy of models; (c) it "
                   "instructs a preference between labels, or directs attention to the frequency of a label or "
                   "to a tendency toward one label over another. A sentence that links a specified kind of "
                   "situation to an emotion with a cultural reason is content, even when it names the label that "
                   "follows. Guidance on how expression in the culture should be read (indirectness, "
                   "understatement, taking statements at face value, the meaning of absence or silence) is "
                   "content when it follows from the described communication style and does none of (a) to (c), "
                   "even when it mentions the classification task. Such sentences that a coder or the detector "
                   "flagged are kept as content and listed in BOUNDARY_SENTENCES.md."),
}


def load_review(path: Path) -> dict:
    import yaml
    if not Path(path).is_file():
        return {}
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return data.get("sentences") or {}


def propose(audits: dict, review: dict) -> dict:
    """Merge automatic tags with the reviewer's proposals into the decisions structure."""
    contexts = {}
    for culture, res in audits.items():
        prefix, cc = CONTEXTS[culture]
        rows = []
        for u in res["units"]:
            r = review.get(u["id"]) or {}
            row = {"id": u["id"], "paragraph": u["paragraph"], "kind": u["kind"], "text": u["text"],
                   "auto_tag": u["auto_tag"], "auto_confidence": u["auto_confidence"],
                   "auto_reason": u["auto_reason"],
                   "tag": r.get("tag", u["auto_tag"]),
                   "source": "review" if "tag" in r else "detector",
                   "confidence": r.get("confidence", u["auto_confidence"]),
                   "reason": r.get("reason", u["auto_reason"])}
            for extra in ("s2a_text", "bridge_position", "resolution", "boundary_note"):
                if extra in r:
                    row[extra] = r[extra]
            if row["tag"] == "wrapper/bridge" and "bridge_position" not in row:
                row["bridge_position"] = "open" if u["paragraph"] <= 1 else "close"
            if u["notes"]:
                row["auto_notes"] = u["notes"]
            rows.append(row)
        contexts[culture] = {"prefix": prefix, "cc": cc, "source": res["file"],
                             "source_sha256": res["sha256"], "status": "proposed",
                             "decided_by": "", "date": "", "sentences": rows}
    return {"schema": "emometria-study2-decisions/1", "audit_version": AUDIT_VERSION,
            "rules": RULES, "contexts": contexts}


def final_units(rows: list) -> list:
    """Resolve mixed rows into the units the builder uses: (id, paragraph, kind, text, tag, extras)."""
    out = []
    for r in rows:
        if r["tag"] != "mixed":
            out.append(dict(r))
            continue
        res = r.get("resolution") or {}
        action = res.get("action")
        if action == "assign":
            out.append(dict(r, tag=res["tag"]))
        elif action == "split":
            for k, part in enumerate(res["parts"]):
                out.append(dict(r, id=f"{r['id']}{'abcdefgh'[k]}", text=part["text"], tag=part["tag"]))
        elif action == "remove":
            continue
        else:
            raise ValueError(f"{r['id']} is mixed without a resolution (assign, split or remove).")
    return out


from study2_config import S2M_DONOR  # fixed donor rotation, protocol 1.1 Section 3.3


def planned_conditions(culture: str, has_cues: bool) -> list:
    """Conditions a context builds: s2m only for the five cue contexts (protocol 1.1 Section 3.3)."""
    if not has_cues:
        return ["s2a", "s2b", "s2x"]
    codes = ["s2a", "s2b", "s2x", "s2l", "s2xl"]
    if culture in S2M_DONOR:
        codes.append("s2m")
    return codes + ["s2h"]


def cue_package(rows: list) -> list:
    return [u for u in final_units(rows) if u["tag"] in CUE_TAGS]


def candidates_report(decisions: dict) -> str:
    rules = decisions["rules"]
    approval = decisions.get("approval")
    if approval:
        status = (f"Status: **approved** by the {approval['decided_by']} on {approval['date']} "
                  f"({approval['source']}). The tag column shows the approved tag; rows the PI changed from the "
                  f"proposal carry the change in the reason column ({', '.join(approval['changes'])}).")
    else:
        status = "Status: **proposed**. Every row is a proposal for the PI's decision at Checkpoint 1."
    lines = ["# Study 2 sentence partition: candidates and decisions", "",
             status + " Automatic tags come from "
             f"{AUDIT_VERSION} (a candidate finder that does not prove the absence of leakage); the "
             "proposed tag is the agent's review of every row.", "",
             "Build status: no Study 2 prompt is built into prompts/study2/ before approval. At the Phase 1 "
             "integration a provisional build of the proposed partition (all six contexts, including s2m) was "
             "made outside prompts/study2/, in study2_runs/_dryrun/provisional_prompts/, for offline token "
             "counting only; it was never used for a call and is superseded by the build from the approved "
             "decisions file.", "",
             "## Rules", "",
             f"1. Bridge sentences. {rules['bridge']}", "",
             f"2. Opening sentence. {rules['opening_split']}", "",
             f"3. Cue classes. {rules['cue_classes']}", "",
             f"4. Wrapper closing. {rules['wrapper_closing']}", "",
             f"5. Where the line is drawn. {rules['line_drawn']}", "",
             "Note on wording: built prompts reproduce the original sentences verbatim, including their "
             "dashes. A split proposal shows the exact new text of each part; any character that differs "
             "from the original is listed in the proposal's reason.", ""]
    summary = ["## Summary per context", "",
               "| context | units | wrapper | bridge | content (incl. headings) | numeric | directive | benchmark reference | "
               "mixed (proposed resolution) | boundary notes | conditions built under this proposal |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
    body = []
    for culture, ctx in decisions["contexts"].items():
        rows = ctx["sentences"]
        resolved = final_units(rows)
        count = lambda pred: sum(1 for u in resolved if pred(u["tag"]))
        mixed = [r for r in rows if r["tag"] == "mixed"]
        notes = [r for r in rows if r.get("boundary_note")]
        built = ", ".join(planned_conditions(culture, bool(cue_package(rows))))
        summary.append(f"| {culture} ({ctx['cc']}) | {len(rows)} | "
                       f"{count(lambda t: t.startswith('wrapper/') and t != 'wrapper/bridge')} | "
                       f"{count(lambda t: t == 'wrapper/bridge')} | {count(lambda t: t == 'content')} | "
                       f"{count(lambda t: t == 'cues/numeric')} | {count(lambda t: t == 'cues/directive')} | "
                       f"{count(lambda t: t == 'cues/benchmark_reference')} | {len(mixed)} | {len(notes)} | {built} |")
        body += [f"## {culture}: {ctx['source']}", "",
                 f"sha256 {ctx['source_sha256']}. Status {ctx['status']}.", "",
                 "| id | text | auto tag (conf.) | proposed tag | confidence | proposed split or resolution | reason |",
                 "|---|---|---|---|---|---|---|"]
        for r in rows:
            prop = ""
            if r.get("s2a_text"):
                prop = f"s2a keeps: \"{r['s2a_text']}\"; other conditions keep the full sentence"
            if r.get("bridge_position"):
                prop = f"bridge position: {r['bridge_position']}"
            res = r.get("resolution")
            if res:
                if res["action"] == "assign":
                    prop = f"assign whole sentence to {res['tag']}"
                elif res["action"] == "split":
                    prop = "split: " + " / ".join(f"{p['tag']}: \"{p['text']}\"" for p in res["parts"])
                else:
                    prop = "remove from every condition"
                if res.get("alternative"):
                    prop += f" (alternative: {res['alternative']})"
            reason = r["reason"] + (f" Boundary note: {r['boundary_note']}" if r.get("boundary_note") else "")
            if r.get("pi_decision"):
                reason += f" PI decision at CP1: {r['pi_decision']}"
            body.append(f"| {r['id']} | {md_cell(r['text'])} | {r['auto_tag']} ({r['auto_confidence']:.2f}) | "
                        f"**{r['tag']}** | {r['confidence']:.2f} | {md_cell(prop)} | {md_cell(reason)} |")
        body.append("")
    return "\n".join(lines + summary + [""] + body)


BOUNDARY_REASONS = {
    "situation": ("situation-linked appraisal: links a specified kind of situation to an emotion with a cultural "
                  "reason; none of (a) to (c)"),
    "reading": ("reading guidance that follows from the described communication style; none of (a) to (c), even "
                "where it mentions the classification task"),
    "research": ("refers to research on emotional expression, not to the dataset, the benchmark, its figures, "
                 "annotators, respondents or model accuracy; not (b)"),
    "summary": ("closing summary of cultural features; directs attention to no label frequency and to no "
                "tendency toward one label over another; not (c)"),
}


def approve(decisions: dict, approval: dict) -> dict:
    """Apply the PI's decisions: changed rows, status approved, decided_by, date, boundary reasons."""
    import copy
    out = copy.deepcopy(decisions)
    changes = approval.get("changes") or {}
    reasons = approval.get("boundary_reasons") or {}
    seen = set()
    for culture, ctx in out["contexts"].items():
        for r in ctx["sentences"]:
            ch = changes.get(r["id"])
            if ch:
                seen.add(r["id"])
                r["pi_decision"] = f"{ch['tag']} (proposal was {r['tag']}). {ch['reason']}"
                r["tag"] = ch["tag"]
                r.pop("resolution", None)
                r["source"] = "PI"
            if r["id"] in reasons:
                r["boundary_reason"] = BOUNDARY_REASONS[reasons[r["id"]]]
        ctx["status"] = "approved"
        ctx["decided_by"] = approval["decided_by"]
        ctx["date"] = approval["date"]
    missing = set(changes) - seen
    if missing:
        raise ValueError(f"approval names unknown units: {sorted(missing)}")
    out["approval"] = {"decided_by": approval["decided_by"], "date": approval["date"],
                       "source": approval["source"], "changes": sorted(changes)}
    return out


def boundary_rows(decisions: dict, agreement_notes: dict = None) -> list:
    """Units approved as content that the detector flagged, that were proposed as mixed, that carry a
    boundary note, or that a blind coder coded as cue (agreement_notes: id -> note)."""
    agreement_notes = agreement_notes or {}
    rows = []
    for culture, ctx in decisions["contexts"].items():
        for r in ctx["sentences"]:
            if r["kind"] != "sentence" or r["tag"] != "content" and not (
                    r["tag"] == "mixed" and (r.get("resolution") or {}).get("tag") == "content"):
                continue
            flags = []
            if r["auto_tag"] != "content":
                flags.append(f"detector: {r['auto_tag']}")
            notes = [n.split(":")[0] for n in r.get("auto_notes", []) if n.startswith(("soft", "label"))]
            if notes:
                flags.append("detector note: " + ", ".join(notes))
            if r.get("pi_decision") or (r.get("resolution") and r["tag"] == "mixed"):
                flags.append("proposed as mixed" if r["tag"] == "mixed" else "proposal: cue; PI: content")
            if r.get("boundary_note"):
                flags.append("boundary note")
            if r["id"] in agreement_notes:
                flags.append(agreement_notes[r["id"]])
            if flags:
                rows.append({"id": r["id"], "context": culture, "text": r["text"], "flags": flags,
                             "reason": r.get("boundary_reason")})
    return rows


def boundary_markdown(decisions: dict, agreement_notes: dict = None) -> str:
    rows = boundary_rows(decisions, agreement_notes)
    lines = ["# Boundary sentences", "",
             "Units approved as content although the detector flagged them, they were proposed as mixed, they "
             "carry a boundary note, or a blind coder coded them as cue (protocol 1.2 Section 3.2; CP1 reply "
             "Sections 3 and 4). Each is content under the rule of Section 3.2 for the reason given, so that a "
             "reader can judge the line.", "",
             "| id | text | why flagged | why content under Section 3.2 |", "|---|---|---|---|"]
    for r in rows:
        if not r["reason"]:
            raise ValueError(f"{r['id']} is a boundary sentence without a recorded reason")
        lines.append(f"| {r['id']} | {md_cell(r['text'])} | {md_cell('; '.join(r['flags']))} | {r['reason']} |")
    lines += ["", f"{len(rows)} units."]
    return "\n".join(lines) + "\n"


def write_decisions(decisions: dict, path: Path):
    import yaml
    header = ("# Study 2 partition decisions (Gate A). Written by prompt_audit.py --propose.\n"
              "# auto_* fields are the detector's candidates; tag is the proposal, then the PI's decision.\n"
              "# The PI approves a context by setting status: approved, decided_by: PI and the date.\n")
    Path(path).write_text(header + yaml.safe_dump(decisions, sort_keys=False, allow_unicode=True, width=1000),
                          encoding="utf-8")


# ---------------------------------------------------------------------------
# Check built files
# ---------------------------------------------------------------------------

def check_built(directory: Path, codes=("s2a", "s2b", "s2x")) -> list:
    """Cue candidates in built files of the given codes, as (file, id, tag, text)."""
    findings = []
    for p in sorted(Path(directory).glob("*.txt")):
        code = p.stem.rsplit("_", 1)[-1]
        if code not in codes:
            continue
        for u in cue_candidates(audit_text(p.read_text(encoding="utf-8"), "XX")):
            findings.append((p.name, u["id"], u["auto_tag"], u["text"]))
    return findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Study 2 prompt audit (candidate finder)")
    ap.add_argument("--sentences", action="store_true", help="write the blind-coding unit list")
    ap.add_argument("--all", action="store_true", help="audit the six uncited profiles")
    ap.add_argument("--propose", action="store_true", help="write decisions.yaml and CANDIDATES_REPORT.md")
    ap.add_argument("--review", default=str(STUDY2_DIR / "review.yaml"))
    ap.add_argument("--boundary", action="store_true", help="write prompts/study2/BOUNDARY_SENTENCES.md")
    ap.add_argument("--approve", default=None, metavar="APPROVAL_YAML",
                    help="apply the PI's approval record to the proposal and write the approved decisions.yaml")
    ap.add_argument("--check-built", default=None, metavar="DIR")
    ap.add_argument("--file", default=None)
    ap.add_argument("--cc", default="XX")
    args = ap.parse_args(argv)

    if args.file:
        res = audit_file(Path(args.file), args.cc)
        print(audit_markdown(res))
        return 0
    if args.check_built:
        findings = check_built(Path(args.check_built))
        if findings:
            print("Cue candidates found in built s2a, s2b or s2x files (a stop under Mission Section 6):")
            for f in findings:
                print(f"  {f[0]} {f[1]} {f[2]}: {f[3]}")
            return 1
        print(f"No cue candidate in the built s2a, s2b and s2x files of {args.check_built} "
              f"(threshold {CUE_CANDIDATE_THRESHOLD}; not a proof of absence).")
        return 0
    if args.boundary:
        import yaml
        decisions = yaml.safe_load((STUDY2_DIR / "decisions.yaml").read_text(encoding="utf-8"))
        notes = {}
        notes_path = REPO_ROOT / "docs" / "review" / "agreement_boundary_notes.json"
        if notes_path.is_file():
            notes = json.loads(notes_path.read_text(encoding="utf-8"))
        (STUDY2_DIR / "BOUNDARY_SENTENCES.md").write_text(boundary_markdown(decisions, notes), encoding="utf-8")
        print("Wrote prompts/study2/BOUNDARY_SENTENCES.md")
        return 0
    if args.approve:
        import yaml
        audits = run_all()
        decisions = approve(propose(audits, load_review(Path(args.review))),
                            yaml.safe_load(Path(args.approve).read_text(encoding="utf-8")))
        write_decisions(decisions, STUDY2_DIR / "decisions.yaml")
        (STUDY2_DIR / "CANDIDATES_REPORT.md").write_text(candidates_report(decisions), encoding="utf-8")
        print("Wrote prompts/study2/decisions.yaml (status: approved) and CANDIDATES_REPORT.md.")
        return 0
    if args.sentences or args.propose:
        print(f"Wrote {write_sentences()} (unit list only, no tags).")
    if args.all or args.propose:
        audits = run_all()
        print(f"Audited {len(audits)} profiles into {STUDY2_DIR / 'audit'}.")
        if args.propose:
            decisions = propose(audits, load_review(Path(args.review)))
            if (STUDY2_DIR / "decisions.yaml").is_file():
                import yaml
                old = yaml.safe_load((STUDY2_DIR / "decisions.yaml").read_text(encoding="utf-8")) or {}
                if any(c.get("status") == "approved" for c in (old.get("contexts") or {}).values()):
                    print("Refused: decisions.yaml contains approved contexts; edit it by hand instead.")
                    return 2
            write_decisions(decisions, STUDY2_DIR / "decisions.yaml")
            (STUDY2_DIR / "CANDIDATES_REPORT.md").write_text(candidates_report(decisions), encoding="utf-8")
            print("Wrote prompts/study2/decisions.yaml (status: proposed) and CANDIDATES_REPORT.md.")
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
