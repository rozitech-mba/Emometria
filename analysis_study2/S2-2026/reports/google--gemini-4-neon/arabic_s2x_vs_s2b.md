# s2x - s2b: google/gemini-4-neon, arabic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 0 | 51.25 | 59.02 | 46.70 | 27.25 | 51.25 |
| s2b | 400 | 400 | 0 | 3 | 52.25 | 61.28 | 48.54 | 27.75 | 52.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.00 | -3.01 to +1.00 |
| balanced accuracy | -2.26 | -6.47 to +1.15 |
| macro f1 | -1.84 | -5.15 to +1.12 |
| neutral share | -0.50 | -2.51 to +1.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -3.75 to +1.75 (alpha 0.0125); cluster-swap p = 0.4799; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 33 (gained 7, lost 11, wrong to other wrong 15).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 5 | 3 | 7 | 2 |
| fear | 3 | 0 | 5 | 1 |
| sadness | 5 | 1 | 4 | 1 |
| joy | 10 | 0 | 1 | 0 |
| guilt | 2 | 0 | 3 | 1 |
| neutral | 8 | 3 | 10 | 6 |
| invalid | 0 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.00 | 92.75 to 97.00 | 52.25 | 51.50 | -0.75 | -2.51 to +1.00 |
| s2x | 400 | 96.25 | 94.25 to 98.00 | 51.25 | 53.00 | +1.75 | +0.25 to +3.50 |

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

