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

Checked on 28 November 2026: `accuracy_matrix.csv`, `accuracy_aggregate.csv`, `accuracy_by_culture.csv`, `statistical_tests.csv`, `effect_sizes.csv`, `error_severity.csv`, `error_severity_aggregate.csv`, `analysis_summary.md` and `figure_captions.txt` are byte-identical. `run_metadata.csv` differs only in the sub-second part of the run start and end times, which the script reads from file modification times (the archive of `results/` keeps whole seconds). Checked again on 30 November 2026 with the same result. The six PNG figures under `figures/` re-render with the same values, labels and intervals but are not byte-identical (text and axes shift by a few pixels; two figures differ by up to 16 pixels in size), which comes from the plotting library version (matplotlib 3.11.2 in `requirements.lock`), not from the data.

The manuscript's interval estimates use the reference method in `tools/study1_reference.py` (the original `audit_recovered.py` is not in the repository); `python study2_analysis.py reproduce-study1` writes the comparison with the published numbers to `analysis_study2/STUDY1_REPRODUCTION.md`.

## Study 2 reproducibility (Emometria 1.1.0)

### Registration

Study 2 was preregistered on OSF before the first research call: [https://osf.io/hetk3](https://osf.io/hetk3), DOI [10.17605/OSF.IO/HETK3](https://doi.org/10.17605/OSF.IO/HETK3), 28 November 2026, CC-By 4.0. The registered text is `docs/STUDY2_PREREGISTRATION.md` as it stood at commit `299a45f` (sha256 `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7`; Section 11 of that file records the registration). Deviations after the freeze: `docs/DEVIATIONS.md`.

### Identity

| what | file | sha256 |
|---|---|---|
| protocol, version 1.2 | `docs/STUDY2_PROTOCOL.md` | `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df` |
| Study 1 archive (72 result files, 12 prompts, 6 data files, protocol) | `study1_manifest.json` | `35ed66362a54278036060e52f984a02942d0fd8eebe60dd12ff38e1065eb3af5` |
| approved partition | `prompts/study2/decisions.yaml` | `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8` |
| built prompts (38 files, each with its own sha256) | `prompts/study2/PROMPT_MANIFEST.json` | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |
| reference resampling method | `tools/study1_reference.py` | `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308` |
| prompts and partition archive attached to the registration | `docs/osf_packet/study2_prompts_and_partition.zip` (not in git) | `6ff201d8c8bf76a7867bdac53c905d97c72b27af34cc0ebed41a3cb3fa85009e` |
| Study 2 records and analysis (independent-check package) | `emometria_S2-2026_independent_check.zip` (release asset) | `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e` |

Every Study 2 record carries the sha256 of its system prompt, user message, request body and data file and the code revision; `tools/study2_run_report.py` checks every record against `PROMPT_MANIFEST.json` and the frozen decoding (0 problems for S2-2026).

### Code tags

| tag | commit | what |
|---|---|---|
| `v1.1.0-rc1` | `b99cc7e` | Study 2 freeze |
| `v1.1.0-rc2` | `b091023` | pilot cost rule (deviation) |
| `v1.1.0-rc3` | `6aa6490` | pilot rules applied (Neon reasoning; two models dropped) |
| `v1.1.0-rc4` | `8e98aa2` | pilot summary tool |
| `v1.1.0-rc5` | `cf77fbc` | Neon output limit 2048; the code of every research call (registered) |
| `v1.1.0-s2` | `2492a34` | Study 2 complete: data collection and registered analysis (after the merge of `study2` into `main`); the public release `v1.1.0` will also carry the interface update and Study 2b |

Between `v1.1.0-rc5` and the end of data collection only documentation changed (the runner refuses to start otherwise). After data collection: the analysis outputs, three offline tools (`tools/study2_run_report.py`, `tools/study2_result_notes.py`, `tools/build_independent_check.py`) and a legend fix in `study2_figures.py`; `study2_analysis.py`, `study2_report.py` and `tools/study1_reference.py` are as tagged in `v1.1.0-rc5`.

### Modes

Offline (default): no provider client, no network, dry-run records only under `study2_runs/_dryrun/`. Live: paid, with explicit confirmation flags, the freeze check and a budget ceiling. Reproducing a Study 2 table never calls an API.

### Exact commands (offline)

```bash
python study2_guard.py verify                                  # Study 1 archive identity
python study2_analysis.py reproduce-study1 --check             # equals analysis_study2/STUDY1_REPRODUCTION.json exactly
python study2_analysis.py validate-synthetic                   # 20 of 20 synthetic checks
python study2_sensitivity.py                                   # analysis_study2/SENSITIVITY.md

# Study 2: unzip emometria_S2-2026_independent_check.zip at the repository root first
python tools/study2_run_report.py --study-id S2-2026 --report /tmp/RUN_REPORT.md --invalid-table /tmp/INVALID.md
python study2_analysis.py analyse --study-id S2-2026 --out-dir /tmp/s2check
diff analysis_study2/S2-2026/summary.md /tmp/s2check/summary.md
python study2_report.py --study-id S2-2026
python study2_figures.py --tables analysis_study2/S2-2026
python tools/study2_result_notes.py --study-id S2-2026
python -m pytest tests -q                                      # network blocked inside every test
```

Checked on 30 November 2026: a second run of `analyse` gave byte-identical `results.json`, CSV tables, `summary.md` and `SCENARIO_TABLE.md`. Every command is also in `docs/STUDY2_RUNBOOK.md`.

### Requests

The exact JSON body of every call is stored (redacted; no headers) with its sha256; the parser is the Study 1 normalisation, recorded as `parser_version`. Model drift: the continuity model's s2h cells repeat the Study 1 C3 prompt on the Study 1 model and decoding; the comparison is in `analysis_study2/S2-2026/DEVIATIONS_AND_VALIDITY.md` Section 3.
