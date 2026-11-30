# s2xl - s2x: claude-sonnet-4-6, german

Study S2-2026, run run-20261128-claude-sonnet-4-6. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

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
| s2xl | 400 | 400 | 0 | 1 | 67.75 | 44.68 | 31.14 | 70.50 | 67.75 |
| s2x | 400 | 400 | 0 | 1 | 59.25 | 52.50 | 31.02 | 57.25 | 59.25 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +8.50 | +5.25 to +11.97 |
| balanced accuracy | -7.81 | -19.24 to +0.87 |
| macro f1 | +0.13 | -5.22 to +5.02 |
| neutral share | +13.25 | +10.00 to +16.71 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 236 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +4.26 to +12.78 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 399 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 56 (gained 43, lost 9, wrong to other wrong 4).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 0 | 38 | 6 |
| fear | 0 | 0 | 3 | 1 |
| sadness | 1 | 1 | 2 | 0 |
| joy | 0 | 0 | 8 | 2 |
| guilt | 0 | 0 | 4 | 0 |
| neutral | 53 | 42 | 0 | 0 |
| invalid | 1 | 0 | 1 | 0 |

## Stability (replicate 1 against replicate 2)

| condition | items | item agreement | 95% CI | accuracy rep 1 | accuracy rep 2 | spread | 95% CI |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 100.00 | 100.00 to 100.00 | 59.25 | 59.25 | +0.00 | +0.00 to +0.00 |
| s2xl | 400 | 99.50 | 98.75 to 100.00 | 67.75 | 68.00 | +0.25 | +0.00 to +0.75 |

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

