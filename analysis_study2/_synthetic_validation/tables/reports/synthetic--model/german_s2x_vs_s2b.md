# s2x - s2b: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 | 60.00 |
| s2b | 400 | 400 | 0 | 0 | 50.00 | 50.00 | 50.00 | 16.50 | 50.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +10.00 | +7.25 to +13.00 |
| balanced accuracy | +10.00 | +7.15 to +13.04 |
| macro f1 | +10.00 | +7.18 to +13.05 |
| neutral share | +0.00 | -1.75 to +1.75 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +6.50 to +14.00 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 40 (gained 40, lost 0, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 6 | 6 | 7 | 0 |
| fear | 6 | 6 | 6 | 0 |
| sadness | 7 | 7 | 6 | 0 |
| joy | 7 | 7 | 7 | 0 |
| guilt | 7 | 7 | 7 | 0 |
| neutral | 7 | 7 | 7 | 0 |

