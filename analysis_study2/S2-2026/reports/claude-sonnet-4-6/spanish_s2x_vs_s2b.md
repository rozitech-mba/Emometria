# s2x - s2b: claude-sonnet-4-6, spanish

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 3 | 55.50 | 51.90 | 50.39 | 46.00 | 55.50 |
| s2b | 400 | 400 | 0 | 6 | 58.50 | 56.32 | 55.85 | 39.50 | 58.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.00 | -6.52 to +0.75 |
| balanced accuracy | -4.42 | -8.15 to -0.74 |
| macro f1 | -5.46 | -9.52 to -1.48 |
| neutral share | +6.50 | +2.75 to +10.28 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -7.75 to +1.50 (alpha 0.0125); cluster-swap p = 0.1425; Bonferroni-adjusted p = 0.5700.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 82 (gained 22, lost 34, wrong to other wrong 26).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 4 | 0 | 35 | 13 |
| fear | 4 | 0 | 5 | 3 |
| sadness | 6 | 4 | 14 | 6 |
| joy | 15 | 0 | 2 | 0 |
| guilt | 6 | 1 | 2 | 1 |
| neutral | 44 | 17 | 18 | 11 |
| invalid | 3 | 0 | 6 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.00 | 97.99 to 99.75 | 58.50 | 58.00 | -0.50 | -1.50 to +0.50 |
| s2x | 400 | 99.00 | 97.99 to 99.75 | 55.50 | 56.00 | +0.50 | +0.00 to +1.25 |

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

