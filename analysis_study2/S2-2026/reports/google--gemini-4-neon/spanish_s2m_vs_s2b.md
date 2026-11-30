# s2m - s2b: google/gemini-4-neon, spanish

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | mexico_s2m.txt | 766e28c05847d43792d14439e74b4524ba4bd75169b8070fc915cfa26a666d53 | 716 |
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 0 | 66.25 | 58.14 | 58.20 | 42.50 | 66.25 |
| s2b | 400 | 400 | 0 | 2 | 58.50 | 58.85 | 55.63 | 33.00 | 58.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +7.75 | +3.74 to +11.94 |
| balanced accuracy | -0.70 | -4.74 to +3.14 |
| macro f1 | +2.57 | -1.69 to +6.61 |
| neutral share | +9.50 | +5.74 to +13.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 88 (gained 51, lost 20, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 29 | 11 | 20 | 3 |
| fear | 1 | 0 | 6 | 3 |
| sadness | 4 | 2 | 17 | 5 |
| joy | 1 | 0 | 21 | 2 |
| guilt | 0 | 0 | 7 | 3 |
| neutral | 53 | 38 | 15 | 4 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.25 | 93.02 to 97.25 | 58.50 | 60.25 | +1.75 | +0.00 to +3.51 |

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

