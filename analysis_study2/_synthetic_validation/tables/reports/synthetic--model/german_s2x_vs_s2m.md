# s2x - s2m: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2m | germany_s2m.txt | 429d8d73e697a1ef7e4da362230fc9ac39e310d8284c1b0835f8bcb93f35b684 | 728 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 | 60.00 |
| s2m | 400 | 400 | 0 | 0 | 52.50 | 52.50 | 52.50 | 16.50 | 52.50 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +7.50 | +5.00 to +10.25 |
| balanced accuracy | +7.50 | +5.03 to +10.21 |
| macro f1 | +7.50 | +5.03 to +10.20 |
| neutral share | +0.00 | -1.50 to +1.50 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +4.50 to +10.88 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 30 (gained 30, lost 0, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 5 | 5 | 5 | 0 |
| fear | 5 | 5 | 5 | 0 |
| sadness | 5 | 5 | 5 | 0 |
| joy | 5 | 5 | 5 | 0 |
| guilt | 5 | 5 | 5 | 0 |
| neutral | 5 | 5 | 5 | 0 |

