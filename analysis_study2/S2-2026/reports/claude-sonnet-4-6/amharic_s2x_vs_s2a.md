# s2x - s2a: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2a | ethiopia_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 5 | 54.75 | 59.08 | 53.26 | 23.00 | 54.75 |
| s2a | 400 | 400 | 0 | 3 | 55.25 | 57.07 | 53.49 | 39.00 | 55.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.50 | -5.25 to +4.25 |
| balanced accuracy | +2.01 | -2.98 to +6.99 |
| macro f1 | -0.23 | -4.78 to +4.20 |
| neutral share | -16.00 | -20.50 to -11.72 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 121 (gained 46, lost 48, wrong to other wrong 27).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 61 | 27 | 11 | 1 |
| fear | 6 | 1 | 9 | 1 |
| sadness | 6 | 2 | 11 | 4 |
| joy | 24 | 6 | 4 | 0 |
| guilt | 5 | 0 | 5 | 2 |
| neutral | 14 | 10 | 78 | 40 |
| invalid | 5 | 0 | 3 | 0 |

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

