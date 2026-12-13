# Emometria 1.1 interface redesign: work package

Version 3, 28 November 2026 (version 2 added Section 5A, the output inventory; version 3 adds Section 4.3, progress indication, and the updated `Sidebar` and `Main` mock-ups). Owner: Rozi Qzamil (PI). This file is the complete specification. Read it fully before the first change. It is written so that you do not need to ask anything; where a choice is not fixed here, decide, apply, and record one line in `docs/ui/DECISIONS_LOG.md`.

## 1. Goal

Replace the single-window layout of the desktop application (`app.py`, PySide6) with the approved design: a fixed navigation rail and seven screens (Setup, Prompts, Run, Results, Study 2, Export, About), in the colours of the logo, with clear reporting of progress, money and failures, with publication-quality charts, and with downloads at three levels: one chart or table, all results, and the whole project as one file.

Every function that exists in 1.0.0 stays available. No computed research number changes.

## 2. Boundaries that protect Study 2 (absolute)

Study 2 is being registered and run from branch `study2` in the main checkout by another agent. Nothing in this package may disturb it.

1. Work only in the worktree and branch created in Section 3. Never edit, stage, commit, checkout or reset anything in the main checkout. Never touch branches `main` or `study2`. Never merge, rebase, tag or push. Never rewrite history.
2. Never modify these paths: `run_study2.py`, `study2_*.py`, `tools/study1_reference.py`, `tools/partition_agreement.py`, `tools/pilot_summary.py`, `tools/output_limit_probe.py`, `prompt_audit.py`, `build_study2_prompts.py`, `prompts/`, `data/`, `results/`, `primary_run_data/`, `appendix_d_probe/`, `dissertation_ch4_export/`, `study2_runs/`, `analysis_study2/`, `study1_manifest.json`, `docs/` outside `docs/ui/`, `tests/conftest.py` and the existing test files, `README.md`, `REPRODUCIBILITY.md`, `CHANGELOG.md`, `DATA_NOTICE.md`, `CITATION.cff`, `requirements.txt`, `requirements.lock`, `__about__.py`, `.gitignore`, `config.py`. You may import from them and read them.
3. Files you may change: `app.py`; `run_experiment.py` only for item 2 of Section 10. Everything else is new files: the package `ui/`, `export_bundle.py`, `tools/ui_screenshots.py`, `tests/test_ui_*.py`, `requirements-ui.txt`, `docs/ui/*`.
4. No paid API call, ever. No live call of any kind in this package. Development and tests are offline: archived results, dry run, fixtures. Tests run with the existing socket guard.
5. The archive guard (`study2_guard.py`) stays in force and is never weakened. The interface must not offer any action that writes into a guarded folder.
6. A secret found anywhere, a need to change a file outside item 3, or a change that would alter a computed number: stop and report.

## 3. Setup

Run from the main repository folder, without changing its working tree:

```
git fetch --tags 2>/dev/null || true
BASE=$(git tag --list 'v1.1.0-rc*' --sort=-v:refname | head -n 1)
git worktree add ../emometria-ui -b ui-refresh "$BASE"
```

Then work only inside `../emometria-ui`. Record `BASE`, its commit id and the worktree path at the top of `docs/ui/UI_STATE.md`. Create `.venv` inside the worktree from `requirements.txt` plus `requirements-ui.txt`.

The package archive `emometria_ui_package*.zip` is in the root of the main repository folder (take the newest if there are several). Extract it into the worktree so that this file is `docs/ui/UI_REDESIGN_SPEC.md` and the mock-ups are under `docs/ui/mockups/`. Do not commit the zip.

`results/` (the 72 Study 1 record files) is untracked and exists only in the main checkout. Read it from there by absolute path, recorded as `MAIN_CHECKOUT` in `docs/ui/UI_STATE.md`; never copy it into git. The application itself finds results through its settings (Section 6.4), not through this constant.

Commits: branch `ui-refresh` only, explicit file lists (never `git add .` or `-A`), one commit per finished section of Section 12. Before every commit run `git -C . rev-parse --abbrev-ref HEAD` and continue only if it prints `ui-refresh`.

## 4. Design reference

`docs/ui/mockups/` holds the approved screens as HTML with inline styles: `Setup`, `Prompts`, `Main` (the Run screen), `Results`, `Study2`, `Export`, `About`, and `Sidebar` (the navigation rail shared by all). They are a visual and textual reference, not code to run: the custom tags and the `/_blob/...` image address belong to the design tool. Read each file for exact colours, sizes, spacing, order and wording; the `renderVals()` block at the end of each file holds the sample data and the colour logic for states.

Reproduce layout, hierarchy, colours, type and wording faithfully in Qt. Where Qt cannot do something exactly (for example a CSS gradient), choose the closest result and note it in the decisions log. Numbers shown in the mock-ups are samples or archive values; the application always computes or reads its numbers (Section 6), and never hard-codes a result.

Logo: `docs/ui/assets/emometria_logo.png` (full logo) and `docs/ui/assets/emometria_mark.png` (mark only, transparent background). Copy them into `ui/assets/`.

### 4.1 Tokens (single source: `ui/tokens.py`, used to generate the Qt style sheet)

| token | value | use |
|---|---|---|
| ink | `#041E42` | navigation rail, dark hero bands, headings |
| primary | `#08376F` | primary outline buttons, links, "done", positive effects |
| primary-soft | `#EAF0F8` | content tint, done cells |
| accent | `#F07833` | the one main action per screen, active step marker, "running", negative effects |
| accent-soft | `#FDE7D8` | cue tint, running cells, paid mode |
| accent-text | `#7A3208` on accent-soft, `#B84E15` on white | text in orange areas (contrast) |
| accent-on-dark | `#F4A16D` | orange text on ink |
| ground | `#F3F5F8` | window background |
| card | `#FFFFFF` with border `#E1E6EE`, radius 16, soft shadow | panels |
| line | `#C3CDDD` (controls), `#E6EAF1` (hairlines) | borders |
| text | `#14233B`; muted `#51607A` | body text |
| neutral-soft | `#F1F3F7` | wrapper tint, queued cells |
| ramp C1 to C4 | `#AFC3E0`, `#7C9CCB`, `#3F6AA8`, `#08376F` | ordered conditions in charts |

Text on the accent colour is always ink, never white. No other colours are introduced. All colours come from the tokens module; no colour literal remains in `app.py` or in any widget.

Type: headings and large figures in Source Serif 4 (semibold); interface text in Inter; identifiers, file names and numbers in tables in JetBrains Mono. Bundle the three families (SIL Open Font Licence) under `ui/fonts/` with their licence files and load them with `QFontDatabase`; if a font file cannot be obtained, fall back to Georgia, the system sans and the system monospace, and say so in the report. Sizes as in the mock-ups (screen title 36, card title 21, body 14 to 14.5, small 12.5).

Icons: simple line icons as SVG files under `ui/icons/`, drawn in the style of the mock-ups (2 px stroke, round caps). Flags: six accurate SVG files under `ui/flags/` (United States, Germany, United Arab Emirates, Ethiopia, India, Mexico), shown at 3:2 with a hairline border. No emoji anywhere.

### 4.2 Shell

Minimum window 1180 x 760; default 1360 x 900. Left rail 232 px, fixed, ink background: logo tile and name; group "WORKFLOW" with six numbered steps in this order: 1 Setup, 2 Prompts, 3 Run, 4 Results, 5 Study 2, 6 Export; group "PLATFORM" with About; at the bottom the button "Download project" (opens Export) and the line about the locked archive. The active step has the filled orange number. Pages live in a `QStackedWidget`, each inside a scroll area. Keyboard: Ctrl+1 to Ctrl+6 switch steps; every control is reachable by Tab; every icon-only control has an accessible name and a tooltip.

### 4.3 Progress indication (the user always knows where they stand)

Three levels, as in the updated `Sidebar` and `Main` mock-ups.

1. Where am I in the workflow. Under the "WORKFLOW" label the rail shows a six-part bar and one sentence ("You are at step 3 of 6"). Each step has a state: done, in progress, to do, needs attention, or not needed. A done step shows a check mark after its name; a step in progress shows its percentage; a step that needs attention shows a short word such as "Key missing". States are never shown by colour alone. Definitions, computed from real state and never set by merely visiting a screen:
   - Setup is done when a start mode is chosen and, in live mode, a key works and a spending ceiling is set.
   - Prompts is done when the active prompt set is complete on disk and has no unsaved change.
   - Run is in progress while a run is active or paused (with its percentage), done when every planned cell of the latest run is complete, and "not needed" in the "Explore the published results" mode.
   - Results is done when the results of the selected source have been calculated and shown.
   - Study 2 shows its own state from the Study 2 files (not started, frozen, registered, running with percentage, analysed).
   - Export is done when a download was made after the latest change in the results.
   The sentence under the bar names the first step that is not done, and what it needs ("Next: set a spending ceiling in Setup").
2. Where is the run. While a run is active or paused, a run card is visible in the rail on every screen: state (in progress, paused and why), percentage, calls done of calls planned, spend of the ceiling, and the estimated time left; a click opens the Run screen. The Run screen shows the same plus the current cell ("Cell 11 of 24") and elapsed time. The time left is estimated from the measured pace of the last calls and is shown as "About 1 h 10 min left"; before enough calls have been made it says "Estimating". When a run ends, the card stays until dismissed and says what happened: finished (with counts and cost), paused at the ceiling, or stopped by the user, each with the next action.
3. Every other long task (calculating statistics, drawing the charts of a tab, building a download or the project bundle, testing keys) shows a bar with the step in words ("Building tables, 3 of 9") or, when the length cannot be known, an activity indicator with the step in words. Nothing runs silently for more than a second, and no screen appears frozen.

The window title also carries the run percentage while a run is active ("Emometria 1.1.0, run 44%").

## 5. What must keep working (1.0.0 functions)

Before changing anything, list every user-reachable function of 1.0.0 in `docs/ui/FEATURE_MAP.md` (from `app.py`: main window controls, `SettingsDialog`, `ModelSelectorDialog`, `VisualizeDialog`, `CompareModelsDialog`, `AboutDialog`, and every handler such as run, stop, analyse, visualize, statistical analysis, statistical plots, compare models, save prompts) with its place in the new interface. Nothing is dropped. The worker and signal mechanism (`ApiWorker`, `LogBridge`) and the calls into `run_experiment.py`, `analyse_results.py`, `visualize_results.py`, `statistical_analysis.py`, `statistical_visualization.py` and `compare_models.py` keep their behaviour. A test asserts that every function in the map is reachable in the new interface.

Structure: `app.py` becomes a thin entry point (application, fonts, theme, main window). Screens are modules under `ui/pages/`; shared widgets under `ui/widgets/`; data access for the screens under `ui/data/` (pure functions, no Qt, unit-tested). No framework and no new abstraction beyond that.

## 5A. Output inventory: every report, chart and table of 1.0.0 stays

1.0.0 produces many reports and figures. All of them remain, each in the new style, and each can be downloaded.

Inventory first. Before building the Results screen, write `docs/ui/OUTPUT_INVENTORY.md` by reading the code: one row for every output a user of 1.0.0 can obtain (report section, table, figure, file), with the module and function that produces it. The code is the authority; the list below is the minimum, and anything the code contains beyond it is added:

- Analyse Results (`analyse_results.py`): the analysis report with completeness, accuracy, validity rate, macro-F1, sentiment accuracy, confusion matrix, accuracy per emotion, error severity and token usage; the file `analysis_report.txt`.
- Visualize Results (`visualize_results.py`): seven figures: grouped accuracy, marginal gains, accuracy trend, confusion matrix per condition, error severity, accuracy per emotion, summary table; the choice of format (png, pdf, svg) and of the output folder.
- Statistical Analysis (`statistical_analysis.py`): the statistical report with bootstrap intervals of differences, Cohen's h, the normality check, Cochran's Q, the McNemar tests, the Page trend test and the Bonferroni correction; the file `statistical_report.txt` and its JSON form where one is written.
- Statistical Plots (`statistical_visualization.py`): five figures: forest plot, effect sizes, trend significance, omnibus summary, contrast detail.
- Compare Models (`compare_models.py`): the completeness grid, the cost summary, the rankings, the per-model analysis, model agreement, item difficulty, condition interaction, the best model per slot, the JSON report, and the figures accuracy grid, model by condition, enrichment gain, slope chart, slope chart by culture, marginal heatmap, agreement matrix, item difficulty and summary table.
- Every field of every dialog (settings, model selector, visualize, compare models).

Nothing omitted. Every row of the inventory names its place in the new interface and is part of "Download all results" and of the project bundle. A test builds the list from the code (every `plot_*` and `fig_*` function and every report section) and fails if a row has no view or no download.

Tabs inside the Results screen (they replace the five "Go deeper" buttons of the mock-up, in the same visual style as the source selector):

| tab | content |
|---|---|
| Overview | the mock-up screen (Section 6.4, items 1 to 5) |
| Accuracy | grouped accuracy, marginal gains, accuracy trend, summary table, completeness |
| Emotions and errors | accuracy per emotion, confusion matrix for each condition, error severity, sentiment accuracy, validity |
| Statistics | forest plot, effect sizes, trend significance, omnibus summary, contrast detail, and the test tables |
| Models | every Compare Models figure and table, agreement, item difficulty, rankings, cost and token usage |
| Reports | the analysis report, the statistical report and the model comparison report, readable in the application |

Charts in the new style. Each legacy figure is drawn in the application by a new renderer under `ui/charts/`, in the shared chart style, fed by the computing functions of the legacy module (import them; never re-derive a number; never edit a legacy module). A renderer shows the same quantities, grouping and order as the legacy figure. The legacy scripts and their command lines stay unchanged and still write their original files. Every chart card has the Chart download (PNG, SVG, PDF) and, where it shows numbers, the Table download (Excel, CSV).

Reports. The three reports are shown as formatted sections with headings and tables, not as raw text, and each downloads as PDF, Word, plain text, and JSON where the module writes one.

New in 1.1. `docs/ui/FEATURE_MAP.md` gets a second table listing everything this package adds (sentence view with tags, prompt sets, start modes, spending ceiling and pause, cell matrix, plain-language messages, chart and table downloads, "Download all results", the project bundle, the Study 2 screen, the redesigned About), each with the test that covers it.

## 6. Screens

### 6.1 Setup (step 1)

As in `Setup` mock-up. Dark welcome band with the logo, the question, one sentence, and the six flags. Three start cards, one selected at a time, stored in settings:

- "Explore the published results" (free, offline): the interface works on existing result files; nothing can start a live call.
- "Try a run without spending" (free, practice): the Run screen is locked to dry run.
- "Run a new experiment" (paid, live): requires a working key and a spending ceiling.

Below: the API keys panel (the 1.0.0 settings, masked fields, a "Test both keys, free" button that performs only free calls such as a model listing, and a visible result per key: works, rejected, not set). Keys are stored as in 1.0.0 and never shown, logged or exported. Model panel: the 1.0.0 model selection (including the OpenRouter model selector), the spending ceiling in USD, and the folder for new runs (default `runs/`; a guarded folder is refused with the guard's own message shown in plain words). All other 1.0.0 settings sit in an "Advanced" section on this screen.

### 6.2 Prompts (step 2)

As in `Prompts` mock-up. A row of six context buttons with flags. A condition bar with two groups: Study 1 (C1 to C4) and Study 2 (S2-A, S2-B, S2-X, S2-L, S2-XL, S2-M, S2-H; shown only when `prompts/study2/PROMPT_MANIFEST.json` exists).

Main panel: the selected prompt shown sentence by sentence, each with its tag and id and tinted by kind (wrapper, bridge, content, cue, content of another country). Source of truth: for Study 2 conditions, `prompts/study2/SENTENCES.json`, `prompts/study2/decisions.yaml` and the built files `prompts/study2/<prefix>_<code>.txt`; the text shown must equal the built file (a test checks it for every built file). For C3 and C4, the files under `prompts/`, with the same sentence tags where the unit text matches. C1 and C2 show the empty state with the explanation from the mock-up. The USA shows only the conditions that were built.

Side panel: "What is inside" (wrapper, country named, cultural content, label cues, each included, left out, or from another country), length of the prompt (characters and, where `docs/pilot_summary.json` has a measured value, input tokens with the model named), the agreement figure read from `docs/review/PARTITION_AGREEMENT.md` when present, and the editing panel.

Editing: archived prompts are read only. "Save as a new prompt set" copies the current Study 1 prompt files into `prompt_sets/<name>/` (new folder, never under `prompts/`), switches the prompts folder setting to it, and from then on the C3 and C4 texts of that set are editable with the 1.0.0 unsaved-changes tracking. A selector shows which prompt set is active; "Archived prompts (Study 1)" is always available and never editable. This replaces the 1.0.0 "Save Prompts" button, which wrote into `prompts/`.

### 6.3 Run (step 3)

As in `Main` mock-up. Header pills: mode (offline, practice, live: paid calls) and key state. Four summary tiles: model with its decoding; progress (calls done of calls planned, with bar); spend (amount of ceiling, bar with the 90 percent mark, the sentence "Pauses by itself at $X"); quality (invalid replies, retries, failed calls).

Cell matrix: six contexts (with flags) by the selected conditions; each cell shows state in words (Done, Running, Queued, Incomplete, Failed), the count `n/400` and a thin bar. State comes from the result files and the live signals, using the same counting as the 1.0.0 resume logic.

Run settings: context, condition, scenarios per cell, dry run, repeat invalid replies only, overwrite existing (with a confirmation that names the files), the classification instruction in a collapsible "Advanced" block. Buttons: Run (the main action), Pause or Resume, Stop.

Money: running cost is computed from the usage each response returns and the price of the model. Prices come from `study2_config.py` when the model is listed there, otherwise from the pricing fields of the OpenRouter model listing already used by the model selector. If no price is known, the tile says "Cost not available for this model" and the ceiling is disabled; never estimate silently. The run pauses at 90 percent of the ceiling and says what happened and how to continue. In live mode Run is disabled until a ceiling is set. Dry run never counts cost.

Activity panel: the latest events as sentences with a time and a state word, as in the mock-up. Every failure message says what happened, what the program did, and what the user should do, for example: "The provider asked us to slow down (HTTP 429). Waited 8 seconds and continued. Nothing for you to do." The raw log of 1.0.0 remains available behind "Show technical log".

### 6.4 Results (step 4)

As in `Results` mock-up. Source selector: "Study 1 archive", "Study 2" (enabled when `analysis_study2/S2-2026/` exists), and any run folder under the runs folder. The results folder for the archive is a setting (default `results/` in the application folder; chosen with a folder dialog when absent). When no data is found, show an empty state that says where the data is expected; never show sample numbers.

Study 1 view:

1. Dark band with three headline findings, each computed from the records: pooled C3 minus C2, Germany C4 minus C1, Mexico C4 minus C1, with the 95 percent interval and, for the pooled contrast, the permutation p-value, using `tools/study1_reference.py` exactly as `analysis_study2/STUDY1_REPRODUCTION.md` does (seed 42). Compute in a background thread, cache the result next to the data hash, and show "Calculating" meanwhile. If `analysis_study2/STUDY1_REPRODUCTION.md` values are available and the data hash matches the manifest, the displayed values must equal them (a test checks this).
2. Card "Same change, opposite directions": interval plot of the three contrasts on one axis with a zero line.
3. Card "Germany: a shift to neutral": neutral predictions in C2 and C3 out of 1,200, and the three transition counts (new neutral correct, new neutral wrong, correct answers lost on other emotions) with the net figure, computed from the records.
4. Card "Accuracy by model and condition": grouped bars, bars start at zero, value above each bar, condition under each bar, legend.
5. Card "The numbers": correct counts and percentages per model and condition, with the pooled row.
6. The other tabs of the Results screen, exactly as Section 5A assigns them. The numbers the legacy modules compute do not change; the offline rebuild of `dissertation_ch4_export/` stays byte-identical (run the existing check).

Study 2 view (only when its analysis exists): one card per primary contrast and model from the analysis tables, with interval plots, the scenario table, and the cue dose next to every contrast that involves cues. It only presents files produced by `study2_analysis.py`; it computes nothing itself.

Charts: matplotlib embedded in Qt, one shared style in `ui/chart_style.py` built from the tokens: fonts as above, thin marks, 2 px lines, rounded bar tops, recessive grid and axes, direct value labels, a legend whenever there are two or more series, text always in ink or muted, never in a series colour. Never two y-axes. Negative effects are distinguished by sign and position as well as colour.

Downloads on this screen:

- Every chart card: a button "Chart" with a menu PNG (300 dpi), SVG, PDF. The exported figure has the card title and subtitle inside it and a small source line ("Emometria 1.1.0, Study 1 archive").
- Every table card: a button "Table" with a menu Excel, CSV.
- Header button "Download all results": one zip with every table (one Excel workbook with a sheet per table, and CSV files) and every chart in the three formats, for the selected source.

### 6.5 Study 2 (step 5)

As in `Study2` mock-up. Read only; Study 2 runs are started from the command line, not from the interface. Three status tiles: code frozen (tag from `docs/STUDY2_FREEZE.md`), registered before the run (DOI from `docs/STUDY2_PREREGISTRATION.md`, or "Not registered yet"), research run (from `study2_runs/S2-2026/PROGRESS.md`: calls done of planned, or "Not started").

Seven condition cards showing what each contains, the four pre-set questions, and the model table (role, identifier, decoding, calls, ceiling, and spend so far when the run has started), all read from `study2_config.py`, `docs/STUDY2_FREEZE.md` and the manifest. When a file is missing, the tile says which file is missing. When results exist, each question links to its card in the Results screen.

### 6.6 Export (step 6)

As in `Export` mock-up. Module `export_bundle.py` (no Qt; command line entry `python export_bundle.py --scope ... --out ...` as well).

"Download project" builds one zip named `emometria_project_<scope>_<YYYYMMDD-HHMM>.zip` in a folder the user chooses, with a progress dialog and a final message that names the file and offers "Show in folder". Scopes: Study 1 archive; the latest run; Study 2 (enabled when its analysis exists); everything in this workspace.

Contents:

```
README.pdf            what is inside, how it was produced, how to cite
results/              raw model answers, the record files as they are
tables/results.xlsx   every table, one sheet each, with a first sheet "About" (source, version, date)
tables/csv/           the same tables as CSV
figures/              every chart as PNG (300 dpi), SVG and PDF
report/report.pdf     findings, intervals and tests
report/report.docx    the same report as a Word file
prompts/              the prompts exactly as sent
run_record.json       model identifiers, decoding settings, dates, counts, cost where recorded, application version, data hashes
DATA_NOTICE.md        the notice of the repository
checksums.txt         SHA-256 of every file in the zip
```

Options (checked by default): charts at print quality; include the prompts; include cost and timing. "Or take just one part": Tables (Excel, CSV), Charts (PNG, SVG, PDF), Raw answers (JSON, CSV), Report (PDF, Word). "How to cite" with a copy button; the citation text comes from `CITATION.cff` and `__about__.py`.

Rules: the bundle never contains a key, the settings store, `.env`, or any path outside the application folder; run the repository's redaction check over every text file before the zip is closed, and fail with a clear message if it finds anything. PDF files are produced with Qt (`QTextDocument` and `QPdfWriter`), Excel with `openpyxl`, Word with `python-docx`; these two are the only new dependencies, listed in `requirements-ui.txt`. The same inputs give byte-identical tables and identical checksums for the data files (a test builds the bundle twice from a fixture and compares).

### 6.7 About

As in `About` mock-up. All text comes from `__about__.py` (description, name meaning, authorship, academic context, benchmark credit, licence, repository, the AI note); do not write new claims. Four figures at a glance (contexts, scenarios per context, emotion labels, archived predictions) computed from the configuration and data. "How to cite" with a copy button, and a button that opens the repository.

## 7. Clarity rules (apply everywhere)

1. Money: currency sign, two decimals, and always "of" the ceiling when a ceiling exists.
2. Progress: done of total, in numbers and as a bar.
3. States are never shown by colour alone: a word is always present.
4. Errors and pauses: what happened, what the program did, what to do next. No raw exception text in the main view.
5. Destructive or paid actions state their consequence before they run (which files, about how much money at most).
6. Empty states say what is missing and where it is expected.
7. English interface text, as in the mock-ups. No em dashes or en dashes in any interface text or document.

## 8. Tests (offline; `QT_QPA_PLATFORM=offscreen`; socket guard on)

`tests/test_ui_shell.py`, `tests/test_ui_pages.py`, `tests/test_ui_export.py`, `tests/test_ui_data.py`. At least:

- the application starts, every page builds, navigation and shortcuts work;
- every function of `docs/ui/FEATURE_MAP.md` is reachable; every row of `docs/ui/OUTPUT_INVENTORY.md` has a view and a download (Section 5A);
- no colour literal outside `ui/tokens.py` (a source scan);
- Prompts: displayed text equals the built file for every Study 2 prompt; archived prompts cannot be edited; a new prompt set is written outside `prompts/`;
- progress: step states follow the definitions of Section 4.3 from fixture state (including "not needed" and "needs attention"); the run card appears on every screen during a simulated run and shows percentage, counts, spend and time left; the time estimate says "Estimating" before enough calls; long tasks report their step;
- Run: cell states from fixture result files; the ceiling pauses a simulated run at 90 percent; unknown price disables the ceiling; live mode refuses to start without a ceiling; a guarded output folder is refused;
- Results: headline values equal the accepted reproduction record when the archive is present (skipped with a clear reason when `results/` is not available); empty state when no data;
- chart export in three formats and table export in two, from fixtures; the exported files open and are not empty;
- bundle: structure, checksums, determinism, the redaction check, no key-like string;
- the existing test suite still passes unchanged, `python study2_guard.py verify` passes, and the offline rebuild of the Study 1 tables is still byte-identical.

## 9. Screenshots for review

`tools/ui_screenshots.py` renders every screen offscreen at 1360 x 900, scale 2, with the Study 1 archive loaded (and a fixture run in progress, so that the rail shows the step states and the run card on every screen), into `docs/ui/screenshots/01_setup.png` to `07_about.png`, plus one image per further tab of the Results screen (`08_results_accuracy.png`, `09_results_emotions.png`, `10_results_statistics.png`, `11_results_models.png`, `12_results_reports.png`) and one exported chart `13_chart_export.png`. Look at every screenshot yourself and fix what is wrong (clipped text, overlaps, misaligned columns, unreadable contrast) before reporting. The PI reviews these images.

## 10. Two fixes that belong to this package

1. The default folder for new runs is `runs/` (the 1.0.0 default `results/` is now refused by the archive guard).
2. Live calls from the Study 1 runner and from the interface send sampling settings in a way the pinned Anthropic SDK accepts: route them through the provider helper of `study2_providers.py` (import it; do not change it), with the API version recorded for the model in `study2_config.py`. The content of the request (model, messages, system prompt, temperature, output limit, cache marker) must not change: an offline test builds the request before and after for every Study 1 condition and compares them field by field. This is the only change allowed in `run_experiment.py`.

## 11. Pre-settled answers

- Fonts cannot be downloaded: use the fallbacks, report it, continue.
- A 1.0.0 dialog has no obvious place: put it under "Advanced" on the Setup screen and list it in the feature map.
- A mock-up element has no data behind it yet (for example the DOI): show the stated placeholder state, never an invented value.
- `results/` is not available in the main checkout: build and test with fixtures, skip the archive-dependent test with a clear reason, and say so in the report.
- A needed file of Study 2 is missing at your base tag: show the missing-file state; do not create the file.
- Performance: nothing blocks the interface thread for more than a moment; long work runs in a worker with a visible state.
- Anything that would need a file outside Section 2 item 3: stop and report.

## 12. Order of work and commits

1. Setup (Section 3), `docs/ui/FEATURE_MAP.md`, `docs/ui/OUTPUT_INVENTORY.md`, tokens, fonts, icons, flags, theme, shell with empty pages. Commit.
2. Data layer `ui/data/` with tests. Commit.
3. Setup and About screens. Commit.
4. Prompts screen. Commit.
5. Run screen with ceiling, pause and messages. Commit.
6. Results screen with all six tabs of Section 5A, chart style, every renderer, the reports, chart and table downloads. Commit.
7. Study 2 screen. Commit.
8. `export_bundle.py` and the Export screen. Commit.
9. The two fixes of Section 10. Commit.
10. Full test run, screenshots, visual corrections, `docs/ui/UI_MERGE_NOTES.md` (what the main branch must add at merge time: the two dependencies, the font licences, the README and CHANGELOG lines, the files changed outside `ui/`). Commit.

Do not stop between steps. Stop once, at the end, with the report below.

## 13. Final report (fixed form, written to `docs/ui/UI_REPORT.md` and printed)

```
COMPLETED: <what is done, with the test count>
SCREENSHOTS: <the list of files under docs/ui/screenshots/>
DIFFERENCES FROM THE MOCK-UPS: <each one, with the reason>
NOT VERIFIED OR ASSUMED: <each item>
BLOCKS: <or none>
NEXT: PI reviews the screenshots; merge into the release happens in Phase 4 from the main checkout
```
