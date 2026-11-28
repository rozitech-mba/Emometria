# Study 2b pre-registration (text for OSF)

Written from docs/STUDY2B_PROTOCOL.md version 1.0 (sha256 `83eb8d240eb18d6f2389e35c3c7de553f8c0d597ec49d7134f1b8259cf0d7700`) and docs/STUDY2B_FREEZE.md. Registered in the name of the principal investigator, Rozi Qzamil. Study 2b extends Study 2 (OSF registration DOI 10.17605/OSF.IO/HETK3; Study 2 protocol version 1.2, sha256 `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df`). It is a separate study with its own registration, made before any of its data exist. Everything this text does not state is as in the Study 2 protocol and registration. Placeholders in double braces are filled after registration (URL, DOI, timestamp) and after the PI sets the ceilings.

## 1. Title

Component separation of cultural exposition and label cues in cultural prompts for LLM emotion inference: flagship reasoning models of three provider families (Study 2b)

## 2. Description

Study 2 separates the components of a culturally enriched system prompt (cultural exposition, label cues, a fixed wrapper, one message role) and registers temperature 0 as the decoding of its primary family. Its pilot showed that the newest models of all three provider families cannot run without reasoning and that two of the families no longer accept a temperature setting; under the rules fixed before that pilot, Study 2 contains no OpenAI model and no model of the highest tier. Study 2b asks the same four questions on the most capable generally available model of each family, in the only regime those models offer: reasoning at the smallest level the provider documents.

Research question: when cultural exposition and label cues are added separately and together, under one fixed wrapper and one fixed message role, what changes in the predictions and in the metrics of flagship reasoning models, and does the pattern depend on the model?

Every confirmatory contrast is computed among conditions run together within Study 2b. Comparisons with the models of Study 2 are descriptive. A difference between the two sets cannot be attributed to reasoning, because model generation, provider, sampling and output limit differ as well.

## 3. Disclosures and timing

- Timing (protocol Section 3.5). Study 2b is registered while the data collection of Study 2 is in progress. No outcome of Study 2 (no accuracy figure, contrast or table) has been computed or inspected by anyone before this registration; the analysis of Study 2 starts only after this registration is recorded. The research run of Study 2b starts after the data collection of Study 2 is complete, so that the two runs never compete for provider capacity.
- The Study 1 results are known to the investigator (manuscript version 2.9, 23 October 2026), as disclosed for Study 2.
- An operational pilot was run before this registration on the 20 synthetic scenarios of the Study 2 pilot (not CuLEmo rows), context Germany, all seven conditions, replicate 1, for the three first-choice models, to apply the output-limit rule fixed before the pilot and to measure reasoning-token behaviour and cost. Pilot records are ineligible for analysis and were not used to choose wording. Pilot report: docs/CHECKPOINT_B1_REPORT.md. Pilot outcome under the rule fixed before the pilot: all three first choices met it at the starting limit of 2048 tokens (140 of 140 valid replies each, every call ended with finish reason stop, at most 120 output tokens per call, 5.9 percent of the limit), so no limit was doubled and no model was replaced. At their smallest reasoning setting, Gemini 4 Argon and GPT-6.2 Astra billed no reasoning tokens on any pilot call (5 to 6 output tokens per call); Claude Opus 5.5 billed 0 to 115 thinking tokens (mean 9.0). Pilot spend 1.34 USD.
- The sentence partition, the built prompts and the two blind codings of the partition are those of Study 2 and are cited by its DOI (10.17605/OSF.IO/HETK3); the 38 prompt files are byte-identical to Study 2 (PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`).
- Resampling implementation: `tools/study1_reference.py` (sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`), as in Study 2, seed 42. The script that produced the manuscript's Study 1 intervals was not preserved; this implementation reproduces every published Study 1 point estimate and count exactly and the interval bounds to within 0.11 percentage points (analysis_study2/STUDY1_REPRODUCTION.md). No seed was searched.
- AI systems involved. The code changes, the pilot and this text were prepared by a development agent, Claude Opus 5.5 (Anthropic, model identifier `claude-opus-5-5`) in Claude Code, under the instructions of the investigator; the investigator decides and registers. The investigator's advisor is a model-assisted advisor of the Anthropic family. For Study 2 the partition was also blind-coded by Codex (OpenAI). The Anthropic model under test, `claude-opus-5-5`, belongs to the provider family of the advisor and of the development agent, and is the same model identifier as the development agent. The development agent did not see any CuLEmo response of a Study 2b model before registration; pilot responses are to synthetic scenarios only.

## 4. Hypotheses (competing scenarios)

No single result is expected. The six scenarios of Study 2 protocol Section 4.6 compete, per model, with the patterns fixed in advance:

| scenario | pattern that would support it |
|---|---|
| Matched cultural content helps | S2-X minus S2-B positive with an interval excluding zero, balanced accuracy not falling, and S2-X minus S2-M positive with an interval excluding zero |
| Added exposition helps irrespective of cultural match | S2-X minus S2-B and S2-M minus S2-B both positive, S2-X minus S2-M interval spans zero (consistent with a length or framing effect; not evidence for culture-specific content) |
| Cues account for most of the change | S2-L minus S2-B close to S2-XL minus S2-B; S2-X minus S2-B near zero; majority-label share rises mainly where cues are present |
| Content and cues interact | interaction interval excludes zero |
| Model-dependent | the above patterns differ by model |
| Nothing detectable | all primary intervals span zero (reported as such; not an equivalence claim) |

In addition, descriptively: whether the pattern found for a model of Study 2b resembles the pattern of the models of Study 2. A non-significant contrast is never reported as evidence of no effect.

## 5. Design plan

Study type: experiment with large language models; within-item design (every item is presented under every condition of its context).

Conditions, contexts, prompts and the user message are those of Study 2 (Study 2 protocol Section 3.3): S2-A (wrapper without country identification), S2-B (wrapper with country identification), S2-X (cultural content without cues), S2-L (label cues without content), S2-XL (content and cues), S2-M (another context's approved content under the fixed rotation, five cue contexts only), S2-H (the Study 1 condition 3 system prompt, unmodified). Contexts Germany, UAE, Ethiopia, India and Mexico run all seven conditions; the USA runs S2-A, S2-B and S2-X. The user message is identical in every condition and identical to Study 1 condition 3.

Models (protocol Section 3.1): per provider family, the most capable generally available text model on the model listing of 28 November 2026, not marked preview, beta or experimental, reachable on an existing code path; one replacement each, fixed before the pilot; no continuity model. Selection evidence: docs/STUDY2B_MODELS.md.

| family | model (first choice, kept) | replacement (not used) | path | reasoning | sampling | output limit |
|---|---|---|---|---|---|---|
| Anthropic | claude-opus-5-5 | claude-opus-5 | Anthropic API | adaptive thinking, effort low (thinking cannot be disabled); thinking tokens recorded per call | provider default, no sampling parameter sent (rejected by the model) | 2048 |
| OpenAI | openai/gpt-6.2-astra | openai/gpt-6.2-sol | OpenRouter | reasoning effort low (effort none is rejected) | provider default, no sampling parameter sent (temperature not supported) | 2048 |
| Google | google/gemini-4-argon | google/gemini-4-carbon | OpenRouter | reasoning effort low (thinking level low; minimal not supported) | temperature 0 | 2048 |

The OpenAI first choice is gpt-6.2-astra, not gpt-6.2-sol: the stored snapshot's own Sol entry places Sol below "the flagship GPT-6.2 Astra", and the listing of 28 November 2026 contains Astra, not marked preview (protocol Section 3.1, first-choice clause). All three models carry the confirmatory role. The API version of the Anthropic path is the one the pinned SDK sends (2026-10-21).

Decoding (protocol Section 3.2): reasoning at the smallest level the provider documents for the model; temperature 0 where the provider accepts it together with reasoning, otherwise the provider default with no sampling parameter sent; one output limit per model, set by the rule below, identical across conditions and never changed during a run; reasoning tokens billed are recorded per call. The three models are not presented as identically configured.

Output-limit rule (protocol Section 3.4, fixed before the pilot): the pilot started at 2048 tokens; if any pilot call used more than half of the limit, the limit was doubled and the pilot of that model repeated; the limit is frozen at the first value for which every call ended with finish reason stop and used at most half of the limit, up to 8192. A model is replaced if it cannot be reached, returns more than 5 percent invalid replies at the frozen limit, or does not satisfy the rule at 8192. A family whose first choice and replacement both fail is reported as absent; no third model is tried.

Replicates: replicate 1 of every condition is the primary data. Replicate 2 of S2-B, S2-X, S2-L and S2-XL in the five cue contexts feeds the stability analysis. Because decoding is not deterministic in this study, the agreement between replicates 1 and 2 is reported before any contrast. Replicates are never pooled as additional items.

Execution: calls are interleaved by item; for each item, all conditions are issued in an order shuffled with a seed derived from sha256 of `study_id|model_id|context|replicate` (study id S2B-2026), recorded in the run manifest. The three models run as concurrent processes after the data collection of Study 2 is complete.

## 6. Sampling plan

Existing data: the CuLEmo benchmark items (Belay et al., 2025) as archived for Study 1, 400 English rows per context, identity fixed by study1_manifest.json. Model responses of Study 2b do not exist before the research run.

Volume: 15,200 calls in replicate 1 and 8,000 in replicate 2 per model; 69,600 calls for three models.

Sample size rationale: fixed by the benchmark (400 rows per context). The sensitivity analysis of Study 2 (analysis_study2/SENSITIVITY.md) applies unchanged: per cell the design detects paired accuracy differences of about 5.3 to 9.1 percentage points with 80 percent power at alpha 0.05 / 4, for discordance between 0.10 and 0.30.

Stopping rule: every cell is run to completion once; no cell is re-run to rescue a result. Runs pause, and resume only through the manifest-verified path, on 5 consecutive transport failures, more than 10 percent invalid responses in the first 50 items of a cell, running cost at 90 percent of the model's ceiling, or a provider model string that differs from the requested identifier. Per-model ceilings set by the PI after the pilot, from measured cost: {{PER_MODEL_CEILINGS_CONFIRMED}} (proposed at CP B1, expected cost x 1.3: claude-opus-5-5 48.44, openai/gpt-6.2-astra 197.98, google/gemini-4-argon 45.33 USD; sum 291.75 USD; expected 37.26, 152.29 and 34.87 USD). A cell that cannot be completed is reported as incomplete. No model is added after registration.

## 7. Variables

Manipulated: the condition, within each context and model.

Measured: the predicted label (the Study 1 normalisation of the raw response: lower case, strip, strip punctuation from both ends, first word), validity (one of anger, fear, sadness, joy, guilt, neutral), correctness against the gold label; output and reasoning tokens billed per call; finish reason. Provenance per call: redacted request, raw response text, provider identifiers, usage, timestamps, retries, decoding, prompt and code hashes.

Indices: accuracy; balanced accuracy and macro-F1 over the six fixed labels, dividing by six in every sample and bootstrap draw (a label without gold support contributes 0); the share of neutral predictions; precision and recall per label; confusion tables; transitions between conditions.

## 8. Analysis plan

Unit: the scenario cluster (exact question string after trimming outer whitespace); all conditions and replicates of a cluster stay together.

Study 2b has its own confirmatory family (protocol Section 3.3): per cue context (Germany, UAE, Ethiopia, India, Mexico) and per model, replicate 1, accuracy, two-sided, Bonferroni over four contrasts: S2-X minus S2-B; S2-L minus S2-B; S2-XL minus S2-X; S2-X minus S2-M. The agreement between replicates 1 and 2 (item agreement and accuracy spread per cell) is reported before any contrast. Inference: percentile cluster bootstrap (10,000 resamples, seed 42) for intervals, at 95 percent and at the family-adjusted level, and cluster-swap permutation (19,999 assignments, plus-one correction) for p-values, implemented in tools/study1_reference.py, through the unchanged Study 2 analysis code (study2_analysis.py, entry point study2b_analyse.py; output analysis_study2/S2B-2026/).

Secondary estimands (cluster-bootstrap intervals, no p-values), all as in Study 2: the interaction (S2-XL minus S2-L) minus (S2-X minus S2-B); anchors S2-X minus S2-A and S2-B minus S2-A; S2-M minus S2-B; balanced accuracy, macro-F1, neutral share and transitions for every contrast; wrapper rebuild S2-H minus S2-XL; the USA content check; the cue dose next to every contrast that involves cues. The drift comparison with archived Study 1 records has no counterpart in Study 2b (no Study 2b model has archived Study 1 records). Results pooled across contexts are exploratory. Comparisons with the models of Study 2 are descriptive, written from the two sets of tables after both analyses exist.

Inference criteria: an interval that excludes zero is reported as such; for the primary family the Bonferroni-adjusted p-value and the family-adjusted interval are reported next to the unadjusted ones.

Data exclusion: none. Invalid outputs, including replies that end on the output limit and replies the provider ends with a refusal, count as incorrect and as false negatives of the gold class; they are never dropped or re-run. Pilot, dry-run and synthetic records are refused by the analysis code.

Missing data: transport failures are retried (three attempts, then one end-of-cell pass with the same settings). The expected items of a cell are its 400 archived rows; missing is counted against them. Primary estimates use items with a recorded response in every condition of the contrast; a sensitivity line counts missing as incorrect. A cell with more than 4 missing items is completed for those items through the resume path before analysis, within the ceiling, and the analysis refuses it until that pass is recorded.

## 9. Code identity, deviations and versions

Code identity: Emometria 1.1.0-s2b1 at tag v1.1.0-s2b1, commit `faa249ccfc51a386559872e6c840f0adfee46896`, tree `fe5c48d285f118fa29932a65abe05938f3e15005`, on branch study2b created from tag v1.1.0-rc5 (the frozen code of Study 2, commit `cf77fbce8c0e483fc2b353b3a98e48f3f267f589`). The only changes against v1.1.0-rc5 are the Study 2b model entries and what their decoding requires, the Study 2b study ids and their freeze check, the refusal of Study 2 paths by every Study 2b command, the recording of Anthropic thinking tokens, a pilot reporting tool and tests; every changed line is listed in docs/STUDY2B_FREEZE.md. Prompts, data, analysis and resampling code are verified byte-identical to v1.1.0-rc5 by test. The output limits frozen by the pilot are recorded in docs/STUDY2B_FREEZE.md, which the runner reads. After registration any change is a deviation, recorded with its date and reason and reported next to the results it could affect.

## 10. What Study 2b will not claim

As for Study 2: no claim about the model's internal mechanism (including what the reasoning tokens contain); no claim about cultural understanding as a construct; no generalisation to untested contexts, prompts, models or reasoning levels; no description of benchmark subsets as representative populations; no claim that the absence of detected cues proves the absence of leakage; no claim that the mismatched-content control isolates cultural knowledge completely. In addition: no attribution of a difference between Study 2 and Study 2b to reasoning, and no claim that the three models are identically configured.

## 11. Registration record

URL {{OSF_URL}}; DOI {{OSF_DOI}}; timestamp {{OSF_TIMESTAMP_UTC}}.
