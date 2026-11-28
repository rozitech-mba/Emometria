# s2h - s2xl: synthetic/model, spanish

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
| s2xl | 400 | 0 | 0 | 75.00 | 75.00 | 75.00 | 16.50 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -12.50 | -15.75 to -9.50 |
| balanced accuracy | -12.51 | -15.89 to -9.43 |
| macro f1 | -12.50 | -15.83 to -9.45 |
| majority share | +0.25 | -1.75 to +2.25 |

Descriptive comparison (secondary estimand); no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 50 (gained 0, lost 50, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 9 | 0 | 8 | 8 |
| fear | 8 | 0 | 8 | 8 |
| sadness | 8 | 0 | 8 | 8 |
| joy | 8 | 0 | 8 | 8 |
| guilt | 8 | 0 | 9 | 9 |
| neutral | 9 | 0 | 9 | 9 |

