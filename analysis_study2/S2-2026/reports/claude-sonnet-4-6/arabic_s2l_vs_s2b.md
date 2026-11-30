# s2l - s2b: claude-sonnet-4-6, arabic

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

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
| s2l | 400 | 400 | 0 | 2 | 58.25 | 48.66 | 44.53 | 55.00 | 58.25 |
| s2b | 400 | 400 | 0 | 7 | 50.75 | 55.19 | 44.69 | 32.25 | 50.75 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +7.50 | +3.00 to +12.03 |
| balanced accuracy | -6.52 | -11.99 to -1.71 |
| macro f1 | -0.16 | -4.71 to +4.00 |
| neutral share | +22.75 | +18.50 to +27.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +1.75 to +13.25 (alpha 0.0125); cluster-swap p = 0.0024; Bonferroni-adjusted p = 0.0096.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 103 (gained 58, lost 28, wrong to other wrong 17).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 3 | 1 | 52 | 17 |
| fear | 1 | 0 | 8 | 2 |
| sadness | 0 | 0 | 14 | 2 |
| joy | 2 | 0 | 15 | 4 |
| guilt | 4 | 0 | 7 | 1 |
| neutral | 93 | 57 | 2 | 2 |
| invalid | 0 | 0 | 5 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2b | 400 | 99.00 | 97.99 to 99.75 | 50.75 | 51.00 | +0.25 | +0.00 to +0.75 |
| s2l | 400 | 100.00 | 100.00 to 100.00 | 58.25 | 58.25 | +0.00 | +0.00 to +0.00 |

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

