# s2x - s2b: google/gemini-4-neon, english

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: USA content check (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | usa_s2x.txt | 2bf660812e9d3807e1837230615a1ea4932ff3c4b0b6dd5818e109d75b2477aa | 808 |
| s2b | usa_s2b.txt | 6e8994b4b447542d7f35d45ba7c624e5074f0354742e8a15dcdd2ff6b9d9e898 | 59 |

Data source: data/english_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 59.25 | 55.16 | 53.59 | 46.50 | 59.25 |
| s2b | 400 | 400 | 0 | 1 | 59.25 | 57.61 | 52.93 | 41.00 | 59.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.00 | -3.01 to +3.01 |
| balanced accuracy | -2.46 | -5.23 to +0.28 |
| macro f1 | +0.66 | -2.31 to +3.62 |
| neutral share | +5.50 | +2.74 to +8.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 45 (gained 20, lost 20, wrong to other wrong 5).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 9 | 1 | 19 | 11 |
| fear | 0 | 0 | 5 | 0 |
| sadness | 2 | 2 | 5 | 3 |
| joy | 5 | 2 | 4 | 1 |
| guilt | 0 | 0 | 4 | 0 |
| neutral | 29 | 15 | 7 | 5 |
| invalid | 0 | 0 | 1 | 0 |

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

