# s2b - s2a: claude-sonnet-4-6, spanish

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |
| s2a | mexico_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 6 | 58.50 | 56.32 | 55.85 | 39.50 | 58.50 |
| s2a | 400 | 400 | 0 | 3 | 59.25 | 58.54 | 56.61 | 38.50 | 59.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.75 | -3.51 to +2.01 |
| balanced accuracy | -2.22 | -5.75 to +1.06 |
| macro f1 | -0.76 | -4.29 to +2.59 |
| neutral share | +1.00 | -1.75 to +3.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 54 (gained 15, lost 18, wrong to other wrong 21).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 17 | 4 | 11 | 4 |
| fear | 0 | 0 | 12 | 3 |
| sadness | 11 | 4 | 6 | 3 |
| joy | 3 | 0 | 4 | 1 |
| guilt | 1 | 0 | 6 | 1 |
| neutral | 17 | 7 | 13 | 6 |
| invalid | 5 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.00 | 97.99 to 99.75 | 58.50 | 58.00 | -0.50 | -1.50 to +0.50 |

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

