# UI corrections, round 3: report

The list is docs/ui/UI_ROUND3_CORRECTIONS.md; the standard is docs/ui/EMOMETRIA_HOUSE_STANDARD.md, version 5.
The fixed form of the report is printed in the reply; this file keeps the item table, which the review pack
copies as CHANGES.md. R3 is `tests/test_ui_round3.py`.

| item | status | what changed | evidence | file to look at |
|---|---|---|---|---|
| A1 | done | the headline p reads the same on screen, chart, reports and workbook | R3 `test_every_p_value_shown_twice_agrees` | NUMBERS.md, row "Headline permutation p" |
| A2 | done | permutation p printed exactly, five decimals: p = 0.00505 = (1 + 100) / (19,999 + 1); workbook format 0.00000; every other number half up on its decimal value | R3 `test_boundary_cases_round_half_up_on_the_decimal_value`, `test_the_headline_permutation_is_on_record` | screenshots/09_results_overview.png; tables/results.xlsx (headline_contrasts) |
| A3 | RELEASE | recorded: the release prints 0.00505 in STUDY1_REPRODUCTION.md as well | UI_MERGE_NOTES.md Section 7 item 10 | docs/ui/UI_MERGE_NOTES.md |
| A4 | done | the cross-check covers every p-value shown in more than one place and reads the workbook through LibreOffice | R3 `test_every_p_value_shown_twice_agrees` | NUMBERS.md |
| B1 | done | the ten charts of the list state their true n (2,400 per point, 9,600 per pair, 9,600 / 2,400 / 1,600, ...) | R3 `test_the_n_of_the_ten_charts_of_the_list` | N_CHECK.md |
| B2 | done | every chart and table computes its n from the data it draws; subtitle, source line and Index take it from there; counted again from the records | R3 `test_every_chart_states_the_n_of_its_data` | N_CHECK.md; ui/charts/ncount.py, ui/data/ncheck.py |
| B3 | done | Per-model analysis, All contexts and All conditions: 9,600 | R3 `test_the_n_of_the_ten_charts_of_the_list` | screenshots/13_results_models.png |
| C1 | done | the note on Emometria 1.0.0 stands at the top of the Statistics screen | R3 `test_statistics_screen_starts_with_the_1_0_note` | screenshots/12_results_statistics.png |
| C2 | done | charts exported at 300 dpi; the pack holds the 300 dpi files unless it would pass 30 MB (CHANGES.md says which) | review pack | charts/ |
| C3 | done | one complete run of the full suite at the final commit | the reply | the reply |
| D1 | done | Word reports in the house design (Source Serif 4, Inter, ink header, hairline rules, no banding, numbers right-aligned) | R3 `test_word_reports_in_the_house_design` | reports/*.docx |
| D2 | done | LibreOffice converts a Word report and the workbook; the first table of the Word report reads as in the PDF | R3 `test_word_report_and_workbook_open_in_libreoffice` | reports/ |
| E1 | done | mod_slope ticks on whole values (45, 50, 55, ...); every chart checked for rounded tick labels; the axis sentence once | R3 `test_no_tick_label_is_a_rounded_label_of_another_value` | charts/mod_slope.png |
| E2 | done | Normality check as label and value lines; no cell cut with an ellipsis | R3 `test_no_cell_is_cut_and_tables_are_as_wide_as_their_content` | screenshots/12_results_statistics.png |
| E3 | done | S2-M content fits three lines; "planned calls"; the footer in the wording of the list | R3 `test_study2_texts_and_content_row`; data `test_study2_tiles_follow_the_registration_record_and_the_run` | screenshots/06_study2.png |
| E4 | done | the Study 2 badge is read from the files on start and every ten seconds, never from a visit; the same on every screen | R3 `test_study2_badge_does_not_depend_on_navigation` | screenshots/01 to 17 |
| E5 | done | after a pause the newest line is PAUSED; a late progress line updates its own line below it | R3 `test_after_a_pause_the_newest_line_is_the_pause` | screenshots/16_run_paused_at_ceiling.png |
| E6 | done | cells under a header that names the unit do not repeat it | R3 `test_units_named_once_and_counts_whole` | screenshots/12, 13; reports/ |
| E7 | done | Page's L shown as a whole number | R3 `test_units_named_once_and_counts_whole` | reports/statistical_report_*.pdf |
| E8 | done | tables as wide as their content, 12 px padding on each side of a cell; only the longest text column wraps in a narrow card | R3 `test_no_cell_is_cut_and_tables_are_as_wide_as_their_content` | screenshots/13_results_models.png |
| E9 | done | differences computed from the counts (1.75, not 1.749999999999996); Index rows name the chart drawn from them (ov_accuracy.png and others); Index header frozen | R3 `test_workbook_values_index_charts_and_frozen_header` | tables/results.xlsx |
| F | done | review pack with CHANGES.md, NUMBERS.md and N_CHECK.md | the pack | docs/ui/review/ |
