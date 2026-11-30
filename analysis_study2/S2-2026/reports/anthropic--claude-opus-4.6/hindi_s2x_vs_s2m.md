# s2x - s2m: anthropic/claude-opus-4.6, hindi

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | india_s2x.txt | 86d93696a09579e5888e0c489998b579274c7b806df5534b35da27595695c419 | 861 |
| s2m | india_s2m.txt | b9bbaeac3144566e94394eaf5a233fc62ee341a31d8e53ea51ec037df9745096 | 823 |

Data source: data/hindi_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 38.75 | 38.01 | 36.70 | 26.75 | 38.75 |
| s2m | 400 | 400 | 0 | 0 | 38.50 | 36.82 | 35.66 | 29.25 | 38.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.25 | -2.25 to +2.74 |
| balanced accuracy | +1.19 | -1.14 to +3.59 |
| macro f1 | +1.04 | -1.30 to +3.46 |
| neutral share | -2.50 | -5.25 to +0.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 40 (gained 13, lost 12, wrong to other wrong 15).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 12 | 3 | 6 | 1 |
| fear | 6 | 3 | 0 | 0 |
| sadness | 4 | 2 | 3 | 2 |
| joy | 5 | 1 | 9 | 1 |
| guilt | 3 | 0 | 2 | 0 |
| neutral | 10 | 4 | 20 | 8 |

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

