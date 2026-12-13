# External reproduction test (Emometria 1.1.0)

**For:** one person who has never seen this project. **Time:** about one hour. **Cost:** nothing; no API key and no paid call is needed, and none should be made.

Before the release this test was carried out on a clean machine by the AI advisor of the investigator (docs/CLEAN_MACHINE_REPRODUCTION.md, TO FILL). A person outside the project is invited to repeat it and to send the report block to the author.

## What you receive

1. `emometria-1.1.0-source.zip`: the repository at tag `v1.1.0`.
2. `results.zip`: the 72 Study 1 result files (three models, 24 files each; 992,392 bytes, sha256 `cafe33a88c5d6c467c12985ee2419a720624926bef452e22b220e3e4ddea987f`).
3. `emometria_S2-2026_independent_check_public.zip`: the Study 2 records and analysis.
4. `emometria_S2B-2026_independent_check.zip`: the Study 2b records and analysis.

## What to do

Use only `README.md` and the files it links to. Do not ask the author for help during the test; write down every place where you had to guess.

1. Unzip the source zip and install the project as `README.md` says (Python 3.12).
2. **Study 1 table.** Put the 72 result files under `results/` as the README describes. Check them with `python study2_guard.py verify`. Then rebuild **`dissertation_ch4_export/accuracy_matrix.csv`** (accuracy by model, culture and condition) without any API call, and compare it with the copy in the repository.
3. **Study 2 table.** From the Study 2 record package take only the records, at the repository root: `unzip emometria_S2-2026_independent_check_public.zip 'study2_runs/*'` (this leaves the tracked tables you compare with untouched). Then recompute **the primary-family table of `claude-sonnet-4-6` in `analysis_study2/S2-2026/summary.md`** (20 rows: five contexts by four contrasts, with the difference, the 95% interval, the family interval and the p-values) without any API call, and compare it with the copy in the repository.
4. **Study 2b table.** Unzip the Study 2b record package at the repository root. Then recompute **the primary-family table of the run `run-20261129-claude-fable-5-2-low` in `analysis_study2/S2B-2026/summary.md`** (the section headed "claude-fable-5-2 (confirmatory, run run-20261129-claude-fable-5-2-low)": five contexts by four contrasts) without any API call, and compare it with the copy in the repository.
5. **The one-command check.** With both record packages and `results/` in place, run `python -m pytest tests/test_release_reproduction.py`. It recomputes every registered table of Study 2 and Study 2b and compares them with the repository; it should report all tests passed, none skipped.
6. Optional: run the whole suite, `python -m pytest tests -q` (set `QT_QPA_PLATFORM=offscreen` for the interface tests). From the source zip, which has no git history, the checks that compare files with the freeze tags are skipped with a message; they run in a clone of the repository with its tags.

## What to report (send back to the author)

Copy this block and fill it in.

```
Name (optional):
Operating system and Python version:

(a) Steps where README.md was not enough (quote the line, say what you had to guess or look up):
  1.
  2.

(b) Did the numbers match?
  Study 1, accuracy_matrix.csv:                                identical / differs (which rows?)
  Study 2, claude-sonnet-4-6 primary-family table:             identical / differs (which rows?)
  Study 2b, run-20261129-claude-fable-5-2-low primary family:  identical / differs (which rows?)
  One-command check (tests/test_release_reproduction.py):      passed / failed / skipped (paste the last lines)
  Whole suite (optional):                                      passed / failed (paste the last lines)

(c) Time taken:
  installation:        minutes
  Study 1 table:       minutes
  Study 2 table:       minutes
  Study 2b table:      minutes
  total:               minutes

Anything else:
```

Every finding comes back to the author before the release is published and is fixed first.
