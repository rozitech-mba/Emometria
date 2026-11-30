# s2x - s2m: claude-sonnet-5-5, spanish

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2m | mexico_s2m.txt | 766e28c05847d43792d14439e74b4524ba4bd75169b8070fc915cfa26a666d53 | 716 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 56.25 | 59.87 | 55.63 | 36.75 | 56.25 |
| s2m | 400 | 400 | 0 | 29 | 61.25 | 53.82 | 57.52 | 51.25 | 61.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -5.00 | -9.73 to -0.25 |
| balanced accuracy | +6.05 | +1.31 to +10.82 |
| macro f1 | -1.89 | -6.76 to +3.21 |
| neutral share | -14.50 | -18.75 to -10.22 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 125 (gained 35, lost 55, wrong to other wrong 35).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 23 | 7 | 16 | 5 |
| fear | 13 | 5 | 4 | 1 |
| sadness | 27 | 10 | 2 | 0 |
| joy | 36 | 2 | 1 | 1 |
| guilt | 11 | 6 | 0 | 0 |
| neutral | 15 | 5 | 73 | 48 |
| invalid | 0 | 0 | 29 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 94.75 | 92.48 to 96.76 | 56.25 | 57.00 | +0.75 | -1.01 to +2.74 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 1200

