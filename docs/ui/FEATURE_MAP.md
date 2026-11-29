# Feature map: every function of 1.0.0 and its place in 1.1

Source: `app.py` at `v1.1.0-rc5` (the 1.0.0 window with the 1.1 guard check). The column "object" names the widget (Qt object name) or dialog class that carries the function; `tests/test_ui_shell.py::test_every_feature_map_row_is_reachable` reads this table and fails when one is missing. Nothing is dropped.

## Table 1: functions of 1.0.0

| # | 1.0.0 function | where in 1.0.0 | place in 1.1 | object |
|---|---|---|---|---|
| 1 | Choose culture (all or one) | main window, Culture | Run, Run settings, Context | `run_context` |
| 2 | Choose condition (all or one) | main window, Condition | Run, Run settings, Condition | `run_condition` |
| 3 | Max items per culture and condition | main window, Max items | Run, Run settings, Scenarios per cell | `run_max_items` |
| 4 | Dry run (no API calls) | main window, check box | Run, Run settings, Dry run (locked on in the free modes) | `run_dry_run` |
| 5 | Overwrite existing results | main window, check box | Run, Run settings, Overwrite existing (confirmation names the files) | `run_overwrite` |
| 6 | Rerun invalid predictions only | main window, check box | Run, Run settings, Repeat invalid replies only | `run_rerun_invalid` |
| 7 | Edit the classification instruction | main window, text box | Run, Run settings, Advanced | `run_instruction` |
| 8 | Run Experiment (`_on_run`, `_run_experiment`, `_process_batch_parallel`, `ApiWorker`) | main window, button | Run, Run button (the main action) | `run_start` |
| 9 | Stop (`_on_stop`) | main window, button | Run, Stop | `run_stop` |
| 10 | Progress bar (`_update_progress`) | main window | Run, Progress tile (and the run card in the rail) | `run_progress_tile` |
| 11 | Colour-coded run log (`_append_log`, `LogBridge`) | main window, log | Run, What is happening now, and "Show technical log" | `run_show_log` |
| 12 | Cost summary at the end of a run | run log | Run, Spend tile, activity panel, technical log and the "Cost summary" download (Excel, CSV) | `run_spend_tile`, `run_cost_summary` |
| 13 | Analyse Results, print to log (`_on_analyse`, `_analyse_worker`) | main window, button | Results, Reports tab, analysis report shown as sections | `report_analysis` |
| 14 | Analyse Results, export `analysis_report.txt` | message box choice | Results, Reports tab, Save as text (also PDF, Word) | `report_analysis_download` |
| 15 | Visualize Results: seven figures in png, pdf or svg to a folder (`_on_visualize`, `_visualize_worker`) | main window, button | Results, Accuracy tab, "Save the 1.0 figure files" (the same files, same names) | `legacy_visualize` |
| 16 | Statistical Analysis, print to log (`_on_stat_analysis`) | main window, button | Results, Reports tab, statistical report shown as sections | `report_statistical` |
| 17 | Statistical Analysis, export `statistical_report.txt` and `stats_report.json` | message box choice | Results, Reports tab, Save as text and JSON (also PDF, Word) | `report_statistical_download` |
| 18 | Statistical Plots: five figures to a folder (`_on_stat_viz`, `_stat_viz_worker`), offering to run the analysis first (`_on_stat_analysis_then_viz`) | main window, button | Results, Statistics tab, "Save the 1.0 figure files" (writes `stats_report.json` first when missing) | `legacy_stat_plots` |
| 19 | Compare Models: completeness grid, cost summary, rankings, eight figure files, JSON report (`_on_compare_models`, `_compare_models_worker`) | main window, button | Results, Models tab (every table and figure), "Save the 1.0 figure files" | `legacy_compare_models` |
| 20 | System prompts per country and condition, read and edit (`_load_prompts`) | main window, tabs | Prompts, context buttons, condition buttons, sentence view and editor | `prompts_text` |
| 21 | Unsaved-changes tracking (`_on_prompt_text_changed`, `_update_dirty_ui`) | Save bar | Prompts, editing panel of a new prompt set | `prompts_unsaved` |
| 22 | Save Prompts (`_on_save_prompts`, also before every run) | Save bar | Prompts, "Save changes" of a new prompt set (never into `prompts/`); unsaved changes are saved before a run as in 1.0.0 | `prompts_save_changes` |
| 23 | Open Settings | top bar | rail, step 1 Setup (Ctrl+1) | `nav_setup` |
| 24 | Open About | top bar | rail, About | `nav_about` |
| 25 | Settings: provider | Settings dialog | Setup, Model and limits, Model (provider shown with every model) | `setup_model` |
| 26 | Settings: Anthropic API key (masked) | Settings dialog | Setup, API keys, Anthropic | `setup_key_anthropic` |
| 27 | Settings: OpenRouter API key (masked) | Settings dialog | Setup, API keys, OpenRouter | `setup_key_openrouter` |
| 28 | Settings: OpenRouter model (`ModelSelectorDialog`) | Settings dialog | Setup, Model and limits, "Choose another OpenRouter model" | `setup_choose_openrouter_model` |
| 29 | Model selector: search, table of models with context and price, choose | Model selector dialog | the same dialog, restyled | `ModelSelectorDialog` |
| 30 | Settings: parallel requests | Settings dialog | Setup, Advanced | `setup_parallel` |
| 31 | Settings: data folder | Settings dialog | Setup, Advanced | `setup_data_dir` |
| 32 | Settings: prompts folder | Settings dialog | Setup, Advanced (and the prompt set selector on Prompts) | `setup_prompts_dir` |
| 33 | Settings: results folder for new runs | Settings dialog | Setup, Model and limits, "Save new runs to" (default `runs/`, guarded folders refused) | `setup_output_dir` |
| 34 | Settings: visualization folder | Settings dialog | Setup, Advanced | `setup_viz_dir` |
| 35 | Visualize dialog: format and output folder | Visualize dialog | the same dialog, restyled, opened by rows 15 and 18 | `VisualizeDialog` |
| 36 | Compare Models dialog: format, output folder, export JSON report | Compare Models dialog | the same dialog, restyled, opened by row 19 | `CompareModelsDialog` |
| 37 | About: name, version, description, name meaning, authorship, academic context, benchmark credit, licence, repository link, AI note | About dialog | About screen (all text from `__about__.py`) | `about_description` |
| 38 | Guard: a run into a Study 1 archive folder is refused (`refuse_protected_output`) | `_run_experiment` | Setup (folder refused when chosen) and Run (checked again at start) | `setup_output_dir` |

## Table 2: new in 1.1

| # | addition | place | test |
|---|---|---|---|
| 1 | Navigation rail with seven screens, shortcuts Ctrl+1 to Ctrl+6, every control reachable by Tab and named | every screen | `tests/test_ui_shell.py::test_navigation_and_shortcuts`, `tests/test_ui_shell.py::test_every_control_is_reachable_by_tab_and_named` |
| 2 | Step states, workflow bar and sentence; run card in the rail; run percentage in the window title | rail | `tests/test_ui_data.py::test_step_states_from_fixture_state`, `tests/test_ui_pages.py::test_step_states_in_the_rail`, `tests/test_ui_pages.py::test_run_card_on_every_screen` |
| 3 | Start modes (explore, practice, live) | Setup | `tests/test_ui_pages.py::test_start_modes_lock_the_run_screen` |
| 4 | A Test button beside each API key: the key is saved, then tested alone with a free call (Anthropic model list, OpenRouter key information), result shown beside it (PI request, replaces the combined "Test both keys, free") | Setup | `tests/test_ui_pages.py::test_key_test_uses_only_free_calls` |
| 5 | Spending ceiling, pause at 90 percent, unknown price disables the ceiling, live mode needs a ceiling | Setup, Run | `tests/test_ui_pages.py::test_ceiling_pauses_simulated_run_at_90_percent`, `test_unknown_price_disables_ceiling`, `test_live_mode_refuses_to_start_without_ceiling`, `test_unknown_price_blocks_paid_run_and_says_so` |
| 6 | Sentence view of every prompt with tags and ids | Prompts | `tests/test_ui_pages.py::test_displayed_prompt_equals_built_file` |
| 7 | Prompt sets: archived prompts read only, a new set written outside `prompts/` | Prompts | `tests/test_ui_pages.py::test_archived_prompts_read_only`, `test_new_prompt_set_outside_prompts` |
| 8 | Cell matrix with states in words | Run | `tests/test_ui_pages.py::test_cell_states_from_fixture_files` |
| 9 | Plain-language messages (what happened, what the program did, what to do) | Run | `tests/test_ui_data.py::test_plain_language_messages` |
| 10 | Time left, elapsed time and current cell | Run, rail | `tests/test_ui_data.py::test_time_left_estimating_then_minutes` |
| 11 | Pause and resume | Run | `tests/test_ui_pages.py::test_ceiling_pauses_simulated_run_at_90_percent` |
| 12 | Headline findings computed from the records, cached by data hash | Results, Overview | `tests/test_ui_pages.py::test_headlines_equal_reproduction_record` |
| 13 | Six Results tabs with every 1.0.0 output in the new chart style | Results | `tests/test_ui_pages.py::test_output_inventory_has_view_and_download` |
| 14 | Chart download (PNG 300 dpi, SVG, PDF) and table download (Excel, CSV) on every card | Results | `tests/test_ui_export.py::test_chart_and_table_downloads`, `tests/test_ui_pages.py::test_every_tab_builds_from_a_fixture_source` |
| 15 | Reports as formatted sections, downloadable as PDF, Word, text and JSON | Results, Reports tab | `tests/test_ui_export.py::test_report_downloads` |
| 16 | "Download all results" for the selected source | Results | `tests/test_ui_export.py::test_download_all_results` |
| 17 | Project bundle (`export_bundle.py`) with checksums, redaction check, deterministic tables | Export, rail | `tests/test_ui_export.py::test_bundle_structure_and_checksums`, `test_bundle_is_deterministic`, `test_bundle_redaction_refuses_key`, `test_bundle_has_no_key_like_string_and_no_private_path`, `tests/test_ui_pages.py::test_export_screen_builds_the_project_file` |
| 18 | "Or take just one part" downloads and "How to cite" | Export | `tests/test_ui_export.py::test_single_part_downloads` |
| 19 | Study 2 screen (read only: freeze, registration, progress, conditions, questions, models) | Study 2 | `tests/test_ui_pages.py::test_study2_screen_missing_file_states` |
| 20 | Redesigned About with figures at a glance, authorship, registrations, licences and citation (round 1, B1 to B7) | About | `tests/test_ui_pages.py::test_about_texts_from_about_module`, `tests/test_ui_data.py::test_about_identity_follows_the_house_standard`, `test_ai_disclosure_is_the_registration_wording`, `test_glance_tiles_never_show_a_sentence` |
| 21 | Study 1 runner sends sampling settings the pinned SDK accepts (Section 10 item 2) | `run_experiment.py` | `tests/test_ui_data.py::test_study1_request_unchanged_field_by_field` |
| 22 | Own settings store; one import of the two keys, provider, OpenRouter model and parallel requests from 1.0.0 (round 1, A1) | start | `tests/test_ui_round1.py::test_import_takes_only_the_two_keys_provider_model_and_parallel`, `test_import_happens_once_and_never_over_own_values`, `test_settings_store_is_its_own`, `test_no_import_without_a_1_0_0_store` |
| 23 | No home path on any screen or in any exported file (round 1, A2) | every screen, bundle | `tests/test_ui_round1.py::test_no_screen_shows_the_home_path`, `test_no_exported_file_shows_the_home_path` |
| 24 | Request body unchanged against v1.1.0-rc5 for every Study 1 and Study 2 model (round 1, E1) | `run_experiment.py`, `study2_providers.py` | `tests/test_ui_request_body.py::test_request_body_unchanged_against_v1_1_0_rc5_for_every_model`, `test_study2_request_body_unchanged_against_v1_1_0_rc5` |
| 25 | Cost summary of a run as Excel and CSV (round 1, E2) | Run | `tests/test_ui_round1.py::test_cost_summary_downloads_next_to_the_log` |
| 26 | Practice runs labelled "Practice run, no model was called" on screens and in exported files (round 1, E3) | Run, Results, exports | `tests/test_ui_round1.py::test_practice_run_is_labelled_on_run_and_results`, `tests/test_ui_data.py::test_practice_folder_is_labelled_everywhere` |
| 27 | Sentence tags in the words of the coding rules, legend, Boundary marks, coding in the words of the registration (round 1, D12) | Prompts | `tests/test_ui_data.py::test_tags_are_the_registered_category_names`, `test_legend_lines_come_from_the_coding_rules`, `test_every_boundary_sentence_is_marked`, `test_coding_text_in_the_words_of_the_registration`, `tests/test_ui_round1.py::test_prompts_screen_marks_boundary_sentences_and_has_the_legend` |
| 28 | Study 2 tiles from the registration record and the run files; the primary confirmatory family as registered (round 1, C1 to C5) | Study 2 | `tests/test_ui_data.py::test_study2_tiles_follow_the_registration_record_and_the_run`, `test_primary_family_is_the_registered_one`, `test_study2_models_table_money_and_names` |
| 29 | One top-level window; titles in Source Serif 4 (round 1, D15 and D17) | every screen | `tests/test_ui_round1.py::test_one_top_level_window_after_every_screen`, `test_titles_resolve_to_source_serif_semibold` |
| 30 | One formatting module for every number; shares half up from counts; points, p, statistics in the house forms (round 2, A) | every screen, chart, report, workbook | `tests/test_ui_round2.py::test_house_number_forms`, `test_every_number_on_every_chart_passes_through_the_module`, `test_every_table_cell_passes_through_the_module`, `test_the_same_share_is_the_same_everywhere` |
| 31 | One chart grammar: ordered blues, model colours, orange for a loss; n, unit and full source line; shared scales; no label collision (round 2, C) | Results charts and exports | `tests/test_ui_round2.py::test_colours_mean_conditions_models_or_a_loss`, `test_no_label_touches_a_label_a_bar_a_line_or_the_frame`, `test_shared_scales_slope_note_confusion_shares_and_table_fonts` |
| 32 | Workbook with an Index sheet, an About sheet with author and citation, designed sheet names, units in headers, exact values (round 2, F) | downloads, bundle | `tests/test_ui_round2.py::test_workbook_index_about_names_units_and_exact_values`, `test_workbook_of_the_archive_has_no_cut_sheet_name` |
| 33 | Reports reshaped for the page, with author, citation, footer and page numbers (round 2, E) | Results, Reports; bundle | `tests/test_ui_round2.py::test_reports_fit_the_page_and_carry_author_footer_and_note` |
| 34 | Germany account that adds up (round 2, G1) | Overview | `tests/test_ui_round2.py::test_germany_account_adds_up_everywhere` |
| 35 | The n of every chart computed from its data and checked against the records (round 3, B) | Results, exports | `tests/test_ui_round3.py::test_every_chart_states_the_n_of_its_data`, `test_the_n_of_the_ten_charts_of_the_list` |
| 36 | Permutation p printed exactly; every other number half up on its decimal value (round 3, A) | Overview, reports, workbook | `tests/test_ui_round3.py::test_boundary_cases_round_half_up_on_the_decimal_value`, `test_every_p_value_shown_twice_agrees` |
| 37 | Word reports in the house design, checked through LibreOffice (round 3, D) | Results, Reports | `tests/test_ui_round3.py::test_word_reports_in_the_house_design`, `test_word_report_and_workbook_open_in_libreoffice` |

## Table 3: what 1.0.0 did that 1.1 does differently, on purpose

| 1.0.0 | 1.1 | reason |
|---|---|---|
| "Save Prompts" wrote into `prompts/` | edits are saved only into a prompt set under `prompt_sets/` | Section 6.2; `prompts/` is guarded |
| the classification instruction box was editable but never used by the runner | shown read only, with that sentence | an edit must not appear to change a run (DECISIONS_LOG 20) |
| the first 8 characters of the API key were written to the run log | the log says "set" or "(empty)" | keys are never shown or logged (Section 6.1) |
| a call that failed after its retries ended a worker thread silently | the run pauses and asks the call again on Resume | DECISIONS_LOG 21 |
| default folder for new runs `results/` | `runs/` | Section 10 item 1 |
| one settings store shared with 1.0.0 | own store "Emometria 1.1"; keys, provider, OpenRouter model and parallel requests imported once | round 1, A1 |
