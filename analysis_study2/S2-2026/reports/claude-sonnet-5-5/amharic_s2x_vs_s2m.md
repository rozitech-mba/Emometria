# s2x - s2m: claude-sonnet-5-5, amharic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2m | ethiopia_s2m.txt | f4f1c92b3abd44f934c2fb6d8c355572d62178d3db4d861608558da1ee7fdc02 | 861 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 1 | 58.25 | 58.55 | 55.17 | 29.25 | 58.25 |
| s2m | 400 | 400 | 0 | 4 | 58.75 | 58.82 | 55.40 | 39.75 | 58.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.50 | -4.49 to +3.50 |
| balanced accuracy | -0.27 | -5.09 to +4.51 |
| macro f1 | -0.24 | -4.37 to +3.95 |
| neutral share | -10.50 | -14.25 to -6.77 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 83 (gained 31, lost 33, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 52 | 20 | 3 | 1 |
| fear | 2 | 1 | 12 | 3 |
| sadness | 5 | 1 | 7 | 1 |
| joy | 9 | 1 | 3 | 1 |
| guilt | 4 | 2 | 2 | 0 |
| neutral | 10 | 6 | 52 | 27 |
| invalid | 1 | 0 | 4 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 93.75 | 91.25 to 96.00 | 58.25 | 57.75 | -0.50 | -2.51 to +1.50 |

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

