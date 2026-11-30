# s2b - s2a: anthropic/claude-opus-4.6, amharic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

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
| s2b | 400 | 400 | 0 | 0 | 55.00 | 65.04 | 54.13 | 19.00 | 55.00 |
| s2a | 400 | 400 | 0 | 0 | 48.50 | 59.38 | 49.89 | 18.25 | 48.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +6.50 | +2.51 to +10.45 |
| balanced accuracy | +5.66 | +1.44 to +10.02 |
| macro f1 | +4.24 | +0.81 to +7.78 |
| neutral share | +0.75 | -3.01 to +4.51 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 88 (gained 46, lost 20, wrong to other wrong 22).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 18 | 13 | 34 | 2 |
| fear | 6 | 1 | 2 | 0 |
| sadness | 8 | 1 | 12 | 2 |
| joy | 22 | 5 | 9 | 1 |
| guilt | 3 | 2 | 3 | 1 |
| neutral | 31 | 24 | 28 | 14 |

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

