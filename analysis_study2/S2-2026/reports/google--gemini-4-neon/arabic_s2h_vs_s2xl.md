# s2h - s2xl: google/gemini-4-neon, arabic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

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
| s2h | 400 | 400 | 0 | 0 | 60.25 | 59.01 | 52.26 | 45.75 | 60.25 |
| s2xl | 400 | 400 | 0 | 0 | 60.25 | 55.13 | 50.12 | 50.25 | 60.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +0.00 | -2.25 to +2.26 |
| balanced accuracy | +3.88 | +0.63 to +8.06 |
| macro f1 | +2.14 | -0.71 to +5.59 |
| neutral share | -4.50 | -6.77 to -2.26 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 26 (gained 11, lost 11, wrong to other wrong 4).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 11 | 5 | 1 | 0 |
| fear | 2 | 1 | 2 | 0 |
| sadness | 4 | 1 | 1 | 0 |
| joy | 5 | 1 | 2 | 0 |
| guilt | 2 | 1 | 0 | 0 |
| neutral | 2 | 2 | 20 | 11 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 94.00 | 91.50 to 96.25 | 60.25 | 61.75 | +1.50 | -0.50 to +3.76 |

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

