# s2m - s2b: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 0 | 23.50 | 54.66 | 20.18 | 16.50 | 23.50 |
| s2b | 400 | 400 | 0 | 0 | 35.25 | 55.12 | 24.15 | 29.75 | 35.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -11.75 | -16.00 to -7.52 |
| balanced accuracy | -0.45 | -5.32 to +5.28 |
| macro f1 | -3.97 | -6.14 to -1.67 |
| neutral share | -13.25 | -17.54 to -9.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 115 (gained 17, lost 64, wrong to other wrong 34).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 44 | 2 | 29 | 2 |
| fear | 8 | 0 | 5 | 0 |
| sadness | 11 | 1 | 5 | 0 |
| joy | 35 | 0 | 5 | 0 |
| guilt | 1 | 0 | 2 | 0 |
| neutral | 16 | 14 | 69 | 62 |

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

