# s2l - s2b: google/gemini-4-neon, arabic

Study S2-2026, run run-20261128-google--gemini-4-neon. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | uae_s2l.txt | 2b9784c7a5d6e718658ba14ed46caffd03453260c575ecb35928cc66513a4f9f | 138 |
| s2b | uae_s2b.txt | c4ec680118b19cca546f1654d1a48ce1c050a6f479b751561e72c74690875645 | 62 |

Data source: data/arabic_eng.json (CuLEmo, as archived for Study 1)

Cue dose (arabic, CUE_DOSE.md): 2 cue units (numeric 1, directive 1, benchmark reference 0; AE-38, AE-41b); cues slot 58 words, 77 tokens (count_tokens), 106 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 0 | 65.00 | 54.00 | 52.86 | 59.00 | 65.00 |
| s2b | 400 | 400 | 0 | 3 | 52.25 | 61.28 | 48.54 | 27.75 | 52.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +12.75 | +7.73 to +18.00 |
| balanced accuracy | -7.27 | -14.00 to -1.12 |
| macro f1 | +4.32 | -1.55 to +9.75 |
| neutral share | +31.25 | +26.75 to +35.84 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +6.25 to +19.50 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 133 (gained 84, lost 33, wrong to other wrong 16).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 1 | 59 | 20 |
| fear | 1 | 0 | 9 | 2 |
| sadness | 6 | 2 | 19 | 3 |
| joy | 0 | 0 | 33 | 5 |
| guilt | 0 | 0 | 10 | 3 |
| neutral | 125 | 81 | 0 | 0 |
| invalid | 0 | 0 | 3 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 95.00 | 92.75 to 97.00 | 52.25 | 51.50 | -0.75 | -2.51 to +1.00 |
| s2l | 400 | 95.50 | 93.28 to 97.49 | 65.00 | 62.25 | -2.75 | -4.75 to -1.00 |

## Provenance coverage

Records: 1600.

| field | share present |
|---|---|
| provider_model_string | 100.00 |
| provider_response_id | 100.00 |
| raw_response_text | 100.00 |
| finish_reason | 100.00 |
| latency_ms | 100.00 |

missing_fields lists observed: [(none)] x 1600

