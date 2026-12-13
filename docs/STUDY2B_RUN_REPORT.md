# Study 2b run report: S2B-2026

Emometria Study 2b, protocol 1.3 (sha256 `5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083`), registered on OSF, https://osf.io/nxra9 (DOI 10.17605/OSF.IO/NXRA9). Code: tag `v1.1.0-s2b3` (commit `a3b5b5f254534c8b87fdf6f1fa9c7344333a146d`); every `code_revision` in the records is a commit that differs from the tag only under `docs/`. Written 9 December 2026 after the end of data collection (last call 8 December 2026, 10:33:42 UTC).

## Runs

Six runs, three models by two reasoning arms, each 23,200 calls (replicate 1: 38 cells, English with 3 conditions and the five cue contexts with 7, 15,200 calls; replicate 2: the five cue contexts with 4 conditions, 20 cells, 8,000 calls; 400 items per cell). Arm High size `full` for all three models. All records are at the registered location `study2_runs/S2B-2026/<run id>/` (D1: the arm High folders were collected under `study2_runs/S2B-2026-HIGH/S2B-2026/` and copied there on 9 December 2026 with identical sha256 for all 183 files).

| run id | model | arm | provider | output limit | final ceiling (USD) | invocations | records | valid | invalid | retries | transport failures | missing | first call (UTC) | last call (UTC) | deviations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `run-20261129-claude-fable-5-2-low` | claude-fable-5-2 | Low | anthropic | 2,048 | 90.00 | 5 | 23,200 | 23,200 | 0 | 0 | 0 | 0 | 2026-11-30 13:12:15 | 2026-12-01 09:25:24 | D1, D2, D3 |
| `run-20261129-claude-fable-5-2-high` | claude-fable-5-2 | High | anthropic | 2,048 | 215.00 | 4 | 23,200 | 23,200 | 0 | 0 | 0 | 0 | 2026-11-30 13:12:17 | 2026-12-01 16:16:27 | D1, D2, D3 |
| `run-20261129-openai--gpt-6.2-astra-low` | openai/gpt-6.2-astra | Low | openrouter | 2,048 | 197.98 | 2 | 23,200 | 23,200 | 0 | 3 | 0 | 0 | 2026-11-30 13:12:17 | 2026-12-01 03:50:53 | D1 |
| `run-20261129-openai--gpt-6.2-astra-high` | openai/gpt-6.2-astra | High | openrouter | 2,048 | 232.28 | 2 | 23,200 | 23,200 | 0 | 6 | 0 | 0 | 2026-11-30 13:12:17 | 2026-12-01 16:06:57 | D1 |
| `run-20261129-google--gemini-4-argon-low` | google/gemini-4-argon | Low | openrouter | 8,192 | 45.33 | 2 | 23,200 | 23,182 | 18 | 10 | 0 | 0 | 2026-11-30 13:12:18 | 2026-12-01 18:32:01 | D1 |
| `run-20261129-google--gemini-4-argon-high` | google/gemini-4-argon | High | openrouter | 8,192 | 400.00 | 10 | 23,200 | 22,630 | 570 | 26 | 0 | 0 | 2026-11-30 13:12:44 | 2026-12-08 10:33:42 | D1, D4, D5, D6 |

Valid, invalid, retries and missing are the counts of the runner's final `finish` event and of the records; the two agree for every run. Every record file holds 400 distinct items; every run passes the runner's own record verification (`verify_records`, data and prompt hashes) at the registered location.

## Cost per run (runner and billed)

Runner cost: the cost the frozen runner counts from the usage of each call and the price table of the configuration (the figure its budget pauses use). Billed cost: the sum of `usage.provider_cost_usd`, the cost the provider reported for each call. OpenRouter reports it for every call; the Anthropic API does not return a cost, so for claude-fable-5-2 no billed cost is recorded and the runner cost is the only figure.

| run id | runner cost (USD) | billed cost (USD) | calls with a billed cost | billed / runner |
|---|---|---|---|---|
| `run-20261129-claude-fable-5-2-low` | 78.40 | not recorded (Anthropic API) | 0 | n/a |
| `run-20261129-claude-fable-5-2-high` | 182.15 | not recorded (Anthropic API) | 0 | n/a |
| `run-20261129-openai--gpt-6.2-astra-low` | 83.87 | 83.87 | 23,200 | 1.000 |
| `run-20261129-openai--gpt-6.2-astra-high` | 134.53 | 134.53 | 23,200 | 1.000 |
| `run-20261129-google--gemini-4-argon-low` | 34.64 | 41.72 | 23,200 | 1.204 |
| `run-20261129-google--gemini-4-argon-high` | 321.45 | 599.11 | 23,200 | 1.864 |
| **all six runs** | **835.05** | **859.23** (four OpenRouter runs) | | |
| four OpenRouter runs | 574.50 | 859.23 | 92,800 | 1.496 |

google/gemini-4-argon: from 1 December 2026, 13:04 UTC, OpenRouter billed this model at twice the price table of the configuration; the runner cost stays on the table (D4). Its arm Low run ended at 18:32 UTC that day; its calls after 13:04 UTC were billed at twice the table (7.08 USD above the runner cost).

## Tokens per run

| run id | input tokens | output tokens | of which reasoning |
|---|---|---|---|
| `run-20261129-claude-fable-5-2-low` | 5,317,390 | 773,983 | 668,428 |
| `run-20261129-claude-fable-5-2-high` | 5,317,390 | 3,367,641 | 3,262,569 |
| `run-20261129-openai--gpt-6.2-astra-low` | 15,965,616 | 121,440 | 1,908 |
| `run-20261129-openai--gpt-6.2-astra-high` | 15,965,616 | 1,384,995 | 1,234,662 |
| `run-20261129-google--gemini-4-argon-low` | 16,670,704 | 129,642 | 0 |
| `run-20261129-google--gemini-4-argon-high` | 16,666,835 | 28,812,042 | 28,687,559 |

## Finish reasons

| run id | finish reasons (count) |
|---|---|
| `run-20261129-claude-fable-5-2-low` | `end_turn` 23,200 |
| `run-20261129-claude-fable-5-2-high` | `end_turn` 23,200 |
| `run-20261129-openai--gpt-6.2-astra-low` | `stop` 23,200 |
| `run-20261129-openai--gpt-6.2-astra-high` | `stop` 23,200 |
| `run-20261129-google--gemini-4-argon-low` | `stop` 23,199, `error` 1 |
| `run-20261129-google--gemini-4-argon-high` | `stop` 22,649, `length` 549, `error` 2 |

### Responses with finish reason `error` (PI decision of 7 December 2026, item 3)

Read from non-outcome fields only (finish_reason, valid, cell, index).

| run id | responses with finish reason `error` | valid | invalid | cell and item |
|---|---|---|---|---|
| `run-20261129-claude-fable-5-2-low` | 0 | 0 | 0 | none |
| `run-20261129-claude-fable-5-2-high` | 0 | 0 | 0 | none |
| `run-20261129-openai--gpt-6.2-astra-low` | 0 | 0 | 0 | none |
| `run-20261129-openai--gpt-6.2-astra-high` | 0 | 0 | 0 | none |
| `run-20261129-google--gemini-4-argon-low` | 1 | 1 | 0 | spanish s2b rep 2, item 247 (valid) |
| `run-20261129-google--gemini-4-argon-high` | 2 | 1 | 1 | hindi s2m rep 1, item 227 (valid); hindi s2xl rep 2, item 17 (invalid) |

## Copy of arm High to the registered location (D1)

On 9 December 2026 at 22:40:17 UTC the three arm High run folders were copied (not moved) from `study2_runs/S2B-2026-HIGH/S2B-2026/` to `study2_runs/S2B-2026/`. The sha256 of all 183 files was listed at the source before the copy, at the source after the copy and at the destination; the three lists are identical (each list has sha256 `b3850d4dbc5afebf294d154a71f37c005410a105b3799ff5cad8f02dc09ccae5`). The lists are `study2_runs/S2B-2026/logs/copy_arm_high_20261209_source_before.sha256`, `..._source_after.sha256` and `..._destination.sha256`. The source folders are left in place.

## Deviations

See `docs/STUDY2B_DEVIATIONS.md`: D1 arm High collected in a separate runs folder; D2 ceilings of both claude-fable-5-2 runs raised; D3 both claude-fable-5-2 runs paused on the provider's credit error and resumed; D4 ceiling of google/gemini-4-argon arm High raised in steps (169.14, then 350.00 on 4 December, then 400.00 on 8 December); D5 transport pauses of google/gemini-4-argon arm High and their resumes; D6 invalid-rate pauses of google/gemini-4-argon arm High (output-limit stops resumed under the standing rule; the pause of 7 December with one provider `error` response resumed on the PI's decision).
