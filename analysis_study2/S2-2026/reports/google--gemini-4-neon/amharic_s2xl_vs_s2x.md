# s2xl - s2x: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | ethiopia_s2xl.txt | d61f3e587c97a817b139259da25c0725d7d3a09e5ed0c998106c16fca7f0d116 | 871 |
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (amharic, CUE_DOSE.md): 3 cue units (numeric 1, directive 1, benchmark reference 1; ET-09, ET-39, ET-42b); cues slot 89 words, 113 tokens (count_tokens), 158 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 55.00 | 59.09 | 54.62 | 16.50 | 55.00 |
| s2x | 400 | 400 | 0 | 2 | 55.75 | 61.47 | 54.87 | 21.00 | 55.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.75 | -3.49 to +2.00 |
| balanced accuracy | -2.38 | -5.89 to +0.69 |
| macro f1 | -0.25 | -3.47 to +2.79 |
| neutral share | -4.50 | -6.75 to -2.49 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -4.24 to +2.51 (alpha 0.0125); cluster-swap p = 0.7108; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 48 (gained 13, lost 16, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 42 | 11 | 0 | 0 |
| fear | 1 | 0 | 4 | 1 |
| sadness | 1 | 1 | 19 | 4 |
| joy | 3 | 0 | 3 | 1 |
| guilt | 0 | 0 | 1 | 0 |
| neutral | 1 | 1 | 19 | 10 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 94.50 | 92.23 to 96.51 | 55.75 | 53.75 | -2.00 | -3.97 to -0.25 |
| s2xl | 400 | 97.00 | 95.25 to 98.50 | 55.00 | 54.25 | -0.75 | -2.25 to +0.75 |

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

