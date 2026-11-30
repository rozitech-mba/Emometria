# s2b - s2a: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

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
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.02 | 37.29 | 31.75 | 39.25 |
| s2a | 400 | 400 | 0 | 0 | 39.50 | 35.66 | 35.29 | 46.25 | 39.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.25 | -3.75 to +3.23 |
| balanced accuracy | +2.36 | -0.96 to +5.80 |
| macro f1 | +2.00 | -1.31 to +5.39 |
| neutral share | -14.50 | -18.75 to -10.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 110 (gained 24, lost 25, wrong to other wrong 61).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 54 | 8 | 8 | 2 |
| fear | 16 | 5 | 10 | 0 |
| sadness | 9 | 3 | 9 | 2 |
| joy | 13 | 6 | 10 | 3 |
| guilt | 5 | 1 | 2 | 0 |
| neutral | 13 | 1 | 71 | 18 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.00 | 92.75 to 97.01 | 39.25 | 40.00 | +0.75 | -0.50 to +2.01 |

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

