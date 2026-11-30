# s2x - s2a: claude-sonnet-4-6, english

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | usa_s2x.txt | 2bf660812e9d3807e1837230615a1ea4932ff3c4b0b6dd5818e109d75b2477aa | 808 |
| s2a | usa_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/english_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 1 | 56.50 | 53.54 | 49.84 | 45.75 | 56.50 |
| s2a | 400 | 400 | 0 | 5 | 54.75 | 55.64 | 49.04 | 38.50 | 54.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.75 | -2.00 to +5.26 |
| balanced accuracy | -2.10 | -5.41 to +0.89 |
| macro f1 | +0.80 | -2.54 to +3.94 |
| neutral share | +7.25 | +3.51 to +11.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 81 (gained 30, lost 23, wrong to other wrong 28).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 28 | 3 | 25 | 6 |
| fear | 1 | 0 | 13 | 0 |
| sadness | 4 | 1 | 9 | 3 |
| joy | 3 | 0 | 8 | 4 |
| guilt | 1 | 0 | 7 | 1 |
| neutral | 44 | 26 | 15 | 9 |
| invalid | 0 | 0 | 4 | 0 |

## Provenance coverage

Records: 800.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 800

