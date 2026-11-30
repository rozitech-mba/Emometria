# s2h - s2xl: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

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
| s2h | 400 | 400 | 0 | 0 | 55.50 | 54.51 | 31.48 | 53.50 | 55.50 |
| s2xl | 400 | 400 | 0 | 0 | 56.25 | 55.58 | 32.00 | 53.50 | 56.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.75 | -2.51 to +1.00 |
| balanced accuracy | -1.08 | -3.37 to +0.14 |
| macro f1 | -0.52 | -2.02 to +0.82 |
| neutral share | +0.00 | -1.75 to +1.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 17 (gained 5, lost 8, wrong to other wrong 4).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 6 | 0 | 5 | 0 |
| fear | 0 | 0 | 1 | 0 |
| sadness | 3 | 0 | 0 | 0 |
| joy | 1 | 0 | 3 | 1 |
| guilt | 0 | 0 | 1 | 0 |
| neutral | 7 | 5 | 7 | 7 |

## Provenance coverage

Records: 800.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 800

