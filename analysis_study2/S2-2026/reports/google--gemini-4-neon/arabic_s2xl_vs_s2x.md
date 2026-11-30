# s2xl - s2x: google/gemini-4-neon, arabic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | uae_s2xl.txt | 9385e7a3f099ca9f3919adb2b9ec5e37905f38c3e4e0f42690220ce4fd478e63 | 793 |
| s2x | uae_s2x.txt | 46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e | 735 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (arabic, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; AE-38, AE-41b); cues slot 58 words, 77 tokens (count_tokens), 106 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 60.25 | 55.13 | 50.12 | 50.25 | 60.25 |
| s2x | 400 | 400 | 0 | 0 | 51.25 | 59.02 | 46.70 | 27.25 | 51.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +9.00 | +4.51 to +13.47 |
| balanced accuracy | -3.89 | -9.59 to +1.06 |
| macro f1 | +3.42 | -1.59 to +7.89 |
| neutral share | +23.00 | +19.00 to +27.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +3.25 to +14.75 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0004.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 97 (gained 61, lost 25, wrong to other wrong 11).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 0 | 0 | 46 | 18 |
| fear | 0 | 0 | 6 | 2 |
| sadness | 3 | 2 | 13 | 2 |
| joy | 1 | 0 | 26 | 2 |
| guilt | 1 | 0 | 6 | 1 |
| neutral | 92 | 59 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 96.25 | 94.25 to 98.00 | 51.25 | 53.00 | +1.75 | +0.25 to +3.50 |
| s2xl | 400 | 94.00 | 91.50 to 96.25 | 60.25 | 61.75 | +1.50 | -0.50 to +3.76 |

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

