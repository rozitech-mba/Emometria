# s2xl - s2x: claude-sonnet-4-6, spanish

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | mexico_s2xl.txt | c217e1659ecccf79dd362914ab9c354249109e4804d736283100f0fc4e54b423 | 866 |
| s2x | mexico_s2x.txt | 520ef586676d172bf1c04e73d71f276995cc73b79330af1c5430a68d8f313690 | 823 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

Cue dose (spanish, CUE_DOSE.md): 1 cue units (numeric 1, directive 0, benchmark reference 0; MX-38); cues slot 43 words, 58 tokens (count_tokens), 80 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 1 | 54.25 | 52.86 | 51.01 | 38.75 | 54.25 |
| s2x | 400 | 400 | 0 | 3 | 55.50 | 51.90 | 50.39 | 46.00 | 55.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.25 | -4.25 to +1.75 |
| balanced accuracy | +0.95 | -2.26 to +4.20 |
| macro f1 | +0.62 | -2.95 to +4.31 |
| neutral share | -7.25 | -10.00 to -4.74 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -5.01 to +2.51 (alpha 0.0125); cluster-swap p = 0.5253; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 49 (gained 17, lost 22, wrong to other wrong 10).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 31 | 11 | 0 | 0 |
| fear | 3 | 3 | 2 | 1 |
| sadness | 6 | 2 | 8 | 4 |
| joy | 7 | 0 | 2 | 0 |
| guilt | 0 | 0 | 4 | 0 |
| neutral | 1 | 1 | 30 | 17 |
| invalid | 1 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 99.00 | 97.99 to 99.75 | 55.50 | 56.00 | +0.50 | +0.00 to +1.25 |
| s2xl | 400 | 99.75 | 99.25 to 100.00 | 54.25 | 54.25 | +0.00 | +0.00 to +0.00 |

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

