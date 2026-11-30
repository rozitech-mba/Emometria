# s2l - s2b: claude-sonnet-5-5, amharic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 1 | 59.00 | 56.95 | 56.23 | 25.75 | 59.00 |
| s2b | 400 | 400 | 0 | 4 | 56.75 | 62.05 | 55.59 | 30.50 | 56.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.25 | -1.75 to +6.23 |
| balanced accuracy | -5.10 | -10.40 to -0.17 |
| macro f1 | +0.64 | -4.21 to +5.24 |
| neutral share | -4.75 | -8.00 to -1.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 93 (gained 36, lost 27, wrong to other wrong 30).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 74 | 25 | 0 | 0 |
| fear | 1 | 0 | 14 | 4 |
| sadness | 3 | 2 | 15 | 5 |
| joy | 1 | 0 | 14 | 2 |
| guilt | 0 | 0 | 14 | 4 |
| neutral | 13 | 9 | 32 | 12 |
| invalid | 1 | 0 | 4 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 93.50 | 91.00 to 95.75 | 56.75 | 59.00 | +2.25 | +0.25 to +4.49 |
| s2l | 400 | 96.75 | 94.78 to 98.25 | 59.00 | 58.25 | -0.75 | -2.26 to +0.75 |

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

