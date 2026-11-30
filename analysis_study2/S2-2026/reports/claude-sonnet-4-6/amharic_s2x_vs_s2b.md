# s2x - s2b: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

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
| s2x | 400 | 400 | 0 | 5 | 54.75 | 59.08 | 53.26 | 23.00 | 54.75 |
| s2b | 400 | 400 | 0 | 4 | 56.25 | 59.80 | 55.13 | 31.25 | 56.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.50 | -4.76 to +1.75 |
| balanced accuracy | -0.72 | -4.81 to +3.38 |
| macro f1 | -1.87 | -5.51 to +1.79 |
| neutral share | -8.25 | -11.28 to -5.26 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -5.74 to +2.51 (alpha 0.0125); cluster-swap p = 0.4610; Bonferroni-adjusted p = 1.0000.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 69 (gained 20, lost 26, wrong to other wrong 23).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 33 | 15 | 7 | 1 |
| fear | 6 | 1 | 7 | 1 |
| sadness | 5 | 1 | 9 | 3 |
| joy | 13 | 2 | 1 | 0 |
| guilt | 5 | 0 | 6 | 2 |
| neutral | 4 | 1 | 37 | 19 |
| invalid | 3 | 0 | 2 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.50 | 98.75 to 100.00 | 56.25 | 56.25 | +0.00 | +0.00 to +0.00 |
| s2x | 400 | 98.50 | 97.24 to 99.50 | 54.75 | 55.00 | +0.25 | -0.50 to +1.25 |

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

