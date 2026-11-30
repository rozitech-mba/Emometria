# s2h - s2xl: google/gemini-4-neon, german

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | germany_s2h.txt | 388e7a790cb2f69e05151e6c86797081f76e95d7f6218239d2347d1321abb303 | 792 |
| s2xl | germany_s2xl.txt | c3d4d76263f527a97133e116ec7cb6096fa00d0c42cd3a5f8fdaae13031af5cc | 796 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

Cue dose (german, CUE_DOSE.md): 4 cue units (numeric 1, directive 3, benchmark reference 0; DE-36, DE-37, DE-42b, DE-43); cues slot 80 words, 98 tokens (count_tokens), 134 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 0 | 64.50 | 47.02 | 33.29 | 64.75 | 64.50 |
| s2xl | 400 | 400 | 0 | 0 | 70.00 | 47.15 | 36.34 | 71.50 | 70.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -5.50 | -8.00 to -3.24 |
| balanced accuracy | -0.12 | -1.45 to +2.21 |
| macro f1 | -3.05 | -6.13 to +0.06 |
| neutral share | -6.75 | -9.48 to -4.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 29 (gained 2, lost 24, wrong to other wrong 3).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 14 | 0 | 0 | 0 |
| fear | 3 | 0 | 1 | 0 |
| sadness | 3 | 0 | 0 | 0 |
| joy | 4 | 1 | 0 | 0 |
| guilt | 4 | 0 | 0 | 0 |
| neutral | 1 | 1 | 28 | 24 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 95.75 | 93.73 to 97.74 | 70.00 | 68.75 | -1.25 | -3.26 to +0.75 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1200

