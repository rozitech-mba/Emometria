# s2xl - s2x: synthetic/model, spanish

Study SYNTHETIC-VALIDATION, run synthetic. Comparison type: primary. Replicate 1. Differences are s2xl minus s2x in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2xl | n/a | n/a | n/a |
| s2x | n/a | n/a | n/a |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

| condition | items | missing | invalid | accuracy | balanced accuracy | macro-F1 | majority-label share |
|---|---|---|---|---|---|---|---|
| s2xl | 400 | 0 | 0 | 75.00 | 75.00 | 75.00 | 16.50 (anger) |
| s2x | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +15.00 | +11.75 to +18.50 |
| balanced accuracy | +15.00 | +11.64 to +18.52 |
| macro f1 | +15.00 | +11.68 to +18.55 |
| majority share | +0.00 | -2.25 to +2.25 |

Primary family: family-adjusted interval +10.50 to +19.38 (alpha 0.0125); cluster-swap p = 0.0005; Bonferroni-adjusted p = 0.0020.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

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

