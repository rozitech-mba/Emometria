# s2x - s2b: claude-sonnet-4-6, hindi

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 9 | 40.00 | 37.08 | 37.29 | 42.50 | 40.00 |
| s2b | 400 | 400 | 0 | 6 | 39.00 | 36.67 | 36.05 | 38.25 | 39.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.00 | -1.50 to +3.50 |
| balanced accuracy | +0.41 | -1.94 to +2.82 |
| macro f1 | +1.24 | -1.14 to +3.82 |
| neutral share | +4.25 | +1.25 to +7.02 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -2.25 to +4.25 (alpha 0.0125); cluster-swap p = 0.5535; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 57 (gained 15, lost 11, wrong to other wrong 31).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 7 | 1 | 33 | 6 |
| fear | 5 | 1 | 1 | 0 |
| sadness | 10 | 4 | 3 | 1 |
| joy | 1 | 0 | 5 | 1 |
| guilt | 4 | 1 | 5 | 1 |
| neutral | 26 | 8 | 9 | 2 |
| invalid | 4 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 100.00 | 100.00 to 100.00 | 39.00 | 39.00 | +0.00 | +0.00 to +0.00 |
| s2x | 400 | 99.50 | 98.75 to 100.00 | 40.00 | 39.75 | -0.25 | -0.75 to +0.00 |

## Provenance coverage

Records: 1600.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 1600

