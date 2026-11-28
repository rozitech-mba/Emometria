Study 1 (Emometria 1.0.0; 6 contexts x 4 conditions x 3 models x 400 CuLEmo rows) found that adding a culturally enriched system prompt (C3) to a country label (C2) changed accuracy, but the C2 to C3 step changed cultural content, numerical label information, directives, length and message role at once. Study 2 separates these components under one fixed wrapper and one fixed message role.

Research question: when cultural exposition and label cues are added separately and together, under one fixed wrapper and one fixed message role, what changes in the predictions and in the metrics, and does the pattern depend on the model?

Study 2 is a separate, fresh experiment. Every confirmatory contrast is computed among conditions run together within Study 2. The Study 1 archive is used only for a descriptive drift comparison.

- The Study 1 results are known to the investigator (manuscript version 2.9, 23 October 2026), including the per-context results for Germany and Mexico.
- An operational pilot was run before this registration on 20 synthetic scenarios (not CuLEmo rows), context Germany, all conditions, six models (four kept), to test request construction, parsing, provenance, retries, reasoning-token behaviour and cost. Pilot records are ineligible for analysis and were not used to choose wording. Pilot report: docs/CHECKPOINT_2_REPORT.md.
- The sentence partition was proposed by an automatic detector and the development agent and decided by the investigator at Checkpoint 1 (two units changed from the proposal). Two blind codings were made before the decision: one by a model-assisted advisor on its own segmentation of 221 units, before any proposal existed; one by Codex from the unit list, under the definitions of protocol version 1.1. The line of protocol Section 3.2 was fixed afterwards, at Checkpoint 1. Agreement at the level wrapper, content, cue on the 221 sentence units, quoted from docs/review/PARTITION_AGREEMENT.md:

| pair | units compared | percent agreement | Cohen's kappa |
|---|---|---|---|
| advisor vs approved | 221 | 100.0 | 1.000 |
| Codex vs approved | 221 | 100.0 | 1.000 |
| advisor vs Codex | 221 | 100.0 | 1.000 |
| automatic proposal vs approved | 221 | 99.1 | 0.973 |

- The script that produced the manuscript's Study 1 intervals (`audit_recovered.py`) was not preserved. Inference uses `tools/study1_reference.py` (sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`), which follows the method as the manuscript describes it. On the Study 1 archive it reproduces every published point estimate and count exactly, the published interval bounds to within 0.11 percentage points, and the pooled permutation p-value as 0.0050 against the published 0.0040 (analysis_study2/STUDY1_REPRODUCTION.md). No seed was searched. Study 2 uses this implementation only.
