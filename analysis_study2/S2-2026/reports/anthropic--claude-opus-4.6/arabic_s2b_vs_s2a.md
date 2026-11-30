# s2b - s2a: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2b | uae_s2b.txt | c4ec680118b19cca546f1654d1a48ce1c050a6f479b751561e72c74690875645 | 62 |
| s2a | uae_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2b | 400 | 400 | 0 | 0 | 43.50 | 57.93 | 41.91 | 21.75 | 43.50 |
| s2a | 400 | 400 | 0 | 0 | 42.50 | 58.74 | 42.26 | 18.75 | 42.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.00 | -2.76 to +4.98 |
| balanced accuracy | -0.81 | -4.25 to +2.83 |
| macro f1 | -0.35 | -3.30 to +2.70 |
| neutral share | +3.00 | -0.75 to +6.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 88 (gained 32, lost 28, wrong to other wrong 28).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 19 | 6 | 37 | 8 |
| fear | 7 | 0 | 5 | 0 |
| sadness | 2 | 0 | 14 | 2 |
| joy | 19 | 0 | 8 | 1 |
| guilt | 6 | 1 | 1 | 0 |
| neutral | 35 | 25 | 23 | 17 |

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

