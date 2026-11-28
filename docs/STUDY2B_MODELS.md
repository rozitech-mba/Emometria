# Study 2b models (protocol Section 3.1)

Version for tag v1.1.0-s2b1, 28 November 2026. Selection rule (protocol 3.1): per provider family, the most capable generally available text model on the model listing of 28 November 2026, not marked preview, beta or experimental, reachable on an existing code path, with one replacement fixed before the pilot. A first choice is replaced only under the pilot rule of protocol 3.4. There is no continuity model.

## Result

| family | first choice | replacement | provider path | how it was fixed |
|---|---|---|---|---|
| Anthropic | `claude-opus-5-5` | `claude-opus-5` | anthropic (Claude API, existing SDK path) | named in the protocol table |
| OpenAI | `openai/gpt-6.2-astra` | `openai/gpt-6.2-sol` | openrouter | protocol table: "`openai/gpt-6.2-sol` unless the snapshot shows a higher generally available tier"; it does (below) |
| Google | `google/gemini-4-argon` | `google/gemini-4-carbon` | openrouter | named in the protocol table |

All six carry the role `confirmatory` in `study2_config.STUDY2B_MODELS`, so the unchanged analysis computes the primary family (four contrasts, Bonferroni, per cue context) for each of them.

## Evidence

Sources: (1) `docs/gate_b/openrouter_models_2026-11-28.json`, the Study 2 snapshot (15 of the 476 listed models; unchanged). (2) `docs/gate_b/openrouter_models_2026-11-28_s2b_extract.json`: the same public endpoint read again on 28 November 2026 at 16:53Z (476 models listed; sha256 of the full response recorded in the file), extract of every GPT-6.x, Gemini 4, Claude Opus 5.x and Claude Fable entry. (3) Claude API model reference (Anthropic, cached 3 November 2026, the source already used for the Study 2 Anthropic prices). (4) OpenAI API docs, "latest model" guide (`developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra`) and model page `gpt-6.2-astra`, read 28 November 2026. (5) Google AI Studio "latest model" page (`aistudio.google.com/docs/latest-model`) and the Vertex AI thinking guide, read 28 November 2026.

### OpenAI: why gpt-6.2-astra and not gpt-6.2-sol

- The stored snapshot's own `openai/gpt-6.2-sol` entry describes Sol as "positioned below the flagship GPT-6.2 Astra in the GPT-6.2 series". The full listing of the same day contains `openai/gpt-6.2-astra` ("the flagship model in the GPT-6.2 series from OpenAI, built for the hardest projects"), created 2026-11-17, not marked preview, beta or experimental, priced 8 / 40 USD per 1M input / output tokens. OpenAI's guide names Astra "for the most demanding tasks" and Sol "for complex work at lower cost".
- `openai/gpt-6.2-astra-pro` is not a separate model: OpenRouter describes it as "the same underlying model as GPT-6.2 Astra, served with `reasoning.mode` set to `pro`". It is not a higher tier, so it is not the first choice.
- Replacement, "the next tier below it": `openai/gpt-6.2-sol` (the guide names only Astra and Sol in the 6.2 series).
- General availability: OpenRouter lists Astra without a preview, beta or experimental mark (the protocol's criterion). OpenAI's model page names Google Cloud access as "Private preview"; it gives no preview mark for the OpenAI API itself.

### Anthropic: claude-opus-5-5 (protocol table), with one point for the PI

- `claude-opus-5-5` is the current Opus, "successor to Claude Opus 5" (model reference; OpenRouter: "Anthropic's flagship model for demanding reasoning, coding, and long-horizon agentic work, succeeding Claude Opus 5"). Generally available on the Claude API, not marked preview. Replacement `claude-opus-5` (the previous Opus, still served).
- **Point for the PI.** The same listing and the model reference contain `claude-fable-5-2` (OpenRouter `anthropic/claude-fable-5.2`, created 2026-11-09, 8 / 40 USD), which Anthropic calls its "most capable widely released model" and OpenRouter "Anthropic's most capable model". It is not marked preview; it requires 30-day data retention (not available under zero data retention). Under the general sentence of protocol 3.1 it would rank above Opus 5.5. The protocol table names `claude-opus-5-5` explicitly and has no "unless" clause for this family, so the table is applied as written. Changing the Anthropic model needs a new protocol version before registration (protocol Section 5).

### Google: gemini-4-argon (protocol table), with one point for the PI

- OpenRouter: `google/gemini-4-argon`, "Google's flagship reasoning model", created 2026-10-13; `google/gemini-4-carbon`, "a frontier Gemini 4 model from Google for coding, agentic and complex reasoning work", created 2026-11-10; same prices (2 / 10 USD). Neither is marked preview.
- **Point for the PI.** Google's current "latest model" page (read 28 November 2026) describes Gemini 4 Carbon as "Our strongest reasoning model for agentic coding, multimodal precision, and scientific and security reasoning" and no longer lists Argon; earlier versions of the same page (search index) called Argon "our latest, most capable model". The protocol table names Argon first and Carbon as replacement, so the table is applied as written.

## Decoding (protocol Section 3.2)

| model | path | reasoning levels documented | smallest, used | thinking or reasoning can be disabled | temperature together with reasoning | sent | output limit counts reasoning | prices in / out / cache write / cache read (USD per 1M) |
|---|---|---|---|---|---|---|---|---|
| `claude-opus-5-5` | anthropic | effort low, medium (default), high, xhigh, max; adaptive thinking | low | no: `{type: disabled}` and `budget_tokens` return HTTP 400 at every effort | no: sampling parameters return HTTP 400 (and API version 2026-10-21 rejects them on every model) | `thinking: {type: adaptive}`, `output_config: {effort: low}`, no sampling field | yes: `max_tokens` caps thinking plus text; thinking tokens billed as output, reported in `usage.output_tokens_details.thinking_tokens` | 4.00 / 20.00 / 5.00 / 0.20 |
| `claude-opus-5` | anthropic | effort low to max (default high); adaptive thinking on by default | low | yes, at effort high or below (`{type: disabled}`); not used, see decisions log | no: HTTP 400 | as Opus 5.5 | yes | 5.00 / 25.00 / 6.25 / 0.50 |
| `openai/gpt-6.2-astra` | openrouter | reasoning effort; `none` is rejected by the API; the guide says to use `low` where `none` or `minimal` was used | low | no (`none` rejected; Study 2 pilot: gpt-6.2-sol returned HTTP 400 "Reasoning is mandatory for this endpoint") | no: temperature not a supported parameter; OpenAI says to omit temperature and top_p | `reasoning: {effort: low}`, no sampling field | yes (completion tokens include reasoning tokens) | 8.00 / 40.00 / 10.00 / 0.40 |
| `openai/gpt-6.2-sol` | openrouter | as Astra | low | no | no | as Astra | yes | 2.00 / 10.00 / 2.50 / 0.10 |
| `google/gemini-4-argon` | openrouter | thinking level low, medium (default), high; minimal not supported on Gemini 4 | low | not documented (Gemini 4 Neon and Hydrogen: HTTP 400 "Reasoning is mandatory" in Study 2) | yes: temperature is a supported parameter; Gemini 4 Neon ran with temperature 0 and reasoning low through the same path in Study 2 | `temperature: 0`, `reasoning: {effort: low}` | yes (Study 2 probe: limits below 256 returned no label) | 2.00 / 10.00 / 0.1875 / 0.10 |
| `google/gemini-4-carbon` | openrouter | low, medium (default), high | low | not documented | yes (supported parameter) | as Argon | yes | 2.00 / 10.00 / 0.1875 / 0.10 |

OpenRouter prices are the listing's per-token prices times 10^6 (`input_cache_write`, `input_cache_read`); Anthropic cache write is 1.25 x input (5-minute TTL), cache read as listed in the model reference. The output limit is not part of the table: it is set per model by the pilot rule (2048, doubled while any call uses more than half of it, up to 8192) and frozen in docs/STUDY2B_FREEZE.md.

No server-side refusal fallback is sent to the Anthropic models: a fallback would answer with another model inside the same call. A reply with finish reason `refusal` stays as parsed (invalid), and a returned model string that differs from the requested one pauses every Study 2b run (mission boundary 6).

## Estimated cost before the pilot

Built prompts, characters / 4 (offline dry runs, `study2_runs/_dryrun/S2B-PILOT/` and `.../S2B-2026/`): 931 estimated input tokens per pilot call (140 calls), 975 per research call (14,816,588 for the 15,200 calls of replicate 1). Output, including reasoning, is unknown before the pilot; at an assumed 300 output tokens per call one pilot pass costs about 0.7 USD (Argon), 1.4 USD (Opus 5.5, before caching) and 2.7 USD (Astra). The pilot measures the cost; the CP B1 cost table uses measured usage only.
