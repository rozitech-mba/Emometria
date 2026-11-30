# s2l - s2b: google/gemini-4-neon, spanish

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | mexico_s2l.txt | d4d599fdad2abf874693afd83e3f9a75a4af00a3c1e9b13d889dac1b15511ca5 | 116 |
| s2b | mexico_s2b.txt | 269376dff6556d0701b21c7471c385a3463358a5408095761d1fff43167ca168 | 55 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

Cue dose (spanish, CUE_DOSE.md): 1 cue units (numeric 1, directive 0, benchmark reference 0; MX-38); cues slot 43 words, 58 tokens (count_tokens), 80 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 0 | 52.50 | 54.91 | 50.81 | 22.50 | 52.50 |
| s2b | 400 | 400 | 0 | 2 | 58.50 | 58.85 | 55.63 | 33.00 | 58.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -6.00 | -9.75 to -2.26 |
| balanced accuracy | -3.93 | -7.36 to -0.58 |
| macro f1 | -4.82 | -8.36 to -1.48 |
| neutral share | -10.50 | -13.93 to -7.23 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -10.75 to -1.25 (alpha 0.0125); cluster-swap p = 0.0025; Bonferroni-adjusted p = 0.0100.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 79 (gained 17, lost 41, wrong to other wrong 21).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 62 | 12 | 0 | 0 |
| fear | 2 | 0 | 3 | 1 |
| sadness | 3 | 1 | 20 | 9 |
| joy | 8 | 1 | 5 | 1 |
| guilt | 0 | 0 | 3 | 0 |
| neutral | 4 | 3 | 46 | 30 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.25 | 93.02 to 97.25 | 58.50 | 60.25 | +1.75 | +0.00 to +3.51 |
| s2l | 400 | 96.25 | 94.26 to 98.00 | 52.50 | 53.75 | +1.25 | -0.25 to +2.75 |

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

