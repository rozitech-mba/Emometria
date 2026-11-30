# s2x - s2a: anthropic/claude-opus-4.6, hindi

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |
| s2a | india_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 38.75 | 38.01 | 36.70 | 26.75 | 38.75 |
| s2a | 400 | 400 | 0 | 0 | 36.00 | 36.89 | 34.92 | 18.25 | 36.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.75 | -0.76 to +6.47 |
| balanced accuracy | +1.12 | -2.19 to +4.43 |
| macro f1 | +1.77 | -1.47 to +5.01 |
| neutral share | +8.50 | +4.74 to +12.28 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 95 (gained 33, lost 22, wrong to other wrong 40).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 11 | 3 | 47 | 8 |
| fear | 7 | 1 | 3 | 1 |
| sadness | 5 | 2 | 16 | 7 |
| joy | 20 | 5 | 13 | 1 |
| guilt | 4 | 1 | 2 | 0 |
| neutral | 48 | 21 | 14 | 5 |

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

