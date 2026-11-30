# s2xl - s2x: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | uae_s2xl.txt | 9385e7a3f099ca9f3919adb2b9ec5e37905f38c3e4e0f42690220ce4fd478e63 | 793 |
| s2x | uae_s2x.txt | 46f889de33312f74f494a683e3129574fabdf585b626a0a7a9d7d4cd2ff7263e | 735 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (arabic, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; AE-38, AE-41b); cues slot 58 words, 77 tokens (count_tokens), 106 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2xl | 400 | 400 | 0 | 0 | 52.25 | 55.57 | 45.96 | 39.00 | 52.25 |
| s2x | 400 | 400 | 0 | 0 | 41.50 | 57.76 | 41.39 | 15.75 | 41.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +10.75 | +6.50 to +15.17 |
| balanced accuracy | -2.18 | -6.95 to +1.93 |
| macro f1 | +4.57 | +0.91 to +8.02 |
| neutral share | +23.25 | +19.25 to +27.57 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 100 (gained 64, lost 21, wrong to other wrong 15).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 0 | 54 | 16 |
| fear | 1 | 0 | 8 | 2 |
| sadness | 2 | 1 | 14 | 1 |
| joy | 1 | 0 | 21 | 2 |
| guilt | 2 | 0 | 3 | 0 |
| neutral | 93 | 63 | 0 | 0 |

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

