# Chapter 4 — Analysis Summary (factual)

This document reports what the numbers show. It contains no interpretation.

## 1. Coverage

- Models: 3 (Claude Opus 4.6, Gemini 3 Flash Preview, GPT-4o)
- Cultures: 6 (USA, Germany, UAE, Ethiopia, India, Mexico)
- Conditions: 4 (C1 no context, C2 country label, C3 cultural prompt, C4 cultural prompt + citations)
- Items per cell: 400 (paired by item index across the four conditions)
- Total API calls captured per model: 9,600 (24 cells × 400 items)

## 2. Aggregate accuracy by condition

Pooled across the 3 models and 6 cultures (n = 7,200 per condition):

- C1 (no context):                 52.3%
- C2 (country label):              51.7%
- C3 (cultural prompt):            53.8%
- C4 (cultural prompt + citations):53.4%

Highest aggregate accuracy: **C3** at 53.8%.
Lowest aggregate accuracy: **C2** at 51.7%.
Spread (highest − lowest): **2.1 percentage points**.

## 3. McNemar contrasts after Bonferroni correction

Aggregate (3 adjacent contrasts, Bonferroni n_tests = 3):

  - C1 vs C2: Bonferroni-adjusted p = 0.381; significant = no.
  - C2 vs C3: Bonferroni-adjusted p = <0.001; significant = yes.
  - C3 vs C4: Bonferroni-adjusted p = 0.317; significant = no.

(Per-culture and per-model contrasts are listed in statistical_tests.csv.)

## 4. Page's L ordered-trend test

  - aggregate: z = 1.609, p = 0.054, significant = no.

Per culture:
  - per-culture (USA): z = -1.410, p = 0.921, significant = no.
  - per-culture (Germany): z = 10.220, p = <0.001, significant = yes.
  - per-culture (UAE): z = 0.470, p = 0.319, significant = no.
  - per-culture (Ethiopia): z = -0.220, p = 0.587, significant = no.
  - per-culture (India): z = -0.690, p = 0.755, significant = no.
  - per-culture (Mexico): z = -4.430, p = 1.000, significant = no.

## 5. Largest and smallest C1→C4 culture improvement

C4 − C1 accuracy delta (averaged across the 3 models, percentage points):

- Germany: +21.9 pp
- UAE: +0.3 pp
- Ethiopia: -1.2 pp
- India: -1.6 pp
- USA: -2.5 pp
- Mexico: -10.3 pp

Largest improvement: **Germany** (+21.9 pp).
Smallest improvement: **Mexico** (-10.3 pp).

## 6. Model behaviour

C4 − C1 accuracy delta per model (averaged across the 6 cultures, percentage points):

- Claude Opus 4.6: +3.8 pp
- Gemini 3 Flash Preview: -2.5 pp
- GPT-4o: +2.0 pp

Sign of the C4 − C1 delta was consistent across models: mixed (not all the same sign).

Per-model Cochran's Q and Page's L results appear in statistical_tests.csv
under scope = `per-model (<model>)`.

## 7. Data-quality observations

- Out-of-vocabulary predictions (items where the model returned an emotion
  label outside the 6-class gold vocabulary; counted as incorrect):
  - Claude Opus 4.6: 0 of 9,600 (0.00%)
  - Gemini 3 Flash Preview: 0 of 9,600 (0.00%)
  - GPT-4o: 29 of 9,600 (0.30%)
- Total invalid items across all models: 29 of 28,800.
- No items were flagged as explicit refusals in the result files.
- Each result cell contained the full 400 items expected by the design.
- Item indices were used to align the four condition arrays for paired
  tests; no items were dropped from the paired analyses.

## 8. What could not be computed and why

The result files persist per-item prediction data but do not persist
per-call latency, retry counts, or wall-clock run timestamps. The
`run_metadata.csv` therefore reports:
- `run_start` / `run_end` approximated from file modification times,
- `retries`, `mean_latency_ms`, `platform_version` recorded as
  `not_recorded` because they were not written to disk by the data-collection
  run,
- `temperature = 0` and `max_tokens = 16` taken from run_experiment.py
  (the values used for every API call in this experiment).

## 9. Reproducibility

- Random seed for every bootstrap procedure (paired-difference 95% CIs and
  proportion CIs in Figure 1): **42**.
- Bootstrap resamples per CI: **10,000**.
- Paired bootstrap follows the project's existing convention
  (statistical_analysis.bootstrap_ci_diff).
- McNemar uses an exact binomial test when the number of discordant pairs
  is below 25, otherwise the continuity-corrected chi-squared form (the
  `statistic_name` column of statistical_tests.csv records which was used).
