# s2x - s2a: google/gemini-4-neon, spanish

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 1 | 60.50 | 59.66 | 57.44 | 39.75 | 60.50 |
| s2a | 400 | 400 | 0 | 3 | 61.75 | 59.78 | 58.02 | 37.25 | 61.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.25 | -5.49 to +3.00 |
| balanced accuracy | -0.11 | -4.73 to +4.53 |
| macro f1 | -0.58 | -5.09 to +3.94 |
| neutral share | +2.50 | -1.50 to +6.47 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 94 (gained 35, lost 40, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 10 | 3 | 39 | 12 |
| fear | 3 | 2 | 11 | 2 |
| sadness | 9 | 3 | 6 | 3 |
| joy | 28 | 2 | 5 | 1 |
| guilt | 6 | 4 | 3 | 2 |
| neutral | 38 | 21 | 28 | 20 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 98.00 | 96.50 to 99.25 | 60.50 | 60.50 | +0.00 | -1.00 to +1.00 |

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

