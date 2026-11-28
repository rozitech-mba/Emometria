# s2x - s2m: synthetic/model, spanish

Study SYNTHETIC-VALIDATION, run synthetic. Comparison type: primary. Replicate 1. Differences are s2x minus s2m in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2x | n/a | n/a | n/a |
| s2m | n/a | n/a | n/a |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

| condition | items | missing | invalid | accuracy | balanced accuracy | macro-F1 | majority-label share |
|---|---|---|---|---|---|---|---|
| s2x | 400 | 0 | 0 | 60.00 | 60.00 | 60.00 | 16.50 (anger) |
| s2m | 400 | 0 | 0 | 52.50 | 52.50 | 52.50 | 16.50 (anger) |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +7.50 | +5.24 to +10.25 |
| balanced accuracy | +7.50 | +5.09 to +10.17 |
| macro f1 | +7.50 | +5.12 to +10.16 |
| majority share | +0.00 | -1.75 to +1.50 |

Primary family: family-adjusted interval +4.50 to +10.88 (alpha 0.0125); cluster-swap p = 0.0005; Bonferroni-adjusted p = 0.0020.

The 95 percent interval excludes zero.

Pairs: 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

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

