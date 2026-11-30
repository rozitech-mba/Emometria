# s2x - s2a: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 48.25 | 54.92 | 29.21 | 44.50 | 48.25 |
| s2a | 400 | 400 | 0 | 0 | 26.00 | 56.07 | 20.47 | 18.75 | 26.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +22.25 | +17.75 to +26.82 |
| balanced accuracy | -1.15 | -6.88 to +3.35 |
| macro f1 | +8.75 | +5.19 to +12.09 |
| neutral share | +25.75 | +21.30 to +30.10 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 132 (gained 96, lost 7, wrong to other wrong 29).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 21 | 0 | 49 | 2 |
| fear | 0 | 0 | 13 | 0 |
| sadness | 0 | 0 | 35 | 1 |
| joy | 4 | 0 | 27 | 2 |
| guilt | 2 | 0 | 6 | 0 |
| neutral | 105 | 96 | 2 | 2 |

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

