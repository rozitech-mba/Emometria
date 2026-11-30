# s2m - s2b: google/gemini-4-neon, amharic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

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
| s2m | 400 | 400 | 0 | 1 | 57.50 | 63.44 | 55.72 | 25.75 | 57.50 |
| s2b | 400 | 400 | 0 | 1 | 58.00 | 65.42 | 57.34 | 24.50 | 58.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.50 | -3.00 to +1.75 |
| balanced accuracy | -1.98 | -5.31 to +0.75 |
| macro f1 | -1.62 | -4.53 to +0.93 |
| neutral share | +1.25 | -0.75 to +3.49 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 37 (gained 11, lost 13, wrong to other wrong 13).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 9 | 2 | 11 | 5 |
| fear | 3 | 0 | 2 | 2 |
| sadness | 6 | 0 | 7 | 0 |
| joy | 3 | 0 | 8 | 0 |
| guilt | 4 | 1 | 2 | 1 |
| neutral | 12 | 8 | 7 | 5 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 96.25 | 94.24 to 98.00 | 58.00 | 57.00 | -1.00 | -2.75 to +0.75 |

## Provenance coverage

Records: 1200.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1200

