# s2x - s2a: google/gemini-4-neon, arabic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | uae_s2x.txt | 46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e | 735 |
| s2a | uae_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 51.25 | 59.02 | 46.70 | 27.25 | 51.25 |
| s2a | 400 | 400 | 0 | 2 | 52.50 | 57.39 | 46.93 | 38.25 | 52.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.25 | -6.25 to +3.73 |
| balanced accuracy | +1.63 | -5.52 to +8.82 |
| macro f1 | -0.23 | -5.83 to +5.23 |
| neutral share | -11.00 | -15.75 to -6.27 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 133 (gained 49, lost 54, wrong to other wrong 30).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 56 | 27 | 26 | 5 |
| fear | 5 | 2 | 12 | 3 |
| sadness | 9 | 1 | 6 | 2 |
| joy | 32 | 2 | 11 | 0 |
| guilt | 5 | 1 | 6 | 1 |
| neutral | 26 | 16 | 70 | 43 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 96.25 | 94.25 to 98.00 | 51.25 | 53.00 | +1.75 | +0.25 to +3.50 |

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

