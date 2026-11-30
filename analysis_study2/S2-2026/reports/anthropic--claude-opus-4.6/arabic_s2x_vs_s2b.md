# s2x - s2b: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 41.50 | 57.76 | 41.39 | 15.75 | 41.50 |
| s2b | 400 | 400 | 0 | 0 | 43.50 | 57.93 | 41.91 | 21.75 | 43.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.00 | -4.75 to +0.75 |
| balanced accuracy | -0.17 | -3.60 to +2.97 |
| macro f1 | -0.52 | -3.04 to +1.91 |
| neutral share | -6.00 | -8.73 to -3.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 49 (gained 12, lost 20, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 24 | 8 | 2 | 1 |
| fear | 2 | 0 | 6 | 0 |
| sadness | 9 | 0 | 5 | 1 |
| joy | 10 | 2 | 3 | 0 |
| guilt | 1 | 0 | 6 | 1 |
| neutral | 3 | 2 | 27 | 17 |

## Provenance coverage

Records: 800.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 800

