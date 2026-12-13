"""Supervise one S2B-2026 run (PI ceiling decision of 30 November 2026, deviation D2).

Same rules as supervise_run.py, plus two options:
  --wait-terminal   first wait until the run's earlier supervisor has written a terminal event
                    (left_paused, refused, run_finished) to <run id>.status and no process of the run is active;
                    then continue from that state.
  --start-step N    begin at step N (1 = replicate 1, 2 = replicate 2).
  --ceiling USD     budget ceiling for the steps of this supervisor (replaces the one in the step commands).
  --raise-once USD  on the first budget pause, resume the same step at once with --budget-ceiling USD
                    (also used for every later step); a second budget pause stays paused.
Transport rule: after 5 consecutive transport failures wait 15 minutes and resume once per run (counting a
retry already used by the earlier supervisor); any other pause or refusal stays paused.
"""
import argparse, json, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("wt"); ap.add_argument("run_id"); ap.add_argument("runs_root"); ap.add_argument("logdir")
ap.add_argument("steps"); ap.add_argument("--wait-terminal", action="store_true")
ap.add_argument("--raise-once", type=float, default=None)
ap.add_argument("--start-step", type=int, default=1)
ap.add_argument("--ceiling", type=float, default=None, help="ceiling for this supervisor's steps (PI decision)")
a = ap.parse_args()
WT, RUN_ID, RUNS_ROOT, LOGDIR = Path(a.wt), a.run_id, Path(a.runs_root), Path(a.logdir)
STEPS = json.loads(a.steps)
status = LOGDIR / f"{RUN_ID}.status"
TERMINAL = ("left_paused", "refused", "run_finished")


def note(**kw):
    kw["utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    kw["supervisor"] = "v2"
    with open(status, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(kw) + "\n")


def events():
    return [json.loads(l) for l in status.read_text(encoding="utf-8").splitlines()] if status.is_file() else []


def run_active():
    ps = subprocess.run(["ps", "-axo", "command"], capture_output=True, text=True).stdout.splitlines()
    return any("run_study2.py" in l and f"--run-id {RUN_ID} " in l + " " for l in ps)


def last_pause_reason():
    p = RUNS_ROOT / "S2B-2026" / RUN_ID / "events.jsonl"
    reasons = [json.loads(l).get("reason") for l in p.read_text(encoding="utf-8").splitlines() if '"pause"' in l] \
        if p.is_file() else []
    return reasons[-1] if reasons else None


def with_ceiling(step, usd):
    s = list(step)
    s[s.index("--budget-ceiling") + 1] = f"{usd:.2f}"
    return s


retry_used = any(e.get("event", "").startswith("paused_transport") for e in events())
raise_used = any(e.get("event") == "budget_raised_resume" for e in events())
ceiling = a.ceiling
start = a.start_step
if a.wait_terminal:
    while True:
        ev = events()
        if ev and ev[-1].get("event") in TERMINAL and not run_active():
            break
        time.sleep(60)
    last = ev[-1]
    if last["event"] == "run_finished":
        sys.exit(0)
    if not (last["event"] == "left_paused" and last.get("reason") == "budget" and a.raise_once and not raise_used):
        note(event="no_action", seen=last["event"], reason=last.get("reason"))
        sys.exit(0)
    start = int(last["step"])
    ceiling = a.raise_once
    raise_used = True
    note(event="budget_raised_resume", step=start, new_ceiling=ceiling)

for n, step in enumerate(STEPS, 1):
    if n < start:
        continue
    while True:
        cmd = with_ceiling(step, ceiling) if ceiling is not None else step
        note(event="start", step=n, ceiling=cmd[cmd.index("--budget-ceiling") + 1])
        with open(LOGDIR / f"{RUN_ID}.log", "a", encoding="utf-8") as log:
            code = subprocess.run([str(WT / ".venv/bin/python"), "run_study2.py", *cmd], cwd=WT,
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
        if code == 3 and reason == "budget" and a.raise_once and not raise_used:
            raise_used, ceiling = True, a.raise_once
            note(event="budget_raised_resume", step=n, new_ceiling=ceiling)
            continue
        note(event="left_paused" if code == 3 else "refused", step=n, exit_code=code, reason=reason)
        sys.exit(code)
note(event="run_finished")
