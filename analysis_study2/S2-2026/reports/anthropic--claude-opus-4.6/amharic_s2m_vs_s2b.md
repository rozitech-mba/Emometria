# s2m - s2b: anthropic/claude-opus-4.6, amharic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 0 | 56.25 | 63.97 | 54.76 | 25.25 | 56.25 |
| s2b | 400 | 400 | 0 | 0 | 55.00 | 65.04 | 54.13 | 19.00 | 55.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.25 | -1.74 to +4.25 |
| balanced accuracy | -1.07 | -4.51 to +2.06 |
| macro f1 | +0.63 | -2.06 to +3.27 |
| neutral share | +6.25 | +3.75 to +9.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 43 (gained 20, lost 15, wrong to other wrong 8).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 5 | 2 | 18 | 10 |
| fear | 2 | 0 | 4 | 2 |
| sadness | 5 | 2 | 7 | 1 |
| joy | 2 | 0 | 10 | 0 |
| guilt | 1 | 0 | 1 | 0 |
| neutral | 28 | 16 | 3 | 2 |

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

