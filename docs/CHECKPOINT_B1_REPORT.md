# Checkpoint B1 report (Study 2b)

**All three first choices were kept at an output limit of 2048 tokens: claude-opus-5-5, openai/gpt-6.2-astra and google/gemini-4-argon. Each returned 140 of 140 valid replies in the pilot, with finish reason stop on every call; no limit was doubled and no replacement was used. The OpenAI first choice is gpt-6.2-astra, not gpt-6.2-sol: the protocol's own clause selects it (Section 1). At effort low, Argon and Astra billed no reasoning tokens at all.**

28 November 2026. Branch `study2b`, worktree `emometria-s2b`. Protocol docs/STUDY2B_PROTOCOL.md 1.0 (sha256 verified). No research call has been made, and none will be made before your reply.

Points for the PI before registration:

1. **OpenAI tier.** The protocol table reads "`openai/gpt-6.2-sol` unless the snapshot shows a higher generally available tier". The stored snapshot's Sol entry says Sol is "positioned below the flagship GPT-6.2 Astra". The full listing of the same day (476 models, re-read 16:53Z; extract `docs/gate_b/openrouter_models_2026-11-28_s2b_extract.json`) contains `openai/gpt-6.2-astra`, not marked preview. Astra is therefore the first choice and Sol the replacement. Astra costs 4 times Sol per token, so it carries about two thirds of the projected cost (Section 4).
2. **Anthropic tier.** The same listing has `claude-fable-5-2`, which Anthropic calls its "most capable widely released model". The protocol table names `claude-opus-5-5` explicitly, with no "unless" clause, so I applied the table. Changing the model needs protocol version 1.1 before registration.
3. **Google tier.** Google's current model page calls Gemini 4 Carbon "our strongest reasoning model" and no longer lists Argon. The protocol table names Argon first and Carbon as replacement, so I applied the table. As in point 2, a change needs a new protocol version.
4. **Reasoning was not exercised by two models.** At the smallest documented level (effort low), Argon and Astra billed 0 reasoning tokens on all 280 of their pilot calls (5 to 6 output tokens each); Opus 5.5 billed a mean of 9 thinking tokens. This is the registered regime, and it may stay so on the CuLEmo rows. The registration text states it, so that "reasoning models" is not read as "the models reasoned".
5. **Same model as the development agent.** The Anthropic model under test, `claude-opus-5-5`, has the same identifier as the development agent that prepared Study 2b. The registration text discloses this, as the mission asks for the provider family.

## 1. Models kept and replacements

| family | first choice | outcome | replacement (fixed before the pilot) | used |
|---|---|---|---|---|
| Anthropic | `claude-opus-5-5` (Anthropic API) | kept: reachable, 0 percent invalid, rule satisfied at 2048 | `claude-opus-5` | no |
| OpenAI | `openai/gpt-6.2-astra` (OpenRouter) | kept: reachable, 0 percent invalid, rule satisfied at 2048 | `openai/gpt-6.2-sol` | no |
| Google | `google/gemini-4-argon` (OpenRouter) | kept: reachable, 0 percent invalid, rule satisfied at 2048 | `google/gemini-4-carbon` | no |

Evidence for "most capable generally available", provider paths, documented reasoning levels and prices: docs/STUDY2B_MODELS.md. One line per open choice: docs/STUDY2B_DECISIONS_LOG.md.

## 2. Decoding table (frozen at v1.1.0-s2b1; limits in docs/STUDY2B_FREEZE.md)

| model | reasoning sent | smallest documented level | sampling | output limit | limit counts reasoning | API version | prices in / out / cache write / cache read (USD per 1M) |
|---|---|---|---|---|---|---|---|
| `claude-opus-5-5` | `thinking: {type: adaptive}`, `output_config: {effort: low}` | low (thinking cannot be disabled) | none sent (sampling parameters rejected) | 2048 | yes | pinned SDK default 2026-10-21 | 4.00 / 20.00 / 5.00 / 0.20 |
| `openai/gpt-6.2-astra` | `reasoning: {effort: low}` | low (`none` rejected) | none sent (temperature not supported) | 2048 | yes | n/a | 8.00 / 40.00 / 10.00 / 0.40 |
| `google/gemini-4-argon` | `reasoning: {effort: low}` | low (minimal not supported) | temperature 0 (accepted with reasoning) | 2048 | yes | n/a | 2.00 / 10.00 / 0.1875 / 0.10 |

## 3. Pilot (S2B-PILOT; 20 synthetic scenarios, Germany, seven conditions, replicate 1, interleaved)

Runs: `run-20261128-s2b1-google--gemini-4-argon-L2048`, `run-20261128-s2b1-claude-opus-5-5-L2048` and `run-20261128-s2b1-openai--gpt-6.2-astra-L2048`, under tag v1.1.0-s2b1 and run one after another. Records are in `study2_runs/S2B-PILOT/` (not committed, as in Study 2); the summary is in `docs/s2b_pilot_summary.json` (tools/s2b_pilot_summary.py). Every returned model string equals the requested one. There were no transport failures and no retries.

| model | calls | valid | invalid | output tokens min / mean / max | reasoning tokens min / mean / max | finish reasons | largest share of limit | rule at 2048 | frozen limit | measured cost (USD) | per call (USD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `google/gemini-4-argon` | 140 | 140 | 0 | 5 / 5.2 / 6 | 0 / 0 / 0 | stop 140 | 0.3 % | satisfied | 2048 | 0.2045 | 0.001461 |
| `claude-opus-5-5` | 140 | 140 | 0 | 4 / 13.5 / 120 | 0 / 9.0 / 115 | end_turn 140 | 5.9 % | satisfied | 2048 | 0.2179 | 0.001557 |
| `openai/gpt-6.2-astra` | 140 | 140 | 0 | 5 / 5.2 / 6 | 0 / 0 / 0 | stop 140 | 0.3 % | satisfied | 2048 | 0.9130 | 0.006521 |

Pilot spend: 1.3355 USD of the 8 USD limit (OpenRouter 1.1175, matching the cost OpenRouter reported to the cent; Anthropic 0.2179, from returned usage and list prices). Costs come from returned usage and the frozen prices.

## 4. Cost for 23,200 calls per model and proposed ceilings

The projection uses measured pilot usage. The input cost per call of each condition is scaled to each research cell by the cell's estimated input tokens (characters / 4, offline dry runs of the built prompts). The output cost per call, reasoning included, is the measured mean of that condition. No retry margin is added. Proposed ceiling = expected x 1.3; the runner pauses at 90 percent of it.

| model | provider account | replicate 1 (15,200 calls) | replicate 2 (8,000 calls) | expected (USD) | per call (USD) | proposed ceiling (USD) | pause at (USD) |
|---|---|---|---|---|---|---|---|
| `claude-opus-5-5` | Anthropic | 24.03 | 13.23 | 37.26 | 0.001606 | 48.44 | 43.60 |
| `openai/gpt-6.2-astra` | OpenRouter | 102.91 | 49.39 | 152.29 | 0.006564 | 197.98 | 178.18 |
| `google/gemini-4-argon` | OpenRouter | 23.20 | 11.67 | 34.87 | 0.001503 | 45.33 | 40.80 |
| sum (69,600 calls) | | 150.14 | 74.29 | 224.42 | | 291.75 | |

What the accounts must cover for the research run at the proposed ceilings:

- **OpenRouter: 243.31 USD** (Astra 197.98 + Argon 45.33; expected 187.16), on top of 1.12 USD already spent in this pilot.
- **Anthropic: 48.44 USD** (expected 37.26), on top of 0.22 USD already spent in this pilot.

The projection assumes the CuLEmo rows produce about as much reasoning as the synthetic scenarios. If a model reasons more on real items (Opus 5.5 already reached 115 thinking tokens on one pilot call), the run pauses at 90 percent of its ceiling and waits for you.

## 5. Identity check

`tests/test_study2b.py` compares every file under prompts/ (75 files, Study 1 and Study 2) and data/ (7 files), plus tools/study1_reference.py, study2_analysis.py, study2_sensitivity.py, study2_report.py, study2_figures.py, build_study2_prompts.py, study2_guard.py, study1_manifest.json, run_experiment.py, config.py, requirements.txt, requirements.lock and docs/STUDY2_PROTOCOL.md, against tag v1.1.0-rc5. All are byte-identical, and no prompt or data file was added. The only code files that differ are study2_config.py (appended lines only; every rc5 line is unchanged and `MODELS` equals rc5), run_study2.py, study2_providers.py (one line) and __about__.py. The added files are study2b_guard.py, study2b_analyse.py, tools/s2b_pilot_summary.py and tests/test_study2b.py. Every changed line is listed in docs/STUDY2B_FREEZE.md. PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`, as the protocol states. The Study 1 archive check (`study2_guard.py verify`) passes.

## 6. Tests

309 passed: the 159 Study 2 tests, unchanged and all passing on this branch, plus 150 Study 2b tests. The new tests cover:
- the six model entries and the request bodies sent;
- the output-limit rule (ladder, flag, frozen limit, verdicts);
- the freeze check: tags v1.1.0-s2b<n> are accepted for the Study 2b ids only, and a Study 2 tag is refused for them;
- the refusal to analyse S2B-PILOT, both through study2b_analyse.py and through the unchanged loader (synthetic records);
- that no Study 2b command reads or writes an S2-2026 or S2-PILOT path, including through a symlink or the shared-budget reader;
- the pilot stop rules, and the model-string stop for both Study 2b ids;
- the identity checks of Section 5.

No test opens a network connection.

## 7. Tag

`v1.1.0-s2b1` (annotated): commit `faa249ccfc51a386559872e6c840f0adfee46896`, tree `fe5c48d285f118fa29932a65abe05938f3e15005`. Package version 1.1.0-s2b1. The documentation commit that follows the pilot changes no code, prompt, data or requirements file. It records the frozen limits, this report and the registration packet, so the runner's freeze check still passes. Nothing was merged, rebased or pushed.

## 8. Registration packet

- `docs/STUDY2B_PREREGISTRATION.md`: the full registration text. It contains the Study 2 disclosures that apply, the timing statement of protocol 3.5 and the AI systems involved. Placeholders: `{{PER_MODEL_CEILINGS_CONFIRMED}}`, `{{OSF_URL}}`, `{{OSF_DOI}}`, `{{OSF_TIMESTAMP_UTC}}`.
- `docs/osf_packet_s2b/`: 22 plain-text files, one per field of the OSF Preregistration form in order (01_title.txt to 22_context_and_additional_information.txt), with no tables and no em or en dashes. `CHOICES.md` holds the choice fields, identical to Study 2. `FILES_TO_UPLOAD.md` lists the five files.
- Field 12 (Starting and stopping rules) also carries the `{{PER_MODEL_CEILINGS_CONFIRMED}}` placeholder; the confirmed ceilings go in before pasting.

## 9. Boundaries

- **Main checkout.** I worked only in the worktree. I created the worktree, branch `study2b` and tag `v1.1.0-s2b1`; the branch and tag refs are shared with the repository, as for every worktree. Nothing in the main checkout or in `emometria-ui` was edited, staged, checked out or reset, and no process was touched.
- **Files copied from the main checkout.** `.env` was copied by file copy without opening it; no key was printed. `results/` was copied read-only from the main checkout so that the archive guard and the tests run here; neither file is committed.
- **Study 2 outcomes.** None of Study 2's outcomes or record files were opened; its PROGRESS.md was not read.
- **Package archive.** The zip stays in the main checkout's root and is not committed.
- **Network.** The only network calls were the paid pilot calls, plus public reads of the OpenRouter model list and the provider documentation pages.

```
COMPLETED: Study 2b setup, model selection (opus-5-5, gpt-6.2-astra, gemini-4-argon; replacements fixed), configuration, identity check, 309 tests, freeze and tag v1.1.0-s2b1 (commit faa249cc, tree fe5c48d2), pilot (420 calls, all valid, limit frozen at 2048 for all three, no replacement, 1.34 USD), registration text and OSF packet, this report
BLOCKS: none; three decisions for the PI before registering: gpt-6.2-astra as the OpenAI first choice (selected by the protocol clause), and whether to keep opus-5-5 and gemini-4-argon although claude-fable-5-2 and gemini-4-carbon are described by their providers as more capable (a change needs protocol 1.1 and a new pilot)
NEXT: PI confirms or changes the model set, sets the per-model ceilings (proposed 48.44 / 197.98 / 45.33 USD, sum 291.75), registers Study 2b on OSF and returns the OSF URL, DOI and timestamp; then I record the registration and wait for Study 2's data collection to finish before S2B-2026
SCHEDULE: none from the pilot; the research run waits for the end of Study 2's data collection, and Astra takes about two thirds of the 224 USD expected cost
```
