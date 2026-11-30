# Study 2 Gate B material (no money spent)

Prepared 2026-11-28 for Checkpoint 1. Model availability comes from the public OpenRouter model list (476 models, retrieved 2026-11-28, response sha256 `324ebe75b838f5f5...`, trimmed copy in `docs/gate_b/`) and from the Claude API model reference. No API key was used: `.env` does not exist in Phase 1, so Anthropic `models.list()` and the free token counter were not called; access on the PI's accounts is confirmed by the pilot (protocol 3.5).

## 1. The temperature constraint

Protocol Section 3.6 fixes temperature 0. On the current provider surfaces this rules out the newest models of two families:

- Anthropic: models from Claude 4.7 on accept only default sampling, and API version 2026-10-21 (sent by the installed SDK, anthropic 2.14.0) rejects any `temperature` field on every model. Temperature 0 is available only on Claude Sonnet 4.6, Opus 4.6 and Haiku 4.5, with the request pinned to anthropic-version 2023-06-01 (implemented as a per-model setting; see `study2_providers.request_headers`).
- OpenAI (via OpenRouter): no current text model lists `temperature` among its supported parameters; the most recent one that does is GPT-4o (the Study 1 model).
- Google (via OpenRouter): the Gemini 4 models list `temperature`.

Mission Section 4 item 11 says to report this before the freeze and not to fall back silently. The recommendation below keeps temperature 0 as registered; choosing the newest models instead would need protocol version 1.2 (decoding at the provider default), which is the PI's decision.

## 2. Study 1 identifiers

| identifier | path | served | temperature | role |
|---|---|---|---|---|
| `claude-opus-4-6` | Anthropic SDK | Active in the Claude API model reference; not checked against the account in Phase 1 (no key in .env). A free models.list call on 28 November 2026, made before this mission at the PI's request with the key stored in the desktop GUI, listed it. | only with anthropic-version 2023-06-01 | Study 1 SDK id (primary_run_data/claude-opus-4-6, not the manuscript's copy) |
| `anthropic/claude-opus-4.6` | OpenRouter | yes (listed) | supported | manuscript copy (results/anthropic--claude-opus-4.6); continuity candidate |
| `openai/gpt-4o` | OpenRouter | yes (listed) | supported | manuscript copy (results/openai--gpt-4o) |
| `google/gemini-3-flash-preview` | OpenRouter | yes (listed) | supported | manuscript copy (results/google--gemini-3-flash-preview) |

Continuity run: the manuscript's Claude copy was produced with `anthropic/claude-opus-4.6` on OpenRouter, which is still listed, so the continuity run is available with that exact identifier (decision 4: the PI answers yes or no at CP1).

## 3. Shortlist

Rule (Mission Section 4 item 10): per provider family, the most recent generally available model not marked preview, beta or experimental, whose reasoning can be disabled or limited, whose output limit does not count hidden reasoning (or with the budget documented), on an existing code path, at an affordable price; plus the registered decoding (temperature 0).

| family | identifier | path | release status | temperature | reasoning control | output-limit semantics | prices in / out / cache read (USD per 1M) | verdict |
|---|---|---|---|---|---|---|---|---|
| Anthropic | `claude-sonnet-4-6` | Anthropic SDK | Active (model reference); account access confirmed only by the pilot | temperature 0 accepted only with anthropic-version 2023-06-01; the installed SDK (anthropic 2.14.0) sends 2026-10-21, under which any temperature field returns 400, so the model entry sets anthropic_version 2023-06-01 | thinking is off when the thinking parameter is omitted | max_tokens counts visible text only (no thinking) | 3 / 15 / 0.3 | **RECOMMENDED** |
| Anthropic | `claude-haiku-4-5` | Anthropic SDK | Active | temperature 0 accepted only with anthropic-version 2023-06-01; the installed SDK (anthropic 2.14.0) sends 2026-10-21, under which any temperature field returns 400, so the model entry sets anthropic_version 2023-06-01 | thinking off by default | visible text only | 1 / 5 / 0.1 | **alternative (cheaper, older)** |
| Anthropic | `claude-sonnet-5-5` | Anthropic SDK | Active, newest Sonnet | rejects non-default sampling: temperature 0 returns 400 | thinking off only with {type: between_tools} | visible text only when between_tools | 2 / 10 / 0.1 | **excluded under protocol 3.6 (temperature 0)** |
| Anthropic | `claude-opus-5-5` | Anthropic SDK | Active, newest Opus | rejects sampling parameters (400) | thinking cannot be disabled (effort low is the minimum) | thinking tokens count toward max_tokens | 4 / 20 / 0.2 | **excluded (temperature; reasoning not disableable)** |
| Anthropic | `claude-haiku-5-5` | Anthropic SDK | Active, newest Haiku | rejects non-default sampling (400) | thinking can be disabled at effort high or below | visible text only when disabled | 0.1 / 0.5 / 0.01 | **excluded under protocol 3.6 (temperature 0)** |
| OpenAI | `openai/gpt-6.2-sol` | OpenRouter | listed 2026-11-17, not marked preview | temperature not in supported_parameters | reasoning effort none (OpenRouter) | reasoning tokens count toward max_tokens | 2 / 10 / 0.1 | **excluded under protocol 3.6 (temperature 0)** |
| OpenAI | `openai/gpt-6.1-terra` | OpenRouter | listed 2026-10-26, not marked preview | temperature not in supported_parameters | reasoning effort none (OpenRouter) | reasoning tokens count toward max_tokens | 1 / 5 / 0.05 | **excluded under protocol 3.6 (temperature 0)** |
| Google | `google/gemini-4-neon` | OpenRouter | listed 2026-11-18, not marked preview in id, name or description | temperature supported | reasoning {effort: none}; OpenRouter maps an unsupported level to the nearest one, so the pilot must show reasoning_tokens = 0 | reasoning tokens count toward max_tokens | 3 / 15 / 0.15 | **RECOMMENDED** |
| Google | `google/gemini-4-hydrogen` | OpenRouter | listed 2026-11-12, not marked preview | temperature supported | as Gemini 4 Neon | as Gemini 4 Neon | 1.5 / 7.5 / 0.075 | **alternative (cheaper)** |
| Google | `google/gemini-4-carbon` | OpenRouter | listed 2026-11-10, not marked preview | temperature supported | as Gemini 4 Neon | as Gemini 4 Neon | 2 / 10 / 0.1 | **alternative (frontier tier)** |
| Google | `google/gemini-4-argon` | OpenRouter | listed 2026-10-13, flagship reasoning model | temperature supported | reasoning model; disabling not documented | as Gemini 4 Neon | 2 / 10 / 0.1 | **not preferred (reasoning-first)** |

**Recommended pair:** `claude-sonnet-4-6` (Anthropic SDK) and `google/gemini-4-neon` (OpenRouter): two provider families, both accept temperature 0, both can run without reasoning, both on existing code paths. Neither is presented as identically configured: Sonnet 4.6 runs on an older API version with thinking off; Gemini 4 Neon runs with reasoning effort none, whose effect the pilot must confirm (reasoning tokens 0).

Alternatives the PI may name instead: `claude-haiku-4-5` (cheaper, older), `google/gemini-4-hydrogen` (cheaper). With a protocol change to provider-default sampling: `claude-sonnet-5-5` (between_tools) and `openai/gpt-6.2-sol` (reasoning none).

## 4. Decoding table

| model | path | temperature | max_tokens | reasoning | other | note |
|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | anthropic | 0 | 16 | not sent | anthropic-version 2023-06-01 | thinking parameter omitted (off); Study 1 output limit |
| `google/gemini-4-neon` | openrouter | 0 | 16 | {"effort": "none"} | none | if the pilot shows reasoning tokens or truncated answers, the smallest documented level with a larger max_tokens is set in rc2 and recorded |
| `anthropic/claude-opus-4.6` | openrouter | 0 | 16 | not sent | none | continuity run; identical to the Study 1 request except the system prompts |

All three keep Study 1's output limit of 16 tokens. The Anthropic cache mechanism (`cache_control: ephemeral` on the system block) is sent on every Anthropic SDK request with a system prompt, as in Study 1; OpenRouter requests carry no cache marker, as in Study 1.

## 5. Token counts per condition, Germany (provisional)

Offline dry run on prompts built from the **proposed** partition (`--provisional`, outside prompts/study2/); estimate = characters / 4, not a provider count. Anthropic's free counter replaces it once keys are in `.env`, the pilot replaces both with measured usage.

| condition | calls | system tokens (est.) | mean input tokens per call (est.) | total input tokens (est.) |
|---|---|---|---|---|
| s2a | 400 | 40 | 150 | 60,121 |
| s2b | 400 | 81 | 191 | 76,521 |
| s2x | 400 | 1256 | 1366 | 546,521 |
| s2l | 400 | 249 | 359 | 143,721 |
| s2xl | 400 | 1390 | 1500 | 600,121 |
| s2m | 400 | 1345 | 1455 | 582,121 |
| s2h | 400 | 1382 | 1492 | 596,921 |

## 6. Cost table

Calls: pilot 140; replicate 1 15,200; replicate 2 8,000 per model; continuity 15,200 (same scope as replicate 1). Estimated input tokens: pilot 130,372, replicate 1 14,796,588, replicate 2 7,421,216. Every figure includes a 5% retry margin. 'At limit' bills every call at the full output limit (16 tokens, the upper bound without reasoning); 'expected' bills 2 output tokens. The caching column assumes one 5-minute cache write per cell and reads afterwards (interleaving reuses each condition's system prompt every few seconds), only where the estimated system prompt reaches the model's minimum cacheable length; it is a lower bound that holds only without pauses longer than 5 minutes. Hidden reasoning tokens, if a model bills any, are not included and are measured by the pilot.

| model | role | scope | no caching, at limit | no caching, expected | caching, expected | price source |
|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | primary | pilot (20 synthetic x 7 conditions, Germany) | 0.45 | 0.42 | 0.13 | Claude API reference, cached 2026-11-03 |
| `claude-sonnet-4-6` | primary | replicate 1 (5 x 7 x 400 + 3 x 400) | 50.44 | 47.09 | 12.20 | Claude API reference, cached 2026-11-03 |
| `claude-sonnet-4-6` | primary | replicate 2 (5 x 4 x 400) | 25.39 | 23.63 | 6.97 | Claude API reference, cached 2026-11-03 |
| `google/gemini-4-neon` | primary | pilot (20 synthetic x 7 conditions, Germany) | 0.45 | 0.42 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-neon` | primary | replicate 1 (5 x 7 x 400 + 3 x 400) | 50.44 | 47.09 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-neon` | primary | replicate 2 (5 x 4 x 400) | 25.39 | 23.63 | n/a | OpenRouter listing, 2026-11-28 |
| `anthropic/claude-opus-4.6` | continuity | continuity (15,200 calls) | 84.07 | 78.48 | n/a | OpenRouter listing, 2026-11-28 |
| `claude-haiku-4-5` | alternative | pilot (20 synthetic x 7 conditions, Germany) | 0.15 | 0.14 | 0.14 | Claude API reference, cached 2026-11-03 |
| `claude-haiku-4-5` | alternative | replicate 1 (5 x 7 x 400 + 3 x 400) | 16.81 | 15.70 | 15.70 | Claude API reference, cached 2026-11-03 |
| `claude-haiku-4-5` | alternative | replicate 2 (5 x 4 x 400) | 8.46 | 7.88 | 7.88 | Claude API reference, cached 2026-11-03 |
| `google/gemini-4-hydrogen` | alternative | pilot (20 synthetic x 7 conditions, Germany) | 0.22 | 0.21 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-hydrogen` | alternative | replicate 1 (5 x 7 x 400 + 3 x 400) | 25.22 | 23.54 | n/a | OpenRouter listing, 2026-11-28 |
| `google/gemini-4-hydrogen` | alternative | replicate 2 (5 x 4 x 400) | 12.70 | 11.81 | n/a | OpenRouter listing, 2026-11-28 |

Totals (USD, with retry margin):

| model | role | no caching, at limit | no caching, expected | with caching where possible, expected |
|---|---|---|---|---|
| `claude-sonnet-4-6` | primary | 76.28 | 71.13 | 19.30 |
| `google/gemini-4-neon` | primary | 76.28 | 71.13 | 71.13 |
| `anthropic/claude-opus-4.6` | continuity | 84.07 | 78.48 | 78.48 |
| `claude-haiku-4-5` | alternative | 25.43 | 23.71 | 23.71 |
| `google/gemini-4-hydrogen` | alternative | 38.14 | 35.57 | 35.57 |

**Recommended pair, pilot + replicate 1 + replicate 2:** 152.56 USD at the output limit, 142.26 USD expected without caching, 90.44 USD with Anthropic caching. **With the continuity run:** 236.62 USD at the limit, 220.74 USD expected.

The ceiling is the PI's decision at CP1; the runner pauses at 90 percent of it, counting the pilot and the research run together. The table is recomputed from measured pilot usage before CP2.
