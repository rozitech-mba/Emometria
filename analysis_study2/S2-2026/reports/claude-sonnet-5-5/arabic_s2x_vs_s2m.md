# s2x - s2m: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | uae_s2x.txt | 46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e | 735 |
| s2m | uae_s2m.txt | 68256b2a570856c19c066e0848d761dc74161788e18275c4ce72b901a0b83643 | 789 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 53.25 | 59.05 | 48.11 | 35.25 | 53.25 |
| s2m | 400 | 400 | 0 | 80 | 46.50 | 54.80 | 49.79 | 29.25 | 46.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +6.75 | +3.01 to +10.53 |
| balanced accuracy | +4.25 | -1.31 to +9.88 |
| macro f1 | -1.68 | -6.08 to +2.77 |
| neutral share | +6.00 | +2.50 to +9.70 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 114 (gained 44, lost 17, wrong to other wrong 53).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 37 | 12 | 8 | 1 |
| fear | 7 | 1 | 4 | 2 |
| sadness | 8 | 1 | 3 | 1 |
| joy | 17 | 2 | 2 | 0 |
| guilt | 5 | 1 | 1 | 0 |
| neutral | 40 | 27 | 16 | 13 |
| invalid | 0 | 0 | 80 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 94.75 | 92.48 to 96.76 | 53.25 | 53.00 | -0.25 | -2.26 to +1.75 |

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

