# s2b - s2a: claude-sonnet-5-5, english

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | usa_s2b.txt | 6e8994b4b447542d7f35d45ba7c624e5074f0354742e8a15dcdd2ff6b9d9e898 | 59 |
| s2a | usa_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/english_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 2 | 61.75 | 57.33 | 52.65 | 45.00 | 61.75 |
| s2a | 400 | 400 | 0 | 0 | 58.25 | 54.95 | 49.42 | 45.00 | 58.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +3.50 | +0.25 to +6.98 |
| balanced accuracy | +2.37 | -0.10 to +4.89 |
| macro f1 | +3.23 | +0.26 to +6.10 |
| neutral share | +0.00 | -3.51 to +3.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 67 (gained 30, lost 16, wrong to other wrong 21).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 25 | 7 | 10 | 0 |
| fear | 5 | 0 | 6 | 0 |
| sadness | 0 | 0 | 13 | 3 |
| joy | 9 | 5 | 7 | 2 |
| guilt | 1 | 0 | 6 | 0 |
| neutral | 25 | 18 | 25 | 11 |
| invalid | 2 | 0 | 0 | 0 |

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

