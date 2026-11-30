# s2xl - s2x: claude-sonnet-5-5, hindi

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | india_s2xl.txt | f69eeb8d2814fc7518a8d572ce463224585d0fb0de0fb342d6984a559e2196f1 | 905 |
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

Cue dose (hindi, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; IN-36, IN-41b); cues slot 44 words, 59 tokens (count_tokens), 81 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 39.25 | 38.81 | 37.59 | 29.00 | 39.25 |
| s2x | 400 | 400 | 0 | 0 | 41.50 | 39.13 | 38.44 | 36.75 | 41.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.25 | -5.24 to +0.75 |
| balanced accuracy | -0.31 | -2.97 to +2.47 |
| macro f1 | -0.84 | -3.46 to +1.82 |
| neutral share | -7.75 | -11.25 to -4.26 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 64 (gained 14, lost 23, wrong to other wrong 27).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 29 | 6 | 6 | 2 |
| fear | 15 | 3 | 1 | 0 |
| sadness | 8 | 2 | 2 | 0 |
| joy | 1 | 0 | 12 | 4 |
| guilt | 1 | 0 | 2 | 0 |
| neutral | 10 | 3 | 41 | 17 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 96.00 | 93.98 to 97.75 | 41.50 | 41.75 | +0.25 | -1.25 to +1.75 |
| s2xl | 400 | 95.00 | 92.75 to 97.01 | 39.25 | 39.50 | +0.25 | -1.49 to +2.00 |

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

