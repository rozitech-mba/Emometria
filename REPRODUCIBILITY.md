# Reproducibility

This document is deliberately honest about what can and cannot be reproduced from this repository. Emometria is a faithful research record, and full reproducibility is **not** claimed. Read this before attempting to regenerate any results.

## What CAN be reproduced

- **The analyses and figures from the included data.** The consolidated tables, statistics, and figures in `dissertation_ch4_export/` are present and can be inspected directly. The Claude Opus 4.6 analyses can be regenerated from the included raw per-item data (see next point).
- **The Claude Opus 4.6 reproduction.** `primary_run_data/claude-opus-4-6/` contains the full raw per-item classifications for the original Claude Opus 4.6 run (6 cultures × 4 conditions = 24 files, 400 items each). The analysis and visualisation scripts can be pointed at this directory to recompute that model's descriptive and inferential statistics and figures.
- **A fresh smoke-test classification.** With a valid API key, you can send one or a few items to a model to confirm the pipeline works end-to-end (see Quick start below). This exercises the live classification path without incurring the full cost.

## What CANNOT be fully reproduced

- **The original GPT-4o and Gemini 3 Flash Preview raw per-item runs are not included.** Their raw per-item output directories are not in this release. Only their **derived** figures and statistical reports survive, under `primary_run_data/dissertation_results/google--gemini-3-flash-preview/` and `primary_run_data/dissertation_results/openai--gpt-4o/`. You cannot recompute those two models' numbers from raw data in this repository, because the raw data is absent.
- **The authoritative consolidated numbers are in `dissertation_ch4_export/`.** Because two of the three models' raw inputs are missing, `build_dissertation_export.py` cannot be re-run end-to-end against all three models. Treat `dissertation_ch4_export/` as the authoritative source for the reported numbers, rather than attempting to regenerate it.
- **Exact live re-runs may differ.** Re-running any model today may not reproduce the original predictions exactly, because providers update their models over time (see the note on drift at the end).

## Required environment variables / API keys

Any live classification requires the relevant credential (see [.env.example](.env.example)):

```
ANTHROPIC_API_KEY=your_anthropic_api_key_here     # Claude Opus 4.6 (native Anthropic SDK)
OPENROUTER_API_KEY=your_openrouter_api_key_here   # GPT-4o and Gemini 3 Flash Preview (via OpenRouter)
```

A single OpenRouter key covers both GPT-4o and Gemini. See [SECURITY.md](SECURITY.md) for key-handling practice.

## Estimated cost and runtime

> **The full experiment costs roughly USD 47 in API fees.** It makes 28,800 model calls (4 conditions × 6 cultures × 3 models × 400 items). Do not run it casually.

As an indication of runtime, the original per-model runs (9,600 calls each) completed in roughly 25 minutes to 3.5 hours depending on the model and provider rate limits (from the recorded run windows in `dissertation_ch4_export/run_metadata.csv`). A single smoke-test classification costs a negligible fraction of a US cent and completes in seconds.

## Expected workflow

A full run follows this order. The desktop GUI ([app.py](app.py)) is the **authoritative** path; the CLI ([run_experiment.py](run_experiment.py)) is an **equivalent alternative** that shares the same core logic and produces identically index-ordered output.

1. **Prepare the dataset.** The benchmark items are already in `data/` (400 per culture).
2. **Configure the model and provider.** Select the provider, model, and API key (in the GUI, or via CLI flags / environment variables).
3. **Run classifications.** Execute each culture × condition cell. Predictions are written per cell as `<culture>_condition<N>.json`.
4. **Validation and checkpointing.** Each prediction is validated against the six-class vocabulary; intermediate results are flushed every 25 items so an interrupted run can resume.
5. **Run analysis scripts.** Point `analyse_results.py`, `statistical_analysis.py`, and `compare_models.py` at the results directory.
6. **Generate figures and tables.** Use `visualize_results.py` and `statistical_visualization.py` for figures, and `build_dissertation_export.py` / `build_severity_analysis.py` for the consolidated export (subject to the missing-raw-data caveat above).

### Smoke test (recommended before anything larger)

```bash
python run_experiment.py \
  --data-dir ./data \
  --prompts-dir ./prompts \
  --output-dir ./smoke_test \
  --culture german \
  --condition 3 \
  --max-items 1
```

Use `--dry-run` to exercise the pipeline with no API call at all.

## Inspecting included artefacts without rerunning costly model calls

You do not need an API key, and you do not need to spend anything, to inspect the results:

- Read `dissertation_ch4_export/analysis_summary.md` for the factual summary.
- Open the CSVs in `dissertation_ch4_export/` (`accuracy_by_culture.csv`, `effect_sizes.csv`, `statistical_tests.csv`, `error_severity.csv`, and others).
- View the figures in `dissertation_ch4_export/figures/` and `primary_run_data/dissertation_results/*/`.
- Read the per-model statistical reports (`statistical_report.txt`, `stats_report.json`) under `primary_run_data/dissertation_results/`.
- To regenerate Claude Opus 4.6 figures from raw data, point the analysis scripts at `primary_run_data/claude-opus-4-6/`.

To test the analysis scripts end-to-end without any real data, generate synthetic results:

```bash
python generate_dummy_results.py
```

## Distinguishing primary run data from appendix/probe data

Keep these three sources distinct:

| Source | What it is | Status |
| --- | --- | --- |
| `dissertation_ch4_export/` | Authoritative consolidated numbers, tables, figures | The reported results |
| `primary_run_data/` | Primary run detail: Claude raw per-item data + derived figures/stats for all three original models | Supporting records of the primary experiment |
| `appendix_d_probe/` | Exploratory probe on next-generation models (Appendix D) | **Non-inferential, exploratory; NOT the primary experiment** |

The `appendix_d_probe/` directory uses different, newer models (e.g. claude-opus-4.7, gpt-5.4, gemini-3.1-flash-lite) and is reported in Appendix D of the dissertation as an exploratory probe. Do not mix it with the primary results.

## Note on model drift

Model outputs may drift over time as providers update their models. Unless exact model snapshots are available from the provider, a live re-run may not reproduce the original per-item predictions. The included raw data and consolidated exports are the fixed record of what the studied model versions produced at the time of the experiment.

## Study 1: offline reproduction of every table (Emometria 1.1.0-dev)

When the manuscript's 72 result files are present under `results/` (three folders, 24 files each; identity in `study1_manifest.json`), every Study 1 table can be rebuilt without an API call. The export scripts write into `dissertation_ch4_export/` relative to the working directory, so run them from an empty folder that links to `results/`, and compare with the committed tables:

```bash
python study2_guard.py verify                      # the 72 files match the manifest
mkdir -p /tmp/emometria_repro && cd /tmp/emometria_repro
ln -s <repository>/results results
PYTHONPATH=<repository> python <repository>/build_dissertation_export.py
PYTHONPATH=<repository> python <repository>/build_severity_analysis.py
diff -r <repository>/dissertation_ch4_export ./dissertation_ch4_export
```

Checked on 28 November 2026: `accuracy_matrix.csv`, `accuracy_aggregate.csv`, `accuracy_by_culture.csv`, `statistical_tests.csv`, `effect_sizes.csv`, `error_severity.csv`, `error_severity_aggregate.csv`, `analysis_summary.md` and `figure_captions.txt` are byte-identical. `run_metadata.csv` differs only in the sub-second part of the run start and end times, which the script reads from file modification times (the archive of `results/` keeps whole seconds).

The manuscript's interval estimates use the reference method in `tools/study1_reference.py` (the original `audit_recovered.py` is not in the repository); `python study2_analysis.py reproduce-study1` writes the comparison with the published numbers to `analysis_study2/STUDY1_REPRODUCTION.md`.

## Study 2 reproducibility

- Identity: `study1_manifest.json` (Study 1 archive), `prompts/study2/PROMPT_MANIFEST.json` (built prompts), `docs/STUDY2_FREEZE.md` (models, decoding, code tag, all hashes; written at the freeze).
- Modes: offline (no network, dry-run records only) and live (paid; explicit confirmation). Reproducing a Study 2 table never calls an API: `python study2_analysis.py analyse --study-id S2-2026` reads the stored records.
- Requests: the exact JSON body of every call is stored (redacted) with its sha256; the parser is the Study 1 normalisation, recorded as `parser_version`.
- Commands: [docs/STUDY2_RUNBOOK.md](docs/STUDY2_RUNBOOK.md).
