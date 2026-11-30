# s2m - s2b: claude-sonnet-4-6, arabic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | uae_s2m.txt | 68256b2a570856c19c066e0848d761dc74161788e18275c4ce72b901a0b83643 | 789 |
| s2b | uae_s2b.txt | c4ec680118b19cca546f1654d1a48ce1c050a6f479b751561e72c74690875645 | 62 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 4 | 47.50 | 51.70 | 41.17 | 26.75 | 47.50 |
| s2b | 400 | 400 | 0 | 7 | 50.75 | 55.19 | 44.69 | 32.25 | 50.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.25 | -6.48 to +0.00 |
| balanced accuracy | -3.49 | -8.44 to +0.99 |
| macro f1 | -3.52 | -7.46 to +0.20 |
| neutral share | -5.50 | -8.48 to -2.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 61 (gained 14, lost 27, wrong to other wrong 20).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 30 | 8 | 6 | 1 |
| fear | 3 | 0 | 5 | 1 |
| sadness | 3 | 1 | 9 | 4 |
| joy | 13 | 1 | 2 | 0 |
| guilt | 5 | 0 | 7 | 1 |
| neutral | 6 | 4 | 28 | 20 |
| invalid | 1 | 0 | 4 | 0 |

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

