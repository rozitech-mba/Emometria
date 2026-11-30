# s2l - s2b: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 2 | 51.50 | 54.70 | 50.84 | 15.00 | 51.50 |
| s2b | 400 | 400 | 0 | 4 | 56.25 | 59.80 | 55.13 | 31.25 | 56.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -4.75 | -9.25 to -0.25 |
| balanced accuracy | -5.10 | -9.73 to -0.79 |
| macro f1 | -4.29 | -8.81 to -0.06 |
| neutral share | -16.25 | -20.00 to -12.69 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -10.49 to +1.00 (alpha 0.0125); cluster-swap p = 0.0499; Bonferroni-adjusted p = 0.1996.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 103 (gained 33, lost 52, wrong to other wrong 18).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 90 | 30 | 0 | 0 |
| fear | 0 | 0 | 8 | 2 |
| sadness | 1 | 1 | 14 | 6 |
| joy | 9 | 1 | 3 | 0 |
| guilt | 2 | 0 | 10 | 3 |
| neutral | 1 | 1 | 66 | 41 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.50 | 98.75 to 100.00 | 56.25 | 56.25 | +0.00 | +0.00 to +0.00 |
| s2l | 400 | 99.00 | 97.99 to 99.75 | 51.50 | 52.00 | +0.50 | -0.50 to +1.50 |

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

