# s2x - s2b: anthropic/claude-opus-4.6, english

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: USA content check (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 56.25 | 54.08 | 49.16 | 41.75 | 56.25 |
| s2b | 400 | 400 | 0 | 0 | 54.50 | 57.00 | 49.77 | 30.50 | 54.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.75 | -1.50 to +5.01 |
| balanced accuracy | -2.93 | -5.44 to -0.52 |
| macro f1 | -0.61 | -3.03 to +1.62 |
| neutral share | +11.25 | +7.98 to +14.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 60 (gained 27, lost 20, wrong to other wrong 13).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 4 | 0 | 37 | 10 |
| fear | 0 | 0 | 3 | 0 |
| sadness | 1 | 0 | 7 | 2 |
| joy | 4 | 1 | 9 | 5 |
| guilt | 2 | 0 | 0 | 0 |
| neutral | 49 | 26 | 4 | 3 |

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

