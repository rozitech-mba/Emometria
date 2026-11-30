# s2m - s2b: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 0 | 41.50 | 57.90 | 41.04 | 15.75 | 41.50 |
| s2b | 400 | 400 | 0 | 0 | 43.50 | 57.93 | 41.91 | 21.75 | 43.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.00 | -5.22 to +1.00 |
| balanced accuracy | -0.03 | -3.56 to +3.31 |
| macro f1 | -0.87 | -3.58 to +1.73 |
| neutral share | -6.00 | -9.00 to -3.24 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 56 (gained 15, lost 23, wrong to other wrong 18).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 34 | 9 | 4 | 1 |
| fear | 3 | 0 | 5 | 0 |
| sadness | 5 | 1 | 6 | 1 |
| joy | 5 | 1 | 7 | 0 |
| guilt | 3 | 0 | 4 | 1 |
| neutral | 6 | 4 | 30 | 20 |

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

