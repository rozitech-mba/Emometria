# s2h - s2xl: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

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
| s2h | 400 | 400 | 0 | 0 | 60.50 | 53.14 | 48.48 | 52.75 | 60.50 |
| s2xl | 400 | 400 | 0 | 1 | 59.50 | 50.80 | 47.53 | 56.00 | 59.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +1.00 | -1.50 to +3.75 |
| balanced accuracy | +2.34 | -2.93 to +7.82 |
| macro f1 | +0.95 | -3.15 to +5.27 |
| neutral share | -3.25 | -5.99 to -0.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval includes zero. This is not evidence of no effect (protocol Section 4.6).

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 34 (gained 15, lost 11, wrong to other wrong 8).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 10 | 5 | 5 | 1 |
| fear | 5 | 1 | 2 | 1 |
| sadness | 5 | 1 | 0 | 0 |
| joy | 4 | 0 | 2 | 0 |
| guilt | 2 | 2 | 3 | 1 |
| neutral | 8 | 6 | 21 | 8 |
| invalid | 0 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 95.50 | 93.27 to 97.49 | 59.50 | 60.50 | +1.00 | -0.75 to +2.75 |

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

