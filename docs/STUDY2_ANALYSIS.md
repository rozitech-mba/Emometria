# Study 2 analysis

How Study 2 predictions are analysed (protocol version 1.2, Sections 4.1 to 4.5, with the PI's rulings at Checkpoint 1). Everything here runs offline; no command makes an API call.

## Modules

| module | role |
|---|---|
| `tools/study1_reference.py` | the resampling implementation of protocol 1.2 Section 4.3 (decision 14): cluster = exact question string after trimming outer whitespace; percentile cluster bootstrap, 10,000 resamples; cluster-swap permutation, 19,999 assignments, plus-one correction; seed 42 |
| `study2_analysis.py` | loading with refusals, metrics, estimators, roles, Study 1 reproduction and its exact check, synthetic validation, CSV tables, `summary.md`, `SCENARIO_TABLE.md` |
| `study2_report.py` | one markdown evaluation report per comparison, model and context |
| `study2_sensitivity.py` | the sensitivity table before the run (`analysis_study2/SENSITIVITY.md`) |
| `study2_figures.py` | black-and-white figures with hatching, from the CSV tables |

The script that produced the manuscript's intervals (`audit_recovered.py`) was not preserved. `tools/study1_reference.py` follows the method as the manuscript describes it; on the Study 1 archive it reproduces every published point estimate and count exactly, the interval bounds to within 0.11 percentage points and the pooled permutation p-value as 0.00505 against 0.0040 (`analysis_study2/STUDY1_REPRODUCTION.md`). The PI accepted it at Checkpoint 1. Every later re-run must give exactly the recorded values: `python study2_analysis.py reproduce-study1 --check` compares a re-run with `analysis_study2/STUDY1_REPRODUCTION.json` and exits 1 on any difference, which is a stop.

## Unit and handling

- Cluster: the exact question string after trimming. All conditions, models, contexts and replicates of a cluster stay together in every resample and every permutation.
- Expected items: the archived data rows of the cell's context (400 per context), read from `data/` and checked against the data hash in the run manifest. Every record must carry the archived row's trimmed question and gold label at its index; a conflict, or an index outside the archive, is refused.
- Missing: no record, or a transport failure, counted against the expected items. Cell accuracy uses the recorded responses and is shown with the missing count; the accuracy with missing counted as incorrect appears only as the sensitivity line.
- Invalid outputs count as incorrect and as false negatives of the gold class in recall, balanced accuracy and macro-F1; they never count as a prediction of a label.
- Primary estimates use pairwise-complete items (a recorded response in every condition of the contrast; all four conditions for the interaction). A sensitivity line counts missing as incorrect.
- A cell with more than 4 missing items is refused by the analysis until its run manifest records the resume pass (the end-of-cell pass of a complete live cell, written by the runner as `resume_pass`).
- The loaders refuse any file with `dry_run: true`, `synthetic: true`, study id `S2-PILOT`, or a path under `study2_runs/_dryrun/`, for Study 2 records and for the Study 1 archive side alike.
- An empty contrast (no item with a recorded response in both conditions) is reported as empty, with a note.

## Metrics

- Accuracy.
- Balanced accuracy: the sum of the six per-label recalls divided by six, in every sample and every bootstrap draw. A label with no gold item in the evaluated sample contributes recall 0.
- Macro-F1: the sum of the six per-label F1 values divided by six; a label with no gold item contributes F1 0.
- Majority-label measure: the share of neutral predictions, in every context and every subset (neutral is the majority gold label in all six contexts).
- Precision and recall per label; the confusion table (six gold labels against six labels, invalid and missing); transitions between two conditions (gained, lost, wrong to other wrong; per label: predictions into the label and whether they are correct, predictions out of the label and whether they were correct).

Every interval of balanced accuracy and macro-F1 is reported with the number of bootstrap draws in which at least one label had no gold support (`draws_with_label_without_gold_support`), and every contrast lists the labels without gold support in its full sample.

Gold support per label and context (archived rows):

| context | anger | fear | sadness | joy | guilt | neutral | rows |
|---|---|---|---|---|---|---|---|
| english | 53 | 10 | 45 | 71 | 19 | 202 | 400 |
| german | 18 | 4 | 9 | 17 | 5 | 347 | 400 |
| arabic | 89 | 14 | 24 | 25 | 16 | 232 | 400 |
| amharic | 118 | 18 | 32 | 30 | 34 | 168 | 400 |
| hindi | 57 | 40 | 68 | 68 | 63 | 104 | 400 |
| spanish | 86 | 30 | 42 | 30 | 34 | 178 | 400 |

Germany has 4 fear and 5 guilt items, so cluster-bootstrap draws without a fear or guilt item occur; they count recall 0 and F1 0 for that label in that draw and are counted in the reports.

## Roles and estimands

Each model carries its role (confirmatory, generalisation, continuity) in `study2_config.py`, in its run manifest and in every table.

| family | models and contexts | contrasts | output |
|---|---|---|---|
| primary | confirmatory models, five cue contexts, replicate 1, accuracy, two-sided | s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m | estimate, 95% interval, family-adjusted interval (alpha 0.05 / 4), cluster-swap p, Bonferroni p (x 4); a sensitivity row (missing as incorrect) without family interval or p |
| USA content check (secondary) | every model, USA | s2x - s2b and the anchors s2x - s2a, s2b - s2a | intervals, no p-value |
| secondary | every model and context | interaction (s2xl - s2l) - (s2x - s2b) with neutral share and the transitions of both component changes; anchors; s2m - s2b; wrapper rebuild s2h - s2xl | intervals for accuracy, balanced accuracy, macro-F1, neutral share |
| generalisation and continuity models | their own tables | the four primary contrasts and every secondary estimand | intervals only, never merged with the primary family; for generalisation models the replicate agreement table comes first |
| stability | factorial cells with replicate 2 | item agreement and accuracy spread | estimates with cluster-bootstrap intervals |
| drift (descriptive) | s2h against the archived Study 1 C3 records for the same model string | accuracy difference, item disagreement | for the continuity model this is the direct drift comparison |
| cue dose | per context | cue units per class, cues slot length | shown next to every contrast that involves s2l or s2xl (from `prompts/study2/CUE_DOSE.md`) |
| pooled (exploratory) | cue contexts | primary and secondary contrasts | estimate and interval |

`SCENARIO_TABLE.md` gives, per model and grouped by role, the criteria of each competing scenario of protocol Section 4.6 with the observed numbers and whether each criterion holds, without a verdict sentence. A non-significant contrast is never reported as evidence of no effect.

## Commands

```bash
.venv/bin/python study2_analysis.py reproduce-study1 --check
.venv/bin/python study2_analysis.py validate-synthetic
.venv/bin/python study2_sensitivity.py
.venv/bin/python study2_analysis.py analyse --study-id S2-2026
.venv/bin/python study2_report.py --study-id S2-2026
.venv/bin/python study2_figures.py --tables analysis_study2/S2-2026
.venv/bin/python tools/study2_run_report.py --study-id S2-2026 \
    --report study2_runs/S2-2026/RUN_REPORT.md --invalid-table docs/STUDY2_INVALID_REPLIES.md   # counts, cost, invalid replies
.venv/bin/python tools/study2_result_notes.py --study-id S2-2026   # deviations and validity next to the results; drift
.venv/bin/python tools/build_independent_check.py --study-id S2-2026   # redaction test + release_artifacts/ zip
.venv/bin/python tools/study2_valid_pairs.py --study-id S2-2026   # EXPLORATORY, NOT REGISTERED: contrasts on valid pairs
```

`validate-synthetic` runs at the registered 10,000 and 19,999 and writes `analysis_study2/_synthetic_validation/EXPECTED_VS_COMPUTED.md` (main effects without interaction, an interaction, missing items) and a synthetic table set under `tables/`. Every `summary.md` states the resampling counts actually used.

After data collection: `tools/study2_run_report.py` checks every research record (dry_run and synthetic false, prompt hash against `prompts/study2/PROMPT_MANIFEST.json`, frozen decoding, 400 distinct items per cell) and writes the run report and the invalid-reply table; `tools/study2_result_notes.py` writes `DEVIATIONS_AND_VALIDITY.md` (every entry of `docs/DEVIATIONS.md` next to the results it could affect, the validity of each cell next to every contrast that uses it, and the continuity model's direct drift table); `tools/build_independent_check.py` runs the redaction test over `study2_runs/S2-2026/` and `analysis_study2/S2-2026/` and writes the deterministic independent-check zip under `release_artifacts/` (sha256 in `release_artifacts/INDEPENDENT_CHECK.md`).

Exploratory, not registered (PI, Checkpoint 3 reply): `tools/study2_valid_pairs.py` recomputes every primary-family and secondary contrast on the pairs in which both replies are valid, with the number of valid pairs and a cluster-bootstrap interval (no p-value), into `analysis_study2/S2-2026/exploratory_valid_pairs.csv` and `.md`, both headed "Exploratory, not registered". It reuses `study2_analysis.contrast` unchanged. The PI's independent check of the registered results, with its three scripts, is in `docs/STUDY2_INDEPENDENT_CHECK.md` and `tools/independent_check/`.
