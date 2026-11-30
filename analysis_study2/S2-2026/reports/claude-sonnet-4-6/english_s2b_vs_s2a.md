# s2b - s2a: claude-sonnet-4-6, english

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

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
| s2b | 400 | 400 | 0 | 7 | 56.25 | 53.38 | 49.35 | 44.25 | 56.25 |
| s2a | 400 | 400 | 0 | 5 | 54.75 | 55.64 | 49.04 | 38.50 | 54.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.50 | -1.25 to +4.26 |
| balanced accuracy | -2.26 | -5.48 to +0.57 |
| macro f1 | +0.31 | -2.58 to +2.99 |
| neutral share | +5.75 | +3.00 to +8.66 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 53 (gained 19, lost 13, wrong to other wrong 21).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 18 | 2 | 12 | 0 |
| fear | 2 | 0 | 7 | 0 |
| sadness | 0 | 0 | 8 | 3 |
| joy | 0 | 0 | 10 | 5 |
| guilt | 0 | 0 | 8 | 2 |
| neutral | 28 | 17 | 5 | 3 |
| invalid | 5 | 0 | 3 | 0 |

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

