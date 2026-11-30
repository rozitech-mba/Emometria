# s2h - s2xl: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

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
| s2h | 400 | 400 | 0 | 1 | 51.00 | 54.14 | 48.83 | 17.25 | 51.00 |
| s2xl | 400 | 400 | 0 | 2 | 51.50 | 53.93 | 49.79 | 14.25 | 51.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.50 | -3.25 to +2.24 |
| balanced accuracy | +0.22 | -2.25 to +2.98 |
| macro f1 | -0.96 | -3.75 to +1.97 |
| neutral share | +3.00 | +0.50 to +5.51 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 42 (gained 14, lost 16, wrong to other wrong 12).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 2 | 0 | 27 | 9 |
| fear | 7 | 1 | 0 | 0 |
| sadness | 4 | 1 | 0 | 0 |
| joy | 7 | 0 | 6 | 1 |
| guilt | 3 | 0 | 1 | 0 |
| neutral | 19 | 12 | 7 | 6 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 98.50 | 97.24 to 99.50 | 51.50 | 52.25 | +0.75 | -0.25 to +2.00 |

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

