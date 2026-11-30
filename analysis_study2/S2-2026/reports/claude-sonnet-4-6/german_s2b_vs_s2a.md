# s2b - s2a: claude-sonnet-4-6, german

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |
| s2a | germany_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 2 | 45.50 | 52.59 | 26.10 | 42.25 | 45.50 |
| s2a | 400 | 400 | 0 | 6 | 41.50 | 53.63 | 24.76 | 38.00 | 41.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +4.00 | +1.25 to +6.75 |
| balanced accuracy | -1.04 | -5.47 to +1.21 |
| macro f1 | +1.34 | -0.89 to +3.28 |
| neutral share | +4.25 | +1.50 to +7.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 49 (gained 23, lost 7, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 14 | 0 | 9 | 0 |
| fear | 1 | 0 | 10 | 0 |
| sadness | 6 | 0 | 5 | 1 |
| joy | 2 | 0 | 7 | 0 |
| guilt | 1 | 0 | 6 | 0 |
| neutral | 24 | 23 | 7 | 6 |
| invalid | 1 | 0 | 5 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.50 | 98.75 to 100.00 | 45.50 | 45.50 | +0.00 | -0.75 to +0.75 |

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

