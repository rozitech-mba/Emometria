# s2b - s2a: google/gemini-4-neon, english

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | usa_s2b.txt | 6e8994b4b447542d7f35d45ba7c624e5074f0354742e8a15dcdd2ff6b9d9e898 | 59 |
| s2a | usa_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/english_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 1 | 59.25 | 57.61 | 52.93 | 41.00 | 59.25 |
| s2a | 400 | 400 | 0 | 3 | 59.00 | 58.12 | 52.22 | 38.00 | 59.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.25 | -2.76 to +3.26 |
| balanced accuracy | -0.51 | -3.27 to +2.27 |
| macro f1 | +0.70 | -2.11 to +3.56 |
| neutral share | +3.00 | +0.00 to +6.17 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 53 (gained 20, lost 19, wrong to other wrong 14).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 20 | 5 | 15 | 5 |
| fear | 1 | 0 | 9 | 0 |
| sadness | 2 | 2 | 8 | 3 |
| joy | 3 | 0 | 3 | 2 |
| guilt | 1 | 0 | 2 | 0 |
| neutral | 26 | 13 | 14 | 9 |
| invalid | 0 | 0 | 2 | 0 |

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

