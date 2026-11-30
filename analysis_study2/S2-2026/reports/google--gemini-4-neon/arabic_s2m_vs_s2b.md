# s2m - s2b: google/gemini-4-neon, arabic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 2 | 49.00 | 58.98 | 46.28 | 23.50 | 49.00 |
| s2b | 400 | 400 | 0 | 3 | 52.25 | 61.28 | 48.54 | 27.75 | 52.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.25 | -6.00 to -0.75 |
| balanced accuracy | -2.30 | -6.43 to +1.39 |
| macro f1 | -2.26 | -5.57 to +0.93 |
| neutral share | -4.25 | -6.75 to -2.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 38 (gained 8, lost 21, wrong to other wrong 9).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 19 | 4 | 4 | 2 |
| fear | 2 | 0 | 4 | 0 |
| sadness | 8 | 2 | 3 | 3 |
| joy | 4 | 0 | 2 | 0 |
| guilt | 1 | 0 | 3 | 1 |
| neutral | 4 | 2 | 21 | 15 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.00 | 92.75 to 97.00 | 52.25 | 51.50 | -0.75 | -2.51 to +1.00 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1200

