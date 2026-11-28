# s2h - s2xl: synthetic/model, spanish

Study SYNTHETIC-VALIDATION, run synthetic. Model role: confirmatory. Estimand: wrapper rebuild. Replicate 1. Differences are s2h minus s2xl in percentage points; items pairwise complete.

## Prompts compared

| condition | file | sha256 | words |
|---|---|---|---|
| s2h | mexico_s2h.txt | c398b8228699144e27cd695b70c50474ed5081e2aaa08fea786e1081482cae49 | 866 |
| s2xl | mexico_s2xl.txt | c217e1659ecccf79dd362914ab9c354249109e4804d736283100f0fc4e54b423 | 866 |

Data source: synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)

Cue dose (spanish, CUE_DOSE.md): 1 cue units (numeric 1, directive 0, benchmark reference 0; MX-38); cues slot 43 words, 58 tokens (count_tokens), 80 (characters / 4).

## Metrics

Accuracy, balanced accuracy, macro-F1 and neutral share are computed on recorded responses; balanced accuracy and macro-F1 divide by six. Missing is counted against the archived rows; the last column is the sensitivity line with missing counted as incorrect.

| condition | expected | recorded | missing | invalid | accuracy | balanced accuracy | macro-F1 | neutral share | accuracy, missing as incorrect |
|---|---|---|---|---|---|---|---|---|---|
| s2h | 400 | 400 | 0 | 0 | 62.50 | 62.50 | 62.50 | 16.50 | 62.50 |
| s2xl | 400 | 400 | 0 | 0 | 75.00 | 75.00 | 75.00 | 16.50 | 75.00 |

## Differences and uncertainty

| metric | difference | 95% interval |
|---|---|---|
| accuracy | -12.50 | -15.75 to -9.50 |
| balanced accuracy | -12.51 | -15.84 to -9.38 |
| macro f1 | -12.50 | -15.86 to -9.44 |
| neutral share | +0.00 | -2.00 to +2.00 |

Bootstrap draws in which a label had no gold support (balanced accuracy and macro-F1 count it as recall 0 and F1 0): 0 of 10000; labels without gold support in the sample: none.

Secondary estimand; no p-value is reported.

The 95 percent interval excludes zero.

Pairs: 400 of 400 items in 400 scenario clusters; 0 items excluded because a response was missing.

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

