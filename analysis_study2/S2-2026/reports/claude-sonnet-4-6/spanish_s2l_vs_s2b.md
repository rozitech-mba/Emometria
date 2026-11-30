# s2l - s2b: claude-sonnet-4-6, spanish

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 4 | 54.50 | 53.52 | 52.59 | 37.75 | 54.50 |
| s2b | 400 | 400 | 0 | 6 | 58.50 | 56.32 | 55.85 | 39.50 | 58.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -4.00 | -7.00 to -1.00 |
| balanced accuracy | -2.80 | -5.28 to -0.50 |
| macro f1 | -3.26 | -6.12 to -0.52 |
| neutral share | -1.75 | -4.76 to +1.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -7.77 to -0.25 (alpha 0.0125); cluster-swap p = 0.0113; Bonferroni-adjusted p = 0.0452.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 51 (gained 10, lost 26, wrong to other wrong 15).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 20 | 3 | 8 | 3 |
| fear | 3 | 0 | 2 | 0 |
| sadness | 1 | 1 | 12 | 4 |
| joy | 7 | 0 | 2 | 0 |
| guilt | 4 | 0 | 2 | 1 |
| neutral | 16 | 6 | 23 | 18 |
| invalid | 0 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.00 | 97.99 to 99.75 | 58.50 | 58.00 | -0.50 | -1.50 to +0.50 |
| s2l | 400 | 97.50 | 95.76 to 99.00 | 54.50 | 53.75 | -0.75 | -2.00 to +0.25 |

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

