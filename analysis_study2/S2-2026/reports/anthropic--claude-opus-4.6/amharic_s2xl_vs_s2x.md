# s2xl - s2x: anthropic/claude-opus-4.6, amharic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | ethiopia_s2xl.txt | d61f3e587c97a817b139259da25c0725d7d3a09e5ed0c998106c16fca7f0d116 | 871 |
| s2x | ethiopia_s2x.txt | 159a8fb30a4c66b55fe80362b0af58a8430db9e7e57f460709d528dc640fbf07 | 782 |

Data source: data/amharic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (amharic, CUE_DOSE.md): 3 cue units (numeric 1, directive 1, benchmark reference 1; ET-09, ET-39, ET-42b); cues slot 89 words, 113 tokens (count_tokens), 158 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 49.75 | 55.32 | 48.28 | 9.75 | 49.75 |
| s2x | 400 | 400 | 0 | 0 | 51.00 | 59.34 | 50.26 | 12.25 | 51.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -1.25 | -3.50 to +1.00 |
| balanced accuracy | -4.02 | -7.69 to -0.91 |
| macro f1 | -1.98 | -5.23 to +0.80 |
| neutral share | -2.50 | -4.50 to -0.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 42 (gained 8, lost 13, wrong to other wrong 21).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 32 | 5 | 0 | 0 |
| fear | 0 | 0 | 6 | 2 |
| sadness | 1 | 0 | 10 | 4 |
| joy | 4 | 0 | 9 | 0 |
| guilt | 2 | 0 | 4 | 1 |
| neutral | 3 | 3 | 13 | 6 |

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

