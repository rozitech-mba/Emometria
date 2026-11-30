# s2x - s2a: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | uae_s2x.txt | 46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e | 735 |
| s2a | uae_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 53.25 | 59.05 | 48.11 | 35.25 | 53.25 |
| s2a | 400 | 400 | 0 | 0 | 57.00 | 58.65 | 48.59 | 45.50 | 57.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.75 | -8.75 to +1.25 |
| balanced accuracy | +0.40 | -5.32 to +6.26 |
| macro f1 | -0.49 | -5.34 to +4.45 |
| neutral share | -10.25 | -15.00 to -5.26 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 131 (gained 44, lost 59, wrong to other wrong 28).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 57 | 22 | 19 | 6 |
| fear | 5 | 0 | 13 | 1 |
| sadness | 8 | 3 | 15 | 3 |
| joy | 25 | 0 | 7 | 2 |
| guilt | 6 | 2 | 6 | 0 |
| neutral | 30 | 17 | 71 | 47 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 94.75 | 92.48 to 96.76 | 53.25 | 53.00 | -0.25 | -2.26 to +1.75 |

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

