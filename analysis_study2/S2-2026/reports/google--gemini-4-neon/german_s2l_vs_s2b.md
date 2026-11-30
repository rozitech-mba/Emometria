# s2l - s2b: google/gemini-4-neon, german

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | germany_s2l.txt | b09488555d14d1868e71b7ad612fcaca419ccfcf5b317fdb3829a88a092236f6 | 153 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

Cue dose (german, CUE_DOSE.md): 4 cue units (numeric 1, directive 3, benchmark reference 0; DE-36, DE-37, DE-42b, DE-43); cues slot 80 words, 98 tokens (count_tokens), 134 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 0 | 74.50 | 39.35 | 33.93 | 79.50 | 74.50 |
| s2b | 400 | 400 | 0 | 0 | 44.75 | 55.13 | 28.48 | 41.25 | 44.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +29.75 | +24.56 to +35.00 |
| balanced accuracy | -15.78 | -29.72 to -4.10 |
| macro f1 | +5.45 | -2.47 to +12.29 |
| neutral share | +38.25 | +33.58 to +43.11 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +23.16 to +36.59 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 156 (gained 134, lost 15, wrong to other wrong 7).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 0 | 82 | 7 |
| fear | 0 | 0 | 7 | 1 |
| sadness | 1 | 0 | 15 | 0 |
| joy | 0 | 0 | 36 | 5 |
| guilt | 1 | 0 | 16 | 2 |
| neutral | 153 | 134 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.50 | 94.51 to 98.25 | 44.75 | 45.50 | +0.75 | -0.75 to +2.49 |
| s2l | 400 | 96.25 | 94.25 to 98.00 | 74.50 | 74.25 | -0.25 | -2.01 to +1.50 |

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

