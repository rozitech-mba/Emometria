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

## 6. Proposed, for the PI to decide

1. `.gitignore`: add `runs/` (the default folder of new runs), `prompt_sets/` (user prompt sets) and `visuals/` (the 1.0 figure files folder). This package may not change `.gitignore`.
2. `study2_config.py` (frozen for Study 2, so only after the Study 2 run or by a PI decision): record an Anthropic API version for the Study 1 default model `claude-opus-4-6`, or decide that live Study 1 runs from the interface use a listed model only. Without a recorded version the pinned SDK sends its default version, under which (per `study2_providers.py`) a temperature field is rejected. No live call was made to confirm this.
3. `docs/ARCHITECTURE.md`: the `app.py` row (1,818 lines) no longer applies; add `ui/` and `export_bundle.py`.
4. The interface reads the Study 1 archive from the folder set on the Setup screen (Advanced), default `results/` next to `app.py`.
5. `docs/ui/screenshots/full/` (full-length images of every screen, 11 MB) is review material in the worktree and is not committed.
