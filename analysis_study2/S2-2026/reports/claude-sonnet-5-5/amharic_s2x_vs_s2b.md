# s2x - s2b: claude-sonnet-5-5, amharic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |
| s2b | ethiopia_s2b.txt | e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec | 55 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 1 | 58.25 | 58.55 | 55.17 | 29.25 | 58.25 |
| s2b | 400 | 400 | 0 | 4 | 56.75 | 62.05 | 55.59 | 30.50 | 56.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.50 | -2.01 to +5.00 |
| balanced accuracy | -3.50 | -8.91 to +1.67 |
| macro f1 | -0.42 | -4.94 to +3.96 |
| neutral share | -1.25 | -4.25 to +1.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 71 (gained 29, lost 23, wrong to other wrong 19).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 38 | 14 | 7 | 3 |
| fear | 1 | 0 | 12 | 5 |
| sadness | 9 | 4 | 9 | 3 |
| joy | 3 | 1 | 8 | 2 |
| guilt | 3 | 1 | 10 | 2 |
| neutral | 16 | 9 | 21 | 8 |
| invalid | 1 | 0 | 4 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 93.50 | 91.00 to 95.75 | 56.75 | 59.00 | +2.25 | +0.25 to +4.49 |
| s2x | 400 | 93.75 | 91.25 to 96.00 | 58.25 | 57.75 | -0.50 | -2.51 to +1.50 |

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

