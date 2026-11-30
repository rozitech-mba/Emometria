# s2xl - s2x: anthropic/claude-opus-4.6, german

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | germany_s2xl.txt | c3d4d76263f527a97133e116ec7cb6096fa00d0c42cd3a5f8fdaae13031af5cc | 796 |
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |

Data source: data/german_eng.json (CuLEmo, as archived for Study 1)

Cue dose (german, CUE_DOSE.md): 4 cue units (numeric 1, directive 3, benchmark reference 0; DE-36, DE-37, DE-42b, DE-43); cues slot 80 words, 98 tokens (count_tokens), 134 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 56.25 | 55.58 | 32.00 | 53.50 | 56.25 |
| s2x | 400 | 400 | 0 | 0 | 48.25 | 54.92 | 29.21 | 44.50 | 48.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +8.00 | +5.25 to +11.00 |
| balanced accuracy | +0.66 | -1.61 to +2.00 |
| macro f1 | +2.79 | +1.30 to +4.42 |
| neutral share | +9.00 | +6.23 to +12.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 42 (gained 34, lost 2, wrong to other wrong 6).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 0 | 0 | 29 | 1 |
| fear | 0 | 0 | 2 | 0 |
| sadness | 1 | 0 | 4 | 0 |
| joy | 3 | 0 | 5 | 0 |
| guilt | 1 | 0 | 1 | 0 |
| neutral | 37 | 34 | 1 | 1 |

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

