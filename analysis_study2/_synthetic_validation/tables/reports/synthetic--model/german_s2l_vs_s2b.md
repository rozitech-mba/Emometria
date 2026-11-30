# s2l - s2b: synthetic/model, german

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: primary family. Replicate 1. Differences are s2l minus s2b in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2l | germany_s2l.txt | b09488555d14d1868e71b7ad612fcaca419ccfcf5b317fdb3829a88a092236f6 | 153 |
| s2b | germany_s2b.txt | 84bed6779e4499b00e421a4574e32fe534f131e2580a218d7e89e2b1281c5c24 | 55 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

Cue dose (german, CUE_DOSE.md): 4 cue units (numeric 1, directive 3, benchmark reference 0; DE-36, DE-37, DE-42b, DE-43); cues slot 80 words, 98 tokens (count_tokens), 134 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2l | 400 | 400 | 0 | 0 | 55.00 | 55.00 | 55.00 | 16.50 | 55.00 |
| s2b | 400 | 400 | 0 | 0 | 50.00 | 50.00 | 50.00 | 16.50 | 50.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | +5.00 | +3.00 to +7.25 |
| balanced accuracy | +5.00 | +2.97 to +7.21 |
| macro f1 | +5.00 | +2.98 to +7.21 |
| neutral share | +0.00 | -1.25 to +1.25 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Primary family: family-adjusted interval +2.50 to +8.00 (alpha 0.0125); cluster-swap p = 0.0001; Bonferroni-adjusted p = 0.0002.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

## Labels gained and lost

Changed predictions: 20 (gained 20, lost 0, wrong to other wrong 0).

| label | predictions into label | of which correct | out of label | of which were correct |
|---|---|---|---|---|
| anger | 3 | 3 | 3 | 0 |
| fear | 3 | 3 | 3 | 0 |
| sadness | 4 | 4 | 3 | 0 |
| joy | 4 | 4 | 4 | 0 |
| guilt | 3 | 3 | 4 | 0 |
| neutral | 3 | 3 | 3 | 0 |

