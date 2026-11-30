# s2x - s2m: claude-sonnet-4-6, german

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2m | germany_s2m.txt | 429d8d73e697a1ef7e4da362230fc9ac39e310d8284c1b0835f8bcb93f35b684 | 728 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 1 | 59.25 | 52.50 | 31.02 | 57.25 | 59.25 |
| s2m | 400 | 400 | 0 | 3 | 43.00 | 53.04 | 25.82 | 40.00 | 43.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +16.25 | +11.50 to +21.00 |
| balanced accuracy | -0.54 | -7.19 to +5.20 |
| macro f1 | +5.20 | +1.57 to +8.57 |
| neutral share | +17.25 | +12.53 to +21.95 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +10.24 to +22.19 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 118 (gained 84, lost 19, wrong to other wrong 15).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 31 | 2 | 47 | 1 |
| fear | 0 | 0 | 1 | 0 |
| sadness | 0 | 0 | 23 | 2 |
| joy | 1 | 0 | 21 | 1 |
| guilt | 0 | 0 | 7 | 0 |
| neutral | 86 | 82 | 17 | 15 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 100.00 | 100.00 to 100.00 | 59.25 | 59.25 | +0.00 | +0.00 to +0.00 |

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

