# s2x - s2a: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 41.50 | 39.13 | 38.44 | 36.75 | 41.50 |
| s2a | 400 | 400 | 0 | 0 | 39.50 | 35.66 | 35.29 | 46.25 | 39.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.00 | -1.25 to +5.24 |
| balanced accuracy | +3.47 | +0.52 to +6.46 |
| macro f1 | +3.15 | +0.14 to +6.18 |
| neutral share | -9.50 | -13.78 to -5.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 100 (gained 25, lost 17, wrong to other wrong 58).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 48 | 10 | 11 | 2 |
| fear | 11 | 2 | 12 | 0 |
| sadness | 10 | 5 | 9 | 2 |
| joy | 9 | 3 | 7 | 0 |
| guilt | 2 | 1 | 3 | 0 |
| neutral | 20 | 4 | 58 | 13 |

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

