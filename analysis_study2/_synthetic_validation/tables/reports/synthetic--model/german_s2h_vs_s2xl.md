# s2h - s2xl: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | germany_s2h.txt | 388e7a790cb2f69e05151e6c86797081f76e95d7f6218239d2347d1321abb303 | 792 |
| s2xl | germany_s2xl.txt | c3d4d76263f527a97133e116ec7cb6096fa00d0c42cd3a5f8fdaae13031af5cc | 796 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

Cue dose (german, CUE_DOSE.md): 4 cue units (numeric 1, directive 3, benchmark reference 0; DE-36, DE-37, DE-42b, DE-43); cues slot 80 words, 98 tokens (count_tokens), 134 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 0 | 62.50 | 62.50 | 62.50 | 16.50 | 62.50 |
| s2xl | 400 | 400 | 0 | 0 | 65.00 | 65.00 | 65.00 | 16.50 | 65.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.50 | -4.00 to -1.00 |
| balanced accuracy | -2.50 | -4.17 to -1.05 |
| macro f1 | -2.50 | -4.16 to -1.04 |
| neutral share | +0.00 | -1.00 to +1.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 10 (gained 0, lost 10, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 2 | 0 | 2 | 2 |
| fear | 2 | 0 | 2 | 2 |
| sadness | 2 | 0 | 1 | 1 |
| joy | 1 | 0 | 1 | 1 |
| guilt | 1 | 0 | 2 | 2 |
| neutral | 2 | 0 | 2 | 2 |

