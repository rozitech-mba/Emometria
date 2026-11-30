# s2x - s2a: claude-sonnet-4-6, hindi

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |
| s2a | india_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 9 | 40.00 | 37.08 | 37.29 | 42.50 | 40.00 |
| s2a | 400 | 400 | 0 | 4 | 39.75 | 37.57 | 37.16 | 38.25 | 39.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.25 | -3.00 to +3.50 |
| balanced accuracy | -0.49 | -3.55 to +2.56 |
| macro f1 | +0.13 | -2.90 to +3.17 |
| neutral share | +4.25 | +0.50 to +8.23 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 86 (gained 22, lost 21, wrong to other wrong 43).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 19 | 4 | 24 | 7 |
| fear | 6 | 1 | 11 | 1 |
| sadness | 7 | 1 | 7 | 2 |
| joy | 3 | 1 | 10 | 3 |
| guilt | 3 | 2 | 8 | 2 |
| neutral | 40 | 13 | 23 | 6 |
| invalid | 8 | 0 | 3 | 0 |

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

