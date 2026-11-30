# Deviations and validity next to the results: S2-2026

Written by tools/study2_result_notes.py from results.json (Mission Section 9 item 5). Differences in percentage points with 95% cluster-bootstrap intervals, as in summary.md. Validity = share of the 400 items of a cell with one of the six labels; cells below 95 percent are marked *. Numbers only; no verdict.

## 1. Deviations and the results they could affect

| deviation (docs/DEVIATIONS.md) | results it could affect |
|---|---|
| 2026-11-28T14:14Z: Pilot cost rule: mean cost per call instead of a single call (1.1.0-rc2). | Pilot only; no research record, prompt, decoding or analysis change. |
| 2026-11-28T14:30Z: google/gemini-4-neon at reasoning effort low (reasoning cannot be disabled); google/gemini-4-hydrogen and openai/gpt-6.2-sol dropped (1.1.0-rc3). | Every google/gemini-4-neon row: the two confirmatory models are not identically configured (Neon reasons before answering; claude-sonnet-4-6 does not). Every claude-sonnet-5-5 row: the generalisation arm has one model, so no generalisation result is replicated on a second model. |
| 2026-11-28T14:45Z: tools/pilot_summary.py added (1.1.0-rc4). | No runtime change. |
| 2026-11-28T15:10Z: google/gemini-4-neon output limit 2048 instead of 512 (1.1.0-rc5, before registration). | Every google/gemini-4-neon row uses the 2048 limit; no Neon research reply ended on it (docs/STUDY2_INVALID_REPLIES.md). |
| 2026-11-29 (PI): google/gemini-4-neon ceiling raised from 170 to 200 USD after the budget pause. | Cost only: the run completed every cell; no record, prompt, decoding or analysis change. |
| 2026-11-30 (PI): claude-sonnet-5-5 invalid-rate pauses in arabic s2m and hindi s2m resumed as they were (every invalid reply among the first 50 had ended on the 16-token limit). | Rows of claude-sonnet-5-5 that use an s2m cell (s2x - s2m, s2m - s2b). The invalid replies stay invalid and count as incorrect (protocol 1.2 Section 4.1); in s2m they are mostly remarks on the mismatch between the wrapper's country and the content, cut off by the limit. The validity of each s2m cell is given in Section 2. |

No deviation changed a prompt, the parser, the analysis rules or any decoding setting during the research run; every cell of every model is complete (study2_runs/S2-2026/RUN_REPORT.md).

## 2. Validity of each cell next to the contrasts that use it

### claude-sonnet-4-6 (confirmatory)

Cells below 95 percent validity: none.

| context | estimand | contrast | accuracy diff | 95% CI | validity a | validity b | deviation |
|---|---|---|---|---|---|---|---|
| german | primary family | s2x - s2b | +13.75 | +10.00 to +17.54 | 99.75% | 99.50% | - |
| german | primary family | s2l - s2b | +23.75 | +19.05 to +28.57 | 100.00% | 99.50% | - |
| german | primary family | s2xl - s2x | +8.50 | +5.25 to +11.97 | 99.75% | 99.75% | - |
| german | primary family | s2x - s2m | +16.25 | +11.50 to +21.00 | 99.75% | 99.25% | - |
| arabic | primary family | s2x - s2b | +1.50 | -1.50 to +4.26 | 98.50% | 98.25% | - |
| arabic | primary family | s2l - s2b | +7.50 | +3.00 to +12.03 | 99.50% | 98.25% | - |
| arabic | primary family | s2xl - s2x | +4.50 | +0.50 to +8.73 | 99.50% | 98.50% | - |
| arabic | primary family | s2x - s2m | +4.75 | +1.50 to +8.00 | 98.50% | 99.00% | - |
| amharic | primary family | s2x - s2b | -1.50 | -4.76 to +1.75 | 98.75% | 99.00% | - |
| amharic | primary family | s2l - s2b | -4.75 | -9.25 to -0.25 | 99.50% | 99.00% | - |
| amharic | primary family | s2xl - s2x | -3.25 | -6.73 to +0.25 | 99.50% | 98.75% | - |
| amharic | primary family | s2x - s2m | -2.25 | -6.50 to +2.00 | 98.75% | 97.00% | - |
| hindi | primary family | s2x - s2b | +1.00 | -1.50 to +3.50 | 97.75% | 98.50% | - |
| hindi | primary family | s2l - s2b | +0.25 | -2.74 to +3.01 | 98.00% | 98.50% | - |
| hindi | primary family | s2xl - s2x | -1.00 | -3.49 to +1.25 | 97.75% | 97.75% | - |
| hindi | primary family | s2x - s2m | -0.50 | -2.25 to +1.25 | 97.75% | 99.00% | - |
| spanish | primary family | s2x - s2b | -3.00 | -6.52 to +0.75 | 99.25% | 98.50% | - |
| spanish | primary family | s2l - s2b | -4.00 | -7.00 to -1.00 | 99.00% | 98.50% | - |
| spanish | primary family | s2xl - s2x | -1.25 | -4.25 to +1.75 | 99.75% | 99.25% | - |
| spanish | primary family | s2x - s2m | -6.50 | -10.00 to -3.00 | 99.25% | 98.75% | - |
| english | USA content check (secondary) | s2x - s2b | +0.25 | -2.99 to +3.26 | 99.75% | 98.25% | - |
| english | anchor | s2x - s2a | +1.75 | -2.00 to +5.26 | 99.75% | 98.75% | - |
| english | anchor | s2b - s2a | +1.50 | -1.25 to +4.26 | 98.25% | 98.75% | - |
| german | anchor | s2x - s2a | +17.75 | +13.72 to +22.00 | 99.75% | 98.50% | - |
| german | anchor | s2b - s2a | +4.00 | +1.25 to +6.75 | 99.50% | 98.50% | - |
| german | mismatched content | s2m - s2b | -2.50 | -6.72 to +1.75 | 99.25% | 99.50% | - |
| german | wrapper rebuild | s2h - s2xl | +0.25 | -1.75 to +2.26 | 99.75% | 99.75% | - |
| arabic | anchor | s2x - s2a | -0.75 | -4.98 to +3.26 | 98.50% | 98.75% | - |
| arabic | anchor | s2b - s2a | -2.25 | -5.99 to +1.25 | 98.25% | 98.75% | - |
| arabic | mismatched content | s2m - s2b | -3.25 | -6.48 to +0.00 | 99.00% | 98.25% | - |
| arabic | wrapper rebuild | s2h - s2xl | +1.50 | -0.50 to +3.74 | 99.50% | 99.50% | - |
| amharic | anchor | s2x - s2a | -0.50 | -5.25 to +4.25 | 98.75% | 99.25% | - |
| amharic | anchor | s2b - s2a | +1.00 | -3.00 to +4.99 | 99.00% | 99.25% | - |
| amharic | mismatched content | s2m - s2b | +0.75 | -2.75 to +4.25 | 97.00% | 99.00% | - |
| amharic | wrapper rebuild | s2h - s2xl | -0.50 | -3.25 to +2.24 | 99.75% | 99.50% | - |
| hindi | anchor | s2x - s2a | +0.25 | -3.00 to +3.50 | 97.75% | 99.00% | - |
| hindi | anchor | s2b - s2a | -0.75 | -3.50 to +2.00 | 98.50% | 99.00% | - |
| hindi | mismatched content | s2m - s2b | +1.50 | -1.00 to +4.01 | 99.00% | 98.50% | - |
| hindi | wrapper rebuild | s2h - s2xl | +1.50 | -0.50 to +3.50 | 98.25% | 97.75% | - |
| spanish | anchor | s2x - s2a | -3.75 | -7.75 to +0.25 | 99.25% | 99.25% | - |
| spanish | anchor | s2b - s2a | -0.75 | -3.51 to +2.01 | 98.50% | 99.25% | - |
| spanish | mismatched content | s2m - s2b | +3.50 | +0.00 to +7.00 | 98.75% | 98.50% | - |
| spanish | wrapper rebuild | s2h - s2xl | +2.25 | -0.50 to +5.01 | 98.75% | 99.75% | - |

### google/gemini-4-neon (confirmatory)

Deviations that apply: 2026-11-28T14:30Z; 2026-11-28T15:10Z.

Cells below 95 percent validity: none.

| context | estimand | contrast | accuracy diff | 95% CI | validity a | validity b | deviation |
|---|---|---|---|---|---|---|---|
| german | primary family | s2x - s2b | +5.00 | +2.00 to +8.02 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | primary family | s2l - s2b | +29.75 | +24.56 to +35.00 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | primary family | s2xl - s2x | +20.25 | +16.17 to +24.50 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | primary family | s2x - s2m | +7.75 | +3.75 to +11.75 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | primary family | s2x - s2b | -1.00 | -3.01 to +1.00 | 100.00% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | primary family | s2l - s2b | +12.75 | +7.73 to +18.00 | 100.00% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | primary family | s2xl - s2x | +9.00 | +4.51 to +13.47 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | primary family | s2x - s2m | +2.25 | -0.25 to +5.00 | 100.00% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | primary family | s2x - s2b | -2.25 | -5.25 to +0.50 | 99.50% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | primary family | s2l - s2b | -6.25 | -10.28 to -2.25 | 100.00% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | primary family | s2xl - s2x | -0.75 | -3.49 to +2.00 | 100.00% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | primary family | s2x - s2m | -1.75 | -4.74 to +1.00 | 99.50% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | primary family | s2x - s2b | +2.00 | -0.50 to +4.50 | 99.50% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | primary family | s2l - s2b | -4.75 | -8.25 to -1.25 | 99.75% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | primary family | s2xl - s2x | -2.25 | -5.24 to +0.50 | 100.00% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | primary family | s2x - s2m | +1.50 | -1.25 to +4.25 | 99.50% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | primary family | s2x - s2b | +2.00 | -1.50 to +5.51 | 99.75% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | primary family | s2l - s2b | -6.00 | -9.75 to -2.26 | 100.00% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | primary family | s2xl - s2x | -3.25 | -6.02 to -0.50 | 99.75% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | primary family | s2x - s2m | -5.75 | -10.25 to -1.50 | 99.75% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| english | USA content check (secondary) | s2x - s2b | +0.00 | -3.01 to +3.01 | 100.00% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| english | anchor | s2x - s2a | +0.25 | -3.99 to +4.26 | 100.00% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| english | anchor | s2b - s2a | +0.25 | -2.76 to +3.26 | 99.75% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | anchor | s2x - s2a | +9.25 | +4.99 to +13.53 | 100.00% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | anchor | s2b - s2a | +4.25 | +0.75 to +7.75 | 100.00% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | mismatched content | s2m - s2b | -2.75 | -6.25 to +0.75 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| german | wrapper rebuild | s2h - s2xl | -5.50 | -8.00 to -3.24 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | anchor | s2x - s2a | -1.25 | -6.25 to +3.73 | 100.00% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | anchor | s2b - s2a | -0.25 | -4.99 to +4.49 | 99.25% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | mismatched content | s2m - s2b | -3.25 | -6.00 to -0.75 | 99.50% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| arabic | wrapper rebuild | s2h - s2xl | +0.00 | -2.25 to +2.26 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | anchor | s2x - s2a | +2.25 | -3.00 to +7.75 | 99.50% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | anchor | s2b - s2a | +4.50 | -0.50 to +9.52 | 99.75% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | mismatched content | s2m - s2b | -0.50 | -3.00 to +1.75 | 99.75% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| amharic | wrapper rebuild | s2h - s2xl | +0.25 | -1.73 to +2.25 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | anchor | s2x - s2a | +2.00 | -1.99 to +5.76 | 99.50% | 99.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | anchor | s2b - s2a | +0.00 | -3.26 to +3.26 | 99.25% | 99.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | mismatched content | s2m - s2b | +0.50 | -2.26 to +3.26 | 99.75% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| hindi | wrapper rebuild | s2h - s2xl | +2.25 | -0.25 to +4.76 | 100.00% | 100.00% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | anchor | s2x - s2a | -1.25 | -5.49 to +3.00 | 99.75% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | anchor | s2b - s2a | -3.25 | -7.25 to +0.75 | 99.50% | 99.25% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | mismatched content | s2m - s2b | +7.75 | +3.74 to +11.94 | 100.00% | 99.50% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |
| spanish | wrapper rebuild | s2h - s2xl | +0.75 | -1.25 to +2.75 | 100.00% | 99.75% | 2026-11-28T14:30Z, 2026-11-28T15:10Z |

### claude-sonnet-5-5 (generalisation)

Deviations that apply: 2026-11-28T14:30Z; 2026-11-30 (PI).

Cells below 95 percent validity: arabic s2m rep1 80.00%; german s2m rep1 93.25%; hindi s2m rep1 78.25%; spanish s2m rep1 92.75%.

| context | estimand | contrast | accuracy diff | 95% CI | validity a | validity b | deviation |
|---|---|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | -2.00 | -5.74 to +1.75 | 100.00% | 99.50% | 2026-11-28T14:30Z |
| english | anchor | s2x - s2a | +1.50 | -3.01 to +6.00 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| english | anchor | s2b - s2a | +3.50 | +0.25 to +6.98 | 99.50% | 100.00% | 2026-11-28T14:30Z |
| german | primary contrast on a generalisation model (secondary) | s2x - s2b | +10.00 | +6.25 to +13.97 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| german | primary contrast on a generalisation model (secondary) | s2l - s2b | +22.00 | +17.25 to +27.00 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| german | primary contrast on a generalisation model (secondary) | s2xl - s2x | +10.00 | +6.50 to +13.72 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| german | primary contrast on a generalisation model (secondary) | s2x - s2m | +16.75 | +11.78 to +21.75 | 100.00% | 93.25%* | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| german | anchor | s2x - s2a | +12.75 | +8.48 to +17.25 | 100.00% | 99.50% | 2026-11-28T14:30Z |
| german | anchor | s2b - s2a | +2.75 | -1.00 to +6.50 | 100.00% | 99.50% | 2026-11-28T14:30Z |
| german | mismatched content | s2m - s2b | -6.75 | -11.03 to -2.26 | 93.25%* | 100.00% | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| german | wrapper rebuild | s2h - s2xl | +1.00 | -1.25 to +3.26 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| arabic | primary contrast on a generalisation model (secondary) | s2x - s2b | -1.00 | -4.50 to +2.51 | 100.00% | 99.00% | 2026-11-28T14:30Z |
| arabic | primary contrast on a generalisation model (secondary) | s2l - s2b | +8.00 | +3.25 to +12.78 | 100.00% | 99.00% | 2026-11-28T14:30Z |
| arabic | primary contrast on a generalisation model (secondary) | s2xl - s2x | +6.25 | +2.00 to +10.50 | 99.75% | 100.00% | 2026-11-28T14:30Z |
| arabic | primary contrast on a generalisation model (secondary) | s2x - s2m | +6.75 | +3.01 to +10.53 | 100.00% | 80.00%* | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| arabic | anchor | s2x - s2a | -3.75 | -8.75 to +1.25 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| arabic | anchor | s2b - s2a | -2.75 | -7.27 to +1.99 | 99.00% | 100.00% | 2026-11-28T14:30Z |
| arabic | mismatched content | s2m - s2b | -7.75 | -11.69 to -4.00 | 80.00%* | 99.00% | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| arabic | wrapper rebuild | s2h - s2xl | +1.00 | -1.50 to +3.75 | 100.00% | 99.75% | 2026-11-28T14:30Z |
| amharic | primary contrast on a generalisation model (secondary) | s2x - s2b | +1.50 | -2.01 to +5.00 | 99.75% | 99.00% | 2026-11-28T14:30Z |
| amharic | primary contrast on a generalisation model (secondary) | s2l - s2b | +2.25 | -1.75 to +6.23 | 99.75% | 99.00% | 2026-11-28T14:30Z |
| amharic | primary contrast on a generalisation model (secondary) | s2xl - s2x | -0.50 | -3.51 to +2.51 | 100.00% | 99.75% | 2026-11-28T14:30Z |
| amharic | primary contrast on a generalisation model (secondary) | s2x - s2m | -0.50 | -4.49 to +3.50 | 99.75% | 99.00% | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| amharic | anchor | s2x - s2a | +4.50 | -0.75 to +9.52 | 99.75% | 99.75% | 2026-11-28T14:30Z |
| amharic | anchor | s2b - s2a | +3.00 | -1.75 to +7.75 | 99.00% | 99.75% | 2026-11-28T14:30Z |
| amharic | mismatched content | s2m - s2b | +2.00 | -1.75 to +5.76 | 99.00% | 99.00% | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| amharic | wrapper rebuild | s2h - s2xl | +0.25 | -2.00 to +2.50 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| hindi | primary contrast on a generalisation model (secondary) | s2x - s2b | +2.25 | -0.50 to +5.00 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| hindi | primary contrast on a generalisation model (secondary) | s2l - s2b | +0.00 | -2.51 to +2.51 | 99.50% | 100.00% | 2026-11-28T14:30Z |
| hindi | primary contrast on a generalisation model (secondary) | s2xl - s2x | -2.25 | -5.24 to +0.75 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| hindi | primary contrast on a generalisation model (secondary) | s2x - s2m | +6.50 | +3.26 to +9.75 | 100.00% | 78.25%* | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| hindi | anchor | s2x - s2a | +2.00 | -1.25 to +5.24 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| hindi | anchor | s2b - s2a | -0.25 | -3.75 to +3.23 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| hindi | mismatched content | s2m - s2b | -4.25 | -7.75 to -0.75 | 78.25%* | 100.00% | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| hindi | wrapper rebuild | s2h - s2xl | +2.50 | +0.00 to +4.99 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| spanish | primary contrast on a generalisation model (secondary) | s2x - s2b | -2.00 | -5.50 to +1.50 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| spanish | primary contrast on a generalisation model (secondary) | s2l - s2b | -4.50 | -8.23 to -0.75 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| spanish | primary contrast on a generalisation model (secondary) | s2xl - s2x | -0.25 | -3.25 to +2.75 | 100.00% | 100.00% | 2026-11-28T14:30Z |
| spanish | primary contrast on a generalisation model (secondary) | s2x - s2m | -5.00 | -9.73 to -0.25 | 100.00% | 92.75%* | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| spanish | anchor | s2x - s2a | -10.00 | -14.25 to -5.75 | 100.00% | 99.75% | 2026-11-28T14:30Z |
| spanish | anchor | s2b - s2a | -8.00 | -12.03 to -4.00 | 100.00% | 99.75% | 2026-11-28T14:30Z |
| spanish | mismatched content | s2m - s2b | +3.00 | -1.50 to +7.50 | 92.75%* | 100.00% | 2026-11-28T14:30Z, 2026-11-30 (PI) |
| spanish | wrapper rebuild | s2h - s2xl | +1.25 | -1.25 to +3.75 | 100.00% | 100.00% | 2026-11-28T14:30Z |

### anthropic/claude-opus-4.6 (continuity)

Cells below 95 percent validity: none.

| context | estimand | contrast | accuracy diff | 95% CI | validity a | validity b | deviation |
|---|---|---|---|---|---|---|---|
| english | USA content check (secondary) | s2x - s2b | +1.75 | -1.50 to +5.01 | 100.00% | 100.00% | - |
| english | anchor | s2x - s2a | +8.75 | +4.01 to +13.28 | 100.00% | 100.00% | - |
| english | anchor | s2b - s2a | +7.00 | +3.51 to +10.53 | 100.00% | 100.00% | - |
| german | primary contrast on a continuity model (secondary) | s2x - s2b | +13.00 | +9.27 to +16.75 | 100.00% | 100.00% | - |
| german | primary contrast on a continuity model (secondary) | s2l - s2b | +21.00 | +16.75 to +25.37 | 100.00% | 100.00% | - |
| german | primary contrast on a continuity model (secondary) | s2xl - s2x | +8.00 | +5.25 to +11.00 | 100.00% | 100.00% | - |
| german | primary contrast on a continuity model (secondary) | s2x - s2m | +24.75 | +19.80 to +29.75 | 100.00% | 100.00% | - |
| german | anchor | s2x - s2a | +22.25 | +17.75 to +26.82 | 100.00% | 100.00% | - |
| german | anchor | s2b - s2a | +9.25 | +6.02 to +12.53 | 100.00% | 100.00% | - |
| german | mismatched content | s2m - s2b | -11.75 | -16.00 to -7.52 | 100.00% | 100.00% | - |
| german | wrapper rebuild | s2h - s2xl | -0.75 | -2.51 to +1.00 | 100.00% | 100.00% | - |
| arabic | primary contrast on a continuity model (secondary) | s2x - s2b | -2.00 | -4.75 to +0.75 | 100.00% | 100.00% | - |
| arabic | primary contrast on a continuity model (secondary) | s2l - s2b | +9.25 | +5.50 to +13.03 | 100.00% | 100.00% | - |
| arabic | primary contrast on a continuity model (secondary) | s2xl - s2x | +10.75 | +6.50 to +15.17 | 100.00% | 100.00% | - |
| arabic | primary contrast on a continuity model (secondary) | s2x - s2m | +0.00 | -2.75 to +2.74 | 100.00% | 100.00% | - |
| arabic | anchor | s2x - s2a | -1.00 | -5.50 to +3.50 | 100.00% | 100.00% | - |
| arabic | anchor | s2b - s2a | +1.00 | -2.76 to +4.98 | 100.00% | 100.00% | - |
| arabic | mismatched content | s2m - s2b | -2.00 | -5.22 to +1.00 | 100.00% | 100.00% | - |
| arabic | wrapper rebuild | s2h - s2xl | -0.50 | -2.26 to +1.25 | 100.00% | 100.00% | - |
| amharic | primary contrast on a continuity model (secondary) | s2x - s2b | -4.00 | -7.75 to -0.50 | 100.00% | 100.00% | - |
| amharic | primary contrast on a continuity model (secondary) | s2l - s2b | -4.00 | -7.77 to -0.25 | 100.00% | 100.00% | - |
| amharic | primary contrast on a continuity model (secondary) | s2xl - s2x | -1.25 | -3.50 to +1.00 | 100.00% | 100.00% | - |
| amharic | primary contrast on a continuity model (secondary) | s2x - s2m | -5.25 | -9.27 to -1.00 | 100.00% | 100.00% | - |
| amharic | anchor | s2x - s2a | +2.50 | -2.26 to +7.27 | 100.00% | 100.00% | - |
| amharic | anchor | s2b - s2a | +6.50 | +2.51 to +10.45 | 100.00% | 100.00% | - |
| amharic | mismatched content | s2m - s2b | +1.25 | -1.74 to +4.25 | 100.00% | 100.00% | - |
| amharic | wrapper rebuild | s2h - s2xl | -1.25 | -3.49 to +0.75 | 100.00% | 100.00% | - |
| hindi | primary contrast on a continuity model (secondary) | s2x - s2b | -0.50 | -2.74 to +1.75 | 100.00% | 100.00% | - |
| hindi | primary contrast on a continuity model (secondary) | s2l - s2b | -3.75 | -6.50 to -1.00 | 100.00% | 100.00% | - |
| hindi | primary contrast on a continuity model (secondary) | s2xl - s2x | +0.00 | -2.01 to +2.01 | 100.00% | 100.00% | - |
| hindi | primary contrast on a continuity model (secondary) | s2x - s2m | +0.25 | -2.25 to +2.74 | 100.00% | 100.00% | - |
| hindi | anchor | s2x - s2a | +2.75 | -0.76 to +6.47 | 100.00% | 100.00% | - |
| hindi | anchor | s2b - s2a | +3.25 | +0.00 to +6.52 | 100.00% | 100.00% | - |
| hindi | mismatched content | s2m - s2b | -0.75 | -3.26 to +1.75 | 100.00% | 100.00% | - |
| hindi | wrapper rebuild | s2h - s2xl | -0.25 | -2.26 to +1.75 | 100.00% | 100.00% | - |
| spanish | primary contrast on a continuity model (secondary) | s2x - s2b | +0.50 | -2.25 to +3.25 | 100.00% | 100.00% | - |
| spanish | primary contrast on a continuity model (secondary) | s2l - s2b | -2.75 | -6.00 to +0.50 | 100.00% | 100.00% | - |
| spanish | primary contrast on a continuity model (secondary) | s2xl - s2x | -1.25 | -4.47 to +1.75 | 100.00% | 100.00% | - |
| spanish | primary contrast on a continuity model (secondary) | s2x - s2m | -5.75 | -9.25 to -2.25 | 100.00% | 100.00% | - |
| spanish | anchor | s2x - s2a | +1.25 | -3.01 to +5.72 | 100.00% | 100.00% | - |
| spanish | anchor | s2b - s2a | +0.75 | -3.01 to +4.49 | 100.00% | 100.00% | - |
| spanish | mismatched content | s2m - s2b | +6.25 | +2.75 to +9.77 | 100.00% | 100.00% | - |
| spanish | wrapper rebuild | s2h - s2xl | -0.75 | -3.25 to +1.75 | 100.00% | 100.00% | - |

## 3. Direct drift comparison (continuity model)

s2h (the Study 1 uncited profile, byte for byte) on anthropic/claude-opus-4.6 with the Study 1 decoding, against the archived Study 1 C3 records of the same model and context (descriptive; protocol 1.2, CP1 reply Section 9 item 5). Accuracy in percent; item disagreement = share of items whose label differs.

| model | context | pairs | accuracy s2h | accuracy Study 1 C3 | difference | item disagreement |
|---|---|---|---|---|---|---|
| anthropic/claude-opus-4.6 | german | 400 | 55.50 | 55.25 | +0.25 | 1.25% |
| anthropic/claude-opus-4.6 | arabic | 400 | 51.75 | 52.00 | -0.25 | 1.25% |
| anthropic/claude-opus-4.6 | amharic | 400 | 48.50 | 48.25 | +0.25 | 1.50% |
| anthropic/claude-opus-4.6 | hindi | 400 | 38.50 | 39.25 | -0.75 | 1.75% |
| anthropic/claude-opus-4.6 | spanish | 400 | 53.25 | 53.50 | -0.25 | 2.75% |
