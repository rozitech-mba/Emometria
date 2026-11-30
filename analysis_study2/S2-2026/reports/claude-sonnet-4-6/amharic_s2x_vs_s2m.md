# s2x - s2m: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 5 | 54.75 | 59.08 | 53.26 | 23.00 | 54.75 |
| s2m | 400 | 400 | 0 | 12 | 57.00 | 55.99 | 53.06 | 39.75 | 57.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.25 | -6.50 to +2.00 |
| balanced accuracy | +3.09 | -1.52 to +7.81 |
| macro f1 | +0.20 | -3.91 to +4.34 |
| neutral share | -16.75 | -20.50 to -13.18 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -7.75 to +3.23 (alpha 0.0125); cluster-swap p = 0.3578; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 101 (gained 33, lost 42, wrong to other wrong 26).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 67 | 23 | 2 | 1 |
| fear | 5 | 2 | 7 | 0 |
| sadness | 7 | 1 | 13 | 4 |
| joy | 17 | 5 | 0 | 0 |
| guilt | 5 | 2 | 5 | 1 |
| neutral | 0 | 0 | 67 | 36 |
| invalid | 0 | 0 | 7 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 98.50 | 97.24 to 99.50 | 54.75 | 55.00 | +0.25 | -0.50 to +1.25 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 1200

