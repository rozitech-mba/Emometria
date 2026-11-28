# Study 2b pre-registration (text for OSF)

Written from docs/STUDY2B_PROTOCOL.md version 1.1 (sha256 `f308e2ef41b77c34be35f7a12f774cd593e0984cb436937e73a9148b4a870876`) and docs/STUDY2B_FREEZE.md (tag v1.1.0-s2b2). Registered in the name of the principal investigator, Rozi Qzamil. Study 2b extends Study 2 (OSF registration DOI 10.17605/OSF.IO/HETK3; Study 2 protocol version 1.2, sha256 `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df`). It is a separate study with its own registration, made before any of its data exist. Everything this text does not state is as in the Study 2 protocol and registration. Placeholders in double braces: `{{ARM_HIGH_SIZE}}` and `{{PER_ENTRY_CEILINGS_CONFIRMED}}` are filled after the PI sets them from the measured pilot cost; `{{OSF_URL}}`, `{{OSF_DOI}}` and `{{OSF_TIMESTAMP_UTC}}` after registration.

## 1. Title

Component separation of cultural exposition and label cues in cultural prompts for LLM emotion inference: flagship models at two reasoning levels (Study 2b)

## 2. Description

Study 2 separates the components of a culturally enriched system prompt (cultural exposition, label cues, a fixed wrapper, one message role) and registers temperature 0 as the decoding of its primary family. Its pilot showed that the newest models of all three provider families cannot run without reasoning and that two of the families no longer accept a temperature setting; under the rules fixed before that pilot, Study 2 contains no OpenAI model and no model of the highest tier. Study 2b asks the four questions of Study 2 on the most capable generally available model of each family (Anthropic, OpenAI, Google), each at two reasoning levels, and adds a fifth: within one model, does a high reasoning level change what the cultural content and the label cues do?

Research questions: (1 to 4, as Study 2) when cultural exposition and label cues are added separately and together, under one fixed wrapper and one fixed message role, what changes in the predictions and in the metrics, and does the pattern depend on the model? (5) Within one model, does reasoning at the level named `high`, against the smallest documented level, change the four contrasts and the per-condition metrics?

Every confirmatory contrast is computed among conditions run together within one model and one arm of Study 2b. Within one model the two arms differ in the reasoning level alone, so a difference between them is a difference due to that setting. Differences between models, and between the models of Study 2 and those of Study 2b, are descriptive: model generation, provider, sampling and output limit differ as well.

## 3. Disclosures

- **Timing (protocol Section 3.5).** Study 2b is registered while the data collection of Study 2 is in progress. No outcome of Study 2 (no accuracy figure, contrast or table) has been computed or inspected by anyone before this registration; the analysis of Study 2 starts only after this registration is recorded. The research run of Study 2b starts after the data collection of Study 2 is complete, so that the two runs never compete for provider capacity. The Study 1 results are known to the investigator (manuscript version 2.9, 23 October 2026), as disclosed for Study 2.
- **Study 2 raw replies seen before this registration.** During a parser check at the start of the Study 2 collection (stage 1), before the investigator's hold on Study 2 outcomes, the Study 2 development agent printed four invalid raw replies of claude-sonnet-4-6 as raw text (context English, conditions S2-A and S2-B). No accuracy figure, comparison with gold labels, contrast or table of Study 2 was computed or inspected by anyone. Source: the note committed by the Study 2 agent (commit `1c3a588699d7c565fbd7c4cfc909cb25b54c5b23`, branch study2, docs/DECISIONS_LOG.md).
- **Protocol 1.0, piloted and replaced before registration.** Protocol 1.0 (sha256 `83eb8d240eb18d6f2389e35c3c7de553f8c0d597ec49d7134f1b8259cf0d7700`) named claude-opus-5-5, openai/gpt-6.2-astra and google/gemini-4-argon at the smallest reasoning level only. Its pilot (synthetic scenarios, tag v1.1.0-s2b1, 420 calls, 1.34 USD): each model 140 of 140 valid replies at an output limit of 2048 tokens, every call ended with a normal finish reason; Argon and Astra billed no reasoning tokens on any call, Opus 5.5 0 to 115 thinking tokens (mean 9.0). Protocol 1.1 replaced it before registration for the two reasons of its Section 0: the table of 1.0 named claude-opus-5-5 and google/gemini-4-argon although the providers describe claude-fable-5-2 and google/gemini-4-carbon as more capable, so 1.1 applies the selection rule to all three families; and at the smallest level two of the three models did not reason at all, so 1.1 adds a second reasoning arm and a registered contrast between the arms. The 1.0 pilot records are kept, are ineligible for analysis and were not used to choose wording.
- **Pilot of protocol 1.1.** Synthetic scenarios only (the 20 scenarios of the Study 2 pilot, not CuLEmo rows), context Germany, all seven conditions, replicate 1, per model and arm, under tag v1.1.0-s2b2, by the rules of protocol 3.4 (arm High first from 2048 tokens; a pass stops at the first call over half the limit and the limit is doubled; arm Low then at the model's limit). Results: claude-fable-5-2 passed at 2048 (arm High and arm Low each 140 of 140 valid); openai/gpt-6.2-astra passed at 2048 (each 140 of 140 valid); google/gemini-4-carbon did not pass: in arm High one call (S2-XL, scenario 3) used the whole limit and ended on it at 2048, 4096, 8192 and 16384, so the limit rule was not met at 16384 and Carbon was replaced by google/gemini-4-argon; Argon passed at 8192 (arm High needed 8192 because single calls used 1,204 of 2,048 and 2,165 of 4,096 tokens; both arms 140 of 140 valid). Every returned model identifier equalled the requested one; there were no transport failures. Spend of the 1.1 pilot 4.41 USD; both pilots 5.75 USD. Pilot records are ineligible for analysis and were not used to choose wording. Report: docs/CHECKPOINT_B1_REPORT.md.
- **Measured reasoning tokens per call (pilot, so that "reasoning level" is not read as "the model reasoned").** Arm Low: claude-fable-5-2 0 on every call; openai/gpt-6.2-astra 0 on every call; google/gemini-4-argon 0 on every call. Arm High: claude-fable-5-2 mean 23.1 (0 to 295; 42 of 140 calls with any reasoning); openai/gpt-6.2-astra mean 2.9 (0 to 201; 12 of 140 calls); google/gemini-4-argon mean 324.3 (76 to 2,078; every call). google/gemini-4-carbon arm High, before its passes stopped: means 597 to 1,606 per pass. On the pilot scenarios the smallest level therefore produced no billed reasoning in any model, and the level `high` produced little in Fable 5.2 and almost none in Astra.
- **Prompts and partition.** The sentence partition, the 38 built prompt files and the two blind codings of the partition are those of Study 2 and are cited by its DOI (10.17605/OSF.IO/HETK3); the prompt files are byte-identical to Study 2 (PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`), verified by test.
- **Resampling implementation.** `tools/study1_reference.py` (sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`), as in Study 2, seed 42. The script that produced the manuscript's Study 1 intervals was not preserved; this implementation reproduces every published Study 1 point estimate and count exactly and the interval bounds to within 0.11 percentage points (analysis_study2/STUDY1_REPRODUCTION.md). No seed was searched.
- **AI systems involved.** The code changes, the pilots and this text were prepared by the development agent of Study 2b, Claude Opus 5.5 (model identifier `claude-opus-5-5`) in Claude Code, under the instructions of the investigator, who decides and registers; claude-opus-5-5 is the Anthropic replacement model of this study (not run, because the first choice passed). The design, including the choice to test claude-fable-5-2, was prepared with a model-assisted advisor whose session is configured for the identifier claude-fable-5-2, the Anthropic model under test; the serving model of such a session can differ from the configured identifier. The model was selected by the rule of protocol Section 3.1, and outcomes are scored automatically against fixed gold labels. For Study 2 the partition was also blind-coded by Codex (OpenAI). No AI system saw a CuLEmo response of a Study 2b model before registration; pilot responses are to synthetic scenarios only.

## 4. Hypotheses (competing scenarios)

No single result is expected. The six scenarios of Study 2 protocol Section 4.6 compete, per model and per arm, with the patterns fixed in advance:

| scenario | pattern that would support it |
|---|---|
| Matched cultural content helps | S2-X minus S2-B positive with an interval excluding zero, balanced accuracy not falling, and S2-X minus S2-M positive with an interval excluding zero |
| Added exposition helps irrespective of cultural match | S2-X minus S2-B and S2-M minus S2-B both positive, S2-X minus S2-M interval spans zero (consistent with a length or framing effect; not evidence for culture-specific content) |
| Cues account for most of the change | S2-L minus S2-B close to S2-XL minus S2-B; S2-X minus S2-B near zero; majority-label share rises mainly where cues are present |
| Content and cues interact | interaction interval excludes zero |
| Model-dependent | the above patterns differ by model |
| Nothing detectable | all primary intervals span zero (reported as such; not an equivalence claim) |

For the reasoning contrast no direction is expected: a high reasoning level may strengthen, weaken or leave unchanged the effect of content and of cues, and each outcome is reported as found. In addition, descriptively: whether the pattern found for a model of Study 2b resembles the pattern of the models of Study 2. A non-significant contrast is never reported as evidence of no effect.

## 5. Design plan

Study type: experiment with large language models; within-item design (every item is presented under every condition of its context).

Conditions, contexts, prompts and the user message are those of Study 2 (Study 2 protocol Section 3.3): S2-A (wrapper without country identification), S2-B (wrapper with country identification), S2-X (cultural content without cues), S2-L (label cues without content), S2-XL (content and cues), S2-M (another context's approved content under the fixed rotation, five cue contexts only), S2-H (the Study 1 condition 3 system prompt, unmodified). Germany, UAE, Ethiopia, India and Mexico run all seven conditions; the USA runs S2-A, S2-B and S2-X. The user message is identical in every condition and identical to Study 1 condition 3.

Models (protocol Section 3.1; evidence in docs/STUDY2B_MODELS.md): per provider family the most capable generally available text model on the model listing of 28 November 2026, not marked preview, beta or experimental, reachable on an existing code path; the replacement is the next model below under the same rule; no continuity model.

| family | first choice | replacement | model run | path | output limit (both arms) |
|---|---|---|---|---|---|
| Anthropic | claude-fable-5-2 | claude-opus-5-5 | claude-fable-5-2 (passed) | Anthropic API | 2048 |
| OpenAI | openai/gpt-6.2-astra | openai/gpt-6.2-sol | openai/gpt-6.2-astra (passed) | OpenRouter | 2048 |
| Google | google/gemini-4-carbon | google/gemini-4-argon | google/gemini-4-argon (Carbon did not pass the limit rule in arm High) | OpenRouter | 8192 |

Decoding: two reasoning arms per model (protocol 3.2). Arm Low: the smallest reasoning level the provider documents; arm High: the level named `high`, the highest level all three providers document under one name. Everything else is the same in the two arms of a model.

| model | arm Low | arm High | sampling |
|---|---|---|---|
| claude-fable-5-2 | adaptive thinking, effort low | adaptive thinking, effort high | provider default, no sampling parameter sent (rejected by the model) |
| openai/gpt-6.2-astra | reasoning effort low | reasoning effort high | provider default, no sampling parameter sent (temperature not supported) |
| google/gemini-4-argon | reasoning effort low (thinking level low) | reasoning effort high (thinking level high) | temperature 0 (accepted together with reasoning at both levels) |

The output limit counts reasoning tokens on every path; it is one value per model, the same in both arms, never changed during a run. Reasoning tokens billed are recorded per call. claude-fable-5-2 requires 30-day data retention on the provider side. No refusal fallback is sent. The three models are not identically configured.

Size of the arms (protocol 3.2): arm Low runs the full design, replicate 1 of every condition and replicate 2 of S2-B, S2-X, S2-L and S2-XL in the five cue contexts (23,200 calls per model). Arm High runs {{ARM_HIGH_SIZE}}, fixed by the investigator before registration on the ground of the measured pilot cost only, for all three models alike, from: the full design (23,200 calls per model); replicate 1 of every condition (15,200); or replicate 1 of S2-B, S2-X, S2-L, S2-XL and S2-M in the five cue contexts (10,000). The run manifest of every arm High run records the size.

Replicates: replicate 1 of every condition is the primary data. Replicate 2 feeds the stability analysis. Because decoding is not deterministic in this study, the agreement between replicates 1 and 2 is reported before any contrast, per model and arm; if arm High is limited to replicate 1, this is stated and no agreement figure is given for it. Replicates are never pooled as additional items.

Execution: calls are interleaved by item; for each item, all conditions are issued in an order shuffled with a seed derived from sha256 of `study_id|model_id|context|replicate` (study id S2B-2026), recorded in the run manifest; each model and arm runs under its own run id, as a concurrent process.

## 6. Sampling plan

Existing data: the CuLEmo benchmark items (Belay et al., 2025) as archived for Study 1, 400 English rows per context, identity fixed by study1_manifest.json. Model responses of Study 2b do not exist before the research run.

Volume: arm Low 23,200 calls per model, 69,600 for three models; arm High {{ARM_HIGH_SIZE}} (69,600, 45,600 or 30,000 calls for three models at the full, replicate 1 and primary sizes); 139,200, 115,200 or 99,600 calls in total.

Sample size rationale: fixed by the benchmark (400 rows per context). The sensitivity analysis of Study 2 (analysis_study2/SENSITIVITY.md) applies unchanged: per cell the design detects paired accuracy differences of about 5.3 to 9.1 percentage points with 80 percent power at alpha 0.05 / 4, for discordance between 0.10 and 0.30.

Stopping rule: every cell is run to completion once; no cell is re-run to rescue a result. Runs pause, and resume only through the manifest-verified path, on 5 consecutive transport failures, more than 10 percent invalid responses in the first 50 items of a cell, running cost at 90 percent of the ceiling of the model and arm, or a provider model string that differs from the requested identifier. Ceilings per model and arm, set by the investigator after the pilot from measured cost: {{PER_ENTRY_CEILINGS_CONFIRMED}}. A cell that cannot be completed is reported as incomplete. No model and no arm is added after registration.

## 7. Variables

Manipulated: the condition, within each context, model and arm; the reasoning arm, within each model.

Measured: the predicted label (the Study 1 normalisation of the raw response: lower case, strip, strip punctuation from both ends, first word), validity (one of anger, fear, sadness, joy, guilt, neutral), correctness against the gold label; output and reasoning tokens billed per call; finish reason. Provenance per call: redacted request, raw response text, provider identifiers, usage, timestamps, retries, decoding, prompt and code hashes.

Indices: accuracy; balanced accuracy and macro-F1 over the six fixed labels, dividing by six in every sample and bootstrap draw (a label without gold support contributes 0); the share of neutral predictions; precision and recall per label; confusion tables; transitions between conditions; item agreement and accuracy spread between replicates; mean reasoning tokens per call.

## 8. Analysis plan

Unit: the scenario cluster (exact question string after trimming outer whitespace); all conditions, arms and replicates of a cluster stay together.

Confirmatory families (protocol 3.3): per cue context (Germany, UAE, Ethiopia, India, Mexico), per model and per arm, replicate 1, accuracy, two-sided, Bonferroni over the four contrasts of Study 2: S2-X minus S2-B; S2-L minus S2-B; S2-XL minus S2-X; S2-X minus S2-M. The two arms of a model are separate families. Inference: percentile cluster bootstrap (10,000 resamples, seed 42) for intervals, at 95 percent and at the family-adjusted level, and cluster-swap permutation (19,999 assignments, plus-one correction) for p-values, implemented in tools/study1_reference.py, through the unchanged Study 2 analysis code (study2_analysis.py, entry point study2b_analyse.py; one run id per model and arm; output analysis_study2/S2B-2026/).

Reasoning contrast (registered, secondary; intervals, no p-values; study2b_reasoning_contrast.py): per model and cue context, replicate 1, (1) for each of the four contrasts, its value in arm High minus its value in arm Low; (2) for each condition present in both arms, accuracy in arm High minus accuracy in arm Low, with balanced accuracy, macro-F1 and the share of neutral predictions. Percentile cluster bootstrap, 10,000 resamples, seed 42, through the functions of tools/study1_reference.py, with all cells of a scenario cluster kept together across conditions and arms. Next to every reasoning contrast: the mean reasoning tokens billed per call in each arm, and the replicate agreement within each arm as the scale of run-to-run variation. For a model whose arm High bills no more reasoning tokens per call than its arm Low, the reasoning contrast is reported and marked as uninformative about reasoning.

Secondary estimands of Study 2, within each arm as far as the size of the arm contains their conditions (cluster-bootstrap intervals, no p-values): the interaction (S2-XL minus S2-L) minus (S2-X minus S2-B); anchors S2-X minus S2-A and S2-B minus S2-A; S2-M minus S2-B; balanced accuracy, macro-F1, neutral share and transitions for every contrast; wrapper rebuild S2-H minus S2-XL; the USA content check; the cue dose next to every contrast that involves cues. The drift comparison with archived Study 1 records has no counterpart in Study 2b. Results pooled across contexts are exploratory. Comparisons with the models of Study 2 are descriptive, written from the two sets of tables after both analyses exist.

Inference criteria: an interval that excludes zero is reported as such; for each primary family the Bonferroni-adjusted p-value and the family-adjusted interval are reported next to the unadjusted ones.

Data exclusion: none. Invalid outputs, including replies that end on the output limit and replies the provider ends with a refusal, count as incorrect and as false negatives of the gold class; they are never dropped or re-run. Pilot, dry-run and synthetic records are refused by the analysis code; the Study 2b entry points refuse S2B-PILOT and every Study 2 study or path.

Missing data: transport failures are retried (three attempts, then one end-of-cell pass with the same settings). The expected items of a cell are its 400 archived rows; missing is counted against them. Primary estimates use items with a recorded response in every condition of the contrast (for the reasoning contrast, in every cell of both arms); a sensitivity line counts missing as incorrect. A cell with more than 4 missing items is completed for those items through the resume path before analysis, within the ceiling, and the analysis refuses it until that pass is recorded.

## 9. Code identity, deviations and versions

Code identity: Emometria 1.1.0-s2b2 at tag v1.1.0-s2b2, commit `9a9638af81853aef81cf112571e2cf1e3ca54867`, tree `59383ab5a496aaff6babaceb2ed619670bc8a572`, on branch study2b created from tag v1.1.0-rc5 (the frozen code of Study 2, commit `cf77fbce8c0e483fc2b353b3a98e48f3f267f589`). Tag v1.1.0-s2b1 (protocol 1.0) is kept. The only changes against v1.1.0-rc5 are the twelve Study 2b entries (model x arm) and what their decoding requires, the size of arm High as a run-time setting recorded in the manifest, the Study 2b study ids and their freeze check, the pilot rules, the refusal of Study 2 paths by every Study 2b command, the recording of Anthropic thinking tokens, a longer request timeout for Study 2b, the added reasoning-contrast analysis file, a pilot reporting tool and tests; every changed line is listed in docs/STUDY2B_FREEZE.md, which also records the frozen output limits. Prompts, data, the Study 2 analysis and the resampling code are verified byte-identical to v1.1.0-rc5 by test. After registration any change is a deviation, recorded with its date and reason and reported next to the results it could affect.

## 10. What Study 2b will not claim

As for Study 2: no claim about the model's internal mechanism (including what the reasoning tokens contain); no claim about cultural understanding as a construct; no generalisation to untested contexts, prompts, models or reasoning levels; no description of benchmark subsets as representative populations; no claim that the absence of detected cues proves the absence of leakage; no claim that the mismatched-content control isolates cultural knowledge completely. In addition: no attribution of a difference between models, or between Study 2 and Study 2b, to reasoning; no claim that a reasoning level made a model reason beyond the billed reasoning tokens measured; no claim that the three models are identically configured.

## 11. Registration record

URL {{OSF_URL}}; DOI {{OSF_DOI}}; timestamp {{OSF_TIMESTAMP_UTC}}.
