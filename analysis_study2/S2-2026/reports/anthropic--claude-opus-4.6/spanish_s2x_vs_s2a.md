# s2x - s2a: anthropic/claude-opus-4.6, spanish

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2a | mexico_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 55.25 | 58.85 | 53.41 | 29.50 | 55.25 |
| s2a | 400 | 400 | 0 | 0 | 54.00 | 60.74 | 53.66 | 18.75 | 54.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.25 | -3.01 to +5.72 |
| balanced accuracy | -1.90 | -5.35 to +1.65 |
| macro f1 | -0.25 | -3.91 to +3.45 |
| neutral share | +10.75 | +6.77 to +14.79 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 101 (gained 40, lost 35, wrong to other wrong 26).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 7 | 2 | 58 | 21 |
| fear | 4 | 0 | 6 | 2 |
| sadness | 9 | 2 | 12 | 2 |
| joy | 23 | 1 | 8 | 0 |
| guilt | 2 | 1 | 4 | 1 |
| neutral | 56 | 34 | 13 | 9 |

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

