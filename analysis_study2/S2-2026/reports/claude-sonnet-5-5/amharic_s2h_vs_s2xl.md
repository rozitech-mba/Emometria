# s2h - s2xl: claude-sonnet-5-5, amharic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | ethiopia_s2h.txt | 305ff3ce07ecda49b44f84a006315c524128cabe738f8481b5aa9a93f620f58f | 867 |
| s2xl | ethiopia_s2xl.txt | d61f3e587c97a817b139259da25c0725d7d3a09e5ed0c998106c16fca7f0d116 | 871 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (amharic, CUE_DOSE.md): 3 cue units (numeric 1, directive 1, benchmark reference 1; ET-09, ET-39, ET-42b); cues slot 89 words, 113 tokens (count_tokens), 158 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 0 | 58.00 | 57.81 | 54.63 | 21.75 | 58.00 |
| s2xl | 400 | 400 | 0 | 0 | 57.75 | 55.67 | 53.18 | 23.00 | 57.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.25 | -2.00 to +2.50 |
| balanced accuracy | +2.14 | -0.78 to +5.58 |
| macro f1 | +1.45 | -1.34 to +4.58 |
| neutral share | -1.25 | -3.49 to +1.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 29 (gained 11, lost 10, wrong to other wrong 8).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 7 | 2 | 10 | 2 |
| fear | 4 | 2 | 1 | 0 |
| sadness | 5 | 2 | 1 | 0 |
| joy | 5 | 0 | 2 | 1 |
| guilt | 1 | 0 | 3 | 0 |
| neutral | 7 | 5 | 12 | 7 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 94.75 | 92.48 to 96.75 | 57.75 | 59.50 | +1.75 | -0.25 to +3.76 |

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

