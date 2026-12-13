"""
Emometria, Study 2 independent-check package (Mission Section 9 item 6). Offline.

1. Redaction test: every file under the given folders is scanned for key-like strings (the runner's patterns),
   bearer tokens and authorisation headers, and for the exact key values in .env (never printed). Any hit is a stop.
2. Package: a deterministic zip (sorted entries, fixed timestamps) of study2_runs/<study>/ and
   analysis_study2/<study>/ with a SHA256SUMS.txt of every file inside, written to release_artifacts/.

    python tools/build_independent_check.py --study-id S2-2026
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from run_study2 import _KEY_PATTERNS  # noqa: E402

EXTRA_PATTERNS = [re.compile(r"Bearer\s+[A-Za-z0-9_\-\.]{16,}"),
                  re.compile(r"(?i)\"?(x-api-key|authorization)\"?\s*[:=]\s*\"?[A-Za-z0-9_\-\.]{16,}")]
FIXED_TIME = (2026, 11, 30, 0, 0, 0)


def env_secrets(path: Path) -> list:
    out = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                v = v.strip().strip('"').strip("'")
                if "KEY" in k.upper() and len(v) >= 16:
                    out.append(v)
    return out


def scan(files: list, secrets: list) -> list:
    """Return (relative path, kind) for every hit; the matched text is never returned."""
    hits = []
    for f in files:
        text = f.read_bytes().decode("utf-8", errors="replace")
        for pat in list(_KEY_PATTERNS) + EXTRA_PATTERNS:
            if pat.search(text):
                hits.append((str(f.relative_to(REPO_ROOT)), f"pattern {pat.pattern[:24]}"))
        for i, s in enumerate(secrets):
            if s in text:
                hits.append((str(f.relative_to(REPO_ROOT)), f"value of .env key {i + 1}"))
    return hits


def build(study_id: str, out_dir: Path) -> tuple:
    roots = [REPO_ROOT / "study2_runs" / study_id, REPO_ROOT / "analysis_study2" / study_id]
    # Both halves must be there: the records with their run manifests and the analysis (Codex review of 1.1.0).
    if not any(roots[0].glob("run-*/run_manifest.json")):
        raise ValueError(f"No run manifest under {roots[0]}; the package was not written.")
    if not (roots[1] / "results.json").is_file():
        raise ValueError(f"No results.json in {roots[1]}; the package was not written.")
    files = sorted(p for r in roots for p in r.rglob("*") if p.is_file() and p.name != ".DS_Store")
    hits = scan(files, env_secrets(REPO_ROOT / ".env"))
    if hits:
        return None, hits, len(files)
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"emometria_{study_id}_independent_check.zip"
    sums = []
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            rel = str(f.relative_to(REPO_ROOT))
            data = f.read_bytes()
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
            info = zipfile.ZipInfo(rel, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
        info = zipfile.ZipInfo("SHA256SUMS.txt", FIXED_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, "\n".join(sums) + "\n")
    return dest, [], len(files)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Study 2 independent-check package (offline)")
    ap.add_argument("--study-id", default="S2-2026")
    ap.add_argument("--out-dir", default=str(REPO_ROOT / "release_artifacts"))
    args = ap.parse_args(argv)
    try:
        dest, hits, n = build(args.study_id, Path(args.out_dir))
    except ValueError as e:
        print(f"Refused: {e}")
        return 1
    if hits:
        print(f"Redaction test FAILED over {n} files: {len(hits)} hits (text not shown):")
        for path, kind in hits[:50]:
            print(f"  {path}: {kind}")
        return 1
    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    print(f"Redaction test passed over {n} files (runner key patterns, bearer and authorisation headers, "
          f".env key values).")
    print(f"Wrote {dest} ({os.path.getsize(dest):,} bytes)\nsha256 {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
