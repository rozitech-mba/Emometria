# Exploratory, not registered: contrasts on pairs with two valid replies (S2-2026)

**Exploratory, not registered.** Requested by the PI at Checkpoint 3 after the registered analysis was complete. The registered analysis counts an invalid reply as incorrect (protocol 1.2 Section 4.1); here each contrast is recomputed on the items whose replies are valid in both conditions. Replicate 1; accuracy difference in percentage points; 95 percent cluster-bootstrap interval (10,000 resamples, seed 42, clusters by the trimmed question); no p-value. The registered results stand. Full table: `exploratory_valid_pairs.csv`.

Primary family (confirmatory models): largest change of a point estimate 1.10 points (claude-sonnet-4-6, amharic, s2x - s2m).

Rows whose point estimate changes by 1 point or more:

| model | role | context | contrast | registered (400 pairs) | valid pairs | n valid pairs | 95% CI | change |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | generalisation | arabic | s2m - s2b | -7.75 | +1.26 | 318 | -1.89 to +4.40 | +9.01 |
| claude-sonnet-5-5 | generalisation | arabic | s2x - s2m | +6.75 | -2.19 | 320 | -5.33 to +0.94 | -8.94 |
| claude-sonnet-5-5 | generalisation | hindi | s2m - s2b | -4.25 | +2.24 | 313 | -0.96 to +5.43 | +6.49 |
| claude-sonnet-5-5 | generalisation | hindi | s2x - s2m | +6.50 | +0.96 | 313 | -1.91 to +3.80 | -5.54 |
| claude-sonnet-5-5 | generalisation | german | s2x - s2m | +16.75 | +12.33 | 373 | +7.53 to +17.20 | -4.42 |
| claude-sonnet-5-5 | generalisation | german | s2m - s2b | -6.75 | -2.41 | 373 | -6.70 to +1.88 | +4.34 |
| claude-sonnet-5-5 | generalisation | spanish | s2m - s2b | +3.00 | +7.01 | 371 | +2.96 to +11.32 | +4.01 |
| claude-sonnet-5-5 | generalisation | spanish | s2x - s2m | -5.00 | -8.89 | 371 | -13.48 to -4.57 | -3.89 |
| claude-sonnet-4-6 | confirmatory | amharic | s2m - s2b | +0.75 | +2.07 | 387 | -1.29 to +5.43 | +1.32 |
| claude-sonnet-4-6 | confirmatory | amharic | s2x - s2m | -2.25 | -3.35 | 388 | -7.49 to +0.78 | -1.10 |

172 rows in total (40 primary family, 132 secondary).
