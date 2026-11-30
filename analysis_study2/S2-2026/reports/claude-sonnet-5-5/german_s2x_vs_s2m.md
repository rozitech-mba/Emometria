# s2x - s2m: claude-sonnet-5-5, german

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 61.00 | 47.83 | 32.47 | 62.00 | 61.00 |
| s2m | 400 | 400 | 0 | 27 | 44.25 | 50.09 | 26.97 | 40.75 | 44.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +16.75 | +11.78 to +21.75 |
| balanced accuracy | -2.27 | -6.72 to +1.81 |
| macro f1 | +5.50 | +1.52 to +9.20 |
| neutral share | +21.25 | +16.46 to +26.18 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 128 (gained 89, lost 22, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 25 | 0 | 36 | 2 |
| fear | 0 | 0 | 6 | 0 |
| sadness | 1 | 0 | 7 | 0 |
| joy | 0 | 0 | 21 | 4 |
| guilt | 0 | 0 | 14 | 0 |
| neutral | 102 | 89 | 17 | 16 |
| invalid | 0 | 0 | 27 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 95.25 | 93.00 to 97.25 | 61.00 | 60.00 | -1.00 | -3.01 to +1.00 |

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

