# s2xl - s2x: anthropic/claude-opus-4.6, spanish

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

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
| s2xl | 400 | 400 | 0 | 0 | 54.00 | 57.89 | 53.45 | 26.50 | 54.00 |
| s2x | 400 | 400 | 0 | 0 | 55.25 | 58.85 | 53.41 | 29.50 | 55.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.25 | -4.47 to +1.75 |
| balanced accuracy | -0.95 | -3.86 to +1.87 |
| macro f1 | +0.03 | -2.96 to +2.98 |
| neutral share | -3.00 | -5.74 to -0.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 56 (gained 17, lost 22, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 41 | 11 | 2 | 1 |
| fear | 2 | 0 | 6 | 1 |
| sadness | 0 | 0 | 18 | 6 |
| joy | 2 | 0 | 8 | 0 |
| guilt | 3 | 2 | 2 | 0 |
| neutral | 8 | 4 | 20 | 14 |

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

