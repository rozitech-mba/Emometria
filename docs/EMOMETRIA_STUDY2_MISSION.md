# Emometria 1.1 and Study 2: end-to-end mission

Mission file version 2, 28 November 2026 (protocol version 1.1: adds the mismatched-content control `s2m`, the blind-coding unit list and the external reproduction test). Principal investigator (PI): Rozi Qzamil.
This file is written for the development agent (Claude Code or Codex in VS Code). It covers the whole update: build, pilot, research run, analysis and public release. It stops only at the three checkpoints defined in Section 3, where a human decision or a human-only action is required.

## 0. How to work from this file

1. Read this file completely, then read `docs/STUDY2_PROTOCOL.md` completely. The protocol is the source of truth for the research design; this file says how to build and run it. If the two disagree on any point, record the disagreement in `docs/MISSION_STATE.md` under "Blockers" and raise it at the next checkpoint; do not resolve it yourself and do not edit the protocol.
2. State lives in `docs/MISSION_STATE.md` (schema in Section 11). At the start of every session read it and continue from "Next step". Update it after every completed task. A new conversation with no memory of this one must be able to continue from that file alone.
3. Work autonomously. Section 4 says which decisions are yours, which are recorded and carried on, and which stop the mission. Everything not listed there is an implementation detail: decide it, apply the smallest change that does the job, and record it in `docs/DECISIONS_LOG.md` (one line each).
4. Do all mechanical work yourself: edits, tests, git, running scripts, packaging. The PI handles only what you cannot do: approvals at checkpoints, API keys, paid calls, the OSF website, the Zenodo switch and the push to the public repository.
5. Report in the fixed form of Section 11 at the end of every phase and at every checkpoint. No other narrative.
6. British English in documents. No marketing language. No em dashes and no en dashes anywhere in files you write (prose, tables, captions, code comments, commit messages); write "to" or a comma instead. Study 1 artefacts that already contain dashes (the prompt files) are never edited.

## 1. Mission

Deliver Emometria 1.1.0 and Study 2 as defined in `docs/STUDY2_PROTOCOL.md` (version 1.1, sha256 `83d9b674ce745c453986450cfb1dd0dce1c76183989f591d743323c8f8360957`):

- a platform that can run the Study 2 component separation under one fixed wrapper, with run isolation, verified resume, full provenance, two explicit modes (offline and live), interleaving and replicates;
- the Study 2 data, collected after an operational pilot and an OSF registration, within an approved budget;
- the pre-specified analysis, an evaluation report per comparison, and a package another person can check;
- a public release (GitHub Release 1.1.0 with a Zenodo DOI) from which every Study 1 and Study 2 table can be reproduced offline, without any API call.

The scientific baseline is manuscript version 2.9 (23 October 2026). Nothing in this mission changes Study 1, its data or its reported numbers.

## 2. What exists (verified facts about the code base)

These facts were verified on the Emometria 1.0.0 package. The working folder may contain more (documentation added later, a `results/` folder, a `docs/` folder, a git history). Task 1.0 reconciles the two; where the working folder differs from this section, the working folder wins and the difference is recorded in `docs/MISSION_STATE.md` under "Repository facts".

Modules at the repository root: `app.py` (PySide6 desktop GUI, `ApiWorker` QThreads, `QSettings("Emometria", "Emometria")` for keys), `run_experiment.py` (CLI runner), `config.py` (`DEFAULT_MODEL = "claude-opus-4-6"`, `MAX_TOKENS = 16`, `TEMPERATURE = 0`, `CHECKPOINT_EVERY = 25`, OpenRouter URLs, Anthropic prices), `__about__.py` (`VERSION = "1.0.0"`), `analyse_results.py`, `statistical_analysis.py`, `statistical_visualization.py`, `visualize_results.py`, `compare_models.py`, `build_dissertation_export.py`, `build_severity_analysis.py`, `generate_dummy_results.py`, `requirements.txt` (anthropic, requests, certifi, python-dotenv, PySide6, numpy, scipy, matplotlib). No test suite exists.

`run_experiment.py` facts:
- CLI: `--data-dir`, `--prompts-dir` (required), `--output-dir`, `--api-key` (or `ANTHROPIC_API_KEY` / `OPENROUTER_API_KEY` from the environment; `load_dotenv()` is called), `--provider {anthropic, openrouter}`, `--model`, `--culture {amharic, arabic, english, german, hindi, spanish}`, `--condition {1,2,3,4}`, `--max-items`, `--rerun-invalid`, `--dry-run`, `--overwrite`.
- `CULTURES` maps culture keys to countries and data files (`data/<key>_eng.json`; rows carry `text_eng`, `emotion_eng`, `sentiment_eng`). `VALID_EMOTIONS` = anger, fear, sadness, joy, guilt, neutral. `CLASSIFICATION_INSTRUCTION` is the shared user-message instruction. `build_request()` builds conditions 1 to 4; condition 3 and 4 put the profile in the system role and the instruction plus question in the user message.
- `model_subdir()` turns a model id into a folder name (`/` becomes `--`, `:` becomes `-`). Output: `<output-dir>/<model_subdir>/<culture_key>_condition<k>.json`, a JSON list of records with fields `index, question, gold_emotion, gold_sentiment, predicted_emotion, valid, correct, usage`. The response text is lower-cased, stripped and reduced to its first word before storage; the raw response is not stored.
- Anthropic calls go through the native SDK with the system prompt marked `cache_control: ephemeral`; other models go through OpenRouter (`requests`). Three attempts with back-off; after the last failure the run raises. Resume is by record count only. `--dry-run` writes `DRYRUN` predictions into ordinary result files. `--rerun-invalid` patches records in place. Checkpoint every 25 items.
- `app.py` imports `load_system_prompts, build_request, call_api, read_json, model_subdir` from `run_experiment.py` and runs items in parallel worker threads.

Prompt files: `prompts/<prefix>_uncited.txt` and `prompts/<prefix>_cited.txt`, prefixes usa, germany, uae, ethiopia, india, mexico (culture keys english, german, arabic, amharic, hindi, spanish). Each uncited profile has: an opening paragraph (role framing, country identification, task sentence), a bridge sentence ("When making your prediction, apply the following cultural knowledge:"), five bold-headed sections (display rules, expression norms, communication style, self-construal, appraisal patterns), and a closing paragraph ("Use this cultural knowledge to inform your emotion prediction. Pay particular attention to ...; When in doubt ..."). The cited files add parenthetical citations inside the same sentences.

Data folders in the 1.0.0 package: `primary_run_data/claude-opus-4-6/` (a Claude copy from the native SDK model id; NOT the manuscript's copy), `primary_run_data/dissertation_results/` (figures and reports), `appendix_d_probe/` (`anthropic--claude-opus-4.7`, `openai--gpt-5.4`, `google--gemini-3.1-flash-lite`; the exploratory probe), `dissertation_ch4_export/` (consolidated Chapter 4 numbers). The manuscript's Study 1 data are 72 files under `results/anthropic--claude-opus-4.6/`, `results/openai--gpt-4o/`, `results/google--gemini-3-flash-preview/` (24 files each, 400 records each); the PI places this folder in the repository root before the mission starts (it may be untracked by git).

## 3. Checkpoints (the only planned stops)

| Checkpoint | When | What the PI decides or does | What you deliver before stopping |
|---|---|---|---|
| CP1 Build review | end of Phase 1 | sentence partition (approve or edit), the two models, continuity run yes or no, budget ceiling; places API keys in `.env` | `docs/CHECKPOINT_1_REPORT.md` with everything in Section 6 |
| CP2 Go for the research run | after the pilot | accepts the pilot report, registers the study on OSF (human-only), returns URL, DOI, timestamp | `docs/CHECKPOINT_2_REPORT.md` and the OSF packet |
| CP3 Public release | after the analysis and the release dry run | turns on the Zenodo switch for the repository, approves the push | `docs/CHECKPOINT_3_REPORT.md` |

A checkpoint is a stop: finish the report, update `docs/MISSION_STATE.md`, print the fixed-form summary and end the turn. Do not continue past a checkpoint without the PI's reply. The PI's reply follows the templates in `docs/EMOMETRIA_STUDY2_LAUNCH.md`; apply it literally.

## 4. Autonomy rules and pre-settled answers

Decide yourself, apply, record one line in `docs/DECISIONS_LOG.md`: module and function names not fixed in this file; test layout; data structures; error messages; log formats; small dependency choices listed below; anything cosmetic.

Record and carry on (report at the next checkpoint, do not stop): Task 1.0 findings (missing `results/`, extra result copies, a missing `audit_recovered.py`, count mismatches); a provider rejecting a decoding setting; a listed model missing from the account; test failures you fixed; anything that changes the cost estimate.

Stop (end the turn with a fixed-form report, even outside a checkpoint): a change to the protocol would be needed to proceed; any action that spends money outside an approved stage; any action that would write into the Study 1 archive; a request to delete or rewrite Study 1 data; a secret found in the tree or the history; the approved budget ceiling would be exceeded; a provider returns a different model string from the one requested during the research run.

Pre-settled answers (do not ask about these):

1. Python environment: one `.venv` per working folder, created from `requirements.txt`; add `pytest` and `PyYAML` to `requirements.txt` (the only new dependencies allowed without a decisions-log entry). Never install globally.
2. Tests: pytest, under `tests/`, one file per package (`test_study2_runner.py`, `test_study2_prompts.py`, `test_study2_analysis.py`, `test_study2_integration.py`). Tests never call a provider; the offline-mode test imports the runner with network access blocked (a socket guard fixture).
3. New code lives in new modules; legacy modules change only where this file says so (Section 5, W1, item 1). No refactor of working code, no new abstraction layer, no framework, no GUI work beyond the archive guard.
4. Study 2 runs through a new CLI module `run_study2.py`, not through the GUI and not by adding flags to `run_experiment.py`. Provider calls for Study 2 live in `study2_providers.py` with the same retry policy as Study 1 (three attempts, exponential back-off, 429 handled separately) and return the full response object so that provenance can be recorded. Per-model decoding settings live in `study2_config.py` (a dictionary keyed by provider model id; frozen at CP1).
5. Prompt and output naming: Study 2 prompt files `prompts/study2/<prefix>_<code>.txt` (prefixes as in Study 1; codes s2a, s2b, s2x, s2l, s2xl, s2m, s2h); result files `study2_runs/<study_id>/<run_id>/<model_subdir>/<culture_key>_<code>_rep<r>.json`; `run_manifest.json` and `events.jsonl` in `<run_id>/`; `PROGRESS.md` in `<study_id>/`. Study ids: `S2-PILOT` and `S2-2026`. Run ids: `run-<YYYYMMDD>-<model_subdir>`, plus `run-<YYYYMMDD>-continuity` for the continuity run.
6. Bridge sentences: wrapper sentences that only introduce or refer back to the content and cue slots (such as "apply the following cultural knowledge" and "Use this cultural knowledge to inform your emotion prediction") are tagged `wrapper/bridge`. They are included when at least one slot is present (s2x, s2l, s2xl) and omitted in s2a and s2b. This is the default proposal; the PI can override it at CP1. Record the rule in `prompts/study2/PROMPT_MANIFEST.json` and in the XL versus C3 diff.
7. Opening sentence: where role framing and country identification share one sentence ("You are an emotion classification system with expertise in the emotional expression patterns of German culture."), propose a split so that s2a keeps the role part ("You are an emotion classification system.") and omits the country part. Propose, do not decide: the PI confirms at CP1.
8. Cue classes: `numeric` (a proportion or count of labels or sentiment), `directive` (an instruction that steers label choice, with or without a number), `benchmark_reference` (a reference to the dataset, benchmark, annotators or respondents that conveys expected answers). A condition is "without cues" only when all three classes are absent. A sentence that carries cultural exposition and a cue in the same sentence is `mixed` and gets a split or removal proposal with a reason. When in doubt between `content` and a cue class, propose `mixed` and let the PI decide.
9. Pilot: `data/synthetic/pilot_scenarios.json`, 20 fictional English scenarios in the CuLEmo row format (`text_eng`, `emotion_eng`, `sentiment_eng`, plus `synthetic: true`), context Germany, all built conditions, replicate 1, interleaved, both models. Pilot files are ineligible for analysis (study id `S2-PILOT` is refused by the analysis module).
10. Model candidates: list what the account can see (Anthropic `models.list()`; OpenRouter `GET /api/v1/models`, both free). Shortlist rule: for each of two different provider families, prefer the most recent generally available model that is not marked preview, beta or experimental, whose API lets reasoning be disabled or limited, whose output limit does not count hidden reasoning tokens (or document the budget needed), that is served through an existing code path (Anthropic SDK or OpenRouter), and whose list price makes the cost table affordable. Present a shortlist table (identifier, provider path, release status, reasoning control, output-limit semantics, prices, notes) with one recommended pair. The PI confirms or names other identifiers at CP1. Also report whether `claude-opus-4-6` (Anthropic SDK) and the three Study 1 identifiers (`anthropic/claude-opus-4.6`, `openai/gpt-4o`, `google/gemini-3-flash-preview` on OpenRouter) are still served; the continuity run uses the one whose archived folder is the manuscript's copy (`anthropic--claude-opus-4.6`, i.e. the OpenRouter identifier) if it is still served, otherwise none.
11. Decoding: temperature 0 and one output limit per model, identical across conditions within a model, never changed mid-run. If a provider rejects temperature for a chosen model, record it and report it at CP1 before the freeze; do not silently fall back. Where reasoning cannot be disabled, use the smallest documented budget and record it; never present two models as identically configured when they are not.
12. Token counts before the pilot: Anthropic's token-count endpoint for Anthropic candidates (free); a labelled local estimate (characters divided by 4) for OpenRouter candidates. The pilot replaces estimates with measured values; the cost table is recomputed from pilot measurements before CP2.
13. Budget: the PI gives a ceiling in USD at CP1. The runner computes running cost per model from returned usage and the prices recorded in `study2_config.py`, writes it to `PROGRESS.md` after every cell, and pauses the run at 90 percent of the ceiling. Caching: keep the Anthropic `cache_control: ephemeral` mechanism exactly as in Study 1 for every Study 2 condition that has a system prompt; record cache usage.
14. Transport failures: an item whose call fails after the retries is recorded with `predicted_emotion: null`, `valid: false`, `transport_failure: true` and the error class; the runner continues. At the end of each cell it makes one further pass over the failed items with the same settings (that is a resume, not a change). Items still missing are listed in `PROGRESS.md`. Pause rules during the research run: 5 consecutive transport failures; invalid-response rate above 10 percent in the first 50 items of a cell; running cost at 90 percent of the ceiling; a provider model string that differs from the requested identifier.
15. Missing items in the analysis: primary estimates use items with a recorded model response in every condition of the contrast (pairwise complete) and report the missing count per cell; a sensitivity line treats missing as incorrect. A cell with more than 4 missing items (1 percent) is re-run for the missing items through the resume path before analysis, within the ceiling.
16. Run order: for each model, replicate 1 of all built conditions, context order as in the manuscript (english, german, arabic, amharic, hindi, spanish), then replicate 2 of s2b, s2x, s2l, s2xl in the same context order; the two models run as two concurrent processes (different providers); the continuity run starts after both models have completed replicate 2.
17. Interleaving: for each item, the calls for all requested conditions are issued in a shuffled order seeded by sha256 of `study_id|model_id|culture_key|replicate`; the order is recorded in the manifest. Calls within an item are sequential.
18. Long runs: start each model's process detached (`nohup ... > study2_runs/S2-2026/logs/<model_subdir>.log 2>&1 &`), record the PID in `PROGRESS.md`, and poll `PROGRESS.md`; the PI may close the panel. Resume is always the same command; the runner verifies the manifest before continuing.
19. Operator clarity: console output is one line per 25 items per condition plus one summary line per cell; `PROGRESS.md` is a table (model, context, condition, replicate, items done, valid, invalid, retries, transport failures, missing, cost so far, ceiling, state) refreshed after every cell and on every pause; failure messages say what happened and what to do next in plain words (for example "Provider returned HTTP 429 five times in a row. Paused. Resume with the same command."). No other UI work.
20. Keys: read from `.env` (gitignored; `python-dotenv` already in use) or the environment, never from arguments in scripts you write; never print them; manifests and records redact any value that looks like a key (the redaction test proves it).
21. Git: the integration branch is `study2`, created from the current HEAD after committing any pending state. Package branches `study2-prompts` and `study2-analysis` live in worktrees `../emometria-s2prompts` and `../emometria-s2analysis`. Commits add explicit file lists (never `git add .` or `git add -A`); `.env`, keys and `study2_runs/` raw data are never added. Merge order at integration: prompts, then analysis, with merge commits. Tags: `v1.1.0-rc1` at the freeze, `v1.1.0-rc2` if a defect fix follows the pilot, `v1.1.0` at release. Main is untouched until the release merge.
22. Ownership of shared files: only Window 1 (main checkout) edits `README.md`, `REPRODUCIBILITY.md`, `CHANGELOG.md`, `DATA_NOTICE.md`, `CITATION.cff`, `.gitignore`, `__about__.py`, `requirements.txt`, `config.py`, `run_experiment.py`, `app.py`, `tests/conftest.py` (the shared fixtures, including the socket guard), and everything under `docs/` except the package documents named in Section 5. Windows 2 and 3 keep any fixture they need inside their own test file. Worktrees never write to the main checkout; they read `results/` from it by absolute path (recorded as `MAIN_CHECKOUT` in `docs/MISSION_STATE.md`).

## 5. Phase 1: build (Emometria 1.1.0-dev)

Three packages run in parallel (three VS Code windows) and one integration step closes the phase. If the PI chooses to run everything in one window, do the packages in the order W1, W2, W3, then integration, in the main checkout, without worktrees.

### Task 1.0 (Window 1, before anything else): reconciliation and data identity

1. Verify `docs/STUDY2_PROTOCOL.md` exists and its sha256 equals the value in Section 1. If not, stop.
2. Inventory the working folder against Section 2: list every root module, every folder, the git state (branch, pending changes, tags), the presence of `results/`, `docs/`, `tests/`, `tools/audit_recovered.py`. Write the differences to `docs/MISSION_STATE.md` under "Repository facts".
3. Commit any pending state ("Pre-Study 2 state", explicit file list), create branch `study2`, create the two worktrees and branches of Section 4 item 21, write `MAIN_CHECKOUT` (absolute path) into `docs/MISSION_STATE.md`, and commit the state file. Report "worktrees ready" in the fixed form so that Windows 2 and 3 can start.
4. Data identity gate: `results/` must contain the three folders `anthropic--claude-opus-4.6`, `openai--gpt-4o`, `google--gemini-3-flash-preview`, 24 files each (`<culture_key>_condition<k>.json`), 400 records each, indices 0 to 399 exactly once. Write `study1_manifest.json` with the sha256 of every file, of every file under `prompts/`, of the six data files and of `docs/STUDY2_PROTOCOL.md`. Verify these exact counts of `correct == true`:

| model folder | C1 | C2 | C3 | C4 | denominator |
|---|---|---|---|---|---|
| anthropic--claude-opus-4.6 | 1,127 | 1,141 | 1,212 | 1,218 | 2,400 each |
| openai--gpt-4o | 1,342 | 1,367 | 1,405 | 1,391 | 2,400 each |
| google--gemini-3-flash-preview | 1,298 | 1,213 | 1,255 | 1,239 | 2,400 each |
| pooled | 3,767 | 3,721 | 3,872 | 3,848 | 7,200 each |

   Any difference, a missing folder, or other result copies anywhere in the tree (`primary_run_data/claude-opus-4-6/`, `appendix_d_probe/*`, a `dummy_results/` folder, anything else) are recorded with PASS or FAIL per count. Do not pick a copy yourself and do not change any calculation to make numbers match. Other copies are never read by Study 2 code except for the explicitly labelled drift comparison. A FAIL does not stop the build; it is a CP1 blocker that must be resolved before the pilot.

### W1: core runner (Window 1, main checkout, branch `study2`)

Owns: `run_study2.py`, `study2_providers.py`, `study2_config.py`, `study2_guard.py`, `study1_manifest.json`, `tests/conftest.py`, `tests/test_study2_runner.py`, `docs/STUDY2_RUNBOOK.md`, `.gitignore` (add `.venv/`, `study2_runs/`, `release_artifacts/*.zip`), and the two legacy guards below.

1. `study2_guard.py`: one function that refuses any output path under `results/`, `primary_run_data/`, `appendix_d_probe/`, `dissertation_ch4_export/` or `prompts/`, and one that verifies `study1_manifest.json` against the tree. Used by `run_study2.py`, by `run_experiment.py` (output-dir check at start) and by `app.py` (output-dir check in `_run_experiment`, with a plain dialog message). These two calls are the only changes to legacy modules.
2. `run_study2.py` CLI: `--study-id`, `--run-id`, `--model <provider model id>`, `--provider {anthropic, openrouter}`, `--contexts <culture keys>`, `--conditions <codes>`, `--replicate <n>`, `--data-dir`, `--prompts-dir prompts/study2`, `--data-file` (overrides the data directory for the pilot set), `--mode {offline, live}` (default offline), `--confirm-live`, `--confirm-study <study_id>`, `--budget-ceiling <usd>`, `--max-items`, `--results-dir` (Study 1 archive location, default `results/`, read-only). No `--rerun-invalid`, no `--overwrite` for Study 2 paths.
3. Modes: offline constructs no provider client; dry runs write only under `study2_runs/_dryrun/` with `dry_run: true` in every record and count tokens per condition. Live requires: `--confirm-live`, `--confirm-study` equal to `--study-id`, an approved `prompts/study2/decisions.yaml` for every requested context, `docs/STUDY2_FREEZE.md` present with a code tag that matches the current commit (for `S2-PILOT` and `S2-2026`), keys available, and a budget ceiling.
4. Requests: user message identical to Study 1 condition 3 (`CLASSIFICATION_INSTRUCTION` + blank line + question); system prompt from the built file for the condition; the Anthropic cache-control mechanism as in Study 1; decoding from `study2_config.py`.
5. Records: the Study 1 fields plus `study_id, run_id, replicate, condition_code, culture_key, model_id, provider, provider_model_string, provider_response_id, raw_response_text, finish_reason, request_sha256, request_body_redacted, prompt_sha256, user_message_sha256, decoding, timestamp_utc, latency_ms, retry_count, transport_failure, error_class, parser_version, code_revision, dry_run, synthetic, missing_fields`. Fields a provider does not supply are null and listed in `missing_fields`, never inferred. The parser is the Study 1 normalisation (strip punctuation, first word, lower case) applied to `raw_response_text`; invalid stays invalid.
6. Manifest: model, provider, endpoint, redacted CLI arguments, data file hashes, prompt file hashes, decoding, package version, python version, code revision, start and end time, counts (items, valid, invalid, retries, transport failures, missing), interleave seed and orders, budget ceiling and running cost. `events.jsonl`: one line per retry, transport failure, pause, resume and cell completion.
7. Resume: verify `study_id`, `model_id`, data hashes, prompt hashes and decoding against the manifest and against every existing record before continuing by record count; any mismatch stops with a plain message. Checkpoint every 25 items per condition file and on every pause.
8. Interleaving, replicates, pause rules, cost tracking, `PROGRESS.md` and console output as in Section 4 items 13 to 19. The runner refuses replicate 2 for s2a, s2m and s2h.
9. `docs/STUDY2_RUNBOOK.md`: every command of the mission (dry run, token count, pilot, research run per model, resume, analysis, release), each copy-ready.
10. Tests: guard refusals (both legacy entry points), offline mode constructs no client, live-mode refusals (missing confirmation, unapproved decisions file, missing freeze, mismatched tag), request construction for all seven codes against synthetic prompts, record schema and null handling, manifest writing, resume verification (positive and each mismatch), dry-run isolation, interleave determinism and per-file checkpointing, replicate naming and the replicate 2 restriction, transport-failure recording and the end-of-cell pass, budget pause, secret redaction (a manifest written with a fake key contains no trace of it).

### W2: prompts and partition (Window 2, worktree `../emometria-s2prompts`, branch `study2-prompts`)

Owns: `prompt_audit.py`, `build_study2_prompts.py`, `prompts/study2/*`, `data/synthetic/*`, `tests/test_study2_prompts.py`, `docs/STUDY2_PROMPTS.md`.

1. `prompt_audit.py`: splits a prompt file into sentences with stable ids `<CC>-<nn>` (CC in US, DE, AE, ET, IN, MX; bold section headings are their own units), tags each sentence `wrapper/role`, `wrapper/country_identification`, `wrapper/task_instruction`, `wrapper/format`, `wrapper/bridge`, `content`, `cues/numeric`, `cues/directive`, `cues/benchmark_reference` or `mixed`, with a confidence and a reason, and writes a markdown and a JSON report. Documented as a candidate finder for human review: it does not decide what a clean prompt is and does not prove the absence of leakage. It distinguishes its automatic candidates from the approved decisions file.
2. Run it on the six uncited profiles. The known numeric cues are a check on the detector, not a definition of it: Germany 87 percent neutral, UAE 58 percent neutral, Ethiopia 29.5 percent anger, India 57 percent negative sentiment, Mexico 48 percent negative sentiment; Germany also has directives favouring neutral. Do not pre-declare that any context (including the USA) has no cues; report what you find.
3. Write `prompts/study2/SENTENCES.json` first: the unit list only (id, context, verbatim text, position), with no tag, confidence or reason. It is the common unit list for the independent blind codings of protocol Section 3.2; it must not reveal the automatic proposal. Then write `prompts/study2/CANDIDATES_REPORT.md` (sentence by sentence, with the split proposals of Section 4 items 6 to 8) and `prompts/study2/decisions.yaml` (same content, `status: proposed` per context, a `decided_by` and `date` field left empty).
4. `build_study2_prompts.py`: reads `decisions.yaml`; refuses contexts whose status is not `approved`; writes the seven (or, for a context without cues, three) prompt files per context from one template with fixed slot order: wrapper opening, bridge (per item 6), content slot, cues slot, wrapper closing; `s2h` is the Study 1 uncited file copied byte for byte; `s2m` is `s2x` with the content slot replaced, verbatim, by the approved content of the donor context under the fixed rotation of protocol Section 3.3 (german receives the arabic content, arabic the amharic, amharic the hindi, hindi the spanish, spanish the german), built only for these five contexts and only when both the target and the donor context are approved; the manifest records the donor. Writes `prompts/study2/PROMPT_MANIFEST.json` (file, sha256, word count, sentence ids included) and `prompts/study2/XL_vs_C3_diff.md` (s2xl against the original uncited file, per context). Writes a build log that states, per context, which conditions were built and why.
5. Build once now from a synthetic decisions file (fictional profile) to prove the template and the tests; do not build from the real decisions file until CP1 approval.
6. `data/synthetic/pilot_scenarios.json` (Section 4 item 9) and `docs/STUDY2_PROMPTS.md` (how the partition works, the sentence id scheme, the bridge rule, how to re-run the audit).
7. Tests: sentence splitting and ids are stable across runs; each cue class is detected on a synthetic prompt; `mixed` is produced for a crafted sentence; the builder refuses an unapproved context; slot order and byte-exact `s2h`; `s2m` equals `s2x` outside the content slot and carries the donor's content verbatim under the fixed rotation; a context without cues yields three files; the audit on built `s2a`, `s2b`, `s2x` synthetic prompts finds no cue.

### W3: analysis (Window 3, worktree `../emometria-s2analysis`, branch `study2-analysis`)

Owns: `study2_analysis.py`, `study2_report.py`, `study2_sensitivity.py`, `tools/audit_recovered.py` (copied, never edited), `analysis_study2/_synthetic_validation/*`, `tests/test_study2_analysis.py`, `docs/STUDY2_ANALYSIS.md`.

1. Locate `audit_recovered.py` (in the working folder, in `tools/`, or where the PI placed it). Record its sha256 and the sha256 of its inputs. Run it unchanged on `MAIN_CHECKOUT/results/`. It must reproduce: pooled C3 minus C2 = +2.10, interval 0.69 to 3.54, cluster-swap p = 0.0040; Germany C4 minus C1 = +21.92, interval 18.55 to 25.29; Mexico C4 minus C1 = -10.25, interval -13.42 to -7.18; Claude C3 minus C2 = +2.96, interval 1.37 to 4.57; C3 to C4 changes 297 = 89 + 113 + 95; German neutral transitions 298 in, 11 out, 260 and 10 correct, 38 and 1 incorrect. Write `analysis_study2/STUDY1_REPRODUCTION.md` with PASS or FAIL per number. Do not hunt for seeds or alter the method; a FAIL or a missing script is a CP1 blocker, recorded, not fixed by you.
2. `study2_analysis.py`: imports the resampling functions of `audit_recovered.py` (same unit: exact question string after trimming outer whitespace; percentile bootstrap, 10,000 resamples, fixed seed; cluster-swap permutation, 19,999 assignments, plus-one correction). Implements protocol Sections 4.1 to 4.4 exactly: per-condition accuracy, balanced accuracy, macro-F1 over the fixed six classes (invalid or missing-as-incorrect handling per Section 4 item 15), majority-label share, per-label precision and recall, confusion matrices, transition decomposition between any two conditions; the primary family (`s2x - s2b`, `s2l - s2b`, `s2xl - s2x`, `s2x - s2m`; accuracy; two-sided; Bonferroni over 4; replicate 1) with intervals and permutation p-values; the secondary estimands with intervals and no p-values: interaction `(s2xl - s2l) - (s2x - s2b)` with all four conditions kept together per cluster, anchors `s2x - s2a` and `s2b - s2a`, mismatched content against the base `s2m - s2b`, balanced accuracy and macro-F1 per contrast, replicate stability (item-level agreement between replicates 1 and 2, accuracy spread), wrapper rebuild `s2h - s2xl`, drift (`s2h` versus archived Study 1 C3 for the same model string, descriptive); pooled results marked exploratory. Refuses files with `dry_run: true`, `synthetic: true` or study id `S2-PILOT`.
3. Validate on synthetic data under `analysis_study2/_synthetic_validation/`: a case with known main effects and no interaction, a case with an interaction, a case with missing items; write the expected versus computed table.
4. `study2_report.py`: one markdown evaluation report per comparison (prompts compared with hashes and word counts, data source, metrics, labels gained and lost, uncertainty, stability, provenance coverage, missing items); numbers and pre-specified wording only.
5. `study2_sensitivity.py`: protocol Section 4.5, from Study 1 bootstrap standard errors for analogous paired contrasts, 400 rows per cell and the pooled five-context case, two or three stated disagreement-rate scenarios, 80 percent power at the family-adjusted alpha; every assumption stated; output `analysis_study2/SENSITIVITY.md`.
6. Figures: a figure script producing print-ready black-and-white figures with hatching from the CSV outputs (colour versions come later from the same CSVs).
7. `docs/STUDY2_ANALYSIS.md` and tests: metric functions on hand-computed examples; invalid and missing handling; the interaction and anchor estimators on the synthetic cases; refusal of dry-run, synthetic and pilot files; the report generator.

### Integration (Window 1, after W2 and W3 report done)

1. Merge `study2-prompts` then `study2-analysis` into `study2` with merge commits; resolve conflicts keeping both packages' tests green; remove the worktrees (`git worktree remove`), keep the branches.
2. Add `pytest` and `PyYAML` to `requirements.txt` if not yet there; `__about__.py` VERSION `1.1.0-dev`; `CHANGELOG.md` entry; `docs/DEVIATIONS.md` (empty log: date, phase, what, why, effect); `docs/DECISIONS_LOG.md` consolidated.
3. `docs/STUDY2_PREREGISTRATION.md` from the protocol in the OSF structure (question stated positively; competing scenarios of protocol Section 4.6; conditions; contexts; models as placeholders; replicates; variables and metrics; the primary and secondary plan; exclusion rules; stopping and deviation rules; the disclosure that Study 1 results are known and that an operational pilot on synthetic scenarios precedes registration; placeholders for the code tag and hash, prompt hashes, model identifiers, decoding settings, registration URL, DOI and timestamp).
4. Gate B material without spending: availability tables (Section 4 item 10), decoding table per candidate, offline dry run for Germany with token counts per condition (provisional, on the original profiles if the partition is not yet approved), cost table per model for the pilot (20 scenarios x all conditions), replicate 1 (5 x 7 x 400 + 3 x 400 = 15,200 calls), replicate 2 (5 x 4 x 400 = 8,000 calls) and the continuity run (15,200 calls): identifier, cited list prices, token counts, output limit, no-caching and caching scenarios where supported, reasoning note, 5 percent retry margin.
5. Full test suite and `python -m py_compile` on every module; `README.md` and `REPRODUCIBILITY.md` sections for Study 2 (structure, conditions, modes, flags, provenance, audit tool, the Study 1 identity manifest, offline reproduction of every Study 1 table); commit "Add Study 2 component-separation support".
6. Write `docs/CHECKPOINT_1_REPORT.md` (Section 6) and stop.

## 6. Checkpoint 1 report and how to apply the PI's reply

`docs/CHECKPOINT_1_REPORT.md` contains, in this order: (1) data identity table with PASS or FAIL per count, the protocol hash check and every other result copy found; (2) Study 1 reproduction table (published value, computed value, PASS or FAIL); (3) the partition review table: one row per sentence (id, text, proposed tag, confidence, proposed split if any) for all six contexts, with the three rules of Section 4 items 6 to 8 stated above the table; (4) model shortlist with the recommended pair and the continuity-run availability; (5) decoding table; (6) cost table with totals; (7) the pre-registration draft (link to the file); (8) sensitivity table; (9) file-by-file summary of changes; (10) test results; (11) anything not verified or assumed. The report also names `prompts/study2/SENTENCES.json` as the unit list for the independent blind codings; the codings and their agreement analysis are produced outside this mission and arrive with the CP1 reply.

Applying the reply (template CP1 in the launch file):
0. If the PI has placed blind-coding files and an agreement report under `docs/review/`, leave them unchanged, add them to git, and list their sha256 in `docs/STUDY2_FREEZE.md`; the pre-registration text cites the agreement figures from that report verbatim.
1. Edit `prompts/study2/decisions.yaml` exactly as instructed, sentence id by sentence id ("approved as proposed" means every other row keeps its proposed tag); set `status: approved`, `decided_by: PI`, the date.
2. Build the real Study 2 prompts; run `prompt_audit.py` on every built file; any cue candidate in an `s2a`, `s2b` or `s2x` file stops the mission with the finding.
3. Write `study2_config.py` with the two models (and the continuity model if any), their decoding settings and prices; recount tokens on the built prompts; recompute the cost table.
4. Write `docs/STUDY2_FREEZE.md` (models, decoding, budget ceiling, freeze date, sha256 of every built prompt, of the protocol, of `decisions.yaml`, of the pilot set, the Study 1 manifest hash, package version, commit hash); fill the model, decoding, prompt-hash and code placeholders in `docs/STUDY2_PREREGISTRATION.md`; VERSION `1.1.0-rc1`; CHANGELOG; tests; commit "Freeze 1.1.0-rc1 for Study 2"; tag `v1.1.0-rc1`.
5. Continue to Phase 2a without stopping.

## 7. Phase 2a: pilot, then Checkpoint 2

1. Confirm `.env` provides the keys the two providers need (never print them). Run the pilot (Section 4 item 9) per model in live mode under `study2_runs/S2-PILOT/`. Stop rules during the pilot: measured cost per call above 1.5 times the estimate; 3 consecutive transport failures.
2. Pilot report `docs/CHECKPOINT_2_REPORT.md`: per model, calls issued, valid and invalid, three examples of `raw_response_text` next to the parsed label, provenance completeness (every `missing_fields` list observed), retries and failures, latency, usage, measured cost per call against the estimate, whether decoding was honoured (output length, reasoning tokens billed), the provider model string observed; the cost table recomputed from measured values for replicate 1, replicate 2 and the continuity run against the ceiling; archive hashes unchanged.
3. Operational defect found (request construction, parsing, provenance, retries): fix with the smallest change, test, record in `docs/DEVIATIONS.md`, VERSION `1.1.0-rc2`, tag `v1.1.0-rc2`, update `docs/STUDY2_FREEZE.md` and the registration placeholders, re-run the pilot. Prompt wording never changes in this phase; a prompt problem is a stop.
4. OSF packet `docs/osf_packet/`: the registration text ready to paste (one file per OSF form field), the list of files to upload (`docs/STUDY2_PROTOCOL.md`, `docs/STUDY2_PREREGISTRATION.md`, `docs/STUDY2_FREEZE.md`, `prompts/study2/PROMPT_MANIFEST.json`, `prompts/study2/decisions.yaml`) and a ten-line checklist for the website. The registration is made in the PI's name (Rozi Qzamil); further contributors are added only by the PI. Stop at CP2.

Applying the CP2 reply: record URL, DOI and timestamp in `docs/STUDY2_PREREGISTRATION.md` and `docs/STUDY2_FREEZE.md`; commit "Record OSF registration"; continue to Phase 2b without stopping.

## 8. Phase 2b: research run

Run `S2-2026` exactly as in protocol Sections 3.4 and 3.7 with the frozen models and the run order of Section 4 item 16, detached per Section 4 item 18, with the pause rules of item 14 and the budget rule of item 13. Never change prompts, decoding or code during the run; a cell that cannot be completed stays incomplete and is reported. Resume only through the manifest-verified path; record every pause and resume. When every cell is complete (or reported incomplete), write `study2_runs/S2-2026/RUN_REPORT.md`: the cell table with counts, invalid per cell, transport failures and retries, missing items, measured cost per model and in total against the ceiling, provider model strings observed, every pause, resume and deviation, archive hashes unchanged. Continue to Phase 3 without stopping unless a stop rule fired.

## 9. Phase 3: analysis

1. Verify every record file of `S2-2026`: `dry_run` false, `synthetic` false, prompt hashes match `PROMPT_MANIFEST.json`, decoding matches `docs/STUDY2_FREEZE.md`, model strings match. A mismatch is a stop.
2. Re-run the Study 1 reproduction and report the PASS table again.
3. Run `study2_analysis.py` for `S2-2026` (primary family, secondary estimands, replicate stability, wrapper rebuild, drift where the model string matches, pooled exploratory; the continuity run in its own tables); `study2_report.py` for every comparison; CSV tables, `summary.md` (numbers and pre-specified sentences only), black-and-white figures and the figure script under `analysis_study2/S2-2026/`.
4. `analysis_study2/S2-2026/SCENARIO_TABLE.md`: for each competing scenario of protocol Section 4.6, the observed patterns that match and do not match, per model, with the numbers; no verdict sentence.
5. List every entry of `docs/DEVIATIONS.md` next to the results it could affect.
6. Independent-check package: a zip of `study2_runs/S2-2026/` (redacted requests only; run the redaction test over it) and of `analysis_study2/S2-2026/`, with its sha256, under `release_artifacts/`. Commit "Study 2 analysis outputs" (tables, reports, figures, scripts; raw records stay out of git).
7. Continue to Phase 4.

## 10. Phase 4: release (Emometria 1.1.0), then Checkpoint 3

1. Documentation: `README.md` (what the platform does; Study 1 and Study 2 structure; the two modes; offline reproduction of every Study 1 and Study 2 table without an API call; how to run a new experiment; the audit tool; the synthetic example), `REPRODUCIBILITY.md` (identity manifests, prompt hashes, code tags, registration DOI, exact commands), `DATA_NOTICE.md` (CuLEmo-derived materials remain under their original authors' terms and attribution and are not relicensed under MIT; the Hugging Face dataset card states MIT while the repository README describes CC BY 4.0 and links to CC BY-SA 4.0; Emometria code is MIT), `CITATION.cff` (version 1.1.0), `CHANGELOG.md` (1.1.0 summarising dev, rc1 and any rc2).
2. Hygiene: redaction test; search the tree and the history of `study2` for key-like strings; confirm `.env` and keys are ignored; confirm no raw result file was added against policy. A finding is a stop.
3. Tests and `py_compile`; VERSION `1.1.0`; commit "Release 1.1.0"; merge `study2` into `main` with a merge commit; tag `v1.1.0`. Do not push yet.
4. External reproduction test: write `docs/EXTERNAL_REPRO_TEST.md`, one page for a person who has never seen the project: install from the README alone, reproduce one named Study 1 table and one named Study 2 table in offline mode, and report (a) every step where the README was not enough, (b) whether the numbers matched, (c) time taken. The PI gives it to one outside person before answering CP3; findings come back with the CP3 reply and are fixed before the push.
5. Release dry run: the exact `git push` commands, the release notes (from the CHANGELOG entry plus the registration DOI), the asset list (the independent-check zip, the analysis tables). Write `docs/CHECKPOINT_3_REPORT.md` and stop at CP3.

Applying the CP3 reply (Zenodo switch confirmed on, push approved): push `main` and the tags; create the GitHub Release `v1.1.0` with the notes and assets; tell the PI to read the Zenodo DOI; when the DOI arrives, add the badge and the citation line to `README.md` and `CITATION.cff`, commit "Add Zenodo DOI", push. Update `docs/MISSION_STATE.md` to "Complete" and print the final fixed-form report with the Definition of done checked line by line.

## 11. Reporting format and the state file

Every phase end, checkpoint and stop uses this form and nothing else:

```
COMPLETED: <what was finished, with file names and test counts>
BLOCKS: <what genuinely blocks progress, or "none">
NEXT: <the next step, or the decision needed, named precisely>
SCHEDULE: <any material impact, or "none">
```

`docs/MISSION_STATE.md` schema:

```
# Mission state
Phase: <1 | CP1 | 2a | CP2 | 2b | 3 | 4 | CP3 | Complete>
Last completed task: <id and one line>
Next step: <one line, enough for a fresh session to continue>
MAIN_CHECKOUT: <absolute path>
Code tag: <none | v1.1.0-rc1 | v1.1.0-rc2 | v1.1.0>
Blockers: <list or none>
Repository facts: <differences from Mission Section 2>
Checkpoint replies received: <CP1 date | CP2 date | CP3 date>
```

## 12. Definition of done

- [ ] Task 1.0 PASS for all sixteen counts; `study1_manifest.json` written; archive hashes unchanged at every phase end
- [ ] Study 1 reproduction PASS for every published number
- [ ] `decisions.yaml` approved by the PI; built prompts; audit clean on s2a, s2b, s2x
- [ ] Freeze tag with `docs/STUDY2_FREEZE.md`; registration placeholders filled
- [ ] Pilot passed; OSF registration recorded before the first research call
- [ ] `S2-2026` complete to the protocol's scope within the ceiling; `DEVIATIONS.md` complete
- [ ] `analysis_study2/S2-2026/` complete, including `SCENARIO_TABLE.md` and the independent-check zip
- [ ] GitHub Release `v1.1.0`, Zenodo DOI in README and CITATION.cff, offline reproduction documented, secret scan clean
- [ ] Final fixed-form report delivered

## Appendix A: files this mission creates

```
docs/STUDY2_PROTOCOL.md            (PI, unchanged)      docs/EMOMETRIA_STUDY2_MISSION.md (this file)
docs/MISSION_STATE.md              docs/DECISIONS_LOG.md           docs/DEVIATIONS.md
docs/STUDY2_RUNBOOK.md             docs/STUDY2_PROMPTS.md          docs/STUDY2_ANALYSIS.md
docs/STUDY2_PREREGISTRATION.md     docs/STUDY2_FREEZE.md           docs/osf_packet/
docs/CHECKPOINT_1_REPORT.md        docs/CHECKPOINT_2_REPORT.md     docs/CHECKPOINT_3_REPORT.md
docs/review/ (blind codings and agreement report, supplied by the PI)   docs/EXTERNAL_REPRO_TEST.md
study1_manifest.json
run_study2.py  study2_providers.py  study2_config.py  study2_guard.py
prompt_audit.py  build_study2_prompts.py
study2_analysis.py  study2_report.py  study2_sensitivity.py  tools/audit_recovered.py (copy)
prompts/study2/SENTENCES.json  prompts/study2/CANDIDATES_REPORT.md  prompts/study2/decisions.yaml  prompts/study2/PROMPT_MANIFEST.json
prompts/study2/XL_vs_C3_diff.md      prompts/study2/<prefix>_<code>.txt
data/synthetic/pilot_scenarios.json
study2_runs/_dryrun/  study2_runs/S2-PILOT/  study2_runs/S2-2026/ (raw data; not in git)
analysis_study2/STUDY1_REPRODUCTION.md  analysis_study2/SENSITIVITY.md  analysis_study2/_synthetic_validation/
analysis_study2/S2-2026/   release_artifacts/
tests/conftest.py  tests/test_study2_runner.py  tests/test_study2_prompts.py  tests/test_study2_analysis.py  tests/test_study2_integration.py
```

## Appendix B: conditions and naming

| Protocol id | Code | Built from | Replicates |
|---|---|---|---|
| S2-A | s2a | wrapper without country identification; no bridge; no content; no cues | 1 |
| S2-B | s2b | wrapper; no bridge; no content; no cues | 1, 2 |
| S2-X | s2x | wrapper + bridge + content | 1, 2 |
| S2-L | s2l | wrapper + bridge + cues | 1, 2 |
| S2-XL | s2xl | wrapper + bridge + content + cues | 1, 2 |
| S2-M | s2m | wrapper + bridge + the donor context's approved content (rotation: german from arabic, arabic from amharic, amharic from hindi, hindi from spanish, spanish from german); five cue contexts only | 1 |
| S2-H | s2h | Study 1 uncited profile, byte for byte | 1 |

Culture keys and prefixes: english/usa, german/germany, arabic/uae, amharic/ethiopia, hindi/india, spanish/mexico. The USA builds s2a, s2b, s2x only if its approved decisions file contains no cue sentence.
