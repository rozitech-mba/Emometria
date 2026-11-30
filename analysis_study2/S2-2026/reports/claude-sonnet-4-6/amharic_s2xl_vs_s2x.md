# s2xl - s2x: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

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
| s2xl | 400 | 400 | 0 | 2 | 51.50 | 53.93 | 49.79 | 14.25 | 51.50 |
| s2x | 400 | 400 | 0 | 5 | 54.75 | 59.08 | 53.26 | 23.00 | 54.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.25 | -6.73 to +0.25 |
| balanced accuracy | -5.15 | -9.28 to -1.48 |
| macro f1 | -3.47 | -7.45 to +0.22 |
| neutral share | -8.75 | -11.97 to -5.74 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -7.75 to +1.25 (alpha 0.0125); cluster-swap p = 0.0924; Bonferroni-adjusted p = 0.3696.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 72 (gained 19, lost 32, wrong to other wrong 21).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 61 | 17 | 0 | 0 |
| fear | 0 | 0 | 9 | 2 |
| sadness | 0 | 0 | 10 | 4 |
| joy | 6 | 0 | 5 | 1 |
| guilt | 1 | 0 | 6 | 2 |
| neutral | 4 | 2 | 39 | 23 |
| invalid | 0 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 98.50 | 97.24 to 99.50 | 54.75 | 55.00 | +0.25 | -0.50 to +1.25 |
| s2xl | 400 | 98.50 | 97.24 to 99.50 | 51.50 | 52.25 | +0.75 | -0.25 to +2.00 |

## Provenance coverage

Records: 1600.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 1600

