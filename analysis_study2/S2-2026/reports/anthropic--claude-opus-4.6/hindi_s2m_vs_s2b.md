# s2m - s2b: anthropic/claude-opus-4.6, hindi

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | india_s2m.txt | b9bbaeac3144566e94394eaf5a233fc62ee341a31d8e53ea51ec037df9745096 | 823 |
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 0 | 38.50 | 36.82 | 35.66 | 29.25 | 38.50 |
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.94 | 37.46 | 24.25 | 39.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.75 | -3.26 to +1.75 |
| balanced accuracy | -2.12 | -4.66 to +0.30 |
| macro f1 | -1.80 | -4.42 to +0.70 |
| neutral share | +5.00 | +2.26 to +7.77 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 47 (gained 12, lost 15, wrong to other wrong 20).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 5 | 0 | 15 | 4 |
| fear | 4 | 0 | 6 | 3 |
| sadness | 2 | 1 | 10 | 4 |
| joy | 8 | 1 | 9 | 2 |
| guilt | 2 | 0 | 1 | 0 |
| neutral | 26 | 10 | 6 | 2 |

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

