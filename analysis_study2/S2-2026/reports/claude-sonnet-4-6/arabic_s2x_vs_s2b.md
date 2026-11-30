# s2x - s2b: claude-sonnet-4-6, arabic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 6 | 52.25 | 55.32 | 45.76 | 34.50 | 52.25 |
| s2b | 400 | 400 | 0 | 7 | 50.75 | 55.19 | 44.69 | 32.25 | 50.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.50 | -1.50 to +4.26 |
| balanced accuracy | +0.14 | -3.66 to +3.54 |
| macro f1 | +1.07 | -2.26 to +4.17 |
| neutral share | +2.25 | -0.75 to +5.01 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -2.12 to +5.01 (alpha 0.0125); cluster-swap p = 0.3893; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 56 (gained 20, lost 14, wrong to other wrong 22).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 10 | 5 | 22 | 3 |
| fear | 0 | 0 | 9 | 1 |
| sadness | 10 | 1 | 5 | 1 |
| joy | 7 | 1 | 1 | 0 |
| guilt | 6 | 0 | 4 | 0 |
| neutral | 22 | 13 | 13 | 9 |
| invalid | 1 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.00 | 97.99 to 99.75 | 50.75 | 51.00 | +0.25 | +0.00 to +0.75 |
| s2x | 400 | 99.25 | 98.25 to 100.00 | 52.25 | 52.25 | +0.00 | -0.75 to +0.75 |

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

