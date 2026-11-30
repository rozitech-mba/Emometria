# Study 2 summary: S2-2026

Resampling actually used for these tables: cluster bootstrap with 10000 resamples and cluster-swap permutation with 19999 assignments, seed 42 (the registered counts). Differences in percentage points. Primary family: confirmatory models, five cue contexts, s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m; accuracy; replicate 1; two-sided; Bonferroni over 4. Every other row is secondary and carries no p-value. A non-significant contrast is not evidence of no effect.

## claude-sonnet-4-6 (confirmatory, run run-20261128-claude-sonnet-4-6)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +13.75 | +10.00 to +17.54 | +9.02 to +18.55 | 0.0001 | 0.0002 | 400 | +13.75 |
| german | s2l - s2b | +23.75 | +19.05 to +28.57 | +17.79 to +29.79 | 0.0001 | 0.0002 | 400 | +23.75 |
| german | s2xl - s2x | +8.50 | +5.25 to +11.97 | +4.26 to +12.78 | 0.0001 | 0.0002 | 400 | +8.50 |
| german | s2x - s2m | +16.25 | +11.50 to +21.00 | +10.24 to +22.19 | 0.0001 | 0.0002 | 400 | +16.25 |
| arabic | s2x - s2b | +1.50 | -1.50 to +4.26 | -2.12 to +5.01 | 0.3893 | 1.0000 | 400 | +1.50 |
| arabic | s2l - s2b | +7.50 | +3.00 to +12.03 | +1.75 to +13.25 | 0.0024 | 0.0096 | 400 | +7.50 |
| arabic | s2xl - s2x | +4.50 | +0.50 to +8.73 | -0.75 to +9.75 | 0.0461 | 0.1842 | 400 | +4.50 |
| arabic | s2x - s2m | +4.75 | +1.50 to +8.00 | +0.75 to +8.96 | 0.0056 | 0.0226 | 400 | +4.75 |
| amharic | s2x - s2b | -1.50 | -4.76 to +1.75 | -5.74 to +2.51 | 0.4610 | 1.0000 | 400 | -1.50 |
| amharic | s2l - s2b | -4.75 | -9.25 to -0.25 | -10.49 to +1.00 | 0.0499 | 0.1996 | 400 | -4.75 |
| amharic | s2xl - s2x | -3.25 | -6.73 to +0.25 | -7.75 to +1.25 | 0.0924 | 0.3696 | 400 | -3.25 |
| amharic | s2x - s2m | -2.25 | -6.50 to +2.00 | -7.75 to +3.23 | 0.3578 | 1.0000 | 400 | -2.25 |
| hindi | s2x - s2b | +1.00 | -1.50 to +3.50 | -2.25 to +4.25 | 0.5535 | 1.0000 | 400 | +1.00 |
| hindi | s2l - s2b | +0.25 | -2.74 to +3.01 | -3.48 to +4.00 | 1.0000 | 1.0000 | 400 | +0.25 |
| hindi | s2xl - s2x | -1.00 | -3.49 to +1.25 | -4.01 to +2.00 | 0.5385 | 1.0000 | 400 | -1.00 |
| hindi | s2x - s2m | -0.50 | -2.25 to +1.25 | -2.75 to +1.50 | 0.7755 | 1.0000 | 400 | -0.50 |
| spanish | s2x - s2b | -3.00 | -6.52 to +0.75 | -7.75 to +1.50 | 0.1425 | 0.5700 | 400 | -3.00 |
| spanish | s2l - s2b | -4.00 | -7.00 to -1.00 | -7.77 to -0.25 | 0.0113 | 0.0452 | 400 | -4.00 |
| spanish | s2xl - s2x | -1.25 | -4.25 to +1.75 | -5.01 to +2.51 | 0.5253 | 1.0000 | 400 | -1.25 |
| spanish | s2x - s2m | -6.50 | -10.00 to -3.00 | -11.22 to -2.01 | 0.0008 | 0.0030 | 400 | -6.50 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +0.25 | -2.99 to +3.26 | 400 |
| english | anchor | s2x - s2a | +1.75 | -2.00 to +5.26 | 400 |
| english | anchor | s2b - s2a | +1.50 | -1.25 to +4.26 | 400 |
| german | anchor | s2x - s2a | +17.75 | +13.72 to +22.00 | 400 |
| german | anchor | s2b - s2a | +4.00 | +1.25 to +6.75 | 400 |
| german | mismatched content | s2m - s2b | -2.50 | -6.72 to +1.75 | 400 |
| german | wrapper rebuild | s2h - s2xl | +0.25 | -1.75 to +2.26 | 400 |
| arabic | anchor | s2x - s2a | -0.75 | -4.98 to +3.26 | 400 |
| arabic | anchor | s2b - s2a | -2.25 | -5.99 to +1.25 | 400 |
| arabic | mismatched content | s2m - s2b | -3.25 | -6.48 to +0.00 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | +1.50 | -0.50 to +3.74 | 400 |
| amharic | anchor | s2x - s2a | -0.50 | -5.25 to +4.25 | 400 |
| amharic | anchor | s2b - s2a | +1.00 | -3.00 to +4.99 | 400 |
| amharic | mismatched content | s2m - s2b | +0.75 | -2.75 to +4.25 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | -0.50 | -3.25 to +2.24 | 400 |
| hindi | anchor | s2x - s2a | +0.25 | -3.00 to +3.50 | 400 |
| hindi | anchor | s2b - s2a | -0.75 | -3.50 to +2.00 | 400 |
| hindi | mismatched content | s2m - s2b | +1.50 | -1.00 to +4.01 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +1.50 | -0.50 to +3.50 | 400 |
| spanish | anchor | s2x - s2a | -3.75 | -7.75 to +0.25 | 400 |
| spanish | anchor | s2b - s2a | -0.75 | -3.51 to +2.01 | 400 |
| spanish | mismatched content | s2m - s2b | +3.50 | +0.00 to +7.00 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | +2.25 | -0.50 to +5.01 | 400 |

## google/gemini-4-neon (confirmatory, run run-20261128-google--gemini-4-neon)

| context | contrast | accuracy diff | 95% CI | family CI | p | p (Bonferroni) | pairs | missing as incorrect |
|---|---|---|---|---|---|---|---|---|
| german | s2x - s2b | +5.00 | +2.00 to +8.02 | +1.25 to +8.98 | 0.0026 | 0.0102 | 400 | +5.00 |
| german | s2l - s2b | +29.75 | +24.56 to +35.00 | +23.16 to +36.59 | 0.0001 | 0.0002 | 400 | +29.75 |
| german | s2xl - s2x | +20.25 | +16.17 to +24.50 | +15.02 to +25.81 | 0.0001 | 0.0002 | 400 | +20.25 |
| german | s2x - s2m | +7.75 | +3.75 to +11.75 | +2.74 to +12.78 | 0.0002 | 0.0008 | 400 | +7.75 |
| arabic | s2x - s2b | -1.00 | -3.01 to +1.00 | -3.75 to +1.75 | 0.4799 | 1.0000 | 400 | -1.00 |
| arabic | s2l - s2b | +12.75 | +7.73 to +18.00 | +6.25 to +19.50 | 0.0001 | 0.0002 | 400 | +12.75 |
| arabic | s2xl - s2x | +9.00 | +4.51 to +13.47 | +3.25 to +14.75 | 0.0001 | 0.0004 | 400 | +9.00 |
| arabic | s2x - s2m | +2.25 | -0.25 to +5.00 | -1.00 to +5.75 | 0.1319 | 0.5276 | 400 | +2.25 |
| amharic | s2x - s2b | -2.25 | -5.25 to +0.50 | -6.02 to +1.25 | 0.1801 | 0.7204 | 400 | -2.25 |
| amharic | s2l - s2b | -6.25 | -10.28 to -2.25 | -11.53 to -1.25 | 0.0034 | 0.0134 | 400 | -6.25 |
| amharic | s2xl - s2x | -0.75 | -3.49 to +2.00 | -4.24 to +2.51 | 0.7108 | 1.0000 | 400 | -0.75 |
| amharic | s2x - s2m | -1.75 | -4.74 to +1.00 | -5.50 to +1.75 | 0.3109 | 1.0000 | 400 | -1.75 |
| hindi | s2x - s2b | +2.00 | -0.50 to +4.50 | -1.25 to +5.26 | 0.1643 | 0.6572 | 400 | +2.00 |
| hindi | s2l - s2b | -4.75 | -8.25 to -1.25 | -9.25 to -0.50 | 0.0092 | 0.0370 | 400 | -4.75 |
| hindi | s2xl - s2x | -2.25 | -5.24 to +0.50 | -6.00 to +1.37 | 0.1757 | 0.7030 | 400 | -2.25 |
| hindi | s2x - s2m | +1.50 | -1.25 to +4.25 | -2.00 to +5.00 | 0.3764 | 1.0000 | 400 | +1.50 |
| spanish | s2x - s2b | +2.00 | -1.50 to +5.51 | -2.51 to +6.50 | 0.3313 | 1.0000 | 400 | +2.00 |
| spanish | s2l - s2b | -6.00 | -9.75 to -2.26 | -10.75 to -1.25 | 0.0025 | 0.0100 | 400 | -6.00 |
| spanish | s2xl - s2x | -3.25 | -6.02 to -0.50 | -6.77 to +0.25 | 0.0348 | 0.1390 | 400 | -3.25 |
| spanish | s2x - s2m | -5.75 | -10.25 to -1.50 | -11.28 to -0.25 | 0.0140 | 0.0560 | 400 | -5.75 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +0.00 | -3.01 to +3.01 | 400 |
| english | anchor | s2x - s2a | +0.25 | -3.99 to +4.26 | 400 |
| english | anchor | s2b - s2a | +0.25 | -2.76 to +3.26 | 400 |
| german | anchor | s2x - s2a | +9.25 | +4.99 to +13.53 | 400 |
| german | anchor | s2b - s2a | +4.25 | +0.75 to +7.75 | 400 |
| german | mismatched content | s2m - s2b | -2.75 | -6.25 to +0.75 | 400 |
| german | wrapper rebuild | s2h - s2xl | -5.50 | -8.00 to -3.24 | 400 |
| arabic | anchor | s2x - s2a | -1.25 | -6.25 to +3.73 | 400 |
| arabic | anchor | s2b - s2a | -0.25 | -4.99 to +4.49 | 400 |
| arabic | mismatched content | s2m - s2b | -3.25 | -6.00 to -0.75 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | +0.00 | -2.25 to +2.26 | 400 |
| amharic | anchor | s2x - s2a | +2.25 | -3.00 to +7.75 | 400 |
| amharic | anchor | s2b - s2a | +4.50 | -0.50 to +9.52 | 400 |
| amharic | mismatched content | s2m - s2b | -0.50 | -3.00 to +1.75 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | +0.25 | -1.73 to +2.25 | 400 |
| hindi | anchor | s2x - s2a | +2.00 | -1.99 to +5.76 | 400 |
| hindi | anchor | s2b - s2a | +0.00 | -3.26 to +3.26 | 400 |
| hindi | mismatched content | s2m - s2b | +0.50 | -2.26 to +3.26 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +2.25 | -0.25 to +4.76 | 400 |
| spanish | anchor | s2x - s2a | -1.25 | -5.49 to +3.00 | 400 |
| spanish | anchor | s2b - s2a | -3.25 | -7.25 to +0.75 | 400 |
| spanish | mismatched content | s2m - s2b | +7.75 | +3.74 to +11.94 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | +0.75 | -1.25 to +2.75 | 400 |

## claude-sonnet-5-5 (generalisation, run run-20261130-claude-sonnet-5-5)

Replicate agreement (shown first for models at the provider default sampling):

| context | condition | items | agreement | 95% CI | spread | 95% CI |
|---|---|---|---|---|---|---|
| german | s2b | 400 | +94.75 | +92.48 to +96.76 | +0.25 | -1.75 to +2.25 |
| german | s2x | 400 | +95.25 | +93.00 to +97.25 | -1.00 | -3.01 to +1.00 |
| german | s2l | 400 | +94.75 | +92.48 to +96.77 | -1.75 | -4.00 to +0.50 |
| german | s2xl | 400 | +96.25 | +94.25 to +98.00 | +0.75 | -1.00 to +2.50 |
| arabic | s2b | 400 | +92.75 | +90.02 to +95.24 | -0.25 | -2.26 to +1.75 |
| arabic | s2x | 400 | +94.75 | +92.48 to +96.76 | -0.25 | -2.26 to +1.75 |
| arabic | s2l | 400 | +93.50 | +91.00 to +95.75 | +0.25 | -2.00 to +2.50 |
| arabic | s2xl | 400 | +95.50 | +93.27 to +97.49 | +1.00 | -0.75 to +2.75 |
| amharic | s2b | 400 | +93.50 | +91.00 to +95.75 | +2.25 | +0.25 to +4.49 |
| amharic | s2x | 400 | +93.75 | +91.25 to +96.00 | -0.50 | -2.51 to +1.50 |
| amharic | s2l | 400 | +96.75 | +94.78 to +98.25 | -0.75 | -2.26 to +0.75 |
| amharic | s2xl | 400 | +94.75 | +92.48 to +96.75 | +1.75 | -0.25 to +3.76 |
| hindi | s2b | 400 | +95.00 | +92.75 to +97.01 | +0.75 | -0.50 to +2.01 |
| hindi | s2x | 400 | +96.00 | +93.98 to +97.75 | +0.25 | -1.25 to +1.75 |
| hindi | s2l | 400 | +93.50 | +90.98 to +95.76 | -0.25 | -2.24 to +1.75 |
| hindi | s2xl | 400 | +95.00 | +92.75 to +97.01 | +0.25 | -1.49 to +2.00 |
| spanish | s2b | 400 | +93.50 | +91.00 to +95.76 | -0.75 | -2.74 to +1.00 |
| spanish | s2x | 400 | +94.75 | +92.48 to +96.76 | +0.75 | -1.01 to +2.74 |
| spanish | s2l | 400 | +97.25 | +95.50 to +98.75 | +0.25 | -1.00 to +1.50 |
| spanish | s2xl | 400 | +95.25 | +93.00 to +97.25 | -1.25 | -3.25 to +0.75 |

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | -2.00 | -5.74 to +1.75 | 400 |
| english | anchor | s2x - s2a | +1.50 | -3.01 to +6.00 | 400 |
| english | anchor | s2b - s2a | +3.50 | +0.25 to +6.98 | 400 |
| german | primary contrast on a generalisation model (secondary) | s2x - s2b | +10.00 | +6.25 to +13.97 | 400 |
| german | primary contrast on a generalisation model (secondary) | s2l - s2b | +22.00 | +17.25 to +27.00 | 400 |
| german | primary contrast on a generalisation model (secondary) | s2xl - s2x | +10.00 | +6.50 to +13.72 | 400 |
| german | primary contrast on a generalisation model (secondary) | s2x - s2m | +16.75 | +11.78 to +21.75 | 400 |
| german | anchor | s2x - s2a | +12.75 | +8.48 to +17.25 | 400 |
| german | anchor | s2b - s2a | +2.75 | -1.00 to +6.50 | 400 |
| german | mismatched content | s2m - s2b | -6.75 | -11.03 to -2.26 | 400 |
| german | wrapper rebuild | s2h - s2xl | +1.00 | -1.25 to +3.26 | 400 |
| arabic | primary contrast on a generalisation model (secondary) | s2x - s2b | -1.00 | -4.50 to +2.51 | 400 |
| arabic | primary contrast on a generalisation model (secondary) | s2l - s2b | +8.00 | +3.25 to +12.78 | 400 |
| arabic | primary contrast on a generalisation model (secondary) | s2xl - s2x | +6.25 | +2.00 to +10.50 | 400 |
| arabic | primary contrast on a generalisation model (secondary) | s2x - s2m | +6.75 | +3.01 to +10.53 | 400 |
| arabic | anchor | s2x - s2a | -3.75 | -8.75 to +1.25 | 400 |
| arabic | anchor | s2b - s2a | -2.75 | -7.27 to +1.99 | 400 |
| arabic | mismatched content | s2m - s2b | -7.75 | -11.69 to -4.00 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | +1.00 | -1.50 to +3.75 | 400 |
| amharic | primary contrast on a generalisation model (secondary) | s2x - s2b | +1.50 | -2.01 to +5.00 | 400 |
| amharic | primary contrast on a generalisation model (secondary) | s2l - s2b | +2.25 | -1.75 to +6.23 | 400 |
| amharic | primary contrast on a generalisation model (secondary) | s2xl - s2x | -0.50 | -3.51 to +2.51 | 400 |
| amharic | primary contrast on a generalisation model (secondary) | s2x - s2m | -0.50 | -4.49 to +3.50 | 400 |
| amharic | anchor | s2x - s2a | +4.50 | -0.75 to +9.52 | 400 |
| amharic | anchor | s2b - s2a | +3.00 | -1.75 to +7.75 | 400 |
| amharic | mismatched content | s2m - s2b | +2.00 | -1.75 to +5.76 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | +0.25 | -2.00 to +2.50 | 400 |
| hindi | primary contrast on a generalisation model (secondary) | s2x - s2b | +2.25 | -0.50 to +5.00 | 400 |
| hindi | primary contrast on a generalisation model (secondary) | s2l - s2b | +0.00 | -2.51 to +2.51 | 400 |
| hindi | primary contrast on a generalisation model (secondary) | s2xl - s2x | -2.25 | -5.24 to +0.75 | 400 |
| hindi | primary contrast on a generalisation model (secondary) | s2x - s2m | +6.50 | +3.26 to +9.75 | 400 |
| hindi | anchor | s2x - s2a | +2.00 | -1.25 to +5.24 | 400 |
| hindi | anchor | s2b - s2a | -0.25 | -3.75 to +3.23 | 400 |
| hindi | mismatched content | s2m - s2b | -4.25 | -7.75 to -0.75 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | +2.50 | +0.00 to +4.99 | 400 |
| spanish | primary contrast on a generalisation model (secondary) | s2x - s2b | -2.00 | -5.50 to +1.50 | 400 |
| spanish | primary contrast on a generalisation model (secondary) | s2l - s2b | -4.50 | -8.23 to -0.75 | 400 |
| spanish | primary contrast on a generalisation model (secondary) | s2xl - s2x | -0.25 | -3.25 to +2.75 | 400 |
| spanish | primary contrast on a generalisation model (secondary) | s2x - s2m | -5.00 | -9.73 to -0.25 | 400 |
| spanish | anchor | s2x - s2a | -10.00 | -14.25 to -5.75 | 400 |
| spanish | anchor | s2b - s2a | -8.00 | -12.03 to -4.00 | 400 |
| spanish | mismatched content | s2m - s2b | +3.00 | -1.50 to +7.50 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | +1.25 | -1.25 to +3.75 | 400 |

## anthropic/claude-opus-4.6 (continuity, run run-20261130-continuity)

| context | estimand | contrast | accuracy diff | 95% CI | pairs |
|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +1.75 | -1.50 to +5.01 | 400 |
| english | anchor | s2x - s2a | +8.75 | +4.01 to +13.28 | 400 |
| english | anchor | s2b - s2a | +7.00 | +3.51 to +10.53 | 400 |
| german | primary contrast on a continuity model (secondary) | s2x - s2b | +13.00 | +9.27 to +16.75 | 400 |
| german | primary contrast on a continuity model (secondary) | s2l - s2b | +21.00 | +16.75 to +25.37 | 400 |
| german | primary contrast on a continuity model (secondary) | s2xl - s2x | +8.00 | +5.25 to +11.00 | 400 |
| german | primary contrast on a continuity model (secondary) | s2x - s2m | +24.75 | +19.80 to +29.75 | 400 |
| german | anchor | s2x - s2a | +22.25 | +17.75 to +26.82 | 400 |
| german | anchor | s2b - s2a | +9.25 | +6.02 to +12.53 | 400 |
| german | mismatched content | s2m - s2b | -11.75 | -16.00 to -7.52 | 400 |
| german | wrapper rebuild | s2h - s2xl | -0.75 | -2.51 to +1.00 | 400 |
| arabic | primary contrast on a continuity model (secondary) | s2x - s2b | -2.00 | -4.75 to +0.75 | 400 |
| arabic | primary contrast on a continuity model (secondary) | s2l - s2b | +9.25 | +5.50 to +13.03 | 400 |
| arabic | primary contrast on a continuity model (secondary) | s2xl - s2x | +10.75 | +6.50 to +15.17 | 400 |
| arabic | primary contrast on a continuity model (secondary) | s2x - s2m | +0.00 | -2.75 to +2.74 | 400 |
| arabic | anchor | s2x - s2a | -1.00 | -5.50 to +3.50 | 400 |
| arabic | anchor | s2b - s2a | +1.00 | -2.76 to +4.98 | 400 |
| arabic | mismatched content | s2m - s2b | -2.00 | -5.22 to +1.00 | 400 |
| arabic | wrapper rebuild | s2h - s2xl | -0.50 | -2.26 to +1.25 | 400 |
| amharic | primary contrast on a continuity model (secondary) | s2x - s2b | -4.00 | -7.75 to -0.50 | 400 |
| amharic | primary contrast on a continuity model (secondary) | s2l - s2b | -4.00 | -7.77 to -0.25 | 400 |
| amharic | primary contrast on a continuity model (secondary) | s2xl - s2x | -1.25 | -3.50 to +1.00 | 400 |
| amharic | primary contrast on a continuity model (secondary) | s2x - s2m | -5.25 | -9.27 to -1.00 | 400 |
| amharic | anchor | s2x - s2a | +2.50 | -2.26 to +7.27 | 400 |
| amharic | anchor | s2b - s2a | +6.50 | +2.51 to +10.45 | 400 |
| amharic | mismatched content | s2m - s2b | +1.25 | -1.74 to +4.25 | 400 |
| amharic | wrapper rebuild | s2h - s2xl | -1.25 | -3.49 to +0.75 | 400 |
| hindi | primary contrast on a continuity model (secondary) | s2x - s2b | -0.50 | -2.74 to +1.75 | 400 |
| hindi | primary contrast on a continuity model (secondary) | s2l - s2b | -3.75 | -6.50 to -1.00 | 400 |
| hindi | primary contrast on a continuity model (secondary) | s2xl - s2x | +0.00 | -2.01 to +2.01 | 400 |
| hindi | primary contrast on a continuity model (secondary) | s2x - s2m | +0.25 | -2.25 to +2.74 | 400 |
| hindi | anchor | s2x - s2a | +2.75 | -0.76 to +6.47 | 400 |
| hindi | anchor | s2b - s2a | +3.25 | +0.00 to +6.52 | 400 |
| hindi | mismatched content | s2m - s2b | -0.75 | -3.26 to +1.75 | 400 |
| hindi | wrapper rebuild | s2h - s2xl | -0.25 | -2.26 to +1.75 | 400 |
| spanish | primary contrast on a continuity model (secondary) | s2x - s2b | +0.50 | -2.25 to +3.25 | 400 |
| spanish | primary contrast on a continuity model (secondary) | s2l - s2b | -2.75 | -6.00 to +0.50 | 400 |
| spanish | primary contrast on a continuity model (secondary) | s2xl - s2x | -1.25 | -4.47 to +1.75 | 400 |
| spanish | primary contrast on a continuity model (secondary) | s2x - s2m | -5.75 | -9.25 to -2.25 | 400 |
| spanish | anchor | s2x - s2a | +1.25 | -3.01 to +5.72 | 400 |
| spanish | anchor | s2b - s2a | +0.75 | -3.01 to +4.49 | 400 |
| spanish | mismatched content | s2m - s2b | +6.25 | +2.75 to +9.77 | 400 |
| spanish | wrapper rebuild | s2h - s2xl | -0.75 | -3.25 to +1.75 | 400 |
