# s2x - s2a: anthropic/claude-opus-4.6, english

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | usa_s2x.txt | 2bf660812e9d3807e1837230615a1ea4932ff3c4b0b6dd5818e109d75b2477aa | 808 |
| s2a | usa_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/english_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 56.25 | 54.08 | 49.16 | 41.75 | 56.25 |
| s2a | 400 | 400 | 0 | 0 | 47.50 | 56.88 | 46.32 | 18.75 | 47.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +8.75 | +4.01 to +13.28 |
| balanced accuracy | -2.80 | -6.05 to +0.30 |
| macro f1 | +2.84 | -0.52 to +6.07 |
| neutral share | +23.00 | +18.80 to +27.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 114 (gained 62, lost 27, wrong to other wrong 25).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 11 | 1 | 56 | 11 |
| fear | 1 | 0 | 8 | 0 |
| sadness | 0 | 0 | 24 | 8 |
| joy | 6 | 0 | 23 | 7 |
| guilt | 3 | 0 | 2 | 0 |
| neutral | 93 | 61 | 1 | 1 |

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

