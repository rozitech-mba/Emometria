# s2x - s2a: google/gemini-4-neon, german

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2a | germany_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 49.75 | 47.81 | 28.79 | 47.00 | 49.75 |
| s2a | 400 | 400 | 0 | 3 | 40.50 | 52.56 | 24.54 | 37.25 | 40.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +9.25 | +4.99 to +13.53 |
| balanced accuracy | -4.75 | -17.31 to +4.24 |
| macro f1 | +4.25 | -0.65 to +8.76 |
| neutral share | +9.75 | +5.50 to +14.04 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 103 (gained 59, lost 22, wrong to other wrong 22).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 41 | 2 | 22 | 1 |
| fear | 0 | 0 | 15 | 1 |
| sadness | 0 | 0 | 13 | 0 |
| joy | 1 | 0 | 19 | 0 |
| guilt | 1 | 0 | 10 | 1 |
| neutral | 60 | 57 | 21 | 19 |
| invalid | 0 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 97.25 | 95.50 to 98.75 | 49.75 | 49.50 | -0.25 | -1.75 to +1.25 |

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

