"""Supervise one S2B-2026 run (PI decision of 3 December 2026 on the invalid-rate pause of google/gemini-4-argon
arm High, D6). Identical to supervise_run_v4.py (budget steps 350, 400; transport rule of six resumes) plus the
standing rule for invalid-rate pauses.

  --wait-terminal   first wait until the earlier supervisor has written a terminal event (left_paused, refused,
                    no_action, run_finished) to <run id>.status and no process of the run is active; then decide
                    from that event. Without it, the supervisor starts the run's first unfinished step at once
                    (--start-step, default 1) at the ceiling of the last start event in the status file.
  --raise-steps USD[,USD...]  the ceilings of the budget raises, in order. The n-th budget pause of the run is
                    resumed once at once with --budget-ceiling = the n-th value (also used for every later step);
                    raises already applied (event budget_raised_resume in the status file) count. A budget pause
                    after the last value stays paused.
  --max-transport-resumes N  (default 6)
Transport rule (decision A, item 3): after a pause on consecutive transport failures, wait 15 minutes, check that
openrouter.ai answers (public model listing HTTP 200 with the run's model, and the key accepted by GET /api/v1/key,
HTTP 200; the key is never written anywhere); if it does not answer, wait 15 minutes again and repeat the check;
then resume through the manifest-verified path (the same command). At most N such resumes (counted from the status
file, event transport_resume); after that the run stays paused.
Invalid-rate rule (decision of 3 December 2026, item 3): after an invalid_rate pause the supervisor reads the cell
named in the runner's pause message, takes its first 50 records, and resumes through the manifest-verified path
(same command, frozen output limit) when the invalid ones (not transport failures) are exactly as many as the
message says and every one of them ended on the output limit (finish reason length / max_tokens) with output tokens
equal to the frozen limit of the command. Only the fields valid, transport_failure, finish_reason, index and
usage.output_tokens are read. No limit on the number of such resumes; a second invalid-rate pause in a cell already
resumed under this rule stays paused (loop guard). Any other invalid-rate pause stays paused.
Any other pause (budget after the last raise, model_string_mismatch, other reasons) or a refusal: stays paused.
Writes <log dir>/<run id>.status (one JSON line per event, supervisor "v5").
"""
import argparse, json, re, subprocess, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("wt"); ap.add_argument("run_id"); ap.add_argument("runs_root"); ap.add_argument("logdir")
ap.add_argument("steps"); ap.add_argument("--wait-terminal", action="store_true")
ap.add_argument("--raise-steps", default="")
ap.add_argument("--max-transport-resumes", type=int, default=6)
ap.add_argument("--wait-seconds", type=int, default=900)
ap.add_argument("--model", default="google/gemini-4-argon")
ap.add_argument("--no-key-check", action="store_true", help="offline rehearsal only")
ap.add_argument("--start-step", type=int, default=1)
a = ap.parse_args()
WT, RUN_ID, RUNS_ROOT, LOGDIR = Path(a.wt), a.run_id, Path(a.runs_root), Path(a.logdir)
STEPS = json.loads(a.steps)
status = LOGDIR / f"{RUN_ID}.status"
TERMINAL = ("left_paused", "refused", "no_action", "run_finished")


def note(**kw):
    kw["utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    kw["supervisor"] = "v5"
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


LIMIT_STOPS = ("length", "max_tokens", "MAX_TOKENS")


def last_pause_event():
    p = RUNS_ROOT / "S2B-2026" / RUN_ID / "events.jsonl"
    ev = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if '"pause"' in l] if p.is_file() else []
    ev = [e for e in ev if e.get("event") == "pause"]
    return ev[-1] if ev else {}


def invalid_rate_limit_stops(step):
    """(ok, info): ok when every invalid response of the first-50 window of the paused cell is an output-limit stop
    at the frozen limit of this step. Reads only valid, transport_failure, finish_reason, index, usage.output_tokens."""
    msg = last_pause_event().get("message") or ""
    m = re.search(r"(\d+) of the first (\d+) responses in (\S+) (\S+) are invalid", msg)
    if not m:
        return False, {"why": "pause message not understood"}
    n_inv, window, ctx, cond = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
    rep = step[step.index("--replicate") + 1] if "--replicate" in step else "1"
    limit = int(step[step.index("--output-limit") + 1])
    cell = f"{ctx}|{cond}|rep{rep}"
    f = RUNS_ROOT / "S2B-2026" / RUN_ID / a.model.replace("/", "--") / f"{ctx}_{cond}_rep{rep}.json"
    if not f.is_file():
        return False, {"cell": cell, "why": "record file not found"}
    rows = json.loads(f.read_text(encoding="utf-8"))[:window]
    inv = [r for r in rows if not r["valid"] and not r["transport_failure"]]
    stops = [{"index": r["index"], "finish_reason": r.get("finish_reason"),
              "output_tokens": (r.get("usage") or {}).get("output_tokens")} for r in inv]
    ok = (len(rows) == window and len(inv) == n_inv and n_inv > 0
          and all(s["finish_reason"] in LIMIT_STOPS and s["output_tokens"] == limit for s in stops))
    return ok, {"cell": cell, "invalid": len(inv), "window": window, "limit": limit, "stops": stops}


def with_ceiling(step, usd):
    s = list(step)
    s[s.index("--budget-ceiling") + 1] = f"{usd:.2f}"
    return s


def openrouter_answers():
    """True when openrouter.ai answers: model listing (no key) and key status (key sent, never stored)."""
    try:
        with urllib.request.urlopen("https://openrouter.ai/api/v1/models", timeout=30) as r:
            if r.status != 200 or a.model not in {m["id"] for m in json.load(r)["data"]}:
                return False
        if a.no_key_check:
            return True
        key = None
        for line in (WT / ".env").read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("OPENROUTER_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
        req = urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


ceiling, start = None, a.start_step
if a.wait_terminal:
    while True:
        ev = events()
        if ev and ev[-1].get("event") in TERMINAL and not run_active():
            break
        time.sleep(60)
ev = events()
last = ev[-1] if ev else {}
RAISES = [float(x) for x in a.raise_steps.split(",") if x.strip()]
raises_used = sum(e.get("event") == "budget_raised_resume" for e in ev)
resumes = sum(e.get("event") == "transport_resume" for e in ev)
invalid_resumed_cells = {e.get("cell") for e in ev if e.get("event") == "invalid_rate_limit_stops_resume"}
invalid_resumes = len([e for e in ev if e.get("event") == "invalid_rate_limit_stops_resume"])
starts = [e for e in ev if e.get("event") == "start"]
if starts and starts[-1].get("ceiling"):
    ceiling = float(starts[-1]["ceiling"])
if a.wait_terminal:
    if last.get("event") == "run_finished":
        sys.exit(0)
    reason = last.get("reason")
    start = int(last.get("step") or 1)
    if last.get("event") == "no_action":  # v2's record of the pause it saw; the step is that of the left_paused
        prior = [e for e in ev if e.get("event") == "left_paused"]
        start = int(prior[-1]["step"]) if prior else start
    if last.get("event") not in ("left_paused", "no_action") or reason not in ("consecutive_transport_failures", "budget"):
        note(event="no_action", seen=last.get("event"), reason=reason)
        sys.exit(0)
    if reason == "budget":
        if raises_used >= len(RAISES):
            note(event="no_action", seen=last.get("event"), reason=reason, raises_used=raises_used)
            sys.exit(0)
        ceiling = RAISES[raises_used]; raises_used += 1
        note(event="budget_raised_resume", step=start, new_ceiling=ceiling, n=raises_used, of=len(RAISES))
    else:
        if resumes >= a.max_transport_resumes:
            note(event="no_action", seen=last.get("event"), reason=reason, transport_resumes=resumes)
            sys.exit(0)
        note(event="paused_transport_wait_then_check", step=start)
        while True:
            time.sleep(a.wait_seconds)
            if openrouter_answers():
                break
            note(event="openrouter_not_answering_wait_again", step=start)
        resumes += 1
        note(event="transport_resume", step=start, n=resumes, of=a.max_transport_resumes)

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
        if code == 3 and reason == "consecutive_transport_failures" and resumes < a.max_transport_resumes:
            note(event="paused_transport_wait_then_check", step=n)
            while True:
                time.sleep(a.wait_seconds)
                if openrouter_answers():
                    break
                note(event="openrouter_not_answering_wait_again", step=n)
            resumes += 1
            note(event="transport_resume", step=n, n=resumes, of=a.max_transport_resumes)
            continue
        if code == 3 and reason == "invalid_rate":
            ok, info = invalid_rate_limit_stops(step)
            if ok and info["cell"] not in invalid_resumed_cells:
                invalid_resumes += 1
                invalid_resumed_cells.add(info["cell"])
                note(event="invalid_rate_limit_stops_resume", step=n, n=invalid_resumes, **info)
                continue
            note(event="invalid_rate_not_resumed", step=n, repeat_cell=info.get("cell") in invalid_resumed_cells, **info)
        if code == 3 and reason == "budget" and raises_used < len(RAISES):
            ceiling = RAISES[raises_used]; raises_used += 1
            note(event="budget_raised_resume", step=n, new_ceiling=ceiling, n=raises_used, of=len(RAISES))
            continue
        note(event="left_paused" if code == 3 else "refused", step=n, exit_code=code, reason=reason,
             transport_resumes=resumes)
        sys.exit(code)
note(event="run_finished")
