# Study 2 Protocol, version 1.2

**Component separation of cultural exposition and label cues in cultural prompts for LLM emotion inference**

Principal investigator: Rozi Qzamil. Platform: Emometria (1.0.0 archived; 1.1.0 in development).
Scientific baseline: manuscript version 2.9 (23 October 2026), Section 6.2.
Status: version 1.2, 28 November 2026, with the decisions of Section 10 adopted. It replaces version 1.1 (28 November 2026) at Checkpoint 1: after the Phase 1 build, before any Study 2 prompt was frozen, before any paid call and before registration. Changes from version 1.1 are listed in Section 11, followed by the record of the changes from version 1.0. This file is the specification that Emometria 1.1 is frozen against and the source of the OSF registration text. A change to the design before registration produces a new version of this file with a new hash; after registration any change is a deviation recorded in `docs/DEVIATIONS.md`.

## 1. Guiding principle

To establish when and how cultural context changes emotion inference in language models, to distinguish the contribution of cultural content from cues about the benchmark's answers, and to let others check and extend the findings with Emometria.

## 2. Question and relation to Study 1

Study 1 (the archived experiment: 6 contexts x 4 conditions x 3 models x 400 rows = 28,800 predictions, reanalysed in manuscript v2.9) found that the C2 to C3 step changes cultural content, numerical label information, directives, length and message role at once, so it cannot attribute the German gain to any component. Study 2 asks:

> When cultural exposition and label cues are added separately and together, under one fixed wrapper and one fixed message role, what changes in the predictions and in the metrics, and does the pattern depend on the model?

Study 2 is a separate, fresh experiment. Every confirmatory contrast is computed only among conditions run together within Study 2. The Study 1 archive is never a comparator; its only Study 2 role is a descriptive drift comparison (Section 4.4).

## 3. Design

### 3.1 Matched wrapper

For each context, one fixed template with a fixed slot order:

```
WRAPPER opening   (verbatim from the original profile: role framing, country identification, task instruction)
BRIDGE opening    (verbatim sentence that introduces the cultural knowledge; only where a slot is filled)
CONTENT slot      (cultural exposition: present or absent)
CUES slot         (label cues: present or absent)
BRIDGE closing    (verbatim sentence that refers back to the cultural knowledge; only where a slot is filled)
```

The six original profiles contain no separate closing rule about the output format (the format rule is part of the task instruction and of the user message), so the template has no wrapper closing. The two bridge sentences only introduce or refer back to the slots; they are present where at least one slot is filled (S2-X, S2-L, S2-XL, S2-M) and absent where both are empty (S2-A, S2-B). Within a slot, sentences keep their original relative order. A sentence that follows the closing bridge in the original profile is placed in the slot its tag assigns it to; every such order difference between S2-XL and the original C3 prompt is recorded in the diff and belongs to what S2-H minus S2-XL measures.

Apart from these two stated rules (the bridge rule, and the omission of the country identification in S2-A, Section 3.3), the wrapper sentences are identical across all Study 2 conditions within a context, and the system prompt is delivered through the same system-message mechanism in every condition. The user message is identical in all conditions and identical to the Study 1 C3 user message. Length differences between conditions are recorded, not controlled; no filler text is added.

### 3.2 Component definitions (Gate A)

Each original uncited profile is partitioned sentence by sentence into WRAPPER, CONTENT and CUES. Cues have three classes: `numeric` (explicit label or sentiment proportions), `directive` (instructions steering label choice, such as favouring neutral in borderline cases) and `benchmark_reference` (references to the dataset, annotators or respondents that convey expected answers, with or without a number). Sentences that mix content and cue are flagged `mixed` and resolved by the PI: the whole sentence is assigned to one side, or it is split with every changed word recorded, or it is removed.

Rule: a condition is "without cues" only when all three cue classes are absent. Removing a percentage while keeping a directive does not produce a cue-free condition.

Where the line is drawn (fixed at Checkpoint 1, version 1.2). A sentence, or a part of a sentence, is a cue when it does at least one of three things: (a) it states or compares how often a label or a sentiment occurs overall, or for an unspecified or all-embracing class of situations; (b) it refers to the dataset, the benchmark, its figures, annotators, respondents or the accuracy of models; (c) it instructs a preference between labels, or directs attention to the frequency of a label or to a tendency toward one label over another. A sentence that links a specified kind of situation to an emotion with a cultural reason is content, even when it names the label that follows. Guidance on how expression in the culture should be read (indirectness, understatement, taking statements at face value, the meaning of absence or silence) is content when it follows from the described communication style and does none of (a) to (c), even when it mentions the classification task. Sentences of these last two kinds that a coder or the detector flagged are kept as content and listed as boundary sentences in the partition record, with their text, so that a reader can judge the line.

The automatic detector (`prompt_audit.py`) proposes candidates; the PI decides every sentence in `decisions.yaml`. Final prompts are built only from the approved file. After the build, a detector hit in a file without a cues slot (S2-A, S2-B, S2-X, S2-M) is acceptable only when it falls in a sentence approved as content; any other hit stops the build.

Independent coding: before the PI decides, the same sentence units are coded independently, blind to the automatic proposal and to each other, by at least two further coders (model-assisted coders working only from the unit list and the definitions above; a second human coder where available). Agreement of each coder with the approved partition, and of the coders with each other, is reported as percent agreement and Cohen's kappa at the level wrapper, content, cue (a unit counts as cue when any part of it is a cue), and every disagreement is listed with its resolution. The figures are computed by a script kept in the repository (`tools/partition_agreement.py`). Where a coder used a different sentence segmentation, each unit of the approved list takes the tag of the coder's unit that contains its text, and units that a coder did not code separately (headings) are counted and left out of that coder's figures. A human coding performed after the freeze is reported as a post hoc check and never changes the frozen prompts.

### 3.3 Conditions and identifiers

New Study 2 identifiers; C1 to C4 are never reused, and the combined condition is not called C3.

| Id | Code in files | Name | Wrapper | Country identification | Content | Cues | Purpose |
|---|---|---|---|---|---|---|---|
| S2-A | `s2a` | anchor | yes | no | no | no | no-context reference inside the matched wrapper (mirrors the role of C1) |
| S2-B | `s2b` | matched base | yes | yes | no | no | comparator for the 2 x 2 (mirrors the role of C2, in the system role) |
| S2-X | `s2x` | content only | yes | yes | yes | no | cultural exposition without label cues |
| S2-L | `s2l` | cues only | yes | yes | no | yes | label cues without cultural exposition |
| S2-XL | `s2xl` | content and cues | yes | yes | yes | yes | new combined condition; its diff against the original C3 is recorded |
| S2-M | `s2m` | mismatched content | yes | yes | content of another context | no | specificity control: same wrapper and comparable length as S2-X, cultural exposition that belongs to a different context |
| S2-H | `s2h` | historical bridge | original C3 system prompt, unmodified | | | | links Study 2 to Study 1: H minus XL isolates the wrapper rebuild; H on Study 2 models versus archived C3 is descriptive drift |

The 2 x 2 factorial is S2-B, S2-X, S2-L, S2-XL. S2-A, S2-M and S2-H sit outside the factorial. S2-A is built from the same wrapper with the sentences tagged as country identification omitted; which wrapper sentences carry country identification is a Gate A decision.

S2-M is built for the five cue contexts only. Its content slot holds, verbatim, the approved cue-free content of another context under one fixed rotation in the order Germany, UAE, Ethiopia, India, Mexico: each context receives the content of the next one, and Mexico receives the German content (Germany receives the UAE content, the UAE the Ethiopian, Ethiopia the Indian, India the Mexican). The wrapper, including the country identification, remains that of the target context. The rotation is fixed here and is not chosen or changed after any result is seen. The visible mismatch between the wrapper's country and the content's culture is part of the condition.

### 3.4 Contexts

The five contexts whose profiles contain numeric cues (Germany, UAE, Ethiopia, India, Mexico), subject to the Gate A partition. The USA profile goes through the same partition; if no cue package is found, the USA runs S2-A, S2-B and S2-X only (a content check) and no artificial S2-L or S2-XL is created. The context set is fixed in this protocol and is not extended after results are seen.

### 3.5 Models

Every model has one of three roles, assigned before the run. The role decides how its results are used.

Confirmatory models: two models from different provider families that accept the registered deterministic decoding (temperature 0). They carry the primary family of Section 4.3. They are chosen before the research run by: official API identifier; availability on the PI's accounts (confirmed by the pilot, not by a listing); documented decoding settings, including whether reasoning can be disabled and whether the output limit counts reasoning tokens; fit for a short classification output; cost.

Generalisation models: up to two current models from provider families whose newest models no longer accept a temperature setting. On 28 November 2026 the Anthropic models from Claude 4.7 onward reject a non-default temperature, and no current OpenAI text model lists the parameter on the provider path used here, so a study confined to temperature 0 cannot include them. These models run the same conditions and replicates at the provider's default sampling and are reported as secondary (Section 4.4); they never enter the primary family, so two decoding regimes are never mixed in one inferential family. A generalisation model that cannot be run in the pilot without hidden reasoning inside its documented output limit is dropped before registration and is not replaced.

Continuity model (decision 4): a Study 1 model that is still served under its exact identifier runs replicate 1 of the Study 2 conditions with the Study 1 decoding, linking the old model to the new prompts. Secondary.

Where a decoding property of a first-choice model is documented but unverified (for example, that reasoning can be switched off), a reserve model of the same family is included in the pilot and the replacement rule is written into `docs/STUDY2_FREEZE.md` before the pilot is run.

The identifiers, roles, decoding settings and the freeze date are written into `docs/STUDY2_FREEZE.md` and into the registration. A model released after the freeze date does not reopen the study.

### 3.6 Materials and decoding

CuLEmo inputs exactly as archived for Study 1 (same files and hashes; 400 rows per context; English; six-label vocabulary). Decoding: temperature 0 for the confirmatory and continuity models; the provider default, with no sampling parameter sent, for the generalisation models; one documented output limit per model; identical across conditions within a model; never changed during a run. Reasoning is switched off wherever the provider documents a way to do so, and reasoning tokens billed are recorded per call. An API version header that a decoding setting depends on is recorded with the model entry.

### 3.7 Execution and replicates

Calls are interleaved by item: for each row, all requested conditions are issued in a seeded shuffled order before the next row. Replicate 1 of every condition is the primary data. Replicate 2 is run for the four factorial conditions (S2-B, S2-X, S2-L, S2-XL) in every context and feeds the stability analysis only (item-level agreement between replicates, accuracy spread). Replicates are never pooled as additional scenarios.

Volume per model, default scope (five cue contexts, USA with three conditions): replicate 1 = 5 x 7 x 400 + 3 x 400 = 15,200 calls; replicate 2 = 5 x 4 x 400 = 8,000 calls; total 23,200 calls per confirmatory or generalisation model (46,400 for the confirmatory pair, up to 46,400 for the generalisation arm), and 15,200 calls (replicate 1) for the continuity model. S2-A, S2-M and S2-H have replicate 1 only. Each call carries about one profile of input (the wrapper plus up to roughly 900 words) and a short output.

### 3.8 Operational pilot

Before registration: a live pilot on a synthetic scenario set (not CuLEmo rows), about 20 scenarios x 1 context x all conditions x each model, interleaved. Purpose: request construction, parsing, provenance fields, retries, billed cost per call. Pilot records are kept and are ineligible for analysis. The pilot may not be used to choose wording; any prompt change after the pilot is a documented deviation and triggers a new pilot.

### 3.9 Registration

After the pilot and before any live research call, the protocol is registered on OSF with: the frozen code identity (Emometria 1.1.0-rc1 commit hash), prompt file hashes, model identifiers, decoding settings, the analysis plan of Section 4, families, exclusion rules and the stopping rule; and with explicit disclosure that Study 1 results are known and that an operational pilot was run. Hypotheses are listed as competing scenarios (Section 4.6), not as one expected result.

## 4. Measures and analysis plan

### 4.1 Unit and handling

The resampling unit is the exact question string (scenario cluster), as in the Study 1 reanalysis; all conditions, models and replicates of a cluster stay together. Invalid outputs are recorded as invalid, count as incorrect in accuracy and as false negatives for the reference class in class-sensitive metrics; they are never dropped or re-run. Transport failures are retried and logged as separate events with their own counters. Incomplete cells are reported, never filled.

### 4.2 Metrics

Accuracy (the primary metric for "does it improve agreement"); balanced accuracy and macro-F1 over the fixed six classes (the primary metrics for "improvement versus redistribution"); prediction share of the context's majority label (neutral in every context); per-label precision and recall; confusion matrices; transition decomposition between any two conditions (correct and incorrect gains and losses per label).

### 4.3 Primary confirmatory family

Per cue context (the five of Section 3.4) and per confirmatory model, replicate 1, accuracy, two-sided, Bonferroni over four contrasts:

1. S2-X minus S2-B: cultural content without cues versus the matched base (the first question).
2. S2-L minus S2-B: label cues alone versus the matched base.
3. S2-XL minus S2-X: what adding cues to content changes.
4. S2-X minus S2-M: matched versus mismatched cultural content (whether a content effect is specific to the right cultural exposition).

The family is defined on the cue contexts and the confirmatory models only. The USA content check and every contrast on a generalisation or continuity model are secondary estimands (Section 4.4) and carry no p-value.

Inference: percentile scenario-cluster bootstrap (10,000 resamples, seed 42) and cluster-swap permutation (19,999 assignments, plus-one correction), implemented in `tools/study1_reference.py`. The script that produced the manuscript's intervals (`audit_recovered.py`) was not preserved with the archive. The reference implementation follows the method as the manuscript describes it; applied to the Study 1 archive it reproduces every published point estimate and count exactly, the published interval bounds to within 0.11 percentage points, and the pooled permutation p-value as 0.0050 against the published 0.0040 (`analysis_study2/STUDY1_REPRODUCTION.md`). Differences of this size are those of a different random stream; no seed was searched. Study 2 uses this implementation only, and a later report of the Study 1 quantities quotes the values it produces.

### 4.4 Pre-specified secondary estimands (cluster-bootstrap intervals, no p-values)

- Interaction: (S2-XL minus S2-L) minus (S2-X minus S2-B), with all four conditions kept together within each cluster.
- Anchor contrasts: S2-X minus S2-A and S2-B minus S2-A (the analogues of C3 minus C1 and C2 minus C1): improvement over no context is distinguished from improvement over a country cue.
- Mismatched content against the base: S2-M minus S2-B (what culturally mismatched exposition of comparable length does by itself).
- Balanced accuracy, macro-F1, majority-label share and transition tables for every contrast above.
- Stability: item-level agreement between replicates 1 and 2 and the accuracy spread, per cell.
- Wrapper rebuild: S2-H minus S2-XL, descriptive.
- Drift: S2-H on the Study 2 models versus the archived Study 1 C3 results, descriptive only (accuracy difference and item-level disagreement), never a contrast.
- USA content check: S2-X minus S2-B and the anchor contrasts in the USA, per model.
- Generalisation models: the four contrasts of Section 4.3 and the estimands above, per model. Agreement between replicates 1 and 2 is reported first for these models, because their sampling is not fixed.
- Continuity model: the same contrasts and estimands on the Study 1 model; S2-H against the archived C3 records of the same model identifier is the direct drift comparison.
- Cue dose: the number of cue units per class and the token length of the cues slot, per context, shown next to every contrast that involves cues.
- Pooled results across contexts: exploratory.

### 4.5 Sensitivity analysis before the run

Using Study 1 bootstrap standard errors as assumptions only, a table of the smallest differences detectable with 80% power at the family-adjusted alpha for 400 rows per cell, under two or three stated disagreement-rate scenarios. Presented as what the design can and cannot resolve.

### 4.6 Competing scenarios and what would support each

| Scenario | Pattern that would support it |
|---|---|
| Matched cultural content helps | S2-X minus S2-B positive with an interval excluding zero, balanced accuracy not falling, and S2-X minus S2-M positive with an interval excluding zero |
| Added exposition helps irrespective of cultural match | S2-X minus S2-B and S2-M minus S2-B both positive, S2-X minus S2-M interval spans zero (consistent with a length or framing effect; not evidence for culture-specific content) |
| Cues account for most of the change | S2-L minus S2-B close to S2-XL minus S2-B; S2-X minus S2-B near zero; majority-label share rises mainly where cues are present |
| Content and cues interact | interaction interval excludes zero |
| Model-dependent | the above patterns differ by model |
| Nothing detectable | all primary intervals span zero (reported as such; not an equivalence claim) |

A non-significant contrast is never reported as evidence of no effect.

## 5. Stopping, deviation and change rules

The scope of this protocol (contexts, conditions, models and their roles, replicates) is final once registered. No model or condition is added after the freeze date; no cell is re-run to rescue a result. Every deviation is logged in `docs/DEVIATIONS.md` with timestamp and reason. A code change after 1.1.0-rc1 produces 1.1.0-rc2 with its own hash; affected cells are re-run in full and the change is documented. Results are reported whatever they show.

## 6. Versions, data and release

- Study 1 archive: immutable; identity fixed by the sha256 manifest from Phase 1 Task 0.
- Study 2 data: `study2_runs/<study_id>/<run_id>/<model_id>/`, with per-record provenance (redacted request, raw response text before parsing, provider identifiers, usage as returned, timestamps, retries, decoding settings, prompt and code hashes). Fields a provider does not supply are null and listed, never inferred.
- Emometria: 1.1.0-dev (build and tests) -> 1.1.0-rc1 (frozen for Study 2 after the pilot) -> 1.1.0 (public release with Zenodo DOI, after verification of code, documentation, secrets and reproducibility; may precede the article's final submission).
- Two explicit modes: offline analysis of existing predictions (no network) and live experiment (paid; requires an approved decisions file and an explicit run confirmation). Reproducing a table never triggers an API call.
- Outputs for the community: the data with provenance, analysis tables, a uniform evaluation report per comparison (prompts compared, data source, metrics, labels gained and lost, uncertainty, stability, provenance coverage), figures, and a research kit (installation, synthetic example, offline table reproduction, documented procedure for a new run).

## 7. What Study 2 will not claim

No claim about the model's internal mechanism; no claim about cultural understanding as a construct; no generalisation to untested contexts, prompts or models; no description of benchmark subsets as representative populations; no claim that the absence of detected cues proves the absence of leakage; no claim that the mismatched-content control isolates cultural knowledge completely (it holds the wrapper and the amount of exposition comparable, and the visible mismatch between country and content is itself part of that condition).

## 8. Roles

The PI decides the sentence partition (Gate A), scope, models, budget and the start of the live run (Gate B), and every scientific claim. The development agent implements and tests against this protocol and stops at the gates. The supervisor of the originating dissertation is asked for feedback on the question and the design; this implies no approval of the results.

## 9. Budget

Fixed at Gate B from measured input tokens (provider token counters on the final prompts, in dry run), the chosen models' list prices, the output limit, reasoning-token behaviour, replicate counts and a retry margin. The earlier estimate of 20 to 30 dollars belonged to a smaller design and is not a budget for this protocol.

## 10. Decisions adopted

| # | Decision | Adopted | Alternative considered |
|---|---|---|---|
| 1 | Scope | five cue contexts plus the USA content check (Section 3.4) | Germany and Mexico only, decided now and not expanded later |
| 2 | Models | two confirmatory models from different families at temperature 0, chosen at Gate B by the Section 3.5 criteria, freeze date recorded; roles added in version 1.2 (decision 11) | three models in one family of tests (cost rises by half) |
| 3 | Replicates | replicate 2 for the four factorial conditions in all contexts; S2-A, S2-M and S2-H replicate 1 only | replicate 2 for Germany and Mexico only |
| 4 | Continuity run | include if a Study 1 model is still served under its exact identifier | omit |
| 5 | Anchor S2-A | include (needed for the "over no context" question) | omit |
| 6 | Historical bridge S2-H | include, replicate 1 only | omit |
| 7 | Identifiers | S2-A, S2-B, S2-X, S2-L, S2-XL, S2-M, S2-H (file codes s2a, s2b, s2x, s2l, s2xl, s2m, s2h) | numeric ids (5 to 8 plus 3), as in the Phase 1 draft |
| 8 | Pilot set | synthetic scenarios, about 20 x 1 context, stored as `data/synthetic/pilot_scenarios.json` | 20 CuLEmo rows of one context, kept ineligible for analysis |
| 9 | Specificity control S2-M (version 1.1) | include for the five cue contexts, verbatim donor content under the fixed rotation of Section 3.3, replicate 1; S2-X minus S2-M joins the primary family (Bonferroni over four) | omit and document length differences only; or rewrite donor content to name the target country (rejected: it would fabricate cultural claims) |
| 10 | Independent coding of the partition (version 1.1) | at least two blind model-assisted codings before the PI's decision, agreement reported; a second human coding reported as post hoc if done after the freeze | single coder with an automatic proposal only |

| 11 | Decoding regimes and model roles (version 1.2) | temperature 0 stays the registered decoding of the primary family; up to two current models that reject a temperature setting run as generalisation models at the provider default and are secondary; the continuity model keeps the Study 1 decoding | drop temperature 0 and run only the newest models at the provider default (rejected: it would give up deterministic decoding and the like-for-like link to Study 1); or keep temperature 0 and leave the newest models out (rejected: the findings could not be related to models in current use) |
| 12 | Template (version 1.2) | opening and closing bridge sentences as slots of their own, present only where a slot is filled; no wrapper closing | bridge sentences in every condition, including S2-A and S2-B, where they would refer to knowledge that is not there |
| 13 | Line between content and cue (version 1.2) | the three-part rule of Section 3.2; reading guidance that follows from the described communication style is content and is listed as a boundary sentence | treat every sentence that mentions the classification task as a cue (rejected: it would move ordinary exposition out of the content condition in some contexts and not in others) |
| 14 | Resampling implementation (version 1.2) | `tools/study1_reference.py`, seed 42, validated against the Study 1 archive (Section 4.3) | search for a seed that reproduces the published second decimals (rejected) |
| 15 | Scope of the primary family (version 1.2) | five cue contexts and the confirmatory models; the USA content check is secondary | Bonferroni over four in the USA, where only one of the four contrasts exists |

Decisions 1 to 8 were adopted on 24 October 2026 (version 1.0); decisions 9 and 10 on 28 November 2026 (version 1.1); decisions 11 to 15 on 28 November 2026 at Checkpoint 1 (version 1.2). Any later change before registration produces a new version of this file; after registration it is a deviation.

## 11. Changes from version 1.1

1. Model roles: confirmatory (temperature 0, primary family), generalisation (provider default sampling, secondary) and continuity (Sections 3.5, 3.6, 3.7, 4.4; decision 11). Reason: the newest models of two provider families no longer accept a temperature setting.
2. The template names the two bridge slots and has no wrapper closing; the bridge rule and the handling of sentence order are stated (Section 3.1; decision 12).
3. The line between content and cue is stated as a rule, with boundary sentences listed in the partition record; the three ways of resolving a mixed sentence are named; the post-build detector check is stated (Section 3.2; decision 13).
4. The agreement computation for the blind codings is specified (Section 3.2).
5. A reserve model may be piloted where a decoding property is unverified (Section 3.5).
6. The primary family is scoped to the five cue contexts and the confirmatory models; the USA content check is a secondary estimand (Sections 4.3, 4.4; decision 15).
7. The resampling implementation is `tools/study1_reference.py`; its validation against the Study 1 archive is stated (Section 4.3; decision 14).
8. Secondary estimands added: generalisation models, continuity model, cue dose (Section 4.4).
9. Wording: references to "version 1.0" as the carrier of the scope now read "this protocol" (Sections 3.4, 3.5, 5), and the status line describes the version rule correctly.

No condition, context, contrast of the primary family, metric or replicate rule changed.

### Record: changes from version 1.0 to version 1.1

1. New condition S2-M (mismatched content) for the five cue contexts, replicate 1 only (Sections 3.3, 3.7). Volume per model rises from 21,200 to 23,200 calls.
2. The primary confirmatory family has four contrasts instead of three; S2-X minus S2-M is the fourth (Section 4.3). S2-M minus S2-B is a secondary estimand (Section 4.4).
3. The competing scenarios distinguish matched cultural content from added exposition irrespective of cultural match (Section 4.6).
4. Independent blind coding of the sentence partition with reported agreement (Section 3.2).
5. One further item in the list of claims Study 2 will not make (Section 7).
