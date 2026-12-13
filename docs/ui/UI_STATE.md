# Interface redesign: state of the work package

- BASE: `v1.1.0-rc5`
- BASE commit: `cf77fbce8c0e483fc2b353b3a98e48f3f267f589` (the freeze commit of rc5; code commit `b5c0fee14331deb7165cb9878def3b9ca88e1f89`)
- Worktree: `~/Documents/07_MBA_Dissertation/Emometria_releases/emometria-ui`, branch `ui-refresh` (archive since 13 December 2026, unchanged); merged into `main` of the release repository `~/Projects/emometria` on 13 December 2026
- MAIN_CHECKOUT: `~/Projects/emometria` (the release repository since 13 December 2026; its ignored `results/` holds a verified copy of the Study 1 archive, which the tests read). Former main checkout, archive since 13 December 2026: `~/Documents/07_MBA_Dissertation/Emometria_releases/emometria-release`
- Release work: worktree `~/Projects/emometria-ui-release`, branch `release-ui` from `main` at `9b15fc9` (W2_002, 13 December 2026). Since then no tool reads the MAIN_CHECKOUT line above: `tools/ui_screenshots.py` uses the repository it runs in (its ignored `results/`, and `EMOMETRIA_STUDY2_RUNS` or its ignored `study2_runs/` for the record recount).
- Specification: `docs/ui/UI_REDESIGN_SPEC.md` version 3, from `emometria_ui_package_v3.zip` (in `Emometria_releases/`, the folder above the main checkout; version 1 came from `emometria_ui_package.zip` in the main checkout). Neither zip is committed.
- Environment: `.venv` inside the worktree, Python 3.12.13, from `requirements.txt` plus `requirements-ui.txt`.

## Baseline before any change

`python -m pytest` in the worktree at BASE: 121 passed, 31 failed, 7 errors. Every failure and error comes from `results/` being absent in the worktree (the Study 2 tests verify the Study 1 archive first). With `results/` linked from MAIN_CHECKOUT for the duration of a test run, the suite is run again in step 10.

`python study2_guard.py verify --results-dir MAIN_CHECKOUT/results`: passed (every hash matches `study1_manifest.json`).

## End of the package

- Steps 1 to 10 of Section 12 committed on `ui-refresh` (see `git log v1.1.0-rc5..ui-refresh`).
- Full suite with `results/` present (a temporary copy of MAIN_CHECKOUT/results in the worktree's ignored `results/`, removed afterwards): 222 passed. `python study2_guard.py verify`: passed before and after. The main checkout was only read.
- Report: `docs/ui/UI_REPORT.md`. Merge notes: `docs/ui/UI_MERGE_NOTES.md`.
