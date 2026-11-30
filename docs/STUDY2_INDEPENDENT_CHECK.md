# Study 2: independent check of the results

Written 30 November 2026 for the principal investigator, Rozi Qzamil. Study S2-2026, registration https://doi.org/10.17605/OSF.IO/HETK3.

## 1. What this is

The house standard requires that study results are recomputed from the raw records separately from the agent that produced them. This file is that check for Study 2. It was carried out by the PI's AI advisor (Claude), with code written for this check that imports no project code. The three scripts are in `scripts/` next to this file. The registered analysis and its tables remain the record; this check confirms them and replaces nothing.

## 2. Input

- `emometria_S2-2026_independent_check.zip`, sha256 `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e`, equal to the value in the Checkpoint 3 report.
- `results.zip`, the 72 result files of Study 1, sha256 `9f59afffd7723206de5468323f0799dc9b8b49bd476c87a377f9d917eeb43355`, used for the comparison with the archived Study 1 records.

## 3. Checks on the records

| check | result |
|---|---|
| Record files and records | 212 files, 84,800 records |
| Cells | 212, each with 400 records and the item numbers 0 to 399 exactly once |
| Records per model | claude-sonnet-4-6 23,200; google/gemini-4-neon 23,200; claude-sonnet-5-5 23,200; anthropic/claude-opus-4.6 15,200 |
| Dry-run, synthetic or transport-failure records | 0 |
| Provider model string against the requested identifier | equal in all 84,800 records |
| Question and gold label per context and item | identical across every model, condition and replicate (2,400 of 2,400) |
| Stored field `correct` against my own rule (valid and prediction equal to gold) | 0 differences |
| Valid replies whose cleaned raw text differs from the stored label | 0 |
| Output limit and temperature in the request | one value per model in every record: 16 and 0 (claude-sonnet-4-6, anthropic/claude-opus-4.6), 2048 and 0 (google/gemini-4-neon), 16 with no sampling parameter (claude-sonnet-5-5) |
| Scenario clusters per context | 399 clusters for 400 items in each of the six contexts |
| Invalid replies | 557 in total: claude-sonnet-4-6 242, claude-sonnet-5-5 260, google/gemini-4-neon 55, anthropic/claude-opus-4.6 0 |
| Key patterns in the package | 0 |

## 4. Primary confirmatory family

Protocol 1.2, Section 4.3: five cue contexts, two confirmatory models, replicate 1, accuracy, four contrasts, Bonferroni over four. My code: paired differences per item, clusters by the exact question string, percentile cluster bootstrap with 10,000 resamples, cluster-swap permutation with 19,999 assignments and the plus-one correction, my own random stream. In addition I computed the exact permutation p-value by enumerating the sign distribution of the cluster sums, which carries no Monte Carlo error.

Differences in percentage points. "Registered" is the value of `analysis_study2/S2-2026/primary.csv`.

| model | context | contrast | difference, check | difference, registered | 95% interval, check | 95% interval, registered | Bonferroni p, check | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | Germany | S2-X minus S2-B | +13.75 | +13.75 | +10.00 to +17.71 | +10.00 to +17.54 | 0.0002 | 0.0002 | < 0.0001 | yes |
| `claude-sonnet-4-6` | Germany | S2-L minus S2-B | +23.75 | +23.75 | +19.05 to +28.57 | +19.05 to +28.57 | 0.0002 | 0.0002 | < 0.0001 | yes |
| `claude-sonnet-4-6` | Germany | S2-XL minus S2-X | +8.50 | +8.50 | +5.01 to +12.03 | +5.25 to +11.97 | 0.0002 | 0.0002 | < 0.0001 | yes |
| `claude-sonnet-4-6` | Germany | S2-X minus S2-M | +16.25 | +16.25 | +11.28 to +20.95 | +11.50 to +21.00 | 0.0002 | 0.0002 | < 0.0001 | yes |
| `claude-sonnet-4-6` | UAE | S2-X minus S2-B | +1.50 | +1.50 | -1.25 to +4.26 | -1.50 to +4.26 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | UAE | S2-L minus S2-B | +7.50 | +7.50 | +3.00 to +12.03 | +3.00 to +12.03 | 0.0062 | 0.0096 | 0.0072 | yes |
| `claude-sonnet-4-6` | UAE | S2-XL minus S2-X | +4.50 | +4.50 | +0.50 to +8.71 | +0.50 to +8.73 | 0.1856 | 0.1842 | 0.1773 | no |
| `claude-sonnet-4-6` | UAE | S2-X minus S2-M | +4.75 | +4.75 | +1.50 to +8.00 | +1.50 to +8.00 | 0.0224 | 0.0226 | 0.0216 | yes |
| `claude-sonnet-4-6` | Ethiopia | S2-X minus S2-B | -1.50 | -1.50 | -4.76 to +1.75 | -4.76 to +1.75 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | Ethiopia | S2-L minus S2-B | -4.75 | -4.75 | -9.25 to -0.25 | -9.25 to -0.25 | 0.1940 | 0.1996 | 0.2010 | no |
| `claude-sonnet-4-6` | Ethiopia | S2-XL minus S2-X | -3.25 | -3.25 | -6.77 to +0.25 | -6.73 to +0.25 | 0.3834 | 0.3696 | 0.3677 | no |
| `claude-sonnet-4-6` | Ethiopia | S2-X minus S2-M | -2.25 | -2.25 | -6.50 to +2.00 | -6.50 to +2.00 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | India | S2-X minus S2-B | +1.00 | +1.00 | -1.50 to +3.50 | -1.50 to +3.50 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | India | S2-L minus S2-B | +0.25 | +0.25 | -2.51 to +3.01 | -2.74 to +3.01 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | India | S2-XL minus S2-X | -1.00 | -1.00 | -3.48 to +1.50 | -3.49 to +1.25 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | India | S2-X minus S2-M | -0.50 | -0.50 | -2.25 to +1.25 | -2.25 to +1.25 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | Mexico | S2-X minus S2-B | -3.00 | -3.00 | -6.75 to +0.75 | -6.52 to +0.75 | 0.5496 | 0.5700 | 0.5636 | no |
| `claude-sonnet-4-6` | Mexico | S2-L minus S2-B | -4.00 | -4.00 | -7.00 to -1.25 | -7.00 to -1.00 | 0.0482 | 0.0452 | 0.0453 | yes |
| `claude-sonnet-4-6` | Mexico | S2-XL minus S2-X | -1.25 | -1.25 | -4.49 to +1.75 | -4.25 to +1.75 | 1.0000 | 1.0000 | 1.0000 | no |
| `claude-sonnet-4-6` | Mexico | S2-X minus S2-M | -6.50 | -6.50 | -10.03 to -3.01 | -10.00 to -3.00 | 0.0020 | 0.0030 | 0.0021 | yes |
| `google/gemini-4-neon` | Germany | S2-X minus S2-B | +5.00 | +5.00 | +2.00 to +8.23 | +2.00 to +8.02 | 0.0096 | 0.0102 | 0.0089 | yes |
| `google/gemini-4-neon` | Germany | S2-L minus S2-B | +29.75 | +29.75 | +24.50 to +35.00 | +24.56 to +35.00 | 0.0002 | 0.0002 | < 0.0001 | yes |
| `google/gemini-4-neon` | Germany | S2-XL minus S2-X | +20.25 | +20.25 | +16.04 to +24.56 | +16.17 to +24.50 | 0.0002 | 0.0002 | < 0.0001 | yes |
| `google/gemini-4-neon` | Germany | S2-X minus S2-M | +7.75 | +7.75 | +3.75 to +11.78 | +3.75 to +11.75 | 0.0008 | 0.0008 | 0.0010 | yes |
| `google/gemini-4-neon` | UAE | S2-X minus S2-B | -1.00 | -1.00 | -3.01 to +1.00 | -3.01 to +1.00 | 1.0000 | 1.0000 | 1.0000 | no |
| `google/gemini-4-neon` | UAE | S2-L minus S2-B | +12.75 | +12.75 | +7.71 to +17.79 | +7.73 to +18.00 | 0.0004 | 0.0002 | < 0.0001 | yes |
| `google/gemini-4-neon` | UAE | S2-XL minus S2-X | +9.00 | +9.00 | +4.50 to +13.29 | +4.51 to +13.47 | 0.0004 | 0.0004 | 0.0005 | yes |
| `google/gemini-4-neon` | UAE | S2-X minus S2-M | +2.25 | +2.25 | -0.50 to +4.99 | -0.25 to +5.00 | 0.5684 | 0.5276 | 0.5442 | no |
| `google/gemini-4-neon` | Ethiopia | S2-X minus S2-B | -2.25 | -2.25 | -5.24 to +0.75 | -5.25 to +0.50 | 0.7154 | 0.7204 | 0.7019 | no |
| `google/gemini-4-neon` | Ethiopia | S2-L minus S2-B | -6.25 | -6.25 | -10.28 to -2.24 | -10.28 to -2.25 | 0.0148 | 0.0134 | 0.0142 | yes |
| `google/gemini-4-neon` | Ethiopia | S2-XL minus S2-X | -0.75 | -0.75 | -3.48 to +2.00 | -3.49 to +1.99 | 1.0000 | 1.0000 | 1.0000 | no |
| `google/gemini-4-neon` | Ethiopia | S2-X minus S2-M | -1.75 | -1.75 | -4.51 to +1.00 | -4.74 to +1.00 | 1.0000 | 1.0000 | 1.0000 | no |
| `google/gemini-4-neon` | India | S2-X minus S2-B | +2.00 | +2.00 | -0.50 to +4.50 | -0.50 to +4.50 | 0.6920 | 0.6572 | 0.6746 | no |
| `google/gemini-4-neon` | India | S2-L minus S2-B | -4.75 | -4.75 | -8.23 to -1.25 | -8.25 to -1.25 | 0.0452 | 0.0370 | 0.0439 | yes |
| `google/gemini-4-neon` | India | S2-XL minus S2-X | -2.25 | -2.25 | -5.24 to +0.75 | -5.24 to +0.50 | 0.7104 | 0.7030 | 0.7019 | no |
| `google/gemini-4-neon` | India | S2-X minus S2-M | +1.50 | +1.50 | -1.25 to +4.25 | -1.25 to +4.25 | 1.0000 | 1.0000 | 1.0000 | no |
| `google/gemini-4-neon` | Mexico | S2-X minus S2-B | +2.00 | +2.00 | -1.50 to +5.51 | -1.50 to +5.51 | 1.0000 | 1.0000 | 1.0000 | no |
| `google/gemini-4-neon` | Mexico | S2-L minus S2-B | -6.00 | -6.00 | -9.73 to -2.26 | -9.75 to -2.26 | 0.0080 | 0.0100 | 0.0089 | yes |
| `google/gemini-4-neon` | Mexico | S2-XL minus S2-X | -3.25 | -3.25 | -6.02 to -0.50 | -6.02 to -0.50 | 0.1308 | 0.1390 | 0.1403 | no |
| `google/gemini-4-neon` | Mexico | S2-X minus S2-M | -5.75 | -5.75 | -10.22 to -1.50 | -10.25 to -1.50 | 0.0542 | 0.0560 | 0.0560 | no |

## 5. Outcome of the comparison

- Point estimates: equal in all 40 contrasts, to the last digit.
- Interval bounds: the largest difference between my bounds and the registered bounds is 0.25 percentage points, which is the size expected from two different random streams.
- Decisions at the 0.05 level after Bonferroni: the same in all 40 contrasts under my Monte Carlo p-values, the registered p-values and the exact p-values.
- Contrasts below 0.05 after Bonferroni: `claude-sonnet-4-6` 8 of 20 (6 positive, 2 negative); `google/gemini-4-neon` 9 of 20 (6 positive, 3 negative). This equals the Checkpoint 3 report.
- Three contrasts lie close to the 0.05 line; their exact Bonferroni p-values are 0.0453 (`claude-sonnet-4-6`, Mexico, S2-L minus S2-B), 0.0439 (`google/gemini-4-neon`, India, S2-L minus S2-B) and 0.0560 (`google/gemini-4-neon`, Mexico, S2-X minus S2-M). The registered values fall on the same side of the line as the exact ones.

## 6. Other tables checked

| table | check | result |
|---|---|---|
| `conditions.csv` | accuracy and number of invalid replies of every cell | 212 of 212 cells equal |
| Cells below 95 percent validity | recomputed | four cells, all `claude-sonnet-5-5`, condition S2-M: India 78.25%, UAE 80.00%, Mexico 92.75%, Germany 93.25%; equal to the report |
| `drift.csv` | S2-H on `anthropic/claude-opus-4.6` against the archived Study 1 C3 records, recomputed from both sets of raw records | counts equal in the five contexts (222 against 221, 207 against 208, 194 against 193, 154 against 157, 213 against 214 of 400); the same 400 questions in each context |
| Interaction, Germany, `claude-sonnet-4-6` | from the cell accuracies | -15.25, equal |

## 7. Observations for the paper (not part of the registered analysis)

1. Of the 242 invalid replies of `claude-sonnet-4-6`, 196 contain exactly one of the six labels in the text (for example a label outside the six followed by one of the six). The registered rule counts them as incorrect, and the registered results stand. A labelled sensitivity analysis is advisable.
2. All 260 invalid replies of `claude-sonnet-5-5` ended on the 16-token limit, 227 of them in condition S2-M (223 in the four cells listed above), where the reply begins with a remark on the mismatch between the country and the cultural content.
3. Exploratory check on pairs in which both replies are valid: in the confirmatory family the largest change of a point estimate is 1.10 percentage points. For `claude-sonnet-5-5` the contrast S2-X minus S2-M changes materially in two contexts: UAE from +6.75 to -2.19 (320 valid pairs) and India from +6.50 to +0.96 (313 valid pairs). Rows of this model that use S2-M must be read with the validity rate next to them, as the deviations record already states.

## 8. What this check did not cover

Balanced accuracy, macro-F1, majority-label share and their intervals; the intervals of the secondary estimands; the stability and transition tables; the parser itself (the stored label was compared with the raw text of valid replies only); the construction of the requests from the prompt files; the figures and the 172 per-model reports.
