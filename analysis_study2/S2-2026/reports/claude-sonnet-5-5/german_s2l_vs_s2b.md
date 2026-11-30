# s2l - s2b: claude-sonnet-5-5, german

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | germany_s2l.txt | b09488555d14d1868e71b7ad612fcaca419ccfcf5b317fdb3829a88a092236f6 | 153 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

Cue dose (german, CUE_DOSE.md): 4 cue units (numeric 1, directive 3, benchmark reference 0; DE-36, DE-37, DE-42b, DE-43); cues slot 80 words, 98 tokens (count_tokens), 134 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 0 | 73.00 | 35.61 | 29.81 | 78.50 | 73.00 |
| s2b | 400 | 400 | 0 | 0 | 51.00 | 50.40 | 28.71 | 49.25 | 51.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +22.00 | +17.25 to +27.00 |
| balanced accuracy | -14.79 | -28.82 to -3.75 |
| macro f1 | +1.10 | -5.69 to +7.15 |
| neutral share | +29.25 | +24.81 to +33.83 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 118 (gained 101, lost 13, wrong to other wrong 4).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 0 | 65 | 7 |
| fear | 0 | 0 | 14 | 1 |
| sadness | 0 | 0 | 10 | 2 |
| joy | 0 | 0 | 16 | 2 |
| guilt | 0 | 0 | 13 | 1 |
| neutral | 117 | 101 | 0 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 94.75 | 92.48 to 96.76 | 51.00 | 51.25 | +0.25 | -1.75 to +2.25 |
| s2l | 400 | 94.75 | 92.48 to 96.77 | 73.00 | 71.25 | -1.75 | -4.00 to +0.50 |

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

