# Checkpoint B1 report, second issue (Study 2b, protocol 1.1)

**Models of the research run: claude-fable-5-2 (output limit 2048), openai/gpt-6.2-astra (2048) and google/gemini-4-argon (8192), each in arm Low and arm High. Gemini 4 Carbon was replaced by Argon because it did not meet the limit rule in arm High at 16384: the same pilot call used the whole limit and ended on it at every rung. Every arm Low call of all three models billed 0 reasoning tokens. In arm High, Argon reasoned on every call (mean 324), Fable 5.2 on 42 of 140 (mean 23) and Astra on 12 of 140 (mean 2.9). Pilot spend 5.75 USD of 40.**

28 November 2026. Protocol docs/STUDY2B_PROTOCOL.md 1.1 (sha256 `f308e2ef...a870876`, verified; found as `emometria-release/STUDY2B_PROTOCOL_v1.1.md`, so in the main repository's root, not the parent folder itself). Tag v1.1.0-s2b2. No research call has been made; none is made before you return the size of arm High, the ceilings, and the OSF URL and DOI.

Points for the PI:

1. **Google family runs the replacement.** In arm High, Gemini 4 Carbon kept reasoning until it hit the limit on one call (S2-XL, scenario 3) at 2048, 4096, 8192 and 16384. Each time the call ended on the limit (finish reason `length`, about 99.9 percent of the tokens being reasoning), and the pass stopped at that call, the 15th of the pass. Under protocol 3.4 Carbon does not pass and Argon replaces it. Argon passed in both arms at 8192. Carbon's arm Low was not piloted, because the replacement passed and the rule only needs it if the replacement fails.
2. **Two of the three reasoning contrasts may come out close to uninformative.** By the registered rule (High bills more reasoning per call than Low), all three models count as informative, since every Low call billed 0. Astra, however, reasoned on only 12 of 140 High calls (mean 2.9 tokens) and Fable 5.2 on 42 of 140 (mean 23.1). If this holds on the CuLEmo rows, their arm High will differ little from arm Low in what it does, and the contrast will mostly measure run-to-run variation. That is why replicate agreement is reported next to it.
3. **Disclosure (d) checked against the committed note.** Commit 1c3a588 added no documentation file; it changed two of them. I read only the lines it added. They agree with your text and add two details: the four invalid claude-sonnet-4-6 replies were in context **English**, and they were printed as raw text at the start of stage 1, before your hold instruction. The registration text uses the committed wording.
4. **Same model family as the agent.** The development agent is `claude-opus-5-5`, the Anthropic replacement, which was not run. The text discloses the advisor configured for `claude-fable-5-2` as you worded it.
5. **Cost.** The size of arm High is the largest lever: arm Low plus arm High costs an expected 591.64 USD at full size, 470.53 at replicate 1 and 400.39 at primary (Section 5).

## 1. Models kept and replacements

| family | first choice | pilot outcome | replacement | used | model of the research run | output limit |
|---|---|---|---|---|---|---|
| Anthropic | `claude-fable-5-2` | passed at 2048 (both arms 140 of 140 valid; account reaches the model) | `claude-opus-5-5` | no | `claude-fable-5-2` | 2048 |
| OpenAI | `openai/gpt-6.2-astra` | passed at 2048 (both arms 140 of 140 valid) | `openai/gpt-6.2-sol` | no | `openai/gpt-6.2-astra` | 2048 |
| Google | `google/gemini-4-carbon` | did not pass: limit rule not met in arm High at 16384 | `google/gemini-4-argon` | yes; passed at 8192 (both arms 140 of 140 valid) | `google/gemini-4-argon` | 8192 |

Evidence for every model, its request fields per arm, and the data-retention requirement of claude-fable-5-2 are in docs/STUDY2B_MODELS.md. One line per open choice is in docs/STUDY2B_DECISIONS_LOG.md.

## 2. Decoding per model and arm (frozen at v1.1.0-s2b2)

| model | arm | reasoning field sent | sampling | output limit | limit counts reasoning | prices in / out / cache write / cache read (USD per 1M) |
|---|---|---|---|---|---|---|
| `claude-fable-5-2` | Low | `thinking: {type: adaptive}`, `output_config: {effort: low}` | none sent (rejected) | 2048 | yes | 8.00 / 40.00 / 10.00 / 0.20 |
| `claude-fable-5-2` | High | same, `effort: high` | none sent | 2048 | yes | as above |
| `openai/gpt-6.2-astra` | Low | `reasoning: {effort: low}` | none sent (not supported) | 2048 | yes | 8.00 / 40.00 / 10.00 / 0.40 |
| `openai/gpt-6.2-astra` | High | `reasoning: {effort: high}` | none sent | 2048 | yes | as above |
| `google/gemini-4-argon` | Low | `reasoning: {effort: low}` | `temperature: 0` | 8192 | yes | 2.00 / 10.00 / 0.1875 / 0.10 |
| `google/gemini-4-argon` | High | `reasoning: {effort: high}` | `temperature: 0` (accepted at high: 140 of 140 calls) | 8192 | yes | as above |

Replacements (`claude-opus-5-5`, `openai/gpt-6.2-sol`) and `google/gemini-4-carbon` have the same fields with their own prices. Anthropic: API version 2026-10-21, as the pinned SDK sends it, and no refusal fallback. OpenRouter: `usage: {include: true}` and a read timeout of 600 s.

## 3. Pilot, protocol 1.1 (tag v1.1.0-s2b2; 20 synthetic scenarios, Germany, seven conditions, replicate 1)

Run ids are `run-20261128-s2b2-<model>-<arm>-L<limit>`; records are in `study2_runs/S2B-PILOT/` (not committed) and the summary in `docs/s2b_pilot_summary.json`. Every returned model string equals the requested one, and there were no transport failures or retries.

| model | arm | limit | calls | valid | invalid | output tokens min / mean / max | reasoning tokens min / mean / max | finish reasons | largest share of limit | rule | cost (USD) | per call (USD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-4-carbon | High | 2048 | 15 (stopped) | 14 | 1 | 238 / 601.7 / 2048 | 233 / 596.8 / 2045 | stop 14, length 1 | 100 % | over half: double | 0.1121 | 0.007474 |
| gemini-4-carbon | High | 4096 | 15 (stopped) | 14 | 1 | 322 / 787.5 / 4096 | 317 / 782.6 / 4093 | stop 14, length 1 | 100 % | over half: double | 0.1400 | 0.009332 |
| gemini-4-carbon | High | 8192 | 15 (stopped) | 14 | 1 | 219 / 1042.9 / 8192 | 214 / 1038.1 / 8189 | stop 14, length 1 | 100 % | over half: double | 0.1783 | 0.011887 |
| gemini-4-carbon | High | 16384 | 15 (stopped) | 14 | 1 | 355 / 1610.4 / 16384 | 350 / 1605.5 / 16381 | stop 14, length 1 | 100 % | **not met at 16384** | 0.2634 | 0.017562 |
| gemini-4-argon | High | 2048 | 20 (stopped) | 20 | 0 | 99 / 267.7 / 1204 | 94 / 262.7 / 1199 | stop 20 | 58.8 % | over half: double | 0.0827 | 0.004134 |
| gemini-4-argon | High | 4096 | 29 (stopped) | 29 | 0 | 86 / 347.9 / 2165 | 81 / 342.9 / 2160 | stop 29 | 52.9 % | over half: double | 0.1410 | 0.004860 |
| **gemini-4-argon** | **High** | **8192** | 140 | 140 | 0 | 81 / 329.6 / 2083 | 76 / 324.3 / 2078 (140 of 140 calls > 0) | stop 140 | 25.4 % | **met; limit 8192** | 0.6586 | 0.004704 |
| **gemini-4-argon** | **Low** | **8192** | 140 | 140 | 0 | 5 / 5.2 / 6 | 0 / 0 / 0 | stop 140 | 0.1 % | **met** | 0.2045 | 0.001461 |
| **gpt-6.2-astra** | **High** | **2048** | 140 | 140 | 0 | 5 / 8.3 / 208 | 0 / 2.9 / 201 (12 of 140 calls > 0) | stop 140 | 10.2 % | **met; limit 2048** | 0.9301 | 0.006644 |
| **gpt-6.2-astra** | **Low** | **2048** | 140 | 140 | 0 | 5 / 5.2 / 6 | 0 / 0 / 0 | stop 140 | 0.3 % | **met** | 0.9130 | 0.006521 |
| **claude-fable-5-2** | **High** | **2048** | 140 | 140 | 0 | 4 / 27.6 / 300 | 0 / 23.1 / 295 (42 of 140 calls > 0) | end_turn 140 | 14.6 % | **met; limit 2048** | 0.4905 | 0.003504 |
| **claude-fable-5-2** | **Low** | **2048** | 140 | 140 | 0 | 4 / 4.5 / 5 | 0 / 0 / 0 | end_turn 140 | 0.2 % | **met** | 0.2990 | 0.002136 |

The only Carbon reply counted invalid is the call that ended on the limit, which produced no label. When the runner paused at 16384, its message still said "double the limit". That is a wording point in the pause text only: the ladder ends at 16384, and the summary tool applies the rule correctly ("limit rule not met at 16384"). It changes no record.

Mean reasoning tokens per call in arm High, by condition (s2a / s2b / s2x / s2l / s2xl / s2m / s2h):
- **Fable 5.2:** 25.4 / 18.1 / 11.4 / 54.0 / 10.6 / 21.6 / 20.4
- **Astra:** 11.3 / 1.3 / 2.4 / 2.5 / 0.6 / 0.5 / 1.6
- **Argon:** 265.4 / 302.6 / 275.8 / 543.0 / 333.9 / 271.0 / 278.4

**Pilot of protocol 1.0** (tag v1.1.0-s2b1, arm Low only, kept unchanged; runs `run-20261128-s2b1-*`): claude-opus-5-5, openai/gpt-6.2-astra and google/gemini-4-argon, each 140 of 140 valid at 2048 with every call ending normally. Reasoning tokens: Opus 5.5 0 / 9.0 / 115; Astra and Argon 0 on every call. Cost 0.2179, 0.9130 and 0.2045 USD.

**Spend:** protocol 1.1 4.4132 USD, protocol 1.0 1.3355 USD, total **5.7487 USD** of the 40 USD limit. Of the 1.1 spend, OpenRouter took 3.6237 USD and Anthropic 0.7895 USD.

## 4. Pass and replacement rules applied

| model | arm High passes (limit: result) | limit | arm High at limit | arm Low at limit | verdict |
|---|---|---|---|---|---|
| gemini-4-carbon | 2048 over half; 4096 over half; 8192 over half; 16384 not met | none | n/a | not piloted | does not pass; replaced |
| gemini-4-argon (replacement) | 2048 over half; 4096 over half; 8192 met | 8192 | met, 0 % invalid | met, 0 % invalid | passes at 8192 |
| gpt-6.2-astra | 2048 met | 2048 | met, 0 % invalid | met, 0 % invalid | passes at 2048 |
| claude-fable-5-2 | 2048 met | 2048 | met, 0 % invalid | met, 0 % invalid | passes at 2048 |

## 5. Expected cost and proposed ceilings (expected x 1.3; the runner pauses at 90 percent)

The method is the same as at the first issue. Measured pilot usage per condition, at the frozen limit, is projected to the research cells: input cost is scaled by each cell's estimated input tokens, and output cost (reasoning included) is the measured mean. No retry margin is added.

Arm Low (always the full design, 23,200 calls per model):

| model | account | expected (USD) | per call | proposed ceiling (USD) | pause at |
|---|---|---|---|---|---|
| claude-fable-5-2 | Anthropic | 52.51 | 0.002263 | 68.26 | 61.44 |
| openai/gpt-6.2-astra | OpenRouter | 152.29 | 0.006564 | 197.98 | 178.18 |
| google/gemini-4-argon | OpenRouter | 34.87 | 0.001503 | 45.33 | 40.80 |
| sum | | 239.67 | | 311.57 | |

Arm High at each size (expected / proposed ceiling, USD):

| model | account | full (23,200 calls) | rep1 (15,200) | primary (10,000) |
|---|---|---|---|---|
| claude-fable-5-2 | Anthropic | 84.36 / 109.67 | 54.01 / 70.21 | 37.40 / 48.63 |
| openai/gpt-6.2-astra | OpenRouter | 154.85 / 201.30 | 104.87 / 136.33 | 72.50 / 94.25 |
| google/gemini-4-argon | OpenRouter | 112.76 / 146.59 | 71.98 / 93.58 | 50.82 / 66.07 |
| sum | | 351.97 / 457.56 | 230.86 / 300.12 | 160.72 / 208.95 |

What the accounts must cover, arm Low plus arm High at each size of arm High (expected / at the proposed ceilings, USD):

| size of arm High | Anthropic | OpenRouter | total |
|---|---|---|---|
| full | 136.87 / 177.93 | 454.77 / 591.20 | 591.64 / 769.13 |
| rep1 | 106.52 / 138.47 | 364.01 / 473.22 | 470.53 / 611.69 |
| primary | 89.91 / 116.89 | 310.48 / 403.63 | 400.39 / 520.52 |

The pilot spend is on top of these: 1.01 USD on Anthropic and 4.74 USD on OpenRouter, both pilots together. The projection assumes the CuLEmo rows lead to about as much reasoning as the synthetic scenarios. Argon arm High already varied between 76 and 2,078 reasoning tokens per call, and a run whose cost rises pauses at 90 percent of its ceiling.

## 6. Identity check

`tests/test_study2b.py` performs the same identity check as at the first issue: 75 prompt files, 7 data files, tools/study1_reference.py, study2_analysis.py, study2_sensitivity.py, study2_report.py, study2_figures.py, build_study2_prompts.py, study2_guard.py, study1_manifest.json, run_experiment.py, config.py, the requirements files and docs/STUDY2_PROTOCOL.md. All are byte-identical to v1.1.0-rc5, and no prompt or data file was added. One thing changed: the list of allowed new files now includes the one added analysis file, `study2b_reasoning_contrast.py`. The only modified code files are study2_config.py (appended lines only; every rc5 line unchanged and `MODELS` equal to rc5), run_study2.py, study2_providers.py and __about__.py. Every changed line is listed in docs/STUDY2B_FREEZE.md. The Study 1 archive check passes.

## 7. Tests

354 passed: the 159 Study 2 tests, unchanged, and 195 Study 2b tests. The new tests cover:
- the twelve entries and their request bodies, both arms equal apart from the reasoning level;
- the ladder to 16384, with one frozen limit per model for both arms;
- a pass stopping at the first call over half the limit (exactly half is allowed);
- the pass rule (the model string, more than 5 percent invalid, arm Low at the model's limit) and the replacement table;
- the three sizes of arm High: the runner's checks of replicate, contexts and conditions, the size recorded in the manifest, a resume refused when the size changes, arm Low recorded as full, and the call counts 23,200, 15,200 and 10,000;
- the reasoning contrast on synthetic records with a known answer: each difference of contrasts is exact, and equals the difference of the two arms' own Study 2 contrasts;
- each size of arm High in the contrast, the uninformative marking, and clusters kept together across arms (missing items drop out of both arms);
- refusal of S2B-PILOT, of synthetic records, of duplicate runs per model and arm, and of Study 2 paths;
- an end-to-end run from runner records to the written tables;
- the Study 2 timeout, still 120 s.

No test opens a network connection.

## 8. Tag

`v1.1.0-s2b2` (annotated) is commit `9a9638af81853aef81cf112571e2cf1e3ca54867`, tree `59383ab5a496aaff6babaceb2ed619670bc8a572`, package version 1.1.0-s2b2. `v1.1.0-s2b1` (commit `faa249cc...`) stays. The documentation commit that follows changes no code, prompt, data or requirements file, so the runner's freeze check still passes. It records the frozen limits (Fable 5.2 2048, Astra 2048, Argon 8192), this report, the pilot summary and the registration packet. Nothing was merged, rebased or pushed.

## 9. Registration packet

- `docs/STUDY2B_PREREGISTRATION.md`: rewritten from protocol 1.1 and the new freeze file, under the new title. It carries:
  - disclosures (a) to (e);
  - the measured reasoning tokens per model and arm;
  - placeholders `{{ARM_HIGH_SIZE}}` (3 places), `{{PER_ENTRY_CEILINGS_CONFIRMED}}` (2) and the OSF URL, DOI and timestamp.
- `docs/osf_packet_s2b/`: the 22 field files rewritten in plain text, with no tables and no em or en dashes. `{{ARM_HIGH_SIZE}}` appears in files 02, 07, 09, 10, 11, 13, 21 and 22; `{{PER_ENTRY_CEILINGS_CONFIRMED}}` in 12 and 22. `CHOICES.md` is unchanged and identical to Study 2. `FILES_TO_UPLOAD.md` has been updated.

## 10. Boundaries

- **Main checkout.** I worked only in the worktree; nothing in the main checkout or in `emometria-ui` was edited, staged, checked out or reset, and no process was touched. From the main checkout I only copied the protocol file and read commit 1c3a588: its message, its file list and the lines it added. I opened nothing under any `study2_runs/` and computed no Study 2 outcome.
- **Earlier pilot records.** The version 1.0 pilot records are unchanged.
- **Keys and network.** No key was printed. The only network calls were the paid pilot calls.

```
COMPLETED: protocol 1.1 adopted (hash verified); twelve entries (model x arm), size of arm High as a run-time setting recorded in the manifest, reasoning-contrast analysis, 354 tests, freeze and tag v1.1.0-s2b2 (commit 9a9638af, tree 59383ab5); pilot under v1.1.0-s2b2 (Fable 5.2 and Astra pass at 2048; Carbon fails arm High at 16384 and is replaced by Argon, which passes at 8192; 5.75 USD of 40 in total); registration text and OSF packet rewritten; this report
BLOCKS: none
NEXT: PI chooses the size of arm High (full, rep1 or primary; expected total 591.64, 470.53 or 400.39 USD), sets the six ceilings (proposed in Section 5), registers Study 2b on OSF and returns the URL, DOI and timestamp; then I fill the placeholders, record the registration and wait for Study 2's data collection to end before S2B-2026
SCHEDULE: none from the pilot; the research run waits for the end of Study 2's data collection; the budget needed is 400 to 592 USD expected, depending on the size of arm High
```

---

## Third issue: protocol 1.2

29 November 2026. Protocol docs/STUDY2B_PROTOCOL.md version 1.2, sha256 `17d0a76c0640c94264bceda9c1afe4d27e52ed4e1b6a90f079495fbc553641ad` (verified). It was found as `emometria-release/STUDY2B_PROTOCOL_v1.2.md`, in the main repository's root, and copied. No paid call was made in this round. No research call is made before you return the OSF URL, DOI and timestamp.

### What changed

- **Reasoning uptake (protocol 1.2 Section 3.3).** `study2b_reasoning_contrast.py` now reports, on every row of both reasoning-contrast tables, the share of calls that billed at least one reasoning token in each arm (`reasoning_share_high`, `reasoning_share_low`). The share is computed over the answered replicate 1 calls of the cells the estimand uses: s2x and s2b of each arm for "s2x minus s2b", one cell per arm for a condition. A row whose arm High share is below one half is marked "low reasoning uptake" (`low_reasoning_uptake`, `uptake_marking`). Exactly one half is not marked, and the row is kept. The "uninformative about reasoning" mark is unchanged. Transport failures return no usage, so they are not counted as calls (decisions log).
- **Package version 1.1.0-s2b3.** run_study2.py, study2_providers.py and study2_config.py are not changed (table below). The size of arm High is fixed as full, and the six ceilings are recorded in docs/STUDY2B_FREEZE.md and in the registration text.
- **Merge notes.** The two wording points found in the pilot (the pause text at the last rung of the ladder; the `--output-limit` help text that omits 16384) are recorded in docs/STUDY2B_MERGE_NOTES.md for the release merge, not fixed.
- **Registration text and packet.** docs/STUDY2B_PREREGISTRATION.md and docs/osf_packet_s2b/ are rewritten from protocol 1.2 (items 4a to 4i of your message). No placeholder remains except the OSF URL, DOI and timestamp.
- **Pilot figures, read off the summary of the second issue.** Fable 5.2 arm High billed reasoning on 42 of 140 pilot calls (share 0.30) and Astra on 12 of 140 (0.09), both below one half. Argon arm High billed reasoning on 140 of 140 (1.00), and every arm Low call of all three models billed none (0.00). If the CuLEmo rows behave alike, the Fable 5.2 and Astra reasoning contrasts will carry the mark.

### Tests and identity check

- **Tests:** 366 passed, made of the 159 Study 2 tests unchanged and 207 Study 2b tests. The 12 new tests are:
  - the share and the mark on synthetic records with a known answer: shares 200/400 (exactly one half, not marked), 199/400 (marked), 201/400, 400/400 and 0/400;
  - the share counted over the cells of each estimand, with transport failures and replicate 2 left out;
  - a model with a share of zero, carrying both marks;
  - a model with low uptake that stays informative;
  - run_study2.py, study2_providers.py and study2_config.py byte-identical to v1.1.0-s2b2.
  
  The protocol hash test now checks version 1.2.
- **Identity check against v1.1.0-rc5:** unchanged and passing (99 identity tests). No prompt, data, Study 2 analysis or resampling file differs. The Study 1 archive check passes.

| file | sha256 at v1.1.0-s2b2 | sha256 at v1.1.0-s2b3 |
|---|---|---|
| run_study2.py | `79c320796a3a94f843726321939437d17a8952afd44d0590fc09f8a65c618f86` | `79c320796a3a94f843726321939437d17a8952afd44d0590fc09f8a65c618f86` |
| study2_providers.py | `12b5fffeff32db826492723c21d504521ebce4c5c35258dbacdd9f162bf5ac16` | `12b5fffeff32db826492723c21d504521ebce4c5c35258dbacdd9f162bf5ac16` |
| study2_config.py | `6c08ec2a372f925efdf0058e297cf4d31dd3d18fe2b97b7f14ffa5423ce07c10` | `6c08ec2a372f925efdf0058e297cf4d31dd3d18fe2b97b7f14ffa5423ce07c10` |

Code files that differ between the two tags: `__about__.py` (version string), `study2b_reasoning_contrast.py` (uptake rule) and `tests/test_study2b.py`. This is exactly the list of protocol 1.2 Section 3.6.

### Tag

`v1.1.0-s2b3` (annotated) is commit `a3b5b5f254534c8b87fdf6f1fa9c7344333a146d`, tree `08176c6e494b3f0f49247129d048b83b9246bca4`. `v1.1.0-s2b2` (the pilot, commit `9a9638af...`) and `v1.1.0-s2b1` stay. The documentation commit after the tag changes no code, prompt, data or requirements file, so the runner's freeze check passes. It holds the registration text, the field files, the upload list and this section. Nothing was merged, rebased or pushed.

### Files to upload (sha256)

| file | sha256 |
|---|---|
| docs/STUDY2B_PROTOCOL.md (version 1.2) | `17d0a76c0640c94264bceda9c1afe4d27e52ed4e1b6a90f079495fbc553641ad` |
| docs/STUDY2B_PREREGISTRATION.md | `638f23c960b3bdc87dbfbb4ce17f97ced075c0e909a3aee5f71873b6cf559b14` |
| docs/STUDY2B_FREEZE.md (as in tag v1.1.0-s2b3) | `a9d0dc1c5799030f2d3cf17ec682bd50f9ab1d8b53b327ed7ac3bfebc41183b6` |
| docs/STUDY2B_MODELS.md (as in tag v1.1.0-s2b3) | `01e79a94a0b4997bcc3bbadc4fc2d50ac7ee9eab2282e35625d51b3b2f943b78` |
| docs/CHECKPOINT_B1_REPORT.md | in docs/osf_packet_s2b/FILES_TO_UPLOAD.md (a file cannot contain its own hash) |
| prompts/study2/PROMPT_MANIFEST.json | `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e` |

### Field files changed

The 13 field files that changed are listed here. 01, 03, 04, 14, 15, 17, 18, 19 and 20 are unchanged, and so is CHOICES.md.

| file | changes |
|---|---|
| 02_description.txt | new research question sentence (item 4b); protocol 1.2; tag v1.1.0-s2b3; both arms run the full design |
| 05_explanation_of_foreknowledge_and_managing_unintended_influences.txt | protocol 1.1 disclosure (4c); operational counts of Study 2 (4d); tag v1.1.0-s2b3 |
| 06_additional_blinding_during_research_or_analysis.txt | registered tag named |
| 07_study_design.txt | arm High runs the full design (4e) |
| 08_randomization.txt | replicate agreement for both arms (4e) |
| 09_data_collection_procedures.txt | version 1.1.0-s2b3; both arms full |
| 10_sample_size.txt | 69,600 calls per arm, 139,200 in total (4f) |
| 11_sample_size_rationale.txt | sensitivity applies within one arm; none for the reasoning contrast (4f) |
| 12_starting_and_stopping_rules.txt | the six ceilings (4f) |
| 13_manipulated_variables.txt | both arms full |
| 16_statistical_models.txt | reasoning uptake rule (4g) |
| 21_other_planned_analysis.txt | both arms full |
| 22_context_and_additional_information.txt | code identity at v1.1.0-s2b3 with v1.1.0-s2b2 as the pilot tag (4h); size and ceilings; the added non-claim (4i); the file list |

```
COMPLETED: protocol 1.2 adopted (hash verified); reasoning uptake share and mark added to study2b_reasoning_contrast.py with 12 tests (366 pass); runner, provider code and configuration byte-identical to v1.1.0-s2b2; merge notes; freeze and tag v1.1.0-s2b3 (commit a3b5b5f2, tree 08176c6e); size of arm High full and the six ceilings (839.53 USD) recorded; registration text and OSF packet rewritten from protocol 1.2 with no placeholder left except the OSF URL, DOI and timestamp
BLOCKS: none
NEXT: PI uploads the six files of FILES_TO_UPLOAD.md, pastes the 22 field files and the choices, registers Study 2b on OSF and returns the URL, DOI and timestamp; then I record the registration and wait for Study 2's data collection to finish before S2B-2026
SCHEDULE: none; the research run waits for the end of Study 2's data collection
```

---

## Fourth issue: protocol 1.3 (date correction)

29 November 2026. Protocol docs/STUDY2B_PROTOCOL.md is now version 1.3, sha256 `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083` (verified). It was found as `emometria-release/STUDY2B_PROTOCOL_v1.3.md` and copied. It differs from version 1.2 in two places only: the date of its header (29 November 2026, the day 1.2 was written; 1.2 carried 28 November 2026) and one Section 0 paragraph that says so.

- **Code identity: tag v1.1.0-s2b3 stays.** This is a documentation commit after the tag, and no file outside docs/ differs from v1.1.0-s2b3. The runner's freeze check compares only `.py` files, `prompts/`, `data/` and the requirements files with the tag (`run_study2._is_code_path`), so it covers no documentation file and no new tag was cut. The runner also reads two lines of docs/STUDY2B_FREEZE.md, the code tag and the frozen output limits; both are unchanged.
- **Documents changed:**
  - docs/STUDY2B_PROTOCOL.md (version 1.3);
  - docs/STUDY2B_FREEZE.md (protocol line: version 1.3, its hash, and that 1.3 differs from 1.2 in the header date only);
  - docs/STUDY2B_PREREGISTRATION.md (header: version 1.3 and its hash; the protocol 1.3 sentence added at the end of the bullet "Protocol 1.1, piloted and replaced before registration");
  - field files 02 (protocol version and hash), 05 (the same sentence, which repeats that bullet) and 22 (protocol version in the file list);
  - docs/osf_packet_s2b/FILES_TO_UPLOAD.md;
  - docs/STUDY2B_MERGE_NOTES.md (point 3);
  - this section.
- **One test fails on the branch.** `test_protocol_is_version_1_2` pins the sha256 of protocol 1.2. No code file changes in this round, so it fails against protocol 1.3: 365 of 366 pass. The other 365, including all identity checks, pass, and the Study 1 archive check passes. At tag v1.1.0-s2b3 the test and the protocol file agree. The fix is recorded for the release merge (docs/STUDY2B_MERGE_NOTES.md, point 3).
- **Date check.** Every line in the six files to upload that states the date of a version, a freeze, a pilot or a report states the day of the event, checked against the commit, tag and run-manifest times. No date was corrected.

```
COMPLETED: protocol 1.3 adopted (hash verified; header date only); freeze file, registration text, field files 02, 05 and 22, upload list, merge notes and this section updated; nothing outside docs/ differs from v1.1.0-s2b3, which stays the code identity; date check of the six upload files: no correction needed
BLOCKS: none for registration; one test (test_protocol_is_version_1_2) fails on the branch against protocol 1.3 because no code change was allowed; recorded for the merge
NEXT: PI uploads the six files of FILES_TO_UPLOAD.md, pastes the 22 field files and the choices, registers Study 2b on OSF and returns the URL, DOI and timestamp; then I record the registration and wait for Study 2's data collection to finish before S2B-2026
SCHEDULE: none
```
