# s2l - s2b: claude-sonnet-5-5, spanish

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 0 | 53.75 | 55.39 | 53.98 | 30.50 | 53.75 |
| s2b | 400 | 400 | 0 | 0 | 58.25 | 59.86 | 56.61 | 36.25 | 58.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -4.50 | -8.23 to -0.75 |
| balanced accuracy | -4.47 | -8.26 to -0.75 |
| macro f1 | -2.64 | -6.59 to +1.16 |
| neutral share | -5.75 | -9.27 to -2.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 81 (gained 19, lost 37, wrong to other wrong 25).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 59 | 8 | 3 | 1 |
| fear | 0 | 0 | 7 | 3 |
| sadness | 4 | 2 | 13 | 5 |
| joy | 1 | 0 | 11 | 0 |
| guilt | 1 | 1 | 8 | 4 |
| neutral | 16 | 8 | 39 | 24 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 93.50 | 91.00 to 95.76 | 58.25 | 57.50 | -0.75 | -2.74 to +1.00 |
| s2l | 400 | 97.25 | 95.50 to 98.75 | 53.75 | 54.00 | +0.25 | -1.00 to +1.50 |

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

