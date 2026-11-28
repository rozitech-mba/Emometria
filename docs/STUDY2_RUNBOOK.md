# Study 2 runbook

Every command of the Study 2 mission, copy-ready, run from the repository root. Placeholders are in angle brackets: `<MODEL_A>` (Anthropic SDK model id), `<MODEL_B>` (OpenRouter model id), `<MODEL_A_DIR>` and `<MODEL_B_DIR>` (the same ids with `/` replaced by `--` and `:` by `-`), `<YYYYMMDD>` (start date of the run), `<USD>` (the PI's ceiling for the pilot and the research run together).

Keys live only in `.env` (gitignored): `ANTHROPIC_API_KEY=...` and `OPENROUTER_API_KEY=...`. No command takes a key as an argument.

## 1. Environment

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## 2. Checks that never spend money

```bash
# Study 1 archive identity (every hash in study1_manifest.json)
.venv/bin/python study2_guard.py verify

# Full test suite (network blocked inside the tests)
.venv/bin/python -m pytest tests -q

# Compile every module
.venv/bin/python -m py_compile *.py tools/*.py
```

## 3. Prompts (Gate A)

```bash
# Unit list for the independent blind codings (no tags; prompts/study2/SENTENCES.json)
.venv/bin/python prompt_audit.py --sentences

# Candidate finder on the six uncited profiles (writes prompts/study2/audit/)
.venv/bin/python prompt_audit.py --all

# Regenerate CANDIDATES_REPORT.md and decisions.yaml (status: proposed) from the audit and the review
.venv/bin/python prompt_audit.py --propose

# Build the Study 2 prompts from the approved decisions file (refuses unapproved contexts)
.venv/bin/python build_study2_prompts.py --decisions prompts/study2/decisions.yaml

# Audit every built file; any cue candidate in s2a, s2b or s2x is a stop
.venv/bin/python prompt_audit.py --check-built prompts/study2
```

## 4. Offline dry run and token counts (no network)

```bash
# Dry run for Germany, all built conditions; records under study2_runs/_dryrun/
.venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-dryrun \
  --model <MODEL_A> --provider anthropic --contexts german --mode offline

# Provisional dry run before approval, on prompts built from the proposed partition
.venv/bin/python build_study2_prompts.py --decisions prompts/study2/decisions.yaml \
  --provisional --out-dir study2_runs/_dryrun/provisional_prompts
.venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-provisional \
  --model <MODEL_A> --provider anthropic --contexts german --mode offline \
  --prompts-dir study2_runs/_dryrun/provisional_prompts

# Anthropic input-token counts (free endpoint; needs ANTHROPIC_API_KEY in .env)
.venv/bin/python study2_token_count.py --model <MODEL_A> --contexts german --sample 20

# Gate B tables (model availability from the public OpenRouter list, decoding, cost)
.venv/bin/python study2_gate_b.py
```

## 5. Pilot (live, paid; after CP1 and the freeze tag)

Twenty synthetic scenarios, context Germany, all conditions, replicate 1, one process per model.

```bash
.venv/bin/python run_study2.py --study-id S2-PILOT --run-id run-<YYYYMMDD>-<MODEL_A_DIR> \
  --model <MODEL_A> --provider anthropic --contexts german \
  --data-file data/synthetic/pilot_scenarios.json \
  --mode live --confirm-live --confirm-study S2-PILOT --budget-ceiling <USD>

.venv/bin/python run_study2.py --study-id S2-PILOT --run-id run-<YYYYMMDD>-<MODEL_B_DIR> \
  --model <MODEL_B> --provider openrouter --contexts german \
  --data-file data/synthetic/pilot_scenarios.json \
  --mode live --confirm-live --confirm-study S2-PILOT --budget-ceiling <USD>
```

## 6. Research run S2-2026 (live, paid; after the OSF registration)

Two concurrent detached processes, one per model. Each process runs replicate 1 of every built condition (seven per cue context, s2m included) in the manuscript's context order (the USA runs s2a, s2b and s2x only when it has no cue package), then replicate 2 of the four factorial conditions in the five cue contexts.

```bash
mkdir -p study2_runs/S2-2026/logs

nohup sh -c '.venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-<MODEL_A_DIR> \
    --model <MODEL_A> --provider anthropic \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <USD> \
  && .venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-<MODEL_A_DIR> \
    --model <MODEL_A> --provider anthropic --replicate 2 \
    --contexts german arabic amharic hindi spanish --conditions s2b s2x s2l s2xl \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <USD>' \
  > study2_runs/S2-2026/logs/<MODEL_A_DIR>.log 2>&1 &
echo "PID $!"

nohup sh -c '.venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-<MODEL_B_DIR> \
    --model <MODEL_B> --provider openrouter \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <USD> \
  && .venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-<MODEL_B_DIR> \
    --model <MODEL_B> --provider openrouter --replicate 2 \
    --contexts german arabic amharic hindi spanish --conditions s2b s2x s2l s2xl \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <USD>' \
  > study2_runs/S2-2026/logs/<MODEL_B_DIR>.log 2>&1 &
echo "PID $!"

# Watch progress (any time)
cat study2_runs/S2-2026/PROGRESS.md
```

Continuity run (only if approved at CP1; starts after both models finish replicate 2; same scope as replicate 1):

```bash
nohup .venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-continuity \
  --model anthropic/claude-opus-4.6 --provider openrouter \
  --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <USD> \
  > study2_runs/S2-2026/logs/continuity.log 2>&1 &
```

## 7. Resume after a pause

Run exactly the same command again. The runner checks the manifest and every existing record (study, model, data hashes, prompt hashes, decoding, condition set) before continuing, and refuses with a plain message on any mismatch. After a budget pause, resume only with the PI's new ceiling in `--budget-ceiling`.

Exit codes: 0 finished, 2 refused or verification failed (nothing was sent), 3 paused.

## 8. Analysis (offline, no network)

```bash
# Every Study 1 table, rebuilt offline from results/ into a scratch folder (see REPRODUCIBILITY.md)
mkdir -p /tmp/emometria_repro && cd /tmp/emometria_repro && ln -sf "$OLDPWD/results" results
PYTHONPATH="$OLDPWD" "$OLDPWD/.venv/bin/python" "$OLDPWD/build_dissertation_export.py"
PYTHONPATH="$OLDPWD" "$OLDPWD/.venv/bin/python" "$OLDPWD/build_severity_analysis.py"
diff -r "$OLDPWD/dissertation_ch4_export" ./dissertation_ch4_export; cd "$OLDPWD"

# Study 1 reproduction with the reference method (writes analysis_study2/STUDY1_REPRODUCTION.md)
.venv/bin/python study2_analysis.py reproduce-study1

# Sensitivity table before the run (writes analysis_study2/SENSITIVITY.md)
.venv/bin/python study2_sensitivity.py

# Synthetic validation (writes analysis_study2/_synthetic_validation/)
.venv/bin/python study2_analysis.py validate-synthetic

# Study 2 analysis, reports and black-and-white figures
.venv/bin/python study2_analysis.py analyse --study-id S2-2026
.venv/bin/python study2_report.py --study-id S2-2026
.venv/bin/python study2_figures.py --tables analysis_study2/S2-2026
```

## 9. Release (Phase 4; nothing is pushed before CP3)

```bash
.venv/bin/python -m pytest tests -q
.venv/bin/python -m py_compile *.py tools/*.py
.venv/bin/python study2_guard.py verify
git tag v1.1.0
# Push commands are listed in docs/CHECKPOINT_3_REPORT.md and run only after the PI approves.
```
