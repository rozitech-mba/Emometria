# Output inventory: every report, chart and table of 1.0.0

Written from the code at `v1.1.0-rc5` before the Results screen was built (specification Section 5A). One row per output a user of 1.0.0 can obtain. "Card" is the Qt object name of the view in the Results screen; "Downloads" lists what that card or report offers. Every row is also part of "Download all results" and of the project bundle.

The 1.0.0 window analysed one model folder at a time (`output_dir/<model>`). The Accuracy, Emotions and errors, Statistics and Reports tabs therefore have a model selector (for the Study 1 archive: Claude Opus 4.6, GPT-4o, Gemini 3 Flash); "Download all results" and the bundle include every model. The Models tab works on all model folders together, as Compare Models did.

`tests/test_ui_pages.py::test_output_inventory_has_view_and_download` reads the code (every `plot_*` and `fig_*` function, every section of the three reports) and this table, and fails when an output has no row, no card or no download.

Charts are drawn again by renderers under `ui/charts/` in the shared chart style, fed by the computing functions of the legacy modules. The legacy scripts and their command lines are unchanged and still write their original files (rows L1 to L3).

## Analyse Results (`analyse_results.py`)

| id | output | produced by | tab | card | downloads |
|---|---|---|---|---|---|
| A1 | Completeness of the 24 cells (present, partial, missing) and data warnings (missing, empty, incomplete, invalid predictions) | `check_completeness`, `load_results` | Accuracy | `acc_completeness` | Table |
| A2 | Accuracy, macro-F1, sentiment accuracy and validity rate per condition, all cultures pooled | `analyse` (`per_condition`), `print_report` "Overall accuracy and macro-F1 by condition" | Accuracy | `acc_by_condition` | Chart, Table |
| A3 | Marginal gains by culture (no context to country label, to rich, to cited) | `analyse` (`marginal_gains`), `print_report` "Marginal gains by culture" | Accuracy | `acc_marginal` | Chart, Table |
| A4 | Accuracy by culture and condition | `analyse` (`per_culture`), `print_report` "Accuracy by culture x condition" | Accuracy | `acc_grouped` | Chart, Table |
| A5 | Macro-F1, sentiment accuracy and validity rate by culture and condition | `macro_f1`, `validity_rate` via `analyse` (`per_culture`) | Emotions and errors | `emo_validity` | Chart, Table |
| A6 | Sentiment accuracy per condition and culture | `sentiment_accuracy` via `analyse` | Emotions and errors | `emo_sentiment` | Chart, Table |
| A7 | Accuracy per emotion, per condition and per culture | `per_emotion_accuracy` via `analyse` | Emotions and errors | `emo_per_emotion` | Chart, Table |
| A8 | Confusion matrix per condition (counts) | `confusion_matrix` via `analyse` (`confusion_matrices`) | Emotions and errors | `emo_confusion_1` to `emo_confusion_4` | Chart, Table |
| A9 | Error severity (mild, severe, total errors) per condition and culture, `print_report` "Error severity by condition" | `error_severity` via `analyse` | Emotions and errors | `emo_severity` | Chart, Table |
| A10 | Token usage per condition (input, output, cache write, cache read) | `token_usage` via `analyse` (`tokens`) | Models | `mod_tokens` | Table |
| A11 | The analysis report (`print_report`: summary, marginal gains, accuracy by culture, error severity) and the file `analysis_report.txt` | `analyse`, `print_report`; written by `_analyse_worker` | Reports | `report_analysis` | PDF, Word, text |

## Visualize Results (`visualize_results.py`)

| id | output | produced by | tab | card | downloads |
|---|---|---|---|---|---|
| V1 | Grouped accuracy by culture and condition | `plot_grouped_accuracy` | Accuracy | `acc_grouped` | Chart, Table |
| V2 | Marginal gains between adjacent conditions (heatmap) | `plot_marginal_gains` | Accuracy | `acc_marginal` | Chart, Table |
| V3 | Accuracy trend across conditions, all cultures and each culture | `plot_accuracy_trend` | Accuracy | `acc_trend` | Chart, Table |
| V4 | Confusion matrix for each condition, row-normalised with counts | `plot_confusion_matrix` (one per condition) | Emotions and errors | `emo_confusion_1` to `emo_confusion_4` | Chart, Table |
| V5 | Error severity by condition (severe and mild, stacked) | `plot_error_severity` | Emotions and errors | `emo_severity` | Chart, Table |
| V6 | Accuracy per emotion by culture and condition (six panels) | `plot_per_emotion_accuracy` | Emotions and errors | `emo_per_emotion` | Chart, Table |
| V7 | Summary table (accuracy per culture and condition, all cultures, best gain) | `plot_summary_table` | Accuracy | `acc_summary` | Chart, Table |
| V8 | Data warnings of the figures (missing, incomplete, invalid) | `validate_results` | Accuracy | `acc_completeness` | Table |
| V9 | Choice of format (png, pdf, svg) and output folder | `VisualizeDialog` in `app.py` | Accuracy | `legacy_visualize` | the seven 1.0.0 figure files |

## Statistical Analysis (`statistical_analysis.py`)

| id | output | produced by | tab | card | downloads |
|---|---|---|---|---|---|
| S1 | Accuracies per condition, pooled and per culture | `run_analysis` (`accuracies`) | Statistics | `stat_accuracies` | Table |
| S2 | Normality check (Shapiro-Wilk) | `test_normality` | Statistics | `stat_normality` | Table |
| S3 | Omnibus test, Cochran's Q, pooled and per culture | `cochrans_q` | Statistics | `stat_omnibus` | Chart, Table |
| S4 | Planned contrasts, McNemar tests (chi-square, p, items gained and lost) | `mcnemar_test` | Statistics | `stat_tests` | Table |
| S5 | Bootstrap 95% intervals of the accuracy differences | `bootstrap_ci_diff` | Statistics | `stat_forest` | Chart, Table |
| S6 | Cohen's h of each contrast | `cohens_h` | Statistics | `stat_effect` | Chart, Table |
| S7 | Page's trend test, pooled and per culture | `page_trend_test` | Statistics | `stat_trend` | Chart, Table |
| S8 | Bonferroni correction of the three contrasts | `bonferroni_correct` | Statistics | `stat_tests` | Table |
| S9 | Summary (omnibus, trend, significant contrasts, cultures with a significant trend) | `run_analysis` (`summary`) | Statistics | `stat_summary` | Table |
| S10 | The statistical report (`run_analysis` printout) and the files `statistical_report.txt` and `stats_report.json` | `run_analysis`; written by `_stat_analysis_worker` | Reports | `report_statistical` | PDF, Word, text, JSON |

## Statistical Plots (`statistical_visualization.py`)

| id | output | produced by | tab | card | downloads |
|---|---|---|---|---|---|
| P1 | Forest plot of the planned contrasts with 95% bootstrap intervals | `plot_forest` | Statistics | `stat_forest` | Chart, Table |
| P2 | Effect sizes, Cohen's h by culture and contrast | `plot_effect_sizes` | Statistics | `stat_effect` | Chart, Table |
| P3 | Trend significance, Page's L z-scores | `plot_trend_significance` | Statistics | `stat_trend` | Chart, Table |
| P4 | Omnibus summary, Cochran's Q | `plot_omnibus_summary` | Statistics | `stat_omnibus` | Chart, Table |
| P5 | Contrast detail, items gained and lost at each step | `plot_contrast_detail` | Statistics | `stat_contrast_detail` | Chart, Table |

## Compare Models (`compare_models.py`)

| id | output | produced by | tab | card | downloads |
|---|---|---|---|---|---|
| M1 | Completeness grid, model by culture and condition | `print_completeness_grid` | Models | `mod_completeness` | Table |
| M2 | Cost summary in tokens per model | `print_cost_summary`, `token_usage` | Models | `mod_tokens` | Table |
| M3 | Rankings: by overall accuracy, by enrichment gain, best and worst culture | `print_rankings` | Models | `mod_rankings` | Table |
| M4 | Per-model analysis: overall accuracy and macro-F1, per condition, per culture, enrichment gain | `analyse_per_model` | Models | `mod_per_model` | Table |
| M5 | Model agreement (same prediction, both correct, only one correct, both wrong) | `model_agreement` | Models | `mod_agreement` | Chart, Table |
| M6 | Item difficulty (how many models were correct per item) | `item_difficulty` | Models | `mod_difficulty` | Chart, Table |
| M7 | Condition interaction (models ranked by gain at each step) | `condition_interaction` | Models | `mod_interaction` | Table |
| M8 | Best model per culture and condition | `best_model_per_slot` | Models | `mod_best_slot` | Table |
| M9 | The JSON report `comparison_report.json` and the console report (grid, cost, rankings) | `build_report`; written by `_compare_models_worker` | Reports | `report_comparison` | PDF, Word, text, JSON |
| F1 | Accuracy grid per model | `fig_accuracy_grid` | Models | `mod_accuracy_grid` | Chart, Table |
| F2 | Model comparison by condition | `fig_model_by_condition` | Models | `mod_by_condition` | Chart, Table |
| F3 | Enrichment gain (C3 minus C1) per model and culture | `fig_enrichment_gain` | Models | `mod_enrichment` | Chart, Table |
| F4 | Slope chart, accuracy across conditions, aggregated | `fig_slope_chart` (`fig4_slope_chart`) | Models | `mod_slope` | Chart, Table |
| F5 | Slope chart by culture | `fig_slope_chart` (`fig4_slope_chart_cultures`) | Models | `mod_slope_cultures` | Chart, Table |
| F6 | Marginal gains heatmap per model | `fig_marginal_heatmap` | Models | `mod_marginal` | Chart, Table |
| F7 | Agreement matrix | `fig_agreement_matrix` | Models | `mod_agreement` | Chart, Table |
| F8 | Item difficulty distribution | `fig_item_difficulty` | Models | `mod_difficulty` | Chart, Table |
| F9 | Summary table (overall, best, enrichment, best and worst culture) | `fig_summary_table` | Models | `mod_summary` | Chart, Table |
| M10 | Choice of format, output folder and JSON report | `CompareModelsDialog` in `app.py` | Models | `legacy_compare_models` | the nine 1.0.0 figure files and `comparison_report.json` |

## Running (`app.py`, `run_experiment.py`)

| id | output | produced by | tab | card | downloads |
|---|---|---|---|---|---|
| R1 | Result files, one per context and condition, with every answer | `_run_experiment` | Run (cell matrix); Results (run folder as a source) | `run_cells` | Raw answers (JSON, CSV) on Export and in the bundle |
| R2 | Cost summary of a run (calls, tokens, cost) | `_run_experiment` | Run | `run_spend_tile`, `run_cost_summary` | Table: Excel and CSV (button "Cost summary" next to "Show technical log"; a practice run carries the label "Practice run, no model was called"); technical log; `run_record.json` in the bundle |
| R3 | Colour-coded run log | `_append_log` | Run | `run_show_log` | Save the technical log as text |

## Dialog fields

Every field of the settings, model selector, visualize and compare models dialogs is listed with its place in `docs/ui/FEATURE_MAP.md` (rows 25 to 36).

## Legacy figure files

| id | output | produced by | place | object |
|---|---|---|---|---|
| L1 | The seven Visualize figure files under their 1.0.0 names | `plot_*` of `visualize_results.py` | Accuracy tab | `legacy_visualize` |
| L2 | The five Statistical Plots files and `stats_report.json` | `plot_*` of `statistical_visualization.py` | Statistics tab | `legacy_stat_plots` |
| L3 | The nine Compare Models figure files and `comparison_report.json` | `fig_*` of `compare_models.py` | Models tab | `legacy_compare_models` |
