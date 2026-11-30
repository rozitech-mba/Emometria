# s2m - s2b: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: mismatched content. Replicate 1. Differences are s2m minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2m | germany_s2m.txt | 429d8d73e697a1ef7e4da362230fc9ac39e310d8284c1b0835f8bcb93f35b684 | 728 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2m | 400 | 400 | 0 | 0 | 52.50 | 52.50 | 52.50 | 16.50 | 52.50 |
| s2b | 400 | 400 | 0 | 0 | 50.00 | 50.00 | 50.00 | 16.50 | 50.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +2.50 | +1.00 to +4.00 |
| balanced accuracy | +2.50 | +1.03 to +4.12 |
| macro f1 | +2.50 | +1.03 to +4.11 |
| neutral share | +0.00 | -1.00 to +1.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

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

