# Study 2 analysis

How Study 2 predictions are analysed (protocol 1.1 Sections 4.1 to 4.5). Everything here runs offline; no command makes an API call.

## Modules

| module | role |
|---|---|
| `tools/study1_reference.py` | the resampling method: cluster = exact question string after trimming outer whitespace; percentile cluster bootstrap, 10,000 resamples; cluster-swap permutation, 19,999 assignments, plus-one correction; seed 42 |
| `study2_analysis.py` | loading with refusals, metrics, estimators, Study 1 reproduction, synthetic validation, CSV tables and `summary.md` |
| `study2_report.py` | one markdown evaluation report per comparison, model and context |
| `study2_sensitivity.py` | the sensitivity table before the run (`analysis_study2/SENSITIVITY.md`) |
| `study2_figures.py` | black-and-white figures with hatching, from the CSV tables |

`tools/audit_recovered.py`, the script that produced the manuscript's numbers, was not found. The protocol requires that script to be reused; `tools/study1_reference.py` implements the method from the manuscript's description instead, and `analysis_study2/STUDY1_REPRODUCTION.md` compares its output with the published numbers. Whether this replacement is accepted, and with what tolerance for intervals and p-values, is a Checkpoint 1 decision.

## Unit and handling

- Cluster: the exact question string after trimming. All conditions, models, contexts and replicates of a cluster stay together in every resample and every permutation.
- Invalid outputs count as incorrect in accuracy and as false negatives of the gold class in recall, balanced accuracy and macro-F1. They never count as a prediction of any label.
- Transport failures are missing. Primary estimates use pairwise-complete items (a recorded response in every condition of the contrast; all four conditions for the interaction). A sensitivity line counts missing as incorrect. A cell with more than 4 missing items is listed in `summary.md` for a re-run through the resume path before analysis.
- The loader refuses any file with `dry_run: true`, `synthetic: true`, study id `S2-PILOT`, or a path under `study2_runs/_dryrun/`.

## Metrics

Accuracy; balanced accuracy (mean recall over the six labels that have gold items in the cell); macro-F1 over the six fixed labels (a label with neither gold items nor predictions is left out of the mean; a label with gold items and no correct prediction counts as F1 = 0); share of predictions equal to the context's majority gold label; precision and recall per label; the confusion table (six gold labels against six labels plus invalid plus missing); transitions between two conditions (gained, lost, wrong to other wrong; per label: predictions into the label and whether they are correct, predictions out of the label and whether they were correct).

## Estimands

| family | contrasts | output |
|---|---|---|
| primary (per context and model, replicate 1, accuracy, two-sided) | s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m | estimate, 95% interval, family-adjusted interval (alpha 0.05 / 4), cluster-swap p, Bonferroni p (x 4), sensitivity line |
| secondary (intervals, no p-values) | interaction (s2xl - s2l) - (s2x - s2b); anchors s2x - s2a, s2b - s2a; s2m - s2b; wrapper rebuild s2h - s2xl | estimate and 95% interval for accuracy, balanced accuracy, macro-F1 (and majority share for pairwise contrasts) |
| stability | replicate 1 against replicate 2 per factorial cell | item agreement, accuracy per replicate, spread |
| drift (descriptive) | s2h against the archived Study 1 C3 records for the same model string | accuracy difference, item disagreement |
| pooled (exploratory) | the primary and secondary contrasts pooled over the cue contexts | estimate and interval |

Bonferroni over four applies to the primary family only, also in a context where fewer primary contrasts exist (the USA, if it runs s2a, s2b and s2x only); this follows the registered family size and is listed for the PI at CP1. A non-significant contrast is never reported as evidence of no effect.

## Commands

```bash
.venv/bin/python study2_analysis.py reproduce-study1
.venv/bin/python study2_analysis.py validate-synthetic
.venv/bin/python study2_sensitivity.py
.venv/bin/python study2_analysis.py analyse --study-id S2-2026
.venv/bin/python study2_report.py --study-id S2-2026
.venv/bin/python study2_figures.py --tables analysis_study2/S2-2026
```

`validate-synthetic` writes `analysis_study2/_synthetic_validation/EXPECTED_VS_COMPUTED.md` (three cases: main effects without interaction, an interaction, missing items) and a full synthetic table set under `tables/`, on which the report and figure scripts can be run with `--tables analysis_study2/_synthetic_validation/tables` (reports with `--no-records`).
