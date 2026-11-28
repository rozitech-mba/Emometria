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
    "bridge": ("Wrapper sentences that only introduce or refer back to the content and cue slots "
               "(such as 'When making your prediction, apply the following cultural knowledge:' and "
               "'Use this cultural knowledge to inform your emotion prediction.') are tagged wrapper/bridge. "
               "They are included when at least one slot is present (s2x, s2l, s2xl) and omitted in s2a "
               "and s2b. The opening bridge sits before the content slot, the closing bridge after the "
               "cues slot, as in the original profile. Default proposal; the PI can override it at CP1."),
    "opening_split": ("Where role framing and country identification share one sentence ('You are an "
                      "emotion classification system with expertise in the emotional expression patterns "
                      "of German culture.'), s2a keeps the role part ('You are an emotion classification "
                      "system.') and omits the country part; every other condition keeps the full sentence. "
                      "Proposed, not decided: the PI confirms at CP1."),
    "cue_classes": ("numeric: a proportion or count of labels or sentiment. directive: an instruction "
                    "that steers label choice, with or without a number. benchmark_reference: a reference "
                    "to the dataset, benchmark, annotators or respondents that conveys expected answers. "
                    "A condition is 'without cues' only when all three classes are absent. A sentence that "
                    "carries cultural exposition and a cue is mixed and gets a split or removal proposal "
                    "with a reason. When in doubt between content and a cue class, the proposal is mixed "
                    "and the PI decides."),
    "wrapper_closing": ("The six profiles contain no closing output-format rule (the format rule is in the "
                        "opening task sentence and in the user message), so the wrapper closing slot is "
                        "empty in every context."),
    "line_drawn": ("Proposals draw the line as follows: a sentence is a cue when it gives a label or "
                   "sentiment proportion, refers to the dataset, benchmark, annotators or model accuracy, "
                   "or addresses the classification task, the prediction or the text being classified "
                   "(including base-rate statements framed for classification). A sentence that describes "
                   "how people in the culture express or appraise a kind of situation stays content even "
                   "when it names the label that follows; such sentences are listed as boundary notes."),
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
    lines = ["# Study 2 sentence partition: candidates and proposals", "",
             "Status: **proposed**. Every row is a proposal for the PI's decision at Checkpoint 1; "
             "nothing is built from it until the PI approves decisions.yaml. Automatic tags come from "
             f"{AUDIT_VERSION} (a candidate finder that does not prove the absence of leakage); the "
             "proposed tag is the agent's review of every row.", "",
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
            body.append(f"| {r['id']} | {md_cell(r['text'])} | {r['auto_tag']} ({r['auto_confidence']:.2f}) | "
                        f"**{r['tag']}** | {r['confidence']:.2f} | {md_cell(prop)} | {md_cell(reason)} |")
        body.append("")
    return "\n".join(lines + summary + [""] + body)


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
