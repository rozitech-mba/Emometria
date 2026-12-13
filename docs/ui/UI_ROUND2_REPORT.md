# UI corrections, round 2: report

The list is docs/ui/UI_ROUND2_CORRECTIONS.md; the standard is docs/ui/EMOMETRIA_HOUSE_STANDARD.md, version 4.
The fixed form of the report is printed in the reply; this file keeps the item table, which the review pack
copies as CHANGES.md.

Test files: `tests/test_ui_round2.py` (R2 below), `tests/test_ui_round1.py`, `tests/test_ui_pages.py`,
`tests/test_ui_data.py`, `tests/test_ui_export.py`. Pack files: the review pack zip under docs/ui/review/
(screenshots/, charts/, reports/, tables/results.xlsx, CHANGES.md, NUMBERS.md).

| item | status | what changed | evidence | file to look at |
|---|---|---|---|---|
| A1 | done | ui/format.py formats every number of screens, charts, reports and workbook; table cells by column kind; tick labels through its formatters | R2 `test_every_number_on_every_chart_passes_through_the_module`, `test_every_table_cell_passes_through_the_module` | ui/format.py |
| A2 | done | shares half up from the exact counts, one function; 1,218 of 2,400 is 50.8% everywhere | R2 `test_house_number_forms`, `test_the_same_share_is_the_same_everywhere` | screenshots/09_results_overview.png, 10_results_accuracy.png |
| A3 | done | no raw proportion on any screen, chart, report or sheet (percent with one decimal) | R2 `test_every_table_cell_passes_through_the_module` | screenshots/12, 13, 14; reports/ |
| A4 | done | differences in percentage points, two decimals, signed, with "points"; heatmaps and axes in points | R2 `test_house_number_forms`, `test_every_number_on_every_chart_passes_through_the_module` | charts/acc_marginal_*.png, mod_marginal.png, stat_forest_*.png |
| A5 | done in part | p never 0 and never scientific ("p < 0.0001"); workbook p cells through a number format. Stopped: the exact p below 0.0000005 is not available, because statistical_analysis.py (outside the package) rounds every p to six decimals; recorded in UI_MERGE_NOTES.md Section 7 item 8 | R2 `test_house_number_forms`, `test_every_number_on_every_chart_passes_through_the_module` | tables/results.xlsx (omnibus_test_*, trend_test_*, normality_*) |
| A6 | done | headline p printed "p = 0.0050", the string of analysis_study2/STUDY1_REPRODUCTION.md | R2 `test_headline_p_is_printed_as_the_reproduction_record_prints_it` | screenshots/09_results_overview.png |
| A7 | done | names of tests and statistics: "Shapiro-Wilk W", "p", "Normally distributed (0.05 level)", "Cochran's Q", "Page's L" | R2 `test_statistic_names_and_significance_levels` | screenshots/12_results_statistics.png |
| A8 | done | zero has no sign anywhere | R2 `test_house_number_forms`, `test_every_number_on_every_chart_passes_through_the_module` | charts/stat_contrast_detail_*.png |
| A9 | done | "significant" with the test and the level in each subtitle and table header | R2 `test_statistic_names_and_significance_levels` | charts/stat_trend_*.png, stat_omnibus_*.png |
| B1 | done | contexts USA, Germany, UAE, Ethiopia, India, Mexico everywhere | R2 `test_contexts_and_models_in_the_fixed_order` | screenshots/10, 11; tables/results.xlsx |
| B2 | done | models in the order anthropic/claude-opus-4.6, openai/gpt-4o, google/gemini-3-flash-preview | R2 `test_contexts_and_models_in_the_fixed_order` | screenshots/13_results_models.png |
| B3 | done | every chart and table source line names the identifiers as sent | R2 `test_names_conditions_and_context_wording` | charts/ (source line) |
| B4 | done | one name per condition; contrasts written "C2 minus C1" | R2 `test_names_conditions_and_context_wording` | charts/stat_*.png |
| B5 | done | "context", not "culture", in titles, columns, legends and sentences of the views and reports | R2 `test_names_conditions_and_context_wording` | reports/ |
| B6 | done | "Context with the highest accuracy", "Highest accuracy (condition)", "Largest step" ("none" when no step is above zero), "Model with the highest accuracy per context and condition" | R2 `test_names_conditions_and_context_wording` | charts/mod_summary.png, charts/acc_summary_*.png |
| B7 | done | "Change from C1 to C3" | R2 `test_names_conditions_and_context_wording` | charts/mod_enrichment.png |
| B8 | done | "Accuracy was lower with the same kind of prompt.", "A large gain in one context.", "Three headline contrasts" | R2 `test_names_conditions_and_context_wording` | screenshots/09_results_overview.png |
| C1 | done | ordered blues for conditions, three model colours with markers, orange for a loss only; contexts never by colour | R2 `test_colours_mean_conditions_models_or_a_loss` | charts/mod_by_condition.png, mod_slope.png |
| C2 | done | acc_trend one panel per context; emo_per_emotion one panel per emotion; mod_enrichment one panel per model; acc_by_condition one panel per metric on 0 to 100 | R2 `test_colours_mean_conditions_models_or_a_loss` | charts/acc_trend_*.png, emo_per_emotion_*.png, mod_enrichment.png, acc_by_condition_*.png |
| C3 | done | n and unit in every subtitle; source line with study, version, sheet and identifiers | R2 `test_names_conditions_and_context_wording` | charts/ |
| C4 | done | one shared scale in stat_forest and stat_contrast_detail | R2 `test_shared_scales_slope_note_confusion_shares_and_table_fonts` | charts/stat_forest_*.png |
| C5 | done | star sentence removed; each row carries estimate and interval as text | R2 `test_forest_rows_carry_their_estimate_and_no_promised_stars` | charts/stat_forest_*.png |
| C6 | done | no label touches a label, bar, line or the frame; check on every chart | R2 `test_no_label_touches_a_label_a_bar_a_line_or_the_frame`, `test_no_collision_on_the_study1_archive` | charts/ |
| C7 | done | mod_slope says "The axis does not start at zero." | R2 `test_shared_scales_slope_note_confusion_shares_and_table_fonts` | charts/mod_slope.png |
| C8 | done | confusion matrices: share with one decimal and the count | R2 `test_shared_scales_slope_note_confusion_shares_and_table_fonts` | charts/emo_confusion_*.png |
| C9 | done | table pictures in Inter on screen and in the export, sized to the table | R2 `test_shared_scales_slope_note_confusion_shares_and_table_fonts` | screenshots/10, 13 |
| C10 | RELEASE | recorded: intervals on accuracy bars are for the release to decide; bars state n | UI_MERGE_NOTES.md Section 7 item 7 | docs/ui/UI_MERGE_NOTES.md |
| D1 | done | no table cut or scrolling inside its card; wide tables reshaped; "Show all rows" | R2 `test_every_table_cell_passes_through_the_module`; pages `test_output_inventory_has_view_and_download` | screenshots/09, 12, 13, 14 |
| D2 | done | scroll bar corner removed (no scroll bars inside tables) | screenshots | screenshots/12_results_statistics.png |
| D3 | done | headers aligned with their values (numbers right, text left) | screenshots | screenshots/10_results_accuracy.png |
| D4 | done | one line per cell: "USA, C1: 3 of 400 replies outside the six labels" | R2 `test_completeness_one_line_per_cell` | tables/results.xlsx (completeness_gpt4o) |
| D5 | done | note on the Statistics screen and in each statistical report | R2 `test_reports_fit_the_page_and_carry_author_footer_and_note` | screenshots/12; reports/statistical_report_*.pdf |
| E1 | done | report tables of at most seven columns; planned contrasts one block per contrast; numbers never wrap (PDF and Word) | R2 `test_reports_fit_the_page_and_carry_author_footer_and_note` | reports/statistical_report_*.pdf |
| E2 | done | footer with version, study, date, page x of y; author line and citation on the first page; PDF author metadata | R2 `test_reports_fit_the_page_and_carry_author_footer_and_note` | reports/ |
| E3 | done | sections A and B apply to every report | R2 `test_reports_fit_the_page_and_carry_author_footer_and_note` | reports/ |
| F1 | done | Index sheet first; About with author line, ORCID iD, citation, CuLEmo licence note, model identifiers | R2 `test_workbook_index_about_names_units_and_exact_values` | tables/results.xlsx |
| F2 | done | sheet names designed within 31 characters (model tokens opus46, gpt4o, gem3flash) | R2 `test_workbook_of_the_archive_has_no_cut_sheet_name` | tables/results.xlsx |
| F3 | done | percent and percentage points, unit in each header | R2 `test_workbook_index_about_names_units_and_exact_values` | tables/results.xlsx |
| F4 | done | exact values shown through number formats; no text holding numbers | R2 `test_workbook_index_about_names_units_and_exact_values` | tables/results.xlsx |
| G1 | done | both accounts add up on screen, chart and sheet: +260, +4, -21, -10 = +233; 547 + 260 + 38 - 11 = 834 | R2 `test_germany_account_adds_up_everywhere` | screenshots/09; charts/ov_germany.png |
| H1 | done | folder fields shortened in the middle with an ellipsis; full path as tooltip | R2 `test_path_field_shortens_in_the_middle` | screenshots/02_setup_advanced_open.png |
| H2 | done | every input has left padding (spin boxes got a text margin) | R2 `test_every_input_has_left_padding` | screenshots/02_setup_advanced_open.png |
| H3 | done | a locked, ticked box shows its tick | R2 `test_locked_ticked_box_shows_its_tick` | screenshots/15_run_practice_in_progress.png |
| H4 | done | legend names Done, Running, Incomplete, Queued, Failed; only the newest line highlighted; the line counts every answer | R2 `test_run_legend_names_every_cell_state_and_only_the_newest_line_is_highlighted` | screenshots/16, 17 |
| H5 | done | the empty page under the prompts removed; the live window scrolled into it (about 1,670 px) | R2 `test_every_screen_ends_with_its_content` | screenshots/03, 04 |
| H6 | done | identifiers never break; rows aligned across the seven cards | R2 `test_study2_identifiers_do_not_break_and_rows_align` | screenshots/06_study2.png |
| H7 | done | no ligatures in JetBrains Mono; DOI lines in two columns; the registration's description of the three roles quoted (line 21) before the disclosure (line 27); cards as tall as their content | R2 `test_about_mono_links_roles_and_card_heights` | screenshots/08_about.png |
| H8 | done | Overview cards take the height of their content | screenshots | screenshots/09_results_overview.png |
| I1 | done | screenshot paths read as an installation (runs/claude-sonnet-4-6, results) | screenshots | screenshots/01, 05, 15, 16, 17 |
| I2 | done | review pack with the 17 screenshots, every chart, twelve reports, the workbook and CHANGES.md | the pack | docs/ui/review/ |
| I3 | done | NUMBERS.md: every number shown in more than one place, read from the outputs; all agree | R2 `test_numbers_shown_in_several_places_agree` | NUMBERS.md in the pack |
