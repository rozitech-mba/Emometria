# s2m - s2b: anthropic/claude-opus-4.6, spanish

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 0 | 61.00 | 60.78 | 57.46 | 34.50 | 61.00 |
| s2b | 400 | 400 | 0 | 0 | 54.75 | 59.86 | 53.43 | 23.25 | 54.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +6.25 | +2.75 to +9.77 |
| balanced accuracy | +0.92 | -2.48 to +4.20 |
| macro f1 | +4.04 | +0.43 to +7.46 |
| neutral share | +11.25 | +8.00 to +14.54 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 71 (gained 39, lost 14, wrong to other wrong 18).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 16 | 8 | 22 | 6 |
| fear | 0 | 0 | 9 | 3 |
| sadness | 3 | 2 | 15 | 3 |
| joy | 4 | 1 | 16 | 0 |
| guilt | 0 | 0 | 6 | 1 |
| neutral | 48 | 28 | 3 | 1 |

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

