# s2xl - s2x: synthetic/model, german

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
| s2xl | 400 | 0 | 0 | 65.00 | 65.00 | 65.00 | 16.75 (anger) |
| s2x | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +5.00 | +3.00 to +7.25 |
| balanced accuracy | +5.00 | +2.95 to +7.25 |
| macro f1 | +5.00 | +2.98 to +7.25 |
| majority share | +0.25 | -1.00 to +1.50 |

Primary family: family-adjusted interval +2.50 to +7.75 (alpha 0.0125); cluster-swap p = 0.0005; Bonferroni-adjusted p = 0.0020.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 20 (gained 20, lost 0, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 4 | 4 | 3 | 0 |
| fear | 4 | 4 | 4 | 0 |
| sadness | 3 | 3 | 4 | 0 |
| joy | 3 | 3 | 3 | 0 |
| guilt | 3 | 3 | 3 | 0 |
| neutral | 3 | 3 | 3 | 0 |

