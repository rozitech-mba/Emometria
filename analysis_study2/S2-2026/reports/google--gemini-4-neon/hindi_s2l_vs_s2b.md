# s2l - s2b: google/gemini-4-neon, hindi

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | india_s2l.txt | 78e0ca1fad7e9d5044334eedb381efbd1bc200b5dd015d798f3a6d046e5c6ef7 | 117 |
| s2b | india_s2b.txt | 099a2aa489a2fc8c080867a4bc02d4aa27ecbbd11d7a4d3017856608b28c841f | 55 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

Cue dose (hindi, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; IN-36, IN-41b); cues slot 44 words, 59 tokens (count_tokens), 81 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 1 | 35.75 | 37.38 | 34.21 | 11.75 | 35.75 |
| s2b | 400 | 400 | 0 | 3 | 40.50 | 39.70 | 37.93 | 25.75 | 40.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -4.75 | -8.25 to -1.25 |
| balanced accuracy | -2.33 | -5.39 to +0.74 |
| macro f1 | -3.72 | -6.89 to -0.67 |
| neutral share | -14.00 | -17.29 to -10.70 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -9.25 to -0.50 (alpha 0.0125); cluster-swap p = 0.0092; Bonferroni-adjusted p = 0.0370.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 86 (gained 16, lost 35, wrong to other wrong 35).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 50 | 8 | 2 | 0 |
| fear | 10 | 1 | 6 | 1 |
| sadness | 12 | 5 | 3 | 1 |
| joy | 7 | 2 | 17 | 10 |
| guilt | 7 | 0 | 0 | 0 |
| neutral | 0 | 0 | 56 | 23 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.00 | 94.00 to 97.76 | 40.50 | 40.00 | -0.50 | -2.01 to +1.00 |
| s2l | 400 | 94.75 | 92.50 to 96.76 | 35.75 | 34.75 | -1.00 | -2.75 to +0.75 |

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

