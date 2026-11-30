# s2b - s2a: google/gemini-4-neon, hindi

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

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
| s2b | 400 | 400 | 0 | 3 | 40.50 | 39.70 | 37.93 | 25.75 | 40.50 |
| s2a | 400 | 400 | 0 | 4 | 40.50 | 38.33 | 38.04 | 37.75 | 40.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.00 | -3.26 to +3.26 |
| balanced accuracy | +1.38 | -1.64 to +4.49 |
| macro f1 | -0.10 | -3.21 to +3.02 |
| neutral share | -12.00 | -15.79 to -8.23 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 91 (gained 23, lost 23, wrong to other wrong 45).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 43 | 9 | 13 | 1 |
| fear | 9 | 1 | 6 | 1 |
| sadness | 12 | 4 | 5 | 2 |
| joy | 17 | 5 | 4 | 2 |
| guilt | 1 | 0 | 5 | 1 |
| neutral | 9 | 4 | 57 | 16 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.00 | 94.00 to 97.76 | 40.50 | 40.00 | -0.50 | -2.01 to +1.00 |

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

