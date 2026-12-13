"""
Emometria, the Study 1 archive as a release asset (release 1.1.0; DATA_NOTICE.md).

Writes results.zip from the 72 result files listed in study1_manifest.json, and nothing else: entries sorted, each
with a fixed timestamp and the same permissions, folder entries left out, so that the same files always give the
same sha256. Every file is checked against study1_manifest.json before it is written.

    python tools/build_results_zip.py --out <folder>/results.zip
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXED_TIME = (2026, 11, 30, 0, 0, 0)


def build(out: Path, repo_root: Path = REPO_ROOT) -> dict:
    manifest = json.loads((repo_root / "study1_manifest.json").read_text(encoding="utf-8"))
    names = sorted(k for k in manifest["files"] if k.startswith("results/"))
    if len(names) != 72:
        raise ValueError(f"study1_manifest.json lists {len(names)} result files, not 72")
    # Every input is read and checked before anything is written (Codex review of 1.1.0, section 1).
    datas = {}
    for name in names:
        data = (repo_root / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != manifest["files"][name]:
            raise ValueError(f"{name} does not match study1_manifest.json; nothing was written")
        datas[name] = data
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out.parent, suffix=".partial")
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in names:
                info = zipfile.ZipInfo(name, FIXED_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, datas[name])
        os.replace(tmp, out)          # the destination is replaced only after a complete build
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return {"files": len(names), "bytes": out.stat().st_size, "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="results.zip from the 72 Study 1 result files (offline)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    r = build(Path(args.out))
    print(f"Wrote {Path(args.out).name}: {r['files']} files, {r['bytes']:,} bytes, sha256 {r['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
