# Study 2b Protocol, version 1.0

**Extension of Study 2 to the flagship reasoning models of three provider families**

Principal investigator: Rozi Qzamil. Platform: Emometria. Date: 28 November 2026.

Study 2b extends Study 2 (OSF registration DOI 10.17605/OSF.IO/HETK3; protocol version 1.2, sha256 `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df`). It is a separate study with its own registration, made before any of its data exist. Everything that this file does not state is exactly as in the Study 2 protocol.

## 1. Why this extension

Study 2 registers temperature 0 as the decoding of its primary family. The pilot of Study 2 showed that the newest models of all three provider families cannot run without reasoning, and two of the families no longer accept a temperature setting. Under the rules fixed before that pilot, Study 2 therefore contains no OpenAI model and no model of the highest tier. Study 2b asks the same four questions on the most capable generally available model of each family, in the only regime those models offer.

## 2. What is identical to Study 2

Benchmark items and gold labels (CuLEmo as archived for Study 1, 400 English rows per context); the six contexts and the conditions each of them runs; the 38 prompt files, byte for byte (PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`); the user message; interleaving by item with the seeded shuffle; replicate 1 of every condition and replicate 2 of S2-B, S2-X, S2-L and S2-XL in the five cue contexts; the measures and the normalisation of responses; the metrics, including the six-label rule for balanced accuracy and macro-F1; the unit of resampling; the resampling implementation `tools/study1_reference.py` with seed 42; the handling of invalid outputs, of replies that end on the output limit, of transport failures and of missing items; the pause rules; and the list of claims that will not be made.

## 3. What differs

### 3.1 Models

Three models, one per provider family: the family's most capable generally available text model on the model listing of 28 November 2026 (the snapshot already stored under `docs/gate_b/`), not marked preview, beta or experimental, reachable on an existing code path. First choices and, fixed now, one replacement each:

| family | first choice | replacement |
|---|---|---|
| Anthropic | `claude-opus-5-5` | `claude-opus-5` |
| OpenAI | the most capable generally available OpenAI text model in the snapshot (`openai/gpt-6.2-sol` unless the snapshot shows a higher generally available tier) | the next tier below it |
| Google | `google/gemini-4-argon` | `google/gemini-4-carbon` |

A first choice is replaced only under the pilot rule of Section 3.4. A family whose first choice and replacement both fail is reported as absent; no third model is tried. There is no continuity model in Study 2b.

### 3.2 Decoding

Reasoning runs at the smallest level the provider documents for the model. Sampling: temperature 0 where the provider accepts it together with reasoning; otherwise the provider default, with no sampling parameter sent. One output limit per model, set by the rule of Section 3.4, identical across conditions and never changed during a run. Reasoning tokens billed are recorded per call. The three models are not presented as identically configured; the decoding table of the freeze file states each one.

### 3.3 Inference

Study 2b has its own confirmatory family: per cue context (Germany, UAE, Ethiopia, India, Mexico) and per model, replicate 1, accuracy, two-sided, Bonferroni over the same four contrasts (S2-X minus S2-B; S2-L minus S2-B; S2-XL minus S2-X; S2-X minus S2-M). Because decoding is not deterministic in this study, the agreement between replicates 1 and 2 is reported before any contrast. All secondary estimands of Study 2 apply, except the drift comparison with archived records, which has no counterpart here.

Comparisons between the models of Study 2 and those of Study 2b are descriptive. A difference between the two sets cannot be attributed to reasoning, because model generation, provider, sampling and output limit differ as well.

### 3.4 Pilot and its rules (fixed before the pilot)

Synthetic scenarios only (the Study 2 pilot set, 20 scenarios, context Germany, all seven conditions, replicate 1, interleaved), per model. The pilot starts with an output limit of 2048 tokens. If any pilot call uses more than half of the limit, the limit is doubled and the pilot of that model is repeated; the limit is frozen at the first value for which every call ends with finish reason stop and uses at most half of the limit, up to 8192. A model is replaced (Section 3.1) if it cannot be reached, if it returns more than 5 percent invalid replies at the frozen limit, or if it does not satisfy the limit rule at 8192. Pilot records are ineligible for analysis and are not used to choose wording.

### 3.5 Timing and foreknowledge

Study 2b is registered while the data collection of Study 2 is in progress. No outcome of Study 2 (no accuracy figure, contrast or table) is computed or inspected by anyone before the registration of Study 2b; the analysis of Study 2 starts only after that registration is recorded. The research run of Study 2b starts after the data collection of Study 2 is complete, so that the two runs never compete for provider capacity. The Study 1 results are known, as disclosed for Study 2.

### 3.6 Code, data and budget

Code: branch `study2b` created from tag `v1.1.0-rc5`, in its own working folder. The only changes are the model entries and what their decoding requires; every changed line is listed in the Study 2b freeze file, and prompts, analysis and resampling code are verified identical to `v1.1.0-rc5` by hash. Frozen as tag `v1.1.0-s2b1` before the pilot report. Data: `study2_runs/S2B-PILOT/` and `study2_runs/S2B-2026/`. Analysis outputs: `analysis_study2/S2B-2026/`.

Budget: the pilot may spend at most 8 USD. Ceilings per model are set by the PI after the pilot, from measured cost, and each run pauses at 90 percent of its ceiling.

Volume: 15,200 calls in replicate 1 and 8,000 in replicate 2 per model; 69,600 calls for three models.

## 4. Competing scenarios

The six scenarios of Study 2 protocol Section 4.6, with the patterns that would support each, apply per model. In addition, descriptively: whether the pattern found for a model of Study 2b resembles the pattern of the models of Study 2.

## 5. Change rules

A change to this design before registration produces a new version of this file with a new hash. After registration any change is a deviation, recorded with its date and reason and reported next to the results it could affect. No model is added after registration.
