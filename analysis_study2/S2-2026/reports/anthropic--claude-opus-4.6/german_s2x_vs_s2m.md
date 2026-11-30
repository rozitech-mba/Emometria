# s2x - s2m: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2m | germany_s2m.txt | 429d8d73e697a1ef7e4da362230fc9ac39e310d8284c1b0835f8bcb93f35b684 | 728 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 48.25 | 54.92 | 29.21 | 44.50 | 48.25 |
| s2m | 400 | 400 | 0 | 0 | 23.50 | 54.66 | 20.18 | 16.50 | 23.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +24.75 | +19.80 to +29.75 |
| balanced accuracy | +0.26 | -6.23 to +6.07 |
| macro f1 | +9.03 | +5.63 to +12.25 |
| neutral share | +28.00 | +23.06 to +32.83 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 162 (gained 113, lost 14, wrong to other wrong 35).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 28 | 2 | 67 | 4 |
| fear | 3 | 0 | 12 | 0 |
| sadness | 1 | 0 | 20 | 1 |
| joy | 5 | 0 | 50 | 1 |
| guilt | 3 | 0 | 3 | 0 |
| neutral | 122 | 111 | 10 | 8 |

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

