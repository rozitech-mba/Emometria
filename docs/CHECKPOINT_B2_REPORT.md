# Checkpoint B2 report: Study 2b (S2B-2026)

Emometria Study 2b, protocol 1.3 (sha256 `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083`), OSF https://osf.io/nxra9 (DOI 10.17605/OSF.IO/NXRA9). Code tag `v1.1.0-s2b3` (commit `a3b5b5f254534c8b87fdf6f1fa9c7344333a146d`); no file outside `docs/` differs from the tag. Written 9 December 2026, after the end of data collection (8 December 2026, 10:33:42 UTC). Mission Section 8; PI decisions of 3 December (item 5), 6 December (package) and 7 December (item 3).

No comparison with Study 2 is made here; no Study 2 outcome was opened.

## 1. Data collection

All six runs are complete: 23,200 records each, 139,200 in all, 0 transport-failure records and 0 missing items. Every record file (58 per run) holds 400 distinct items and passes the runner's own verification (`verify_records`, data and prompt hashes) at the registered location `study2_runs/S2B-2026/`. Every returned model string equals the requested one.

| run id | model | arm | records | valid | invalid | cost counted by the runner (USD) | cost billed by the provider (USD) |
|---|---|---|---|---|---|---|---|
| `run-20261129-claude-fable-5-2-low` | claude-fable-5-2 | Low | 23,200 | 23,200 | 0 | 78.40 | not recorded (Anthropic API) |
| `run-20261129-claude-fable-5-2-high` | claude-fable-5-2 | High | 23,200 | 23,200 | 0 | 182.15 | not recorded (Anthropic API) |
| `run-20261129-openai--gpt-6.2-astra-low` | openai/gpt-6.2-astra | Low | 23,200 | 23,200 | 0 | 83.87 | 83.87 |
| `run-20261129-openai--gpt-6.2-astra-high` | openai/gpt-6.2-astra | High | 23,200 | 23,200 | 0 | 134.53 | 134.53 |
| `run-20261129-google--gemini-4-argon-low` | google/gemini-4-argon | Low | 23,200 | 23,182 | 18 | 34.64 | 41.72 |
| `run-20261129-google--gemini-4-argon-high` | google/gemini-4-argon | High | 23,200 | 22,630 | 570 | 321.45 | 599.11 |
| all six runs | | | 139,200 | | | 835.05 | 859.23 (the four OpenRouter runs; runner 574.50) |

The Anthropic API returns no cost, so no billed cost is recorded for claude-fable-5-2; the runner cost is counted from the price table. OpenRouter billed google/gemini-4-argon at twice the table from 1 December 2026, 13:04 UTC (D4). Full detail (ceilings, retries, tokens, first and last call, finish reasons): `study2_runs/S2B-2026/RUN_REPORT.md`, also in the package.

### Responses with finish reason `error` (PI decision of 7 December 2026, item 3)

Read from non-outcome fields only (finish_reason, valid, cell, index).

| run id | finish reason `error` | valid | invalid | cell and item |
|---|---|---|---|---|
| `run-20261129-claude-fable-5-2-low` | 0 | 0 | 0 | none |
| `run-20261129-claude-fable-5-2-high` | 0 | 0 | 0 | none |
| `run-20261129-openai--gpt-6.2-astra-low` | 0 | 0 | 0 | none |
| `run-20261129-openai--gpt-6.2-astra-high` | 0 | 0 | 0 | none |
| `run-20261129-google--gemini-4-argon-low` | 1 | 1 | 0 | spanish s2b rep 2, item 247 (valid) |
| `run-20261129-google--gemini-4-argon-high` | 2 | 1 | 1 | hindi s2m rep 1, item 227 (valid); hindi s2xl rep 2, item 17 (invalid) |

## 2. Copy of arm High to the registered location (D1)

9 December 2026, 22:40:17 UTC: the three arm High run folders were copied, not moved, from `study2_runs/S2B-2026-HIGH/S2B-2026/` to `study2_runs/S2B-2026/`. The sha256 of all 183 files at the source before the copy, at the source after it and at the destination are identical (each list has sha256 `b3850d4dbc5afebf294d154a71f37c005410a105b3799ff5cad8f02dc09ccae5`; lists in `study2_runs/S2B-2026/logs/copy_arm_high_20261209_*.sha256`). The source folders stay in place. The analysis read `study2_runs/S2B-2026/` only.

## 3. Independent-check package

`~/Downloads/emometria_S2B-2026_independent_check.zip`, with a byte-identical copy at `release_artifacts/emometria_S2B-2026_independent_check.zip` (mission Section 8; `*.zip` there is gitignored; its sha256 is in `release_artifacts/emometria_S2B-2026_independent_check.zip.sha256`).

| item | value |
|---|---|
| sha256 | `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9` |
| size | 31,474,519 bytes (30.0 MiB) |
| files | 381 under one folder `emometria_S2B-2026_independent_check/` |

Contents: the raw records, run manifests, event logs and progress files of all six runs from the registered location (`records/S2B-2026/<run id>/`, 366 files); the 10 analysis tables of Study 2b as CSV (`analysis/S2B-2026/`); `RUN_REPORT.md`; `STUDY2B_DEVIATIONS.md` (as of commit 3b013d7); `STUDY2B_PROTOCOL.md` (protocol 1.3 as registered, sha256 above); `SHA256SUMS.txt` (sha256 of every other file); and a `README.md` that lists the contents, the files where the home path was replaced with their sha256 before and after, and how to re-run the analysis.

Checks: no API key, no `.env`, no settings store. The home-folder path is written as `~` in every text file. It occurred only in the 6 run manifests and 6 event logs, as the absolute paths of the data and prompt files; nothing else in those files was changed. After the replacement, no file contains the home path or the user name, and no file contains either key value of `.env` (checked by value, never printed). The zip was extracted into an empty folder and `shasum -a 256 -c SHA256SUMS.txt` reported 380 of 380 OK. The test suite at the unchanged code passes 365 of 366, including the redaction test `test_secret_redaction`; the one failure is the protocol-hash test of merge note 3.

## 4. Registered analysis

`python study2b_analyse.py --study-id S2B-2026` and `python study2b_reasoning_contrast.py`, unchanged code at tag `v1.1.0-s2b3`, seed 42, offline, into `analysis_study2/S2B-2026/` (9 December 2026, 22:40 to 22:43 UTC). Six groups (one per run), each with its primary family; the reasoning contrast for all three models, arm High size `full`. No row of either reasoning-contrast table carries the marking 'uninformative about reasoning' or 'low reasoning uptake'. The outputs are untracked (not committed; see NEXT).

| file | sha256 |
|---|---|
| `REASONING_CONTRAST.md` | `1e7932992cbefaea1ab805afe66d3f15ac1593a172ad1f4f76863e83213610dd` |
| `SCENARIO_TABLE.md` | `7b95bd48b70fca9d2e61146bee500c84c743aaa7d2963da1f4af0fc10fb1a59d` |
| `conditions.csv` | `4dddfcc55ad3fabce0dd83d25f8156524605208e0d389981b669071d80429719` |
| `drift.csv` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `interaction.csv` | `8c910f275d8d887681121a29a122aaba4ee890f1dcd61edfe6f8eee56c81d4e1` |
| `pooled_exploratory.csv` | `5d8c4acf6bb23e2919dc1e66556fa31913446d6a91e9782eccbb64f80eb2fc8d` |
| `primary.csv` | `755c4e54eed5d5ff1b95f91ea60de996254581716a2a030199d5b3e115c81eb1` |
| `reasoning_contrast.json` | `35e58c36e0e9207a5a3930caf4f648c1d874fbfa57b399fe26a520c141c7b2f4` |
| `reasoning_contrast_conditions.csv` | `00985c1b2a70d22e557bbb4e4f2ef3b28766fdd0532096f9ceb623b8fb7d2431` |
| `reasoning_contrast_primary.csv` | `8726cb8e44d602d04b20a00d936ef505ee8462f531ba704e006d03740af1940b` |
| `results.json` | `12d2b513f521a4c93c2ca1f87f44e4999e8b3f4e578ca286a09e90df43023013` |
| `secondary.csv` | `86e036d9a48ecbf85b82d228598cba03e40eb47713aa465fcc87b370e507623e` |
| `stability.csv` | `047d7d2b417c8028216678935543b21026e69584720707a928d14d06a5cd94be` |
| `summary.md` | `075cbabf9abec8e23810ea365ce81750bd381f6bb7ab32badca1b970d1b17bf7` |
| `transitions.csv` | `35cf85a08856744cea6d00e89c8865e111d32da5351612b905cd4a4b67b0acb1` |

`drift.csv` is empty (0 bytes) as written by the unchanged code.

Mean reasoning tokens per call, from `REASONING_CONTRAST.md`: claude-fable-5-2 High 140.5, Low 29.6; google/gemini-4-argon High 1,248.8, Low 0.0; openai/gpt-6.2-astra High 53.6, Low 0.08.

## 5. Deviations and the results they could affect

| deviation | what | results it could affect |
|---|---|---|
| D1 | arm High collected in `study2_runs/S2B-2026-HIGH/`, copied to the registered location with identical sha256 | none: same records, budget counted per arm as registered |
| D2 | ceilings of both claude-fable-5-2 runs raised | none on records; spending only |
| D3 | both claude-fable-5-2 runs paused on the provider's credit error and resumed through the manifest-verified path | none expected; 0 transport-failure records remain in either run |
| D4 | ceiling of google/gemini-4-argon arm High raised 169.14 to 350.00 (applied 4 Dec) and to 400.00 (applied 8 Dec); billed at twice the table from 1 Dec | none on records; spending only |
| D5 | transport pauses of google/gemini-4-argon arm High, resumed under the transport rule | none expected; failed items recovered by the runner's end-of-cell pass, 0 transport-failure records |
| D6 | invalid-rate pauses of google/gemini-4-argon arm High: output-limit stops resumed under the standing rule; Hindi s2xl rep 2 (one provider `error` response) resumed on the PI's decision | the accuracy and validity of google/gemini-4-argon arm High, and through it the reasoning contrast of that model: 570 invalid responses (549 output-limit stops at 8,192 tokens, 1 provider `error` response, 20 responses that ended normally without a valid label), recorded as invalid as registered; arm Low of the same model has 18 invalid responses, all of the last kind |

## 6. OpenRouter readings

Read at 9 December 2026, 22:45:54 UTC (`GET /api/v1/key`, `GET /api/v1/credits`, free, key not printed): study key limit 1,500.00, used 1,093.96, remaining 406.04; account credits 5,310.00, used 4,741.16, balance 568.84. Since the previous reading (7 December 2026, 08:44:11 UTC: key limit 1,300.00, used 998.55; account credits 4,910.00, used 4,387.90) the key was charged 95.41 USD and the account 353.26 USD, so **257.85 USD was used outside the study's key**. In the same interval the key limit was raised by 200 USD and 400 USD of credit was added.

## 7. Scenario table per model

From `analysis_study2/S2B-2026/SCENARIO_TABLE.md`, numbers copied verbatim. The unchanged code heads both arms of a model with the same line (model id and role, without the run). Each section was assigned to its run by matching its s2x - s2b accuracy differences to `primary.csv` and `secondary.csv` by run id: each section matches exactly one run, in the order arm High, arm Low for each model (merge note 5). No verdict is given.

### claude-fable-5-2

#### claude-fable-5-2, arm High (`run-20261129-claude-fable-5-2-high`, confirmatory)

##### english

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +0.00 (-2.51 to +2.74) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -0.79 (-3.26 to +1.96) | no |
| nothing detectable | every primary-contrast interval spans zero | 1 contrasts | yes |

##### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +7.75 (+4.76 to +10.78) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | -4.44 (-15.94 to +1.60) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +4.00 (+1.25 to +6.75) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +7.75; +3.75; +1.25 to +6.75 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +15.50 vs +12.75; s2x - s2b +7.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +9.25; s2l - s2b +18.50; s2xl - s2x +7.00 | see numbers |
| content and cues interact | interaction interval excludes zero | -10.50 (-14.25 to -6.98) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### arabic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +2.50 (+0.00 to +5.00) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.72 (-1.59 to +3.01) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +1.00 (-1.49 to +3.49) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +2.50; +1.50; -1.49 to +3.49 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +12.50 vs +12.50; s2x - s2b +2.50 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +3.00; s2l - s2b +38.00; s2xl - s2x +24.00 | see numbers |
| content and cues interact | interaction interval excludes zero | -2.50 (-6.75 to +1.75) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### amharic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -0.50 (-3.25 to +2.26) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.48 (-3.78 to +4.80) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -2.25 (-5.01 to +0.50) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -0.50; +1.75; -5.01 to +0.50 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -5.25 vs -2.75; s2x - s2b -0.50 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -3.50; s2l - s2b -13.75; s2xl - s2x -3.25 | see numbers |
| content and cues interact | interaction interval excludes zero | +3.00 (-1.25 to +7.25) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### hindi

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -0.25 (-2.50 to +2.00) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.24 (-1.88 to +2.40) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +0.00 (-2.50 to +2.50) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -0.25; -0.25; -2.50 to +2.50 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -3.25 vs -1.00; s2x - s2b -0.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +0.25; s2l - s2b -14.50; s2xl - s2x -11.25 | see numbers |
| content and cues interact | interaction interval excludes zero | +2.50 (-0.75 to +5.75) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -1.75 (-4.75 to +1.24) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -3.47 (-7.07 to -0.05) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | -2.75 (-5.51 to +0.00) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -1.75; +1.00; -5.51 to +0.00 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -5.00 vs +0.25; s2x - s2b -1.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +6.50; s2l - s2b -7.75; s2xl - s2x -3.50 | see numbers |
| content and cues interact | interaction interval excludes zero | +7.00 (+3.25 to +11.00) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

#### claude-fable-5-2, arm Low (`run-20261129-claude-fable-5-2-low`, confirmatory)

##### english

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -0.50 (-3.76 to +2.99) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -3.34 (-6.29 to -0.18) | no |
| nothing detectable | every primary-contrast interval spans zero | 1 contrasts | yes |

##### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +7.50 (+4.49 to +10.75) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | -8.66 (-18.13 to +0.84) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +7.00 (+4.01 to +10.20) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +7.50; +0.50; +4.01 to +10.20 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +14.75 vs +14.00; s2x - s2b +7.50 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +10.25; s2l - s2b +20.00; s2xl - s2x +8.75 | see numbers |
| content and cues interact | interaction interval excludes zero | -8.25 (-11.97 to -4.75) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### arabic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +2.00 (-0.50 to +4.50) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -0.60 (-3.80 to +2.17) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | -0.25 (-2.76 to +2.25) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +2.00; +2.25; -2.76 to +2.25 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +14.00 vs +11.25; s2x - s2b +2.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +3.25; s2l - s2b +34.50; s2xl - s2x +27.75 | see numbers |
| content and cues interact | interaction interval excludes zero | -4.75 (-8.52 to -0.75) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### amharic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -0.25 (-3.00 to +2.50) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -2.69 (-6.84 to +1.03) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +1.25 (-1.50 to +4.01) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -0.25; -1.50; -1.50 to +4.01 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -3.75 vs -3.25; s2x - s2b -0.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -1.50; s2l - s2b -10.00; s2xl - s2x -2.75 | see numbers |
| content and cues interact | interaction interval excludes zero | +0.75 (-3.26 to +5.00) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### hindi

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -0.25 (-2.75 to +2.25) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -0.42 (-3.00 to +2.16) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +0.00 (-2.75 to +2.75) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -0.25; -0.25; -2.75 to +2.75 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -2.00 vs +0.00; s2x - s2b -0.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -0.50; s2l - s2b -10.50; s2xl - s2x -4.25 | see numbers |
| content and cues interact | interaction interval excludes zero | +2.25 (-1.50 to +6.00) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.25 (-2.00 to +4.51) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.39 (-4.94 to +2.11) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +0.75 (-2.01 to +3.51) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +1.25; +0.50; -2.01 to +3.51 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -5.00 vs -1.25; s2x - s2b +1.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +7.00; s2l - s2b -9.00; s2xl - s2x -4.50 | see numbers |
| content and cues interact | interaction interval excludes zero | +2.50 (-2.00 to +7.00) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

### google/gemini-4-argon

#### google/gemini-4-argon, arm High (`run-20261129-google--gemini-4-argon-high`, confirmatory)

##### english

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -3.75 (-6.77 to -0.75) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -7.17 (-12.44 to -2.83) | no |
| nothing detectable | every primary-contrast interval spans zero | 1 contrasts | no |

##### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +6.50 (+3.76 to +9.43) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | -2.91 (-11.00 to +1.57) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +13.25 (+9.20 to +17.50) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +6.50; -6.75; +9.20 to +17.50 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +29.75 vs +22.00; s2x - s2b +6.50 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +7.75; s2l - s2b +41.25; s2xl - s2x +22.25 | see numbers |
| content and cues interact | interaction interval excludes zero | -14.25 (-18.30 to -10.22) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### arabic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -3.25 (-6.52 to +0.00) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -2.98 (-8.00 to +1.60) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +3.75 (+0.25 to +7.25) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -3.25; -7.00; +0.25 to +7.25 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +10.50 vs +9.00; s2x - s2b -3.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -3.50; s2l - s2b +59.00; s2xl - s2x +44.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +1.75 (-3.01 to +6.72) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### amharic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -5.75 (-9.52 to -2.00) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -6.80 (-11.58 to -2.43) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | -6.00 (-9.77 to -2.00) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -5.75; +0.25; -9.77 to -2.00 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -9.75 vs -6.25; s2x - s2b -5.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -10.25; s2l - s2b -17.75; s2xl - s2x -3.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +9.25 (+4.26 to +14.25) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### hindi

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.00 (-1.50 to +3.50) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +1.32 (-0.97 to +3.58) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +2.00 (-1.00 to +5.00) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +1.00; -1.00; -1.00 to +5.00 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -8.50 vs -7.50; s2x - s2b +1.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -2.50; s2l - s2b -28.50; s2xl - s2x -21.50 | see numbers |
| content and cues interact | interaction interval excludes zero | -0.00 (-3.26 to +3.49) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -7.75 (-11.28 to -4.25) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -9.50 (-13.60 to -5.69) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | -9.00 (-12.78 to -5.24) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -7.75; +1.25; -12.78 to -5.24 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -15.75 vs -7.00; s2x - s2b -7.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +6.25; s2l - s2b -23.25; s2xl - s2x -6.25 | see numbers |
| content and cues interact | interaction interval excludes zero | +16.50 (+11.03 to +22.00) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

#### google/gemini-4-argon, arm Low (`run-20261129-google--gemini-4-argon-low`, confirmatory)

##### english

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +2.25 (-1.25 to +5.75) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -2.89 (-7.62 to +0.92) | no |
| nothing detectable | every primary-contrast interval spans zero | 1 contrasts | yes |

##### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +8.25 (+5.01 to +11.50) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.10 (-4.59 to +1.75) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +5.75 (+2.25 to +9.48) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +8.25; +2.50; +2.25 to +9.48 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +23.50 vs +19.50; s2x - s2b +8.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +10.50; s2l - s2b +30.00; s2xl - s2x +12.75 | see numbers |
| content and cues interact | interaction interval excludes zero | -12.25 (-16.54 to -7.98) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### arabic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +2.75 (-0.25 to +5.76) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.72 (-4.29 to +5.54) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +4.25 (+1.00 to +7.52) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +2.75; -1.50; +1.00 to +7.52 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +16.25 vs +14.25; s2x - s2b +2.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +3.25; s2l - s2b +44.50; s2xl - s2x +25.75 | see numbers |
| content and cues interact | interaction interval excludes zero | -4.75 (-9.50 to +0.00) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### amharic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +0.25 (-3.50 to +4.00) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.99 (-7.09 to +3.05) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +0.00 (-3.50 to +3.51) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +0.25; +0.25; -3.50 to +3.51 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -3.75 vs +1.00; s2x - s2b +0.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +0.75; s2l - s2b -11.00; s2xl - s2x -6.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +4.50 (-0.50 to +9.52) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### hindi

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +2.25 (-0.50 to +5.24) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.86 (-1.95 to +3.67) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -0.75 (-3.50 to +1.75) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +2.25; +3.00; -3.50 to +1.75 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -5.25 vs +0.00; s2x - s2b +2.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +6.00; s2l - s2b -17.75; s2xl - s2x -12.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +3.00 (-1.50 to +7.52) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +2.00 (-1.75 to +6.02) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.99 (-3.59 to +5.68) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -4.00 (-8.00 to +0.00) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +2.00; +6.00; -8.00 to +0.00 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -4.00 vs +1.50; s2x - s2b +2.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +8.75; s2l - s2b -9.25; s2xl - s2x -2.75 | see numbers |
| content and cues interact | interaction interval excludes zero | +3.50 (-1.50 to +8.50) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

### openai/gpt-6.2-astra

#### openai/gpt-6.2-astra, arm High (`run-20261129-openai--gpt-6.2-astra-high`, confirmatory)

##### english

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.00 (-1.75 to +3.99) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.99 (-4.57 to +0.58) | no |
| nothing detectable | every primary-contrast interval spans zero | 1 contrasts | yes |

##### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +6.75 (+3.51 to +9.98) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.36 (-4.17 to +5.60) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +9.25 (+5.50 to +13.03) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +6.75; -2.50; +5.50 to +13.03 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +25.25 vs +20.75; s2x - s2b +6.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +8.00; s2l - s2b +33.25; s2xl - s2x +18.25 | see numbers |
| content and cues interact | interaction interval excludes zero | -11.25 (-15.29 to -7.25) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### arabic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +0.75 (-1.50 to +3.01) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.10 (-2.17 to +2.34) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +5.00 (+2.25 to +7.98) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +0.75; -4.25; +2.25 to +7.98 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +10.25 vs +10.50; s2x - s2b +0.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +1.50; s2l - s2b +34.50; s2xl - s2x +21.25 | see numbers |
| content and cues interact | interaction interval excludes zero | -0.50 (-4.75 to +3.75) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### amharic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -0.75 (-4.01 to +2.51) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.73 (-5.55 to +1.77) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | -3.25 (-6.75 to +0.25) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | -0.75; +2.50; -6.75 to +0.25 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -2.25 vs -1.50; s2x - s2b -0.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -7.50; s2l - s2b -8.25; s2xl - s2x -2.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +1.50 (-2.50 to +5.50) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### hindi

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +0.25 (-1.74 to +2.24) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.00 (-1.78 to +1.73) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -2.00 (-4.50 to +0.25) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +0.25; +2.25; -4.50 to +0.25 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -0.25 vs +0.25; s2x - s2b +0.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +2.75; s2l - s2b -4.00; s2xl - s2x -4.25 | see numbers |
| content and cues interact | interaction interval excludes zero | +0.25 (-2.25 to +2.75) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +3.00 (+0.00 to +6.02) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +1.89 (-0.25 to +4.31) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -3.75 (-7.02 to -0.50) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +3.00; +6.75; -7.02 to -0.50 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -3.50 vs +1.00; s2x - s2b +3.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +6.50; s2l - s2b -4.75; s2xl - s2x -2.50 | see numbers |
| content and cues interact | interaction interval excludes zero | +1.50 (-2.00 to +4.99) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

#### openai/gpt-6.2-astra, arm Low (`run-20261129-openai--gpt-6.2-astra-low`, confirmatory)

##### english

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | -1.00 (-4.24 to +2.01) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -3.67 (-6.41 to -1.12) | no |
| nothing detectable | every primary-contrast interval spans zero | 1 contrasts | yes |

##### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +8.50 (+5.47 to +11.75) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.11 (-4.63 to +1.73) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | +8.50 (+4.73 to +12.44) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +8.50; +0.00; +4.73 to +12.44 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +26.00 vs +23.50; s2x - s2b +8.50 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +10.50; s2l - s2b +33.75; s2xl - s2x +18.25 | see numbers |
| content and cues interact | interaction interval excludes zero | -11.00 (-14.79 to -7.23) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### arabic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.25 (-1.00 to +3.50) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.47 (-0.38 to +1.37) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +4.50 (+1.75 to +7.27) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +1.25; -3.25; +1.75 to +7.27 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +12.75 vs +13.50; s2x - s2b +1.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +1.50; s2l - s2b +34.75; s2xl - s2x +24.50 | see numbers |
| content and cues interact | interaction interval excludes zero | -0.50 (-4.26 to +3.26) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### amharic

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.25 (-2.50 to +5.01) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | -1.09 (-5.83 to +3.34) | no |
| matched content helps | s2x - s2m positive, interval excludes zero | -1.75 (-5.74 to +2.25) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +1.25; +3.00; -5.74 to +2.25 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -0.50 vs -2.00; s2x - s2b +1.25 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b -8.25; s2l - s2b -8.25; s2xl - s2x -2.50 | see numbers |
| content and cues interact | interaction interval excludes zero | -2.75 (-7.02 to +1.50) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

##### hindi

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.75 (-0.25 to +4.00) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +1.62 (-0.40 to +3.83) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -0.50 (-3.25 to +2.24) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +1.75; +2.25; -3.25 to +2.24 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -1.75 vs +0.50; s2x - s2b +1.75 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +1.75; s2l - s2b -2.75; s2xl - s2x -2.50 | see numbers |
| content and cues interact | interaction interval excludes zero | +0.50 (-2.01 to +3.23) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | yes |

##### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +1.00 (-2.01 to +4.01) | no |
| matched content helps | balanced accuracy s2x - s2b not falling | +0.40 (-2.41 to +3.33) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | -3.25 (-6.75 to +0.25) | no |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +1.00; +4.25; -6.75 to +0.25 | yes |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | -4.75 vs +0.75; s2x - s2b +1.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +7.00; s2l - s2b -3.25; s2xl - s2x -0.75 | see numbers |
| content and cues interact | interaction interval excludes zero | +4.50 (+1.25 to +7.98) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

Model-dependent: compare the blocks above across models of the same role.

## 8. Merge note added

`docs/STUDY2B_MERGE_NOTES.md` point 5: the scenario table heads each run with the model id only, so the two arms of a model carry the same heading. Fix at merge: name the run (or the model and arm) in the heading.

## 9. Fixed-form report

```
COMPLETED: data collection of S2B-2026 (six runs, 23,200 records each, all verified); arm High copied to the registered location with identical sha256; RUN_REPORT.md; registered analysis (unchanged code) into analysis_study2/S2B-2026/; independent-check zip in ~/Downloads and release_artifacts/; this report.
BLOCKS: none.
NEXT: the PI reviews the tables and decides how Study 2b enters the release and whether the analysis outputs are committed. No merge, no push.
SCHEDULE: none; stopped at Checkpoint B2.
```

## 10. PI decisions at Checkpoint B2 (11, 12 and 13 December 2026)

Recorded 13 December 2026. The independent check (`docs/STUDY2B_INDEPENDENT_CHECK.md`) reproduced the registered analysis from the raw records with no difference in any point estimate. **Section 7 of the independent check lists the observations to state next to the results**:

1. the invalid responses of `google/gemini-4-argon` arm High, with the valid-pairs reading of its Section 8;
2. the two valid records with finish reason `error`;
3. the output limit;
4. the responses without a valid label;
5. sampling and replicate agreement;
6. one interval on the boundary;
7. the primary contrasts near the threshold;
8. the billed cost.

### Decisions as they now stand

The decisions of 11 December were carried out on 12 December and then replaced by the PI's decision of 12 December, which 13 December continues unchanged. No `.py` file is added on branch study2b.

| item | decision | as carried out | commit |
|---|---|---|---|
| 2a | `docs/STUDY2B_INDEPENDENT_CHECK.md`, the reissue of 12 December | Copied from `~/Downloads/emometria_b2_reissue_2026-12-12/`, sha256 `11d6857241fe562621228d0e055855366b7c5dafa3335cf898caf9bef8e75986`, equal to the decision. Against the version of 11 December (`07d77c84655ad5a42efabcf68dff41e1af59ff4a753e605b98c134f3bc8ae08c`), the only change is one added sentence on line 3, naming who carried out the check. | `a1e8ac0` |
| 2b | `analysis_study2/S2B-2026/` | 15 files, each sha256 equal to Section 4 | `12268dd` |
| 2c | The record package and the scripts of the check stay untracked in `release_artifacts/`; their `.sha256` files are committed | `emometria_S2B-2026_independent_check.zip`: sha256 `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9`, 31,474,519 bytes. `STUDY2B_independent_check_scripts.zip`, the reissue of 12 December: sha256 `11e3f83ffdb1ac1fed14d432787162151b2c14c3dada8353076b9eb6e87c3029`, 30,037 bytes, copied from the same folder. Against the version of 11 December (`a4c02c17f7a210d2ca365975715ebcda66a0625082be7744cd59a69c31692aae`), the only file that differs is `scripts/gen_report.py`, which writes the added sentence. Both zips are excluded by the `.gitignore` rule `release_artifacts/*.zip`. | `aeac83e` |
| 3 | Merge notes 6 and 7 | The scripts of the check enter at the merge as `tools/independent_check_s2b/` and the six operations scripts as `tools/ops_s2b/`, with the freeze guard test and the runner's freeze check changed in the same merge. The launcher enters with the home path written as "~", with a README. The closing sentence names point 6 as a change to the runner's freeze check (approved 13 December). | `0750e54` |
| 4 | This section | | the tagged commit |
| 5 | Annotated tag `v1.1.0-s2b` on the resulting commit; `v1.1.0-s2b3` not moved; `v1.1.0` reserved for the public release; no merge, no push | Tag on the commit of this section | the tagged commit |
| 8 | Delete the folder unpacked in `~/Downloads` | The folder was `~/Downloads/emometria_S2B-2026_independent_check/`, unpacked from the record package zip on 11 December. Before deletion it held only the package's files (380 of 380 verified against `SHA256SUMS.txt`, no extra file). The zip in `~/Downloads` is unchanged and reproduces the folder. | none (no file of the repository) |

The versions of 11 December of the check report and the scripts zip stay in `~/Downloads`.

### Exception to the rule that history is not rewritten

The decisions of 11 December, items 1 and 3, put 14 `.py` files on the frozen branch: the 8 scripts of the check and the 6 operations scripts.

- That made the freeze guard test (`test_only_the_listed_code_files_differ_from_rc5`) and the runner's freeze check (`run_study2.code_files_changed_since`) fail.
- It also put the home-folder path, with the user name, into history, through `tools/ops_s2b/launch_after_study2.py`.

The PI ruled that both follow from the PI's instruction and not from the agent's work. The five commits and the tag were local, made on 12 December, never pushed and cited by no registered document. For these five commits and this tag only, the PI made one exception to the rule that history is not rewritten after `v1.1.0-rc5`.

On 12 December the tag `v1.1.0-s2b` (tag object `97b2dc4`, on `aa48b1d`) was deleted and branch study2b was reset to `66b9b1c` with the working tree kept. These five commits were removed from the branch:

| commit | subject |
|---|---|
| `feac901bd15e7e0e11359cfe127176df331cb3c8` | Study 2b independent check: report and scripts (PI decision B2, item 1) |
| `d9b590d2e3c1b77880e815d8445d19adab77d2e1` | Study 2b registered analysis outputs of S2B-2026 (PI decision B2, item 2) |
| `1776560b9fdf9a6dbcadc87994a8747af063d472` | Study 2b operations scripts named in the deviations record (PI decision B2, item 3) |
| `2716e19beb65c11d6367e46d3e7e065e43dd8b6b` | Study 2b record package: sha256 of the independent-check zip (PI decision B2, item 4) |
| `aa48b1d4ab3183600696cb2c1001b6b95d55fbb8` | Study 2b Checkpoint B2 report: PI decisions of 11 December 2026 (item 5) |

No branch and no tag holds them. They remain only in the local reflog until Git removes unreachable objects.

**No working file was lost.** The 36 files of the five commits were checked against their sha256 after the reset. The files that must not stay in the worktree were moved to the ignored holding folder `study2_runs/S2B-2026/logs/pre_reset_20261212/`, so that no untracked `.py` file remains on the branch. The holding folder contains:

- `docs/STUDY2B_INDEPENDENT_CHECK.md`, the version of 11 December;
- `docs/CHECKPOINT_B2_REPORT_with_old_section10.md`, this report with the Section 10 of 11 December;
- `tools/independent_check_s2b/`, the 12 files of the scripts zip of 11 December;
- `tools/ops_s2b/`, the 6 operations scripts, identical to the originals in `study2_runs/S2B-2026/logs/ops/`.

The 15 analysis files and the `.sha256` file of the record package stayed in place and were committed again.

### State after these decisions

- **Commits on top of `66b9b1c`:** `12268dd` (2b), `0750e54` (3), `a1e8ac0` (2a), `aeac83e` (2c), and the commit of this section, which carries tag `v1.1.0-s2b`.
- **Files that differ from `v1.1.0-s2b3`:** outside `docs/`, only 17 added files (the 15 analysis files and the two `.sha256` files). No `.py` file differs from the tag.
- **Test suite: 365 of 366 pass.** The one failure is `tests/test_study2b.py::test_protocol_is_version_1_2` (merge note 3). The freeze guard test passes.
