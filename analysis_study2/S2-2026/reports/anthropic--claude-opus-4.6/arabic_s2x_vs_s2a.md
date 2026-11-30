# s2x - s2a: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 41.50 | 57.76 | 41.39 | 15.75 | 41.50 |
| s2a | 400 | 400 | 0 | 0 | 42.50 | 58.74 | 42.26 | 18.75 | 42.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.00 | -5.50 to +3.50 |
| balanced accuracy | -0.98 | -4.83 to +2.76 |
| macro f1 | -0.87 | -4.22 to +2.52 |
| neutral share | -3.00 | -7.27 to +1.24 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 115 (gained 39, lost 43, wrong to other wrong 33).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 39 | 13 | 35 | 8 |
| fear | 6 | 0 | 8 | 0 |
| sadness | 9 | 0 | 17 | 3 |
| joy | 27 | 2 | 9 | 1 |
| guilt | 3 | 0 | 3 | 0 |
| neutral | 31 | 24 | 43 | 31 |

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

