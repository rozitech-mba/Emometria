Study type: experiment with large language models; within-item design (every item is presented under every condition of its context).

Conditions (protocol Section 3.3). Each context has one template, slot order: wrapper opening, opening bridge, content, cues, closing bridge, all in the system message; the bridges are present only where a slot is filled. The user message is identical in every condition and identical to Study 1 condition 3.

| id | code | content |
|---|---|---|
| S2-A | s2a | wrapper without country identification (anchor) |
| S2-B | s2b | wrapper with country identification (matched base) |
| S2-X | s2x | wrapper, bridges, cultural content without cues |
| S2-L | s2l | wrapper, bridges, label cues without content |
| S2-XL | s2xl | wrapper, bridges, content and cues |
| S2-M | s2m | the target context's wrapper and bridges with another context's approved content, verbatim, under the fixed rotation (Germany receives the UAE content, the UAE the Ethiopian, Ethiopia the Indian, India the Mexican, Mexico the German); five cue contexts only |
| S2-H | s2h | the Study 1 condition 3 system prompt, unmodified |

Prompt files: built from prompts/study2/decisions.yaml (sha256 `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8`); manifest prompts/study2/PROMPT_MANIFEST.json (sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`); the sha256 of each of the 38 files is listed in docs/STUDY2_FREEZE.md. Cue dose per context: prompts/study2/CUE_DOSE.md. Boundary sentences: prompts/study2/BOUNDARY_SENTENCES.md.

Contexts: Germany, UAE, Ethiopia, India, Mexico (all seven conditions); the USA runs S2-A, S2-B and S2-X only, because its approved partition contains no cue sentence.

Models, roles and decoding (protocol Sections 3.5 and 3.6; frozen 28 November 2026):

| role | model | path | sampling | output limit | reasoning | API version |
|---|---|---|---|---|---|---|
| confirmatory | claude-sonnet-4-6 | Anthropic API | temperature 0 | 16 | thinking parameter omitted | 2023-06-01 |
| confirmatory | google/gemini-4-neon | OpenRouter | temperature 0 | 2048 | effort low; reasoning cannot be disabled on Gemini 4, reasoning tokens are billed and recorded per call | |
| continuity | anthropic/claude-opus-4.6 | OpenRouter | temperature 0 | 16 | not sent | |
| generalisation | claude-sonnet-5-5 | Anthropic API | provider default, no sampling parameter sent | 16 | thinking off ({type: between_tools}) | as sent by the pinned SDK (2026-10-21) |

Pilot outcome under the rules fixed before the pilot (docs/STUDY2_FREEZE.md). Reasoning cannot be disabled on Gemini 4: with reasoning effort none, google/gemini-4-neon, its reserve google/gemini-4-hydrogen and the planned second generalisation model openai/gpt-6.2-sol each returned HTTP 400 with the response body `{"error":{"message":"Reasoning is mandatory for this endpoint and cannot be disabled.","code":400,"metadata":{"provider_name":null}}}`. Gemini 4 Hydrogen was dropped as reserve and openai/gpt-6.2-sol was dropped and not replaced (protocol 1.2 Section 3.5); the generalisation arm has one model, claude-sonnet-5-5. Gemini 4 Neon runs at the smallest documented reasoning level (low); the rule's probe gave an output limit of 512 tokens, which the investigator raised to 2048 before registration because one pilot call used 488 of 512 and a reply cut off by the limit is scored invalid. The repeated pilot at 2048 (140 calls) ended every call with finish reason stop and a valid label (output tokens 63 to 868, mean 191). The two confirmatory models are therefore not identically configured: claude-sonnet-4-6 runs without reasoning and with a 16-token limit; google/gemini-4-neon runs with reasoning at effort low (billed and recorded per call) and with a 2048-token limit. Replies that end on the output limit are counted per model, context and condition and stay invalid, as Section 4.1 of the protocol says.

Two decoding regimes, and why. Temperature 0 is the registered decoding of the primary family: it removes sampling variation as far as each provider allows and links Study 2 to Study 1 like for like; replicate 2 measures how repeatable each model's answers are in practice. On 28 November 2026 the newest models of two provider families no longer accept a temperature setting (Anthropic models from Claude 4.7 on; every current OpenAI text model on the provider path used here). They run as generalisation models at the provider default, with no sampling parameter sent, and are reported as secondary; they never enter the primary family, so two decoding regimes are never mixed in one inferential family. The continuity model is the Study 1 model of the manuscript's Claude copy, with the Study 1 decoding.
