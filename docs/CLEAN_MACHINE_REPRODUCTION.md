# Clean-machine reproduction of Emometria 1.1.0

Prepared for the principal investigator, Rozi Qzamil, on 14 December 2026. The reproduction was carried out by the AI advisor of the investigator (an Anthropic Claude model), on a machine that had never held the project, following `README.md` and `docs/EXTERNAL_REPRO_TEST.md` as a reader of the release would. The advisor knows the project, so this is not the test by a person from outside that `docs/EXTERNAL_REPRO_TEST.md` asks for; that invitation stays open (Section 7).

## 1. Verdict

The release reproduces. From the four files of the release candidate, with no API key and no call to a model, the machine rebuilt the Study 1 accuracy table and every other Chapter 4 table that the README compares byte for byte, and recomputed every registered table of Study 2 and Study 2b byte for byte, apart from the group headings of the two scenario tables, which `README.md` announces. The whole test suite ran from the source archive with 522 tests passed, none failed and 26 skipped; the skipped tests need the git history or a case-insensitive file system and say so.

## 2. What was reproduced

The release candidate, as the development agent placed it for the advisor, checked against its `SHA256SUMS.txt` before anything was unpacked (4 of 4 equal).

| file | bytes | sha256 |
|---|---|---|
| `emometria-1.1.0-candidate-source.zip` (git archive of `main` at commit `f30d8cfc4f2da2f7a5a9e88e5b65d8536a7f1637`) | 22,167,214 | `bec5ff5216d59e77330dff2b15afedfd8086ca090fbd08b6644aa423f2795c70` |
| `results.zip` | 992,392 | `cafe33a88c5d6c467c12985ee2419a720624926bef452e22b220e3e4ddea987f` |
| `emometria_S2-2026_independent_check_public.zip` | 20,544,844 | `535b1b77297a0fc37c0a117087a727f1257b1caddb4004f77f61b13de53e3904` |
| `emometria_S2B-2026_independent_check.zip` | 31,474,519 | `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9` |

The tag `v1.1.0` is this commit followed by changes to documents only; no code file, test file or record differs. `git diff f30d8cf v1.1.0 --stat` lists them. The three record files are the release assets themselves.

## 3. The machine

| item | value |
|---|---|
| operating system | Ubuntu 24.04.5 LTS, Linux, x86-64 |
| processor and memory | 2 virtual processors (Intel Xeon, 2.30 GHz), 7 GB |
| Python | 3.12.3 (the release was built and tested with 3.12.13 on macOS) |
| git | installed (2.43.0), but the unpacked source archive is not a git checkout and has no history or tags |
| keys and network | no provider key in the environment; the network was used only by `pip install` |
| environment | a new virtual environment, `pip install -r requirements.lock` |

## 4. Steps and results

All times are from the run log of 14 December 2026, 00:14 to 01:17 UTC.

| step (as in `README.md`) | result | time |
|---|---|---|
| New environment and `pip install -r requirements.lock` | installed; `pip freeze` equals the lock, 48 of 48 packages | 29 s |
| `unzip results.zip`, then `python study2_guard.py verify` | 72 files; "Study 1 archive check passed: every hash matches study1_manifest.json" | 24 s for these four steps together |
| `python study2_analysis.py reproduce-study1 --check` | "Study 1 reproduction equals the accepted record exactly" | |
| `build_dissertation_export.py` and `build_severity_analysis.py` in a separate folder, then `diff -r -x run_metadata.csv` | the 7 tables compared and the two text files identical, `accuracy_matrix.csv` included; the 6 PNG figures differ, as the README says | |
| Record packages placed as the README says | `study2_runs/S2-2026/` and `emometria_S2B-2026_independent_check/` | |
| `python -m pytest tests/test_release_reproduction.py` | 4 passed, none skipped | 5 min 43 s |
| Step by step: `study2_analysis.py analyse`, `study2b_analyse.py`, `study2b_reasoning_contrast.py` | Study 2: 11 files written, 10 byte-identical to `analysis_study2/S2-2026/`, `summary.md` included. Study 2b: 15 files written, 14 byte-identical to `analysis_study2/S2B-2026/`, `summary.md` included. The one file that differs in each is `SCENARIO_TABLE.md`, in its group headings only (4 of 305 lines and 6 of 455 lines; every other line is equal), as the README says | 5 min 32 s |
| `QT_QPA_PLATFORM=offscreen python -m pytest tests -q` | 522 passed, 26 skipped, 0 failed | 50 min 48 s |

The primary-family tables that `docs/EXTERNAL_REPRO_TEST.md` names (Study 2: `claude-sonnet-4-6`; Study 2b: `run-20261129-claude-fable-5-2-low`) are part of the two `summary.md` files, which are byte-identical.

The 26 skipped tests, with the reasons they print:

| file | skipped | reason |
|---|---|---|
| `tests/test_study2b.py` | 13 | needs a git checkout with the freeze tags |
| `tests/test_release_freeze.py` | 8 | needs a git checkout with the freeze tags |
| `tests/test_ui_request_body.py` | 2 | tag `v1.1.0-s2b3` is not in this repository |
| `tests/test_study2b_request_body.py` | 1 | tag `v1.1.0-s2b2` is not in this repository |
| `tests/test_study2_runner.py` | 1 | not a git checkout; the git helpers need one |
| `tests/test_release_guard.py` | 1 | this file system is case-sensitive, so `Results/` is another folder here (the test is for macOS and Windows) |

From a source archive the suite holds 548 tests, against 630 in a checkout: the identity tests of `tests/test_study2b.py` take their file lists from the freeze tags, which a source archive does not have.

## 5. The report block of `docs/EXTERNAL_REPRO_TEST.md`

```
Name (optional): AI advisor of the investigator (an Anthropic Claude model)
Operating system and Python version: Ubuntu 24.04.5 LTS (Linux, x86-64), Python 3.12.3

(a) Steps where README.md was not enough:
  None in this run. The earlier runs found seven points; every one that needed a correction was corrected before this run (Section 6).

(b) Did the numbers match?
  Study 1, accuracy_matrix.csv:                                identical
  Study 2, claude-sonnet-4-6 primary-family table:             identical
  Study 2b, run-20261129-claude-fable-5-2-low primary family:  identical
  One-command check (tests/test_release_reproduction.py):      passed
      tests/test_release_reproduction.py ....                                  [100%]
      ======================== 4 passed in 342.32s (0:05:42) =========================
  Whole suite (optional):                                      passed
      522 passed, 26 skipped in 3048.17s (0:50:48)

(c) Time taken:
  installation:        under 1 minute
  Study 1 table:       under 1 minute
  Study 2 table:       2 minutes (step by step), or within the one-command check
  Study 2b table:      4 minutes (step by step), or within the one-command check
  total:               12 minutes without the whole suite, 63 minutes with it

Anything else: Section 6 and Section 7 of this report.
```

## 6. What the earlier runs found

Four runs came before this one, on earlier candidates of 13 December (commits `395f843`, `ee90647`, `2728498` and `475747a`). In every run the numbers matched. The fourth run found nothing: every step matched, the one-command check gave 4 passed, and the whole suite gave 520 passed, 26 skipped, none failed (the suite had two tests fewer then). The runs found seven points in the documents and the tests. Six needed a correction, and each was made before the next candidate; one (item 4) needed none:

1. The README said `run_metadata.csv` differs only in sub-second run times. With the rebuilt `results.zip` it is not reproduced at all, because its times come from file modification times. The README now says so and leaves the file out of the comparison.
2. The README gave "about three minutes" for the one-command check. It takes about six minutes on this machine. The README now gives a range.
3. The suite could not be collected from a source archive, because one test file called git at import. The tests that need the git history now skip with a message, and the documents say so.
4. The whole suite takes 51 to 55 minutes on this machine, against about 23 on the investigator's Mac. No document states a time for the whole suite, so no document changed; the times are recorded here.
5. `docs/EXTERNAL_REPRO_TEST.md` named an old count of tests for the one-command check. It now says "all tests passed, none skipped".
6. One interface test called `git ls-files` and failed in a source archive. It now lists the files from the disk when there is no git checkout.
7. The export bundle test failed on Linux. Over 28 fresh builds on this machine, every answer file, table, prompt and PNG chart was byte-identical, and 44 of 46 SVG charts as well. Two SVG charts came in two forms that differ in one coordinate by 0.000001. The cause is not established, and the investigator's Mac gives one form every time. The documents and the test now state and check what holds: the data files byte for byte, the SVG charts to the sixth decimal (`docs/ui/DECISIONS_LOG.md`, decision 14). An earlier diagnosis by the advisor, from one pair of builds, was wrong and is withdrawn there.

A review of the release code by Codex (an OpenAI system) found, independently, the first and the third of these (`docs/CODEX_REVIEW_1.1.0.md`).

Between the fourth run and this one the release changed in documents and in one place of the code. The development agent checked `CITATION.cff` with cffconvert and found that it was not valid CFF 1.2.0, because of a top-level key `year`. The key was removed, and the citation shown in the application now takes its year from `date-released`; its text is unchanged (`ui/data/about.py`, with two tests; `docs/RELEASE_1.1.0_CODE_CHANGES.md`). Because code changed, the whole reproduction was repeated on that commit, and this report describes that run.

## 7. What this reproduction does not cover

- **A person from outside.** The advisor knows the project and its documents. Whether a reader who has never seen the project can follow `README.md` without guessing is still to be tested by such a person, with `docs/EXTERNAL_REPRO_TEST.md`.
- **The desktop application as a person sees it.** No window was opened on this machine. The interface was exercised by its automated tests, offscreen.
- **New calls to the models.** No call was made. The reproduction shows that the published tables follow from the published records with the published code. It does not show that the records are what the providers returned; for that the evidence is the run reports, the stored request bodies and response records, and the independent checks (`docs/STUDY2_INDEPENDENT_CHECK.md`, `docs/STUDY2B_INDEPENDENT_CHECK.md`).
- **The freeze comparisons.** The tests that compare files with the freeze tags need the git history and were skipped here (Section 4). They run in the checkout of the repository, where the development agent reports 630 of 630 passed, none skipped, on the same commit.
- **Other systems.** One Linux machine and the investigator's Mac. Windows was not tested.
- **The Study 1 figures and the PNG, PDF and SVG charts** are not reproduced byte for byte, as the documents say; the numbers they show are those of the tables.

## 8. Who did what

The investigator decided that the release is published only if this reproduction matches. The advisor (an AI system, as stated above) ran it and wrote this report. The development agents (AI systems) made the corrections of Section 6 under the investigator's direction. No person outside the project took part.
