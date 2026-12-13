# Interface redesign: what the main branch must add at merge time

Branch `ui-refresh`, from `v1.1.0-rc5` (`cf77fbc`). This package changed no file outside its list (specification Section 2 item 3); everything below is for the PI to apply in Phase 4 from the main checkout.

## 1. Dependencies

`requirements-ui.txt` holds the two new dependencies (pinned). At merge, add them to `requirements.txt` and their resolved set to `requirements.lock`:

| package | version | why | brought in |
|---|---|---|---|
| `openpyxl` | 3.1.5 | Excel workbooks (tables, "Download all results", bundle) | `et_xmlfile==2.0.0` |
| `python-docx` | 1.2.0 | Word report | `lxml==6.2.0` |

`pyflakes` was installed in the worktree's `.venv` for linting only; it is not a dependency.

## 2. Font licences

Bundled under `ui/fonts/`, each folder with its licence file (SIL Open Font Licence 1.1): Inter 4.1 (`ui/fonts/Inter/LICENSE.txt`), Source Serif 4 version 4.005 (`ui/fonts/SourceSerif4/LICENSE.md`, Reserved Font Name "Source"), JetBrains Mono 2.304 (`ui/fonts/JetBrainsMono/OFL.txt`). Suggested additions:

- `README.md`, licence section: "The interface bundles the fonts Inter, Source Serif 4 and JetBrains Mono under the SIL Open Font Licence 1.1; their licence files are in `ui/fonts/`. The MIT licence of Emometria does not cover them."
- `DATA_NOTICE.md` or a `NOTICE` file: the same sentence, if the PI wants third-party terms in one place.

## 3. README lines

- Under "Run the desktop app" (`python app.py`, unchanged): "The window has a navigation rail with seven screens: Setup, Prompts, Run, Results, Study 2, Export and About. Choose how to start on the Setup screen (explore the published results, practice without spending, or a new paid run with a spending ceiling)."
- New: "Download the whole project: `python export_bundle.py --scope study1 --out <folder>` (scopes: `study1`, `latest-run`, `study2`, `all`). The zip holds the raw answers, every table (Excel and CSV), every chart (PNG, SVG, PDF), a report (PDF, Word), the prompts as sent, a run record and SHA-256 checksums."
- New: "Screenshots for review: `python tools/ui_screenshots.py --results-dir <archive>` (offscreen; nothing is sent anywhere)."
- Repository layout: replace the `app.py` line ("PySide6 desktop GUI") by "thin entry point of the desktop app; screens in `ui/`", and add `ui/`, `export_bundle.py`, `tools/ui_screenshots.py`, `requirements-ui.txt`.
- Tests: "The interface tests run offscreen: `QT_QPA_PLATFORM=offscreen python -m pytest tests/test_ui_*.py`."

## 4. CHANGELOG lines (1.1.0)

- Interface redesign: navigation rail with step states and a run card, seven screens in the colours of the logo, plain-language progress, money and failure messages (docs/ui/UI_REDESIGN_SPEC.md version 3).
- Spending ceiling for paid runs from the interface: the run pauses by itself at 90 percent; cost from the usage each response returns and the model's price; unknown price disables paid runs.
- Every 1.0.0 report, chart and table in six Results tabs, each downloadable (charts PNG 300 dpi, SVG, PDF; tables Excel, CSV; reports PDF, Word, text, JSON); "Download all results"; the project bundle (`export_bundle.py`).
- Prompt sets: archived prompts are read only; edits go to `prompt_sets/<name>/`.
- Fix: the default folder for new runs is `runs/` (the old default `results/` is refused by the archive guard).
- Fix: the Study 1 runner sends sampling settings in the form the pinned Anthropic SDK accepts (through `study2_providers`), with an unchanged request body.

## 5. Files changed outside `ui/`

| file | change |
|---|---|
| `app.py` | rewritten as the thin entry point (application, fonts, theme, main window); the 1.0.0 names `LogBridge`, `ApiWorker`, `WorkItem`, `WorkResult` and `MainWindow` stay importable (`MainWindow._run_experiment` is the run engine's loop, guard first) |
| `run_experiment.py` | Section 10 item 2 only: `anthropic_request_body`, `anthropic_request_kwargs`; `_call_anthropic` uses them |
| new | `export_bundle.py`, `tools/ui_screenshots.py`, `requirements-ui.txt`, `tests/test_ui_data.py`, `tests/test_ui_pages.py`, `tests/test_ui_export.py`, `tests/test_ui_shell.py`, `docs/ui/*` |

No other existing file was changed (check: `git diff --stat v1.1.0-rc5 -- . ':!ui' ':!docs/ui' ':!tests/test_ui_*'`).

## 6. Decided by the PI (UI corrections, round 1, item E4)

1. `.gitignore`: add `runs/`, `prompt_sets/` and `visuals/`. Decided: yes, at the merge.
2. `study2_config.py`: an Anthropic API version for the Study 1 default model `claude-opus-4-6`. Decided: at the merge, after both studies (Study 2 and Study 2b) are complete, with one live check approved by the PI at that time. No live call was made in this package. Status, 13 December 2026: waits for the PI's word. Applied, 13 December 2026 (W1_007, PI approval of one paid call): `study2_config.STUDY1_ANTHROPIC_VERSIONS` gives `claude-opus-4-6` the version `2023-06-01`, and `run_experiment.anthropic_request_kwargs` sends it. The check passed: one live call through the Study 1 runner on 13 December 2026, approved by the PI: one scenario (Germany, condition 1, item 0), body `max_tokens` 16 and `temperature` 0, header `anthropic-version: 2023-06-01`; HTTP 200, stop reason `end_turn`, answer `sadness` (a valid label), 103 input and 5 output tokens, no cache tokens, 0.00064 USD at 5 and 25 USD per million tokens. `study2_config.py` left the byte-identity test against `v1.1.0-s2b2` for a test that keeps every byte of that file and allows only the appended block; `study2_providers.py` stays under the identity test.
3. `docs/ARCHITECTURE.md`: replace the `app.py` row; add `ui/` and `export_bundle.py`. Decided: yes, at the merge.
4. The settings store: replaced by item A1. The interface has its own store (QSettings "Emometria"/"Emometria 1.1"); on the first start it imports from the 1.0.0 store ("Emometria"/"Emometria") only the two API keys, the provider, the OpenRouter model and the number of parallel requests, never a folder, and it never writes to the 1.0.0 store (`ui/settings.py`, `import_from_1_0_0`). PI decision, 13 December 2026: closed; the settings store works as described. Covered by tests/test_ui_round1.py (test_settings_store_is_its_own, test_import_takes_only_the_two_keys_provider_model_and_parallel, test_import_happens_once_and_never_over_own_values, test_no_import_without_a_1_0_0_store).
5. `docs/ui/screenshots/full/` stays uncommitted review material. Decided: agreed.
6. A `NOTICE` file at the repository root for the bundled font licences (Inter, Source Serif 4, JetBrains Mono: SIL Open Font License 1.1, licence texts in `ui/fonts/*/`). Decided: added at the merge.

## 7. RELEASE items (recorded, not built in this package)

1. C6: a Study 2b view on the Study 2 screen; the ceiling in force where a recorded deviation changed it (study2 branch commit 3db247a records the google/gemini-4-neon ceiling deviation to 200 USD; the screen reads the Budget table of docs/STUDY2_FREEZE.md and shows 170 USD until the deviation record is read); the Results views of Study 2 and Study 2b. Done, 13 December 2026 (release-ui, W2_002 B1 to B6): both closed studies read complete from their tracked records behind one switch; the ceilings in force with the deviation named (Study 2: docs/DEVIATIONS.md; Study 2b: D2 and D4 of docs/STUDY2B_DEVIATIONS.md); the Results views of Study 2 and Study 2b in the house standard.
2. E1: the request-body test (`tests/test_ui_request_body.py`) runs against tag v1.1.0-s2b3 at the merge, as it runs against v1.1.0-rc5 now (change `TAG`).
3. E4: "Explore the published results" needs the Study 1 archive (`results/`); the release must state where the archive is obtained (README and the Setup screen text). Interface part done, 13 December 2026 (release-ui, W2_002 C3): without the archive, Setup names results.zip on the release page of version 1.1.0 and the folder results/.
4. B1 to B6: the identity, academic context, AI disclosure, registrations and licence texts live in `ui/data/identity.py` because `__about__.py` is outside this package; at the merge they move into `__about__.py` (and `CITATION.cff` gets the ORCID iD and version 1.1.0). The About screen then reads them from there. Done, 13 December 2026 (release-ui, W2_002 C1): the texts are in __about__.py; ui/data/identity.py only re-exports them; the AI assistance covers both studies in the words of the registrations (Study 2 lines 21 and 27; Study 2b line 28). CITATION.cff is outside the interface paths.
5. B5: the citation ends after the repository URL; when the software DOI exists, set `SOFTWARE_DOI` in `ui/data/about.py` (or `doi` in `CITATION.cff`) and the same citation is used by About, Export and README.pdf. Changed, 13 December 2026 (release-ui, W2_002 C2): the one place is the doi field of CITATION.cff; SOFTWARE_DOI was removed from ui/data/about.py.
6. A2: README.md and REPRODUCIBILITY.md are outside this package; any absolute path in them is for the merge to check.
7. Round 2, C10: intervals on bars of plain accuracy. The reference implementation (tools/study1_reference.py) gives intervals for contrasts only and is frozen with the studies. The release decides whether to extend it; until then accuracy bars state n and carry no interval. PI decision, 13 December 2026: plain-accuracy bars carry no interval in 1.1.0, because the frozen reference gives intervals for contrasts only.
8. Round 2, A5: statistical_analysis.py rounds every p-value (and Q, z, chi-square) to fixed decimals before it returns. To keep the exact p in the workbook, the release would return unrounded values from statistical_analysis.py (a change to a 1.0.0 module, for the release to decide); the interface already shows "< 0.0001" below 0.0001. PI decision, 13 December 2026: statistical_analysis.py stays unchanged, because it reproduces the outputs of the dissertation.
9. Round 2, house standard version 4: the 1.0.0 figure files written by visualize_results.py, statistical_visualization.py and compare_models.py (Results, "1.0 figure files") keep their own colours and wording; they are outside this package. The release decides whether to restyle them or to drop them in favour of the charts of the Results screen. PI decision, 13 December 2026: the 1.0.0 figure files stay as the historical figures of the dissertation and are labelled so in the interface (Results: "Save the historical 1.0 figure files", with the line "Historical figures of the dissertation: Emometria 1.0.0 drew them in its own style, kept unchanged"; Setup, Advanced: "Folder for the historical 1.0 figure files"; release-ui, W2_002 item C6).
10. Round 3, A3: analysis_study2/STUDY1_REPRODUCTION.md prints the pooled C3 minus C2 cluster-swap p as 0.0050. It is a permutation p-value, (1 + 100) / (19,999 + 1) = 101 / 20,000 = 0.00505 exactly (tools/study1_reference.py, 19,999 assignments, 100 exceedances, seed 42). The release prints it as 0.00505 there as well (house standard version 5, Section 3), as the interface, the charts, the reports and the workbook now do.
11. Round 3, D1: the Word reports name Source Serif 4 and Inter; a reader without these fonts gets Word's fallback. The release may embed the fonts or ship them with the bundle (licence: SIL Open Font License 1.1, NOTICE at the merge).


## 8. Decided by the PI on 13 December 2026 (work order W2_003)

1. prompts/study2/PROMPT_MANIFEST.json is published byte for byte, with the absolute path in `decisions_file`: the file is attached to both OSF registrations, no code reads that value, and the registered freeze requires the history unchanged. The home-folder check of the bundle (`export_bundle.redaction_problems`) allows exactly this file, by its registered sha256 (`FROZEN_HOME_PATH_FILES`); every other file is checked as before (test `test_bundle_of_a_closed_study_on_the_computer_of_the_manifest`).
2. The repository URL is written with a capital E (`__about__.REPOSITORY`, the About mock-up); the citation takes it from CITATION.cff of main.
3. The provider's billed amount is shown only where it differs from the runner's count by one cent or more, on the unrounded values; google/gemini-4-neon (165.555 against 165.55) shows the spend only.
4. The scenario table cards show the registered SCENARIO_TABLE.md word for word, and their subtitle says so.
