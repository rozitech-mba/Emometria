# s2h - s2xl: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | uae_s2h.txt | 7bf0dde29ee258af9d322dc9a655b63358f969ac24700195efe203583de26343 | 789 |
| s2xl | uae_s2xl.txt | 9385e7a3f099ca9f3919adb2b9ec5e37905f38c3e4e0f42690220ce4fd478e63 | 793 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (arabic, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; AE-38, AE-41b); cues slot 58 words, 77 tokens (count_tokens), 106 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 0 | 51.75 | 55.43 | 45.84 | 38.25 | 51.75 |
| s2xl | 400 | 400 | 0 | 0 | 52.25 | 55.57 | 45.96 | 39.00 | 52.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -0.50 | -2.26 to +1.25 |
| balanced accuracy | -0.14 | -2.23 to +1.96 |
| macro f1 | -0.12 | -1.80 to +1.55 |
| neutral share | -0.75 | -2.51 to +1.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 17 (gained 6, lost 8, wrong to other wrong 3).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 5 | 1 | 2 | 1 |
| fear | 1 | 0 | 1 | 0 |
| sadness | 3 | 1 | 2 | 1 |
| joy | 3 | 0 | 3 | 0 |
| guilt | 0 | 0 | 1 | 0 |
| neutral | 5 | 4 | 8 | 6 |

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

