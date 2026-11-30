# Study 2 cost estimate for the final model set (before the pilot)

Model set, roles and decoding as decided at CP1 (docs/CP1_REPLY.md Section 5; study2_config.MODELS). Prompts: the build from the approved decisions file (prompts/study2/). Token counts: Anthropic count_tokens (free) for the two Anthropic SDK models; characters / 4 for the OpenRouter models. Output: 2 tokens per call expected, 16 at the limit; no reasoning tokens assumed (the pilot measures them). Every figure includes a 5% retry margin. Caching: Anthropic SDK models only, one 5-minute write per cell and reads afterwards where the system prompt reaches the model's minimum cacheable length (lower bound). The pilot replaces these figures with measured ones; per-model ceilings are proposed at CP2.

| model | role | scope | calls | input tokens | no caching, expected | no caching, at limit | caching, expected | token source |
|---|---|---|---|---|---|---|---|---|
| `claude-sonnet-4-6` | confirmatory | pilot | 140 | 104,148 | 0.33 | 0.36 | 0.16 | Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means) |
| `claude-sonnet-4-6` | confirmatory | rep1 | 15,200 | 11,739,720 | 37.46 | 40.81 | 12.28 | Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means) |
| `claude-sonnet-4-6` | confirmatory | rep2 | 8,000 | 5,877,360 | 18.77 | 20.53 | 6.80 | Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means) |
| `google/gemini-4-neon` | confirmatory | pilot | 140 | 130,372 | 0.42 | 0.45 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `google/gemini-4-neon` | confirmatory | rep1 | 15,200 | 14,816,588 | 47.15 | 50.50 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `google/gemini-4-neon` | confirmatory | rep2 | 8,000 | 7,421,216 | 23.63 | 25.39 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `google/gemini-4-hydrogen` | confirmatory | pilot | 140 | 130,372 | 0.21 | 0.22 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `google/gemini-4-hydrogen` | confirmatory | rep1 | 15,200 | 14,816,588 | 23.58 | 25.25 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `google/gemini-4-hydrogen` | confirmatory | rep2 | 8,000 | 7,421,216 | 11.81 | 12.70 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `anthropic/claude-opus-4.6` | continuity | pilot | 140 | 130,372 | 0.69 | 0.74 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `anthropic/claude-opus-4.6` | continuity | rep1 | 15,200 | 14,816,588 | 78.59 | 84.17 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `claude-sonnet-5-5` | generalisation | pilot | 140 | 157,968 | 0.33 | 0.36 | 0.09 | Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means) |
| `claude-sonnet-5-5` | generalisation | rep1 | 15,200 | 18,038,120 | 38.20 | 40.43 | 8.51 | Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means) |
| `claude-sonnet-5-5` | generalisation | rep2 | 8,000 | 9,054,560 | 19.18 | 20.36 | 5.00 | Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means) |
| `openai/gpt-6.2-sol` | generalisation | pilot | 140 | 130,372 | 0.28 | 0.30 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `openai/gpt-6.2-sol` | generalisation | rep1 | 15,200 | 14,816,588 | 31.43 | 33.67 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |
| `openai/gpt-6.2-sol` | generalisation | rep2 | 8,000 | 7,421,216 | 15.75 | 16.93 | n/a | characters / 4 on the built prompts (estimate; the pilot measures) |

| model | role | total, expected | total, at limit | total with caching where possible | estimated cost per pilot call (no caching, expected) |
|---|---|---|---|---|---|
| `claude-sonnet-4-6` | confirmatory | 56.56 | 61.70 | 19.24 | 0.002262 |
| `google/gemini-4-neon` | confirmatory | 71.19 | 76.34 | 71.19 | 0.002824 |
| `google/gemini-4-hydrogen` | confirmatory | 35.60 | 38.17 | 35.60 | 0.001412 |
| `anthropic/claude-opus-4.6` | continuity | 79.28 | 84.91 | 79.28 | 0.004706 |
| `claude-sonnet-5-5` | generalisation | 57.72 | 61.15 | 13.60 | 0.002277 |
| `openai/gpt-6.2-sol` | generalisation | 47.46 | 50.89 | 47.46 | 0.001882 |

Expected cost by role (no caching; the reserve google/gemini-4-hydrogen counted only for its pilot, which is in its row above): confirmatory 127.75 USD; continuity 79.28 USD; generalisation 105.18 USD; all roles 312.21 USD against the ceiling of 400 USD.

OpenRouter share (expected, without the reserve): 197.94 USD. The OpenRouter key reports a limit of 250 USD of its own (checked on 28 November 2026 with the free key endpoint).

