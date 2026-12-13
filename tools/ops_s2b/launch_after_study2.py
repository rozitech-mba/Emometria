"""Wait for the end of Study 2's data collection, then start the six S2B-2026 runs (decision B).

Waiting: reads only the main checkout's study2_runs/S2-2026/PROGRESS.md, at most once every 15 minutes, using
only the model, context, condition, replicate and state columns; checks process names for an active Study 2
run. Done when every expected cell of every Study 2 model is complete or incomplete and no Study 2 run is active.
Then starts one detached supervisor per model and arm and exits.
"""
import json, re, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

WT = Path("~/Documents/07_MBA_Dissertation/Emometria_releases/emometria-s2b")
PROGRESS = Path("~/Documents/07_MBA_Dissertation/Emometria_releases/emometria-release/study2_runs/S2-2026/PROGRESS.md")
LOGDIR = WT / "study2_runs/S2B-2026/logs"
WAITLOG = LOGDIR / "wait_study2.log"
INTERVAL = 900
CUE = ("german", "arabic", "amharic", "hindi", "spanish")
CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
REP1 = {(c, k, "1") for c in CUE for k in CODES} | {("english", k, "1") for k in ("s2a", "s2b", "s2x")}
REP2 = {(c, k, "2") for c in CUE for k in ("s2b", "s2x", "s2l", "s2xl")}
EXPECTED = {"claude-sonnet-4-6": REP1 | REP2, "google/gemini-4-neon": REP1 | REP2,
            "claude-sonnet-5-5": REP1 | REP2, "anthropic/claude-opus-4.6": REP1}
PROC = re.compile(r"run_study2\.py.*--study-id[ =]S2-2026(\s|$)")
RUNS = [  # model, provider, arm, frozen limit, ceiling (USD)
    ("claude-fable-5-2", "anthropic", "low", 2048, 68.26), ("claude-fable-5-2", "anthropic", "high", 2048, 126.54),
    ("openai/gpt-6.2-astra", "openrouter", "low", 2048, 197.98), ("openai/gpt-6.2-astra", "openrouter", "high", 2048, 232.28),
    ("google/gemini-4-argon", "openrouter", "low", 8192, 45.33), ("google/gemini-4-argon", "openrouter", "high", 8192, 169.14)]


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def check():
    states = {}
    if PROGRESS.is_file():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 14 and cols[0] in EXPECTED:
                states[(cols[0], cols[1], cols[2], cols[3])] = cols[-1]
    ps = subprocess.run(["ps", "-axo", "command"], capture_output=True, text=True).stdout.splitlines()
    active = sum(1 for l in ps if PROC.search(l))
    parts, done = [], True
    for model, cells in EXPECTED.items():
        closed = sum(states.get((model,) + c) in ("complete", "incomplete") for c in cells)
        parts.append(f"{model} {closed}/{len(cells)}")
        done &= closed == len(cells)
    return done and active == 0, f"cells closed: {', '.join(parts)}; Study 2 run processes active: {active}"


def steps(model, provider, arm, limit, ceiling):
    run_id = f"run-20261129-{model.replace('/', '--')}-{arm}"
    root = WT / "study2_runs" if arm == "low" else WT / "study2_runs/S2B-2026-HIGH"
    base = ["--study-id", "S2B-2026", "--run-id", run_id, "--model", model, "--provider", provider, "--arm", arm,
            "--output-limit", str(limit), "--mode", "live", "--confirm-live", "--confirm-study", "S2B-2026",
            "--budget-ceiling", f"{ceiling:.2f}"] + (["--arm-high-size", "full"] if arm == "high" else []) \
           + (["--runs-root", str(root)] if arm == "high" else [])
    rep2 = ["--replicate", "2", "--contexts", *CUE, "--conditions", "s2b", "s2x", "s2l", "s2xl"]
    return run_id, root, [base, base + rep2]


if __name__ == "__main__":
    if "--print-commands" not in sys.argv:
        while True:
            time.sleep(INTERVAL)
            ok, msg = check()
            with open(WAITLOG, "a", encoding="utf-8") as fh:
                fh.write(f"{stamp()} {msg}\n")
            if ok:
                break
    for r in RUNS:
        run_id, root, st = steps(*r)
        if "--print-commands" in sys.argv:
            for s in st:
                print(".venv/bin/python run_study2.py " + " ".join(s))
            continue
        subprocess.Popen([sys.executable, str(LOGDIR / "ops/supervise_run.py"), str(WT), run_id, str(root), str(LOGDIR),
                          json.dumps(st)], cwd=WT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         stdin=subprocess.DEVNULL, start_new_session=True)
        with open(WAITLOG, "a", encoding="utf-8") as fh:
            fh.write(f"{stamp()} started supervisor for {run_id}\n")
    if "--print-commands" not in sys.argv:
        with open(WAITLOG, "a", encoding="utf-8") as fh:
            fh.write(f"{stamp()} STUDY 2 DATA COLLECTION COMPLETE; six S2B-2026 runs started\n")
