Responses are collected through the provider APIs with the frozen code (Emometria, docs/STUDY2_FREEZE.md): one call per item and condition, the decoding of the model's role, interleaved order, per-call provenance (redacted request, raw response, provider identifiers, usage including reasoning tokens, timestamps, retries, hashes). Three attempts per call; failed calls are retried once more at the end of each cell.

Models, roles and decoding (protocol Sections 3.5 and 3.6; frozen 28 November 2026):

| role | model | path | sampling | output limit | reasoning | API version |
|---|---|---|---|---|---|---|
| confirmatory | claude-sonnet-4-6 | Anthropic API | temperature 0 | 16 | thinking parameter omitted | 2023-06-01 |
| confirmatory | google/gemini-4-neon | OpenRouter | temperature 0 | 512 | effort low; reasoning cannot be disabled on Gemini 4, reasoning tokens are billed and recorded per call | |
| continuity | anthropic/claude-opus-4.6 | OpenRouter | temperature 0 | 16 | not sent | |
| generalisation | claude-sonnet-5-5 | Anthropic API | provider default, no sampling parameter sent | 16 | thinking off ({type: between_tools}) | as sent by the pinned SDK (2026-10-21) |

Pilot outcome under the rules fixed before the pilot (docs/STUDY2_FREEZE.md): reasoning cannot be disabled on Gemini 4 (HTTP 400), so neither Gemini 4 Neon nor its reserve Hydrogen met the zero-reasoning test, and Neon runs at the smallest documented level (low) with the output limit raised to 512 tokens, the first rung of a probe ladder (64 to 4,096) at which every probe call returned a label. The two confirmatory models are therefore not identically configured: Claude Sonnet 4.6 runs without reasoning and a 16-token limit, Gemini 4 Neon with low reasoning (mean 189 billed output tokens per pilot call) and a 512-token limit. The planned second generalisation model, openai/gpt-6.2-sol, was dropped and not replaced because its reasoning cannot be disabled (protocol 1.2 Section 3.5).

Two decoding regimes, and why. Temperature 0 is the registered decoding of the primary family: it keeps decoding deterministic and links Study 2 to Study 1 like for like. On 28 November 2026 the newest models of two provider families no longer accept a temperature setting (Anthropic models from Claude 4.7 on; every current OpenAI text model on the provider path used here). They run as generalisation models at the provider default, with no sampling parameter sent, and are reported as secondary; they never enter the primary family, so two decoding regimes are never mixed in one inferential family. The continuity model is the Study 1 model of the manuscript's Claude copy, with the Study 1 decoding.
