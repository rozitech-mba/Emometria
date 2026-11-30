# s2x - s2b: claude-sonnet-5-5, german

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 61.00 | 47.83 | 32.47 | 62.00 | 61.00 |
| s2b | 400 | 400 | 0 | 0 | 51.00 | 50.40 | 28.71 | 49.25 | 51.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +10.00 | +6.25 to +13.97 |
| balanced accuracy | -2.58 | -6.91 to +1.10 |
| macro f1 | +3.75 | +0.22 to +7.16 |
| neutral share | +12.75 | +9.02 to +16.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 67 (gained 51, lost 11, wrong to other wrong 5).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 8 | 0 | 29 | 3 |
| fear | 0 | 0 | 8 | 0 |
| sadness | 1 | 0 | 2 | 0 |
| joy | 1 | 0 | 12 | 2 |
| guilt | 0 | 0 | 10 | 0 |
| neutral | 57 | 51 | 6 | 6 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 94.75 | 92.48 to 96.76 | 51.00 | 51.25 | +0.25 | -1.75 to +2.25 |
| s2x | 400 | 95.25 | 93.00 to 97.25 | 61.00 | 60.00 | -1.00 | -3.01 to +1.00 |

## Provenance coverage

Records: 1600.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 1600

