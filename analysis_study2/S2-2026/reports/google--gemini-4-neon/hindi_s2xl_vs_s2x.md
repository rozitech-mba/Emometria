# s2xl - s2x: google/gemini-4-neon, hindi

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | india_s2xl.txt | f69eeb8d2814fc7518a8d572ce463224585d0fb0de0fb342d6984a559e2196f1 | 905 |
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

Cue dose (hindi, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; IN-36, IN-41b); cues slot 44 words, 59 tokens (count_tokens), 81 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 40.25 | 40.85 | 38.22 | 19.00 | 40.25 |
| s2x | 400 | 400 | 0 | 2 | 42.50 | 41.20 | 39.45 | 29.50 | 42.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.25 | -5.24 to +0.50 |
| balanced accuracy | -0.36 | -2.87 to +2.21 |
| macro f1 | -1.23 | -3.73 to +1.32 |
| neutral share | -10.50 | -13.65 to -7.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -6.00 to +1.37 (alpha 0.0125); cluster-swap p = 0.1757; Bonferroni-adjusted p = 0.7030.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 59 (gained 13, lost 22, wrong to other wrong 24).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 35 | 5 | 2 | 0 |
| fear | 8 | 1 | 2 | 0 |
| sadness | 6 | 5 | 2 | 1 |
| joy | 6 | 2 | 7 | 4 |
| guilt | 3 | 0 | 1 | 0 |
| neutral | 1 | 0 | 43 | 17 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 95.75 | 93.73 to 97.52 | 42.50 | 42.50 | +0.00 | -1.50 to +1.50 |
| s2xl | 400 | 94.25 | 91.77 to 96.49 | 40.25 | 39.50 | -0.75 | -2.51 to +1.00 |

## Provenance coverage

Records: 1600.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1600

