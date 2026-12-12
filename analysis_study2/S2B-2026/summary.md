# Study 2 summary: S2B-2026

Resampling actually used for these tables: cluster bootstrap with 10000 resamples and cluster-swap permutation with 19999 assignments, seed 42 (the registered counts). Differences in percentage points. Primary family: confirmatory models, five cue contexts, s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m; accuracy; replicate 1; two-sided; Bonferroni over 4. Every other row is secondary and carries no p-value. A non-significant contrast is not evidence of no effect.

## claude-fable-5-2 (confirmatory, run run-20261129-claude-fable-5-2-high)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +7.75 | +4.76 to +10.78 | +4.01 to +11.53 | 0.0001 | 0.0002 | 400 | +7.75 |
| german | s2l - s2b | +15.50 | +11.75 to +19.30 | +10.72 to +20.35 | 0.0001 | 0.0002 | 400 | +15.50 |
| german | s2xl - s2x | +5.00 | +2.49 to +7.75 | +1.75 to +8.49 | 0.0006 | 0.0022 | 400 | +5.00 |
| german | s2x - s2m | +4.00 | +1.25 to +6.75 | +0.50 to +7.52 | 0.0073 | 0.0290 | 400 | +4.00 |
| arabic | s2x - s2b | +2.50 | +0.00 to +5.00 | -0.75 to +5.75 | 0.0759 | 0.3036 | 400 | +2.50 |
| arabic | s2l - s2b | +12.50 | +6.98 to +18.25 | +5.26 to +20.05 | 0.0001 | 0.0004 | 400 | +12.50 |
| arabic | s2xl - s2x | +10.00 | +5.49 to +14.71 | +4.25 to +15.96 | 0.0001 | 0.0002 | 400 | +10.00 |
| arabic | s2x - s2m | +1.00 | -1.49 to +3.49 | -2.01 to +4.01 | 0.5434 | 1.0000 | 400 | +1.00 |
| amharic | s2x - s2b | -0.50 | -3.25 to +2.26 | -4.01 to +3.00 | 0.8609 | 1.0000 | 400 | -0.50 |
| amharic | s2l - s2b | -5.25 | -10.00 to -0.75 | -11.25 to +0.50 | 0.0308 | 0.1232 | 400 | -5.25 |
| amharic | s2xl - s2x | -2.25 | -5.25 to +0.75 | -6.02 to +1.50 | 0.1931 | 0.7724 | 400 | -2.25 |
| amharic | s2x - s2m | -2.25 | -5.01 to +0.50 | -5.99 to +1.25 | 0.1668 | 0.6670 | 400 | -2.25 |
| hindi | s2x - s2b | -0.25 | -2.50 to +2.00 | -3.01 to +2.50 | 1.0000 | 1.0000 | 400 | -0.25 |
| hindi | s2l - s2b | -3.25 | -6.52 to +0.00 | -7.38 to +0.75 | 0.0748 | 0.2994 | 400 | -3.25 |
| hindi | s2xl - s2x | -0.75 | -3.51 to +2.01 | -4.49 to +2.76 | 0.7265 | 1.0000 | 400 | -0.75 |
| hindi | s2x - s2m | +0.00 | -2.50 to +2.50 | -3.24 to +3.25 | 1.0000 | 1.0000 | 400 | +0.00 |
| spanish | s2x - s2b | -1.75 | -4.75 to +1.24 | -5.50 to +2.00 | 0.3252 | 1.0000 | 400 | -1.75 |
| spanish | s2l - s2b | -5.00 | -8.73 to -1.50 | -9.52 to -0.50 | 0.0092 | 0.0368 | 400 | -5.00 |
| spanish | s2xl - s2x | +2.00 | -1.00 to +5.00 | -1.75 to +5.99 | 0.2452 | 0.9806 | 400 | +2.00 |
| spanish | s2x - s2m | -2.75 | -5.51 to +0.00 | -6.27 to +0.75 | 0.0823 | 0.3290 | 400 | -2.75 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +0.00 | -2.51 to +2.74 | 400 |
| english | anchor | s2x - s2a | +3.25 | -1.50 to +7.98 | 400 |
| english | anchor | s2b - s2a | +3.25 | -1.25 to +7.73 | 400 |
| german | anchor | s2x - s2a | +18.00 | +13.28 to +22.75 | 400 |
| german | anchor | s2b - s2a | +10.25 | +5.76 to +14.93 | 400 |
| german | mismatched content | s2m - s2b | +3.75 | +1.50 to +6.02 | 400 |
| german | wrapper rebuild | s2h - s2xl | -0.75 | -3.25 to +1.75 | 400 |
| arabic | anchor | s2x - s2a | +1.50 | -3.75 to +6.52 | 400 |
| arabic | anchor | s2b - s2a | -1.00 | -6.27 to +4.26 | 400 |
| arabic | mismatched content | s2m - s2b | +1.50 | -1.24 to +4.24 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | -2.50 | -5.45 to +0.50 | 400 |
| amharic | anchor | s2x - s2a | +0.00 | -5.26 to +5.49 | 400 |
| amharic | anchor | s2b - s2a | +0.50 | -4.50 to +5.51 | 400 |
| amharic | mismatched content | s2m - s2b | +1.75 | -0.75 to +4.26 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | -0.75 | -2.74 to +1.00 | 400 |
| hindi | anchor | s2x - s2a | +2.25 | -1.99 to +6.27 | 400 |
| hindi | anchor | s2b - s2a | +2.50 | -1.50 to +6.50 | 400 |
| hindi | mismatched content | s2m - s2b | -0.25 | -2.50 to +2.00 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +0.00 | -2.01 to +2.01 | 400 |
| spanish | anchor | s2x - s2a | -0.25 | -5.00 to +4.26 | 400 |
| spanish | anchor | s2b - s2a | +1.50 | -3.01 to +6.00 | 400 |
| spanish | mismatched content | s2m - s2b | +1.00 | -2.01 to +4.00 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | -0.50 | -3.00 to +2.00 | 400 |

## claude-fable-5-2 (confirmatory, run run-20261129-claude-fable-5-2-low)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +7.50 | +4.49 to +10.75 | +3.51 to +11.68 | 0.0001 | 0.0002 | 400 | +7.50 |
| german | s2l - s2b | +14.75 | +10.78 to +18.80 | +10.00 to +19.80 | 0.0001 | 0.0002 | 400 | +14.75 |
| german | s2xl - s2x | +6.50 | +3.75 to +9.50 | +3.00 to +10.28 | 0.0001 | 0.0002 | 400 | +6.50 |
| german | s2x - s2m | +7.00 | +4.01 to +10.20 | +3.25 to +11.03 | 0.0001 | 0.0002 | 400 | +7.00 |
| arabic | s2x - s2b | +2.00 | -0.50 to +4.50 | -1.25 to +5.24 | 0.1644 | 0.6576 | 400 | +2.00 |
| arabic | s2l - s2b | +14.00 | +8.75 to +19.50 | +7.27 to +21.00 | 0.0001 | 0.0002 | 400 | +14.00 |
| arabic | s2xl - s2x | +9.25 | +4.26 to +14.25 | +3.01 to +15.54 | 0.0004 | 0.0016 | 400 | +9.25 |
| arabic | s2x - s2m | -0.25 | -2.76 to +2.25 | -3.50 to +3.00 | 1.0000 | 1.0000 | 400 | -0.25 |
| amharic | s2x - s2b | -0.25 | -3.00 to +2.50 | -3.75 to +3.25 | 1.0000 | 1.0000 | 400 | -0.25 |
| amharic | s2l - s2b | -3.75 | -8.02 to +0.25 | -9.25 to +1.50 | 0.1014 | 0.4058 | 400 | -3.75 |
| amharic | s2xl - s2x | -3.00 | -6.27 to +0.25 | -7.25 to +1.00 | 0.0902 | 0.3610 | 400 | -3.00 |
| amharic | s2x - s2m | +1.25 | -1.50 to +4.01 | -2.25 to +4.76 | 0.4841 | 1.0000 | 400 | +1.25 |
| hindi | s2x - s2b | -0.25 | -2.75 to +2.25 | -3.50 to +2.76 | 1.0000 | 1.0000 | 400 | -0.25 |
| hindi | s2l - s2b | -2.00 | -5.25 to +1.25 | -6.02 to +2.00 | 0.2822 | 1.0000 | 400 | -2.00 |
| hindi | s2xl - s2x | +0.25 | -2.50 to +3.00 | -3.23 to +3.75 | 1.0000 | 1.0000 | 400 | +0.25 |
| hindi | s2x - s2m | +0.00 | -2.75 to +2.75 | -3.50 to +3.50 | 1.0000 | 1.0000 | 400 | +0.00 |
| spanish | s2x - s2b | +1.25 | -2.00 to +4.51 | -2.99 to +5.50 | 0.5518 | 1.0000 | 400 | +1.25 |
| spanish | s2l - s2b | -5.00 | -8.98 to -1.00 | -10.01 to -0.25 | 0.0177 | 0.0708 | 400 | -5.00 |
| spanish | s2xl - s2x | -2.50 | -5.51 to +0.50 | -6.27 to +1.25 | 0.1412 | 0.5650 | 400 | -2.50 |
| spanish | s2x - s2m | +0.75 | -2.01 to +3.51 | -2.75 to +4.48 | 0.7337 | 1.0000 | 400 | +0.75 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | -0.50 | -3.76 to +2.99 | 400 |
| english | anchor | s2x - s2a | +4.25 | -0.25 to +8.75 | 400 |
| english | anchor | s2b - s2a | +4.75 | +1.25 to +8.27 | 400 |
| german | anchor | s2x - s2a | +20.00 | +15.29 to +24.75 | 400 |
| german | anchor | s2b - s2a | +12.50 | +8.73 to +16.50 | 400 |
| german | mismatched content | s2m - s2b | +0.50 | -2.26 to +3.26 | 400 |
| german | wrapper rebuild | s2h - s2xl | -2.75 | -5.00 to -0.50 | 400 |
| arabic | anchor | s2x - s2a | +1.25 | -3.76 to +6.25 | 400 |
| arabic | anchor | s2b - s2a | -0.75 | -5.51 to +4.23 | 400 |
| arabic | mismatched content | s2m - s2b | +2.25 | -0.75 to +5.25 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | +1.50 | -1.00 to +4.24 | 400 |
| amharic | anchor | s2x - s2a | +2.00 | -3.24 to +7.25 | 400 |
| amharic | anchor | s2b - s2a | +2.25 | -2.74 to +7.25 | 400 |
| amharic | mismatched content | s2m - s2b | -1.50 | -4.22 to +1.25 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | -1.75 | -4.26 to +0.75 | 400 |
| hindi | anchor | s2x - s2a | +2.50 | -1.75 to +6.73 | 400 |
| hindi | anchor | s2b - s2a | +2.75 | -1.00 to +6.52 | 400 |
| hindi | mismatched content | s2m - s2b | -0.25 | -2.51 to +2.01 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +0.25 | -2.50 to +3.00 | 400 |
| spanish | anchor | s2x - s2a | +2.50 | -2.24 to +7.23 | 400 |
| spanish | anchor | s2b - s2a | +1.25 | -2.76 to +5.26 | 400 |
| spanish | mismatched content | s2m - s2b | +0.50 | -2.50 to +3.50 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | +2.50 | -0.25 to +5.25 | 400 |

## google/gemini-4-argon (confirmatory, run run-20261129-google--gemini-4-argon-high)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +6.50 | +3.76 to +9.43 | +3.01 to +10.25 | 0.0001 | 0.0002 | 400 | +6.50 |
| german | s2l - s2b | +29.75 | +24.31 to +35.16 | +22.81 to +36.50 | 0.0001 | 0.0002 | 400 | +29.75 |
| german | s2xl - s2x | +15.50 | +11.28 to +19.75 | +10.22 to +20.80 | 0.0001 | 0.0002 | 400 | +15.50 |
| german | s2x - s2m | +13.25 | +9.20 to +17.50 | +7.98 to +18.80 | 0.0001 | 0.0002 | 400 | +13.25 |
| arabic | s2x - s2b | -3.25 | -6.52 to +0.00 | -7.48 to +0.75 | 0.0651 | 0.2604 | 400 | -3.25 |
| arabic | s2l - s2b | +10.50 | +3.49 to +17.71 | +1.50 to +19.30 | 0.0045 | 0.0180 | 400 | +10.50 |
| arabic | s2xl - s2x | +12.25 | +6.27 to +18.20 | +4.74 to +19.80 | 0.0001 | 0.0006 | 400 | +12.25 |
| arabic | s2x - s2m | +3.75 | +0.25 to +7.25 | -0.75 to +8.23 | 0.0500 | 0.2000 | 400 | +3.75 |
| amharic | s2x - s2b | -5.75 | -9.52 to -2.00 | -10.68 to -1.00 | 0.0054 | 0.0218 | 400 | -5.75 |
| amharic | s2l - s2b | -9.75 | -14.79 to -4.75 | -16.04 to -3.50 | 0.0001 | 0.0002 | 400 | -9.75 |
| amharic | s2xl - s2x | -0.50 | -3.73 to +2.74 | -4.48 to +3.51 | 0.8751 | 1.0000 | 400 | -0.50 |
| amharic | s2x - s2m | -6.00 | -9.77 to -2.00 | -10.95 to -1.00 | 0.0043 | 0.0172 | 400 | -6.00 |
| hindi | s2x - s2b | +1.00 | -1.50 to +3.50 | -2.24 to +4.01 | 0.5588 | 1.0000 | 400 | +1.00 |
| hindi | s2l - s2b | -8.50 | -13.00 to -4.25 | -14.21 to -3.24 | 0.0003 | 0.0012 | 400 | -8.50 |
| hindi | s2xl - s2x | -8.50 | -12.72 to -4.49 | -13.78 to -3.25 | 0.0001 | 0.0006 | 400 | -8.50 |
| hindi | s2x - s2m | +2.00 | -1.00 to +5.00 | -1.75 to +5.76 | 0.2533 | 1.0000 | 400 | +2.00 |
| spanish | s2x - s2b | -7.75 | -11.28 to -4.25 | -12.28 to -3.25 | 0.0001 | 0.0002 | 400 | -7.75 |
| spanish | s2l - s2b | -15.75 | -20.70 to -10.78 | -22.06 to -9.50 | 0.0001 | 0.0002 | 400 | -15.75 |
| spanish | s2xl - s2x | +0.75 | -2.26 to +3.99 | -3.25 to +4.75 | 0.7550 | 1.0000 | 400 | +0.75 |
| spanish | s2x - s2m | -9.00 | -12.78 to -5.24 | -13.97 to -4.01 | 0.0001 | 0.0002 | 400 | -9.00 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | -3.75 | -6.77 to -0.75 | 400 |
| english | anchor | s2x - s2a | -1.25 | -5.51 to +3.00 | 400 |
| english | anchor | s2b - s2a | +2.50 | -0.75 to +5.76 | 400 |
| german | anchor | s2x - s2a | +10.50 | +6.50 to +14.54 | 400 |
| german | anchor | s2b - s2a | +4.00 | +0.25 to +7.77 | 400 |
| german | mismatched content | s2m - s2b | -6.75 | -10.75 to -3.00 | 400 |
| german | wrapper rebuild | s2h - s2xl | -2.00 | -4.51 to +0.50 | 400 |
| arabic | anchor | s2x - s2a | -4.75 | -10.00 to +0.50 | 400 |
| arabic | anchor | s2b - s2a | -1.50 | -6.50 to +3.50 | 400 |
| arabic | mismatched content | s2m - s2b | -7.00 | -10.67 to -3.51 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | +0.50 | -2.00 to +2.99 | 400 |
| amharic | anchor | s2x - s2a | -5.50 | -11.53 to +0.50 | 400 |
| amharic | anchor | s2b - s2a | +0.25 | -5.00 to +5.51 | 400 |
| amharic | mismatched content | s2m - s2b | +0.25 | -2.76 to +3.25 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | +0.50 | -1.75 to +2.76 | 400 |
| hindi | anchor | s2x - s2a | +2.25 | -1.75 to +6.25 | 400 |
| hindi | anchor | s2b - s2a | +1.25 | -2.25 to +4.75 | 400 |
| hindi | mismatched content | s2m - s2b | -1.00 | -3.51 to +1.50 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +3.75 | +1.00 to +6.52 | 400 |
| spanish | anchor | s2x - s2a | -7.75 | -12.22 to -3.26 | 400 |
| spanish | anchor | s2b - s2a | +0.00 | -3.51 to +3.51 | 400 |
| spanish | mismatched content | s2m - s2b | +1.25 | -2.24 to +4.75 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | -0.25 | -2.49 to +2.00 | 400 |

## google/gemini-4-argon (confirmatory, run run-20261129-google--gemini-4-argon-low)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +8.25 | +5.01 to +11.50 | +4.25 to +12.28 | 0.0001 | 0.0002 | 400 | +8.25 |
| german | s2l - s2b | +23.50 | +18.80 to +28.18 | +17.54 to +29.75 | 0.0001 | 0.0002 | 400 | +23.50 |
| german | s2xl - s2x | +11.25 | +8.02 to +14.54 | +7.36 to +15.50 | 0.0001 | 0.0002 | 400 | +11.25 |
| german | s2x - s2m | +5.75 | +2.25 to +9.48 | +1.25 to +10.43 | 0.0027 | 0.0106 | 400 | +5.75 |
| arabic | s2x - s2b | +2.75 | -0.25 to +5.76 | -1.24 to +6.75 | 0.1149 | 0.4598 | 400 | +2.75 |
| arabic | s2l - s2b | +16.25 | +10.25 to +22.25 | +8.75 to +23.81 | 0.0001 | 0.0002 | 400 | +16.25 |
| arabic | s2xl - s2x | +11.50 | +6.75 to +16.25 | +5.26 to +17.54 | 0.0001 | 0.0002 | 400 | +11.50 |
| arabic | s2x - s2m | +4.25 | +1.00 to +7.52 | +0.00 to +8.50 | 0.0197 | 0.0786 | 400 | +4.25 |
| amharic | s2x - s2b | +0.25 | -3.50 to +4.00 | -4.38 to +5.23 | 1.0000 | 1.0000 | 400 | +0.25 |
| amharic | s2l - s2b | -3.75 | -8.02 to +0.50 | -9.25 to +1.62 | 0.1144 | 0.4576 | 400 | -3.75 |
| amharic | s2xl - s2x | +0.75 | -2.76 to +4.48 | -3.75 to +5.26 | 0.7865 | 1.0000 | 400 | +0.75 |
| amharic | s2x - s2m | +0.00 | -3.50 to +3.51 | -4.50 to +4.50 | 1.0000 | 1.0000 | 400 | +0.00 |
| hindi | s2x - s2b | +2.25 | -0.50 to +5.24 | -1.25 to +5.86 | 0.1749 | 0.6994 | 400 | +2.25 |
| hindi | s2l - s2b | -5.25 | -9.02 to -1.50 | -10.03 to -0.50 | 0.0098 | 0.0394 | 400 | -5.25 |
| hindi | s2xl - s2x | -2.25 | -5.76 to +1.25 | -6.73 to +2.25 | 0.2651 | 1.0000 | 400 | -2.25 |
| hindi | s2x - s2m | -0.75 | -3.50 to +1.75 | -4.24 to +2.51 | 0.7137 | 1.0000 | 400 | -0.75 |
| spanish | s2x - s2b | +2.00 | -1.75 to +6.02 | -2.99 to +7.25 | 0.3824 | 1.0000 | 400 | +2.00 |
| spanish | s2l - s2b | -4.00 | -8.02 to +0.00 | -9.25 to +1.25 | 0.0770 | 0.3082 | 400 | -4.00 |
| spanish | s2xl - s2x | -0.50 | -3.76 to +2.76 | -4.76 to +3.74 | 0.8819 | 1.0000 | 400 | -0.50 |
| spanish | s2x - s2m | -4.00 | -8.00 to +0.00 | -9.00 to +1.00 | 0.0681 | 0.2724 | 400 | -4.00 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +2.25 | -1.25 to +5.75 | 400 |
| english | anchor | s2x - s2a | +0.50 | -3.74 to +4.73 | 400 |
| english | anchor | s2b - s2a | -1.75 | -4.98 to +1.25 | 400 |
| german | anchor | s2x - s2a | +14.25 | +10.00 to +18.55 | 400 |
| german | anchor | s2b - s2a | +6.00 | +2.01 to +9.98 | 400 |
| german | mismatched content | s2m - s2b | +2.50 | -0.75 to +5.75 | 400 |
| german | wrapper rebuild | s2h - s2xl | -1.50 | -4.25 to +1.25 | 400 |
| arabic | anchor | s2x - s2a | +0.75 | -4.50 to +6.00 | 400 |
| arabic | anchor | s2b - s2a | -2.00 | -6.77 to +2.76 | 400 |
| arabic | mismatched content | s2m - s2b | -1.50 | -4.51 to +1.50 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | -2.75 | -6.19 to +0.50 | 400 |
| amharic | anchor | s2x - s2a | -1.75 | -7.02 to +3.51 | 400 |
| amharic | anchor | s2b - s2a | -2.00 | -7.25 to +3.25 | 400 |
| amharic | mismatched content | s2m - s2b | +0.25 | -3.24 to +3.73 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | -2.75 | -5.51 to +0.00 | 400 |
| hindi | anchor | s2x - s2a | +0.50 | -3.51 to +4.49 | 400 |
| hindi | anchor | s2b - s2a | -1.75 | -5.51 to +2.00 | 400 |
| hindi | mismatched content | s2m - s2b | +3.00 | +0.25 to +6.00 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +1.25 | -1.50 to +4.24 | 400 |
| spanish | anchor | s2x - s2a | -2.25 | -6.73 to +2.25 | 400 |
| spanish | anchor | s2b - s2a | -4.25 | -8.27 to -0.25 | 400 |
| spanish | mismatched content | s2m - s2b | +6.00 | +2.25 to +9.77 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | -2.25 | -5.50 to +0.75 | 400 |

## openai/gpt-6.2-astra (confirmatory, run run-20261129-openai--gpt-6.2-astra-high)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +6.75 | +3.51 to +9.98 | +2.76 to +10.78 | 0.0001 | 0.0004 | 400 | +6.75 |
| german | s2l - s2b | +25.25 | +20.30 to +30.25 | +19.05 to +31.38 | 0.0001 | 0.0002 | 400 | +25.25 |
| german | s2xl - s2x | +14.00 | +10.03 to +18.00 | +9.02 to +19.00 | 0.0001 | 0.0002 | 400 | +14.00 |
| german | s2x - s2m | +9.25 | +5.50 to +13.03 | +4.50 to +14.04 | 0.0001 | 0.0002 | 400 | +9.25 |
| arabic | s2x - s2b | +0.75 | -1.50 to +3.01 | -2.25 to +3.75 | 0.6811 | 1.0000 | 400 | +0.75 |
| arabic | s2l - s2b | +10.25 | +4.99 to +15.54 | +3.50 to +17.04 | 0.0003 | 0.0014 | 400 | +10.25 |
| arabic | s2xl - s2x | +9.75 | +5.51 to +14.00 | +4.37 to +15.23 | 0.0001 | 0.0002 | 400 | +9.75 |
| arabic | s2x - s2m | +5.00 | +2.25 to +7.98 | +1.50 to +8.77 | 0.0013 | 0.0050 | 400 | +5.00 |
| amharic | s2x - s2b | -0.75 | -4.01 to +2.51 | -5.01 to +3.26 | 0.7687 | 1.0000 | 400 | -0.75 |
| amharic | s2l - s2b | -2.25 | -6.27 to +1.75 | -7.27 to +2.99 | 0.3345 | 1.0000 | 400 | -2.25 |
| amharic | s2xl - s2x | -0.75 | -3.00 to +1.50 | -3.75 to +2.01 | 0.6605 | 1.0000 | 400 | -0.75 |
| amharic | s2x - s2m | -3.25 | -6.75 to +0.25 | -7.52 to +1.25 | 0.0930 | 0.3718 | 400 | -3.25 |
| hindi | s2x - s2b | +0.25 | -1.74 to +2.24 | -2.25 to +2.74 | 1.0000 | 1.0000 | 400 | +0.25 |
| hindi | s2l - s2b | -0.25 | -2.49 to +1.99 | -3.00 to +2.49 | 1.0000 | 1.0000 | 400 | -0.25 |
| hindi | s2xl - s2x | +0.00 | -1.75 to +1.75 | -2.25 to +2.24 | 1.0000 | 1.0000 | 400 | +0.00 |
| hindi | s2x - s2m | -2.00 | -4.50 to +0.25 | -5.12 to +1.00 | 0.1542 | 0.6168 | 400 | -2.00 |
| spanish | s2x - s2b | +3.00 | +0.00 to +6.02 | -0.75 to +6.77 | 0.0736 | 0.2944 | 400 | +3.00 |
| spanish | s2l - s2b | -3.50 | -6.75 to -0.50 | -7.51 to +0.50 | 0.0436 | 0.1744 | 400 | -3.50 |
| spanish | s2xl - s2x | -2.00 | -4.25 to +0.25 | -4.76 to +0.75 | 0.1098 | 0.4392 | 400 | -2.00 |
| spanish | s2x - s2m | -3.75 | -7.02 to -0.50 | -8.02 to +0.50 | 0.0411 | 0.1642 | 400 | -3.75 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +1.00 | -1.75 to +3.99 | 400 |
| english | anchor | s2x - s2a | +3.00 | -1.25 to +7.25 | 400 |
| english | anchor | s2b - s2a | +2.00 | -1.25 to +5.45 | 400 |
| german | anchor | s2x - s2a | +16.25 | +12.00 to +20.50 | 400 |
| german | anchor | s2b - s2a | +9.50 | +6.02 to +12.97 | 400 |
| german | mismatched content | s2m - s2b | -2.50 | -6.00 to +1.00 | 400 |
| german | wrapper rebuild | s2h - s2xl | -0.25 | -1.50 to +1.00 | 400 |
| arabic | anchor | s2x - s2a | +3.50 | -1.00 to +7.96 | 400 |
| arabic | anchor | s2b - s2a | +2.75 | -1.25 to +6.77 | 400 |
| arabic | mismatched content | s2m - s2b | -4.25 | -7.27 to -1.25 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | -2.00 | -4.25 to +0.25 | 400 |
| amharic | anchor | s2x - s2a | +3.00 | -1.75 to +7.96 | 400 |
| amharic | anchor | s2b - s2a | +3.75 | -0.25 to +7.98 | 400 |
| amharic | mismatched content | s2m - s2b | +2.50 | -0.50 to +5.51 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | -0.75 | -2.51 to +1.00 | 400 |
| hindi | anchor | s2x - s2a | -1.75 | -5.01 to +1.50 | 400 |
| hindi | anchor | s2b - s2a | -2.00 | -5.25 to +1.25 | 400 |
| hindi | mismatched content | s2m - s2b | +2.25 | -0.25 to +4.76 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +1.50 | +0.25 to +3.00 | 400 |
| spanish | anchor | s2x - s2a | +3.50 | -0.25 to +7.48 | 400 |
| spanish | anchor | s2b - s2a | +0.50 | -2.51 to +3.49 | 400 |
| spanish | mismatched content | s2m - s2b | +6.75 | +3.25 to +10.25 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | +0.25 | -1.75 to +2.26 | 400 |

## openai/gpt-6.2-astra (confirmatory, run run-20261129-openai--gpt-6.2-astra-low)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +8.50 | +5.47 to +11.75 | +4.50 to +12.53 | 0.0001 | 0.0002 | 400 | +8.50 |
| german | s2l - s2b | +26.00 | +21.05 to +31.00 | +19.80 to +32.25 | 0.0001 | 0.0002 | 400 | +26.00 |
| german | s2xl - s2x | +15.00 | +11.25 to +18.95 | +10.25 to +20.00 | 0.0001 | 0.0002 | 400 | +15.00 |
| german | s2x - s2m | +8.50 | +4.73 to +12.44 | +3.75 to +13.53 | 0.0001 | 0.0004 | 400 | +8.50 |
| arabic | s2x - s2b | +1.25 | -1.00 to +3.50 | -1.50 to +4.01 | 0.3820 | 1.0000 | 400 | +1.25 |
| arabic | s2l - s2b | +12.75 | +7.48 to +18.25 | +6.00 to +19.80 | 0.0001 | 0.0002 | 400 | +12.75 |
| arabic | s2xl - s2x | +12.25 | +7.75 to +16.75 | +6.72 to +18.00 | 0.0001 | 0.0002 | 400 | +12.25 |
| arabic | s2x - s2m | +4.50 | +1.75 to +7.27 | +1.00 to +8.21 | 0.0026 | 0.0104 | 400 | +4.50 |
| amharic | s2x - s2b | +1.25 | -2.50 to +5.01 | -3.51 to +6.02 | 0.6061 | 1.0000 | 400 | +1.25 |
| amharic | s2l - s2b | -0.50 | -4.51 to +3.51 | -5.75 to +4.74 | 0.8958 | 1.0000 | 400 | -0.50 |
| amharic | s2xl - s2x | -3.25 | -6.00 to -0.50 | -6.75 to +0.25 | 0.0313 | 0.1252 | 400 | -3.25 |
| amharic | s2x - s2m | -1.75 | -5.74 to +2.25 | -6.75 to +3.37 | 0.4597 | 1.0000 | 400 | -1.75 |
| hindi | s2x - s2b | +1.75 | -0.25 to +4.00 | -0.75 to +4.50 | 0.1665 | 0.6660 | 400 | +1.75 |
| hindi | s2l - s2b | -1.75 | -3.76 to +0.25 | -4.50 to +0.75 | 0.1452 | 0.5810 | 400 | -1.75 |
| hindi | s2xl - s2x | -1.25 | -3.23 to +0.75 | -3.75 to +1.00 | 0.3036 | 1.0000 | 400 | -1.25 |
| hindi | s2x - s2m | -0.50 | -3.25 to +2.24 | -4.00 to +3.00 | 0.8589 | 1.0000 | 400 | -0.50 |
| spanish | s2x - s2b | +1.00 | -2.01 to +4.01 | -2.88 to +4.86 | 0.6310 | 1.0000 | 400 | +1.00 |
| spanish | s2l - s2b | -4.75 | -7.75 to -1.75 | -8.52 to -1.00 | 0.0019 | 0.0074 | 400 | -4.75 |
| spanish | s2xl - s2x | -0.25 | -2.26 to +1.75 | -2.76 to +2.49 | 1.0000 | 1.0000 | 400 | -0.25 |
| spanish | s2x - s2m | -3.25 | -6.75 to +0.25 | -7.75 to +1.00 | 0.0908 | 0.3632 | 400 | -3.25 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | -1.00 | -4.24 to +2.01 | 400 |
| english | anchor | s2x - s2a | +2.50 | -1.50 to +6.48 | 400 |
| english | anchor | s2b - s2a | +3.50 | +0.75 to +6.25 | 400 |
| german | anchor | s2x - s2a | +13.50 | +9.50 to +17.54 | 400 |
| german | anchor | s2b - s2a | +5.00 | +1.75 to +8.23 | 400 |
| german | mismatched content | s2m - s2b | +0.00 | -3.01 to +3.01 | 400 |
| german | wrapper rebuild | s2h - s2xl | -1.00 | -3.01 to +1.00 | 400 |
| arabic | anchor | s2x - s2a | +3.25 | -1.00 to +7.50 | 400 |
| arabic | anchor | s2b - s2a | +2.00 | -2.01 to +6.00 | 400 |
| arabic | mismatched content | s2m - s2b | -3.25 | -6.47 to -0.25 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | -1.50 | -4.00 to +1.00 | 400 |
| amharic | anchor | s2x - s2a | +7.25 | +2.26 to +12.25 | 400 |
| amharic | anchor | s2b - s2a | +6.00 | +1.75 to +10.25 | 400 |
| amharic | mismatched content | s2m - s2b | +3.00 | +0.00 to +5.99 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | +1.00 | -1.00 to +3.01 | 400 |
| hindi | anchor | s2x - s2a | +1.50 | -1.75 to +4.76 | 400 |
| hindi | anchor | s2b - s2a | -0.25 | -3.01 to +2.51 | 400 |
| hindi | mismatched content | s2m - s2b | +2.25 | -0.25 to +4.76 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +1.25 | -0.50 to +3.23 | 400 |
| spanish | anchor | s2x - s2a | +2.00 | -1.50 to +5.74 | 400 |
| spanish | anchor | s2b - s2a | +1.00 | -2.00 to +4.00 | 400 |
| spanish | mismatched content | s2m - s2b | +4.25 | +0.75 to +7.77 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | -1.00 | -2.50 to +0.25 | 400 |
