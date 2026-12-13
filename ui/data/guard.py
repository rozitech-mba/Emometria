"""
The archive guard for every write the interface makes.

study2_guard.refuse_protected_output protects the archive folders of its own
checkout. The interface can also be pointed at another Emometria checkout (the
settings store is shared by every copy of the application on this computer), so
this guard refuses, in addition, any folder inside a guarded folder (results/,
primary_run_data/, appendix_d_probe/, dissertation_ch4_export/, prompts/) of any
folder that holds an Emometria study1_manifest.json.
"""

from __future__ import annotations

import os
from pathlib import Path

from study2_guard import PROTECTED_DIRS, ArchiveWriteRefused  # noqa: F401  (re-exported)
from study2_guard import refuse_protected_output as _own_checkout

from ui.data import APP_DIR

MARKER = "study1_manifest.json"


def _emometria_roots(resolved: Path):
    for folder in [resolved] + list(resolved.parents):
        if (folder / MARKER).is_file():
            yield folder


def _same(a: Path, b: Path) -> bool:
    """The same folder by filesystem identity (case variants, links under another name)."""
    try:
        return a.exists() and os.path.samefile(a, b)
    except OSError:
        return False


def refuse_protected_output(path, repo_root: Path = None) -> Path:
    """Return the resolved path, or raise ArchiveWriteRefused for a guarded folder of any Emometria checkout."""
    resolved = _own_checkout(path) if repo_root is None else _own_checkout(path, repo_root)
    for root in _emometria_roots(resolved):
        for name in PROTECTED_DIRS:
            protected = root / name
            same = protected.exists() and any(_same(a, protected) for a in (resolved, *resolved.parents))
            if resolved == protected or protected in resolved.parents or same:
                from ui.data.paths import show   # A2: never a home path on screen
                raise ArchiveWriteRefused(
                    f"Refused: the folder {show(resolved)} is inside {name}/ of the Emometria folder {show(root)}, "
                    f"which holds the Study 1 archive or the prompt files and must not be written to. Choose another "
                    f"output folder (for example {show(APP_DIR / 'runs')} or a folder outside the repository) and "
                    f"start again.")
    return resolved


def is_protected(path) -> bool:
    try:
        refuse_protected_output(path)
    except ArchiveWriteRefused:
        return True
    return False
