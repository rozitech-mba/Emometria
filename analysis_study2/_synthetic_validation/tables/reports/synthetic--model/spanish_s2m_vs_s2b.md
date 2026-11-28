# s2m - s2b: synthetic/model, spanish

Study SYNTHETIC-VALIDATION, run synthetic. Comparison type: secondary. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | n/a | n/a | n/a |
| s2b | n/a | n/a | n/a |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

| condition | items | missing | invalid | accuracy | balanced accuracy | macro-F1 | majority-label share |
|---|---|---|---|---|---|---|---|
| s2m | 400 | 0 | 0 | 52.50 | 52.50 | 52.50 | 16.50 (anger) |
| s2b | 400 | 0 | 0 | 50.00 | 50.00 | 50.00 | 16.75 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.50 | +1.00 to +4.25 |
| balanced accuracy | +2.50 | +1.03 to +4.20 |
| macro f1 | +2.50 | +1.04 to +4.16 |
| majority share | -0.25 | -1.01 to +0.50 |

Descriptive comparison (secondary estimand); no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 10 (gained 10, lost 0, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 1 | 1 | 2 | 0 |
| fear | 1 | 1 | 1 | 0 |
| sadness | 2 | 2 | 1 | 0 |
| joy | 2 | 2 | 2 | 0 |
| guilt | 2 | 2 | 2 | 0 |
| neutral | 2 | 2 | 2 | 0 |

