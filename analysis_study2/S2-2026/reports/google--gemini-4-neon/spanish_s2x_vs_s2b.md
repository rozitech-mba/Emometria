# s2x - s2b: google/gemini-4-neon, spanish

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 1 | 60.50 | 59.66 | 57.44 | 39.75 | 60.50 |
| s2b | 400 | 400 | 0 | 2 | 58.50 | 58.85 | 55.63 | 33.00 | 58.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.00 | -1.50 to +5.51 |
| balanced accuracy | +0.82 | -3.04 to +4.65 |
| macro f1 | +1.81 | -1.96 to +5.58 |
| neutral share | +6.75 | +3.50 to +10.03 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -2.51 to +6.50 (alpha 0.0125); cluster-swap p = 0.3313; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 66 (gained 30, lost 22, wrong to other wrong 14).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 3 | 1 | 35 | 11 |
| fear | 3 | 2 | 5 | 1 |
| sadness | 8 | 3 | 7 | 1 |
| joy | 12 | 1 | 5 | 1 |
| guilt | 3 | 2 | 3 | 2 |
| neutral | 37 | 21 | 10 | 6 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.25 | 93.02 to 97.25 | 58.50 | 60.25 | +1.75 | +0.00 to +3.51 |
| s2x | 400 | 98.00 | 96.50 to 99.25 | 60.50 | 60.50 | +0.00 | -1.00 to +1.00 |

## Provenance coverage

Records: 1600.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1600

