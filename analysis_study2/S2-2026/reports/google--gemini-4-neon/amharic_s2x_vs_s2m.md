# s2x - s2m: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2m | ethiopia_s2m.txt | f4f1c92b3abd44f934c2fb6d8c355572d62178d3db4d861608558da1ee7fdc02 | 861 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 2 | 55.75 | 61.47 | 54.87 | 21.00 | 55.75 |
| s2m | 400 | 400 | 0 | 1 | 57.50 | 63.44 | 55.72 | 25.75 | 57.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.75 | -4.74 to +1.00 |
| balanced accuracy | -1.96 | -5.59 to +1.55 |
| macro f1 | -0.85 | -4.08 to +2.18 |
| neutral share | -4.75 | -7.48 to -2.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -5.50 to +1.75 (alpha 0.0125); cluster-swap p = 0.3109; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 49 (gained 14, lost 21, wrong to other wrong 14).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 29 | 10 | 1 | 0 |
| fear | 1 | 1 | 7 | 1 |
| sadness | 4 | 0 | 11 | 2 |
| joy | 7 | 0 | 3 | 1 |
| guilt | 2 | 0 | 3 | 1 |
| neutral | 5 | 3 | 24 | 16 |
| invalid | 1 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 94.50 | 92.23 to 96.51 | 55.75 | 53.75 | -2.00 | -3.97 to -0.25 |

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

