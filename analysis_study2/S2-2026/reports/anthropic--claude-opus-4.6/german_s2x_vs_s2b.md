# s2x - s2b: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 48.25 | 54.92 | 29.21 | 44.50 | 48.25 |
| s2b | 400 | 400 | 0 | 0 | 35.25 | 55.12 | 24.15 | 29.75 | 35.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +13.00 | +9.27 to +16.75 |
| balanced accuracy | -0.19 | -3.62 to +2.61 |
| macro f1 | +5.06 | +2.63 to +7.31 |
| neutral share | +14.75 | +11.03 to +18.55 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 80 (gained 58, lost 6, wrong to other wrong 16).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 12 | 0 | 36 | 2 |
| fear | 0 | 0 | 6 | 0 |
| sadness | 2 | 0 | 15 | 0 |
| joy | 2 | 0 | 17 | 1 |
| guilt | 1 | 0 | 2 | 0 |
| neutral | 63 | 58 | 4 | 3 |

## Provenance coverage

Records: 800.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 800

