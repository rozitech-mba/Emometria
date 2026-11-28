# Study 2 pre-registration (draft for OSF)

Status: DRAFT, written in Phase 1 from docs/STUDY2_PROTOCOL.md version 1.1 (sha256 `83d9b674ce745c453986450cfb1dd0dce1c76183989f591d743323c8f8360957`). Placeholders in double braces are filled at the freeze (CP1) and after registration (CP2). Registered in the name of the principal investigator, Rozi Qzamil.

## 1. Title

Component separation of cultural exposition and label cues in cultural prompts for LLM emotion inference (Study 2)

## 2. Description

Study 1 (Emometria 1.0.0; 6 contexts x 4 conditions x 3 models x 400 CuLEmo rows) found that adding a culturally enriched system prompt (C3) to a country label (C2) changed accuracy, but the C2 to C3 step changed cultural content, numerical label information, directives, length and message role at once. Study 2 separates these components under one fixed wrapper and one fixed message role.

Research question, stated positively: when cultural exposition and label cues are added separately and together, under one fixed wrapper and one fixed message role, what changes in the predictions and in the metrics, and does the pattern depend on the model?

Study 2 is a separate, fresh experiment. Every confirmatory contrast is computed among conditions run together within Study 2. The Study 1 archive is used only for a descriptive drift comparison.

## 3. Disclosures

- The Study 1 results are known to the investigator (manuscript version 2.9, 23 October 2026), including the per-context results for Germany and Mexico.
- An operational pilot was run before this registration on 20 synthetic scenarios (not CuLEmo rows), context Germany, all conditions, both models, to test request construction, parsing, provenance, retries and cost. Pilot records are ineligible for analysis and were not used to choose wording. Pilot report: docs/CHECKPOINT_2_REPORT.md at commit {{PILOT_COMMIT}}.
- The sentence partition was proposed by an automatic detector and the development agent, coded independently and blind by {{N_CODERS}} further coders, and decided by the investigator. Agreement with the approved partition (percent agreement and Cohen's kappa at the level wrapper, content, cue), quoted from docs/review/{{AGREEMENT_REPORT}}: {{AGREEMENT_FIGURES_VERBATIM}}.
- `audit_recovered.py`, the script that produced the manuscript's Study 1 numbers, was not available when Study 2 was built. Inference uses {{RESAMPLING_IMPLEMENTATION}} (sha256 {{RESAMPLING_SHA256}}), whose reproduction of the published Study 1 numbers is reported in analysis_study2/STUDY1_REPRODUCTION.md; accepted by the investigator at CP1 with the tolerance {{REPRODUCTION_TOLERANCE}}.

## 4. Hypotheses (competing scenarios)

No single result is expected. The following scenarios compete; the patterns that would support each are fixed in advance (protocol Section 4.6).

| scenario | pattern that would support it |
|---|---|
| Matched cultural content helps | S2-X minus S2-B positive with an interval excluding zero, balanced accuracy not falling, and S2-X minus S2-M positive with an interval excluding zero |
| Added exposition helps irrespective of cultural match | S2-X minus S2-B and S2-M minus S2-B both positive, S2-X minus S2-M interval spans zero (consistent with a length or framing effect; not evidence for culture-specific content) |
| Cues account for most of the change | S2-L minus S2-B close to S2-XL minus S2-B; S2-X minus S2-B near zero; majority-label share rises mainly where cues are present |
| Content and cues interact | interaction interval excludes zero |
| Model-dependent | the above patterns differ by model |
| Nothing detectable | all primary intervals span zero (reported as such; not an equivalence claim) |

A non-significant contrast is never reported as evidence of no effect.

## 5. Design plan

Study type: experiment with large language models; within-item design (every item is presented under every condition).

Blinding: not applicable to model responses; the analysis code and its tests are frozen at tag {{CODE_TAG}} before the first research call.

Conditions (protocol Section 3.3): each context has one fixed template, slot order wrapper opening, bridge (open), content, cues, bridge (close), wrapper closing, all in the system message. The user message is identical in every condition and identical to Study 1 condition 3.

| id | code | content |
|---|---|---|
| S2-A | s2a | wrapper without country identification (anchor) |
| S2-B | s2b | wrapper with country identification (matched base) |
| S2-X | s2x | wrapper, bridge, cultural content without cues |
| S2-L | s2l | wrapper, bridge, label cues without content |
| S2-XL | s2xl | wrapper, bridge, content and cues |
| S2-M | s2m | wrapper and bridge of the target context, content of another context under the fixed rotation (Germany receives the UAE content, the UAE the Ethiopian, Ethiopia the Indian, India the Mexican, Mexico the German); five cue contexts only |
| S2-H | s2h | the Study 1 condition 3 system prompt, unmodified |

Prompt files and hashes: prompts/study2/PROMPT_MANIFEST.json (sha256 {{PROMPT_MANIFEST_SHA256}}), decisions file prompts/study2/decisions.yaml (sha256 {{DECISIONS_SHA256}}). Per-file hashes: {{PROMPT_HASH_TABLE}}.

Contexts: Germany, UAE, Ethiopia, India, Mexico (all seven conditions); the USA runs S2-A, S2-B and S2-X only if its approved partition contains no cue sentence ({{USA_SCOPE}}).

Models: {{MODEL_1_ID}} via {{MODEL_1_PATH}} and {{MODEL_2_ID}} via {{MODEL_2_PATH}}, from two provider families, frozen on {{FREEZE_DATE}}. Continuity run: {{CONTINUITY_DECISION}} ({{CONTINUITY_MODEL_ID}}).

Decoding: temperature 0 and one output limit per model, identical across conditions, never changed during a run: {{DECODING_TABLE}}.

Replicates: replicate 1 of every condition is the primary data. Replicate 2 of S2-B, S2-X, S2-L and S2-XL in the five cue contexts feeds the stability analysis only. Replicates are never pooled as additional items.

Execution: calls are interleaved by item; for each item, all conditions are issued in an order shuffled with a seed derived from sha256 of `study_id|model_id|context|replicate`, recorded in the run manifest.

## 6. Sampling plan

Existing data: the CuLEmo benchmark items (Belay et al., 2025) as archived for Study 1, 400 English rows per context, identity fixed by study1_manifest.json (sha256 {{STUDY1_MANIFEST_SHA256}}). Model responses do not exist before the research run.

Volume per model: replicate 1 = 5 x 7 x 400 + 3 x 400 = 15,200 calls; replicate 2 = 5 x 4 x 400 = 8,000 calls; continuity run 15,200 calls if included.

Sample size rationale: fixed by the benchmark (400 rows per context). The sensitivity analysis (analysis_study2/SENSITIVITY.md) reports the smallest paired differences detectable with 80 percent power at alpha 0.05 / 4 under stated discordance scenarios: {{SENSITIVITY_SUMMARY}}.

Stopping rule: every cell is run to completion once. No cell is re-run to rescue a result. Runs pause (and resume through the manifest-verified path only) on 5 consecutive transport failures, more than 10 percent invalid responses in the first 50 items of a cell, running cost at 90 percent of the ceiling ({{BUDGET_CEILING}} USD), or a provider model string that differs from the requested identifier. A cell that cannot be completed is reported as incomplete.

## 7. Variables

Manipulated: the condition (seven levels), within each context and model.

Measured: the predicted label (the Study 1 normalisation of the raw response: lower case, strip, strip punctuation from both ends, first word), validity (one of anger, fear, sadness, joy, guilt, neutral), correctness against the gold label. Provenance per call: redacted request, raw response text, provider identifiers, usage, timestamps, retries, decoding, prompt and code hashes.

Indices: accuracy; balanced accuracy and macro-F1 over the six fixed labels; share of predictions equal to the context's majority gold label; precision and recall per label; confusion tables; transitions between conditions (gains, losses, label changes).

## 8. Analysis plan

Unit: the scenario cluster (exact question string after trimming outer whitespace); all conditions, models and replicates of a cluster stay together.

Primary confirmatory family, per context and per model, replicate 1, accuracy, two-sided, Bonferroni over four contrasts: S2-X minus S2-B; S2-L minus S2-B; S2-XL minus S2-X; S2-X minus S2-M. Inference: percentile cluster bootstrap (10,000 resamples, seed 42) for intervals, reported at 95 percent and at the family-adjusted level, and cluster-swap permutation (19,999 assignments, plus-one correction) for p-values.

Secondary estimands (cluster-bootstrap intervals, no p-values): the interaction (S2-XL minus S2-L) minus (S2-X minus S2-B) with all four conditions kept together per cluster; anchors S2-X minus S2-A and S2-B minus S2-A; S2-M minus S2-B; balanced accuracy, macro-F1, majority-label share and transitions for every contrast; stability between replicates (item agreement, accuracy spread); wrapper rebuild S2-H minus S2-XL; drift of S2-H against the archived Study 1 condition 3 for the same model string (descriptive). Results pooled across contexts are exploratory.

Inference criteria: an interval that excludes zero is reported as such; for the primary family the Bonferroni-adjusted p-value and the family-adjusted interval are reported next to the unadjusted ones.

Data exclusion: none. Invalid outputs count as incorrect and as false negatives of the gold class; they are never dropped or re-run. Pilot, dry-run and synthetic records are refused by the analysis code.

Missing data: transport failures are retried (three attempts, then one end-of-cell pass with the same settings). Primary estimates use items with a recorded response in every condition of the contrast; a sensitivity line counts missing as incorrect; the missing count is reported per cell. A cell with more than 4 missing items is completed for those items through the resume path before analysis, within the ceiling.

## 9. Deviations and versions

Code identity: Emometria {{VERSION}} at tag {{CODE_TAG}}, commit {{COMMIT_HASH}}. Any code change after the freeze produces a new release candidate with its own hash; affected cells are re-run in full and the change is recorded in docs/DEVIATIONS.md with its timestamp and reason. Prompt wording does not change after the freeze. Results are reported whatever they show.

## 10. What Study 2 will not claim

No claim about the model's internal mechanism; no claim about cultural understanding as a construct; no generalisation to untested contexts, prompts or models; no description of benchmark subsets as representative populations; no claim that the absence of detected cues proves the absence of leakage; no claim that the mismatched-content control isolates cultural knowledge completely (it holds the wrapper and the amount of exposition comparable, and the visible mismatch between country and content is part of that condition).

## 11. Registration record

URL {{OSF_URL}}; DOI {{OSF_DOI}}; timestamp {{OSF_TIMESTAMP_UTC}}.
