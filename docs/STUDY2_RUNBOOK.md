# Study 2 runbook

This runbook records the commands of the Study 2 work package as they were run (protocol 1.2), and that is its purpose. On the release code a live run of the closed study ids is refused (`tests/test_release_freeze.py`); reproducing the tables needs only the offline commands of `REPRODUCIBILITY.md`.

Every command of the Study 2 mission, copy-ready, run from the repository root (protocol version 1.2; CP1 reply of 28 November 2026). `<YYYYMMDD>` is the start date of a run. Model directory names replace `/` with `--` and `:` with `-` (for example `google--gemini-4-neon`).

Keys live only in `.env` (gitignored): `ANTHROPIC_API_KEY=...` and `OPENROUTER_API_KEY=...`. No command takes a key as an argument, and no command prints one.

Model set (study2_config.MODELS):

| model | provider | role |
|---|---|---|
| claude-sonnet-4-6 | anthropic | confirmatory |
| google/gemini-4-neon | openrouter | confirmatory (google/gemini-4-hydrogen is its reserve) |
| anthropic/claude-opus-4.6 | openrouter | continuity (replicate 1 only) |
| claude-sonnet-5-5 | anthropic | generalisation |
| openai/gpt-6.2-sol | openrouter | generalisation |

## 1. Environment

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt      # exact versions; full list in requirements.lock
```

## 2. Checks that never spend money

```bash
.venv/bin/python study2_guard.py verify                        # Study 1 archive identity
.venv/bin/python study2_analysis.py reproduce-study1 --check   # exact equality with the accepted record
.venv/bin/python -m pytest tests -q                            # network blocked inside every test
.venv/bin/python -m py_compile *.py tools/*.py
```

## 3. Prompts (Gate A)

```bash
.venv/bin/python prompt_audit.py --sentences                                  # unit list for blind coding
.venv/bin/python prompt_audit.py --approve prompts/study2/approval_cp1.yaml   # approved decisions.yaml
.venv/bin/python tools/partition_agreement.py                                 # docs/review/PARTITION_AGREEMENT.md
.venv/bin/python prompt_audit.py --boundary                                   # BOUNDARY_SENTENCES.md
.venv/bin/python build_study2_prompts.py --cue-dose                           # CUE_DOSE.md
.venv/bin/python build_study2_prompts.py                                      # build + post-build audit (exit 3 = stop)
```

## 4. Token counts and cost estimate (free)

```bash
# Anthropic count_tokens on the built prompts (free; needs ANTHROPIC_API_KEY in .env)
.venv/bin/python study2_token_count.py --model claude-sonnet-4-6 --sample 10
.venv/bin/python study2_token_count.py --model claude-sonnet-5-5 --sample 10

# Offline dry runs on the built prompts (no network; records under study2_runs/_dryrun/)
.venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-built \
  --model google/gemini-4-neon --provider openrouter --mode offline
.venv/bin/python run_study2.py --study-id S2-PILOT --run-id run-<YYYYMMDD>-built \
  --model google/gemini-4-neon --provider openrouter --mode offline --contexts german \
  --data-file data/synthetic/pilot_scenarios.json

# Cost estimate for the final model set (docs/STUDY2_COST_ESTIMATE.md)
.venv/bin/python study2_gate_b.py --final
```

## 5. Pilot (live, paid; after the freeze tag; at most 5 USD for all pilot runs together)

Twenty synthetic scenarios, context Germany, all seven conditions, replicate 1, one run per model, six models. The budget ceiling of the pilot covers all pilot runs together.

```bash
for spec in claude-sonnet-4-6:anthropic google/gemini-4-neon:openrouter google/gemini-4-hydrogen:openrouter \
            anthropic/claude-opus-4.6:openrouter claude-sonnet-5-5:anthropic openai/gpt-6.2-sol:openrouter; do
  model=${spec%:*}; provider=${spec##*:}; dir=$(echo "$model" | sed 's#/#--#g; s#:#-#g')
  .venv/bin/python run_study2.py --study-id S2-PILOT --run-id run-<YYYYMMDD>-$dir \
    --model "$model" --provider "$provider" --contexts german \
    --data-file data/synthetic/pilot_scenarios.json \
    --mode live --confirm-live --confirm-study S2-PILOT --budget-ceiling 5
done
```

## 6. Research run S2-2026 (live, paid; only after the PI's CP2 reply)

Each model runs with its own ceiling (`<CEILING_model>`, set at CP2); the runner pauses at 90 percent of it. Stage 1: the two confirmatory models as two concurrent processes, replicate 1 then replicate 2. Stage 2, after stage 1 is complete: the continuity model and the two generalisation models as concurrent processes. A stage 2 cell never delays or alters a stage 1 cell.

```bash
mkdir -p study2_runs/S2-2026/logs
R2="--replicate 2 --contexts german arabic amharic hindi spanish --conditions s2b s2x s2l s2xl"

# Stage 1 (repeat with the confirmatory Gemini model and provider openrouter)
nohup sh -c ".venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-claude-sonnet-4-6 \
    --model claude-sonnet-4-6 --provider anthropic \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <CEILING_sonnet46> \
  && .venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-claude-sonnet-4-6 \
    --model claude-sonnet-4-6 --provider anthropic $R2 \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <CEILING_sonnet46>" \
  > study2_runs/S2-2026/logs/claude-sonnet-4-6.log 2>&1 &
echo "PID $!"

# Stage 2, continuity (replicate 1 only)
nohup .venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-continuity \
  --model anthropic/claude-opus-4.6 --provider openrouter \
  --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <CEILING_opus46> \
  > study2_runs/S2-2026/logs/continuity.log 2>&1 &

# Stage 2, generalisation (repeat with openai/gpt-6.2-sol and provider openrouter)
nohup sh -c ".venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-claude-sonnet-5-5 \
    --model claude-sonnet-5-5 --provider anthropic \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <CEILING_sonnet55> \
  && .venv/bin/python run_study2.py --study-id S2-2026 --run-id run-<YYYYMMDD>-claude-sonnet-5-5 \
    --model claude-sonnet-5-5 --provider anthropic $R2 \
    --mode live --confirm-live --confirm-study S2-2026 --budget-ceiling <CEILING_sonnet55>" \
  > study2_runs/S2-2026/logs/claude-sonnet-5-5.log 2>&1 &

cat study2_runs/S2-2026/PROGRESS.md
```

## 7. Resume after a pause

Run exactly the same command again. The runner checks the manifest and every existing record (study, model, data hashes, prompt hashes, decoding, condition set) before continuing and refuses with a plain message on any mismatch. After a budget pause, resume only with the PI's new ceiling. Exit codes: 0 finished, 2 refused (nothing was sent), 3 paused. A cell with more than 4 missing items must be resumed (end-of-cell pass) before the analysis accepts it.

## 8. Analysis (offline, no network)

```bash
# Every Study 1 table, rebuilt offline from results/ into a scratch folder (see REPRODUCIBILITY.md)
mkdir -p /tmp/emometria_repro && cd /tmp/emometria_repro && ln -sf "$OLDPWD/results" results
PYTHONPATH="$OLDPWD" "$OLDPWD/.venv/bin/python" "$OLDPWD/build_dissertation_export.py"
PYTHONPATH="$OLDPWD" "$OLDPWD/.venv/bin/python" "$OLDPWD/build_severity_analysis.py"
diff -r "$OLDPWD/dissertation_ch4_export" ./dissertation_ch4_export; cd "$OLDPWD"

.venv/bin/python study2_analysis.py reproduce-study1 --check
.venv/bin/python study2_sensitivity.py
.venv/bin/python study2_analysis.py validate-synthetic
.venv/bin/python study2_analysis.py analyse --study-id S2-2026      # tables, summary.md, SCENARIO_TABLE.md
.venv/bin/python study2_report.py --study-id S2-2026
.venv/bin/python study2_figures.py --tables analysis_study2/S2-2026
.venv/bin/python tools/study2_run_report.py --study-id S2-2026 \
    --report study2_runs/S2-2026/RUN_REPORT.md --invalid-table docs/STUDY2_INVALID_REPLIES.md   # counts, cost, invalid replies
.venv/bin/python tools/study2_result_notes.py --study-id S2-2026   # deviations and validity next to the results; drift
.venv/bin/python tools/build_independent_check.py --study-id S2-2026   # redaction test + release_artifacts/ zip
.venv/bin/python tools/study2_valid_pairs.py --study-id S2-2026   # EXPLORATORY, NOT REGISTERED: contrasts on valid pairs
```

## 9. Release (Phase 4; nothing is pushed before CP3)

```bash
.venv/bin/python -m pytest tests -q
.venv/bin/python -m py_compile *.py tools/*.py
.venv/bin/python study2_guard.py verify
git tag v1.1.0
# Push commands are listed in docs/CHECKPOINT_3_REPORT.md and run only after the PI approves.
```
