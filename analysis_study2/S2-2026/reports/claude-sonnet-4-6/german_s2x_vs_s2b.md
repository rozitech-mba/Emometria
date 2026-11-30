# s2x - s2b: claude-sonnet-4-6, german

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 1 | 59.25 | 52.50 | 31.02 | 57.25 | 59.25 |
| s2b | 400 | 400 | 0 | 2 | 45.50 | 52.59 | 26.10 | 42.25 | 45.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +13.75 | +10.00 to +17.54 |
| balanced accuracy | -0.09 | -5.43 to +4.25 |
| macro f1 | +4.92 | +1.51 to +8.07 |
| neutral share | +15.00 | +11.25 to +18.80 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +9.02 to +18.55 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 77 (gained 61, lost 6, wrong to other wrong 10).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 9 | 1 | 29 | 1 |
| fear | 1 | 0 | 7 | 0 |
| sadness | 1 | 0 | 19 | 1 |
| joy | 0 | 0 | 10 | 1 |
| guilt | 1 | 0 | 6 | 0 |
| neutral | 64 | 60 | 4 | 3 |
| invalid | 1 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.50 | 98.75 to 100.00 | 45.50 | 45.50 | +0.00 | -0.75 to +0.75 |
| s2x | 400 | 100.00 | 100.00 to 100.00 | 59.25 | 59.25 | +0.00 | +0.00 to +0.00 |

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

