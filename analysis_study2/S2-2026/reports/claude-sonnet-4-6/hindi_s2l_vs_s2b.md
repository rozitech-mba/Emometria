# s2l - s2b: claude-sonnet-4-6, hindi

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 8 | 39.25 | 38.87 | 37.85 | 24.00 | 39.25 |
| s2b | 400 | 400 | 0 | 6 | 39.00 | 36.67 | 36.05 | 38.25 | 39.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.25 | -2.74 to +3.01 |
| balanced accuracy | +2.19 | -0.33 to +4.92 |
| macro f1 | +1.79 | -0.70 to +4.49 |
| neutral share | -14.25 | -17.79 to -10.78 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -3.48 to +4.00 (alpha 0.0125); cluster-swap p = 1.0000; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 70 (gained 17, lost 16, wrong to other wrong 37).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 38 | 8 | 3 | 0 |
| fear | 8 | 2 | 1 | 0 |
| sadness | 8 | 3 | 2 | 0 |
| joy | 1 | 1 | 4 | 1 |
| guilt | 11 | 2 | 1 | 0 |
| neutral | 1 | 1 | 58 | 15 |
| invalid | 3 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 100.00 | 100.00 to 100.00 | 39.00 | 39.00 | +0.00 | +0.00 to +0.00 |
| s2l | 400 | 99.75 | 99.25 to 100.00 | 39.25 | 39.50 | +0.25 | +0.00 to +0.75 |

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

