# s2x - s2a: google/gemini-4-neon, hindi

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 2 | 42.50 | 41.20 | 39.45 | 29.50 | 42.50 |
| s2a | 400 | 400 | 0 | 4 | 40.50 | 38.33 | 38.04 | 37.75 | 40.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.00 | -1.99 to +5.76 |
| balanced accuracy | +2.88 | -0.83 to +6.47 |
| macro f1 | +1.41 | -2.14 to +4.91 |
| neutral share | -8.25 | -12.75 to -3.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 113 (gained 36, lost 28, wrong to other wrong 49).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 45 | 13 | 27 | 4 |
| fear | 8 | 1 | 6 | 1 |
| sadness | 13 | 4 | 5 | 2 |
| joy | 18 | 6 | 8 | 2 |
| guilt | 2 | 1 | 5 | 2 |
| neutral | 27 | 11 | 60 | 17 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 95.75 | 93.73 to 97.52 | 42.50 | 42.50 | +0.00 | -1.50 to +1.50 |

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

