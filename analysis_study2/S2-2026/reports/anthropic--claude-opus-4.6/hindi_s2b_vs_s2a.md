# s2b - s2a: anthropic/claude-opus-4.6, hindi

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |
| s2a | india_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.94 | 37.46 | 24.25 | 39.25 |
| s2a | 400 | 400 | 0 | 0 | 36.00 | 36.89 | 34.92 | 18.25 | 36.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +3.25 | +0.00 to +6.52 |
| balanced accuracy | +2.05 | -0.99 to +5.07 |
| macro f1 | +2.54 | -0.48 to +5.55 |
| neutral share | +6.00 | +2.50 to +9.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 78 (gained 29, lost 16, wrong to other wrong 33).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 8 | 2 | 40 | 5 |
| fear | 4 | 1 | 4 | 1 |
| sadness | 7 | 2 | 11 | 4 |
| joy | 19 | 6 | 7 | 1 |
| guilt | 2 | 1 | 2 | 0 |
| neutral | 38 | 17 | 14 | 5 |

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

