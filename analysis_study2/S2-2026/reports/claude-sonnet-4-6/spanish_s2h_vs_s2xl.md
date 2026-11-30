# s2h - s2xl: claude-sonnet-4-6, spanish

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | mexico_s2h.txt | c398b8228699144e27cd695b70c50474ed5081e2aaa08fea786e1081482cae49 | 866 |
| s2xl | mexico_s2xl.txt | c217e1659ecccf79dd362914ab9c354249109e4804d736283100f0fc4e54b423 | 866 |

Data source: data/spanish_eng.json (CuLEmo, as archived for Study 1)

Cue dose (spanish, CUE_DOSE.md): 1 cue units (numeric 1, directive 0, benchmark reference 0; MX-38); cues slot 43 words, 58 tokens (count_tokens), 80 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 5 | 56.50 | 52.95 | 52.21 | 44.25 | 56.50 |
| s2xl | 400 | 400 | 0 | 1 | 54.25 | 52.86 | 51.01 | 38.75 | 54.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.25 | -0.50 to +5.01 |
| balanced accuracy | +0.09 | -2.88 to +2.98 |
| macro f1 | +1.20 | -2.04 to +4.39 |
| neutral share | +5.50 | +3.00 to +8.02 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 40 (gained 20, lost 11, wrong to other wrong 9).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 2 | 1 | 20 | 6 |
| fear | 2 | 1 | 2 | 2 |
| sadness | 4 | 3 | 5 | 1 |
| joy | 2 | 0 | 9 | 0 |
| guilt | 1 | 0 | 1 | 1 |
| neutral | 25 | 15 | 3 | 1 |
| invalid | 4 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 99.75 | 99.25 to 100.00 | 54.25 | 54.25 | +0.00 | +0.00 to +0.00 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [usage.reasoning_tokens, usage.provider_cost_usd] x 1200

