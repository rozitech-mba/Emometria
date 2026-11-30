# s2x - s2m: google/gemini-4-neon, spanish

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2m | mexico_s2m.txt | 766e28c05847d43792d14439e74b4524ba4bd75169b8070fc915cfa26a666d53 | 716 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 1 | 60.50 | 59.66 | 57.44 | 39.75 | 60.50 |
| s2m | 400 | 400 | 0 | 0 | 66.25 | 58.14 | 58.20 | 42.50 | 66.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -5.75 | -10.25 to -1.50 |
| balanced accuracy | +1.52 | -3.15 to +6.30 |
| macro f1 | -0.76 | -5.47 to +4.03 |
| neutral share | -2.75 | -6.75 to +1.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -11.28 to -0.25 (alpha 0.0125); cluster-swap p = 0.0140; Bonferroni-adjusted p = 0.0560.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 99 (gained 29, lost 52, wrong to other wrong 18).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 9 | 3 | 50 | 21 |
| fear | 5 | 4 | 2 | 0 |
| sadness | 18 | 7 | 4 | 2 |
| joy | 29 | 3 | 2 | 1 |
| guilt | 8 | 4 | 1 | 1 |
| neutral | 29 | 8 | 40 | 27 |
| invalid | 1 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 98.00 | 96.50 to 99.25 | 60.50 | 60.50 | +0.00 | -1.00 to +1.00 |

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

