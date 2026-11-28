# s2x - s2b: synthetic/model, spanish

Study SYNTHETIC-VALIDATION, run synthetic. Comparison type: primary. Replicate 1. Differences are s2x minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | n/a | n/a | n/a |
| s2b | n/a | n/a | n/a |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

| condition | items | missing | invalid | accuracy | balanced accuracy | macro-F1 | majority-label share |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 (anger) |
| s2b | 400 | 0 | 0 | 50.00 | 50.00 | 50.00 | 16.75 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +10.00 | +7.25 to +13.00 |
| balanced accuracy | +10.00 | +7.32 to +13.02 |
| macro f1 | +10.00 | +7.32 to +13.01 |
| majority share | -0.25 | -2.00 to +1.50 |

Primary family: family-adjusted interval +6.50 to +13.88 (alpha 0.0125); cluster-swap p = 0.0005; Bonferroni-adjusted p = 0.0020.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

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

