# UI corrections, round 1: report

```
COMPLETED: Every item of round 1 (A1 to F, with the additions to D12 and D17) on branch ui-refresh. Items marked
RELEASE (C6, the E1 run against v1.1.0-s2b3, the archive note of E4) are recorded in UI_MERGE_NOTES.md Section 7
and not built. Tests: 105 UI tests pass offscreen; the full suite passes, 264 tests (159 existing and 105 UI),
with a temporary copy of the Study 1 archive that was verified against study1_manifest.json before and after
and removed. No paid call, no live call; tests use temporary settings stores only.

SCREENSHOTS: docs/ui/screenshots/01_setup.png to 13_chart_export.png (regenerated). Review pack, not committed:
docs/ui/review/ui_review_round1_20261129_1228.zip (20.5 MB): screenshots/01 to 17 (full length: every screen,
Setup with the advanced settings open, Prompts for Germany S2-XL with the Boundary marks, the six Results tabs with
the Study 1 archive, Study 2 with the registered texts and the run progress of the main checkout, Run during a
practice run, paused at a ceiling and with a failure message), reports/ (analysis and statistical report of each
of the three Study 1 models, PDF and Word), tables/results.xlsx, charts/ (66 PNG). No key and no raw answer.

DIFFERENCES FROM THE MOCK-UPS: The Prompts screen has a fourth card in the right column (Tags, the legend of D12b),
and its sentence tags carry the registered category names, which are longer than the mock-up chips, so the tag
column is 240 px wide. The Study 2 model table has column headers (C2). The About screen has a Registrations card
and a licence list (B4, B6). The run card in the rail wraps a long state over two lines.

NOT VERIFIED OR ASSUMED: The Study 2 screen reads the ceiling of google/gemini-4-neon from the Budget table of
docs/STUDY2_FREEZE.md (170 USD); the deviation to 200 USD (branch study2, commit 3db247a) is a RELEASE item (C6).
The identity and licence texts live in ui/data/identity.py until the merge moves them into __about__.py.
README.md and REPRODUCIBILITY.md were not checked for paths (outside this package).

BLOCKS: none

NEXT: PI reviews the review pack; merge into the release happens in Phase 4 from the main checkout
```

| item | status | evidence |
|---|---|---|
| A1 | done | `tests/test_ui_round1.py::test_settings_store_is_its_own`, `test_import_takes_only_the_two_keys_provider_model_and_parallel`, `test_import_happens_once_and_never_over_own_values`, `test_no_import_without_a_1_0_0_store` |
| A2 | done | `tests/test_ui_round1.py::test_no_screen_shows_the_home_path`, `test_no_exported_file_shows_the_home_path` |
| A3 | done | `tests/test_ui_pages.py::test_stored_1_0_default_falls_back_to_runs`, `test_guarded_output_folder_is_refused` |
| B1 | done | `tests/test_ui_pages.py::test_about_texts_from_about_module`; screenshots/08_about.png |
| B2 | done | `tests/test_ui_pages.py::test_about_texts_from_about_module` |
| B3 | done | `tests/test_ui_data.py::test_ai_disclosure_is_the_registration_wording` |
| B4 | done | `tests/test_ui_pages.py::test_about_texts_from_about_module`, `tests/test_ui_data.py::test_about_identity_follows_the_house_standard` |
| B5 | done | `tests/test_ui_data.py::test_about_texts_come_from_the_sources`, `tests/test_ui_round1.py::test_no_exported_file_shows_the_home_path` |
| B6 | done | `tests/test_ui_data.py::test_about_identity_follows_the_house_standard`, `tests/test_ui_pages.py::test_about_texts_from_about_module` |
| B7 | done | `tests/test_ui_data.py::test_glance_tiles_never_show_a_sentence` |
| C1 | done | `tests/test_ui_data.py::test_study2_tiles_follow_the_registration_record_and_the_run` (six states), `test_study2b_record_form_is_read_too`; screenshots/06_study2.png |
| C2 | done | `tests/test_ui_data.py::test_study2_models_table_money_and_names`; screenshots/06_study2.png |
| C3 | done | `tests/test_ui_round1.py::test_mismatched_content_is_readable_without_colour` |
| C4 | done | `tests/test_ui_round1.py::test_mismatched_content_is_readable_without_colour` |
| C5 | done | `tests/test_ui_data.py::test_primary_family_is_the_registered_one` |
| C6 | RELEASE | UI_MERGE_NOTES.md Section 7 item 1 |
| D1 | done | `tests/test_ui_data.py::test_rail_line_keeps_only_the_next_action` |
| D2 | done | `tests/test_ui_data.py::test_one_rule_for_every_tick`; rule in DECISIONS_LOG 26 |
| D3 | done | `tests/test_ui_pages.py::test_model_field_shows_the_real_choice`, `tests/test_ui_round1.py::test_every_dropdown_has_the_chevron` |
| D4 | done | `tests/test_ui_pages.py::test_model_field_shows_the_real_choice` |
| D5 | done | `tests/test_ui_round1.py::test_run_screen_without_a_model_and_without_a_ceiling` |
| D6 | done | `tests/test_ui_round1.py::test_run_screen_without_a_model_and_without_a_ceiling` |
| D7 | done | `tests/test_ui_round1.py::test_run_screen_without_a_model_and_without_a_ceiling` |
| D8 | done | `tests/test_ui_round1.py::test_setup_hero_sentence` |
| D9 | done | `tests/test_ui_round1.py::test_run_screen_without_a_model_and_without_a_ceiling`; screenshots/05_run_idle.png |
| D10 | done | `tests/test_ui_round1.py::test_prompts_side_column_stays_in_view` |
| D11 | done | `tests/test_ui_round1.py::test_prompts_screen_marks_boundary_sentences_and_has_the_legend` |
| D12 | done | `tests/test_ui_data.py::test_coding_text_in_the_words_of_the_registration` |
| D12a | done | `tests/test_ui_data.py::test_tags_are_the_registered_category_names` |
| D12b | done | `tests/test_ui_data.py::test_legend_lines_come_from_the_coding_rules` |
| D12c | done | `tests/test_ui_data.py::test_every_boundary_sentence_is_marked`; screenshots/04_prompts_germany_s2xl_boundary_marks.png |
| D13 | done | `tests/test_ui_round1.py::test_buttons_take_focus_from_the_keyboard_only` |
| D14 | done | `tests/test_ui_round1.py::test_buttons_take_focus_from_the_keyboard_only` |
| D15 | done | `tests/test_ui_round1.py::test_titles_resolve_to_source_serif_semibold` |
| D16 | done | `tests/test_ui_round1.py::test_run_screen_without_a_model_and_without_a_ceiling`, `tests/test_ui_data.py::test_study2_models_table_money_and_names` |
| D17 | done | `tests/test_ui_round1.py::test_one_top_level_window_after_every_screen` |
| E1 | done (RELEASE part recorded) | `tests/test_ui_request_body.py::test_request_body_unchanged_against_v1_1_0_rc5_for_every_model`, `test_study2_request_body_unchanged_against_v1_1_0_rc5`; v1.1.0-s2b3 in UI_MERGE_NOTES.md Section 7 item 2 |
| E2 | done | `tests/test_ui_round1.py::test_cost_summary_downloads_next_to_the_log`; OUTPUT_INVENTORY.md R2 |
| E3 | done | `tests/test_ui_round1.py::test_practice_run_is_labelled_on_run_and_results`, `tests/test_ui_data.py::test_practice_folder_is_labelled_everywhere`; screenshots/15_run_practice_in_progress.png |
| E4 | done (RELEASE part recorded) | UI_MERGE_NOTES.md Sections 6 and 7 |
| F | done | docs/ui/review/ui_review_round1_20261129_1228.zip (20.5 MB, not committed) |
