# s2x - s2a: claude-sonnet-4-6, spanish

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2a | mexico_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 3 | 55.50 | 51.90 | 50.39 | 46.00 | 55.50 |
| s2a | 400 | 400 | 0 | 3 | 59.25 | 58.54 | 56.61 | 38.50 | 59.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.75 | -7.75 to +0.25 |
| balanced accuracy | -6.64 | -10.85 to -2.68 |
| macro f1 | -6.22 | -10.74 to -1.95 |
| neutral share | +7.50 | +3.50 to +11.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 92 (gained 25, lost 40, wrong to other wrong 27).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 7 | 1 | 32 | 14 |
| fear | 3 | 0 | 16 | 6 |
| sadness | 7 | 4 | 10 | 5 |
| joy | 18 | 0 | 6 | 1 |
| guilt | 3 | 0 | 4 | 1 |
| neutral | 51 | 20 | 21 | 13 |
| invalid | 3 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 99.00 | 97.99 to 99.75 | 55.50 | 56.00 | +0.50 | +0.00 to +1.25 |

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

