# s2b - s2a: claude-sonnet-4-6, arabic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | uae_s2b.txt | c4ec680118b19cca546f1654d1a48ce1c050a6f479b751561e72c74690875645 | 62 |
| s2a | uae_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 7 | 50.75 | 55.19 | 44.69 | 32.25 | 50.75 |
| s2a | 400 | 400 | 0 | 5 | 53.00 | 56.12 | 45.21 | 38.25 | 53.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.25 | -5.99 to +1.25 |
| balanced accuracy | -0.93 | -4.62 to +2.14 |
| macro f1 | -0.51 | -3.56 to +2.48 |
| neutral share | -6.00 | -9.77 to -2.24 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 85 (gained 23, lost 32, wrong to other wrong 30).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 35 | 9 | 10 | 2 |
| fear | 3 | 0 | 10 | 1 |
| sadness | 6 | 1 | 7 | 0 |
| joy | 13 | 0 | 8 | 1 |
| guilt | 3 | 0 | 3 | 0 |
| neutral | 20 | 13 | 44 | 28 |
| invalid | 5 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.00 | 97.99 to 99.75 | 50.75 | 51.00 | +0.25 | +0.00 to +0.75 |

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

