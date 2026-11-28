"""
Emometria, Study 2 prompt builder.

Reads prompts/study2/decisions.yaml and writes, per approved context, the Study 2
system prompts from one template with a fixed slot order:

    WRAPPER opening  (role, country identification, task instruction; verbatim)
    BRIDGE opening   (wrapper/bridge, position open; only when a slot is present)
    CONTENT slot     (sentences tagged content, original paragraphs kept)
    CUES slot        (sentences tagged cues/*, original order, one paragraph)
    BRIDGE closing   (wrapper/bridge, position close; only when a slot is present)
    WRAPPER closing  (any other wrapper sentence outside the opening; empty in all six profiles)

Conditions: s2a (opening with the role part only, no country identification),
s2b (opening), s2x (content), s2l (cues), s2xl (content and cues), s2m (the
donor context's approved content under the fixed rotation of protocol 1.1
Section 3.3, five cue contexts only, built only when target and donor are both
approved), s2h (the Study 1 uncited file, byte for byte). A context without a
cue package builds s2a, s2b and s2x only.

Refuses every context whose status is not 'approved'. --provisional builds from
proposed decisions for token counting only, and only outside prompts/study2/.

    python build_study2_prompts.py --decisions prompts/study2/decisions.yaml
    python build_study2_prompts.py --decisions prompts/study2/decisions.yaml --provisional --out-dir study2_runs/_dryrun/provisional_prompts
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from prompt_audit import CUE_TAGS, RULES, final_units, split_units
from study2_config import S2M_DONOR

REPO_ROOT = Path(__file__).resolve().parent
PROMPTS_DIR = REPO_ROOT / "prompts"
STUDY2_DIR = PROMPTS_DIR / "study2"
BUILDER_VERSION = "study2-builder-1"
SLOT_CODES = ("s2x", "s2l", "s2xl", "s2m")


class BuildRefused(RuntimeError):
    pass


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _join(units: list) -> str:
    return " ".join(u["text"] for u in units)


def _paragraphs(units: list) -> list:
    """Group units by their original paragraph, keeping order; one string per paragraph."""
    out, current, last = [], [], None
    for u in units:
        if last is not None and u["paragraph"] != last:
            out.append(_join(current))
            current = []
        current.append(u)
        last = u["paragraph"]
    if current:
        out.append(_join(current))
    return out


class ContextParts:
    """The resolved units of one context, sorted into template slots."""

    def __init__(self, culture: str, ctx: dict, source_root: Path):
        self.culture = culture
        self.ctx = ctx
        self.prefix = ctx["prefix"]
        src = Path(source_root) / ctx["source"]
        raw = src.read_bytes()
        if sha256_bytes(raw) != ctx["source_sha256"]:
            raise BuildRefused(f"{culture}: {ctx['source']} does not match source_sha256 in decisions.yaml.")
        fresh = [(u["id"], u["text"]) for u in split_units(raw.decode("utf-8"), ctx["cc"])]
        listed = [(r["id"], r["text"]) for r in ctx["sentences"]]
        if fresh != listed:
            raise BuildRefused(f"{culture}: the sentence list in decisions.yaml does not match {ctx['source']}.")
        self.source_path = src
        units = final_units(ctx["sentences"])
        first = units[0]["paragraph"]
        self.opening = [u for u in units if u["paragraph"] == first and u["tag"].startswith("wrapper/")
                        and u["tag"] != "wrapper/bridge"]
        self.bridge_open = [u for u in units if u["tag"] == "wrapper/bridge" and u.get("bridge_position") == "open"]
        self.bridge_close = [u for u in units if u["tag"] == "wrapper/bridge" and u.get("bridge_position") == "close"]
        self.content = [u for u in units if u["tag"] == "content"]
        self.cues = [u for u in units if u["tag"] in CUE_TAGS]
        self.closing = [u for u in units if u["tag"].startswith("wrapper/") and u["tag"] != "wrapper/bridge"
                        and u["paragraph"] != first]
        unknown = [u["id"] for u in units if u not in self.opening + self.bridge_open + self.bridge_close
                   + self.content + self.cues + self.closing]
        if unknown:
            raise BuildRefused(f"{culture}: units without a template slot: {', '.join(unknown)}")

    def opening_for(self, code: str) -> list:
        if code != "s2a":
            return self.opening
        out = []
        for u in self.opening:
            if u["tag"] == "wrapper/country_identification":
                continue
            if u.get("s2a_text"):
                u = dict(u, text=u["s2a_text"], id=f"{u['id']}(s2a)")
            out.append(u)
        return out

    def compose(self, code: str, donor_content=None):
        """Return (text, ordered unit ids) for a built condition."""
        content = {"s2x": self.content, "s2xl": self.content, "s2m": donor_content}.get(code, [])
        cues = self.cues if code in ("s2l", "s2xl") else []
        blocks, ids = [], []
        opening = self.opening_for(code)
        blocks.append(_join(opening))
        ids += [u["id"] for u in opening]
        slot = code in SLOT_CODES
        if slot and self.bridge_open:
            blocks.append(_join(self.bridge_open))
            ids += [u["id"] for u in self.bridge_open]
        if content:
            blocks += _paragraphs(content)
            ids += [u["id"] for u in content]
        if cues:
            blocks.append(_join(cues))
            ids += [u["id"] for u in cues]
        if slot and self.bridge_close:
            blocks.append(_join(self.bridge_close))
            ids += [u["id"] for u in self.bridge_close]
        if self.closing:
            blocks.append(_join(self.closing))
            ids += [u["id"] for u in self.closing]
        return "\n\n".join(b for b in blocks if b), ids


def _check_out_dir(out_dir: Path, provisional: bool):
    out = Path(out_dir).resolve()
    prompts = PROMPTS_DIR.resolve()
    study2 = STUDY2_DIR.resolve()
    if out == prompts or (prompts in out.parents and not (out == study2 or study2 in out.parents)):
        raise BuildRefused(f"Refused: {out} would write among the Study 1 prompt files.")
    if provisional and (out == study2):
        raise BuildRefused("Refused: provisional prompts are never written to prompts/study2/.")
    return out


def build(decisions_path: Path, out_dir: Path, provisional: bool = False,
          source_root: Path = REPO_ROOT) -> dict:
    decisions_path = Path(decisions_path)
    out = _check_out_dir(out_dir, provisional)
    raw_decisions = decisions_path.read_bytes()
    decisions = yaml.safe_load(raw_decisions)
    synthetic = bool(decisions.get("synthetic"))
    rotation = decisions.get("s2m_rotation") if synthetic else S2M_DONOR
    contexts = decisions["contexts"]

    eligible = {c for c, ctx in contexts.items() if provisional or ctx.get("status") == "approved"}
    if not eligible:
        raise BuildRefused("Refused: no context in the decisions file is approved; nothing was written. "
                           "The PI approves contexts at Checkpoint 1.")
    parts = {c: ContextParts(c, contexts[c], source_root) for c in contexts if c in eligible}
    out.mkdir(parents=True, exist_ok=True)

    manifest = {"schema": "emometria-study2-prompt-manifest/1", "builder_version": BUILDER_VERSION,
                "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "provisional": provisional, "synthetic": synthetic,
                "decisions_file": str(decisions_path), "decisions_sha256": sha256_bytes(raw_decisions),
                "rules": {"bridge": RULES["bridge"], "opening_split": RULES["opening_split"],
                          "wrapper_closing": RULES["wrapper_closing"],
                          "s2m_rotation": dict(rotation or {})},
                "slot_order": ["wrapper opening", "bridge (open)", "content", "cues", "bridge (close)",
                               "wrapper closing"],
                "contexts": {}}
    log = ["# Study 2 prompt build log", "",
           f"Builder {BUILDER_VERSION}, {manifest['created_utc']}, decisions sha256 "
           f"{manifest['decisions_sha256']}." + (" PROVISIONAL: built from proposed decisions for token "
                                                 "counting only; never used for a live run." if provisional else ""),
           ""]
    diffs = ["# s2xl against the original uncited profile (C3), per context", "",
             f"Bridge rule: {RULES['bridge']}", "",
             "Each line is one unit. Lines starting with '-' are in the original profile only, lines "
             "starting with '+' are in s2xl only (split parts and cues moved to the cues slot appear as a "
             "removal and an addition).", ""]
    status_code = 0
    for culture, ctx in contexts.items():
        entry = {"status": ctx.get("status"), "built_conditions": [], "not_built": {}, "s2m_donor": None,
                 "files": {}}
        manifest["contexts"][culture] = entry
        if culture not in eligible:
            entry["not_built"] = {"all": f"status is {ctx.get('status')!r}, not 'approved'"}
            log.append(f"- {culture}: REFUSED, status {ctx.get('status')!r}; nothing built.")
            status_code = 2
            continue
        p = parts[culture]
        has_cues = bool(p.cues)
        codes = ["s2a", "s2b", "s2x"]
        if has_cues:
            codes += ["s2l", "s2xl"]
            donor = (rotation or {}).get(culture)
            if donor is None:
                entry["not_built"]["s2m"] = "not one of the five cue contexts of the rotation"
            elif donor not in parts:
                entry["not_built"]["s2m"] = f"donor context {donor} is not approved"
            else:
                codes.append("s2m")
                entry["s2m_donor"] = donor
            codes.append("s2h")
        else:
            for c in ("s2l", "s2xl", "s2m", "s2h"):
                entry["not_built"][c] = "no cue package in the decisions (protocol Section 3.4: content check only)"
        for code in codes:
            path = out / f"{p.prefix}_{code}.txt"
            if code == "s2h":
                shutil.copyfile(p.source_path, path)
                ids = [r["id"] for r in ctx["sentences"]]
            else:
                donor_content = parts[entry["s2m_donor"]].content if code == "s2m" else None
                text, ids = p.compose(code, donor_content)
                path.write_text(text, encoding="utf-8")
            data = path.read_bytes()
            text = data.decode("utf-8")
            entry["files"][code] = {"file": path.name, "sha256": sha256_bytes(data),
                                    "words": len(text.split()), "chars": len(text), "sentence_ids": ids}
            if code == "s2m":
                entry["files"][code]["donor_context"] = entry["s2m_donor"]
        entry["built_conditions"] = codes
        reason = "cue package present" if has_cues else "no cue package"
        extra = f"; s2m content from {entry['s2m_donor']}" if entry["s2m_donor"] else ""
        skipped = "; ".join(f"{c}: {r}" for c, r in entry["not_built"].items())
        log.append(f"- {culture}: built {', '.join(codes)} ({reason}{extra})" + (f". Not built: {skipped}" if skipped else "."))
        if "s2xl" in codes:
            original = [u["text"] for u in split_units(p.source_path.read_text(encoding="utf-8"), ctx["cc"])]
            built = [u["text"] for u in split_units((out / f"{p.prefix}_s2xl.txt").read_text(encoding="utf-8"),
                                                    ctx["cc"])]
            diffs += [f"## {culture} ({p.prefix}_uncited.txt to {p.prefix}_s2xl.txt)", "", "```diff"]
            diffs += [l.rstrip("\n") for l in difflib.unified_diff(original, built, "C3 (uncited)", "s2xl",
                                                                   lineterm="", n=0)]
            diffs += ["```", ""]
    (out / "PROMPT_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
    (out / "build_log.md").write_text("\n".join(log) + "\n", encoding="utf-8")
    (out / "XL_vs_C3_diff.md").write_text("\n".join(diffs) + "\n", encoding="utf-8")
    manifest["_status_code"] = status_code
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the Study 2 prompts from an approved decisions file")
    ap.add_argument("--decisions", default=str(STUDY2_DIR / "decisions.yaml"))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--provisional", action="store_true")
    ap.add_argument("--source-root", default=str(REPO_ROOT))
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir) if args.out_dir else STUDY2_DIR
    if args.provisional and not args.out_dir:
        print("Refused: --provisional needs --out-dir outside prompts/study2/.")
        return 2
    try:
        m = build(Path(args.decisions), out_dir, args.provisional, Path(args.source_root))
    except BuildRefused as e:
        print(str(e))
        return 2
    for culture, e in m["contexts"].items():
        print(f"{culture}: {', '.join(e['built_conditions']) or 'nothing built'}"
              + (f" (not built: {', '.join(e['not_built'])})" if e["not_built"] else ""))
    return m["_status_code"]


if __name__ == "__main__":
    sys.exit(main())
