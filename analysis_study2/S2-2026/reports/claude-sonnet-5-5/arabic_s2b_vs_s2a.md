# s2b - s2a: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: anchor. Replicate 1. Differences are s2b minus s2a in percentage points; items pairwise complete.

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
| s2b | 400 | 400 | 0 | 4 | 54.25 | 61.31 | 48.17 | 35.25 | 54.25 |
| s2a | 400 | 400 | 0 | 0 | 57.00 | 58.65 | 48.59 | 45.50 | 57.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.75 | -7.27 to +1.99 |
| balanced accuracy | +2.66 | -2.70 to +8.44 |
| macro f1 | -0.42 | -4.92 to +4.11 |
| neutral share | -10.25 | -14.75 to -5.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 118 (gained 39, lost 50, wrong to other wrong 29).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 47 | 19 | 17 | 4 |
| fear | 13 | 2 | 11 | 0 |
| sadness | 2 | 0 | 15 | 3 |
| joy | 18 | 1 | 7 | 2 |
| guilt | 11 | 2 | 4 | 0 |
| neutral | 23 | 15 | 64 | 41 |
| invalid | 4 | 0 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 92.75 | 90.02 to 95.24 | 54.25 | 54.00 | -0.25 | -2.26 to +1.75 |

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

