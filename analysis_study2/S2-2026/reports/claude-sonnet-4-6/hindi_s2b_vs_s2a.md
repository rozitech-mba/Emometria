# s2b - s2a: claude-sonnet-4-6, hindi

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |
| s2a | india_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 6 | 39.00 | 36.67 | 36.05 | 38.25 | 39.00 |
| s2a | 400 | 400 | 0 | 4 | 39.75 | 37.57 | 37.16 | 38.25 | 39.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.75 | -3.50 to +2.00 |
| balanced accuracy | -0.90 | -3.39 to +1.47 |
| macro f1 | -1.11 | -3.74 to +1.38 |
| neutral share | +0.00 | -3.25 to +3.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 64 (gained 14, lost 17, wrong to other wrong 33).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 28 | 3 | 7 | 1 |
| fear | 2 | 0 | 11 | 1 |
| sadness | 1 | 0 | 8 | 4 |
| joy | 4 | 1 | 7 | 2 |
| guilt | 3 | 1 | 7 | 1 |
| neutral | 22 | 9 | 22 | 8 |
| invalid | 4 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 100.00 | 100.00 to 100.00 | 39.00 | 39.00 | +0.00 | +0.00 to +0.00 |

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

