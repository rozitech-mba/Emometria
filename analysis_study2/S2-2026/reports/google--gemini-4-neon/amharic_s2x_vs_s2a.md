# s2x - s2a: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 2 | 55.75 | 61.47 | 54.87 | 21.00 | 55.75 |
| s2a | 400 | 400 | 0 | 2 | 53.50 | 55.50 | 52.24 | 39.00 | 53.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.25 | -3.00 to +7.75 |
| balanced accuracy | +5.97 | -0.09 to +12.29 |
| macro f1 | +2.62 | -2.64 to +8.03 |
| neutral share | -18.00 | -22.81 to -13.47 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 151 (gained 66, lost 57, wrong to other wrong 28).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 76 | 40 | 25 | 3 |
| fear | 5 | 3 | 8 | 2 |
| sadness | 17 | 4 | 9 | 1 |
| joy | 28 | 5 | 10 | 1 |
| guilt | 5 | 2 | 7 | 3 |
| neutral | 19 | 12 | 91 | 47 |
| invalid | 1 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 94.50 | 92.23 to 96.51 | 55.75 | 53.75 | -2.00 | -3.97 to -0.25 |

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

