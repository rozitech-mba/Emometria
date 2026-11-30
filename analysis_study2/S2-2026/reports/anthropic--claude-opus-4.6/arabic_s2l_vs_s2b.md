# s2l - s2b: anthropic/claude-opus-4.6, arabic

Study S2-2026, run run-20261130-continuity. Model role: continuity. Estimand: primary contrast on a continuity model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 0 | 52.75 | 57.99 | 47.07 | 38.25 | 52.75 |
| s2b | 400 | 400 | 0 | 0 | 43.50 | 57.93 | 41.91 | 21.75 | 43.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +9.25 | +5.50 to +13.03 |
| balanced accuracy | +0.06 | -4.35 to +3.96 |
| macro f1 | +5.17 | +1.81 to +8.33 |
| neutral share | +16.50 | +12.78 to +20.45 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 76 (gained 50, lost 13, wrong to other wrong 13).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 2 | 2 | 39 | 10 |
| fear | 0 | 0 | 9 | 2 |
| sadness | 2 | 0 | 11 | 1 |
| joy | 4 | 2 | 9 | 0 |
| guilt | 0 | 0 | 6 | 0 |
| neutral | 68 | 46 | 2 | 0 |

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

