# External reproduction test (Emometria 1.1.0)

**For:** one person who has never seen this project. **Time:** about one hour. **Cost:** nothing; no API key and no paid call is needed, and none should be made.

## What you receive

1. `emometria-1.1.0-source.zip`: the repository at tag `v1.1.0-s2`.
2. `results.zip`: the 72 Study 1 result files (three models, 24 files each).
3. `emometria_S2-2026_independent_check.zip`: the Study 2 records and analysis.

## What to do

Use only `README.md` and the files it links to. Do not ask the author for help during the test; write down every place where you had to guess.

1. Unzip the source zip and install the project as `README.md` says (Python 3.10 or newer).
2. **Study 1 table.** Put the 72 result files under `results/` as the README describes. Check them with `python study2_guard.py verify`. Then rebuild **`dissertation_ch4_export/accuracy_matrix.csv`** (accuracy by model, culture and condition) without any API call, and compare it with the copy in the repository.
3. **Study 2 table.** Unzip the independent-check package at the repository root. Then recompute **the primary-family table of `claude-sonnet-4-6` in `analysis_study2/S2-2026/summary.md`** (20 rows: five contexts by four contrasts, with the difference, the 95% interval, the family interval and the p-values) without any API call, and compare it with the copy in the repository.
4. Optional: run `python -m pytest tests -q`.

## What to report (send back to the author)

Copy this block and fill it in.

```
Name (optional):
Operating system and Python version:

(a) Steps where README.md was not enough (quote the line, say what you had to guess or look up):
  1.
  2.

(b) Did the numbers match?
  Study 1, accuracy_matrix.csv:                     identical / differs (which rows?)
  Study 2, claude-sonnet-4-6 primary-family table:  identical / differs (which rows?)
  Tests (optional):                                 passed / failed (paste the last lines)

(c) Time taken:
  installation:        minutes
  Study 1 table:       minutes
  Study 2 table:       minutes
  total:               minutes

Anything else:
```

Every finding comes back with the author's reply at Checkpoint 3 and is fixed before the repository is pushed.
