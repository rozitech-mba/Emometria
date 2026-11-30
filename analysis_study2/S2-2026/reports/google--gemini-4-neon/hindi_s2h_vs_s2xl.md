# s2h - s2xl: google/gemini-4-neon, hindi

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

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
| s2h | 400 | 400 | 0 | 0 | 42.50 | 42.05 | 39.85 | 24.50 | 42.50 |
| s2xl | 400 | 400 | 0 | 0 | 40.25 | 40.85 | 38.22 | 19.00 | 40.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.25 | -0.25 to +4.76 |
| balanced accuracy | +1.21 | -1.04 to +3.53 |
| macro f1 | +1.63 | -0.85 to +4.21 |
| neutral share | +5.50 | +3.01 to +8.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 41 (gained 18, lost 9, wrong to other wrong 14).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 2 | 0 | 17 | 0 |
| fear | 1 | 0 | 8 | 1 |
| sadness | 4 | 3 | 4 | 4 |
| joy | 7 | 4 | 6 | 4 |
| guilt | 3 | 1 | 4 | 0 |
| neutral | 24 | 10 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 94.25 | 91.77 to 96.49 | 40.25 | 39.50 | -0.75 | -2.51 to +1.00 |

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

