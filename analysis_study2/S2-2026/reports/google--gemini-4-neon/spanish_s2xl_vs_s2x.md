# s2xl - s2x: google/gemini-4-neon, spanish

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | mexico_s2xl.txt | c217e1659ecccf79dd362914ab9c354249109e4804d736283100f0fc4e54b423 | 866 |
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

Cue dose (spanish, CUE_DOSE.md): 1 cue units (numeric 1, directive 0, benchmark reference 0; MX-38); cues slot 43 words, 58 tokens (count_tokens), 80 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 1 | 57.25 | 57.21 | 54.82 | 35.25 | 57.25 |
| s2x | 400 | 400 | 0 | 1 | 60.50 | 59.66 | 57.44 | 39.75 | 60.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.25 | -6.02 to -0.50 |
| balanced accuracy | -2.45 | -5.81 to +0.82 |
| macro f1 | -2.61 | -5.87 to +0.60 |
| neutral share | -4.50 | -6.98 to -2.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -6.77 to +0.25 (alpha 0.0125); cluster-swap p = 0.0348; Bonferroni-adjusted p = 0.1390.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 41 (gained 10, lost 23, wrong to other wrong 8).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 31 | 6 | 0 | 0 |
| fear | 1 | 0 | 3 | 2 |
| sadness | 2 | 1 | 9 | 4 |
| joy | 3 | 1 | 6 | 1 |
| guilt | 1 | 1 | 2 | 1 |
| neutral | 3 | 1 | 21 | 15 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 98.00 | 96.50 to 99.25 | 60.50 | 60.50 | +0.00 | -1.00 to +1.00 |
| s2xl | 400 | 95.50 | 93.48 to 97.49 | 57.25 | 59.00 | +1.75 | +0.00 to +3.74 |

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

