# Results overview

This overview reports the results of Study 1 (the MBA dissertation) as released with Emometria 1.0.0, and that is its purpose; the results of Study 2 and Study 2b are in `analysis_study2/` (see `README.md`).

This is a careful, factual summary of what the released numbers show. It is deliberately conservative: it reports the measured values and avoids interpretation. The interpretation (what these patterns mean, and why) belongs to the dissertation. For the authoritative figures and the full analysis, see `dissertation_ch4_export/` (especially [`analysis_summary.md`](../dissertation_ch4_export/analysis_summary.md) and the figures) and the dissertation itself.

The numbers below are reproduced from `dissertation_ch4_export/analysis_summary.md`, which states explicitly that it reports what the numbers show and contains no interpretation.

## The headline: small and non-monotonic, not a uniform improvement

Pooled across the three models and six cultures (n = 7,200 paired items per condition):

| Condition | Aggregate accuracy |
| --- | --- |
| C1: No Context | 52.3% |
| C2: Country Label | 51.7% |
| C3: Cultural Prompt | 53.8% |
| C4: Cited Cultural Prompt | 53.4% |

The highest aggregate accuracy is **C3 (53.8%)**; the lowest is **C2 (51.7%)**. The spread between highest and lowest is **2.1 percentage points**. Accuracy does not rise steadily from C1 to C4: it dips at C2, peaks at C3, and falls back slightly at C4. The aggregate effect of added cultural context is therefore **small and non-monotonic**, not a uniform improvement.

The aggregate ordered-trend test (Page's L) is **not significant** (z = 1.609, p = 0.054). Of the three adjacent-condition McNemar contrasts (Bonferroni-corrected), only **C2 → C3** is significant; C1 → C2 and C3 → C4 are not.

## Results vary by culture

The C4 − C1 accuracy change (averaged across the three models) differs sharply across cultures:

| Culture | C4 − C1 (percentage points) |
| --- | ---: |
| Germany | +21.9 |
| UAE | +0.3 |
| Ethiopia | −1.2 |
| India | −1.6 |
| USA | −2.5 |
| Mexico | −10.3 |

**Germany** is the notably higher-performing case: it shows a large gain from added cultural context (+21.9 pp), and it is the **only** culture whose ordered-trend test is significant (Page's L z = 10.220, p < 0.001). Every other culture's trend test is non-significant, and several cultures show a *decline* as context deepens, **Mexico** most strongly (−10.3 pp). The effect of cultural context is thus culture-dependent, not general.

## Results vary by model

The C4 − C1 change (averaged across the six cultures) also differs by model:

| Model | C4 − C1 (percentage points) |
| --- | ---: |
| Claude Opus 4.6 | +3.8 |
| GPT-4o | +2.0 |
| Gemini 3 Flash Preview | −2.5 |

The sign of the C4 − C1 change is **mixed** across models, not all in the same direction. The effect is therefore **architecture-dependent**: the same manipulation helps two models slightly and hurts the third.

## The citation condition (C4) showed no epistemic-anchoring effect

Moving from C3 (rich cultural prompt) to C4 (the same prompt with inline academic citations) did **not** produce a significant change in accuracy: the C3 → C4 McNemar contrast is non-significant after Bonferroni correction, and aggregate accuracy is slightly lower at C4 (53.4%) than at C3 (53.8%). Adding citations to the cultural claims did not anchor the models toward better performance.

## Data quality

- Out-of-vocabulary predictions (counted as incorrect): Claude Opus 4.6: 0 of 9,600; Gemini 3 Flash Preview: 0 of 9,600; GPT-4o: 29 of 9,600 (0.30%). Total invalid: 29 of 28,800.
- No items were flagged as explicit refusals.
- Every result cell contained the full 400 items expected by the design; no items were dropped from the paired analyses.

## Figures

The six consolidated Chapter 4 figures are in [`dissertation_ch4_export/figures/`](../dissertation_ch4_export/figures/), with captions in [`figure_captions.txt`](../dissertation_ch4_export/figure_captions.txt):

1. `fig1_accuracy_by_condition.png`: aggregate accuracy per condition, with bootstrap CIs.
2. `fig2_accuracy_by_culture_condition.png`: accuracy heatmap, culture × condition.
3. `fig3_ordered_trend.png`: per-culture accuracy across the four ordered conditions.
4. `fig4_model_comparison.png`: accuracy per model per condition.
5. `fig5_delta_heatmap.png`: C4 − C1 change per culture × model.
6. `fig6_error_severity.png`: severity composition of errors per condition.

## A note on overclaiming

These results are specific to the CuLEmo items, the six cultures, the four conditions, and the three models studied. They show that richer cultural context produces, in aggregate, a small and non-monotonic change: strongly positive for one culture (Germany), negative for others (notably Mexico), and mixed across models. They do **not** support a general claim that cultural context improves AI emotion inference, nor any claim about model superiority or cultural universality. For the full results, the per-cell tables, and the interpretation, consult `dissertation_ch4_export/` and the dissertation.
