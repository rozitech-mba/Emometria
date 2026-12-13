"""
Emometria, public copy of a record package (release 1.1.0; DATA_NOTICE.md, release_artifacts/INDEPENDENT_CHECK.md).

Reads a private record package and writes a public copy in which the home-folder prefix of the machine that ran
the study is written as "~" in run_manifest.json and events.jsonl only. Every other file is copied byte for byte.
The copy carries both SHA256 lists: SHA256SUMS.txt (of the public files) and SHA256SUMS_private.txt (the list of
the private package, unchanged), so that every record file can be matched to the private record of identity.
Entries are sorted and carry a fixed timestamp, so the same input gives the same output.

The prefix is taken from the machine that builds the copy (the home folder, as os.path.expanduser("~") gives it)
unless --home-prefix names it; the code holds no user name.

    python tools/build_public_package.py --private <private.zip> --out <public.zip>
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import tempfile
import zipfile
from pathlib import Path

REDACTED_NAMES = ("run_manifest.json", "events.jsonl")
# Any absolute home-folder path, whoever built the copy (Codex review of 1.1.0, section 1).
HOME_PATH = re.compile(rb"/Users/[^/\s\"']+/|/home/[^/\s\"']+/|[A-Za-z]:\\\\?Users\\\\?[^\\\s\"']+")


def residual_home_paths(entries: dict) -> list:
    """Names of the entries that still hold an absolute home-folder path of any user."""
    return sorted(n for n, d in entries.items() if HOME_PATH.search(d))


FIXED_TIME = (2026, 11, 30, 0, 0, 0)


def _info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    return info


def build(private: Path, out: Path, home_prefix: str) -> dict:
    prefix = home_prefix.encode("utf-8")
    if len(prefix) < 2:
        raise ValueError("the home prefix is empty")
    entries, sums, redacted = {}, [], 0
    with zipfile.ZipFile(private) as z:
        names = sorted(n for n in z.namelist() if not n.endswith("/"))
        if "SHA256SUMS.txt" not in names:
            raise ValueError(f"{private} has no SHA256SUMS.txt at its root")
        for n in names:
            data = z.read(n)
            if n == "SHA256SUMS.txt":
                entries["SHA256SUMS_private.txt"] = data
                continue
            if os.path.basename(n) in REDACTED_NAMES and prefix in data:
                data = data.replace(prefix, b"~")
                redacted += 1
            entries[n] = data
    for n in sorted(entries):
        if n != "SHA256SUMS_private.txt":
            sums.append(f"{hashlib.sha256(entries[n]).hexdigest()}  {n}")
    entries["SHA256SUMS.txt"] = ("\n".join(sums) + "\n").encode("utf-8")
    left = residual_home_paths({n: d for n, d in entries.items() if n != "SHA256SUMS_private.txt"})
    if left:
        raise ValueError(f"{len(left)} files still hold an absolute home-folder path (first: {left[0]}); "
                         f"is --home-prefix the home folder of the machine that ran the study? Nothing was written.")
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out.parent, suffix=".partial")
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for n in sorted(entries):
                z.writestr(_info(n), entries[n])
        os.replace(tmp, out)          # the destination is replaced only after a complete build
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return {"files": len(entries), "redacted_files": redacted, "home_prefix_left": 0,
            "sha256": hashlib.sha256(out.read_bytes()).hexdigest(), "bytes": out.stat().st_size}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Public copy of a record package (offline)")
    ap.add_argument("--private", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--home-prefix", default=os.path.expanduser("~"))
    args = ap.parse_args(argv)
    try:
        r = build(Path(args.private), Path(args.out), args.home_prefix)
    except ValueError as e:
        print(f"Refused: {e}")
        return 1
    print(f"Wrote {Path(args.out).name}: {r['files']} files, {r['redacted_files']} with the home prefix written as ~, "
          f"{r['home_prefix_left']} files still containing it; {r['bytes']:,} bytes; sha256 {r['sha256']}")
    return 0 if r["home_prefix_left"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
