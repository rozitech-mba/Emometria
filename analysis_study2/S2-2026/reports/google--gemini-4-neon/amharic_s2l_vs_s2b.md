# s2l - s2b: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | ethiopia_s2l.txt | efe2fc104b4e856ae0ce7943c4661f05798fc63f72e005156080b2df9f11b2fb | 162 |
| s2b | ethiopia_s2b.txt | e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec | 55 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (amharic, CUE_DOSE.md): 3 cue units (numeric 1, directive 1, benchmark reference 1; ET-09, ET-39, ET-42b); cues slot 89 words, 113 tokens (count_tokens), 158 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 0 | 51.75 | 52.94 | 48.78 | 14.25 | 51.75 |
| s2b | 400 | 400 | 0 | 1 | 58.00 | 65.42 | 57.34 | 24.50 | 58.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -6.25 | -10.28 to -2.25 |
| balanced accuracy | -12.47 | -17.66 to -7.51 |
| macro f1 | -8.57 | -13.67 to -3.85 |
| neutral share | -10.25 | -13.53 to -7.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -11.53 to -1.25 (alpha 0.0125); cluster-swap p = 0.0034; Bonferroni-adjusted p = 0.0134.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 98 (gained 22, lost 47, wrong to other wrong 29).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 92 | 22 | 0 | 0 |
| fear | 0 | 0 | 10 | 5 |
| sadness | 1 | 0 | 36 | 13 |
| joy | 2 | 0 | 7 | 2 |
| guilt | 1 | 0 | 1 | 1 |
| neutral | 2 | 0 | 43 | 26 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.25 | 94.24 to 98.00 | 58.00 | 57.00 | -1.00 | -2.75 to +0.75 |
| s2l | 400 | 97.00 | 95.24 to 98.50 | 51.75 | 50.50 | -1.25 | -2.76 to +0.25 |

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

