# Study 2b Protocol, version 1.3

**Extension of Study 2 to the flagship model of three provider families, at two reasoning levels**

Principal investigator: Rozi Qzamil. Platform: Emometria. Date: 29 November 2026.

Study 2b extends Study 2 (OSF registration DOI 10.17605/OSF.IO/HETK3; protocol version 1.2, sha256 `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df`). It is a separate study with its own registration, made before any of its data exist. Everything that this file does not state is exactly as in the Study 2 protocol.

## 0. Version history

Version 1.0 (sha256 `83eb8d240eb18d6f2389e35c3c7de553f8c0d597ec49d7134f1b8259cf0d7700`) was piloted on 28 November 2026 on synthetic scenarios and was not registered. That pilot showed two things, and version 1.1 answers both before registration:

1. The table of version 1.0 named `claude-opus-5-5` and `google/gemini-4-argon`, while the selection rule of the same section asks for the most capable generally available model of each family. On the listing of 28 November 2026 the providers describe `claude-fable-5-2` and `google/gemini-4-carbon` as more capable. Version 1.1 applies the rule to all three families (Section 3.1).
2. At the smallest documented reasoning level, two of the three piloted models billed no reasoning tokens on any call. A study of flagship models at that level alone would say nothing about their answers when they reason. Version 1.1 adds a second reasoning arm on the same models (Section 3.2) and a registered contrast between the two arms (Section 3.3).

The pilot of version 1.0 used synthetic scenarios only. Its records are kept, are ineligible for analysis, and were not used to choose wording.

Version 1.1 (sha256 `f308e2ef41b77c34be35f7a12f774cd593e0984cb436937e73a9148b4a870876`) was piloted on 28 November 2026 on the same synthetic scenarios and was not registered. Its pilot showed that at the level named `high` two of the three models billed reasoning tokens on a minority of calls (42 of 140 and 12 of 140), while the third billed them on every call. Version 1.2 changes one thing in answer: the reporting rule of Section 3.3 now gives the share of calls that billed reasoning tokens next to every reasoning contrast and marks a contrast with low reasoning uptake. Models, arms, reasoning levels, sampling, output limits, sizes and pilot rules are unchanged, and the pilot of version 1.1 stands as the pilot of this version.

Version 1.2 (sha256 `17d0a76c0640c94264bceda9c1afe4d27e52ed4e1b6a90f079495fbc553641ad`) was written on 29 November 2026 and carried the date 28 November 2026 in its header. Version 1.3 corrects that date. Nothing else differs between the two.

## 1. Why this extension

Study 2 registers temperature 0 as the decoding of its primary family. The pilot of Study 2 showed that the newest models of all three provider families cannot run without reasoning, and two of the families no longer accept a temperature setting. Under the rules fixed before that pilot, Study 2 therefore contains no OpenAI model and no model of the highest tier. Study 2b asks the four questions of Study 2 on the most capable generally available model of each family, and adds a fifth: within one model, does a high reasoning level change what the cultural content and the label cues do?

## 2. What is identical to Study 2

Benchmark items and gold labels (CuLEmo as archived for Study 1, 400 English rows per context); the six contexts and the conditions each of them runs; the 38 prompt files, byte for byte (PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`); the user message; interleaving by item with the seeded shuffle; replicate 1 of every condition and replicate 2 of S2-B, S2-X, S2-L and S2-XL in the five cue contexts; the measures and the normalisation of responses; the metrics, including the six-label rule for balanced accuracy and macro-F1; the unit of resampling; the resampling implementation `tools/study1_reference.py` with seed 42; the handling of invalid outputs, of replies that end on the output limit, of transport failures and of missing items; the pause rules; and the list of claims that will not be made.

## 3. What differs

### 3.1 Models

Three models, one per provider family: the family's most capable generally available text model on the model listing of 28 November 2026, not marked preview, beta or experimental, reachable on an existing code path. The evidence for each choice is recorded in `docs/STUDY2B_MODELS.md`. First choices and, fixed now, one replacement each, which is the next model below the first choice under the same rule:

| family | first choice | replacement |
|---|---|---|
| Anthropic | `claude-fable-5-2` | `claude-opus-5-5` |
| OpenAI | `openai/gpt-6.2-astra` | `openai/gpt-6.2-sol` |
| Google | `google/gemini-4-carbon` | `google/gemini-4-argon` |

A variant that serves the same underlying model under another reasoning mode is not a separate model and is not used. A first choice is replaced only under the pilot rule of Section 3.4. No third model is tried in any family. There is no continuity model in Study 2b.

### 3.2 Decoding: two reasoning arms

Each model runs in two arms.

| arm | reasoning level |
|---|---|
| Low | the smallest reasoning level the provider documents for the model |
| High | the level named `high`, the highest level that all three providers document under one name |

Everything else is the same in the two arms of a model. Sampling: temperature 0 where the provider accepts it together with reasoning at both levels; otherwise the provider default, with no sampling parameter sent. Output limit: one value per model, the same in both arms, set by the rule of Section 3.4 and never changed during a run. Reasoning tokens billed are recorded per call. The three models are not presented as identically configured; the decoding table of the freeze file states each one.

Size. Arm Low runs the full design: replicate 1 of every condition and replicate 2 as in Study 2 (23,200 calls per model). Arm High runs the same full design. Before registration, and on the ground of the measured pilot cost only, the PI may limit arm High, for all three models alike, to one of two smaller sizes: replicate 1 of every condition (15,200 calls per model), or replicate 1 of the five conditions of the primary family in the five cue contexts (S2-B, S2-X, S2-L, S2-XL, S2-M; 10,000 calls per model). The registration text states the size that was fixed. Arm Low is never reduced.

### 3.3 Inference

Confirmatory families. Per cue context (Germany, UAE, Ethiopia, India, Mexico), per model and per arm: replicate 1, accuracy, two-sided, Bonferroni over the same four contrasts as Study 2 (S2-X minus S2-B; S2-L minus S2-B; S2-XL minus S2-X; S2-X minus S2-M). The two arms of a model are separate families, as the models of Study 2 are. All secondary estimands of Study 2 apply within each arm as far as the size of the arm contains their conditions, except the drift comparison with archived records, which has no counterpart here.

Replicate agreement. Wherever decoding is not deterministic, the agreement between replicates 1 and 2 is reported before any contrast, per model and per arm. If arm High is limited to replicate 1, this is stated and no agreement figure is given for it.

Reasoning contrast (registered, secondary; intervals, no p-values). Per model and per cue context, replicate 1:

1. for each of the four contrasts, its value in arm High minus its value in arm Low;
2. for each condition present in both arms, accuracy in arm High minus accuracy in arm Low, with balanced accuracy, macro-F1 and the share of neutral predictions.

Intervals: percentile cluster bootstrap, 10,000 resamples, seed 42, through the functions of `tools/study1_reference.py`, with all cells of a scenario cluster kept together across conditions and arms. The mean reasoning tokens billed per call in each arm is reported next to every reasoning contrast, and the replicate agreement within each arm is reported next to it as the scale of run-to-run variation. For a model whose arm High bills no more reasoning tokens per call than its arm Low, the reasoning contrast is reported and marked as uninformative about reasoning.

Reasoning uptake. Next to every reasoning contrast the share of calls that billed at least one reasoning token is reported for each arm, computed over the replicate 1 calls of the cells the estimand uses. A reasoning contrast whose arm High share is below one half is marked as low reasoning uptake: in most calls the two arms then did the same thing, and the contrast mainly reflects run-to-run variation. The mark does not remove the row, and a share of exactly one half is not marked.

What can be attributed. Within one model the two arms differ in the reasoning level alone, so a difference between them is a difference due to that setting. Where reasoning uptake is low, the setting changed little of what the model did, and this is stated with the result. A difference between models, or between the models of Study 2 and those of Study 2b, is descriptive: model generation, provider, sampling and output limit differ as well.

### 3.4 Pilot and its rules (fixed before the pilot)

Synthetic scenarios only (the Study 2 pilot set, 20 scenarios, context Germany, all seven conditions, replicate 1, interleaved), per model and per arm.

Output limit. Arm High is piloted first, starting at 2048 tokens. If a call uses more than half of the limit, the pass is stopped, the limit is doubled and the pass is repeated, on the ladder 2048, 4096, 8192, 16384. The limit of the model is the first value at which every arm High call ends with a normal finish reason and uses at most half of the limit. Arm Low is then piloted at that limit and must meet the same rule.

A model passes the pilot if, in both arms at its limit, it is reached, returns the requested model identifier, meets the limit rule, and returns at most 5 percent invalid replies.

Replacement. A first choice that does not pass is replaced by the replacement of its family, which is piloted in both arms under the same rules. If the replacement does not pass either, the family runs arm Low alone, with the first choice if it met the rules in arm Low, otherwise with the replacement if it met them in arm Low; otherwise the family is reported as absent.

Pilot records are ineligible for analysis and are not used to choose wording. The pilot may spend at most 40 USD in total, including the 1.34 USD spent under version 1.0.

### 3.5 Timing and foreknowledge

Study 2b is registered while the data collection of Study 2 is in progress. No outcome of Study 2 (no accuracy figure, contrast or table) is computed or inspected by anyone before the registration of Study 2b; the analysis of Study 2 starts only after that registration is recorded. The research run of Study 2b starts after the data collection of Study 2 is complete, so that the two runs never compete for provider capacity. The Study 1 results are known, as disclosed for Study 2.

### 3.6 Code, data and budget

Code: branch `study2b` created from tag `v1.1.0-rc5`, in its own working folder. The changes are the model entries, what their decoding requires, and one added analysis file for the reasoning contrast; every changed line is listed in the Study 2b freeze file, and prompts, the Study 2 analysis and the resampling code are verified identical to `v1.1.0-rc5` by hash. The pilot ran under tag `v1.1.0-s2b2`. The research run is frozen as tag `v1.1.0-s2b3`; between the two tags the runner, the provider code and the configuration are byte-identical, and the only code changes are the package version string, the reasoning uptake rule in the added analysis file and its tests, all listed in the freeze file. Data: `study2_runs/S2B-PILOT/` and `study2_runs/S2B-2026/`. Analysis outputs: `analysis_study2/S2B-2026/`.

Budget: ceilings per model and per arm are set by the PI after the pilot, from measured cost, and each run pauses at 90 percent of its ceiling.

Volume: arm Low, 23,200 calls per model, 69,600 for three models. Arm High at full size, the same again; 139,200 calls in total. At the smaller sizes of arm High the total is 115,200 or 99,600.

## 4. Competing scenarios

The six scenarios of Study 2 protocol Section 4.6, with the patterns that would support each, apply per model and per arm. For the reasoning contrast no direction is expected: a high reasoning level may strengthen, weaken or leave unchanged the effect of content and of cues, and each outcome is reported as found. In addition, descriptively: whether the pattern found for a model of Study 2b resembles the pattern of the models of Study 2.

## 5. Change rules

A change to this design before registration produces a new version of this file with a new hash. After registration any change is a deviation, recorded with its date and reason and reported next to the results it could affect. No model and no arm is added after registration.
