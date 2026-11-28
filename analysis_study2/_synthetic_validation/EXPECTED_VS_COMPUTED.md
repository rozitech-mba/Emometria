# Synthetic validation of the Study 2 estimators

Exact accuracies are built into synthetic records (item i is correct in a condition when i is below that condition's threshold; 400 items). Case A has main effects and no interaction, case B an interaction of +0.10, case C ten transport failures in s2x (pairwise-complete estimate on 390 items, cell accuracy on the 390 recorded responses, sensitivity line with missing counted as incorrect). These records never pass through the file loader, which refuses synthetic data. Resampling used: 10000 bootstrap resamples, 19999 permutation assignments, seed 42.

| case | quantity | expected | computed | match |
|---|---|---|---|---|
| A_main_effects_no_interaction | s2x - s2b | 0.100000 | 0.100000 | yes |
| A_main_effects_no_interaction | s2l - s2b | 0.050000 | 0.050000 | yes |
| A_main_effects_no_interaction | s2xl - s2x | 0.050000 | 0.050000 | yes |
| A_main_effects_no_interaction | s2x - s2m | 0.075000 | 0.075000 | yes |
| A_main_effects_no_interaction | s2x - s2a | 0.150000 | 0.150000 | yes |
| A_main_effects_no_interaction | s2b - s2a | 0.050000 | 0.050000 | yes |
| A_main_effects_no_interaction | s2m - s2b | 0.025000 | 0.025000 | yes |
| A_main_effects_no_interaction | s2h - s2xl | -0.025000 | -0.025000 | yes |
| A_main_effects_no_interaction | interaction | 0.000000 | 0.000000 | yes |
| B_interaction | s2x - s2b | 0.100000 | 0.100000 | yes |
| B_interaction | s2l - s2b | 0.050000 | 0.050000 | yes |
| B_interaction | s2xl - s2x | 0.150000 | 0.150000 | yes |
| B_interaction | s2x - s2m | 0.075000 | 0.075000 | yes |
| B_interaction | interaction | 0.100000 | 0.100000 | yes |
| C_missing_items | s2x - s2b | 0.102564 | 0.102564 | yes |
| C_missing_items | s2x - s2b (missing as incorrect) | 0.075000 | 0.075000 | yes |
| C_missing_items | s2x - s2b n_pairs | 390.000000 | 390.000000 | yes |
| C_missing_items | interaction | 0.000000 | 0.000000 | yes |
| C_missing_items | s2x n_missing | 10.000000 | 10.000000 | yes |
| C_missing_items | s2x accuracy on recorded responses | 0.589744 | 0.589744 | yes |
