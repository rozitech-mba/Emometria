"""
Emometria, Study 1 archive guard.

Two jobs:

1. refuse_protected_output(path): refuse any output path that lies under a
   Study 1 archive folder (results/, primary_run_data/, appendix_d_probe/,
   dissertation_ch4_export/) or under prompts/. Used by run_study2.py, by
   run_experiment.py (output-dir check at start) and by app.py
   (output-dir check in _run_experiment).

2. The Study 1 identity manifest (study1_manifest.json): sha256 of every
   archived result file, of every Study 1 prompt file, of the six data files
   and of docs/STUDY2_PROTOCOL.md. write_study1_manifest() creates it once
   (Mission Task 1.0); verify_study1_manifest() checks the tree against it.

Command line:
    python study2_guard.py verify            # exit 0 when every hash matches
    python study2_guard.py write-manifest    # Task 1.0 only; refuses to overwrite
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent

PROTECTED_DIRS = (
    "results",
    "primary_run_data",
    "appendix_d_probe",
    "dissertation_ch4_export",
    "prompts",
)

MANIFEST_NAME = "study1_manifest.json"
PROTOCOL_PATH = "docs/STUDY2_PROTOCOL.md"
PROTOCOL_SHA256 = "96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df"  # protocol version 1.2

STUDY1_MODEL_FOLDERS = (
    "anthropic--claude-opus-4.6",
    "openai--gpt-4o",
    "google--gemini-3-flash-preview",
)
STUDY1_CULTURES = ("english", "german", "arabic", "amharic", "hindi", "spanish")
STUDY1_DATA_FILES = tuple(f"data/{c}_eng.json" for c in STUDY1_CULTURES)


class ArchiveWriteRefused(RuntimeError):
    """Raised when an output path would write into the Study 1 archive or prompts/."""


def _same_file(a: Path, b: Path) -> bool:
    try:
        return a.exists() and os.path.samefile(a, b)
    except OSError:
        return False


def refuse_protected_output(path, repo_root: Path = REPO_ROOT) -> Path:
    """Return the resolved path, or raise ArchiveWriteRefused if it is protected.

    A path is protected when, after resolving symlinks and '..', it equals or lies
    under one of PROTECTED_DIRS inside repo_root.
    """
    resolved = Path(path).expanduser().resolve()
    # The path as written, with '..' removed but symlinks not followed: a protected folder that is itself a
    # symlink (for example results/ linked to an archive elsewhere) is refused under either spelling.
    lexical = Path(os.path.abspath(Path(path).expanduser()))
    root = Path(repo_root).resolve()
    lexical_root = Path(os.path.abspath(Path(repo_root).expanduser()))
    for name in PROTECTED_DIRS:
        targets = {root / name, lexical_root / name, (root / name).resolve()}
        hit = any(p == t or t in p.parents for p in (resolved, lexical) for t in targets)
        # By filesystem identity as well: on a case-insensitive disk "Prompts" is prompts/, and a link to the folder
        # under another name is the folder. Every existing ancestor of the path is compared with the folder itself
        # (Codex review of 1.1.0, section 4).
        protected = root / name
        if not hit and protected.exists():
            hit = any(_same_file(a, protected) for a in (resolved, *resolved.parents, lexical, *lexical.parents))
        if hit:
            raise ArchiveWriteRefused(
                f"Refused: the output folder {resolved} is inside {name}/, which holds "
                f"the Study 1 archive or the prompt files and must not be written to. "
                f"Choose another output folder (for example {root / 'study2_runs'} or "
                f"a folder outside the repository) and start again."
            )
    return resolved


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _manifest_entries(repo_root: Path, results_dir: Path) -> dict:
    """Collect the files the manifest covers, as {relative path: absolute path}."""
    entries = {}
    for folder in STUDY1_MODEL_FOLDERS:
        for culture in STUDY1_CULTURES:
            for k in (1, 2, 3, 4):
                p = results_dir / folder / f"{culture}_condition{k}.json"
                entries[f"results/{folder}/{p.name}"] = p
    # Study 1 prompt files: the twelve top-level prompts/*.txt files. Files under
    # prompts/study2/ belong to Study 2 and are covered by PROMPT_MANIFEST.json.
    for p in sorted((repo_root / "prompts").glob("*.txt")):
        entries[f"prompts/{p.name}"] = p
    for rel in STUDY1_DATA_FILES:
        entries[rel] = repo_root / rel
    entries[PROTOCOL_PATH] = repo_root / PROTOCOL_PATH
    return entries


def build_study1_manifest(repo_root: Path = REPO_ROOT, results_dir: Path | None = None) -> dict:
    repo_root = Path(repo_root)
    results_dir = Path(results_dir) if results_dir else repo_root / "results"
    files = {}
    for rel, p in _manifest_entries(repo_root, results_dir).items():
        if not p.is_file():
            raise FileNotFoundError(f"Missing file for the Study 1 manifest: {p}")
        files[rel] = sha256_file(p)
    return {
        "description": (
            "Identity of the Study 1 archive (Emometria 1.0.0, manuscript v2.9): sha256 of the "
            "72 archived result files, the 12 Study 1 prompt files, the six CuLEmo data files "
            "and the Study 2 protocol. Written once in Mission Task 1.0; never regenerated."
        ),
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "algorithm": "sha256",
        "file_count": len(files),
        "files": dict(sorted(files.items())),
    }


def write_study1_manifest(repo_root: Path = REPO_ROOT, results_dir: Path | None = None,
                          overwrite: bool = False) -> Path:
    out = Path(repo_root) / MANIFEST_NAME
    if out.exists() and not overwrite:
        raise FileExistsError(f"{out} already exists; the Study 1 manifest is written once.")
    manifest = build_study1_manifest(repo_root, results_dir)
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out


def verify_study1_manifest(repo_root: Path = REPO_ROOT, results_dir: Path | None = None,
                           manifest_path: Path | None = None) -> list:
    """Return a list of problems (empty when the tree matches the manifest).

    results_dir lets a caller point at the archive in another checkout; the
    manifest keys stay relative ("results/..."), so the same manifest applies.
    """
    repo_root = Path(repo_root)
    results_dir = Path(results_dir) if results_dir else repo_root / "results"
    manifest_path = Path(manifest_path) if manifest_path else repo_root / MANIFEST_NAME
    if not manifest_path.is_file():
        return [f"Manifest not found: {manifest_path}"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    problems = []
    for rel, expected in manifest["files"].items():
        if rel.startswith("results/"):
            p = results_dir / rel[len("results/"):]
        else:
            p = repo_root / rel
        if not p.is_file():
            problems.append(f"missing: {rel}")
            continue
        actual = sha256_file(p)
        if actual != expected:
            problems.append(f"hash changed: {rel} (expected {expected[:12]}, found {actual[:12]})")
    # Extra Study 1 prompt files would also change the archive's identity.
    listed_prompts = {k for k in manifest["files"] if k.startswith("prompts/")}
    present_prompts = {f"prompts/{p.name}" for p in (repo_root / "prompts").glob("*.txt")}
    for extra in sorted(present_prompts - listed_prompts):
        problems.append(f"unlisted Study 1 prompt file: {extra}")
    return problems


def check_protocol_hash(repo_root: Path = REPO_ROOT) -> bool:
    p = Path(repo_root) / PROTOCOL_PATH
    return p.is_file() and sha256_file(p) == PROTOCOL_SHA256


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Emometria Study 1 archive guard")
    sub = parser.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify", help="verify the tree against study1_manifest.json")
    v.add_argument("--results-dir", default=None)
    w = sub.add_parser("write-manifest", help="write study1_manifest.json (Task 1.0 only)")
    w.add_argument("--results-dir", default=None)
    args = parser.parse_args(argv)

    if args.cmd == "write-manifest":
        out = write_study1_manifest(REPO_ROOT, args.results_dir)
        print(f"Wrote {out}")
        return 0
    problems = verify_study1_manifest(REPO_ROOT, args.results_dir)
    if problems:
        print("Study 1 archive check FAILED:")
        for p in problems:
            print(f"  {p}")
        return 1
    print("Study 1 archive check passed: every hash matches study1_manifest.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
