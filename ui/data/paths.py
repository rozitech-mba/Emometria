"""How paths are shown (UI corrections A2): never the home folder.

A path inside the application folder is shown relative to it; any other path in
the home folder starts with "~". Text that contains paths (for example the
guard's refusal message) goes through scrub().
"""

from __future__ import annotations

import os
from pathlib import Path

from ui.data import APP_DIR


# Folders shown as the application folder (relative). Empty in the application; the screenshot tool adds its
# temporary installation and the folder of the Study 1 archive, so that a screenshot reads as a normal
# installation (round 2, I1).
ALIASES: list = []


def _bases():
    return [APP_DIR, APP_DIR.resolve()] + [Path(a) for a in ALIASES] + [Path(a).resolve() for a in ALIASES]


def _home() -> str:
    return str(Path.home())


def show(path) -> str:
    if path in (None, ""):
        return ""
    p = Path(str(path)).expanduser()
    for base in sorted(set(_bases()), key=lambda b: len(str(b)), reverse=True):
        try:
            rel = p.relative_to(base)
            return str(rel) if str(rel) != "." else "."
        except ValueError:
            pass
    s = str(p)
    home = _home()
    if home and (s == home or s.startswith(home + os.sep)):
        return "~" + s[len(home):]
    return s


def scrub(text) -> str:
    """Replace the application folder by a relative form and the home folder by "~" inside any text."""
    if not text:
        return text or ""
    s = str(text)
    for base in sorted({str(b) for b in _bases()}, key=len, reverse=True):
        s = s.replace(base + os.sep, "").replace(base, ".")
    home = _home()
    if home:
        s = s.replace(home, "~")
    return s


def expand(text) -> Path:
    """The path a user typed: "~" expanded; a relative path is inside the application folder."""
    p = Path(str(text).strip()).expanduser()
    return p if p.is_absolute() else APP_DIR / p
