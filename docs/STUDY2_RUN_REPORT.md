# Run report: S2-2026

Written by tools/study2_run_report.py from the records under study2_runs/S2-2026/ (Mission Section 8). Counts and cost only; no accuracy figure is in this report. Cost is computed from the usage each provider returned and the prices in study2_config.py; for OpenRouter models the provider's own charge is listed next to it where it was returned.

Correction to PROGRESS.md: its header sentence "the ceiling covers the pilot and the research run together" is fixed text of the frozen runner. In the runs it describes, each model's ceiling counted that model's research spend only (pilot spend is separate, 2.31 USD in total); the text was left unchanged because the runner was frozen at v1.1.0-rc5.

## Models

| model | run | role | cells | calls | valid | invalid | of which ended on the output limit | transport failures | retries | missing | measured cost (USD) | ceiling registered / applied (USD) | state |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-sonnet-4-6 | `run-20261128-claude-sonnet-4-6` | confirmatory | 58 | 23,200 | 22,958 | 242 | 96 | 0 | 0 | 0 | 19.58 | 42 / 42 | finished |
| google/gemini-4-neon | `run-20261128-google--gemini-4-neon` | confirmatory | 58 | 23,200 | 23,145 | 55 | 0 | 0 | 9 | 0 | 165.55 | 170 / 170/200 | finished |
| anthropic/claude-opus-4.6 | `run-20261130-continuity` | continuity | 38 | 15,200 | 15,200 | 0 | 0 | 0 | 1 | 0 | 60.39 | 84 / 84 | finished |
| claude-sonnet-5-5 | `run-20261130-claude-sonnet-5-5` | generalisation | 58 | 23,200 | 22,940 | 260 | 260 | 0 | 0 | 0 | 14.04 | 25 / 25 | finished |

Research spend: 259.57 USD. With the pilot (2.31 USD): 261.88 USD, against the total ceiling of 400 USD (registered per-model ceilings sum to 321 USD; applied, with the Neon raise, 351 USD).

- claude-sonnet-4-6: measured cost 19.5841 USD (runner manifest 19.5841); 2 invocations, first started 2026-11-28 16:37:16 UTC, last ended 2026-11-28 22:45:21 UTC.
- google/gemini-4-neon: measured cost 165.5550 USD (runner manifest 165.5550); provider-reported charge 165.55 USD; 3 invocations, first started 2026-11-28 16:37:16 UTC, last ended 2026-11-30 04:17:58 UTC.
- anthropic/claude-opus-4.6: measured cost 60.3877 USD (runner manifest 60.3877); provider-reported charge 60.39 USD; 1 invocation, first started 2026-11-30 04:17:59 UTC, last ended 2026-11-30 09:33:47 UTC.
- claude-sonnet-5-5: measured cost 14.0399 USD (runner manifest 14.0399); 4 invocations, first started 2026-11-30 04:17:59 UTC, last ended 2026-11-30 13:06:06 UTC.

## Record checks

- claude-sonnet-4-6: every record has dry_run and synthetic false, the built prompt's hash from prompts/study2/PROMPT_MANIFEST.json, the frozen decoding of study2_config.py, and every cell has 400 distinct items.
- google/gemini-4-neon: every record has dry_run and synthetic false, the built prompt's hash from prompts/study2/PROMPT_MANIFEST.json, the frozen decoding of study2_config.py, and every cell has 400 distinct items.
- anthropic/claude-opus-4.6: every record has dry_run and synthetic false, the built prompt's hash from prompts/study2/PROMPT_MANIFEST.json, the frozen decoding of study2_config.py, and every cell has 400 distinct items.
- claude-sonnet-5-5: every record has dry_run and synthetic false, the built prompt's hash from prompts/study2/PROMPT_MANIFEST.json, the frozen decoding of study2_config.py, and every cell has 400 distinct items.

## Provider model strings observed

- claude-sonnet-4-6: `claude-sonnet-4-6` (23,200)
- google/gemini-4-neon: `google/gemini-4-neon` (23,200)
- anthropic/claude-opus-4.6: `anthropic/claude-opus-4.6` (15,200)
- claude-sonnet-5-5: `claude-sonnet-5-5` (23,200)

## Code revisions in the records

The freeze check let a run start only when tag v1.1.0-rc5 was an ancestor of HEAD and no code, prompt, data or requirements file differed from the tag; later commits changed documentation only.

- claude-sonnet-4-6: `dec320326807` (15,200), `1c3a588699d7` (8,000)
- google/gemini-4-neon: `dec320326807` (15,200), `3db247ab854d` (8,000)
- anthropic/claude-opus-4.6: `b438772d6349` (15,200)
- claude-sonnet-5-5: `b438772d6349` (9,949), `c4397b1f3f07` (13,251)

## Retries

- google/gemini-4-neon, amharic s2b replicate 1, item 159: 1 retry, then a reply was received.
- google/gemini-4-neon, amharic s2xl replicate 1, item 157: 1 retry, then a reply was received.
- google/gemini-4-neon, arabic s2a replicate 1, item 297: 1 retry, then a reply was received.
- google/gemini-4-neon, arabic s2l replicate 2, item 350: 1 retry, then a reply was received.
- google/gemini-4-neon, hindi s2b replicate 2, item 395: 1 retry, then a reply was received.
- google/gemini-4-neon, hindi s2xl replicate 2, item 64: 2 retries, then a reply was received.
- google/gemini-4-neon, spanish s2b replicate 1, item 280: 1 retry, then a reply was received.
- google/gemini-4-neon, spanish s2x replicate 1, item 6: 1 retry, then a reply was received.
- anthropic/claude-opus-4.6, spanish s2b replicate 1, item 187: 1 retry, then a reply was received.

## Pauses and resumes

| time | model | event | reason | detail |
|---|---|---|---|---|
| 2026-11-28 20:42:12 UTC | claude-sonnet-4-6 | replicate start |  | replicate 2 started in the same run (the runner records a new invocation of an existing run as a resume), budget ceiling 42 USD |
| 2026-11-29 15:16:11 UTC | google/gemini-4-neon | replicate start |  | replicate 2 started in the same run (the runner records a new invocation of an existing run as a resume), budget ceiling 170 USD |
| 2026-11-30 01:29:22 UTC | google/gemini-4-neon | pause | budget | Running cost 153.00 USD reached 90 percent of the ceiling 170.00 USD. Paused. Resume only after the PI raises the ceiling (same command with the new --budget-ceiling). |
| 2026-11-30 01:30:08 UTC | google/gemini-4-neon | resume |  | same command after the pause, budget ceiling 200 USD, replicate 2 |
| 2026-11-30 05:26:37 UTC | claude-sonnet-5-5 | pause | invalid_rate | 13 of the first 50 responses in arabic s2m are invalid (above 10 percent). Paused. Check the parser and the decoding settings before resuming with the same command. |
| 2026-11-30 07:35:44 UTC | claude-sonnet-5-5 | resume |  | same command after the pause, budget ceiling 25 USD, replicate 1 |
| 2026-11-30 09:14:30 UTC | claude-sonnet-5-5 | pause | invalid_rate | 13 of the first 50 responses in hindi s2m are invalid (above 10 percent). Paused. Check the parser and the decoding settings before resuming with the same command. |
| 2026-11-30 09:14:45 UTC | claude-sonnet-5-5 | resume |  | same command after the pause, budget ceiling 25 USD, replicate 1 |
| 2026-11-30 10:52:45 UTC | claude-sonnet-5-5 | replicate start |  | replicate 2 started in the same run (the runner records a new invocation of an existing run as a resume), budget ceiling 25 USD |

Deviations that apply to this run (docs/DEVIATIONS.md): the google/gemini-4-neon ceiling raised from 170 to 200 USD after its budget pause (PI, 29 November 2026); the claude-sonnet-5-5 invalid-rate pauses resumed under the PI decision of 30 November 2026 (every invalid reply among the first 50 of the cell had ended on the output limit), listed there per cell. No prompt, decoding or code was changed during the run.

## Study 1 archive

study2_guard verify: every hash matches study1_manifest.json (91 files).

## Cell table

| model | context | condition | replicate | items | valid | invalid | invalid on output limit | length stops | transport failures | retries | missing | cost (USD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-sonnet-4-6 | english | s2a | 1 | 400 | 395 | 5 | 0 | 0 | 0 | 0 | 0 | 0.1977 |
| claude-sonnet-4-6 | english | s2b | 1 | 400 | 393 | 7 | 3 | 3 | 0 | 0 | 0 | 0.2376 |
| claude-sonnet-4-6 | english | s2x | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 0.2887 |
| claude-sonnet-4-6 | german | s2a | 1 | 400 | 394 | 6 | 0 | 0 | 0 | 0 | 0 | 0.1979 |
| claude-sonnet-4-6 | german | s2b | 1 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.2323 |
| claude-sonnet-4-6 | german | s2x | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 1.3179 |
| claude-sonnet-4-6 | german | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3780 |
| claude-sonnet-4-6 | german | s2xl | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.2837 |
| claude-sonnet-4-6 | german | s2m | 1 | 400 | 397 | 3 | 2 | 2 | 0 | 0 | 0 | 0.2850 |
| claude-sonnet-4-6 | german | s2h | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 0.2828 |
| claude-sonnet-4-6 | arabic | s2a | 1 | 400 | 395 | 5 | 0 | 0 | 0 | 0 | 0 | 0.1977 |
| claude-sonnet-4-6 | arabic | s2b | 1 | 400 | 393 | 7 | 1 | 1 | 0 | 0 | 0 | 0.2438 |
| claude-sonnet-4-6 | arabic | s2x | 1 | 400 | 394 | 6 | 4 | 4 | 0 | 0 | 0 | 0.2865 |
| claude-sonnet-4-6 | arabic | s2l | 1 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.3641 |
| claude-sonnet-4-6 | arabic | s2xl | 1 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.2952 |
| claude-sonnet-4-6 | arabic | s2m | 1 | 400 | 396 | 4 | 2 | 2 | 0 | 0 | 0 | 0.2859 |
| claude-sonnet-4-6 | arabic | s2h | 1 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.2947 |
| claude-sonnet-4-6 | amharic | s2a | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 0.1975 |
| claude-sonnet-4-6 | amharic | s2b | 1 | 400 | 396 | 4 | 1 | 1 | 0 | 0 | 0 | 0.2325 |
| claude-sonnet-4-6 | amharic | s2x | 1 | 400 | 395 | 5 | 1 | 1 | 0 | 0 | 0 | 0.2850 |
| claude-sonnet-4-6 | amharic | s2l | 1 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.3964 |
| claude-sonnet-4-6 | amharic | s2xl | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 0.2983 |
| claude-sonnet-4-6 | amharic | s2m | 1 | 400 | 388 | 12 | 6 | 6 | 0 | 0 | 0 | 0.3001 |
| claude-sonnet-4-6 | amharic | s2h | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 0.2976 |
| claude-sonnet-4-6 | hindi | s2a | 1 | 400 | 396 | 4 | 0 | 0 | 0 | 0 | 0 | 0.1977 |
| claude-sonnet-4-6 | hindi | s2b | 1 | 400 | 394 | 6 | 0 | 0 | 0 | 0 | 0 | 0.2327 |
| claude-sonnet-4-6 | hindi | s2x | 1 | 400 | 391 | 9 | 5 | 5 | 0 | 0 | 0 | 0.2998 |
| claude-sonnet-4-6 | hindi | s2l | 1 | 400 | 392 | 8 | 3 | 3 | 0 | 0 | 0 | 0.3327 |
| claude-sonnet-4-6 | hindi | s2xl | 1 | 400 | 391 | 9 | 5 | 5 | 0 | 0 | 0 | 0.3071 |
| claude-sonnet-4-6 | hindi | s2m | 1 | 400 | 396 | 4 | 4 | 4 | 0 | 0 | 0 | 0.2968 |
| claude-sonnet-4-6 | hindi | s2h | 1 | 400 | 393 | 7 | 4 | 4 | 0 | 0 | 0 | 0.3061 |
| claude-sonnet-4-6 | spanish | s2a | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 0.1975 |
| claude-sonnet-4-6 | spanish | s2b | 1 | 400 | 394 | 6 | 2 | 2 | 0 | 0 | 0 | 0.2330 |
| claude-sonnet-4-6 | spanish | s2x | 1 | 400 | 397 | 3 | 1 | 1 | 0 | 0 | 0 | 0.2966 |
| claude-sonnet-4-6 | spanish | s2l | 1 | 400 | 396 | 4 | 2 | 2 | 0 | 0 | 0 | 0.3309 |
| claude-sonnet-4-6 | spanish | s2xl | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.3035 |
| claude-sonnet-4-6 | spanish | s2m | 1 | 400 | 395 | 5 | 3 | 3 | 0 | 0 | 0 | 1.3185 |
| claude-sonnet-4-6 | spanish | s2h | 1 | 400 | 395 | 5 | 3 | 3 | 0 | 0 | 0 | 0.3038 |
| claude-sonnet-4-6 | german | s2b | 2 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 0.2323 |
| claude-sonnet-4-6 | german | s2x | 2 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 1.3179 |
| claude-sonnet-4-6 | german | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3780 |
| claude-sonnet-4-6 | german | s2xl | 2 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.2838 |
| claude-sonnet-4-6 | arabic | s2b | 2 | 400 | 394 | 6 | 2 | 2 | 0 | 0 | 0 | 0.2436 |
| claude-sonnet-4-6 | arabic | s2x | 2 | 400 | 393 | 7 | 5 | 5 | 0 | 0 | 0 | 0.2867 |
| claude-sonnet-4-6 | arabic | s2l | 2 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.3641 |
| claude-sonnet-4-6 | arabic | s2xl | 2 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.2953 |
| claude-sonnet-4-6 | amharic | s2b | 2 | 400 | 396 | 4 | 1 | 1 | 0 | 0 | 0 | 0.2325 |
| claude-sonnet-4-6 | amharic | s2x | 2 | 400 | 393 | 7 | 2 | 2 | 0 | 0 | 0 | 0.2853 |
| claude-sonnet-4-6 | amharic | s2l | 2 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.3964 |
| claude-sonnet-4-6 | amharic | s2xl | 2 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 0.2983 |
| claude-sonnet-4-6 | hindi | s2b | 2 | 400 | 394 | 6 | 1 | 1 | 0 | 0 | 0 | 0.2327 |
| claude-sonnet-4-6 | hindi | s2x | 2 | 400 | 391 | 9 | 4 | 4 | 0 | 0 | 0 | 0.2998 |
| claude-sonnet-4-6 | hindi | s2l | 2 | 400 | 392 | 8 | 3 | 3 | 0 | 0 | 0 | 0.3327 |
| claude-sonnet-4-6 | hindi | s2xl | 2 | 400 | 391 | 9 | 5 | 5 | 0 | 0 | 0 | 0.3071 |
| claude-sonnet-4-6 | spanish | s2b | 2 | 400 | 393 | 7 | 2 | 2 | 0 | 0 | 0 | 0.2331 |
| claude-sonnet-4-6 | spanish | s2x | 2 | 400 | 398 | 2 | 1 | 1 | 0 | 0 | 0 | 0.2964 |
| claude-sonnet-4-6 | spanish | s2l | 2 | 400 | 395 | 5 | 2 | 2 | 0 | 0 | 0 | 0.3311 |
| claude-sonnet-4-6 | spanish | s2xl | 2 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.3035 |
| google/gemini-4-neon | english | s2a | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 1.5281 |
| google/gemini-4-neon | english | s2b | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 1.8889 |
| google/gemini-4-neon | english | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.2051 |
| google/gemini-4-neon | german | s2a | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 1.5040 |
| google/gemini-4-neon | german | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 1.9388 |
| google/gemini-4-neon | german | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.2261 |
| google/gemini-4-neon | german | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.0802 |
| google/gemini-4-neon | german | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.2894 |
| google/gemini-4-neon | german | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.7498 |
| google/gemini-4-neon | german | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.2274 |
| google/gemini-4-neon | arabic | s2a | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 1 | 0 | 1.4982 |
| google/gemini-4-neon | arabic | s2b | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 2.1558 |
| google/gemini-4-neon | arabic | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.4987 |
| google/gemini-4-neon | arabic | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4291 |
| google/gemini-4-neon | arabic | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.6989 |
| google/gemini-4-neon | arabic | s2m | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 3.6519 |
| google/gemini-4-neon | arabic | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.6768 |
| google/gemini-4-neon | amharic | s2a | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 1.5278 |
| google/gemini-4-neon | amharic | s2b | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 1 | 0 | 2.1262 |
| google/gemini-4-neon | amharic | s2x | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 3.5708 |
| google/gemini-4-neon | amharic | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.3043 |
| google/gemini-4-neon | amharic | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 1 | 0 | 3.6511 |
| google/gemini-4-neon | amharic | s2m | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.7358 |
| google/gemini-4-neon | amharic | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.6799 |
| google/gemini-4-neon | hindi | s2a | 1 | 400 | 396 | 4 | 0 | 0 | 0 | 0 | 0 | 1.5628 |
| google/gemini-4-neon | hindi | s2b | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 1.9739 |
| google/gemini-4-neon | hindi | s2x | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 3.6371 |
| google/gemini-4-neon | hindi | s2l | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 2.3678 |
| google/gemini-4-neon | hindi | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.9033 |
| google/gemini-4-neon | hindi | s2m | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.7591 |
| google/gemini-4-neon | hindi | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.7886 |
| google/gemini-4-neon | spanish | s2a | 1 | 400 | 397 | 3 | 0 | 0 | 0 | 0 | 0 | 1.5371 |
| google/gemini-4-neon | spanish | s2b | 1 | 400 | 398 | 2 | 0 | 0 | 0 | 1 | 0 | 2.0543 |
| google/gemini-4-neon | spanish | s2x | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 1 | 0 | 3.5638 |
| google/gemini-4-neon | spanish | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.2595 |
| google/gemini-4-neon | spanish | s2xl | 1 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.6562 |
| google/gemini-4-neon | spanish | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.5033 |
| google/gemini-4-neon | spanish | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.7155 |
| google/gemini-4-neon | german | s2b | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 1.9741 |
| google/gemini-4-neon | german | s2x | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.1940 |
| google/gemini-4-neon | german | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.0831 |
| google/gemini-4-neon | german | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.2445 |
| google/gemini-4-neon | arabic | s2b | 2 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 2.0785 |
| google/gemini-4-neon | arabic | s2x | 2 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.4743 |
| google/gemini-4-neon | arabic | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 1 | 0 | 2.4367 |
| google/gemini-4-neon | arabic | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.6955 |
| google/gemini-4-neon | amharic | s2b | 2 | 400 | 398 | 2 | 0 | 0 | 0 | 0 | 0 | 2.0881 |
| google/gemini-4-neon | amharic | s2x | 2 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.5645 |
| google/gemini-4-neon | amharic | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.3623 |
| google/gemini-4-neon | amharic | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 3.7066 |
| google/gemini-4-neon | hindi | s2b | 2 | 400 | 397 | 3 | 0 | 0 | 0 | 1 | 0 | 1.9384 |
| google/gemini-4-neon | hindi | s2x | 2 | 400 | 396 | 4 | 0 | 0 | 0 | 0 | 0 | 3.6818 |
| google/gemini-4-neon | hindi | s2l | 2 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 2.3670 |
| google/gemini-4-neon | hindi | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 2 | 0 | 3.8206 |
| google/gemini-4-neon | spanish | s2b | 2 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 2.0495 |
| google/gemini-4-neon | spanish | s2x | 2 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.6518 |
| google/gemini-4-neon | spanish | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.3232 |
| google/gemini-4-neon | spanish | s2xl | 2 | 400 | 399 | 1 | 0 | 0 | 0 | 0 | 0 | 3.6953 |
| anthropic/claude-opus-4.6 | english | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3292 |
| anthropic/claude-opus-4.6 | english | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3948 |
| anthropic/claude-opus-4.6 | english | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4747 |
| anthropic/claude-opus-4.6 | german | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3293 |
| anthropic/claude-opus-4.6 | german | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3867 |
| anthropic/claude-opus-4.6 | german | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.1964 |
| anthropic/claude-opus-4.6 | german | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6305 |
| anthropic/claude-opus-4.6 | german | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.3943 |
| anthropic/claude-opus-4.6 | german | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4049 |
| anthropic/claude-opus-4.6 | german | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.3824 |
| anthropic/claude-opus-4.6 | arabic | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3293 |
| anthropic/claude-opus-4.6 | arabic | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.4050 |
| anthropic/claude-opus-4.6 | arabic | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4231 |
| anthropic/claude-opus-4.6 | arabic | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6067 |
| anthropic/claude-opus-4.6 | arabic | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.5788 |
| anthropic/claude-opus-4.6 | arabic | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4229 |
| anthropic/claude-opus-4.6 | arabic | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.5668 |
| anthropic/claude-opus-4.6 | amharic | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3292 |
| anthropic/claude-opus-4.6 | amharic | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3871 |
| anthropic/claude-opus-4.6 | amharic | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.4047 |
| anthropic/claude-opus-4.6 | amharic | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.6604 |
| anthropic/claude-opus-4.6 | amharic | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.6324 |
| anthropic/claude-opus-4.6 | amharic | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.6311 |
| anthropic/claude-opus-4.6 | amharic | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.6204 |
| anthropic/claude-opus-4.6 | hindi | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3293 |
| anthropic/claude-opus-4.6 | hindi | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3872 |
| anthropic/claude-opus-4.6 | hindi | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.6310 |
| anthropic/claude-opus-4.6 | hindi | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.5531 |
| anthropic/claude-opus-4.6 | hindi | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.7513 |
| anthropic/claude-opus-4.6 | hindi | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.5950 |
| anthropic/claude-opus-4.6 | hindi | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.7390 |
| anthropic/claude-opus-4.6 | spanish | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3293 |
| anthropic/claude-opus-4.6 | spanish | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 1 | 0 | 0.3872 |
| anthropic/claude-opus-4.6 | spanish | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.5952 |
| anthropic/claude-opus-4.6 | spanish | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.5507 |
| anthropic/claude-opus-4.6 | spanish | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.7127 |
| anthropic/claude-opus-4.6 | spanish | s2m | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.1969 |
| anthropic/claude-opus-4.6 | spanish | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 2.7089 |
| claude-sonnet-5-5 | english | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1859 |
| claude-sonnet-5-5 | english | s2b | 1 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.2244 |
| claude-sonnet-5-5 | english | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2133 |
| claude-sonnet-5-5 | german | s2a | 1 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.1862 |
| claude-sonnet-5-5 | german | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2202 |
| claude-sonnet-5-5 | german | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2050 |
| claude-sonnet-5-5 | german | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3859 |
| claude-sonnet-5-5 | german | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2123 |
| claude-sonnet-5-5 | german | s2m | 1 | 400 | 373 | 27 | 27 | 27 | 0 | 0 | 0 | 0.2132 |
| claude-sonnet-5-5 | german | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2120 |
| claude-sonnet-5-5 | arabic | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1859 |
| claude-sonnet-5-5 | arabic | s2b | 1 | 400 | 396 | 4 | 4 | 4 | 0 | 0 | 0 | 0.2357 |
| claude-sonnet-5-5 | arabic | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2145 |
| claude-sonnet-5-5 | arabic | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3768 |
| claude-sonnet-5-5 | arabic | s2xl | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.2212 |
| claude-sonnet-5-5 | arabic | s2m | 1 | 400 | 320 | 80 | 80 | 80 | 0 | 0 | 0 | 0.2292 |
| claude-sonnet-5-5 | arabic | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2206 |
| claude-sonnet-5-5 | amharic | s2a | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.1860 |
| claude-sonnet-5-5 | amharic | s2b | 1 | 400 | 396 | 4 | 4 | 4 | 0 | 0 | 0 | 0.2272 |
| claude-sonnet-5-5 | amharic | s2x | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.2154 |
| claude-sonnet-5-5 | amharic | s2l | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.4154 |
| claude-sonnet-5-5 | amharic | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2231 |
| claude-sonnet-5-5 | amharic | s2m | 1 | 400 | 396 | 4 | 4 | 4 | 0 | 0 | 0 | 0.2198 |
| claude-sonnet-5-5 | amharic | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2225 |
| claude-sonnet-5-5 | hindi | s2a | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.1860 |
| claude-sonnet-5-5 | hindi | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2200 |
| claude-sonnet-5-5 | hindi | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2188 |
| claude-sonnet-5-5 | hindi | s2l | 1 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.3354 |
| claude-sonnet-5-5 | hindi | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2228 |
| claude-sonnet-5-5 | hindi | s2m | 1 | 400 | 313 | 87 | 87 | 87 | 0 | 0 | 0 | 0.2278 |
| claude-sonnet-5-5 | hindi | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2224 |
| claude-sonnet-5-5 | spanish | s2a | 1 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.1861 |
| claude-sonnet-5-5 | spanish | s2b | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2232 |
| claude-sonnet-5-5 | spanish | s2x | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2179 |
| claude-sonnet-5-5 | spanish | s2l | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3356 |
| claude-sonnet-5-5 | spanish | s2xl | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2218 |
| claude-sonnet-5-5 | spanish | s2m | 1 | 400 | 371 | 29 | 29 | 29 | 0 | 0 | 0 | 0.2083 |
| claude-sonnet-5-5 | spanish | s2h | 1 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2218 |
| claude-sonnet-5-5 | german | s2b | 2 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.2204 |
| claude-sonnet-5-5 | german | s2x | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2049 |
| claude-sonnet-5-5 | german | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3859 |
| claude-sonnet-5-5 | german | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2123 |
| claude-sonnet-5-5 | arabic | s2b | 2 | 400 | 397 | 3 | 3 | 3 | 0 | 0 | 0 | 0.2358 |
| claude-sonnet-5-5 | arabic | s2x | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2105 |
| claude-sonnet-5-5 | arabic | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3768 |
| claude-sonnet-5-5 | arabic | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2169 |
| claude-sonnet-5-5 | amharic | s2b | 2 | 400 | 397 | 3 | 3 | 3 | 0 | 0 | 0 | 0.2271 |
| claude-sonnet-5-5 | amharic | s2x | 2 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.2155 |
| claude-sonnet-5-5 | amharic | s2l | 2 | 400 | 398 | 2 | 2 | 2 | 0 | 0 | 0 | 0.4156 |
| claude-sonnet-5-5 | amharic | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2232 |
| claude-sonnet-5-5 | hindi | s2b | 2 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.2201 |
| claude-sonnet-5-5 | hindi | s2x | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2187 |
| claude-sonnet-5-5 | hindi | s2l | 2 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.3353 |
| claude-sonnet-5-5 | hindi | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2228 |
| claude-sonnet-5-5 | spanish | s2b | 2 | 400 | 399 | 1 | 1 | 1 | 0 | 0 | 0 | 0.2234 |
| claude-sonnet-5-5 | spanish | s2x | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2179 |
| claude-sonnet-5-5 | spanish | s2l | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.3356 |
| claude-sonnet-5-5 | spanish | s2xl | 2 | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 | 0.2217 |
