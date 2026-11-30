# s2m - s2b: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 80 | 46.50 | 54.80 | 49.79 | 29.25 | 46.50 |
| s2b | 400 | 400 | 0 | 4 | 54.25 | 61.31 | 48.17 | 35.25 | 54.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -7.75 | -11.69 to -4.00 |
| balanced accuracy | -6.51 | -12.39 to -1.24 |
| macro f1 | +1.61 | -3.16 to +6.04 |
| neutral share | -6.00 | -9.48 to -2.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 110 (gained 16, lost 47, wrong to other wrong 47).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 12 | 3 | 33 | 13 |
| fear | 1 | 0 | 14 | 2 |
| sadness | 5 | 4 | 4 | 1 |
| joy | 3 | 0 | 11 | 3 |
| guilt | 0 | 0 | 11 | 1 |
| neutral | 11 | 9 | 35 | 27 |
| invalid | 78 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 92.75 | 90.02 to 95.24 | 54.25 | 54.00 | -0.25 | -2.26 to +1.75 |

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

