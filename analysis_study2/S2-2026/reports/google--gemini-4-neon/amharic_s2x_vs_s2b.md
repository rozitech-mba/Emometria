# s2x - s2b: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2b | ethiopia_s2b.txt | e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec | 55 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 2 | 55.75 | 61.47 | 54.87 | 21.00 | 55.75 |
| s2b | 400 | 400 | 0 | 1 | 58.00 | 65.42 | 57.34 | 24.50 | 58.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.25 | -5.25 to +0.50 |
| balanced accuracy | -3.94 | -8.46 to +0.30 |
| macro f1 | -2.47 | -6.13 to +0.88 |
| neutral share | -3.50 | -6.25 to -1.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -6.02 to +1.25 (alpha 0.0125); cluster-swap p = 0.1801; Bonferroni-adjusted p = 0.7204.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 51 (gained 13, lost 22, wrong to other wrong 16).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 30 | 8 | 4 | 1 |
| fear | 1 | 1 | 6 | 3 |
| sadness | 4 | 0 | 12 | 2 |
| joy | 4 | 0 | 5 | 1 |
| guilt | 3 | 0 | 2 | 1 |
| neutral | 8 | 4 | 22 | 14 |
| invalid | 1 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.25 | 94.24 to 98.00 | 58.00 | 57.00 | -1.00 | -2.75 to +0.75 |
| s2x | 400 | 94.50 | 92.23 to 96.51 | 55.75 | 53.75 | -2.00 | -3.97 to -0.25 |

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

