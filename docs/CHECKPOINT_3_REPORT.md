# Checkpoint 3 report

Emometria 1.1.0 / Study 2. Written 30 November 2026 after Phase 4. Nothing has been pushed.

```
COMPLETED: S2-2026 data collection (212/212 cells complete, 84,800 calls, 0 missing, 0 transport failures, 259.57 USD; RUN_REPORT.md and docs/STUDY2_INVALID_REPLIES.md); Phase 3 (record checks 0 problems; reproduce-study1 --check equal; validate-synthetic 20/20; analysis_study2/S2-2026/ with summary.md, SCENARIO_TABLE.md, DEVIATIONS_AND_VALIDITY.md, 172 reports, 16 figures; independent-check zip sha256 e9028b47...38d8e; commit c341003); Phase 4 (README, REPRODUCIBILITY, DATA_NOTICE, CITATION 1.1.0, CHANGELOG, EXTERNAL_REPRO_TEST.md; hygiene clean; 168 tests passed; VERSION 1.1.0; commit 927aa82 "Release 1.1.0"; study2 merged into main with merge commit e4842a5; tag v1.1.0 on e4842a5; post-tag guard fix 505066b)
BLOCKS: none for the decisions below; the push waits for this reply and for the external reproduction test
NEXT: PI decisions D1 to D6 (Section 7); give docs/EXTERNAL_REPRO_TEST.md and the three files of Section 5 to one outside person; confirm the Zenodo switch; then the push of Section 6
SCHEDULE: none
```

## 1. Data collection (S2-2026)

Full report: `docs/STUDY2_RUN_REPORT.md` (tracked copy of `study2_runs/S2-2026/RUN_REPORT.md`).

| model | role | cells | calls | invalid | of which on the output limit | measured cost (USD) | ceiling (USD) |
|---|---|---|---|---|---|---|---|
| claude-sonnet-4-6 | confirmatory | 58 | 23,200 | 242 | 96 | 19.58 | 42 |
| google/gemini-4-neon | confirmatory | 58 | 23,200 | 55 | 0 | 165.55 | 170, raised to 200 (PI, 29 Nov) |
| anthropic/claude-opus-4.6 | continuity | 38 | 15,200 | 0 | 0 | 60.39 | 84 |
| claude-sonnet-5-5 | generalisation | 58 | 23,200 | 260 | 260 | 14.04 | 25 |

Research spend 259.57 USD; with the pilot (2.31 USD) 261.88 USD of the 400 USD limit. Every record has dry_run and synthetic false, the built prompt's hash, the frozen decoding and 400 distinct items per cell; every provider model string equals the requested identifier. Nine Neon items and one Opus item needed one or two retries; none failed. Pauses: Neon budget pause at 90 percent of 170 (resumed at 200); Sonnet 5.5 invalid-rate pauses in arabic s2m and hindi s2m (resumed under the PI rule of 30 November). Study 1 archive hashes unchanged at every check.

**Invalid replies per model, context and condition** (the table asked for at CP3): `docs/STUDY2_INVALID_REPLIES.md`. In short: every claude-sonnet-5-5 invalid reply ended on the 16-token limit, 223 of the 260 in s2m (arabic 80, hindi 87, spanish 29, german 27), mostly remarks on the mismatch between the wrapper's country and the content; claude-sonnet-4-6 has 242 invalid replies, 96 on the limit, the rest naming a label outside the six (for example "disgust... but from the given options:") or two labels; Neon's 55 invalid replies are non-answers ("As an AI, I do not experience...", "People hold diverse perspectives..."), none on the limit; Opus 4.6 has none.

Correction: the header of `PROGRESS.md` says "the ceiling covers the pilot and the research run together". That is fixed text of the frozen runner; each model's ceiling counted that model's research spend only.

## 2. Study 1 reproduction (re-run in Phase 3)

`python study2_analysis.py reproduce-study1 --check`: equal to `analysis_study2/STUDY1_REPRODUCTION.json` exactly. Point estimates and all counts PASS; intervals within 0.11 pp and the pooled p-value 0.0050 against 0.0040, as accepted at CP1 (`analysis_study2/STUDY1_REPRODUCTION.md`). The Chapter 4 tables rebuild byte-identically from `results/`; the six PNG figures show the same numbers but are not byte-identical (plotting library version), now stated in `REPRODUCIBILITY.md`.

## 3. Study 2 results: primary family

Confirmatory models, five cue contexts, replicate 1, accuracy difference in percentage points, 95% cluster-bootstrap interval (10,000 resamples), family interval, cluster-swap permutation p (19,999) and Bonferroni over four. Numbers only; the scenario criteria are in `analysis_study2/S2-2026/SCENARIO_TABLE.md`. Every cell has 400 pairs; validity is at least 97.00 percent in every confirmatory cell (five cells between 97 and 98 percent; per cell in `DEVIATIONS_AND_VALIDITY.md`).

| model | context | contrast | diff | 95% CI | family CI | p | p Bonferroni |
|---|---|---|---|---|---|---|---|
| claude-sonnet-4-6 | german | s2x - s2b | +13.75 | +10.00 to +17.54 | +9.02 to +18.55 | 0.0001 | 0.0002 |
| claude-sonnet-4-6 | german | s2l - s2b | +23.75 | +19.05 to +28.57 | +17.79 to +29.79 | 0.0001 | 0.0002 |
| claude-sonnet-4-6 | german | s2xl - s2x | +8.50 | +5.25 to +11.97 | +4.26 to +12.78 | 0.0001 | 0.0002 |
| claude-sonnet-4-6 | german | s2x - s2m | +16.25 | +11.50 to +21.00 | +10.24 to +22.19 | 0.0001 | 0.0002 |
| claude-sonnet-4-6 | arabic | s2x - s2b | +1.50 | -1.50 to +4.26 | -2.12 to +5.01 | 0.3893 | 1.0000 |
| claude-sonnet-4-6 | arabic | s2l - s2b | +7.50 | +3.00 to +12.03 | +1.75 to +13.25 | 0.0024 | 0.0096 |
| claude-sonnet-4-6 | arabic | s2xl - s2x | +4.50 | +0.50 to +8.73 | -0.75 to +9.75 | 0.0461 | 0.1842 |
| claude-sonnet-4-6 | arabic | s2x - s2m | +4.75 | +1.50 to +8.00 | +0.75 to +8.96 | 0.0056 | 0.0226 |
| claude-sonnet-4-6 | amharic | s2x - s2b | -1.50 | -4.76 to +1.75 | -5.74 to +2.51 | 0.4610 | 1.0000 |
| claude-sonnet-4-6 | amharic | s2l - s2b | -4.75 | -9.25 to -0.25 | -10.49 to +1.00 | 0.0499 | 0.1996 |
| claude-sonnet-4-6 | amharic | s2xl - s2x | -3.25 | -6.73 to +0.25 | -7.75 to +1.25 | 0.0924 | 0.3696 |
| claude-sonnet-4-6 | amharic | s2x - s2m | -2.25 | -6.50 to +2.00 | -7.75 to +3.23 | 0.3578 | 1.0000 |
| claude-sonnet-4-6 | hindi | s2x - s2b | +1.00 | -1.50 to +3.50 | -2.25 to +4.25 | 0.5535 | 1.0000 |
| claude-sonnet-4-6 | hindi | s2l - s2b | +0.25 | -2.74 to +3.01 | -3.48 to +4.00 | 1.0000 | 1.0000 |
| claude-sonnet-4-6 | hindi | s2xl - s2x | -1.00 | -3.49 to +1.25 | -4.01 to +2.00 | 0.5385 | 1.0000 |
| claude-sonnet-4-6 | hindi | s2x - s2m | -0.50 | -2.25 to +1.25 | -2.75 to +1.50 | 0.7755 | 1.0000 |
| claude-sonnet-4-6 | spanish | s2x - s2b | -3.00 | -6.52 to +0.75 | -7.75 to +1.50 | 0.1425 | 0.5700 |
| claude-sonnet-4-6 | spanish | s2l - s2b | -4.00 | -7.00 to -1.00 | -7.77 to -0.25 | 0.0113 | 0.0452 |
| claude-sonnet-4-6 | spanish | s2xl - s2x | -1.25 | -4.25 to +1.75 | -5.01 to +2.51 | 0.5253 | 1.0000 |
| claude-sonnet-4-6 | spanish | s2x - s2m | -6.50 | -10.00 to -3.00 | -11.22 to -2.00 | 0.0008 | 0.0030 |
| google/gemini-4-neon | german | s2x - s2b | +5.00 | +2.00 to +8.02 | +1.25 to +8.98 | 0.0026 | 0.0102 |
| google/gemini-4-neon | german | s2l - s2b | +29.75 | +24.56 to +35.00 | +23.16 to +36.59 | 0.0001 | 0.0002 |
| google/gemini-4-neon | german | s2xl - s2x | +20.25 | +16.17 to +24.50 | +15.02 to +25.81 | 0.0001 | 0.0002 |
| google/gemini-4-neon | german | s2x - s2m | +7.75 | +3.75 to +11.75 | +2.74 to +12.78 | 0.0002 | 0.0008 |
| google/gemini-4-neon | arabic | s2x - s2b | -1.00 | -3.01 to +1.00 | -3.75 to +1.75 | 0.4799 | 1.0000 |
| google/gemini-4-neon | arabic | s2l - s2b | +12.75 | +7.73 to +18.00 | +6.25 to +19.50 | 0.0001 | 0.0002 |
| google/gemini-4-neon | arabic | s2xl - s2x | +9.00 | +4.51 to +13.47 | +3.25 to +14.75 | 0.0001 | 0.0004 |
| google/gemini-4-neon | arabic | s2x - s2m | +2.25 | -0.25 to +5.00 | -1.00 to +5.75 | 0.1319 | 0.5276 |
| google/gemini-4-neon | amharic | s2x - s2b | -2.25 | -5.25 to +0.50 | -6.02 to +1.25 | 0.1801 | 0.7204 |
| google/gemini-4-neon | amharic | s2l - s2b | -6.25 | -10.28 to -2.25 | -11.53 to -1.25 | 0.0034 | 0.0134 |
| google/gemini-4-neon | amharic | s2xl - s2x | -0.75 | -3.49 to +1.99 | -4.24 to +2.51 | 0.7108 | 1.0000 |
| google/gemini-4-neon | amharic | s2x - s2m | -1.75 | -4.74 to +1.00 | -5.50 to +1.75 | 0.3109 | 1.0000 |
| google/gemini-4-neon | hindi | s2x - s2b | +2.00 | -0.50 to +4.50 | -1.25 to +5.26 | 0.1643 | 0.6572 |
| google/gemini-4-neon | hindi | s2l - s2b | -4.75 | -8.25 to -1.25 | -9.25 to -0.50 | 0.0092 | 0.0370 |
| google/gemini-4-neon | hindi | s2xl - s2x | -2.25 | -5.24 to +0.50 | -6.00 to +1.37 | 0.1757 | 0.7030 |
| google/gemini-4-neon | hindi | s2x - s2m | +1.50 | -1.25 to +4.25 | -2.00 to +5.00 | 0.3764 | 1.0000 |
| google/gemini-4-neon | spanish | s2x - s2b | +2.00 | -1.50 to +5.51 | -2.51 to +6.50 | 0.3313 | 1.0000 |
| google/gemini-4-neon | spanish | s2l - s2b | -6.00 | -9.75 to -2.26 | -10.75 to -1.25 | 0.0025 | 0.0100 |
| google/gemini-4-neon | spanish | s2xl - s2x | -3.25 | -6.02 to -0.50 | -6.77 to +0.25 | 0.0348 | 0.1390 |
| google/gemini-4-neon | spanish | s2x - s2m | -5.75 | -10.25 to -1.50 | -11.28 to -0.25 | 0.0140 | 0.0560 |

Secondary results (continuity and generalisation models, anchors, mismatched content, wrapper rebuild, pooled exploratory) are in `summary.md` and the CSV tables, intervals only. Replicate agreement of claude-sonnet-5-5 ranges from 92.75 to 97.25 percent across the 20 factorial cells.

Direct drift comparison (continuity: s2h on anthropic/claude-opus-4.6 against its archived Study 1 C3 records):

| context | accuracy s2h | Study 1 C3 | difference (pp) | item disagreement |
|---|---|---|---|---|
| german | 55.50 | 55.25 | +0.25 | 1.25% |
| arabic | 51.75 | 52.00 | -0.25 | 1.25% |
| amharic | 48.50 | 48.25 | +0.25 | 1.50% |
| hindi | 38.50 | 39.25 | -0.75 | 1.75% |
| spanish | 53.25 | 53.50 | -0.25 | 2.75% |

Deviations next to the results: `analysis_study2/S2-2026/DEVIATIONS_AND_VALIDITY.md`. The four claude-sonnet-5-5 s2m cells below 95 percent validity (arabic 80.00, hindi 78.25, german 93.25, spanish 92.75 percent) are marked next to every s2x - s2m and s2m - s2b row of that model.

## 4. Phase 3 and Phase 4 work

- Analysis run at the registered counts; a second run gave byte-identical `results.json`, tables, `summary.md` and `SCENARIO_TABLE.md`.
- Presentation fix (no number changes): the forest plots labelled only s2x - s2b in the legend; all four contrasts are now labelled (`study2_figures.py`).
- New offline tools with tests (`tests/test_study2_tools.py`): `tools/study2_run_report.py`, `tools/study2_result_notes.py`, `tools/build_independent_check.py`. `study2_analysis.py`, `study2_report.py` and `tools/study1_reference.py` are unchanged from v1.1.0-rc5.
- Independent-check package: `release_artifacts/emometria_S2-2026_independent_check.zip`, 434 files plus SHA256SUMS.txt, sha256 `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e`, deterministic (rebuilt twice, same sha). Redaction test over it: 0 hits (runner key patterns, bearer and authorisation headers, the exact `.env` values).
- Hygiene: the whole history of `study2` (40 commits) and the working tree scanned for key-like strings and the `.env` values: the only hit is the deliberate fake key `sk-or-v1-FAKEKEY...` in `tests/test_study2_runner.py` (redaction test fixture); `.env` is ignored and was never committed; no file under `results/` or `study2_runs/` and no zip was ever committed.
- Documentation: README (Study 2, the two modes, offline reproduction of every table, running a new experiment, the audit tool, the synthetic example, repository tree), REPRODUCIBILITY (registration, identity hashes, tags, exact commands), DATA_NOTICE (the CuLEmo licence statements as found: dataset card MIT, README CC BY 4.0 with a link to CC BY-SA 4.0; not relicensed), CITATION.cff 1.1.0, CHANGELOG 1.1.0, `docs/EXTERNAL_REPRO_TEST.md`, `release_artifacts/RELEASE_NOTES_v1.1.0.md`.
- Tests: 168 passed (`python -m pytest` on the five test files); `py_compile` clean; Study 1 archive check passed.
- Git: `927aa82` Release 1.1.0; `e4842a5` merge of study2 into main (merge commit); annotated tag `v1.1.0` on `e4842a5`; `505066b` guard fix after the tag (see D2). The registered commit `299a45f` and every rc tag are ancestors of main. History not rewritten.
- Release dry run from the source archive (unpacked outside git, Study 1 and Study 2 tables recomputed offline): `accuracy_matrix.csv` and the S2-2026 `summary.md` identical. It found two defects, fixed in `505066b`: the archive guard let a write through when `results/` was a symlink (an empty folder `results/claude-opus-4-6/` was created in the real archive by a test and removed with rmdir; no file was written, the 91 hashes still match), and one git-helper test failed outside a git checkout (now skips).

## 5. External reproduction test

`docs/EXTERNAL_REPRO_TEST.md` (one page). Give the outside person these three files:

| file | sha256 |
|---|---|
| `release_artifacts/emometria-1.1.0-source.zip` (`git archive` of the commit that adds this report; it contains this report, so its sha256 is given in the Checkpoint 3 message, not here) | in the CP3 message |
| `results.zip` (repository root, the 72 Study 1 files; not in git) | as placed by the PI |
| `release_artifacts/emometria_S2-2026_independent_check.zip` | `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e` |

Findings come back with the CP3 reply and are fixed before the push.

## 6. Release dry run (nothing run yet)

Push only `main` and the release tags by name; not `--tags` (the Study 2b tags `v1.1.0-s2b1` to `v1.1.0-s2b3` are in the same repository and are not part of this release), not `study2b`, not `ui-refresh`.

```bash
git push origin main
git push origin v1.1.0-rc1 v1.1.0-rc2 v1.1.0-rc3 v1.1.0-rc4 v1.1.0-rc5 v1.1.0
gh release create v1.1.0 --repo rozitech-mba/emometria --title "Emometria 1.1.0: Study 2" \
  --notes-file release_artifacts/RELEASE_NOTES_v1.1.0.md \
  release_artifacts/emometria_S2-2026_independent_check.zip \
  release_artifacts/emometria_S2-2026_analysis_tables.zip
```

Release notes: `release_artifacts/RELEASE_NOTES_v1.1.0.md` (CHANGELOG entry and the registration DOI). Assets: the independent-check zip (sha256 `e9028b47...38d8e`) and the analysis tables (`emometria_S2-2026_analysis_tables.zip`, `git archive` of `analysis_study2/S2-2026/` at `v1.1.0`, sha256 `3ffe97d6ad814f463213177adcc90d225c60d125b169ef7cbe1fa394b02ef3d1`). Zenodo: the GitHub-Zenodo switch for the repository must be on before the release is created; then the DOI goes into README and CITATION.cff (commit "Add Zenodo DOI").

## 7. Decisions needed

- **D1. `results/` with 1.1.0** (CP1 reply Section 10 item c): publish the 72 Study 1 result files or not. Without them the Study 1 tables cannot be rebuilt by outsiders; the external test assumes the PI hands `results.zip` over.
- **D2. Where `v1.1.0` points.** It is on the merge commit `e4842a5`; the guard fix `505066b` and the CP3 report came after it, and the external test may bring more fixes. Options: (a) move the unpushed tag to the final commit before the push (`git tag -f -a v1.1.0 <commit>`; no commit is rewritten, but it is a forced tag move, so only on your word); (b) keep `v1.1.0` and tag the final commit `v1.1.1`.
- **D3. 218 sync copies in the working folder.** The folder is synced by iCloud; my `git checkout main` removed and re-created the study2-only files, and the sync left untracked copies named `<name> 2.<ext>` in `analysis_study2/`, `docs/`, `prompts/study2/`, `tests/`, `tools/`, `data/synthetic/`, `release_artifacts/` (212 byte-identical to their originals, one equal to the committed version of its file, five bytecode caches; none tracked, none under `study2_runs/`, `results/` or `.git/`). Deleting them was not permitted in this session. They do not reach git or the archives, but pytest collects the copies, so run tests by file name until they are gone. To remove them: `find . -path ./.venv -prune -o -type f -name "* 2*" -print` to review, then the same with `-delete` in place of `-print`. Consider moving the repository out of the synced folder.
- **D4. Local paths in the records.** Each run manifest stores the command's arguments with absolute paths under your home folder (user name visible) in the independent-check zip. Keep as recorded (the records' identity is unchanged), or approve a redacted copy for the release asset.
- **D5. Untracked files from the other agents** in the repository root, not committed and not in any archive: `STUDY2B_PROTOCOL_v1.1.md`, `v1.2.md`, `v1.3.md`, `emometria_s2b_package.zip`, `emometria_ui_package.zip`; and `docs/osf_packet/study2_prompts_and_partition.zip` (registration attachment). Leave as they are, or move.
- **D6. Zenodo switch** on for `rozitech-mba/emometria`, and approval of the push in Section 6.

Not done here, as instructed: the CP1 reply Section 10 items on `app.py` and the Study 1 runner (default output folder; sampling through the provider helper) belong to the agent on `ui-refresh`; `ui-refresh` is not merged; `study2b` and its worktree were not touched.

## 8. Definition of done

- [x] Task 1.0 PASS for all sixteen counts; `study1_manifest.json` written; archive hashes unchanged at every phase end
- [x] Study 1 reproduction PASS for every published number (point estimates and counts; intervals and the p-value as accepted at CP1)
- [x] `decisions.yaml` approved by the PI; built prompts; audit clean on s2a, s2b, s2x
- [x] Freeze tag with `docs/STUDY2_FREEZE.md`; registration placeholders filled
- [x] Pilot passed; OSF registration recorded before the first research call
- [x] `S2-2026` complete to the protocol's scope within the ceiling; `DEVIATIONS.md` complete
- [x] `analysis_study2/S2-2026/` complete, including `SCENARIO_TABLE.md` and the independent-check zip
- [ ] GitHub Release `v1.1.0`, Zenodo DOI in README and CITATION.cff (after the CP3 reply); offline reproduction documented and secret scan clean: done
- [ ] Final fixed-form report delivered (after the CP3 reply)
