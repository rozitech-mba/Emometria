# Architecture

This document describes how Emometria 1.1.0 is put together: the Study 1 pipeline of version 1.0.0 and the design choices behind it, the modules (including the desktop interface and the Study 2 and Study 2b components of 1.1.0), the on-disk storage model, the validation layer, the configuration surface, and the known limitations. The Study 2 and Study 2b runner, guards and analysis are described in `docs/STUDY2_RUNBOOK.md`, `docs/STUDY2_ANALYSIS.md` and `REPRODUCIBILITY.md`.

## The pipeline

In Study 1, Emometria runs one item at a time through a fixed sequence:

```
CuLEmo Benchmark
      │   400 items per culture (data/*.json)
      ▼
Six Cultural Contexts        USA · Germany · UAE · Ethiopia · India · Mexico
      │
      ▼
Four Context Conditions      C1 No Context · C2 Country Label
      │                      C3 Cultural Prompt · C4 Cited Cultural Prompt
      ▼
Three LLMs                   Claude Opus 4.6 (Anthropic SDK)
      │                      GPT-4o · Gemini 3 Flash Preview (OpenRouter)
      ▼
Validation & Checkpointing   per-item validation; checkpoint every N items
      │
      ▼
Statistical Analysis         descriptive + inferential (Cochran's Q, McNemar,
      │                      Page's L, Cohen's h, paired bootstrap)
      ▼
Measured Accuracy Outputs    CSVs, statistical reports, figures
```

Each item is presented under one condition to one model, the prediction is recorded, and the per-cell array of 400 predictions is written to disk. The four condition arrays for a culture share the same item indices, so they can be paired item-by-item in the analysis.

## Design principles

- **Provider-agnostic execution.** A single classification path dispatches to either the native Anthropic SDK (Claude) or OpenRouter (GPT-4o, Gemini). The prompt construction, decoding parameters, validation, and output format are identical regardless of provider, so the manipulation under study (cultural context depth) is the only thing that varies across an experiment. This keeps the three models comparable.

- **Checkpointing.** Intermediate results are flushed to disk every `CHECKPOINT_EVERY` items (default 25). A long run that is interrupted (by a rate limit, a network failure, or the user) does not lose completed work, and the run can resume. Given that a full run is 28,800 calls, durability matters.

- **Audit trail.** Every item's record persists the index, the question, the gold emotion and sentiment, the predicted emotion, validity and correctness flags, and token usage. Nothing about a prediction is inferred after the fact; the stored record is the primary evidence behind every reported number.

## Module inventory

Line counts are approximate and given for orientation, not as a contract.

| Module | Lines | Responsibility | Key interfaces |
| --- | ---: | --- | --- |
| `__about__.py` | 50 | Platform identity (name, version, author, credits); single source of truth | `APP_NAME`, `VERSION`, `DESCRIPTION`, `BANNER` |
| `config.py` | 35 | Operational configuration: default model, endpoints, decoding, pricing, checkpoint cadence | `DEFAULT_MODEL`, `MAX_TOKENS`, `TEMPERATURE`, `CHECKPOINT_EVERY` |
| `app.py` | 44 | Thin entry point of the desktop app: application, fonts, theme and the main window; the screens live in `ui/` | `python app.py` |
| `ui/` | 13,603 (55 files) | Desktop interface: navigation rail with seven screens (Setup, Prompts, Run, Results, Studies, Export, About) under `ui/pages/`, shared widgets under `ui/widgets/`, data access under `ui/data/`, charts under `ui/charts/`, Word/PDF reports, its own settings store (`ui/settings.py`), and the run engine (the 1.0.0 `LogBridge`, `WorkItem`, `WorkResult`, `ApiWorker`) in `ui/run_engine.py`; fonts in `ui/fonts/` (SIL OFL 1.1, see `NOTICE`) | Qt widgets; worker threads; `QSettings` ("Emometria"/"Emometria 1.1") |
| `export_bundle.py` | 669 | Project bundle: raw answers, every table (Excel, CSV), every chart (PNG, SVG, PDF), a report (PDF, Word), the prompts as sent, a run record and SHA-256 checksums | `--scope study1/latest-run/study2/study2b/all`, `--out` |
| `run_experiment.py` | 597 | Study 1 command-line runner: prompt construction, provider dispatch (sampling through `study2_providers` since 1.1.0, with the 1.0.0 request body), checkpointing | `CULTURES`, `classify`, `read_json`; `--data-dir/--prompts-dir/--output-dir/--culture/--condition` |
| `analyse_results.py` | 454 | Summary statistics, per-culture breakdowns, condition comparisons | `--results-dir`, `--output` |
| `statistical_analysis.py` | 555 | Inferential statistics: omnibus, adjacent contrasts, ordered trend, effect sizes, bootstrap CIs | `--results-dir`, `--output`; `bootstrap_ci_diff` |
| `statistical_visualization.py` | 464 | Figures derived from the inferential statistics (forest plot, effect sizes, trend significance) | `--stats-report`, `--output-dir`, `--format` |
| `visualize_results.py` | 734 | Descriptive figures: grouped accuracy, marginal gains, trend, confusion matrices, error severity | `--results-dir`, `--output-dir`, `--format` |
| `compare_models.py` | 1,075 | Cross-model comparison: auto-discovers model directories, computes comparative stats and figures | `--results-dir`, `--output-dir`, `--report` |
| `build_dissertation_export.py` | 861 | Builds the consolidated Chapter 4 export (CSVs, figures, `analysis_summary.md`) | reads `./results/{model}/{culture}_condition{c}.json` |
| `build_severity_analysis.py` | 331 | Error-severity breakdown (MILD / MODERATE / SEVERE) for Chapter 4 | writes `error_severity*.csv`, `fig6` |
| `generate_dummy_results.py` | 162 | Synthetic results across the full matrix for testing the analysis path without API calls | writes `./dummy_results/` |
| `run_study2.py` | 1,108 | Study 2 and Study 2b runner: offline by default; live mode paid and guarded (confirmation flags, freeze check, budget ceiling, pause rules, manifest-verified resume); per-record provenance | `--study-id`, `--run-id`, `--model`, `--provider`, `--mode`, `--arm`, `--output-limit` |
| `study2_config.py` | 225 | Models, roles, decoding, prices and ceilings of Study 2; the Study 2b models and arms in their own table | `MODELS`, `STUDY2B_ENTRIES` |
| `study2_providers.py` | 244 | Request bodies, headers and calls for Anthropic and OpenRouter, with the retry policy | `build_request_body`, `request_headers`, `call` |
| `study2_guard.py` | 202 | Study 1 archive identity (`study1_manifest.json`) and the refusal to write into the archive folders | `verify`, `refuse_protected_output` |
| `study2b_guard.py` | 162 | Study 2b rules for the runner and the analysis (study ids, arms, output limits, freeze tags) | `model_config`, `decoding_for` |
| `prompt_audit.py`, `build_study2_prompts.py` | 649, 379 | Sentence-unit audit and partition of the cultural profiles; the builder of the Study 2 conditions with its post-build audit | `--sentences`, `--approve`; `--cue-dose` |
| `study2_analysis.py` | 969 | Study 2 analysis on the reference resampling method: primary family, secondary estimands, stability, interaction, drift, scenario table; Study 1 reproduction; synthetic validation | `analyse`, `reproduce-study1`, `validate-synthetic` |
| `study2_report.py`, `study2_figures.py`, `study2_sensitivity.py` | 214, 149, 161 | One report per comparison; black-and-white figures; minimum detectable effects from the Study 1 inputs | `--study-id`, `--tables` |
| `study2b_analyse.py`, `study2b_reasoning_contrast.py` | 56, 315 | Study 2b analysis: the unchanged Study 2 analysis per model and arm; the reasoning contrast | `--study-id S2B-2026`, `--runs-root`, `--out-dir` |
| `tools/` | 12 scripts and 3 folders | Reference resampling (`study1_reference.py`), run reports, result notes, packaging of the record packages and of `results.zip`, pilot tools, the independent checks, the Study 2b operations scripts, offscreen screenshots | see each script's docstring |

> **Note on `build_dissertation_export.py`.** This script reads `./results/{model}/{culture}_condition{c}.json` for the three original models. With the Study 1 archive (the release asset `results.zip`) unzipped into `results/`, it rebuilds the Chapter 4 export; the tables are byte-identical to the committed ones (`REPRODUCIBILITY.md`).

## Storage model

Results are stored as JSON, one file per cell:

```
results/<model_subdir>/<culture>_condition<N>.json      # N in 1..4
```

Each file is a list of 400 records. A record has the shape:

```json
{
  "index": 0,
  "question": "How would you feel if someone refused your gift before accepting it?",
  "gold_emotion": "neutral",
  "gold_sentiment": "neutral",
  "predicted_emotion": "sadness",
  "valid": true,
  "correct": false,
  "usage": { "input_tokens": 103, "output_tokens": 5,
             "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0 }
}
```

The `index` field is what lets the four conditions be paired for within-item statistical tests. Study 2 and Study 2b records are stored under `study2_runs/<study id>/<run id>/` with a run manifest, an event log and a progress table, and each record adds the redacted request body, the raw response text, the finish reason, provider identifiers, usage as returned, timestamps, latency, retries, decoding and the prompt, data and code hashes. Input data in `data/*.json` is a parallel list of `{ "text_eng", "emotion_eng", "sentiment_eng" }` items, 400 per culture.

## Validation layer and failure handling

- **Vocabulary validation.** A prediction is `valid` only if it falls inside the six-class gold vocabulary (joy, fear, sadness, anger, guilt, neutral). Out-of-vocabulary predictions are flagged `valid: false` and counted as incorrect; they are not silently dropped. In the released runs, out-of-vocabulary predictions were 0 for Claude Opus 4.6 and Gemini, and 29 of 9,600 (0.30%) for GPT-4o.
- **Decoding constraint.** `max_tokens = 16` and `temperature = 0` keep responses short and deterministic, which makes the single-label parse reliable and reduces variance unrelated to the manipulation.
- **Retries.** Provider calls retry on rate-limit and transient API errors before failing. (Retry counts were not persisted to disk; see the limitation below.)
- **Checkpointing on failure.** Because results are flushed every `CHECKPOINT_EVERY` items, a failure part-way through a cell leaves a recoverable partial file rather than losing the whole cell.
- **Cell completeness.** Each released result cell contains the full 400 items expected by the design; no items were dropped from the paired analyses.

## Configuration

Operational settings live in `config.py`. The domain constants that define the experiment (cultures, conditions, label vocabulary, expected counts) are deliberately kept inside the analysis modules rather than centralised, so the scientific-reproduction path is not disturbed for cosmetic gain.

| Setting | Value | Meaning |
| --- | --- | --- |
| `DEFAULT_MODEL` | `claude-opus-4-6` | Default model (Anthropic native SDK) |
| `OPENROUTER_CHAT_URL` | `https://openrouter.ai/api/v1/chat/completions` | OpenRouter chat endpoint |
| `OPENROUTER_MODELS_URL` | `https://openrouter.ai/api/v1/models` | OpenRouter model-list endpoint |
| `MAX_TOKENS` | `16` | Max output tokens per call (all providers) |
| `TEMPERATURE` | `0` | Decoding temperature (all providers) |
| `CHECKPOINT_EVERY` | `25` | Flush intermediate results every N items |
| `PRICE_INPUT_PER_M` | `5.0` | Anthropic input price (USD per 1M tokens) for cost summary |
| `PRICE_OUTPUT_PER_M` | `25.0` | Anthropic output price (USD per 1M tokens) |
| `PRICE_CACHE_WRITE_PER_M` | `6.25` | Anthropic cache-write price (USD per 1M tokens) |
| `PRICE_CACHE_READ_PER_M` | `0.50` | Anthropic cache-read price (USD per 1M tokens) |

## Known limitations

- **The Study 1 raw outputs are a release asset.** The raw per-item outputs of all three Study 1 models are in `results.zip` (not in git); Claude Opus 4.6 is also in `primary_run_data/claude-opus-4-6/`. The authoritative consolidated numbers are in `dissertation_ch4_export/`.
- **Per-call timing and retry metadata were not persisted in Study 1.** `run_metadata.csv` records `retries`, `mean_latency_ms`, and `platform_version` as `not_recorded`, and approximates `run_start`/`run_end` from file modification times. Study 2 and Study 2b persist them in every record.
- **Outputs may drift over time.** Provider models change; exact reproduction depends on the availability of identical model snapshots.
