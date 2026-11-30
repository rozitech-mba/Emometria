# s2m - s2b: claude-sonnet-5-5, german

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | germany_s2m.txt | 429d8d73e697a1ef7e4da362230fc9ac39e310d8284c1b0835f8bcb93f35b684 | 728 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 27 | 44.25 | 50.09 | 26.97 | 40.75 | 44.25 |
| s2b | 400 | 400 | 0 | 0 | 51.00 | 50.40 | 28.71 | 49.25 | 51.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -6.75 | -11.03 to -2.26 |
| balanced accuracy | -0.31 | -4.41 to +3.99 |
| macro f1 | -1.74 | -4.25 to +0.89 |
| neutral share | -8.50 | -13.00 to -4.01 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 100 (gained 27, lost 54, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 20 | 1 | 30 | 2 |
| fear | 4 | 0 | 6 | 0 |
| sadness | 6 | 0 | 1 | 0 |
| joy | 13 | 2 | 3 | 0 |
| guilt | 5 | 0 | 1 | 0 |
| neutral | 25 | 24 | 59 | 52 |
| invalid | 27 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 94.75 | 92.48 to 96.76 | 51.00 | 51.25 | +0.25 | -1.75 to +2.25 |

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

