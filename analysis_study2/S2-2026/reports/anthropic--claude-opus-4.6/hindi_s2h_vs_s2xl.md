# s2h - s2xl: anthropic/claude-opus-4.6, hindi

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | india_s2h.txt | a85b7feae1e4dd6bf69caa3081862b21038d9e86f5ba7f3afe0af59a61b33461 | 901 |
| s2xl | india_s2xl.txt | f69eeb8d2814fc7518a8d572ce463224585d0fb0de0fb342d6984a559e2196f1 | 905 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

Cue dose (hindi, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; IN-36, IN-41b); cues slot 44 words, 59 tokens (count_tokens), 81 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 0 | 38.50 | 38.47 | 36.70 | 21.25 | 38.50 |
| s2xl | 400 | 400 | 0 | 0 | 38.75 | 38.67 | 36.63 | 20.50 | 38.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.25 | -2.26 to +1.75 |
| balanced accuracy | -0.21 | -2.09 to +1.69 |
| macro f1 | +0.07 | -1.72 to +1.92 |
| neutral share | +0.75 | -1.50 to +3.01 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 36 (gained 8, lost 9, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 16 | 1 | 6 | 2 |
| fear | 2 | 1 | 2 | 0 |
| sadness | 0 | 0 | 11 | 3 |
| joy | 3 | 1 | 6 | 0 |
| guilt | 3 | 0 | 2 | 0 |
| neutral | 12 | 5 | 9 | 4 |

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

