# s2m - s2b: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | india_s2m.txt | b9bbaeac3144566e94394eaf5a233fc62ee341a31d8e53ea51ec037df9745096 | 823 |
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 87 | 35.00 | 32.21 | 36.02 | 32.25 | 35.00 |
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.02 | 37.29 | 31.75 | 39.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -4.25 | -7.75 to -0.75 |
| balanced accuracy | -5.81 | -9.31 to -2.38 |
| macro f1 | -1.27 | -4.72 to +2.10 |
| neutral share | +0.50 | -3.26 to +4.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 133 (gained 16, lost 33, wrong to other wrong 84).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 1 | 63 | 14 |
| fear | 0 | 0 | 16 | 6 |
| sadness | 4 | 1 | 12 | 3 |
| joy | 9 | 4 | 5 | 0 |
| guilt | 1 | 1 | 8 | 1 |
| neutral | 31 | 9 | 29 | 9 |
| invalid | 87 | 0 | 0 | 0 |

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

