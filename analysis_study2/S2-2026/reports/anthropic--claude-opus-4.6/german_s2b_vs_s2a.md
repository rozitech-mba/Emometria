# s2b - s2a: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |
| s2a | germany_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 0 | 35.25 | 55.12 | 24.15 | 29.75 | 35.25 |
| s2a | 400 | 400 | 0 | 0 | 26.00 | 56.07 | 20.47 | 18.75 | 26.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +9.25 | +6.02 to +12.53 |
| balanced accuracy | -0.96 | -6.46 to +3.33 |
| macro f1 | +3.68 | +1.46 to +5.77 |
| neutral share | +11.00 | +7.77 to +14.29 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 72 (gained 42, lost 5, wrong to other wrong 25).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 20 | 1 | 24 | 1 |
| fear | 1 | 0 | 8 | 0 |
| sadness | 0 | 0 | 22 | 1 |
| joy | 4 | 0 | 12 | 1 |
| guilt | 1 | 0 | 4 | 0 |
| neutral | 46 | 41 | 2 | 2 |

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

