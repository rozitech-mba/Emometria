# s2x - s2m: anthropic/claude-opus-4.6, amharic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2m | ethiopia_s2m.txt | f4f1c92b3abd44f934c2fb6d8c355572d62178d3db4d861608558da1ee7fdc02 | 861 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 51.00 | 59.34 | 50.26 | 12.25 | 51.00 |
| s2m | 400 | 400 | 0 | 0 | 56.25 | 63.97 | 54.76 | 25.25 | 56.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -5.25 | -9.27 to -1.00 |
| balanced accuracy | -4.63 | -8.65 to -1.09 |
| macro f1 | -4.50 | -8.13 to -0.93 |
| neutral share | -13.00 | -16.54 to -9.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 91 (gained 25, lost 46, wrong to other wrong 20).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 64 | 21 | 2 | 1 |
| fear | 2 | 0 | 5 | 1 |
| sadness | 3 | 0 | 21 | 5 |
| joy | 15 | 0 | 6 | 1 |
| guilt | 4 | 1 | 2 | 1 |
| neutral | 3 | 3 | 55 | 37 |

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

