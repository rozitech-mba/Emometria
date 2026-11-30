# s2l - s2b: anthropic/claude-opus-4.6, amharic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 0 | 51.00 | 57.14 | 49.46 | 11.50 | 51.00 |
| s2b | 400 | 400 | 0 | 0 | 55.00 | 65.04 | 54.13 | 19.00 | 55.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -4.00 | -7.77 to -0.25 |
| balanced accuracy | -7.90 | -12.61 to -3.61 |
| macro f1 | -4.66 | -8.75 to -0.75 |
| neutral share | -7.50 | -10.53 to -4.51 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 85 (gained 22, lost 38, wrong to other wrong 25).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 73 | 18 | 0 | 0 |
| fear | 0 | 0 | 8 | 4 |
| sadness | 1 | 0 | 29 | 8 |
| joy | 4 | 0 | 11 | 0 |
| guilt | 2 | 0 | 2 | 1 |
| neutral | 5 | 4 | 35 | 25 |

## Provenance coverage

Records: 800.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 800

