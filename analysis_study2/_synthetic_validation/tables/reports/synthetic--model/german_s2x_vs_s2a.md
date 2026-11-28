# s2x - s2a: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: anchor. Replicate 1. Differences are s2x minus s2a in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | germany_s2x.txt | 691f2ca2dac9644805885bc757f972589e0213906259faec7f1f5f6f8e8bf67d | 716 |
| s2a | germany_s2a.txt | abbc6e2c181e74bb60722dd72d1ff70ce3855745d0428f90a28307f204c5d257 | 27 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2x | 400 | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 | 60.00 |
| s2a | 400 | 400 | 0 | 0 | 45.00 | 45.00 | 45.00 | 16.50 | 45.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +15.00 | +11.50 to +18.75 |
| balanced accuracy | +15.00 | +11.54 to +18.64 |
| macro f1 | +15.00 | +11.55 to +18.64 |
| neutral share | +0.00 | -2.25 to +2.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 60 (gained 60, lost 0, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 10 | 10 | 10 | 0 |
| fear | 10 | 10 | 10 | 0 |
| sadness | 10 | 10 | 10 | 0 |
| joy | 10 | 10 | 10 | 0 |
| guilt | 10 | 10 | 10 | 0 |
| neutral | 10 | 10 | 10 | 0 |

