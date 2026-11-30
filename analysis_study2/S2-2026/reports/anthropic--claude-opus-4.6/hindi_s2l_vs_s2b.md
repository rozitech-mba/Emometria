# s2l - s2b: anthropic/claude-opus-4.6, hindi

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 0 | 35.50 | 35.83 | 33.45 | 16.75 | 35.50 |
| s2b | 400 | 400 | 0 | 0 | 39.25 | 38.94 | 37.46 | 24.25 | 39.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -3.75 | -6.50 to -1.00 |
| balanced accuracy | -3.11 | -5.76 to -0.52 |
| macro f1 | -4.01 | -6.69 to -1.46 |
| neutral share | -7.50 | -10.53 to -4.51 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 63 (gained 8, lost 23, wrong to other wrong 32).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 45 | 5 | 1 | 0 |
| fear | 6 | 0 | 7 | 4 |
| sadness | 3 | 1 | 5 | 1 |
| joy | 1 | 0 | 12 | 4 |
| guilt | 3 | 0 | 3 | 0 |
| neutral | 5 | 2 | 35 | 14 |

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

