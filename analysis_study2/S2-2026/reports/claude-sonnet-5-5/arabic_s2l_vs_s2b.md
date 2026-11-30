# s2l - s2b: claude-sonnet-5-5, arabic

Study S2-2026, run run-20261130-claude-sonnet-5-5. Model role: generalisation. Estimand: primary contrast on a generalisation model (secondary). Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 0 | 62.25 | 51.24 | 48.94 | 63.00 | 62.25 |
| s2b | 400 | 400 | 0 | 4 | 54.25 | 61.31 | 48.17 | 35.25 | 54.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +8.00 | +3.25 to +12.78 |
| balanced accuracy | -10.07 | -16.59 to -3.88 |
| macro f1 | +0.77 | -5.10 to +6.21 |
| neutral share | +27.75 | +23.50 to +32.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 118 (gained 65, lost 33, wrong to other wrong 20).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 2 | 0 | 52 | 21 |
| fear | 0 | 0 | 18 | 5 |
| sadness | 1 | 1 | 10 | 2 |
| joy | 1 | 0 | 19 | 3 |
| guilt | 3 | 0 | 15 | 2 |
| neutral | 111 | 64 | 0 | 0 |
| invalid | 0 | 0 | 4 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 92.75 | 90.02 to 95.24 | 54.25 | 54.00 | -0.25 | -2.26 to +1.75 |
| s2l | 400 | 93.50 | 91.00 to 95.75 | 62.25 | 62.50 | +0.25 | -2.00 to +2.50 |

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

