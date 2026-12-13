# Study 2b (S2B-2026): independent check of the results

Prepared for the principal investigator, Rozi Qzamil, on 11 December 2026. The check was made separately from the agent that collected and analysed the data, as the Emometria house standard requires (Section 8). It was carried out by the AI advisor of the PI (Claude), as the check of Study 2 was. It reads the raw records of the independent-check package with code written for this check alone (Python with numpy; no file of the Emometria repository is imported) and compares what it finds with the analysis tables of the registered analysis and with the Checkpoint B2 report (`docs/CHECKPOINT_B2_REPORT.md`, commit `66b9b1c`).

Registration: https://doi.org/10.17605/OSF.IO/NXRA9. Protocol 1.3, sha256 `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083`. Code tag `v1.1.0-s2b3`.

## 1. Verdict

The registered analysis of Study 2b is reproduced. Every point estimate in the analysis tables that this check recomputed agrees with the raw records, every interval and p-value agrees within the tolerance expected from resampling with a different random stream, and no decision at the 0.05 level changes under an exact computation of the permutation p-values. The 139,200 records are complete, and no transport-failure record remains in any run. The items in Section 7 are observations to state next to the results; none of them is a fault of the analysis.

## 2. Package

| item | value |
|---|---|
| file | `emometria_S2B-2026_independent_check.zip` |
| sha256 | `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9` |
| size | 31,474,519 bytes |
| files after extraction into an empty folder | 381 |
| files listed in `SHA256SUMS.txt` and verified | 380 of 380 |
| sha256 of `STUDY2B_PROTOCOL.md` | `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083` |

The sha256 and the size equal the values in the Checkpoint B2 report.

## 3. Records

| model | arm | records | cells of 400 distinct items | valid | invalid | transport-failure records | returned model string equals the requested one | first call (UTC) | last call (UTC) |
|---|---|---|---|---|---|---|---|---|---|
| `claude-fable-5-2` | Low | 23,200 | 58 of 58 | 23,200 | 0 | 0 | 23,200 of 23,200 | 2026-11-30 13:12:15 | 2026-12-01 09:25:24 |
| `claude-fable-5-2` | High | 23,200 | 58 of 58 | 23,200 | 0 | 0 | 23,200 of 23,200 | 2026-11-30 13:12:17 | 2026-12-01 16:16:27 |
| `openai/gpt-6.2-astra` | Low | 23,200 | 58 of 58 | 23,200 | 0 | 0 | 23,200 of 23,200 | 2026-11-30 13:12:17 | 2026-12-01 03:50:53 |
| `openai/gpt-6.2-astra` | High | 23,200 | 58 of 58 | 23,200 | 0 | 0 | 23,200 of 23,200 | 2026-11-30 13:12:17 | 2026-12-01 16:06:57 |
| `google/gemini-4-argon` | Low | 23,200 | 58 of 58 | 23,182 | 18 | 0 | 23,200 of 23,200 | 2026-11-30 13:12:18 | 2026-12-01 18:32:01 |
| `google/gemini-4-argon` | High | 23,200 | 58 of 58 | 22,630 | 570 | 0 | 23,200 of 23,200 | 2026-11-30 13:12:44 | 2026-12-08 10:33:42 |

- Each run holds 58 cells: 38 of replicate 1 and 20 of replicate 2, as registered for the full size of both arms.
- Records marked as dry run or synthetic: 0. Records whose `correct` flag disagrees with "valid and predicted label equals gold label": 0.
- Records whose question, gold label, prompt hash or user-message hash differs from the same item of the same condition in another run or replicate: 0.
- Decoding as recorded in every record of a run: `claude-fable-5-2` Low {extra: {output_config: {effort: low}, thinking: {type: adaptive}}, max_tokens: 2048, temperature: null}; `claude-fable-5-2` High {extra: {output_config: {effort: high}, thinking: {type: adaptive}}, max_tokens: 2048, temperature: null}; `openai/gpt-6.2-astra` Low {extra: {reasoning: {effort: low}}, max_tokens: 2048, temperature: null}; `openai/gpt-6.2-astra` High {extra: {reasoning: {effort: high}}, max_tokens: 2048, temperature: null}; `google/gemini-4-argon` Low {extra: {reasoning: {effort: low}}, max_tokens: 8192, temperature: 0}; `google/gemini-4-argon` High {extra: {reasoning: {effort: high}}, max_tokens: 8192, temperature: 0}.

### Records replaced after transport failures

Read from the event logs. A transport failure leaves a record that the runner reruns in its end-of-cell pass.

| model | arm | transport-failure events | items rerun by the end-of-cell pass | reruns recovered | transport-failure records left |
|---|---|---|---|---|---|
| `claude-fable-5-2` | Low | 10 | 10 | 10 | 0 |
| `claude-fable-5-2` | High | 10 | 10 | 10 | 0 |
| `openai/gpt-6.2-astra` | Low | 0 | 0 | 0 | 0 |
| `openai/gpt-6.2-astra` | High | 0 | 0 | 0 | 0 |
| `google/gemini-4-argon` | Low | 0 | 0 | 0 | 0 |
| `google/gemini-4-argon` | High | 17 | 17 | 17 | 0 |

The 20 records of `claude-fable-5-2` that failed on the provider's credit error (D3) and the 17 records of `google/gemini-4-argon` arm High that failed during network outages (D5) were all rerun by the runner itself and recovered.

### Invalid responses

| model | arm | invalid | stopped on the output limit | provider `error` response | ended normally without a valid label |
|---|---|---|---|---|---|
| `google/gemini-4-argon` | Low | 18 | 0 | 0 | 18 |
| `google/gemini-4-argon` | High | 570 | 549 | 1 | 20 |

The four other runs have no invalid response. These counts equal those of the Checkpoint B2 report (Section 5, D6).

## 4. Recomputation against the analysis tables

Point estimates are compared to the sixth decimal, as the tables print them. Intervals are compared with a tolerance, because this check draws its own bootstrap resamples (10,000, percentile, clusters of identical question text) with a different random stream. Permutation p-values are compared with the exact two-sided cluster-swap p-value, which this check computes by enumerating the distribution of the sign-flipped cluster sums.

| table | rows compared | quantities recomputed | point estimates that differ | intervals or p-values outside tolerance |
|---|---|---|---|---|
| `conditions.csv` | 348 | accuracy, balanced accuracy, macro-F1, neutral share, invalid count | 0 | not applicable |
| `primary.csv` | 120 | the four differences, 95% and family intervals, p-value, Bonferroni p-value, number of clusters | 0 | 0 |
| `interaction.csv` | 30 | accuracy interaction and its interval | 0 | 0 |
| `secondary.csv` | 144 | accuracy difference | 0 | not recomputed |
| `pooled_exploratory.csv` | 48 | accuracy difference | 0 | not recomputed |
| `stability.csv` | 120 | accuracy of each replicate, spread, item agreement | 0 | not recomputed |
| `transitions.csv` | 258 | kept correct, gained, lost | 0 | not applicable |
| `reasoning_contrast_primary.csv` | 60 | High minus Low of each contrast, its interval, share of calls with reasoning in each arm | 0 | 0 |
| `reasoning_contrast_conditions.csv` | 105 | High minus Low of accuracy, balanced accuracy, macro-F1, neutral share; share of calls with reasoning | 0 | not recomputed |

- Largest difference between an interval bound of `primary.csv` and this check: 0.25 points for the 95% interval and 0.32 points for the family interval.
- Largest difference between a p-value of `primary.csv` (19,999 permutations) and the exact p-value: 0.0078. Contrasts whose Bonferroni p-value falls on the other side of 0.05 under the exact computation: 0.
- The rows of mode `missing_as_incorrect` equal the rows of mode `complete`, as they must with no missing item.
- The mean reasoning tokens and the replicate agreement printed next to each reasoning contrast were recomputed as well: 0 differ.
- Checkpoint B2 report, Section 7: all 222 numeric rows of the scenario table agree with this check when each section is read with the run named in its heading, and the 66 'holds' entries of the two interval criteria follow from the printed intervals. The assignment of the two arms of each model (merge note 5) is therefore correct.

## 5. Primary family as recomputed

Replicate 1, accuracy, n = 400 scenarios per cell (399 clusters), difference in percentage points with the 95% interval of the registered analysis, and the Bonferroni p-value over the four contrasts of a family: first as the registered analysis gives it, then exact. A row is marked when the registered Bonferroni p-value is below 0.05.

### `claude-fable-5-2`, arm Low

| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +7.50 | [4.49, 10.75] | 0.0002 | below 0.0001 | yes |
| Germany | S2-L minus S2-B | +14.75 | [10.78, 18.80] | 0.0002 | below 0.0001 | yes |
| Germany | S2-XL minus S2-X | +6.50 | [3.75, 9.50] | 0.0002 | 0.0001 | yes |
| Germany | S2-X minus S2-M | +7.00 | [4.01, 10.20] | 0.0002 | below 0.0001 | yes |
| UAE | S2-X minus S2-B | +2.00 | [-0.50, 4.50] | 0.6576 | 0.6746 | no |
| UAE | S2-L minus S2-B | +14.00 | [8.75, 19.50] | 0.0002 | below 0.0001 | yes |
| UAE | S2-XL minus S2-X | +9.25 | [4.26, 14.25] | 0.0016 | 0.0014 | yes |
| UAE | S2-X minus S2-M | -0.25 | [-2.76, 2.25] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-X minus S2-B | -0.25 | [-3.00, 2.50] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-L minus S2-B | -3.75 | [-8.02, 0.25] | 0.4058 | 0.4026 | no |
| Ethiopia | S2-XL minus S2-X | -3.00 | [-6.27, 0.25] | 0.3610 | 0.3537 | no |
| Ethiopia | S2-X minus S2-M | +1.25 | [-1.50, 4.01] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-B | -0.25 | [-2.75, 2.25] | 1.0000 | 1.0000 | no |
| India | S2-L minus S2-B | -2.00 | [-5.25, 1.25] | 1.0000 | 1.0000 | no |
| India | S2-XL minus S2-X | +0.25 | [-2.50, 3.00] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-M | +0.00 | [-2.75, 2.75] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-B | +1.25 | [-2.00, 4.51] | 1.0000 | 1.0000 | no |
| Mexico | S2-L minus S2-B | -5.00 | [-8.98, -1.00] | 0.0708 | 0.0674 | no |
| Mexico | S2-XL minus S2-X | -2.50 | [-5.51, 0.50] | 0.5650 | 0.5732 | no |
| Mexico | S2-X minus S2-M | +0.75 | [-2.00, 3.51] | 1.0000 | 1.0000 | no |

### `claude-fable-5-2`, arm High

| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +7.75 | [4.76, 10.78] | 0.0002 | below 0.0001 | yes |
| Germany | S2-L minus S2-B | +15.50 | [11.75, 19.30] | 0.0002 | below 0.0001 | yes |
| Germany | S2-XL minus S2-X | +5.00 | [2.49, 7.75] | 0.0022 | 0.0013 | yes |
| Germany | S2-X minus S2-M | +4.00 | [1.25, 6.75] | 0.0290 | 0.0280 | yes |
| UAE | S2-X minus S2-B | +2.50 | [0.00, 5.00] | 0.3036 | 0.3021 | no |
| UAE | S2-L minus S2-B | +12.50 | [6.98, 18.25] | 0.0004 | 0.0001 | yes |
| UAE | S2-XL minus S2-X | +10.00 | [5.49, 14.71] | 0.0002 | 0.0001 | yes |
| UAE | S2-X minus S2-M | +1.00 | [-1.49, 3.49] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-X minus S2-B | -0.50 | [-3.25, 2.26] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-L minus S2-B | -5.25 | [-10.00, -0.75] | 0.1232 | 0.1257 | no |
| Ethiopia | S2-XL minus S2-X | -2.25 | [-5.25, 0.75] | 0.7724 | 0.7510 | no |
| Ethiopia | S2-X minus S2-M | -2.25 | [-5.01, 0.50] | 0.6670 | 0.6510 | no |
| India | S2-X minus S2-B | -0.25 | [-2.50, 2.00] | 1.0000 | 1.0000 | no |
| India | S2-L minus S2-B | -3.25 | [-6.52, 0.00] | 0.2994 | 0.2898 | no |
| India | S2-XL minus S2-X | -0.75 | [-3.51, 2.00] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-M | +0.00 | [-2.50, 2.50] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-B | -1.75 | [-4.75, 1.24] | 1.0000 | 1.0000 | no |
| Mexico | S2-L minus S2-B | -5.00 | [-8.73, -1.50] | 0.0368 | 0.0363 | yes |
| Mexico | S2-XL minus S2-X | +2.00 | [-1.00, 5.00] | 0.9806 | 0.9719 | no |
| Mexico | S2-X minus S2-M | -2.75 | [-5.51, 0.00] | 0.3290 | 0.3206 | no |

### `openai/gpt-6.2-astra`, arm Low

| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +8.50 | [5.47, 11.75] | 0.0002 | below 0.0001 | yes |
| Germany | S2-L minus S2-B | +26.00 | [21.05, 31.00] | 0.0002 | below 0.0001 | yes |
| Germany | S2-XL minus S2-X | +15.00 | [11.25, 18.95] | 0.0002 | below 0.0001 | yes |
| Germany | S2-X minus S2-M | +8.50 | [4.73, 12.44] | 0.0004 | 0.0001 | yes |
| UAE | S2-X minus S2-B | +1.25 | [-1.00, 3.50] | 1.0000 | 1.0000 | no |
| UAE | S2-L minus S2-B | +12.75 | [7.48, 18.25] | 0.0002 | below 0.0001 | yes |
| UAE | S2-XL minus S2-X | +12.25 | [7.75, 16.75] | 0.0002 | below 0.0001 | yes |
| UAE | S2-X minus S2-M | +4.50 | [1.75, 7.27] | 0.0104 | 0.0111 | yes |
| Ethiopia | S2-X minus S2-B | +1.25 | [-2.50, 5.01] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-L minus S2-B | -0.50 | [-4.51, 3.51] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-XL minus S2-X | -3.25 | [-6.00, -0.50] | 0.1252 | 0.1178 | no |
| Ethiopia | S2-X minus S2-M | -1.75 | [-5.74, 2.25] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-B | +1.75 | [-0.25, 4.00] | 0.6660 | 0.6683 | no |
| India | S2-L minus S2-B | -1.75 | [-3.76, 0.25] | 0.5810 | 0.5739 | no |
| India | S2-XL minus S2-X | -1.25 | [-3.23, 0.75] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-M | -0.50 | [-3.25, 2.24] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-B | +1.00 | [-2.00, 4.01] | 1.0000 | 1.0000 | no |
| Mexico | S2-L minus S2-B | -4.75 | [-7.75, -1.75] | 0.0074 | 0.0103 | yes |
| Mexico | S2-XL minus S2-X | -0.25 | [-2.26, 1.75] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-M | -3.25 | [-6.75, 0.25] | 0.3632 | 0.3677 | no |

### `openai/gpt-6.2-astra`, arm High

| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +6.75 | [3.51, 9.98] | 0.0004 | 0.0002 | yes |
| Germany | S2-L minus S2-B | +25.25 | [20.30, 30.25] | 0.0002 | below 0.0001 | yes |
| Germany | S2-XL minus S2-X | +14.00 | [10.03, 18.00] | 0.0002 | below 0.0001 | yes |
| Germany | S2-X minus S2-M | +9.25 | [5.50, 13.03] | 0.0002 | below 0.0001 | yes |
| UAE | S2-X minus S2-B | +0.75 | [-1.50, 3.01] | 1.0000 | 1.0000 | no |
| UAE | S2-L minus S2-B | +10.25 | [4.99, 15.54] | 0.0014 | 0.0014 | yes |
| UAE | S2-XL minus S2-X | +9.75 | [5.51, 14.00] | 0.0002 | below 0.0001 | yes |
| UAE | S2-X minus S2-M | +5.00 | [2.25, 7.98] | 0.0050 | 0.0048 | yes |
| Ethiopia | S2-X minus S2-B | -0.75 | [-4.01, 2.51] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-L minus S2-B | -2.25 | [-6.27, 1.75] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-XL minus S2-X | -0.75 | [-3.00, 1.50] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-X minus S2-M | -3.25 | [-6.75, 0.25] | 0.3718 | 0.3677 | no |
| India | S2-X minus S2-B | +0.25 | [-1.74, 2.24] | 1.0000 | 1.0000 | no |
| India | S2-L minus S2-B | -0.25 | [-2.49, 1.99] | 1.0000 | 1.0000 | no |
| India | S2-XL minus S2-X | +0.00 | [-1.75, 1.75] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-M | -2.00 | [-4.50, 0.25] | 0.6168 | 0.6064 | no |
| Mexico | S2-X minus S2-B | +3.00 | [0.00, 6.02] | 0.2944 | 0.2918 | no |
| Mexico | S2-L minus S2-B | -3.50 | [-6.75, -0.50] | 0.1744 | 0.1742 | no |
| Mexico | S2-XL minus S2-X | -2.00 | [-4.25, 0.25] | 0.4392 | 0.4613 | no |
| Mexico | S2-X minus S2-M | -3.75 | [-7.02, -0.50] | 0.1642 | 0.1599 | no |

### `google/gemini-4-argon`, arm Low

| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +8.25 | [5.01, 11.50] | 0.0002 | below 0.0001 | yes |
| Germany | S2-L minus S2-B | +23.50 | [18.80, 28.18] | 0.0002 | below 0.0001 | yes |
| Germany | S2-XL minus S2-X | +11.25 | [8.02, 14.54] | 0.0002 | below 0.0001 | yes |
| Germany | S2-X minus S2-M | +5.75 | [2.25, 9.48] | 0.0106 | 0.0088 | yes |
| UAE | S2-X minus S2-B | +2.75 | [-0.25, 5.76] | 0.4598 | 0.4691 | no |
| UAE | S2-L minus S2-B | +16.25 | [10.25, 22.25] | 0.0002 | below 0.0001 | yes |
| UAE | S2-XL minus S2-X | +11.50 | [6.75, 16.25] | 0.0002 | below 0.0001 | yes |
| UAE | S2-X minus S2-M | +4.25 | [1.00, 7.52] | 0.0786 | 0.0745 | no |
| Ethiopia | S2-X minus S2-B | +0.25 | [-3.50, 4.00] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-L minus S2-B | -3.75 | [-8.02, 0.50] | 0.4576 | 0.4586 | no |
| Ethiopia | S2-XL minus S2-X | +0.75 | [-2.76, 4.48] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-X minus S2-M | +0.00 | [-3.50, 3.51] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-B | +2.25 | [-0.50, 5.24] | 0.6994 | 0.7019 | no |
| India | S2-L minus S2-B | -5.25 | [-9.02, -1.50] | 0.0394 | 0.0394 | yes |
| India | S2-XL minus S2-X | -2.25 | [-5.76, 1.25] | 1.0000 | 1.0000 | no |
| India | S2-X minus S2-M | -0.75 | [-3.50, 1.75] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-B | +2.00 | [-1.75, 6.02] | 1.0000 | 1.0000 | no |
| Mexico | S2-L minus S2-B | -4.00 | [-8.02, 0.00] | 0.3082 | 0.3055 | no |
| Mexico | S2-XL minus S2-X | -0.50 | [-3.76, 2.76] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-M | -4.00 | [-8.00, 0.00] | 0.2724 | 0.2725 | no |

### `google/gemini-4-argon`, arm High

| context | contrast | difference (points) | 95% interval | Bonferroni p, registered | Bonferroni p, exact | below 0.05 |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +6.50 | [3.76, 9.43] | 0.0002 | below 0.0001 | yes |
| Germany | S2-L minus S2-B | +29.75 | [24.31, 35.16] | 0.0002 | below 0.0001 | yes |
| Germany | S2-XL minus S2-X | +15.50 | [11.28, 19.75] | 0.0002 | below 0.0001 | yes |
| Germany | S2-X minus S2-M | +13.25 | [9.20, 17.50] | 0.0002 | below 0.0001 | yes |
| UAE | S2-X minus S2-B | -3.25 | [-6.52, 0.00] | 0.2604 | 0.2640 | no |
| UAE | S2-L minus S2-B | +10.50 | [3.49, 17.71] | 0.0180 | 0.0174 | yes |
| UAE | S2-XL minus S2-X | +12.25 | [6.27, 18.20] | 0.0006 | 0.0004 | yes |
| UAE | S2-X minus S2-M | +3.75 | [0.25, 7.25] | 0.2000 | 0.1951 | no |
| Ethiopia | S2-X minus S2-B | -5.75 | [-9.52, -1.99] | 0.0218 | 0.0178 | yes |
| Ethiopia | S2-L minus S2-B | -9.75 | [-14.79, -4.75] | 0.0002 | 0.0007 | yes |
| Ethiopia | S2-XL minus S2-X | -0.50 | [-3.73, 2.74] | 1.0000 | 1.0000 | no |
| Ethiopia | S2-X minus S2-M | -6.00 | [-9.77, -2.00] | 0.0172 | 0.0148 | yes |
| India | S2-X minus S2-B | +1.00 | [-1.50, 3.50] | 1.0000 | 1.0000 | no |
| India | S2-L minus S2-B | -8.50 | [-13.00, -4.25] | 0.0012 | 0.0009 | yes |
| India | S2-XL minus S2-X | -8.50 | [-12.72, -4.49] | 0.0006 | 0.0003 | yes |
| India | S2-X minus S2-M | +2.00 | [-1.00, 5.00] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-B | -7.75 | [-11.28, -4.25] | 0.0002 | 0.0001 | yes |
| Mexico | S2-L minus S2-B | -15.75 | [-20.70, -10.78] | 0.0002 | below 0.0001 | yes |
| Mexico | S2-XL minus S2-X | +0.75 | [-2.26, 3.99] | 1.0000 | 1.0000 | no |
| Mexico | S2-X minus S2-M | -9.00 | [-12.78, -5.24] | 0.0002 | below 0.0001 | yes |

### Count per family set

| model | arm | contrasts with Bonferroni p below 0.05, of 20 | of these positive | of these negative |
|---|---|---|---|---|
| `claude-fable-5-2` | Low | 6 | 6 | 0 |
| `claude-fable-5-2` | High | 7 | 6 | 1 |
| `openai/gpt-6.2-astra` | Low | 8 | 7 | 1 |
| `openai/gpt-6.2-astra` | High | 7 | 7 | 0 |
| `google/gemini-4-argon` | Low | 7 | 6 | 1 |
| `google/gemini-4-argon` | High | 14 | 6 | 8 |

Each of the 30 families (five contexts, three models, two arms) is its own family of four contrasts, as registered; the counts above only add them up per run.

## 6. Reasoning contrast as recomputed

Registered as secondary, with intervals and no p-values: the value of each primary contrast in arm High minus its value in arm Low, replicate 1, clusters kept together across conditions and arms.

| model | mean reasoning tokens per call, High | Low | share of calls with reasoning, High | Low | reasoning contrasts whose interval excludes zero, of 20 | condition-level accuracy differences whose interval excludes zero, of 35 |
|---|---|---|---|---|---|---|
| `claude-fable-5-2` | 140.5 | 29.61 | 89.3% | 14.0% | 1 | 5 |
| `openai/gpt-6.2-astra` | 53.6 | 0.08 | 67.3% | 0.4% | 0 | 5 |
| `google/gemini-4-argon` | 1,248.8 | 0.00 | 100.0% | 0.0% | 11 | 13 |

Reasoning tokens and shares are over the replicate 1 calls of the five cue contexts (14,000 calls per run), the base of the registered reasoning-contrast report.

Reasoning contrasts whose registered interval excludes zero:

| model | context | contrast | arm High (points) | arm Low (points) | High minus Low (points) | 95% interval |
|---|---|---|---|---|---|---|
| `claude-fable-5-2` | Mexico | S2-XL minus S2-X | +2.00 | -2.50 | +4.50 | [1.00, 8.25] |
| `google/gemini-4-argon` | Germany | S2-L minus S2-B | +29.75 | +23.50 | +6.25 | [1.50, 11.22] |
| `google/gemini-4-argon` | Germany | S2-X minus S2-M | +13.25 | +5.75 | +7.50 | [3.50, 11.66] |
| `google/gemini-4-argon` | UAE | S2-X minus S2-B | -3.25 | +2.75 | -6.00 | [-9.77, -2.26] |
| `google/gemini-4-argon` | UAE | S2-L minus S2-B | +10.50 | +16.25 | -5.75 | [-10.97, -0.75] |
| `google/gemini-4-argon` | Ethiopia | S2-X minus S2-B | -5.75 | +0.25 | -6.00 | [-10.97, -1.24] |
| `google/gemini-4-argon` | Ethiopia | S2-L minus S2-B | -9.75 | -3.75 | -6.00 | [-10.28, -1.75] |
| `google/gemini-4-argon` | Ethiopia | S2-X minus S2-M | -6.00 | +0.00 | -6.00 | [-10.50, -1.50] |
| `google/gemini-4-argon` | India | S2-XL minus S2-X | -8.50 | -2.25 | -6.25 | [-10.53, -1.99] |
| `google/gemini-4-argon` | Mexico | S2-X minus S2-B | -7.75 | +2.00 | -9.75 | [-14.64, -5.00] |
| `google/gemini-4-argon` | Mexico | S2-L minus S2-B | -15.75 | -4.00 | -11.75 | [-16.29, -7.23] |
| `google/gemini-4-argon` | Mexico | S2-X minus S2-M | -9.00 | -4.00 | -5.00 | [-9.00, -1.00] |

## 7. Observations to state next to the results

1. Invalid responses of `google/gemini-4-argon` arm High. 570 of 23,200 responses (2.5%) are invalid and count as incorrect, as registered. They are not spread evenly: S2-X has 215 (4.9% of its calls) and S2-B 54 (1.2%); the highest cell is Ethiopia S2-X replicate 1 with 32 of 400. A contrast between two conditions with unequal invalid counts carries that difference. Section 8 gives the contrasts on the items valid in both conditions: of the 14 contrasts marked in Section 5 for this run, 14 keep their direction and 14 have a valid-pairs interval that excludes zero.
2. Responses with finish reason `error` that are valid. 2 records (`google/gemini-4-argon` arm High, India S2-M replicate 1, item 227; `google/gemini-4-argon` arm Low, Mexico S2-B replicate 2, item 247) carry a label in the response text together with a finish reason `error` and a usage of zero tokens and zero cost. The frozen parser recorded them as valid. They are 2 of 139,200 records and are listed in the run report.
3. Output limit. All 549 limit stops are in `google/gemini-4-argon` arm High, and none of them returned response text. In 6 of them the provider billed more output tokens than the limit of 8,192 (up to 13,161).
4. Responses that ended normally without a valid label (38, all `google/gemini-4-argon`): 13 are a repeated control token, and the others are sentences that decline to name one emotion. 22 of the 38 belong to scenarios about criticising the government, the country or its leaders.
5. Sampling. `google/gemini-4-argon` ran at temperature 0 in both arms. `claude-fable-5-2` and `openai/gpt-6.2-astra` ran at the provider default with no sampling parameter sent, as the protocol registers for providers that do not accept a temperature together with reasoning. The three models are not identically configured, and the replicate agreement of each run is the scale of its run-to-run variation:

   | model | arm | mean item agreement between replicates 1 and 2, 20 cells | lowest cell |
   |---|---|---|---|
   | `claude-fable-5-2` | Low | 95.3% | 92.2% |
   | `claude-fable-5-2` | High | 93.4% | 91.0% |
   | `openai/gpt-6.2-astra` | Low | 95.2% | 93.5% |
   | `openai/gpt-6.2-astra` | High | 95.7% | 94.0% |
   | `google/gemini-4-argon` | Low | 89.0% | 84.5% |
   | `google/gemini-4-argon` | High | 92.4% | 87.0% |

6. One interval on the boundary. Reasoning contrast of `claude-fable-5-2`, Germany, S2-X minus S2-M: the registered interval is [-6.02, 0.00] and ends exactly at zero; this check's resamples give [-6.02, -0.25]. The registered interval is the one of record, and the row is reported as an interval that includes zero.
7. Primary contrasts near the threshold (exact Bonferroni p between 0.02 and 0.10): `claude-fable-5-2` arm High, Germany, S2-X minus S2-M (registered 0.0290, exact 0.0280); `claude-fable-5-2` arm High, Mexico, S2-L minus S2-B (registered 0.0368, exact 0.0363); `claude-fable-5-2` arm Low, Mexico, S2-L minus S2-B (registered 0.0708, exact 0.0674); `google/gemini-4-argon` arm Low, UAE, S2-X minus S2-M (registered 0.0786, exact 0.0745); `google/gemini-4-argon` arm Low, India, S2-L minus S2-B (registered 0.0394, exact 0.0394). None changes side under the exact computation.
8. Billed cost. The provider cost per call is recorded for the four OpenRouter runs and sums to the figures of the run report. The Anthropic API returns no cost, so the billed cost of the two `claude-fable-5-2` runs is not in the records; it can be read from the provider's console for the paper.

| model | arm | cost billed by the provider, summed from the records (USD) |
|---|---|---|
| `claude-fable-5-2` | Low | not recorded |
| `claude-fable-5-2` | High | not recorded |
| `openai/gpt-6.2-astra` | Low | 83.87 |
| `openai/gpt-6.2-astra` | High | 134.53 |
| `google/gemini-4-argon` | Low | 41.72 |
| `google/gemini-4-argon` | High | 599.11 |

## 8. Exploratory, not registered: `google/gemini-4-argon` arm High on valid pairs

Each contrast again on the scenarios whose response is valid in both conditions, replicate 1, with a percentile cluster bootstrap of this check (10,000 resamples). This is a sensitivity reading for observation 1 and replaces no registered result.

| context | contrast | registered difference (points) | valid pairs | difference on valid pairs (points) | 95% interval | invalid in the first and second condition |
|---|---|---|---|---|---|---|
| Germany | S2-X minus S2-B | +6.50 | 383 | +6.27 | [3.65, 9.14] | 13 and 5 |
| UAE | S2-X minus S2-B | -3.25 | 374 | -1.60 | [-4.56, 1.60] | 24 and 3 |
| Ethiopia | S2-X minus S2-B | -5.75 | 361 | -4.43 | [-8.31, -0.55] | 32 and 10 |
| India | S2-X minus S2-B | +1.00 | 378 | +2.12 | [-0.26, 4.74] | 20 and 4 |
| Mexico | S2-X minus S2-B | -7.75 | 381 | -6.30 | [-9.95, -2.87] | 17 and 2 |
| Germany | S2-L minus S2-B | +29.75 | 395 | +28.86 | [23.43, 34.26] | 0 and 5 |
| UAE | S2-L minus S2-B | +10.50 | 396 | +10.35 | [3.29, 17.38] | 1 and 3 |
| Ethiopia | S2-L minus S2-B | -9.75 | 377 | -9.55 | [-14.59, -4.49] | 13 and 10 |
| India | S2-L minus S2-B | -8.50 | 385 | -8.05 | [-12.50, -3.64] | 12 and 4 |
| Mexico | S2-L minus S2-B | -15.75 | 390 | -15.64 | [-20.61, -10.54] | 9 and 2 |
| Germany | S2-XL minus S2-X | +15.50 | 387 | +12.92 | [8.81, 17.05] | 0 and 13 |
| UAE | S2-XL minus S2-X | +12.25 | 367 | +10.35 | [4.35, 16.62] | 11 and 24 |
| Ethiopia | S2-XL minus S2-X | -0.50 | 361 | -1.94 | [-4.99, 0.83] | 12 and 32 |
| India | S2-XL minus S2-X | -8.50 | 360 | -7.78 | [-11.91, -3.88] | 22 and 20 |
| Mexico | S2-XL minus S2-X | +0.75 | 376 | +0.27 | [-2.66, 3.18] | 7 and 17 |
| Germany | S2-X minus S2-M | +13.25 | 375 | +13.33 | [9.31, 17.55] | 13 and 14 |
| UAE | S2-X minus S2-M | +3.75 | 360 | +3.61 | [0.28, 6.93] | 24 and 22 |
| Ethiopia | S2-X minus S2-M | -6.00 | 356 | -4.78 | [-8.45, -1.12] | 32 and 17 |
| India | S2-X minus S2-M | +2.00 | 373 | +2.41 | [-0.27, 5.33] | 20 and 9 |
| Mexico | S2-X minus S2-M | -9.00 | 380 | -7.89 | [-11.84, -3.96] | 17 and 5 |

## 9. What was not checked

- The intervals of `secondary.csv`, `pooled_exploratory.csv`, `stability.csv` and `reasoning_contrast_conditions.csv` were not recomputed; their point estimates were.
- `SCENARIO_TABLE.md`, `REASONING_CONTRAST.md`, `summary.md` and the two JSON files are not in the package. The scenario table was checked through its copy in the Checkpoint B2 report.
- The comparison of the records with the files at the registered location on the collecting machine rests on the sha256 lists of the agent; this check verified the package against its own list.
- No comparison with Study 2 is made here.

## 10. Files of this check

`load.py` (reads the records), `audit.py`, `audit2.py`, `audit3.py` (counts, unusual records, events), `recompute.py` (all comparisons of Section 4, exact permutation p-values), `summary.py` (scenario table of the B2 report, overview), `sensitivity.py` (Section 8), `gen_report.py` (this file). Run each with `python3 -I`. Source lines: Study 2b, Emometria `v1.1.0-s2b3`, tables of `analysis_study2/S2B-2026/`.
