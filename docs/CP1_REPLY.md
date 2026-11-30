# Checkpoint 1 reply: decisions of the PI

Date: 28 November 2026. Applies to `docs/CHECKPOINT_1_REPORT.md`. Read this file completely, then apply it in the order of Section 12. Where this reply differs from the mission file, this reply prevails; record each such difference as one line in `docs/DECISIONS_LOG.md`.

## Summary in the form of the launch template

```
Checkpoint 1 decisions.
Partition: approved as proposed, except:
  ET-43: content
  MX-14: content (whole sentence, verbatim, no split)
Bridge rule: as proposed
Opening-sentence split: as proposed
Review files: docs/review/ holds blind_coding_advisor.json and advisor_units.json (placed by me) and blind_coding_codex.json (written by Codex). The agreement report is computed by you (Section 4).
Models: claude-sonnet-4-6 via anthropic, google/gemini-4-neon via openrouter (confirmatory); claude-sonnet-5-5 via anthropic, openai/gpt-6.2-sol via openrouter (generalisation); see Section 5
Continuity run: yes, anthropic/claude-opus-4.6 via openrouter
Budget ceiling: 400 USD in total for the pilot and every run (Section 7)
Keys: placed in .env (ANTHROPIC_API_KEY, OPENROUTER_API_KEY). Never print them.
Apply the decisions, freeze v1.1.0-rc1, run the pilot, and stop at CP2.
```

## 1. Protocol version 1.2

`docs/STUDY2_PROTOCOL.md` has been replaced by version 1.2, sha256 `96b95800f4a455c69d219f308626365ea881c262bc601071ded35c21b654e9df`. Verify the hash before anything else; a mismatch is a stop. It closes every protocol and mission difference listed in Section 11 of your report (bridge slots, empty wrapper closing, the missing `audit_recovered.py`, the leftover "version 1.0" wording) and records the decisions below (protocol Section 11, items 1 to 9). This is a version change before the freeze and before registration, not a deviation. Record the old and the new hash under `amendments` in `study1_manifest.json`, as you did for version 1.1, and bring `docs/STUDY2_PREREGISTRATION.md`, `docs/STUDY2_PROMPTS.md`, `docs/STUDY2_ANALYSIS.md`, `docs/STUDY2_RUNBOOK.md`, `README.md` and `CHANGELOG.md` in line with version 1.2.

## 2. Study 1 reproduction

Accepted. `tools/study1_reference.py` with seed 42 is the reference implementation for Study 1 quantities and for all Study 2 inference (protocol Section 4.3, decision 14). The original script is not available and no seed is to be searched. The item is no longer a blocker.

Rule for every later re-run of the reproduction (Phase 3 step 2 and the release): point estimates and counts must equal the published values; intervals and p-values must equal the values in `analysis_study2/STUDY1_REPRODUCTION.md` exactly, because the seed is fixed. Anything else is a stop.

## 3. Partition

Approved as proposed in `prompts/study2/decisions.yaml`, with two changes:

| id | decision | reason |
|---|---|---|
| ET-43 | content | Reading guidance that follows from the described communication style. It states no label frequency, refers to no dataset and instructs no preference between labels. Same kind as ET-25, DE-27 and US-14, which stay content; one rule for all four (protocol Section 3.2, decision 13). |
| MX-14 | content, whole sentence, verbatim, no split | Same rule. The sentence states an expression norm and names no label. A separate cue part would have no antecedent in s2l, and no word of the profile is changed or removed. |

For clarity, these proposals are confirmed as they stand:

- Mixed, assigned to content: US-14, DE-27, ET-25.
- Whole sentence to cues/numeric: DE-37, AE-38, ET-39, IN-36, MX-38. No split; no new wording.
- cues/benchmark_reference: ET-09.
- cues/directive: DE-36, DE-43.
- Splits exactly as worded in the report: DE-42, AE-41, ET-42, IN-41 (the cue part goes to the cues slot, the remainder to the content slot).
- Every unit listed in the report as a boundary note stays content.
- The USA has no cue package and builds s2a, s2b and s2x only.

Boundary sentences. Write `prompts/study2/BOUNDARY_SENTENCES.md`: every unit that is approved as content and was flagged by the detector, proposed as mixed, or carries a boundary note (including ET-43 and MX-14), with id, text and one line saying why it is content under the rule of protocol Section 3.2. Reference the file from `PROMPT_MANIFEST.json`.

Post-build audit (replaces the stop rule in mission Section 6 step 2): a detector hit in an `s2a`, `s2b`, `s2x` or `s2m` file is acceptable only when it falls inside a unit approved as content; list those hits in `build_log.md`. Any other hit is a stop.

Bridge rule: as proposed and as now written in protocol Section 3.1. Opening-sentence split: as proposed; the s2a opening is the same in all six contexts.

Cue dose. Write `prompts/study2/CUE_DOSE.md`: per context, the number of cue units per class and the token length of the cues slot. The analysis reports show it next to every contrast that involves cues (protocol Section 4.4).

## 4. Blind codings and agreement

Files under `docs/review/`: `blind_coding_advisor.json` (sha256 `9bcecc4fcfe650c0015ca3cd49602dd0fbcd7027393640feabfc1e8729ec0241`) with its unit list `advisor_units.json` (sha256 `a04bc0eae6e0bb099bd8c80c105c255b439ce5385577cd4ea3c79f7d49e8e6cb`), coded before any proposal existed, on the coder's own segmentation of 221 units; and `blind_coding_codex.json`, coded from `SENTENCES.json` under the definitions of protocol version 1.1. Leave all three unchanged and add them to git. If `blind_coding_codex.json` is missing, stop and say so in one line.

Write `tools/partition_agreement.py` (offline, with a test) and its output `docs/review/PARTITION_AGREEMENT.md`:

1. Three levels: wrapper (any wrapper tag), content, cue (any `cues/` tag or `mixed`). For the approved partition, a unit is cue when any part of it goes to the cues slot.
2. Mapping of the advisor's units to `SENTENCES.json`: each approved unit takes the tag of the advisor unit whose text contains it (after whitespace normalisation; when a unit spans two advisor units, the one with the larger character overlap). Units the advisor did not code separately (headings) are counted and left out of the advisor's figures.
3. Heading units. The 30 units of `SENTENCES.json` that consist only of a section heading carry no statement of their own and travel with the content of their section. The advisor did not code them, and Codex tagged 30 units as `wrapper/format`. All agreement figures are computed on the sentence units only (expected 221). Report the heading units in one line per coder (how many, which tag), confirm that the units Codex tagged `wrapper/format` are exactly the heading units, and list any that are not as ordinary disagreements.
4. Report, for each pair (advisor against approved, Codex against approved, advisor against Codex, the automatic proposal against approved): number of units compared, percent agreement, Cohen's kappa, and the 3 x 3 table; overall and per context.
5. List every disagreement with a coder: id, text, each coder's tag and cue part, the approved tag, and the resolution.

Resolution rule for a unit that Codex codes as cue or mixed and the approved partition holds as content: if the part Codex quotes meets (a), (b) or (c) of protocol Section 3.2, stop before the freeze and list the units. Otherwise record it as "content under Section 3.2 (reading guidance or situation-linked appraisal)" in the agreement report and in `BOUNDARY_SENTENCES.md`, and continue. A unit that Codex codes as content and the approved partition holds as cue is listed with the clause of Section 3.2 that makes it a cue; continue.

The pre-registration text cites the agreement figures from the report verbatim and states that the Codex coding used the version 1.1 definitions and that the line of Section 3.2 was fixed afterwards, at Checkpoint 1.

## 5. Models, roles and decoding (protocol Sections 3.5 and 3.6)

Temperature 0 stays the registered decoding of the primary family. The newest models run as a separate, secondary arm.

| role | identifier | path | sampling | output limit | reasoning | other |
|---|---|---|---|---|---|---|
| confirmatory | `claude-sonnet-4-6` | anthropic | temperature 0 | 16 | thinking parameter omitted | anthropic-version 2023-06-01 |
| confirmatory | `google/gemini-4-neon` | openrouter | temperature 0 | 16 | effort none | reserve: `google/gemini-4-hydrogen`, same settings |
| continuity | `anthropic/claude-opus-4.6` | openrouter | temperature 0 | 16 | not sent | replicate 1 only, as in your decoding table |
| generalisation | `claude-sonnet-5-5` | anthropic | provider default, no sampling parameter sent | 16 | thinking off by the documented setting | API version as the pinned SDK sends it |
| generalisation | `openai/gpt-6.2-sol` | openrouter | provider default, no sampling parameter sent | 16 | effort none | |

Each generalisation model runs the same scope as a confirmatory model: replicate 1 of all built conditions and replicate 2 of s2b, s2x, s2l, s2xl (23,200 calls). Scope is unchanged for the others (23,200 per confirmatory model; 15,200 for the continuity model).

Replacement and drop rules, fixed now and copied into `docs/STUDY2_FREEZE.md` before the pilot:

1. Gemini. The pilot runs both `google/gemini-4-neon` and `google/gemini-4-hydrogen`. Neon is kept if every pilot call bills zero reasoning tokens and returns a parseable label within the output limit. Otherwise Hydrogen replaces it if Hydrogen meets the same test. If neither does, Neon runs at the smallest documented reasoning level with the output limit raised to the smallest documented value that returns a label; the setting goes into the freeze file and the first line of the CP2 report says so.
2. Generalisation models. A model is dropped, and not replaced, if the pilot shows billed reasoning tokens above zero or more than 5 percent invalid replies.
3. A confirmatory or continuity model that the account cannot reach in the pilot is a stop.

## 6. Pilot

As in mission Section 7, with these changes: six models (the five above and the Gemini reserve), 140 calls each. The CP2 report adds, per model: reasoning tokens billed, the outcome of the rules of Section 5, measured input tokens per condition, measured cost per call, and the cost table recomputed for the final model set.

## 7. Budget

Ceiling: 400 USD in total for the pilot and every run. The pilot may spend at most 5 USD. Per-model ceilings are set at CP2 and not before: propose for each model its measured expected cost multiplied by 1.15, show the sum, and the research run starts only after my CP2 reply confirms them. If the sum exceeds 400 USD, say so in the first line of the CP2 report with the cost of each role (confirmatory pair, continuity, each generalisation model). The 90 percent pause rule applies to each model's own ceiling.

## 8. Run order (replaces mission Section 4 item 16 for the model set)

Stage 1: the two confirmatory models as two concurrent processes, replicate 1 then replicate 2. Stage 2, after stage 1 is complete: the continuity model and the generalisation models as concurrent processes. Within a model nothing changes (context order, interleaving, seeds). A generalisation or continuity cell never delays or alters a confirmatory cell.

## 9. Analysis

1. Each model carries its role in `study2_config.py` and in every table.
2. Primary family: five cue contexts, confirmatory models, four contrasts, Bonferroni over four (unchanged arithmetic; the USA is no longer part of it).
3. USA content check: s2x minus s2b and the anchor contrasts as secondary estimands with cluster-bootstrap intervals and no p-value.
4. Generalisation and continuity models: the same contrasts and secondary estimands in their own tables, intervals only, no p-values, never merged with the primary family. For the generalisation models the replicate agreement table comes first.
5. Continuity model: S2-H against the archived C3 records of `anthropic/claude-opus-4.6` as the direct drift comparison (descriptive).
6. `SCENARIO_TABLE.md`: one block per model, grouped by role.
7. Update the tests and the synthetic validation accordingly.

## 10. Engineering items from Section 11 of the report

- SDK versions: pin exact versions of every direct dependency in `requirements.txt` at the freeze and commit the full `pip freeze` output as `requirements.lock`. Record the API version header of each Anthropic model in the freeze file.
- Git history, before the tag (the registered commit hash must belong to the public history): add the public repository as `origin` if no remote exists (URL from `CITATION.cff` or `README.md`; expected `https://github.com/rozitech-mba/emometria`), `git fetch origin --tags`, and compare the 1.0.0 tree as found locally with `origin/main` (and with tag `v1.0.0` if it exists). If the tracked code, prompt and data files are identical, replay the `study2` commits on top of `origin/main`, point local `main` at `origin/main`, write `docs/GIT_RECONCILIATION.md` (what was compared, result, old and new commit ids) and continue. Do not push. If any tracked file differs, or the fetch fails, stop and report the differences or the exact command I have to run.
- Codex review: if `docs/review/CODEX_REVIEW_CP1.md` exists, treat every finding as follows. A discrepancy between an artefact and protocol 1.2, the mission or this reply: fix with the smallest change and a test. A finding that this reply already decides differently: record it, no change. A finding that would need a protocol change: stop. List every finding with its resolution in the CP2 report.
- Parser: kept exactly as in Study 1. Single-window mode: accepted. Token estimates and account access: settled by the pilot.
- Not now, added to Phase 4: (a) the Study 1 runner and the GUI send sampling through the same provider helper with the API version of the freeze file, so that the 1.0.0 live path works under the pinned SDK, with an offline test and no change to request content; (b) the GUI default output folder becomes `runs/`; (c) whether `results/` is published with 1.1.0 remains my decision at CP3; (d) `docs/EXTERNAL_REPRO_TEST.md` as planned.

## 11. Freeze file and registration text

`docs/STUDY2_FREEZE.md` additionally records: the roles; the rules of Section 5; the sha256 of this reply, of the three review files, of `PARTITION_AGREEMENT.md`, `BOUNDARY_SENTENCES.md` and `CUE_DOSE.md`; the git reconciliation result. `docs/STUDY2_PREREGISTRATION.md` states the two decoding regimes and why (protocol Section 3.5), the roles, the family scope, the resampling implementation and its validation, and the agreement figures.

## 12. Order of work

1. Verify the protocol hash (Section 1) and that the three review files are present (Section 4).
2. Git reconciliation (Section 10).
3. Apply the partition to `decisions.yaml` (`status: approved`, `decided_by: PI`, date); build the prompts; post-build audit; `BOUNDARY_SENTENCES.md`; `CUE_DOSE.md`.
4. `tools/partition_agreement.py` and `PARTITION_AGREEMENT.md`; apply the resolution rule.
5. Codex review findings, if the file exists.
6. Roles, model set and decoding in `study2_config.py`; analysis changes; documents to version 1.2; pinned dependencies; tests.
7. Token recount on the built prompts; cost table for the model set.
8. `docs/STUDY2_FREEZE.md`; pre-registration text; VERSION `1.1.0-rc1`; CHANGELOG; commit "Freeze 1.1.0-rc1 for Study 2"; tag `v1.1.0-rc1`.
9. Pilot (Section 6); `v1.1.0-rc2` if an operational defect is fixed; OSF packet; `docs/CHECKPOINT_2_REPORT.md`; stop at CP2.

No paid call before step 9. No research call before my CP2 reply.
