# s2x - s2a: claude-sonnet-5-5, english

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 59.75 | 55.67 | 54.19 | 48.50 | 59.75 |
| s2a | 400 | 400 | 0 | 0 | 58.25 | 54.95 | 49.42 | 45.00 | 58.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.50 | -3.01 to +6.00 |
| balanced accuracy | +0.72 | -3.06 to +4.73 |
| macro f1 | +4.77 | +0.42 to +9.05 |
| neutral share | +3.50 | -1.25 to +8.23 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 112 (gained 44, lost 38, wrong to other wrong 30).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 48 | 6 | 23 | 7 |
| fear | 0 | 0 | 18 | 0 |
| sadness | 0 | 0 | 16 | 5 |
| joy | 9 | 4 | 6 | 2 |
| guilt | 3 | 2 | 11 | 0 |
| neutral | 52 | 32 | 38 | 24 |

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

