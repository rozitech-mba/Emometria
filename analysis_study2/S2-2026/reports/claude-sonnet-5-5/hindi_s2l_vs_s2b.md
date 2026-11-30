# s2l - s2b: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 2 | 39.25 | 37.47 | 36.30 | 33.50 | 39.25 |
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.02 | 37.29 | 31.75 | 39.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.00 | -2.51 to +2.51 |
| balanced accuracy | -0.55 | -3.23 to +2.04 |
| macro f1 | -0.99 | -3.70 to +1.58 |
| neutral share | +1.75 | -1.25 to +4.76 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 51 (gained 14, lost 14, wrong to other wrong 23).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 18 | 5 | 7 | 0 |
| fear | 1 | 0 | 6 | 3 |
| sadness | 3 | 1 | 5 | 2 |
| joy | 3 | 2 | 11 | 5 |
| guilt | 1 | 0 | 6 | 1 |
| neutral | 23 | 6 | 16 | 3 |
| invalid | 2 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.00 | 92.75 to 97.01 | 39.25 | 40.00 | +0.75 | -0.50 to +2.01 |
| s2l | 400 | 93.50 | 90.98 to 95.76 | 39.25 | 39.00 | -0.25 | -2.24 to +1.75 |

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

