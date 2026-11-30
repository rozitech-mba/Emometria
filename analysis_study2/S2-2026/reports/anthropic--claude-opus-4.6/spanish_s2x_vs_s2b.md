# s2x - s2b: anthropic/claude-opus-4.6, spanish

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 55.25 | 58.85 | 53.41 | 29.50 | 55.25 |
| s2b | 400 | 400 | 0 | 0 | 54.75 | 59.86 | 53.43 | 23.25 | 54.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.50 | -2.25 to +3.25 |
| balanced accuracy | -1.02 | -3.46 to +1.40 |
| macro f1 | -0.01 | -2.59 to +2.55 |
| neutral share | +6.25 | +3.75 to +9.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 48 (gained 17, lost 15, wrong to other wrong 16).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 4 | 2 | 25 | 11 |
| fear | 5 | 0 | 3 | 0 |
| sadness | 4 | 1 | 5 | 2 |
| joy | 5 | 0 | 8 | 0 |
| guilt | 2 | 1 | 4 | 1 |
| neutral | 28 | 13 | 3 | 1 |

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

