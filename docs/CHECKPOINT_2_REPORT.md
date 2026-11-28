**Gemini 4 Neon runs at the smallest documented reasoning level (effort low) with the output limit raised to 512 tokens (replacement rule 1, last branch): reasoning cannot be disabled on Gemini 4 (HTTP 400 "Reasoning is mandatory for this endpoint and cannot be disabled"), and neither Neon nor its reserve Hydrogen passed the zero-reasoning test.**

# Checkpoint 2 report: pilot

Emometria 1.1.0-rc4 (tag `v1.1.0-rc4`), protocol version 1.2, 28 November 2026. The CP1 reply (docs/CP1_REPLY.md) was applied in the order of its Section 12; the pilot ran on 20 synthetic scenarios, context Germany, all seven conditions, replicate 1, interleaved. No research call has been made.

Budget: the proposed per-model ceilings sum to 272.97 USD, below the ceiling of 400 USD (expected cost 237.36 USD: confirmatory pair 155.69, continuity 64.08, generalisation 17.60 USD). Pilot spend 1.62 USD of the 5 USD allowed.

Points for the PI before the CP2 reply: (1) the public repository rozitech-mba/Emometria is empty, so nothing could be reconciled; the registered commit belongs to the public history only if `main` and `study2` are pushed unchanged at CP3 (Section 9); (2) the Anthropic key in `.env` had two stray characters in front of it, which I removed (Section 9); (3) the generalisation arm has one model, because openai/gpt-6.2-sol was dropped under rule 2; (4) the two confirmatory models are not identically configured (Gemini 4 Neon reasons and has a 512-token limit); (5) one Neon pilot call used 488 of its 512 output tokens.

## 1. Outcome per model

| model | role | calls | valid | invalid | transport failures | retries | output tokens min / mean / max | reasoning tokens billed | finish reasons | model string observed | latency ms median / max | measured cost per call | estimate | outcome of the rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | confirmatory | 140 | 140 | 0 | 0 | 0 | 4 / 4.2 / 5 | not reported by the provider (output 4 to 5 tokens: none) | end_turn 140 | claude-sonnet-4-6 | 1120 / 4725 | 0.001118 | 0.002262 | reachable (rule 3); kept |
| `google/gemini-4-neon` | confirmatory | 140 | 140 | 0 | 0 | 0 | 77 / 189.4 / 488 | 26,203 in total, max 486 | stop 140 | google/gemini-4-neon | 3832 / 16170 | 0.004963 | 0.004758 | rule 1, last branch: effort low, limit 512; kept |
| `anthropic/claude-opus-4.6` | continuity | 140 | 140 | 0 | 0 | 0 | 4 / 4.2 / 5 | 0 in total, max 0 | stop 140 | anthropic/claude-opus-4.6 | 1570 / 2150 | 0.003841 | 0.004706 | reachable (rule 3); kept |
| `claude-sonnet-5-5` | generalisation | 140 | 140 | 0 | 0 | 0 | 4 / 4.6 / 5 | not reported by the provider (output 4 to 5 tokens: none) | end_turn 140 | claude-sonnet-5-5 | 1060 / 4396 | 0.000688 | 0.002277 | rule 2 passed (no reasoning billed, 0 percent invalid); kept |
| `google/gemini-4-hydrogen` | confirmatory reserve | 3 attempts on 1 call | 0 | 0 | 1 (paused after 3 consecutive failures) | 2 | n/a | n/a | HTTP 400 | n/a | n/a | 0 | 0.001412 | rule 1: failed; dropped |
| `openai/gpt-6.2-sol` | generalisation | 3 attempts on 1 call | 0 | 0 | 1 (paused) | 2 | n/a | n/a | HTTP 400 | n/a | n/a | 0 | 0.001882 | rule 2 and protocol 3.5: dropped, not replaced |

Runs used: `run-20261128-rc2-claude-sonnet-4-6`, `run-20261128-rc2-anthropic--claude-opus-4.6`, `run-20261128-rc2-claude-sonnet-5-5` (all under rc2; the runtime code of rc2, rc3 and rc4 differs only in study2_config.py for the Gemini and dropped models) and `run-20261128-rc3-google--gemini-4-neon`. Superseded records kept on disk: the rc1 run of claude-sonnet-4-6 (2 calls, paused by the cost-rule defect), the rc2 runs of both Gemini models and of gpt-6.2-sol (HTTP 400, nothing billed). Every measured cost is computed from returned usage and the frozen prices; for the OpenRouter models it equals the cost OpenRouter reports (for example 0.694806 USD for Gemini 4 Neon).

Gemini 4 Neon output-limit probe (tools/output_limit_probe.py; 4 pilot scenarios x s2a and s2xl; effort low): 64 tokens: 0 of 8 labels; 128 tokens: 2 of 8 labels; 256 tokens: 7 of 8 labels; 512 tokens: 8 of 8 labels. Chosen: 512. Probe spend 0.1255 USD. Google documents the Gemini 4 thinking levels as low, medium, high and xhigh, with 'minimal' not supported; no minimum thinking budget is documented.

## 2. Raw responses next to the parsed label (first three calls per model)

| model | condition | raw_response_text | parsed |
|---|---|---|---|
| `claude-sonnet-4-6` | s2a | `neutral` | neutral |
| `claude-sonnet-4-6` | s2a | `neutral` | neutral |
| `claude-sonnet-4-6` | s2a | `joy` | joy |
| `google/gemini-4-neon` | s2a | `neutral` | neutral |
| `google/gemini-4-neon` | s2a | `neutral` | neutral |
| `google/gemini-4-neon` | s2a | `joy` | joy |
| `anthropic/claude-opus-4.6` | s2a | `neutral` | neutral |
| `anthropic/claude-opus-4.6` | s2a | `neutral` | neutral |
| `anthropic/claude-opus-4.6` | s2a | `joy` | joy |
| `claude-sonnet-5-5` | s2a | `neutral` | neutral |
| `claude-sonnet-5-5` | s2a | `neutral` | neutral |
| `claude-sonnet-5-5` | s2a | `joy` | joy |

## 3. Provenance completeness (missing_fields lists observed)

| model | missing_fields list | records |
|---|---|---|
| `claude-sonnet-4-6` | usage.reasoning_tokens, usage.provider_cost_usd | 140 |
| `google/gemini-4-neon` | (none) | 140 |
| `anthropic/claude-opus-4.6` | (none) | 140 |
| `claude-sonnet-5-5` | usage.reasoning_tokens, usage.provider_cost_usd | 140 |

The Anthropic API reports no separate reasoning-token count and no cost; both are null and listed, never inferred. OpenRouter reports both.

## 4. Decoding honoured

- claude-sonnet-4-6: temperature 0 sent with anthropic-version 2023-06-01 and accepted; thinking omitted; 4 to 5 output tokens; stop reason end_turn on every call; the cache was written and read (2,141 write and 62,099 read tokens).
- google/gemini-4-neon: temperature 0 and effort low accepted; reasoning tokens billed on every call (74 to 486 per call, mean 187); finish reason stop on every call, no length stop at 512.
- anthropic/claude-opus-4.6: temperature 0 accepted; 0 reasoning tokens on every call; 4 to 5 output tokens.
- claude-sonnet-5-5: no sampling parameter sent; thinking {type: between_tools} accepted; 4 to 5 output tokens on every call (no reasoning billed); cache written and read.

## 5. Measured input tokens per condition (Germany pilot, mean per call)

| model | s2a | s2b | s2x | s2l | s2xl | s2m | s2h |
|---|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | 146 | 175 | 1080 | 297 | 1179 | 1184 | 1173 |
| `google/gemini-4-neon` | 171 | 200 | 1004 | 315 | 1096 | 1076 | 1090 |
| `anthropic/claude-opus-4.6` | 146 | 175 | 1080 | 297 | 1179 | 1184 | 1173 |
| `claude-sonnet-5-5` | 211 | 254 | 1636 | 460 | 1800 | 1767 | 1790 |

Anthropic counts include cache writes and reads; OpenRouter counts are the prompt tokens reported.

## 6. Cost table recomputed from measured values, and proposed per-model ceilings

Per model and condition: the measured mean input cost per call in the pilot (as billed, with caching) scaled by the ratio of the research cell's prompt length to the Germany pilot cell's, plus the measured mean output cost per call (reasoning included); 5 percent retry margin. Proposed ceiling = expected x 1.15 (CP1 reply Section 7). Tool: tools/pilot_summary.py; data: docs/pilot_summary.json.

| model | role | replicate 1 (15,200 calls) | replicate 2 (8,000 calls) | expected | proposed ceiling |
|---|---|---|---|---|---|
| `claude-sonnet-4-6` | confirmatory | 19.57 | 12.51 | 32.08 | **36.89** |
| `google/gemini-4-neon` | confirmatory | 80.47 | 43.14 | 123.61 | **142.15** |
| `anthropic/claude-opus-4.6` | continuity | 64.08 | 0.00 (replicate 1 only) | 64.08 | **73.69** |
| `claude-sonnet-5-5` | generalisation | 11.27 | 6.33 | 17.60 | **20.24** |
| total | | | | 237.36 | **272.97** |

By role (expected): confirmatory pair 155.69 USD; continuity 64.08 USD; generalisation 17.60 USD. Pilot spend so far 1.62 USD (runs 1.49, probe 0.13). Total with the proposed ceilings: 274.58 USD of 400 USD. OpenRouter share of the proposed ceilings: 215.84 USD; the OpenRouter key has its own limit of 250 USD.

Caching assumption: the Anthropic figures assume the cache stays warm, as in the pilot (interleaving reuses each system prompt every few seconds). A pause longer than 5 minutes costs one more cache write per cell, a few cents per model.

## 7. Archive and reproduction

`python study2_guard.py verify`: every hash matches study1_manifest.json. `python study2_analysis.py reproduce-study1 --check`: equal to the accepted record.

## 8. Codex review findings (docs/review/CODEX_REVIEW_CP1.md): resolution and test

| # | finding | resolution | test |
|---|---|---|---|
| 1 | Protocol file contained version 1.1 | Protocol 1.2 placed as docs/STUDY2_PROTOCOL.md (hash verified), no second copy; manifest amendment and guard constant updated | study2_guard.check_protocol_hash; test_study1_manifest_verifies_and_detects_change |
| 2 | Provisional build used the real partition; guard allowed prompts/study2/ subfolders | No deviation (nothing was frozen); recorded in DECISIONS_LOG.md; build-status statement corrected in CANDIDATES_REPORT.md; provisional mode refuses any destination under prompts/study2/; provisional files superseded by the approved build | test_builder_refuses_protected_out_dirs; test_rule_texts_follow_protocol_1_2 |
| 3 | Recorded bridge rule omitted s2m | Rule text names s2x, s2l, s2xl, s2m (and s2a, s2b without bridges) in decisions.yaml, CANDIDATES_REPORT.md and PROMPT_MANIFEST.json | test_rule_texts_follow_protocol_1_2 |
| 4 | Bridges emitted around an empty content slot | Bridges decided from the slot contents, not the condition code | test_bridges_only_around_a_filled_slot |
| 5 | Written cue rule conflicted with the partition | Rule text rewritten to protocol 1.2 Section 3.2 in decisions.yaml and CANDIDATES_REPORT.md; CHECKPOINT_1_REPORT.md kept as written; superseded rule noted in DECISIONS_LOG.md | test_rule_texts_follow_protocol_1_2; test_decisions_are_reproducible_from_audit_review_and_approval |
| 6 | Unrecorded rows disappeared from missing counts | Expected item set = the 400 archived rows (checked against the manifest's data hash); missing counted against it | test_absent_rows_count_as_missing_against_the_archive |
| 7 | Four-item resume threshold did not gate the analysis | A cell with more than 4 missing items is refused until the manifest records the resume pass (written by the runner) | test_missing_gate_refuses_without_resume_pass; test_absent_rows_trigger_the_gate; test_a_partial_run_is_refused_by_the_missing_gate; test_resume_pass_and_role_recorded; test_incomplete_cell_has_no_resume_pass |
| 8 | Zero complete pairs aborted the report | Empty contrasts, interactions, stability and drift return None with a note | test_empty_contrast_is_reported_not_raised |
| 9 | Cell table showed sensitivity accuracy as observed accuracy | Cell accuracy on recorded responses with the missing count; missing-as-incorrect only in the sensitivity line | test_cell_accuracy_uses_recorded_responses |
| 10 | Conflicting question identities silently paired | Every record must match the archived row's trimmed question and gold label at its index | test_conflicting_question_identity_is_refused |
| 11 | Archive path bypassed the exclusions | load_study1 applies the dry-run, synthetic and S2-PILOT refusals; reproduction verifies the archive first | test_archive_side_refuses_marked_records |
| 12 | Six-class denominator changed across draws | Balanced accuracy and macro-F1 divide by six in every sample and draw (missing label: recall 0, F1 0); draws without gold support reported per interval; gold support per label and context in STUDY2_ANALYSIS.md | test_metrics_hand_computed_six_class_divisor_and_neutral_share; test_metric_arrays_divide_by_six_in_every_draw; test_draws_without_gold_support_are_reported |
| 13 | Majority-label measure could change label | Share of neutral predictions everywhere | test_metrics_hand_computed_six_class_divisor_and_neutral_share |
| 14 | Family intervals extended to the sensitivity rows | Family interval and p-value only on pairwise-complete primary rows | test_family_intervals_only_on_complete_rows |
| 15 | Interaction lacked label share and transitions | Interaction reports neutral share and the transitions of both component changes on the common sample | test_interaction_reports_neutral_share_and_component_transitions |
| 16 | Replicate stability had no interval | Cluster-bootstrap intervals for item agreement and accuracy spread | test_stability_has_intervals |
| 17 | Synthetic validation overstated its resampling counts | Every summary states the counts actually used; the synthetic validation now runs at 10,000 and 19,999 | test_synthetic_validation_all_match_and_states_counts |

All 17 were fixed before the freeze; none was deferred.

## 9. Other results of applying the CP1 reply

- Partition: approved as decided (ET-43 and MX-14 content; prompts/study2/approval_cp1.yaml applied by prompt_audit.py --approve); 38 prompts built; post-build audit hits only in ET-43 and MX-14 (approved content), listed in build_log.md; BOUNDARY_SENTENCES.md (20 units) and CUE_DOSE.md written and referenced from PROMPT_MANIFEST.json.
- Agreement (docs/review/PARTITION_AGREEMENT.md, tools/partition_agreement.py): advisor and Codex each agree with the approved partition on all 221 sentence units (100.0 percent, kappa 1.000) and with each other; the automatic proposal agrees on 99.1 percent (kappa 0.973; ET-43, MX-14). The 30 units Codex tagged wrapper/format are exactly the 30 headings. No unit triggered the resolution rule.
- Git reconciliation (docs/GIT_RECONCILIATION.md): origin added from CITATION.cff; the fetch succeeded but the public repository is empty (no refs, size 0), so there was nothing to compare or replay. The local history is kept; the registered commit belongs to the public history only if main and study2 are pushed unchanged at CP3. This is neither case named in the reply; I continued and report it here.
- Keys: the Anthropic key in `.env` had two stray characters before `sk-ant-` (every call returned 401). I removed exactly those two characters from that line; nothing else in `.env` changed and no key was printed. Please check that the key is the one you intended.
- Dependencies pinned (requirements.txt) and the environment recorded (requirements.lock). Documents brought to protocol 1.2.
- Release candidates before registration: rc1 (freeze), rc2 (pilot cost rule compared a single cache-writing call with 1.5 x the estimate; now the mean), rc3 (rules of Section 5 applied), rc4 (pilot reporting tool, no runtime change); every one recorded in docs/DEVIATIONS.md and docs/STUDY2_FREEZE.md.

## 10. OSF packet

docs/osf_packet/: 24 field files (01_title.md to 24_other.md) taken from docs/STUDY2_PREREGISTRATION.md, FILES_TO_UPLOAD.md (five files) and CHECKLIST.md (ten steps). The registration is in your name. Placeholders left for the CP2 reply: the confirmed per-model ceilings, then the OSF URL, DOI and timestamp.

## 11. Decisions needed in the CP2 reply

1. Accept the pilot, including the Gemini 4 Neon setting (effort low, 512 tokens) and the two dropped models.
2. Confirm or change the per-model ceilings: claude-sonnet-4-6 36.89, google/gemini-4-neon 142.15, anthropic/claude-opus-4.6 73.69, claude-sonnet-5-5 20.24 USD.
3. Register on OSF with the packet and return the URL, DOI and timestamp.
4. Optional: raise the OpenRouter key limit if you want headroom above its own 250 USD.

```
COMPLETED: CP1 reply applied (Sections 1 to 12): protocol 1.2; partition approved and built (38 prompts, post-build audit clean under the reply's rule); agreement report; Codex findings 1 to 17 fixed with tests; model set with roles; pinned dependencies; freeze v1.1.0-rc1 to rc4; pilot of six models (four kept, 560 valid calls, 1.62 USD); measured cost table; OSF packet; 158 tests pass; archive and reproduction checks equal.
BLOCKS: none for registration. For CP3: the public repository is empty, so the local history must be pushed unchanged.
NEXT: PI's CP2 reply: accept the pilot, confirm the per-model ceilings (proposed sum 272.97 USD), register on OSF and return URL, DOI and timestamp. Then stage 1 of the research run.
SCHEDULE: none; the generalisation arm has one model instead of two.
```

## Addendum: CP2 reply, part A (applied 28 November 2026)

1. Pilot accepted for claude-sonnet-4-6, anthropic/claude-opus-4.6 and claude-sonnet-5-5; google/gemini-4-hydrogen and openai/gpt-6.2-sol dropped (accepted); the generalisation arm has one model. The HTTP 400 response body of each dropped model is recorded verbatim in docs/STUDY2_FREEZE.md and in the registration text.
2. google/gemini-4-neon: output limit raised from 512 to 2048 (temperature 0, effort low unchanged). Released as v1.1.0-rc5 (docs/DEVIATIONS.md). The runner now counts replies that end on the output limit per model, context, condition and replicate (progress.json, PROGRESS.md column "ended on output limit"; test test_length_stops_counted_in_progress); the run report will list them. Repeated pilot (run-20261128-rc5-google--gemini-4-neon, 140 calls): **accepted**. Every call finished with reason stop and a valid label; 0 ended on the limit; output tokens min 63, mean 191.2, max 868 (reasoning 26,452 tokens in total, max 866; the largest call would have been cut off at 512); measured cost per call 0.004990 USD (OpenRouter-reported total 0.698541 USD for 140 calls). Recomputed expected cost for the research run: replicate 1 80.62, replicate 2 42.53, total 123.15 USD (ceiling 170, pause at 153).
3. Per-model ceilings written into the freeze file and the registration text: claude-sonnet-4-6 42, google/gemini-4-neon 170, anthropic/claude-opus-4.6 84, claude-sonnet-5-5 25 USD (sum 321; overall ceiling 400). Expected cost of all four models from measured usage: 236.90 USD.
4. Git: from tag v1.1.0-rc5 on the history is never rewritten. Registration cites tag v1.1.0-rc5, commit id `cf77fbce8c0e483fc2b353b3a98e48f3f267f589`, tree id `0c42aa3a558f11b92dd5b9dee14b93ed994b282a`.
5. Registration text: agreement figures given separately, with the advisor's agreement with the approved partition marked as not independent; the two confirmatory models stated as not identically configured; the generalisation arm stated as one model.
6. The edit of the Anthropic key line in .env is recorded as accepted.

Pilot spend in total: 2.31 USD (runs 2.19, probe 0.13) of 5 USD. docs/osf_packet/ regenerated from the registration text. The research run has not started.
