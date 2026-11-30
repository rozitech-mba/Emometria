# s2b - s2a: anthropic/claude-opus-4.6, spanish

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |
| s2a | mexico_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 0 | 54.75 | 59.86 | 53.43 | 23.25 | 54.75 |
| s2a | 400 | 400 | 0 | 0 | 54.00 | 60.74 | 53.66 | 18.75 | 54.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.75 | -3.01 to +4.49 |
| balanced accuracy | -0.88 | -4.13 to +2.30 |
| macro f1 | -0.24 | -3.47 to +2.88 |
| neutral share | +4.50 | +1.00 to +8.02 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 73 (gained 29, lost 26, wrong to other wrong 18).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 7 | 2 | 37 | 12 |
| fear | 0 | 0 | 4 | 2 |
| sadness | 8 | 2 | 10 | 1 |
| joy | 22 | 1 | 4 | 0 |
| guilt | 2 | 1 | 2 | 1 |
| neutral | 34 | 23 | 16 | 10 |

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

