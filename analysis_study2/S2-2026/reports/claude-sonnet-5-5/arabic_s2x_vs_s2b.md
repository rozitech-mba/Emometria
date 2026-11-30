# s2x - s2b: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | uae_s2x.txt | 46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e | 735 |
| s2b | uae_s2b.txt | c4ec680118b19cca546f1654d1a48ce1c050a6f479b751561e72c74690875645 | 62 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 53.25 | 59.05 | 48.11 | 35.25 | 53.25 |
| s2b | 400 | 400 | 0 | 4 | 54.25 | 61.31 | 48.17 | 35.25 | 54.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.00 | -4.50 to +2.51 |
| balanced accuracy | -2.25 | -7.49 to +2.67 |
| macro f1 | -0.07 | -4.42 to +4.20 |
| neutral share | +0.00 | -3.73 to +3.51 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 69 (gained 23, lost 27, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 18 | 4 | 10 | 3 |
| fear | 1 | 0 | 11 | 3 |
| sadness | 8 | 4 | 2 | 1 |
| joy | 13 | 0 | 6 | 1 |
| guilt | 3 | 0 | 10 | 0 |
| neutral | 26 | 15 | 26 | 19 |
| invalid | 0 | 0 | 4 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 92.75 | 90.02 to 95.24 | 54.25 | 54.00 | -0.25 | -2.26 to +1.75 |
| s2x | 400 | 94.75 | 92.48 to 96.76 | 53.25 | 53.00 | -0.25 | -2.26 to +1.75 |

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

