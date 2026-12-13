"""Supervise one S2B-2026 run (one model, one arm): replicate 1, then replicate 2, with the PI's pause rules.

- exit 0: next step.
- exit 3, pause reason consecutive_transport_failures, first time for this run: wait 15 minutes and run the
  same command again (the manifest-verified resume path); a second such pause leaves the run paused.
- any other pause (budget, invalid_rate, model_string_mismatch) or a refusal: leave the run paused, stop.
Writes <log dir>/<run id>.status (one JSON line per event).
"""
import json, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

WT, RUN_ID, RUNS_ROOT, LOGDIR = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
STEPS = json.loads(sys.argv[5])  # list of argv lists for run_study2.py (rep1, rep2)
status = LOGDIR / f"{RUN_ID}.status"


def note(**kw):
    kw["utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(status, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(kw) + "\n")


def last_pause_reason():
    p = RUNS_ROOT / "S2B-2026" / RUN_ID / "events.jsonl"
    reasons = [json.loads(l).get("reason") for l in p.read_text(encoding="utf-8").splitlines() if '"pause"' in l] \
        if p.is_file() else []
    return reasons[-1] if reasons else None


retry_used = False
for n, step in enumerate(STEPS, 1):
    while True:
        note(event="start", step=n)
        with open(LOGDIR / f"{RUN_ID}.log", "a", encoding="utf-8") as log:
            code = subprocess.run([str(WT / ".venv/bin/python"), "run_study2.py", *step], cwd=WT,
                                  stdout=log, stderr=subprocess.STDOUT).returncode
        if code == 0:
            note(event="step_finished", step=n)
            break
        reason = last_pause_reason() if code == 3 else None
        if code == 3 and reason == "consecutive_transport_failures" and not retry_used:
            retry_used = True
            note(event="paused_transport_wait_15_min_then_resume_once", step=n)
            time.sleep(900)
            continue
        note(event="left_paused" if code == 3 else "refused", step=n, exit_code=code, reason=reason)
        sys.exit(code)
note(event="run_finished")
