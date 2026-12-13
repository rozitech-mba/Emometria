# Reproducibility

What can be reproduced from Emometria 1.1.0, with which files, and with which exact commands. Every table of Study 1, Study 2 and Study 2b can be rebuilt from the stored records without any API call. A live re-run of a model is a different matter: providers update their models, so new calls may not return the stored predictions (see "Model drift" at the end).

The raw records are not in git. They are assets of the release v1.1.0 (https://github.com/rozitech-mba/Emometria/releases/tag/v1.1.0): `results.zip` (Study 1), `emometria_S2-2026_independent_check_public.zip` (Study 2) and `emometria_S2B-2026_independent_check.zip` (Study 2b). Their sha256 values are below and in `release_artifacts/RELEASE_NOTES_v1.1.0.md`.

## One command for Study 2 and Study 2b

At the repository root, take the records from the two record packages (`unzip emometria_S2-2026_independent_check_public.zip 'study2_runs/*'`, which leaves the tracked tables untouched; `unzip emometria_S2B-2026_independent_check.zip`, which creates its own folder), put the Study 1 archive in `results/` (below), then:

```bash
python -m pytest tests/test_release_reproduction.py
```

It recomputes every registered table of S2-2026 and of S2B-2026 (including the reasoning contrast) from the records with the code of this checkout and compares each byte for byte with `analysis_study2/`. The only difference it allows is the group heading of `SCENARIO_TABLE.md`, which since this release names the run (`## <model> (<role>, run <run id>)`). It takes three to seven minutes, depending on the computer, and is skipped, with a message saying what to unzip, where the records are absent.

## Study 1 (the MBA dissertation; Emometria 1.0.0)

### The archive

The 72 result files of Study 1 (three models, Claude Opus 4.6, GPT-4o and Gemini 3 Flash Preview; six cultures; four conditions; 400 items each) are the release asset `results.zip` (992,392 bytes, sha256 `cafe33a88c5d6c467c12985ee2419a720624926bef452e22b220e3e4ddea987f`; the 72 files and nothing else, written deterministically by `tools/build_results_zip.py`). Unzip it at the repository root so that they are in `results/` and check them:

```bash
python study2_guard.py verify      # every hash matches study1_manifest.json (72 result files, 12 prompts, 6 data files, protocol)
```

The Claude Opus 4.6 raw outputs are also in git, in `primary_run_data/claude-opus-4-6/` (24 files), as in version 1.0.0; the derived figures and statistical reports of all three models are in `primary_run_data/dissertation_results/`.

### Rebuilding every table

The export scripts write into `dissertation_ch4_export/` relative to the working directory, so run them from an empty folder that links to `results/`, and compare with the committed tables:

```bash
( mkdir -p /tmp/emometria_repro && cd /tmp/emometria_repro     # a subshell: the cd ends with it
  ln -s <repository>/results results
  PYTHONPATH=<repository> python <repository>/build_dissertation_export.py
  PYTHONPATH=<repository> python <repository>/build_severity_analysis.py
  diff -r -x run_metadata.csv <repository>/dissertation_ch4_export ./dissertation_ch4_export )
```

Checked on 28 and 30 November 2026 and again for this release: `accuracy_matrix.csv`, `accuracy_aggregate.csv`, `accuracy_by_culture.csv`, `statistical_tests.csv`, `effect_sizes.csv`, `error_severity.csv`, `error_severity_aggregate.csv`, `analysis_summary.md` and `figure_captions.txt` are byte-identical. `run_metadata.csv` is compared separately: the script reads the run start and end times from file modification times. With the files of the original checkout it differs only in the sub-second part (the archive keeps whole seconds); with `results.zip`, whose 72 files all carry one fixed timestamp so that the zip rebuilds byte for byte, the rebuilt windows have zero length. The original run times are those of the tracked `dissertation_ch4_export/run_metadata.csv` (three windows on 22 May). The six PNG figures under `figures/` re-render with the same values, labels and intervals but are not byte-identical (text and axes shift by a few pixels; two figures differ by up to 16 pixels in size), which comes from the plotting library version (matplotlib 3.11.2 in `requirements.lock`), not from the data.

### The published interval estimates

The script that produced the dissertation's intervals (`audit_recovered.py`) was not preserved. `tools/study1_reference.py` implements the method as the dissertation describes it (cluster bootstrap with 10,000 resamples and cluster-swap permutation with 19,999 assignments, seed 42):

```bash
python study2_analysis.py reproduce-study1 --check   # equals analysis_study2/STUDY1_REPRODUCTION.json exactly
```

It reproduces every published point estimate and count exactly and the interval bounds to within 0.11 percentage points; the pooled permutation p is 0.00505 against the published 0.0040 (`analysis_study2/STUDY1_REPRODUCTION.md`).

### Inspecting without the archive

`dissertation_ch4_export/` holds the consolidated numbers, tables and figures of Chapter 4 (`analysis_summary.md`, the CSV files, `figures/`); `primary_run_data/dissertation_results/` the per-model statistical reports (`statistical_report.txt`, `stats_report.json`) and figures. `python generate_dummy_results.py` writes synthetic Study 1 results for testing the analysis scripts without any real data. Keep three sources apart: `dissertation_ch4_export/` (the reported results), `primary_run_data/` (supporting records of Study 1) and `appendix_d_probe/` (an exploratory, non-inferential probe of newer models reported in Appendix D of the dissertation; not part of Study 1's inference).

### A new Study 1 run

The Study 1 records were produced with the desktop application of version 1.0.0. In 1.1.0 the desktop application (`python app.py`) and the command-line runner (`run_experiment.py`) send the same request as 1.0.0 (byte-identical request bodies, `tests/test_ui_request_body.py`). Keys go in `.env` (see `.env.example`): `ANTHROPIC_API_KEY` for Claude through the Anthropic SDK, `OPENROUTER_API_KEY` for GPT-4o and Gemini through OpenRouter; see `SECURITY.md`. The full Study 1 makes 28,800 calls and cost roughly 47 USD; the original per-model runs (9,600 calls each) took about 25 minutes to 3.5 hours (`dissertation_ch4_export/run_metadata.csv`); both as recorded for version 1.0.0. A smoke test first:

```bash
python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs/practice \
  --culture german --condition 3 --max-items 1 --dry-run     # free: nothing is sent
python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs \
  --culture german --condition 3 --max-items 1               # one paid call, in another folder
```

The request body is that of 1.0.0. The HTTP request around it carries an API-version header for the Anthropic models of Study 1 and Study 2: `2023-06-01` for `claude-sonnet-4-6` (its Study 2 configuration) and for the Study 1 default `claude-opus-4-6` (`study2_config.STUDY1_ANTHROPIC_VERSIONS`), because the pinned SDK's default API version rejects the `temperature` field that the Study 1 body carries (`study2_providers.request_headers`). The default model was checked with one live call through the Study 1 runner on 13 December 2026, approved by the PI: one scenario (Germany, condition 1, item 0), body `max_tokens` 16 and `temperature` 0, header `anthropic-version: 2023-06-01`; HTTP 200, stop reason `end_turn`, answer `sadness` (a valid label), 103 input and 5 output tokens, no cache tokens, 0.00064 USD at 5 and 25 USD per million tokens (docs/ui/UI_MERGE_NOTES.md, section 6, item 2).

## Study 2

### Registration

Preregistered on OSF before the first research call: https://osf.io/hetk3, DOI [10.17605/OSF.IO/HETK3](https://doi.org/10.17605/OSF.IO/HETK3), 28 November 2026, CC BY 4.0. The registered text is `docs/STUDY2_PREREGISTRATION.md` as it stood at commit `299a45f` (sha256 `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7`; Section 11 of that file records the registration). Deviations after the freeze: `docs/DEVIATIONS.md`.

### Identity

| what | file | sha256 |
|---|---|---|
| protocol, version 1.2 | `docs/STUDY2_PROTOCOL.md` | `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df` |
| Study 1 archive (72 result files, 12 prompts, 6 data files, protocol) | `study1_manifest.json` | `35ed66362a54278036060e52f984a02942d0fd8eebe60dd12ff38e1065eb3af5` |
| approved partition | `prompts/study2/decisions.yaml` | `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8` |
| built prompts (38 files, each with its own sha256) | `prompts/study2/PROMPT_MANIFEST.json` | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |
| reference resampling method | `tools/study1_reference.py` | `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308` |
| prompts and partition archive attached to the registration | `docs/osf_packet/study2_prompts_and_partition.zip` (not in git) | `6ff201d8c8bf76a7867bdac53c905d97c72b27af34cc0ebed41a3cb3fa85009e` |
| Study 2 record package, private record of identity (kept by the PI) | `emometria_S2-2026_independent_check.zip` | `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e` |
| Study 2 record package, public copy (release asset; home-folder prefix as `~` in run manifests and event logs only; both SHA256 lists inside) | `emometria_S2-2026_independent_check_public.zip` | `535b1b77297a0fc37c0a117087a727f1257b1caddb4004f77f61b13de53e3904` |

Every Study 2 record carries the sha256 of its system prompt, user message and request body and the code revision; the sha256 of each data file is in the run manifest, not in the records: `run_manifest.json` of the record's run (`study2_runs/<study id>/<run id>/`), under `data_files` → `<context>` → `sha256`, where `<context>` is the record's `culture_key`; `tools/study2_run_report.py` checks every record against `PROMPT_MANIFEST.json` and the frozen decoding (0 problems for S2-2026).

### Code tags

| tag | commit | what |
|---|---|---|
| `v1.1.0-rc1` | `b99cc7e` | Study 2 freeze |
| `v1.1.0-rc2` | `b091023` | pilot cost rule (deviation) |
| `v1.1.0-rc3` | `6aa6490` | pilot rules applied (Neon reasoning; two models dropped) |
| `v1.1.0-rc4` | `8e98aa2` | pilot summary tool |
| `v1.1.0-rc5` | `cf77fbc` | Neon output limit 2048; the code of every Study 2 research call (registered) |
| `v1.1.0-s2` | `2492a34` | Study 2 complete: data collection and registered analysis |

Between `v1.1.0-rc5` and the end of the Study 2 data collection only documentation changed (the runner refuses to start otherwise). Every code file changed since `v1.1.0-rc5`, with its reason and its effect on any result, is listed in `docs/RELEASE_1.1.0_CODE_CHANGES.md`; a test fails on any change the list does not name.

### Exact commands (offline)

```bash
python study2_analysis.py validate-synthetic                   # 20 of 20 synthetic checks
python study2_sensitivity.py                                   # analysis_study2/SENSITIVITY.md

# Study 2: at the repository root first: unzip emometria_S2-2026_independent_check_public.zip 'study2_runs/*'
python tools/study2_run_report.py --study-id S2-2026 --report /tmp/RUN_REPORT.md --invalid-table /tmp/INVALID.md
python study2_analysis.py analyse --study-id S2-2026 --out-dir /tmp/s2check
diff analysis_study2/S2-2026/summary.md /tmp/s2check/summary.md
python study2_report.py --study-id S2-2026
python study2_figures.py --tables analysis_study2/S2-2026
python tools/study2_result_notes.py --study-id S2-2026
```

Every command is also in `docs/STUDY2_RUNBOOK.md`.

### Requests

The exact JSON body of every call is stored (redacted; no headers) with its sha256; the parser is the Study 1 normalisation, recorded as `parser_version`. The continuity model's s2h cells repeat the Study 1 C3 prompt on the Study 1 model and decoding; the comparison with the archived Study 1 records is in `analysis_study2/S2-2026/DEVIATIONS_AND_VALIDITY.md` Section 3.

## Study 2b

### Registration

Preregistered on OSF before the first research call: https://osf.io/nxra9, DOI [10.17605/OSF.IO/NXRA9](https://doi.org/10.17605/OSF.IO/NXRA9), 29 November 2026, 10:25 UTC, CC BY 4.0. The registered text is `docs/STUDY2B_PREREGISTRATION.md` (Section 11 records the registration and the attached files). Deviations D1 to D6: `docs/STUDY2B_DEVIATIONS.md`. Run report: `docs/STUDY2B_RUN_REPORT.md` (a byte-for-byte copy of `RUN_REPORT.md` of the record package). Invalid replies per run, context and condition: `docs/STUDY2B_INVALID_REPLIES.md`.

### Identity

| what | file | sha256 |
|---|---|---|
| protocol, version 1.3 (registered) | `docs/STUDY2B_PROTOCOL.md` | `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083` |
| built prompts (byte-identical to Study 2) | `prompts/study2/PROMPT_MANIFEST.json` | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |
| reference resampling method (as in Study 2) | `tools/study1_reference.py` | `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308` |
| frozen settings and output limits | `docs/STUDY2B_FREEZE.md` | `db0e76e785505332d0d9d4bc42a35213786015ea0cc03540a0f6515a1f78e793` |
| Study 2b record package (release asset; records, run report, deviations, analysis; home-folder path already written as `~`) | `emometria_S2B-2026_independent_check.zip` | `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9` |
| scripts and tables of the Study 2b independent check (release asset) | `STUDY2B_independent_check_scripts.zip` | `11e3f83ffdb1ac1fed14d432787162151b2c14c3dada8353076b9eb6e87c3029` |

The sha256 of both Study 2b zips are also recorded in `release_artifacts/*.sha256`. The record package holds the six runs under `records/S2B-2026/` with a `SHA256SUMS.txt` (380 entries).

### Code tags

| tag | commit | what |
|---|---|---|
| `v1.1.0-s2b1` | `faa249c` | Study 2b freeze, protocol 1.0 (pilot of the smallest reasoning level) |
| `v1.1.0-s2b2` | `9a9638a` | Study 2b freeze, protocol 1.1 (two reasoning arms; the pilot that stands) |
| `v1.1.0-s2b3` | `a3b5b5f` | Study 2b freeze, protocol 1.2 (reasoning uptake rule); the code of every Study 2b research call |
| `v1.1.0-s2b` | `7cfaea3` | Study 2b state after Checkpoint B2 (analysis complete) |

The request of every Study 2b model and arm is byte-identical to `v1.1.0-s2b2` (`tests/test_study2b_request_body.py`); `study2_providers.py` is byte-identical to that tag, and `study2_config.py` is the file of that tag followed by one appended table, the Study 1 API version of W1_007 (`tests/test_study2b.py`).

### Exact commands (offline)

```bash
# unzip emometria_S2B-2026_independent_check.zip at the repository root first
python tools/study2_run_report.py --study-id S2B-2026 --runs-root emometria_S2B-2026_independent_check/records --invalid-table /tmp/S2B_INVALID.md
diff docs/STUDY2B_INVALID_REPLIES.md /tmp/S2B_INVALID.md
python study2b_analyse.py --study-id S2B-2026 --runs-root emometria_S2B-2026_independent_check/records --out-dir /tmp/s2bcheck
python study2b_reasoning_contrast.py --study-id S2B-2026 --runs-root emometria_S2B-2026_independent_check/records --out-dir /tmp/s2bcheck
diff analysis_study2/S2B-2026/summary.md /tmp/s2bcheck/summary.md
diff analysis_study2/S2B-2026/REASONING_CONTRAST.md /tmp/s2bcheck/REASONING_CONTRAST.md
```

## Modes and the freeze rule

`run_study2.py` runs offline by default: no provider client, no network, dry-run records only under `study2_runs/_dryrun/`. Live mode is paid and needs explicit confirmation flags, a budget ceiling and the study's freeze: the code tag of its freeze file must be in the history, with no code, prompt, data or requirements file changed since. On the release code a live run of each closed study id (S2-PILOT, S2-2026, S2B-PILOT, S2B-2026) is refused (`tests/test_release_freeze.py`). Reproducing a table never calls an API.

## Tests

```bash
python -m pytest tests -q          # network blocked inside every test; the interface tests need QT_QPA_PLATFORM=offscreen
```

## Model drift

Model outputs may drift as providers update their models. Unless exact model snapshots are available from the provider, a live re-run may not reproduce the original per-item predictions. The stored records and the committed tables are the fixed record of what the models returned at the time of each study.
