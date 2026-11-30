# s2x - s2m: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |
| s2m | india_s2m.txt | b9bbaeac3144566e94394eaf5a233fc62ee341a31d8e53ea51ec037df9745096 | 823 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 41.50 | 39.13 | 38.44 | 36.75 | 41.50 |
| s2m | 400 | 400 | 0 | 87 | 35.00 | 32.21 | 36.02 | 32.25 | 35.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +6.50 | +3.26 to +9.75 |
| balanced accuracy | +6.92 | +3.88 to +10.02 |
| macro f1 | +2.41 | -0.63 to +5.52 |
| neutral share | +4.50 | +1.00 to +7.98 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 120 (gained 34, lost 8, wrong to other wrong 78).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 56 | 15 | 3 | 0 |
| fear | 10 | 3 | 1 | 0 |
| sadness | 13 | 5 | 4 | 1 |
| joy | 5 | 0 | 10 | 4 |
| guilt | 3 | 0 | 0 | 0 |
| neutral | 33 | 11 | 15 | 3 |
| invalid | 0 | 0 | 87 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 96.00 | 93.98 to 97.75 | 41.50 | 41.75 | +0.25 | -1.25 to +1.75 |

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

