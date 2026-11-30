# s2x - s2m: claude-sonnet-4-6, hindi

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 9 | 40.00 | 37.08 | 37.29 | 42.50 | 40.00 |
| s2m | 400 | 400 | 0 | 4 | 40.50 | 36.81 | 36.85 | 44.25 | 40.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.50 | -2.25 to +1.25 |
| balanced accuracy | +0.27 | -1.37 to +2.07 |
| macro f1 | +0.44 | -1.37 to +2.41 |
| neutral share | -1.75 | -4.01 to +0.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -2.75 to +1.50 (alpha 0.0125); cluster-swap p = 0.7755; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 36 (gained 5, lost 7, wrong to other wrong 24).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 13 | 2 | 3 | 0 |
| fear | 8 | 2 | 2 | 0 |
| sadness | 1 | 0 | 3 | 0 |
| joy | 0 | 0 | 7 | 1 |
| guilt | 0 | 0 | 5 | 1 |
| neutral | 8 | 1 | 15 | 5 |
| invalid | 6 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 99.50 | 98.75 to 100.00 | 40.00 | 39.75 | -0.25 | -0.75 to +0.00 |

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

