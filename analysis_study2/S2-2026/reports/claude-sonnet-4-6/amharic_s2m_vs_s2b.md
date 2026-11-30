# s2m - s2b: claude-sonnet-4-6, amharic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | ethiopia_s2m.txt | f4f1c92b3abd44f934c2fb6d8c355572d62178d3db4d861608558da1ee7fdc02 | 861 |
| s2b | ethiopia_s2b.txt | e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec | 55 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 12 | 57.00 | 55.99 | 53.06 | 39.75 | 57.00 |
| s2b | 400 | 400 | 0 | 4 | 56.25 | 59.80 | 55.13 | 31.25 | 56.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.75 | -2.75 to +4.25 |
| balanced accuracy | -3.81 | -8.31 to +0.32 |
| macro f1 | -2.07 | -5.87 to +1.58 |
| neutral share | +8.50 | +5.25 to +11.94 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 76 (gained 26, lost 23, wrong to other wrong 27).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 3 | 2 | 42 | 10 |
| fear | 7 | 0 | 6 | 2 |
| sadness | 9 | 3 | 7 | 2 |
| joy | 2 | 0 | 7 | 3 |
| guilt | 5 | 0 | 6 | 3 |
| neutral | 41 | 21 | 7 | 3 |
| invalid | 9 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.50 | 98.75 to 100.00 | 56.25 | 56.25 | +0.00 | +0.00 to +0.00 |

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

