# s2h - s2xl: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Comparison type: secondary. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | n/a | n/a | n/a |
| s2xl | n/a | n/a | n/a |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

| condition | items | missing | invalid | accuracy | balanced accuracy | macro-F1 | majority-label share |
|---|---|---|---|---|---|---|---|
| s2h | 400 | 0 | 0 | 62.50 | 62.50 | 62.50 | 16.75 (anger) |
| s2xl | 400 | 0 | 0 | 65.00 | 65.00 | 65.00 | 16.75 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -2.50 | -4.25 to -1.00 |
| balanced accuracy | -2.50 | -4.21 to -1.03 |
| macro f1 | -2.50 | -4.20 to -1.03 |
| majority share | +0.00 | -1.00 to +1.00 |

Descriptive comparison (secondary estimand); no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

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

