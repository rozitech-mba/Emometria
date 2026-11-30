# Study 2 sensitivity analysis (before the run)

What the design can and cannot resolve, from Study 1 used as assumptions only (protocol 1.1 Section 4.5). Values in percentage points of accuracy.

## Assumptions

1. Two-sided test of a paired accuracy difference at the family-adjusted alpha 0.05 / 4 = 0.0125, power 80%; normal approximation, MDE = (z(1 - alpha/2) + z(0.80)) x SE = 3.339 x SE (at alpha 0.05 the multiplier is 2.802).
2. For a difference near zero the SE of a paired difference is sqrt(d / n), d = discordance (share of items whose correctness differs between the two conditions).
3. 400 rows per cell (one model, one context, one contrast). Pooled case: five cue contexts, 2,000 rows per model, SE inflated by the Study 1 design effect for pooled contexts (1.018, median ratio of cluster-bootstrap SE to sqrt(d / n); per cell the ratio is 0.997).
4. Study 1 conditions are analogues, not the Study 2 conditions: discordance in Study 2 may be higher or lower. s2x - s2m (matched against mismatched content) has no Study 1 analogue; the scenario rows apply to it. The pooled case is exploratory in the analysis plan; it is shown for scale only.

## Scenarios

| discordance d | SE per cell | MDE per cell, family alpha | MDE per cell, alpha 0.05 | SE pooled | MDE pooled, family alpha |
|---|---|---|---|---|---|
| 0.10 | 1.6 | 5.3 | 4.4 | 0.7 | 2.4 |
| 0.20 | 2.2 | 7.5 | 6.3 | 1.0 | 3.4 |
| 0.30 | 2.7 | 9.1 | 7.7 | 1.2 | 4.2 |

## Study 1 analogues (cluster bootstrap, 10,000 resamples, seed 42)

| Study 1 contrast | Study 2 analogue | discordance, median (range) | bootstrap SE per cell, median (range) | MDE per cell, family alpha | MDE pooled, family alpha |
|---|---|---|---|---|---|
| C3 - C2 | s2xl - s2b (content and cues over the matched base) | 0.200 (0.092 to 0.372) | 2.2 (1.5 to 3.1) | 7.3 | 3.8 |
| C2 - C1 | s2b - s2a (country identification over the anchor) | 0.101 (0.070 to 0.240) | 1.6 (1.3 to 2.4) | 5.3 | 3.4 |
| C4 - C3 | a small change at full length, such as s2xl - s2x | 0.029 (0.007 to 0.055) | 0.9 (0.4 to 1.2) | 2.9 | 1.3 |

## Reading

Per cell, with discordance between 0.10 and 0.30, the design detects paired differences of about 5.3 to 9.1 points with 80 percent power at the family-adjusted alpha. Smaller differences can occur and remain unresolved; an interval that spans zero is then reported as such and is not evidence of no effect.

Per-model, per-context inputs: `analysis_study2/sensitivity_study1_inputs.csv`.
