"""
Emometria, agreement between the blind codings and the approved partition (protocol 1.2 Section 3.2;
CP1 reply Section 4). Offline.

Levels: wrapper (any wrapper tag), content, cue (any cues/ tag or mixed). For the approved partition a
unit is cue when any part of it goes to the cues slot.

Units: the 251 units of prompts/study2/SENTENCES.json, of which the 30 section-heading units are left out
of every figure (they carry no statement of their own); figures are on the 221 sentence units. The
advisor coded its own segmentation (docs/review/advisor_units.json): each approved unit takes the tag of
the advisor unit of the same context whose text contains it after whitespace normalisation (if a unit
spans two advisor units, the one with the larger character overlap).

    python tools/partition_agreement.py         writes docs/review/PARTITION_AGREEMENT.md
"""

from __future__ import annotations

import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
REVIEW = REPO_ROOT / "docs" / "review"
LEVELS = ("wrapper", "content", "cue")
CONTEXT_OF = {"US": "english", "DE": "german", "AE": "arabic", "ET": "amharic", "IN": "hindi", "MX": "spanish"}
HEADING = re.compile(r"^\*\*.+\*\*$")

# Clause of protocol 1.2 Section 3.2 that makes each approved cue unit a cue (used to resolve a
# disagreement where a coder coded the unit as content).
CUE_CLAUSES = {
    "DE-36": "(a) and (c): many situations elicit neutral responses, framed as critical for classification",
    "DE-37": "(a) and (b): proportion of neutral labels in the CuLEmo dataset",
    "DE-42": "(c), cue part: directs attention to the rate of neutral responses",
    "DE-43": "(c): instructs a preference for neutral",
    "AE-38": "(a): high neutral proportion (58 percent)",
    "AE-41": "(c), cue part: directs attention to the proportion of neutral responses",
    "ET-09": "(b): accuracy of LLM classification and model training data",
    "ET-39": "(a) and (b): proportion of anger in the CuLEmo data",
    "ET-42": "(c), cue part: directs attention to a tendency toward anger over neutrality",
    "IN-36": "(a) and (b): proportion of negative sentiment and agreement scores in the CuLEmo data",
    "IN-41": "(c), cue part: directs attention to the proportion of negative responses",
    "MX-38": "(a): negative sentiment proportion (48 percent)",
}


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def level(tag: str) -> str:
    if tag.startswith("wrapper"):
        return "wrapper"
    if tag.startswith("cues/") or tag == "mixed":
        return "cue"
    return "content"


def approved_level(row: dict) -> str:
    if row["tag"] == "mixed":
        res = row["resolution"]
        if res["action"] == "assign":
            return level(res["tag"])
        if res["action"] == "split":
            return "cue" if any(p["tag"].startswith("cues/") for p in res["parts"]) else "content"
        return "content"  # removed from every condition: no cue in any slot
    return level(row["tag"])


def map_advisor(units: list, advisor_units: list) -> dict:
    """SENTENCES unit id -> advisor unit id (containment, else larger character overlap)."""
    out = {}
    for u in units:
        cc = u["id"][:2]
        t = norm(u["text"])
        same = [a for a in advisor_units if a["context"] == cc]
        inside = [a for a in same if t in norm(a["text"])]
        if inside:
            out[u["id"]] = min(inside, key=lambda a: len(a["text"]))["id"]
            continue
        def overlap(a):
            m = SequenceMatcher(None, t, norm(a["text"])).find_longest_match(0, len(t), 0, len(norm(a["text"])))
            return m.size
        best = max(same, key=overlap)
        if overlap(best) > 0:
            out[u["id"]] = best["id"]
    return out


def kappa(pairs: list) -> float:
    n = len(pairs)
    if n == 0:
        return float("nan")
    po = sum(1 for a, b in pairs if a == b) / n
    pe = sum((sum(1 for a, _ in pairs if a == k) / n) * (sum(1 for _, b in pairs if b == k) / n) for k in LEVELS)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def table(pairs: list) -> dict:
    return {a: {b: sum(1 for x, y in pairs if x == a and y == b) for b in LEVELS} for a in LEVELS}


def load(repo_root: Path = REPO_ROOT) -> dict:
    sentences = json.loads((repo_root / "prompts/study2/SENTENCES.json").read_text(encoding="utf-8"))["units"]
    decisions = yaml.safe_load((repo_root / "prompts/study2/decisions.yaml").read_text(encoding="utf-8"))
    rows = {r["id"]: r for c in decisions["contexts"].values() for r in c["sentences"]}
    advisor_units = json.loads((repo_root / "docs/review/advisor_units.json").read_text(encoding="utf-8"))
    advisor = {c["id"]: c for c in json.loads(
        (repo_root / "docs/review/blind_coding_advisor.json").read_text(encoding="utf-8"))["codings"]}
    codex = {c["id"]: c for c in json.loads((repo_root / "docs/review/blind_coding_codex.json").read_text(encoding="utf-8"))}
    return {"sentences": sentences, "rows": rows, "advisor_units": advisor_units, "advisor": advisor,
            "codex": codex}


def compute(data: dict) -> dict:
    sentences, rows = data["sentences"], data["rows"]
    headings = [u for u in sentences if HEADING.match(u["text"])]
    units = [u for u in sentences if not HEADING.match(u["text"])]
    amap = map_advisor(units, data["advisor_units"])
    adv_text = {a["id"]: a["text"] for a in data["advisor_units"]}
    coded = {}
    for u in units:
        uid = u["id"]
        coded[uid] = {
            "approved": approved_level(rows[uid]),
            "codex": level(data["codex"][uid]["tag"]),
            "advisor": level(data["advisor"][amap[uid]]["tag"]) if uid in amap else None,
            "auto": level(rows[uid]["auto_tag"]),
        }
    pairs = {"advisor vs approved": ("advisor", "approved"), "Codex vs approved": ("codex", "approved"),
             "advisor vs Codex": ("advisor", "codex"), "automatic proposal vs approved": ("auto", "approved")}
    results = {}
    for name, (x, y) in pairs.items():
        per = {}
        for scope in ["overall"] + list(CONTEXT_OF.values()):
            ps = [(coded[u["id"]][x], coded[u["id"]][y]) for u in units
                  if (scope == "overall" or CONTEXT_OF[u["id"][:2]] == scope)
                  and coded[u["id"]][x] is not None and coded[u["id"]][y] is not None]
            per[scope] = {"n": len(ps), "agreement": sum(a == b for a, b in ps) / len(ps) if ps else float("nan"),
                          "kappa": kappa(ps), "table": table(ps)}
        results[name] = per
    disagreements = []
    for u in units:
        c = coded[u["id"]]
        for coder in ("advisor", "codex", "auto"):
            if c[coder] is not None and c[coder] != c["approved"]:
                disagreements.append({"id": u["id"], "text": u["text"], "coder": coder, "coder_level": c[coder],
                                      "approved": c["approved"], **resolve(u["id"], coder, c, data, amap)})
    codex_format = sorted(i for i, cc in data["codex"].items() if cc["tag"] == "wrapper/format")
    heading_ids = sorted(u["id"] for u in headings)
    return {"units": len(units), "headings": heading_ids, "advisor_map": amap, "coded": coded,
            "results": results, "disagreements": disagreements,
            "codex_format_equals_headings": codex_format == heading_ids,
            "codex_format_not_headings": sorted(set(codex_format) - set(heading_ids)),
            "codex_heading_tags": sorted({data["codex"][i]["tag"] for i in heading_ids}),
            "advisor_coded_headings": sum(1 for a in data["advisor_units"] if HEADING.match(norm(a["text"]))),
            "advisor_text": adv_text}


def resolve(uid, coder, c, data, amap) -> dict:
    """Resolution of one disagreement (CP1 reply Section 4)."""
    if coder == "codex":
        cue_part = data["codex"][uid].get("cue_part")
    elif coder == "advisor":
        cue_part = data["advisor"][amap[uid]].get("cue_part")
    else:
        cue_part = None
    if coder == "auto":
        return {"cue_part": cue_part, "resolution": "automatic candidate, not a coding; the PI decided at CP1"}
    if c[coder] == "cue" and c["approved"] == "content":
        return {"cue_part": cue_part, "stop": None,
                "resolution": "needs a check of the quoted part against (a) to (c) of Section 3.2"}
    if c[coder] == "content" and c["approved"] == "cue":
        return {"cue_part": cue_part, "resolution": f"cue under Section 3.2 {CUE_CLAUSES.get(uid, '(clause not recorded)')}"}
    return {"cue_part": cue_part, "resolution": "approved tag stands (wrapper as defined in Section 3.1)"}


def fmt(x):
    return "n/a" if x != x else f"{x:.3f}"


def markdown(res: dict) -> str:
    L = ["# Partition agreement", "",
         "Written by `tools/partition_agreement.py` (protocol 1.2 Section 3.2; CP1 reply Section 4). Levels: wrapper "
         "(any wrapper tag), content, cue (any cues/ tag or mixed; for the approved partition a unit is cue when any "
         "part of it goes to the cues slot).", "",
         "Inputs: `prompts/study2/SENTENCES.json`, `prompts/study2/decisions.yaml` (approved at CP1), "
         "`docs/review/blind_coding_advisor.json` with `docs/review/advisor_units.json` (coded before any proposal "
         "existed, on the coder's own segmentation of 221 units), `docs/review/blind_coding_codex.json` (coded from "
         "SENTENCES.json under the definitions of protocol version 1.1; the line of Section 3.2 was fixed afterwards, "
         "at Checkpoint 1). The automatic proposal is the detector's tag (`auto_tag`).", "",
         f"Units: {res['units']} sentence units are compared; the {len(res['headings'])} heading units of SENTENCES.json "
         "carry no statement of their own, travel with the content of their section and are left out of every figure.", "",
         f"- Advisor: {len(res['headings'])} heading units not coded separately ({res['advisor_coded_headings']} advisor "
         f"units are headings); every one of the {res['units']} sentence units maps to an advisor unit "
         f"({len(res['advisor_map'])} mapped, {len(set(res['advisor_map'].values()))} distinct advisor units).",
         f"- Codex: {len(res['headings'])} heading units, tagged {', '.join(res['codex_heading_tags'])}. The units Codex "
         f"tagged wrapper/format are exactly the heading units: {'yes' if res['codex_format_equals_headings'] else 'no'}"
         + (f"; others: {', '.join(res['codex_format_not_headings'])} (listed as disagreements)" if res['codex_format_not_headings'] else "") + ".",
         "", "## Overall", "", "| pair | units compared | percent agreement | Cohen's kappa |", "|---|---|---|---|"]
    for name, per in res["results"].items():
        o = per["overall"]
        L.append(f"| {name} | {o['n']} | {100 * o['agreement']:.1f} | {fmt(o['kappa'])} |")
    L += ["", "## Per context", "", "| pair | context | units | percent agreement | Cohen's kappa |", "|---|---|---|---|---|"]
    for name, per in res["results"].items():
        for scope, o in per.items():
            if scope != "overall":
                L.append(f"| {name} | {scope} | {o['n']} | {100 * o['agreement']:.1f} | {fmt(o['kappa'])} |")
    L += ["", "Cohen's kappa is undefined (n/a) where both sides use a single level (for example the USA, which has "
          "no cue unit), because chance agreement is then 1.", "", "## 3 x 3 tables (rows: first in the pair; columns: second)", ""]
    for name, per in res["results"].items():
        for scope, o in per.items():
            t = o["table"]
            L += [f"{name}, {scope}:", "", "| | wrapper | content | cue |", "|---|---|---|---|"]
            for a in LEVELS:
                L.append(f"| {a} | {t[a]['wrapper']} | {t[a]['content']} | {t[a]['cue']} |")
            L.append("")
    L += ["## Disagreements", ""]
    coder_dis = [d for d in res["disagreements"] if d["coder"] != "auto"]
    if not coder_dis:
        L += ["No disagreement between either coder and the approved partition at the three levels. The resolution "
              "rule of the CP1 reply (Section 4) therefore has no unit to act on: no unit coded as cue by Codex is "
              "held as content, and no unit coded as content by Codex is held as cue.", ""]
    L += ["| id | text | source | its level | cue part quoted | approved | resolution |", "|---|---|---|---|---|---|---|"]
    for d in res["disagreements"]:
        L.append(f"| {d['id']} | {d['text'].replace('|', '/')} | {d['coder']} | {d['coder_level']} | "
                 f"{(d.get('cue_part') or '').replace('|', '/')} | {d['approved']} | {d['resolution']} |")
    return "\n".join(L) + "\n"


def main() -> int:
    res = compute(load())
    stops = [d for d in res["disagreements"] if d["coder"] == "codex" and d["coder_level"] == "cue"
             and d["approved"] == "content"]
    (REVIEW / "PARTITION_AGREEMENT.md").write_text(markdown(res), encoding="utf-8")
    # Units a coder coded as cue and the approved partition holds as content go to BOUNDARY_SENTENCES.md.
    notes = {d["id"]: f"{d['coder']} coded cue; {d['resolution']}" for d in res["disagreements"]
             if d["coder"] in ("codex", "advisor") and d["coder_level"] == "cue" and d["approved"] == "content"}
    (REVIEW / "agreement_boundary_notes.json").write_text(json.dumps(notes, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {REVIEW / 'PARTITION_AGREEMENT.md'}")
    if stops:
        print("Codex coded these units as cue; the approved partition holds them as content; check against (a) to (c):")
        for d in stops:
            print(f"  {d['id']}: {d.get('cue_part')}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
