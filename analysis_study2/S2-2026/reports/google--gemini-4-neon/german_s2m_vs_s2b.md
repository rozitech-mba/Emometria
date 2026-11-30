# s2m - s2b: google/gemini-4-neon, german

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 0 | 42.00 | 51.42 | 25.57 | 37.25 | 42.00 |
| s2b | 400 | 400 | 0 | 0 | 44.75 | 55.13 | 28.48 | 41.25 | 44.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.75 | -6.25 to +0.75 |
| balanced accuracy | -3.71 | -14.67 to +3.56 |
| macro f1 | -2.91 | -7.55 to +0.67 |
| neutral share | -4.00 | -7.50 to -0.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 68 (gained 20, lost 31, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 24 | 2 | 21 | 2 |
| fear | 1 | 0 | 3 | 1 |
| sadness | 5 | 0 | 3 | 0 |
| joy | 15 | 1 | 6 | 0 |
| guilt | 5 | 0 | 1 | 0 |
| neutral | 18 | 17 | 34 | 28 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.50 | 94.51 to 98.25 | 44.75 | 45.50 | +0.75 | -0.75 to +2.49 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1200

