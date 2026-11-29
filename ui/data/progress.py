"""
Progress indication (specification Section 4.3): step states of the workflow
rail, the sentence under it, and the time-left estimate of a run.

Pure functions over a snapshot of real state; visiting a screen never changes a
state.
"""

from __future__ import annotations

import time
from collections import deque

STEP_KEYS = ("setup", "prompts", "run", "results", "study2", "export")
STEP_NAMES = {"setup": "Setup", "prompts": "Prompts", "run": "Run", "results": "Results",
              "study2": "Study 2", "export": "Export"}


def _step(key, state, badge="", need=""):
    return {"key": key, "state": state, "badge": badge, "need": need}


def step_states(s: dict) -> list:
    """Return the six step states from a snapshot.

    Snapshot keys (all optional):
      start_mode: "archive" | "practice" | "live" | ""   key_state: "works" | "rejected" | "untested" | "not set"
      ceiling_set: bool   price_known: bool
      prompts_complete: bool   prompts_unsaved: bool   prompts_missing: [names]
      run_active: bool   run_paused: bool   run_pct: int   run_pause_reason: str
      latest_run_complete: bool
      results_shown: bool
      study2: {"state": "not started" | "frozen" | "registered" | "running" | "paused" | "run complete" | "analysed",
               "pct": int}
      exported_after_change: bool
    """
    out = []
    mode = s.get("start_mode") or ""
    # 1 Setup
    if not mode:
        out.append(_step("setup", "attention", "Choose", "choose how to start in Setup"))
    elif mode == "live" and s.get("key_state") != "works":
        word = {"rejected": "Key rejected", "untested": "Key not tested"}.get(s.get("key_state"), "Key missing")
        need = {"rejected": "enter a working API key in Setup",
                "untested": "test the API key in Setup (free)"}.get(s.get("key_state"), "enter an API key in Setup")
        out.append(_step("setup", "attention", word, need))
    elif mode == "live" and not s.get("ceiling_set"):
        out.append(_step("setup", "attention", "No ceiling", "set a spending ceiling in Setup"))
    else:
        out.append(_step("setup", "done"))
    # 2 Prompts
    if s.get("prompts_unsaved"):
        out.append(_step("prompts", "attention", "Unsaved", "save or undo the prompt changes in Prompts"))
    elif not s.get("prompts_complete", True):
        out.append(_step("prompts", "attention", "Files missing",
                         "restore the missing prompt files or choose another prompt set in Prompts"))
    else:
        out.append(_step("prompts", "done"))
    # 3 Run
    if s.get("run_active") or s.get("run_paused"):
        pct = int(s.get("run_pct") or 0)
        if s.get("run_paused"):
            out.append(_step("run", "attention", f"Paused {pct}%",
                             s.get("run_pause_reason") or "resume or stop the paused run in Run"))
        else:
            out.append(_step("run", "active", f"{pct}%"))
    elif mode == "archive":
        out.append(_step("run", "not_needed", "Not needed"))
    elif s.get("latest_run_complete"):
        out.append(_step("run", "done"))
    else:
        out.append(_step("run", "todo", "", "start a run in Run" if mode == "live" else "start a practice run in Run"))
    # 4 Results
    out.append(_step("results", "done") if s.get("results_shown")
               else _step("results", "todo", "", "open the results in Results"))
    # 5 Study 2 (its own state from the Study 2 files)
    st = (s.get("study2") or {}).get("state", "not started")
    pct = (s.get("study2") or {}).get("pct")
    if st == "analysed":
        out.append(_step("study2", "done"))
    elif st == "running":
        out.append(_step("study2", "active", f"{int(pct or 0)}%"))
    elif st == "paused":
        out.append(_step("study2", "todo", f"Paused {int(pct or 0)}%", ""))
    else:
        word = {"not started": "Not started", "frozen": "Frozen", "registered": "Registered",
                "run complete": "Run complete"}.get(st, st.capitalize())
        out.append(_step("study2", "todo", word, ""))
    # 6 Export
    out.append(_step("export", "done") if s.get("exported_after_change")
               else _step("export", "todo", "", "download the results in Export"))
    return out


def sentence(steps: list) -> str:
    """D1: only the next action (the page header already says which step is shown)."""
    for st in steps:
        if st["state"] in ("done", "not_needed"):
            continue
        if st["key"] == "study2" and st["state"] == "todo":
            continue  # Study 2 is run from the command line; its state never blocks the workflow
        if st["state"] == "active":
            return f"Next: follow the {STEP_NAMES[st['key']]} step while it runs"
        if st.get("need"):
            return f"Next: {st['need']}"
    return "Nothing is waiting. Download the project in Export at any time."


TICK_RULE = ("A step shows a tick only when its condition holds on the files and settings at that moment: Setup, a "
             "start mode is chosen and, for paid runs, a key works and a ceiling is set; Prompts, the prompt set in use "
             "is complete and has no unsaved change; Run, every cell of the newest run folder is complete; Results, "
             "the results last shown are still the same data; Study 2, its analysis exists; Export, a download was "
             "made after the last change of results. Moving between screens never sets or clears a tick.")


# ---------------------------------------------------------------------------
# Time left
# ---------------------------------------------------------------------------
class PaceEstimator:
    """Time left from the measured pace of the last calls ("Estimating" before enough calls)."""

    def __init__(self, window: int = 30, minimum: int = 10, clock=time.monotonic):
        self.window, self.minimum, self.clock = window, minimum, clock
        self.stamps = deque(maxlen=window)

    def reset(self):
        """Forget the pace (after a pause, the wait must not count as slow calls)."""
        self.stamps.clear()

    def tick(self, n: int = 1):
        now = self.clock()
        for _ in range(n):
            self.stamps.append(now)

    def seconds_left(self, remaining: int):
        if len(self.stamps) < self.minimum:
            return None
        span = self.stamps[-1] - self.stamps[0]
        if span <= 0:
            return None
        per_call = span / (len(self.stamps) - 1)
        return per_call * max(0, remaining)


def format_time_left(seconds) -> str:
    if seconds is None:
        return "Estimating"
    seconds = int(round(seconds))
    if seconds < 60:
        return "Less than a minute left"
    minutes = int(round(seconds / 60))
    h, m = divmod(minutes, 60)
    if h:
        return f"About {h} h {m} min left" if m else f"About {h} h left"
    return f"About {m} min left"


def format_elapsed(seconds: float) -> str:
    seconds = int(seconds)
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    if h:
        return f"{h} h {m} min"
    if m:
        return f"{m} min {s} s"
    return f"{s} s"
