# s2x - s2a: anthropic/claude-opus-4.6, amharic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2a | ethiopia_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 51.00 | 59.34 | 50.26 | 12.25 | 51.00 |
| s2a | 400 | 400 | 0 | 0 | 48.50 | 59.38 | 49.89 | 18.25 | 48.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.50 | -2.26 to +7.27 |
| balanced accuracy | -0.04 | -5.42 to +5.17 |
| macro f1 | +0.37 | -4.20 to +4.79 |
| neutral share | -6.00 | -10.28 to -1.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 130 (gained 53, lost 43, wrong to other wrong 34).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 61 | 24 | 28 | 1 |
| fear | 5 | 0 | 6 | 2 |
| sadness | 4 | 1 | 28 | 6 |
| joy | 29 | 5 | 15 | 2 |
| guilt | 4 | 2 | 2 | 1 |
| neutral | 27 | 21 | 51 | 31 |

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

