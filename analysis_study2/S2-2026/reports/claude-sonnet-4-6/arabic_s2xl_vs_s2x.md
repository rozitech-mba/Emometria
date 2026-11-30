# s2xl - s2x: claude-sonnet-4-6, arabic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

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
| s2xl | 400 | 400 | 0 | 2 | 56.75 | 48.33 | 43.64 | 52.75 | 56.75 |
| s2x | 400 | 400 | 0 | 6 | 52.25 | 55.32 | 45.76 | 34.50 | 52.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +4.50 | +0.50 to +8.73 |
| balanced accuracy | -6.99 | -12.20 to -2.49 |
| macro f1 | -2.11 | -6.54 to +1.80 |
| neutral share | +18.25 | +14.29 to +22.19 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval -0.75 to +9.75 (alpha 0.0125); cluster-swap p = 0.0461; Bonferroni-adjusted p = 0.1842.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 78 (gained 44, lost 26, wrong to other wrong 8).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 0 | 39 | 18 |
| fear | 1 | 0 | 3 | 2 |
| sadness | 2 | 0 | 13 | 1 |
| joy | 0 | 0 | 13 | 4 |
| guilt | 0 | 0 | 5 | 1 |
| neutral | 73 | 44 | 0 | 0 |
| invalid | 1 | 0 | 5 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 99.25 | 98.25 to 100.00 | 52.25 | 52.25 | +0.00 | -0.75 to +0.75 |
| s2xl | 400 | 99.00 | 97.99 to 99.75 | 56.75 | 56.00 | -0.75 | -1.75 to +0.00 |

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

