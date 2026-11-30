# s2x - s2b: google/gemini-4-neon, german

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 49.75 | 47.81 | 28.79 | 47.00 | 49.75 |
| s2b | 400 | 400 | 0 | 0 | 44.75 | 55.13 | 28.48 | 41.25 | 44.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +5.00 | +2.00 to +8.02 |
| balanced accuracy | -7.32 | -19.78 to +1.04 |
| macro f1 | +0.31 | -4.80 to +4.34 |
| neutral share | +5.75 | +2.76 to +8.77 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +1.25 to +8.98 (alpha 0.0125); cluster-swap p = 0.0026; Bonferroni-adjusted p = 0.0102.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 46 (gained 30, lost 10, wrong to other wrong 6).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 14 | 0 | 10 | 1 |
| fear | 0 | 0 | 4 | 1 |
| sadness | 1 | 0 | 3 | 0 |
| joy | 0 | 0 | 14 | 0 |
| guilt | 0 | 0 | 7 | 1 |
| neutral | 31 | 30 | 8 | 7 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.50 | 94.51 to 98.25 | 44.75 | 45.50 | +0.75 | -0.75 to +2.49 |
| s2x | 400 | 97.25 | 95.50 to 98.75 | 49.75 | 49.50 | -0.25 | -1.75 to +1.25 |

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

