# Release 1.1.0: code changes since the Study 2 freeze

Every code, prompt, data or requirements file that differs on `main` from tag `v1.1.0-rc5` (the code of every Study 2 research call), with the commit, the reason and the effect on any result. `tests/test_study2b.py::test_only_the_listed_code_files_differ_from_rc5` reads the table below and fails on any changed, added or deleted file that it does not name; an entry ending in `/` covers a folder, an entry with `*` a file pattern. No prompt or data file differs from `v1.1.0-rc5`, and no file was deleted (both checked by tests).

Evidence named in the last column:

- **E1**: `tests/test_ui_request_body.py`: the request body of every Study 1 and Study 2 model, context and condition is byte-identical to tag `v1.1.0-s2b3` (Study 1 runner and Study 2 providers).
- **E2**: `tests/test_study2b_request_body.py`: the request body, headers and read timeout of every Study 2b model and arm, for both Study 2b study ids and every output limit, are byte-identical to tag `v1.1.0-s2b2`.
- **E3**: `tests/test_release_reproduction.py`: the registered tables of S2-2026 and S2B-2026 (including the reasoning contrast) are recomputed from the records with the code of `main` and are byte-identical to `analysis_study2/`, apart from the group headings of `SCENARIO_TABLE.md` (Study 2b merge note 5).
- **E4**: `tests/test_study2b.py::test_runner_provider_and_configuration_identical_to_the_pilot_tag`: `study2_providers.py` and `study2_config.py` are byte-identical to `v1.1.0-s2b2`; `test_study2_config_lines_untouched`: every line of the `v1.1.0-rc5` configuration is unchanged.
- **E5**: `tests/test_release_freeze.py`: a live run of each closed study id is refused on this code.

| path | commits | reason | effect on any result |
|---|---|---|---|
| `__about__.py` | 927aa82, ed36895 | version string 1.1.0 (Study 2 release commit; the Study 2b merge kept 1.1.0) | none: the version is written into new run manifests only |
| `__about__.py` | 98711ab, e4e351e | interface release items B1 to B6 and C1: the identity texts (affiliation, ORCID, degree, academic context, AI disclosure, registrations, licences) moved here from `ui/data/identity.py`; repository URL `rozitech-mba/Emometria`; dashes removed | none: texts shown in the interface and the exports; no request, record or result reads them |
| `app.py` | 7383bba | interface redesign (branch ui-refresh): thin entry point of the desktop app | none: no request, record or result changes (E1) |
| `ui/` | ui-refresh, merged in feb7c84; release-ui (18805f8, 98711ab, 61fda42, e4e351e), merged in 1c9fc88 | interface redesign: the screens, widgets, charts, reports, settings store and run engine; at the release: the closed Studies 2 and 2b read from the tracked records, the Studies screen with Study 2b, the ceilings in force, the Results views of both studies, fonts embedded in the Word report, the archive hint on Setup | none: the run engine sends the 1.0.0 request (E1); the screens read the committed tables (the scenario tables word for word) |
| `export_bundle.py` | e46380c, 96460a8, df8a9fa, 1ece78c | interface redesign: the project bundle | none: reads records and tables, writes a zip |
| `export_bundle.py` | 18805f8, 98711ab, e4e351e | release-ui: the Study 2 and Study 2b outputs and report blocks from the tracked tables; the redaction check allows `prompts/study2/PROMPT_MANIFEST.json` by its registered sha256 (home-folder rule only; keys and the application folder still checked) | none: reads records and tables, writes a zip |
| `tools/ui_screenshots.py` | 0a9dd61, 34ef123, e46380c, 96460a8, 3d1547f | interface redesign: offscreen screenshots for review | none |
| `tools/ui_screenshots.py` | 98711ab | release item C5: uses only the repository it runs in (its `results/`, `EMOMETRIA_STUDY2_RUNS` or its ignored `study2_runs/`); no longer reads the MAIN_CHECKOUT line of docs/ui/UI_STATE.md; option `--study-checks` | none |
| `tests/test_ui_*` | ui-refresh, merged in feb7c84; 7ef98fd; 9b15fc9; release-ui, merged in 1c9fc88 | interface tests, including `tests/test_ui_release.py`; the request-body test runs against `v1.1.0-s2b3` (UI merge note line 62); the archive is read from this repository only | none |
| `run_experiment.py` | e3aa324 | interface redesign, CP1 reply Section 10 item 2: the Study 1 runner sends sampling through `study2_providers` in the form the pinned Anthropic SDK accepts | none: the request body is unchanged (E1) |
| `run_experiment.py` | W1_004 | the usage examples of the module docstring write to `./runs` (the archive guard refuses `./results`); comments only | none: no code changes |
| `requirements.txt` | 685d289 | UI merge note line 7: openpyxl 3.1.5 and python-docx 1.2.0 for the interface | none: no package of the studies changes version |
| `requirements.txt` | W1_006 | fonttools 4.69.1 listed directly (at the version of `requirements.lock`): `ui/reports.py` imports it to embed the fonts in the Word report | none |
| `requirements.lock` | 685d289 | UI merge note line 7: openpyxl 3.1.5, et_xmlfile 2.0.0, python-docx 1.2.0, lxml 6.2.0 added; every other line unchanged | none |
| `requirements-ui.txt` | ui-refresh, merged in feb7c84 | the two interface dependencies (openpyxl 3.1.5, python-docx 1.2.0), kept beside `requirements.txt`, which lists them too | none |
| `run_study2.py` | faa249c, 9a9638a | Study 2b support (freeze tags s2b1 and s2b2): study ids, arms, output limits, Study 2b guards | none for Study 2: its requests are unchanged (E1) and its tables reproduce (E3). New run manifests of any study list the new options (`arm`, `output_limit`, `arm_high_size`) among the arguments of each invocation; the archived records are unchanged |
| `run_study2.py` | 3545669, 9b38816, 6298d0d, 2afd523 | Study 2b merge notes 1 (pause text at the last rung), 2 (help text of `--output-limit`), 4 (budget per model and arm), 6 (freeze check allows `tools/independent_check_s2b/` and `tools/ops_s2b/`) | none on any request, archived record or result (E2, E3). In a new run the budget is counted per model and arm and the last-rung pause has the new text, so its pause events can differ from what rc5 would have written |
| `study2_config.py` | faa249c, 9a9638a | Study 2b models and settings appended in their own table | none: every Study 2 line unchanged; identical to `v1.1.0-s2b2` (E4) |
| `study2_providers.py` | faa249c, 9a9638a | Study 2b reasoning settings and read timeout | none on any request: Study 2 requests unchanged (E1); identical to `v1.1.0-s2b2` (E4). New records of Anthropic models carry `usage.reasoning_tokens` when the response reports it (rc5 always wrote `None`), in Study 2 as well; the archived records and the cost estimates are unchanged |
| `study2_analysis.py` | 54c24a4 | Study 2b merge note 5: the scenario table names the run in each heading | none: headings only; every number reproduces (E3) |
| `study2_analysis.py` | 87c8399 | UI merge note line 70: `STUDY1_REPRODUCTION.md` prints the permutation p as 0.00505 (was rounded to 0.0050) | none: one printed line; `STUDY1_REPRODUCTION.json` unchanged, `reproduce-study1 --check` passes |
| `study2_figures.py` | c341003 | Study 2 Phase 3: the forest-plot legend names all four contrasts | none: presentation only, no number changes |
| `study2_guard.py` | 505066b | Study 2 release dry run: a protected folder that is a symlink is refused | none: refuses writes; reads nothing new |
| `study2b_analyse.py` | faa249c | Study 2b analysis entry point (runs the unchanged Study 2 analysis on S2B-2026) | produces the Study 2b tables (E3) |
| `study2b_guard.py` | faa249c, 9a9638a | Study 2b rules for the runner and the analysis | none for Study 2 |
| `study2b_reasoning_contrast.py` | 9a9638a, a3b5b5f | Study 2b reasoning contrast (protocol Section 3.3) | produces the reasoning-contrast tables (E3) |
| `tools/s2b_pilot_summary.py` | faa249c, 9a9638a | Study 2b pilot summary | none: pilot only |
| `tools/study2_run_report.py` | ad7cc7b | Study 2 run report and invalid-reply table | none: reads records |
| `tools/study2_run_report.py` | W1_005 | the Study 2b path: model and arm entry of each run, decoding at the frozen output limit, ceilings from the manifest; the invalid-reply table of S2B-2026; `--runs-root`; `--report` optional and refused for Study 2b | none: reads records; the Study 2 run report and table regenerate byte for byte |
| `tools/study2_result_notes.py` | c341003 | Study 2 deviations and validity next to the results | none: reads `results.json` |
| `tools/study2_valid_pairs.py` | 8d0c220 | Study 2 exploratory valid-pairs table (CP3 reply item B) | exploratory, not registered; registered results unchanged |
| `tools/build_independent_check.py` | c341003 | Study 2 redaction test and record package | none: reads and packages |
| `tools/build_public_package.py` | W1_003 | public copy of a record package: the home-folder prefix written as `~` in `run_manifest.json` and `events.jsonl` only, both SHA256 lists (DATA_NOTICE.md) | none: reads a package, writes a copy; record files untouched |
| `tools/build_results_zip.py` | W1_004 | the Study 1 archive as a release asset: `results.zip` from the 72 result files of `study1_manifest.json` only, checked against it, deterministic | none: reads the archive, writes a zip |
| `tools/independent_check/compare.py` | ccc3026 | Study 2 independent check, PI's script, copied unchanged | none |
| `tools/independent_check/load.py` | ccc3026 | as above | none |
| `tools/independent_check/primary.py` | ccc3026 | as above | none |
| `tools/independent_check_s2b/` | 2afd523 | Study 2b merge note 6: scripts of the Study 2b independent check, copied unchanged | none |
| `tools/ops_s2b/` | 2afd523, d774445 | Study 2b merge notes 6 and 7: operations scripts of the Study 2b runs (launcher with the home path written as `~`) | none: records of how the runs were operated |
| `tests/test_study2_analysis.py` | 54c24a4 | expected scenario-table heading of note 5 | none |
| `tests/test_study2_runner.py` | 505066b | symlink test of the archive guard; git test skips outside a checkout | none |
| `tests/test_study2_tools.py` | c341003, 8d0c220, W1_005 | tests of the Study 2 post-collection tools and of the Study 2b path of the run-report tool | none |
| `tests/test_study2b.py` | faa249c, 9a9638a, a3b5b5f, 3545669, 84b68a3, 6298d0d, 2afd523, and the release freeze tests | Study 2b tests; merge notes 1, 3, 4, 6; the permanent identity test and this list check (W1_003) | none |
| `tests/test_study2b_request_body.py` | W1_003 | E2 | none |
| `tests/test_release_freeze.py` | W1_003 | E5 | none |
| `tests/test_release_reproduction.py` | W1_003 | E3 | none |
| `study2_guard.py` | Codex review | the archive guard compares by filesystem identity as well: a case variant of a protected folder (on a case-insensitive disk) and a link to it under another name are refused | none: refuses writes |
| `run_study2.py` | Codex review | the guard is applied to the resolved study, run and records folders, not only to the runs root | none: refuses writes |
| `run_experiment.py` | Codex review | the guard is applied to the model folder itself | none: refuses writes |
| `tests/test_release_guard.py` | Codex review | tests of the guard by filesystem identity and on the final destinations | none |
| `run_study2.py` | Codex review | study and run ids must be one plain folder name; in live mode a different spelling of a closed study id is refused, and a study id without a registered freeze file is refused | none: refuses runs; the closed studies' ids are unchanged |
| `export_bundle.py` | Codex review | the run record and the workbook of a closed-study bundle name that study's own runs (model, arm, role, frozen decoding) from its registered `conditions.csv`, not the Study 2 configurations | none: metadata of the bundle only |
| `tests/test_release_exports.py` | Codex review | tests of the closed-study bundle metadata against the run manifests | none |
| `tools/study2_run_report.py`, `tools/build_independent_check.py` | Codex review | no success on missing inputs: the run report refuses an empty records root and reports every cell the run manifest planned but has no record file; the package builder refuses without run manifests or without `results.json` | none: the Study 2 and Study 2b outputs regenerate byte for byte |
| `tools/build_public_package.py`, `tools/build_results_zip.py` | Codex review | the public copy is refused if any absolute home-folder path of any user remains (not only the builder's); both tools check every input first and replace the destination only after a complete build | none: both assets rebuild byte for byte |
| `run_study2.py` | Codex review | a live run needs a finite positive `--budget-ceiling` (infinity and NaN are refused); each paid retry of the end-of-cell pass is checked against the 90 percent rule before and after the call, as every other call is | none: refuses runs or pauses earlier; the requests and records of a run are unchanged |
| `run_study2.py` | Codex review | the freeze check counts untracked (not ignored) code, prompt, data and requirements files as changes; the freeze tag must be a tag name (`refs/tags/`), not a revision expression; a live run reads data only from `data/`, whose files the check compares with the tag | none: refuses runs; the closed runs read `data/` and their tags resolve as before |
| `tests/test_release_freeze.py`, `tests/test_study2_runner.py`, `tests/test_study2b.py` | Codex review | tests of the freeze check on untracked files, tag names and the data folder; the live fixtures name their data folder | none |
| `tests/test_release_runner_requests.py` | Codex review | the requests run_study2.py sends for each closed Study 2b run (fake transport) are compared with the registered records: body, request hash, API-version headers and read timeout | none |
| `tests/test_study2_tools.py` | Codex review | three assertions made exact: the bearer token and the API key are detected each in its own file; each checksum line is matched with its member's name and bytes; the valid-pairs CSV is checked for its exploratory label on the first line | none |
| `run_experiment.py` | Codex review | the Study 1 command-line runner refuses to continue (or rerun the invalid items of) a practice file with paid calls, and a paid file with a dry run | none: refuses runs; the request is unchanged |
| `ui/` (Results screen, `ui/charts/export.py`) | Codex review | "Download all results" of Study 2 or Study 2b uses the study's own exporter (tables, workbook, charts) instead of reporting that there are no results | none: reads the committed tables |
| `tests/test_release_ui_downloads.py` | Codex review | tests of the interface downloads of the closed studies | none |
| `ui/` (`ui/charts/study2.py`) | Codex review | the Study 2b reasoning cards and their downloads show, beside each estimate, the reasoning uptake and the replicate agreement of each arm and the protocol's marks, from the registered table | none: reads the committed tables |
| `ui/` (`ui/data/study2.py`, `ui/charts/study2.py`) | Codex review | the scenario table is shown word for word with one added line under each section that names its run and arm (from the committed `results.json`, in the order the analysis writes the sections); the reproduction test checks that each named run is the run recomputed in that section | none: the registered file is unchanged |
| `export_bundle.py` | Codex review | the Study 1 prompts of a bundle are the 12 archive prompts of the repository, each checked against `study1_manifest.json`, never the active (possibly edited) set; for a new run the active set goes to `prompts/active_set/` with a note that a run keeps no copy of its prompts; a closed-study bundle carries only its own built prompts | none: what a bundle contains, not any request or result |
