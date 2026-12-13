# Study 2b models and reasoning arms (protocol 1.1, Sections 3.1 and 3.2)

Version for tag v1.1.0-s2b2, 28 November 2026. Selection rule (protocol 3.1): per provider family, the most capable generally available text model on the model listing of 28 November 2026, not marked preview, beta or experimental, reachable on an existing code path; the replacement is the next model below the first choice under the same rule. A variant that serves the same underlying model under another reasoning mode is not a separate model and is not used. A first choice is replaced only under the pilot rule of protocol 3.4; no third model is tried. There is no continuity model.

## Result

| family | first choice | replacement | provider path |
|---|---|---|---|
| Anthropic | `claude-fable-5-2` | `claude-opus-5-5` | Anthropic API (the existing SDK path of run_study2.py) |
| OpenAI | `openai/gpt-6.2-astra` | `openai/gpt-6.2-sol` | OpenRouter |
| Google | `google/gemini-4-carbon` | `google/gemini-4-argon` | OpenRouter |

Each model runs in two arms (protocol 3.2): **Low**, the smallest reasoning level the provider documents for the model, and **High**, the level named `high`. The twelve entries (model x arm) are `study2_config.STUDY2B_ENTRIES`, keyed `<model>@<arm>`; all carry the role `confirmatory`, so the unchanged analysis computes the primary family per model and per arm (one run id per model and arm).

## Evidence

Sources: (1) `docs/gate_b/openrouter_models_2026-11-28.json`, the Study 2 snapshot (unchanged). (2) `docs/gate_b/openrouter_models_2026-11-28_s2b_extract.json`, the full public listing of the same day (476 models, read 16:53Z), extract of every GPT-6.x, Gemini 4, Claude Opus 5.x and Claude Fable entry. (3) Claude API model reference (Anthropic, cached 3 November 2026). (4) OpenAI API docs, "latest model" guide for gpt-6.2-astra and the model pages of gpt-6.2-astra and gpt-6-astra (read 28 November 2026). (5) Google AI Studio "latest model" page and the Vertex AI thinking guide (read 28 November 2026).

- **Anthropic.** `claude-fable-5-2` (OpenRouter `anthropic/claude-fable-5.2`, created 2026-11-09): Anthropic calls it its "most capable widely released model", OpenRouter "Anthropic's most capable model for the most demanding technical work". Not marked preview. Claude Mythos 5.2 is restricted to verified organizations and is not generally available. Replacement: `claude-opus-5-5`, "the current Opus", described by Anthropic as the most capable model below the Fable line.
- **OpenAI.** The stored snapshot's `openai/gpt-6.2-sol` entry says Sol is "positioned below the flagship GPT-6.2 Astra in the GPT-6.2 series"; the listing contains `openai/gpt-6.2-astra` ("the flagship model in the GPT-6.2 series"), created 2026-11-17, not marked preview. OpenAI's guide names Astra "for the most demanding tasks" and Sol "for complex work at lower cost". `openai/gpt-6.2-astra-pro` is "the same underlying model as GPT-6.2 Astra, served with `reasoning.mode` set to `pro`", a reasoning-mode variant, not used. Replacement: `openai/gpt-6.2-sol`.
- **Google.** Google's current model page describes Gemini 4 Carbon as "Our strongest reasoning model for agentic coding, multimodal precision, and scientific and security reasoning"; OpenRouter `google/gemini-4-carbon` ("a frontier Gemini 4 model"), created 2026-11-10, not marked preview. Replacement: `google/gemini-4-argon` (OpenRouter "Google's flagship reasoning model", created 2026-10-13; earlier versions of Google's page called it "our latest, most capable model"), the next model below Carbon.

## Reasoning levels, request fields and limits, per model and arm

`high` is documented under that name by all three providers (protocol 3.2). Every output limit below counts reasoning tokens; the limit is one value per model, the same in both arms, set by the pilot (docs/STUDY2B_FREEZE.md).

| model | levels documented | arm Low: fields sent | arm High: fields sent | `high` under that name | temperature with reasoning at both levels | sampling sent | output limit counts reasoning | prices in / out / cache write / cache read (USD per 1M) |
|---|---|---|---|---|---|---|---|---|
| `claude-fable-5-2` | effort low, medium, high (default), xhigh, max; thinking always on | `thinking: {type: adaptive}`, `output_config: {effort: low}` | `thinking: {type: adaptive}`, `output_config: {effort: high}` | yes | no: sampling parameters return HTTP 400 on this model (and on API version 2026-10-21 on every model) | none | yes: `max_tokens` caps thinking plus text; thinking billed as output, reported in `usage.output_tokens_details.thinking_tokens` | 8.00 / 40.00 / 10.00 / 0.20 |
| `claude-opus-5-5` | effort low, medium (default), high, xhigh, max; thinking cannot be disabled | as Fable, effort low | as Fable, effort high | yes | no: HTTP 400 | none | yes | 4.00 / 20.00 / 5.00 / 0.20 |
| `openai/gpt-6.2-astra` | reasoning effort low, medium, high, xhigh, max (the GPT-6 Astra model page; effort `none` is rejected, and the 6.2 guide says to use `low` where `none` or `minimal` was used) | `reasoning: {effort: low}` | `reasoning: {effort: high}` | yes | no: temperature is not a supported parameter; OpenAI says to omit temperature and top_p | none | yes (completion tokens include reasoning tokens) | 8.00 / 40.00 / 10.00 / 0.40 |
| `openai/gpt-6.2-sol` | as Astra | `reasoning: {effort: low}` | `reasoning: {effort: high}` | yes | no | none | yes | 2.00 / 10.00 / 2.50 / 0.10 |
| `google/gemini-4-carbon` | thinking level low, medium (default), high; minimal not supported on Gemini 4 | `temperature: 0`, `reasoning: {effort: low}` | `temperature: 0`, `reasoning: {effort: high}` | yes | yes: temperature is a supported parameter of the model; accepted together with reasoning low on Gemini 4 Argon and Neon through the same path (version 1.0 pilot; Study 2); confirmed for both levels by the pilot | `temperature: 0` | yes (Gemini counts thinking against the output limit) | 2.00 / 10.00 / 0.1875 / 0.10 |
| `google/gemini-4-argon` | low, medium (default), high | as Carbon, effort low | as Carbon, effort high | yes | yes (as Carbon) | `temperature: 0` | yes | 2.00 / 10.00 / 0.1875 / 0.10 |

OpenRouter bodies also carry `usage: {include: true}` (usage accounting, as in Study 2). OpenRouter prices are the listing's per-token prices x 10^6; Anthropic cache write is 1.25 x input (5-minute TTL), cache read as in the model reference.

## claude-fable-5-2: provider path and data retention

- Path: the Anthropic API through the pinned SDK (anthropic 2.14.0), the same code path as the Study 2 Anthropic models; API version as the SDK sends it (2026-10-21).
- Data retention: Claude Fable 5.2 requires 30-day data retention. It is not available under zero data retention unless Anthropic has expressly authorized it; a request from an organization whose retention configuration does not meet the requirement returns HTTP 400 `invalid_request_error`. If the account cannot reach the model, the pilot records it as not reached and the replacement rule applies.
- The raw chain of thought is never returned (thinking display is "omitted" by default); only the billed thinking tokens are recorded.

## Refusals

No server-side refusal fallback is sent to any Anthropic model (a fallback would answer with another model inside the same call). A reply with finish reason `refusal` stays as parsed (invalid). A returned model string that differs from the requested one pauses every Study 2b run (mission boundary 6).

## Version 1.0 (superseded, not registered)

Protocol 1.0 named `claude-opus-5-5`, `openai/gpt-6.2-astra` and `google/gemini-4-argon` at the smallest reasoning level only; its pilot is kept under `study2_runs/S2B-PILOT/run-20261128-s2b1-*` (tag v1.1.0-s2b1) and is reported in docs/CHECKPOINT_B1_REPORT.md. Protocol 1.1 Section 0 gives the two reasons for the change.
