Existing data: the CuLEmo benchmark items (Belay et al., 2025) as archived for Study 1, 400 English rows per context, identity fixed by study1_manifest.json. Model responses do not exist before the research run.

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
