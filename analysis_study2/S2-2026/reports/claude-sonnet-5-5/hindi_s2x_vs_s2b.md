# s2x - s2b: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 41.50 | 39.13 | 38.44 | 36.75 | 41.50 |
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.02 | 37.29 | 31.75 | 39.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.25 | -0.50 to +5.00 |
| balanced accuracy | +1.11 | -1.72 to +3.74 |
| macro f1 | +1.14 | -1.69 to +3.79 |
| neutral share | +5.00 | +1.75 to +8.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 61 (gained 20, lost 11, wrong to other wrong 30).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 12 | 4 | 21 | 2 |
| fear | 3 | 0 | 10 | 3 |
| sadness | 7 | 2 | 6 | 0 |
| joy | 5 | 3 | 6 | 3 |
| guilt | 1 | 1 | 5 | 1 |
| neutral | 33 | 10 | 13 | 2 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.00 | 92.75 to 97.01 | 39.25 | 40.00 | +0.75 | -0.50 to +2.01 |
| s2x | 400 | 96.00 | 93.98 to 97.75 | 41.50 | 41.75 | +0.25 | -1.25 to +1.75 |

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

