# s2b - s2a: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | ethiopia_s2b.txt | e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec | 55 |
| s2a | ethiopia_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 1 | 58.00 | 65.42 | 57.34 | 24.50 | 58.00 |
| s2a | 400 | 400 | 0 | 2 | 53.50 | 55.50 | 52.24 | 39.00 | 53.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +4.50 | -0.50 to +9.52 |
| balanced accuracy | +9.92 | +4.20 to +15.62 |
| macro f1 | +5.10 | +0.21 to +10.10 |
| neutral share | -14.50 | -19.00 to -10.03 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 124 (gained 61, lost 43, wrong to other wrong 20).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 49 | 33 | 24 | 3 |
| fear | 8 | 4 | 6 | 1 |
| sadness | 21 | 5 | 5 | 0 |
| joy | 27 | 5 | 8 | 0 |
| guilt | 2 | 2 | 5 | 2 |
| neutral | 17 | 12 | 75 | 37 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.25 | 94.24 to 98.00 | 58.00 | 57.00 | -1.00 | -2.75 to +0.75 |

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

