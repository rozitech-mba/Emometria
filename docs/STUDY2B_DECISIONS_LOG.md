# Study 2b decisions log

One line per choice the mission or the protocol leaves open (mission, first paragraph).

- 2026-11-28, setup: the launch prompt's "this folder" is the main repository `emometria-release` (branch study2, holds the package zip, has `emometria-ui` as worktree); the parent folder `Emometria_releases` is not a git repository. Worktree at `Emometria_releases/emometria-s2b`.
- 2026-11-28, setup: the Study 1 archive (`results/`, gitignored) was copied read-only from the main checkout into the worktree so that the archive guard and the test suite run here; `study2_guard.py verify` passes; the copy is never committed.
- 2026-11-28, 4.1: OpenAI first choice `openai/gpt-6.2-astra`, replacement `openai/gpt-6.2-sol`, by the protocol table's own clause (the snapshot's Sol entry names Astra as the higher flagship tier; the full listing of 28 November contains it, not marked preview). Evidence in docs/STUDY2B_MODELS.md.
- 2026-11-28, 4.1: `openai/gpt-6.2-astra-pro` is the same model with `reasoning.mode` pro (a serving mode, not a tier) and is not a candidate.
- 2026-11-28, 4.1: Anthropic and Google first choices kept as named in the protocol table (claude-opus-5-5, google/gemini-4-argon) although the listing shows claude-fable-5-2 as Anthropic's most capable model and Google's current page calls Gemini 4 Carbon its strongest reasoning model; reported to the PI at CP B1, because a change needs a new protocol version.
- 2026-11-28, 3.2: "smallest documented level" for claude-opus-5 (replacement only) read as the smallest reasoning level, adaptive thinking at effort low, not thinking disabled: the study is about the reasoning regime; protocol 3.2 speaks of the level at which reasoning runs.
- 2026-11-28, 3.2: Anthropic models are sent `thinking: {type: adaptive}` explicitly (equivalent to omitting it) so that the record shows the setting; no refusal fallback is sent (it would change the answering model inside a call).
- 2026-11-28, 4.2: the Study 2b models are a separate table `STUDY2B_MODELS` in study2_config.py, appended after the unchanged Study 2 lines, so no Study 2 entry or Study 2 study id sees them; all six have role `confirmatory`.
- 2026-11-28, 4.2: the output limit is a runner flag `--output-limit` for the Study 2b ids only; the pilot accepts 2048, 4096 or 8192, the research run only the value on the line "Frozen output limit `<model>`: <tokens>" of docs/STUDY2B_FREEZE.md. This lets the pilot ladder and the frozen limit run on the frozen code without a code change after the tag; resume refuses a changed limit (the decoding is verified).
- 2026-11-28, 4.2: Study 2b logic lives in a new module study2b_guard.py; run_study2.py gets small hooks only (listed in the freeze file). The analysis code is unchanged; the refusal of S2B-PILOT and of Study 2 paths is in a new entry point study2b_analyse.py, which calls study2_analysis.analyse_study unchanged (pilot records are also refused by the unchanged loader because they are synthetic).
- 2026-11-28, 4.2: Anthropic thinking tokens are recorded from `usage.output_tokens_details.thinking_tokens` (one line in study2_providers.py; None when absent), because protocol 3.2 requires reasoning tokens per call.
- 2026-11-28, 4.2: a returned model string that differs from the requested one pauses S2B-PILOT as well as S2B-2026 (mission boundary 6 makes it a stop in every stage).
- 2026-11-28, 4.2: the Study 2 pilot cost-per-call rule does not apply to Study 2b (estimated_cost_per_call_usd is None); the Study 2b pilot stop rules are those of mission Section 5.
- 2026-11-28, 5: the pilot is run with `--budget-ceiling 8.8`, so that the runner's pause at 90 percent falls at 7.92 USD of shared pilot spend and the 8 USD limit holds including the call in flight; models run one after another so that every run sees the spend of the previous ones.
- 2026-11-28, 5: pilot order Argon, Opus 5.5, Astra (cheapest first), one run id per model and limit (`run-20261128-s2b1-<model>-L<limit>`).
- 2026-11-28, 5: "uses more than half of the limit" is read on the billed output tokens of the call (reasoning included), since the limit caps exactly those on every path used.
- 2026-11-28, 6.3: expected cost per model = projection of measured pilot usage to the 23,200 research cells (input cost scaled by the estimated input tokens of each cell); no retry margin is added; proposed ceiling = expected x 1.3 as the mission says.

## Protocol 1.1 (PI decision at Checkpoint B1, 28 November 2026)

- 2026-11-28, 1.1: the file with sha256 f308e2ef...a870876 was found as `emometria-release/STUDY2B_PROTOCOL_v1.1.md` (the main repository's root, not the parent folder itself); copied to docs/STUDY2B_PROTOCOL.md; the original stays in place.
- 2026-11-28, 1.1 3b: twelve entries `STUDY2B_ENTRIES["<model>@<arm>"]` replace the six of version 1.0; the runner selects one with `--model` and `--arm`; the records keep the provider model id as `model_id`, and the arm is in the run manifest. One run id per model and arm, so the unchanged analysis (grouped by run id and model) computes each arm's primary family.
- 2026-11-28, 1.1 3b: the size of arm High is a runner flag `--arm-high-size full|rep1|primary` for arm High of S2B-2026 (supplied like `--budget-ceiling`), checked against the replicate, contexts and conditions of the command, written into the manifest and verified on resume; arm Low records `full` and refuses the flag.
- 2026-11-28, 1.1 3.4: the pilot pass stops at the first call over half the limit through a runner pause (reason `pilot_half_limit`) in S2B-PILOT only; the next rung runs under a new run id.
- 2026-11-28, 1.1 3.4: OpenRouter read timeout 600 s for the Study 2b ids (high reasoning up to 16384 output tokens can exceed Study 2's 120 s, and a client timeout must not count as "not reached"); Study 2 keeps 120 s.
- 2026-11-28, 1.1 3c: the reasoning contrast uses complete rows over all cells of the estimand (four cells for a contrast, two for a condition), the same rule as the primary estimates; the uninformative marking compares the mean reasoning tokens per call of each arm over the replicate 1 records of the five cue contexts.
- 2026-11-28, 1.1 3c: replicate agreement next to the reasoning contrast = mean item agreement over the factorial conditions with replicate 2 in that context and arm.
- 2026-11-28, 1.1 4: pilot ceiling `--budget-ceiling 43.8` (pause at 39.42 USD of shared S2B-PILOT spend, which includes the 1.3355 USD of version 1.0); order Carbon, Astra, Fable (cheapest first), arm High then arm Low per model; run ids `run-20261128-s2b2-<model>-<arm>-L<limit>`.
- 2026-11-28, 1.1 3a: `high` is taken as documented under that name for all six models (Anthropic effort, OpenAI reasoning effort, Google thinking level); Google temperature 0 is kept in both arms, and its acceptance at level high is confirmed by the pilot.
- 2026-11-28, 1.1 5d: commit 1c3a588 added no documentation file; it modified docs/DECISIONS_LOG.md and docs/MISSION_STATE.md. Only the lines that commit added were read (git show of the commit), as the note the Study 2 agent committed.

## Protocol 1.2 (PI decision at Checkpoint B1, second issue, 29 November 2026)

- 2026-11-29, 1.2: the file with sha256 17d0a76c...553641ad was found as `emometria-release/STUDY2B_PROTOCOL_v1.2.md`; copied to docs/STUDY2B_PROTOCOL.md; the original stays in place.
- 2026-11-29, 1.2 3a: the reasoning share counts the answered replicate 1 calls of the cells the estimand uses (two cells per arm for a contrast, one for a condition); transport failures, which return no usage, are not calls that could bill reasoning and are left out; a share with no answered call is reported as none and not marked.
- 2026-11-29, 1.2 3a: the uptake fields are `reasoning_share_high`, `reasoning_share_low`, `low_reasoning_uptake` and `uptake_marking` ("low reasoning uptake" or empty), on every row of both reasoning-contrast tables; the existing `marking` (uninformative about reasoning) is unchanged.
- 2026-11-29, 1.2 3b: the protocol hash test now checks version 1.2, and a new test checks run_study2.py, study2_providers.py and study2_config.py against tag v1.1.0-s2b2 byte for byte.

## Registration (29 November 2026)

- 2026-11-29: Study 2b registered on OSF by the PI, https://osf.io/nxra9, DOI 10.17605/OSF.IO/NXRA9, 29 November 2026 10:25 UTC (minutes only on the page). The placeholders of docs/STUDY2B_PREREGISTRATION.md were filled in a documentation commit; the registered version (sha256 75082f8d...eadf3) carries them. docs/STUDY2_PREREGISTRATION.md (Study 2's own text, inherited from v1.1.0-rc5) has placeholders of the same name and is left unchanged.
- 2026-11-29, Section 7 item 2: wait by reading the main checkout's study2_runs/S2-2026/PROGRESS.md at most once every 15 minutes (read only), and checking for live run_study2.py processes of S2-2026 by listing process names only; nothing else of Study 2 is opened. "Complete" means every cell of every Study 2 model is complete or reported incomplete and no Study 2 run process is active.
