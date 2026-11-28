# Study 2 summary: SYNTHETIC-VALIDATION

Resampling actually used for these tables: cluster bootstrap with 10000 resamples and cluster-swap permutation with 19999 assignments, seed 42 (the registered counts). Differences in percentage points. Primary family: confirmatory models, five cue contexts, s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m; accuracy; replicate 1; two-sided; Bonferroni over 4. Every other row is secondary and carries no p-value. A non-significant contrast is not evidence of no effect.

## synthetic/model (confirmatory, run synthetic)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +10.00 | +7.25 to +13.00 | +6.50 to +14.00 | 0.0001 | 0.0002 | 400 | +10.00 |
| german | s2l - s2b | +5.00 | +3.00 to +7.25 | +2.50 to +8.00 | 0.0001 | 0.0002 | 400 | +5.00 |
| german | s2xl - s2x | +5.00 | +3.00 to +7.25 | +2.50 to +8.00 | 0.0001 | 0.0002 | 400 | +5.00 |
| german | s2x - s2m | +7.50 | +5.00 to +10.25 | +4.50 to +10.88 | 0.0001 | 0.0002 | 400 | +7.50 |
| spanish | s2x - s2b | +10.00 | +7.25 to +13.00 | +6.50 to +14.00 | 0.0001 | 0.0002 | 400 | +10.00 |
| spanish | s2l - s2b | +5.00 | +3.00 to +7.25 | +2.50 to +8.00 | 0.0001 | 0.0002 | 400 | +5.00 |
| spanish | s2xl - s2x | +15.00 | +11.75 to +18.50 | +10.75 to +19.63 | 0.0001 | 0.0002 | 400 | +15.00 |
| spanish | s2x - s2m | +7.50 | +5.00 to +10.25 | +4.50 to +10.88 | 0.0001 | 0.0002 | 400 | +7.50 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| german | anchor | s2x - s2a | +15.00 | +11.50 to +18.75 | 400 |
| german | anchor | s2b - s2a | +5.00 | +3.00 to +7.25 | 400 |
| german | mismatched content | s2m - s2b | +2.50 | +1.00 to +4.00 | 400 |
| german | wrapper rebuild | s2h - s2xl | -2.50 | -4.00 to -1.00 | 400 |
| spanish | anchor | s2x - s2a | +15.00 | +11.50 to +18.75 | 400 |
| spanish | anchor | s2b - s2a | +5.00 | +3.00 to +7.25 | 400 |
| spanish | mismatched content | s2m - s2b | +2.50 | +1.00 to +4.00 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | -12.50 | -15.75 to -9.50 | 400 |
