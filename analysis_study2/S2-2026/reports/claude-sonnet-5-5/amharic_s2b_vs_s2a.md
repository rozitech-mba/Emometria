# s2b - s2a: claude-sonnet-5-5, amharic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | ethiopia_s2b.txt | e3197a10e6e2b65ddc2f52676a010c3a7614f67ce975346bfa121d1b346432ec | 55 |
| s2a | ethiopia_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 4 | 56.75 | 62.05 | 55.59 | 30.50 | 56.75 |
| s2a | 400 | 400 | 0 | 1 | 53.75 | 53.58 | 50.47 | 43.75 | 53.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +3.00 | -1.75 to +7.75 |
| balanced accuracy | +8.48 | +3.10 to +14.25 |
| macro f1 | +5.11 | +0.45 to +9.96 |
| neutral share | -13.25 | -17.71 to -8.77 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 120 (gained 52, lost 40, wrong to other wrong 28).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 46 | 25 | 18 | 2 |
| fear | 11 | 3 | 9 | 0 |
| sadness | 8 | 4 | 10 | 2 |
| joy | 22 | 6 | 6 | 2 |
| guilt | 11 | 3 | 5 | 0 |
| neutral | 18 | 11 | 71 | 34 |
| invalid | 4 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 93.50 | 91.00 to 95.75 | 56.75 | 59.00 | +2.25 | +0.25 to +4.49 |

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

