# s2xl - s2x: claude-sonnet-4-6, hindi

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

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
| s2xl | 400 | 400 | 0 | 9 | 39.00 | 37.30 | 36.84 | 33.75 | 39.00 |
| s2x | 400 | 400 | 0 | 9 | 40.00 | 37.08 | 37.29 | 42.50 | 40.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.00 | -3.49 to +1.25 |
| balanced accuracy | +0.22 | -2.09 to +2.54 |
| macro f1 | -0.45 | -2.74 to +1.82 |
| neutral share | -8.75 | -11.53 to -6.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -4.01 to +2.00 (alpha 0.0125); cluster-swap p = 0.5385; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 47 (gained 10, lost 14, wrong to other wrong 23).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 29 | 6 | 1 | 0 |
| fear | 4 | 1 | 2 | 1 |
| sadness | 4 | 1 | 4 | 1 |
| joy | 2 | 2 | 0 | 0 |
| guilt | 4 | 0 | 1 | 1 |
| neutral | 1 | 0 | 36 | 11 |
| invalid | 3 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 99.50 | 98.75 to 100.00 | 40.00 | 39.75 | -0.25 | -0.75 to +0.00 |
| s2xl | 400 | 99.50 | 98.75 to 100.00 | 39.00 | 39.25 | +0.25 | +0.00 to +0.75 |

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

