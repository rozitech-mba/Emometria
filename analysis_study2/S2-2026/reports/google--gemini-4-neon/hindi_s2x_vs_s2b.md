# s2x - s2b: google/gemini-4-neon, hindi

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 2 | 42.50 | 41.20 | 39.45 | 29.50 | 42.50 |
| s2b | 400 | 400 | 0 | 3 | 40.50 | 39.70 | 37.93 | 25.75 | 40.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.00 | -0.50 to +4.50 |
| balanced accuracy | +1.50 | -0.84 to +3.79 |
| macro f1 | +1.52 | -0.58 to +3.59 |
| neutral share | +3.75 | +1.00 to +6.52 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -1.25 to +5.26 (alpha 0.0125); cluster-swap p = 0.1643; Bonferroni-adjusted p = 0.6572.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 43 (gained 17, lost 9, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 9 | 5 | 21 | 4 |
| fear | 2 | 0 | 3 | 0 |
| sadness | 4 | 1 | 3 | 1 |
| joy | 2 | 1 | 5 | 0 |
| guilt | 2 | 1 | 1 | 1 |
| neutral | 24 | 9 | 9 | 3 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.00 | 94.00 to 97.76 | 40.50 | 40.00 | -0.50 | -2.01 to +1.00 |
| s2x | 400 | 95.75 | 93.73 to 97.52 | 42.50 | 42.50 | +0.00 | -1.50 to +1.50 |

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

