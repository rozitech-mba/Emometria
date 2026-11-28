# Study 2 pre-registration (text for OSF)

Written from docs/STUDY2_PROTOCOL.md version 1.2 (sha256 `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df`) and docs/STUDY2_FREEZE.md. Registered in the name of the principal investigator, Rozi Qzamil. Placeholders in double braces are filled after the freeze tag (commit hash) and after registration (URL, DOI, timestamp).

## 1. Title

Component separation of cultural exposition and label cues in cultural prompts for LLM emotion inference (Study 2)

## 2. Description

Study 1 (Emometria 1.0.0; 6 contexts x 4 conditions x 3 models x 400 CuLEmo rows) found that adding a culturally enriched system prompt (C3) to a country label (C2) changed accuracy, but the C2 to C3 step changed cultural content, numerical label information, directives, length and message role at once. Study 2 separates these components under one fixed wrapper and one fixed message role.

Research question: when cultural exposition and label cues are added separately and together, under one fixed wrapper and one fixed message role, what changes in the predictions and in the metrics, and does the pattern depend on the model?

Study 2 is a separate, fresh experiment. Every confirmatory contrast is computed among conditions run together within Study 2. The Study 1 archive is used only for a descriptive drift comparison.

## 3. Disclosures

- The Study 1 results are known to the investigator (manuscript version 2.9, 23 October 2026), including the per-context results for Germany and Mexico.
- An operational pilot was run before this registration on 20 synthetic scenarios (not CuLEmo rows), context Germany, all conditions, six models (four kept), to test request construction, parsing, provenance, retries, reasoning-token behaviour and cost. Pilot records are ineligible for analysis and were not used to choose wording. Pilot report: docs/CHECKPOINT_2_REPORT.md.
- The sentence partition was proposed by an automatic detector and the development agent and decided by the investigator at Checkpoint 1. Two blind codings were made, each without knowledge of the automatic proposal and of the other coding: one by a model-assisted advisor, on its own segmentation of 221 units, before any proposal existed; one by Codex, from the unit list, under the definitions of protocol version 1.1. Order of events: the advisor, after seeing the automatic proposal, drafted the partition decisions and the rule of protocol Section 3.2 for the investigator; the Codex coding was made after that draft and without access to it; the partition decisions of the draft were not changed after the Codex coding (the only later addition was the rule that the 30 heading units are left out of the agreement figures); the investigator issued the decisions at Checkpoint 1 with both codings in hand. Agreement is computed at the level wrapper, content, cue on the 221 sentence units (docs/review/PARTITION_AGREEMENT.md), and the figures are not equally informative:
  - Independent evidence: the two blind coders (advisor and Codex) agreed with each other on all 221 sentence units (100.0 percent, Cohen's kappa 1.000).
  - Codex against the approved partition: 221 of 221 (100.0 percent, kappa 1.000).
  - Not independent: the advisor against the approved partition, 221 of 221 (100.0 percent, kappa 1.000). The investigator's decisions were taken with the advisor's coding known and follow it, so this agreement is not independent evidence.
  - The automatic proposal against the approved partition: 219 of 221 (99.1 percent, kappa 0.973). It differed on two units, ET-43 and MX-14, which the detector flagged as directives and which were approved as content under protocol Section 3.2 (reading guidance that follows from the described communication style; listed in prompts/study2/BOUNDARY_SENTENCES.md).
- The script that produced the manuscript's Study 1 intervals (`audit_recovered.py`) was not preserved. Inference uses `tools/study1_reference.py` (sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`), which follows the method as the manuscript describes it. On the Study 1 archive it reproduces every published point estimate and count exactly, the published interval bounds to within 0.11 percentage points, and the pooled permutation p-value as 0.0050 against the published 0.0040 (analysis_study2/STUDY1_REPRODUCTION.md). No seed was searched. Study 2 uses this implementation only.
- The advisor and the development agent are AI systems (Anthropic Claude models); Codex is an OpenAI system. Three of the four models under test (claude-sonnet-4-6, anthropic/claude-opus-4.6, claude-sonnet-5-5) belong to the same provider family as the advisor and the development agent. Every decision recorded as the investigator's was taken by the investigator.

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

Study type: experiment with large language models; within-item design (every item is presented under every condition of its context).

Conditions (protocol Section 3.3). Each context has one template, slot order: wrapper opening, opening bridge, content, cues, closing bridge, all in the system message; the bridges are present only where a slot is filled. The user message is identical in every condition and identical to Study 1 condition 3.

| id | code | content |
|---|---|---|
| S2-A | s2a | wrapper without country identification (anchor) |
| S2-B | s2b | wrapper with country identification (matched base) |
| S2-X | s2x | wrapper, bridges, cultural content without cues |
| S2-L | s2l | wrapper, bridges, label cues without content |
| S2-XL | s2xl | wrapper, bridges, content and cues |
| S2-M | s2m | the target context's wrapper and bridges with another context's approved content, verbatim, under the fixed rotation (Germany receives the UAE content, the UAE the Ethiopian, Ethiopia the Indian, India the Mexican, Mexico the German); five cue contexts only |
| S2-H | s2h | the Study 1 condition 3 system prompt, unmodified |

Prompt files: built from prompts/study2/decisions.yaml (sha256 `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8`); manifest prompts/study2/PROMPT_MANIFEST.json (sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`); the sha256 of each of the 38 files is listed in docs/STUDY2_FREEZE.md. Cue dose per context: prompts/study2/CUE_DOSE.md. Boundary sentences: prompts/study2/BOUNDARY_SENTENCES.md.

Contexts: Germany, UAE, Ethiopia, India, Mexico (all seven conditions); the USA runs S2-A, S2-B and S2-X only, because its approved partition contains no cue sentence.

Models, roles and decoding (protocol Sections 3.5 and 3.6; frozen 28 November 2026):

| role | model | path | sampling | output limit | reasoning | API version |
|---|---|---|---|---|---|---|
| confirmatory | claude-sonnet-4-6 | Anthropic API | temperature 0 | 16 | thinking parameter omitted | 2023-06-01 |
| confirmatory | google/gemini-4-neon | OpenRouter | temperature 0 | 2048 | effort low; reasoning cannot be disabled on Gemini 4, reasoning tokens are billed and recorded per call | |
| continuity | anthropic/claude-opus-4.6 | OpenRouter | temperature 0 | 16 | not sent | |
| generalisation | claude-sonnet-5-5 | Anthropic API | provider default, no sampling parameter sent | 16 | thinking off ({type: between_tools}) | as sent by the pinned SDK (2026-10-21) |

Pilot outcome under the rules fixed before the pilot (docs/STUDY2_FREEZE.md). Reasoning cannot be disabled on Gemini 4: with reasoning effort none, google/gemini-4-neon, its reserve google/gemini-4-hydrogen and the planned second generalisation model openai/gpt-6.2-sol each returned HTTP 400 with the response body `{"error":{"message":"Reasoning is mandatory for this endpoint and cannot be disabled.","code":400,"metadata":{"provider_name":null}}}`. Gemini 4 Hydrogen was dropped as reserve and openai/gpt-6.2-sol was dropped and not replaced (protocol 1.2 Section 3.5); the generalisation arm has one model, claude-sonnet-5-5. Gemini 4 Neon runs at the smallest documented reasoning level (low); the rule's probe gave an output limit of 512 tokens, which the investigator raised to 2048 before registration because one pilot call used 488 of 512 and a reply cut off by the limit is scored invalid. The repeated pilot at 2048 (140 calls) ended every call with finish reason stop and a valid label (output tokens 63 to 868, mean 191). The two confirmatory models are therefore not identically configured: claude-sonnet-4-6 runs without reasoning and with a 16-token limit; google/gemini-4-neon runs with reasoning at effort low (billed and recorded per call) and with a 2048-token limit. Replies that end on the output limit are counted per model, context and condition and stay invalid, as Section 4.1 of the protocol says.

Two decoding regimes, and why. Temperature 0 is the registered decoding of the primary family: it removes sampling variation as far as each provider allows and links Study 2 to Study 1 like for like; replicate 2 measures how repeatable each model's answers are in practice. On 28 November 2026 the newest models of two provider families no longer accept a temperature setting (Anthropic models from Claude 4.7 on; every current OpenAI text model on the provider path used here). They run as generalisation models at the provider default, with no sampling parameter sent, and are reported as secondary; they never enter the primary family, so two decoding regimes are never mixed in one inferential family. The continuity model is the Study 1 model of the manuscript's Claude copy, with the Study 1 decoding.

Replicates: replicate 1 of every condition is the primary data. Replicate 2 of S2-B, S2-X, S2-L and S2-XL in the five cue contexts feeds the stability analysis only (confirmatory and generalisation models). Replicates are never pooled as additional items. The continuity model runs replicate 1 only.

Execution: calls are interleaved by item; for each item, all conditions are issued in an order shuffled with a seed derived from sha256 of `study_id|model_id|context|replicate`, recorded in the run manifest. Stage 1: the confirmatory pair; stage 2, after stage 1: the continuity and generalisation models.

## 6. Sampling plan

Existing data: the CuLEmo benchmark items (Belay et al., 2025) as archived for Study 1, 400 English rows per context, identity fixed by study1_manifest.json. Model responses do not exist before the research run.

Volume: 15,200 calls in replicate 1 and 8,000 in replicate 2 per confirmatory or generalisation model (three models); 15,200 calls for the continuity model; 84,800 calls in total.

Sample size rationale: fixed by the benchmark (400 rows per context). The sensitivity analysis (analysis_study2/SENSITIVITY.md) shows that per cell the design detects paired accuracy differences of about 5.3 to 9.1 percentage points with 80 percent power at alpha 0.05 / 4, for discordance between 0.10 and 0.30.

Stopping rule: every cell is run to completion once; no cell is re-run to rescue a result. Runs pause, and resume only through the manifest-verified path, on 5 consecutive transport failures, more than 10 percent invalid responses in the first 50 items of a cell, running cost at 90 percent of the model's ceiling, or a provider model string that differs from the requested identifier. Budget: 400 USD in total. Per-model ceilings (set by the investigator at Checkpoint 2; each run pauses at 90 percent of its model's ceiling): claude-sonnet-4-6 42 USD, google/gemini-4-neon 170 USD, anthropic/claude-opus-4.6 84 USD, claude-sonnet-5-5 25 USD (sum 321 USD). A cell that cannot be completed is reported as incomplete.

## 7. Variables

Manipulated: the condition, within each context and model.

Measured: the predicted label (the Study 1 normalisation of the raw response: lower case, strip, strip punctuation from both ends, first word), validity (one of anger, fear, sadness, joy, guilt, neutral), correctness against the gold label; reasoning tokens billed per call. Provenance per call: redacted request, raw response text, provider identifiers, usage, timestamps, retries, decoding, prompt and code hashes.

Indices: accuracy; balanced accuracy and macro-F1 over the six fixed labels, dividing by six in every sample and bootstrap draw (a label without gold support contributes 0); the share of neutral predictions (neutral is the majority gold label in every context); precision and recall per label; confusion tables; transitions between conditions.

## 8. Analysis plan

Unit: the scenario cluster (exact question string after trimming outer whitespace); all conditions, models and replicates of a cluster stay together.

Primary confirmatory family, per cue context (Germany, UAE, Ethiopia, India, Mexico) and per confirmatory model, replicate 1, accuracy, two-sided, Bonferroni over four contrasts: S2-X minus S2-B; S2-L minus S2-B; S2-XL minus S2-X; S2-X minus S2-M. Inference: percentile cluster bootstrap (10,000 resamples, seed 42) for intervals, reported at 95 percent and at the family-adjusted level, and cluster-swap permutation (19,999 assignments, plus-one correction) for p-values, implemented in tools/study1_reference.py.

Secondary estimands (cluster-bootstrap intervals, no p-values): the interaction (S2-XL minus S2-L) minus (S2-X minus S2-B) with all four conditions kept together per cluster; anchors S2-X minus S2-A and S2-B minus S2-A; S2-M minus S2-B; balanced accuracy, macro-F1, neutral share and transitions for every contrast; stability between replicates (item agreement, accuracy spread); wrapper rebuild S2-H minus S2-XL; drift of S2-H against the archived Study 1 condition 3 (descriptive; for the continuity model the direct comparison with its own archived records); the USA content check (S2-X minus S2-B and the anchors); the four primary contrasts and every estimand above on the generalisation and continuity models, in their own tables (for generalisation models the replicate agreement is reported first); the cue dose next to every contrast that involves cues. Results pooled across contexts are exploratory.

Inference criteria: an interval that excludes zero is reported as such; for the primary family the Bonferroni-adjusted p-value and the family-adjusted interval are reported next to the unadjusted ones.

Data exclusion: none. Invalid outputs count as incorrect and as false negatives of the gold class; they are never dropped or re-run. Pilot, dry-run and synthetic records are refused by the analysis code.

Missing data: transport failures are retried (three attempts, then one end-of-cell pass with the same settings). The expected items of a cell are its 400 archived rows; missing is counted against them. Primary estimates use items with a recorded response in every condition of the contrast; a sensitivity line counts missing as incorrect. A cell with more than 4 missing items is completed for those items through the resume path before analysis, within the ceiling, and the analysis refuses it until that pass is recorded.

## 9. Deviations and versions

Code identity: Emometria 1.1.0-rc5 at tag v1.1.0-rc5, commit id `cf77fbce8c0e483fc2b353b3a98e48f3f267f589`, tree id `0c42aa3a558f11b92dd5b9dee14b93ed994b282a`. Earlier release candidates before registration: 1.1.0-rc1 (`b99cc7ec4b898e682be0933334ea8dee153e6c38`), 1.1.0-rc2 (`b0910233d668f2d2cce4fbd9062e1d6b558f3a3f`), 1.1.0-rc3 (`6aa64905f81097808621d2cecb29ad46ed536163`) and 1.1.0-rc4 (`8e98aa20cc802a881d58b44c111c68f607cd93d7`); the changes are recorded in docs/DEVIATIONS.md (pilot cost rule; application of the pilot rules; pilot reporting tool; Gemini 4 Neon output limit 2048 and the count of output-limit stops). From tag v1.1.0-rc5 on, the repository history is never rewritten (no rebase, amend, squash or force push); the public repository was empty when Study 2 was frozen, and the local history is published unchanged.

## 10. What Study 2 will not claim

No claim about the model's internal mechanism; no claim about cultural understanding as a construct; no generalisation to untested contexts, prompts or models; no description of benchmark subsets as representative populations; no claim that the absence of detected cues proves the absence of leakage; no claim that the mismatched-content control isolates cultural knowledge completely (it holds the wrapper and the amount of exposition comparable, and the visible mismatch between country and content is part of that condition).

## 11. Registration record

Registered on OSF on 28 November 2026, in the name of Rozi Qzamil only. URL https://osf.io/hetk3; DOI 10.17605/OSF.IO/HETK3 (https://doi.org/10.17605/OSF.IO/HETK3); licence CC-By Attribution 4.0 International. OSF shows the date only; the registration was submitted at about 16:24 UTC and was public by about 16:33 UTC (approximate times, as reported by the investigator).

The registered text is this file as it stood before this section was filled in: sha256 `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7`, commit `299a45f`. Sections 1 to 10 are unchanged since; only this record was added afterwards.

OSF no longer has projects, and its current preregistration form has different fields from the 24 field files in docs/osf_packet/. The form was filled from the text of docs/STUDY2_PREREGISTRATION.md (sha256 `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7`, commit `299a45f`), which is attached to the registration as the full text. The 24 field files were not submitted and are not the registered text.

Files attached to the registration:

| attached file | repository path | sha256 at registration |
|---|---|---|
| STUDY2_PREREGISTRATION.md | `docs/STUDY2_PREREGISTRATION.md` | `dd50ebdf748f290e00c98196421eec2a0b8ff1fc1185980a8d8c84b314b272c7` |
| STUDY2_PROTOCOL.md | `docs/STUDY2_PROTOCOL.md` | `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df` |
| STUDY2_FREEZE.md | `docs/STUDY2_FREEZE.md` | `061270fc9a8847a60c2aa2cd4e436881683f5db70ffefd4b5712dd0a0b995e43` |
| decisions.yaml | `prompts/study2/decisions.yaml` | `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8` |
| PROMPT_MANIFEST.json | `prompts/study2/PROMPT_MANIFEST.json` | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |
| study2_prompts_and_partition.zip | `docs/osf_packet/study2_prompts_and_partition.zip (not in git)` | `6ff201d8c8bf76a7867bdac53c905d97c72b27af34cc0ebed41a3cb3fa85009e` |

