# s2x - s2m: anthropic/claude-opus-4.6, spanish

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2m | mexico_s2m.txt | 766e28c05847d43792d14439e74b4524ba4bd75169b8070fc915cfa26a666d53 | 716 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 55.25 | 58.85 | 53.41 | 29.50 | 55.25 |
| s2m | 400 | 400 | 0 | 0 | 61.00 | 60.78 | 57.46 | 34.50 | 61.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -5.75 | -9.25 to -2.25 |
| balanced accuracy | -1.93 | -5.16 to +1.32 |
| macro f1 | -4.05 | -7.46 to -0.50 |
| neutral share | -5.00 | -8.52 to -1.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 76 (gained 15, lost 38, wrong to other wrong 23).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 13 | 1 | 28 | 12 |
| fear | 12 | 3 | 1 | 0 |
| sadness | 14 | 2 | 3 | 2 |
| joy | 16 | 0 | 7 | 1 |
| guilt | 4 | 1 | 0 | 0 |
| neutral | 17 | 8 | 37 | 23 |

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

