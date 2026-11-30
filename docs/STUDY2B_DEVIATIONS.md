# Study 2b deviations record

Registration: https://osf.io/nxra9, DOI 10.17605/OSF.IO/NXRA9 (29 November 2026, 10:25 UTC). Each entry is dated, gives its reason, and is reported next to the results it could affect.

## D1. Arm High collected in a separate runs folder (29 November 2026, before any research call)

- **What the protocol states.** Protocol 1.3 Section 3.6: each run pauses at 90 percent of its ceiling, ceilings per model and per arm. Data in `study2_runs/S2B-2026/`.
- **What the frozen runner does.** At tag v1.1.0-s2b3, `run_study2.other_runs_cost` adds to a research run's own cost the recorded cost of every other run of the same model id in the same runs folder. The two arms of a model share the model id, so with both arms in `study2_runs/S2B-2026/` each arm would pause at 90 percent of its own ceiling counted on the spend of both arms together. Found on 29 November 2026 before the research run, in an offline check.
- **What is done** (PI decision B, 29 November 2026). Arm Low is collected in `study2_runs/S2B-2026/<run id>/`, as registered. Arm High is collected with the runner's existing `--runs-root` flag in `study2_runs/S2B-2026-HIGH/`, which the frozen runner turns into `study2_runs/S2B-2026-HIGH/S2B-2026/<run id>/`. Each runs folder then holds one run per model, and each run pauses at 90 percent of its own ceiling on its own cost. After the data collection of all six runs has ended, the three arm High run folders are copied, never moved, into `study2_runs/S2B-2026/`, so that the final data stands at the registered location. The sha256 of every file is listed before and after the copy and must be identical. The analysis then runs on `study2_runs/S2B-2026/` only.
- **What is unchanged.** Code (tag v1.1.0-s2b3; no file outside docs/ differs from it), prompts, requests, decoding, frozen output limits, the size of arm High (full), the six ceilings, the pause rules, the run ids and the analysis (study2b_analyse.py, study2b_reasoning_contrast.py, unchanged).
- **Offline rehearsal** (29 November 2026, frozen code, fake provider clients, fake key, made-up data rows, no network, no paid call):
  - (a) Each of the six runs counts 0.00 USD from other runs at start. The pause lines are 90 percent of each run's own ceiling: Fable 5.2 Low 61.43, High 113.89; Astra Low 178.18, High 209.05; Argon Low 40.80, High 152.23 USD.
  - (b) With 100 USD recorded for arm Low, arm High of the same model counts 0.00 USD from it, and the reverse, for all three models. A control with both arms in one folder counts 100.00 USD.
  - (c) The six runs completed: rep1 and rep2 each, every one of the 12 invocations exiting 0. This includes Argon arm Low (pause line 40.80 USD) with 100 USD recorded for Argon arm High. The three arm High run folders (183 files, 174 of them record files) were copied with identical sha256 at source and destination. study2b_analyse.py and study2b_reasoning_contrast.py ran unchanged on the assembled folder: six groups, each with its primary family; the reasoning contrast for all three models, arm High size full.
- **Operation.** One supervisor per run applies the pause rules settled by the PI. It runs replicate 1, then replicate 2. After 5 consecutive transport failures it waits 15 minutes and resumes once through the manifest-verified path; a second such pause leaves the run paused. A budget, invalid-rate or model-string pause leaves the run paused. The supervisor and the launcher that waits for the end of Study 2's data collection are not code of the study and are kept untracked next to the run logs: `study2_runs/S2B-2026/logs/ops/supervise_run.py` (sha256 `c865618b5d7235a5f503d9bb7082deae623a029b5314ecc5146c5d2e9f05c701`) and `study2_runs/S2B-2026/logs/ops/launch_after_study2.py` (sha256 `34d77c7fcda1c2badec4a1b3f38a9871101e71ce434cde3442275e0a5b6eac08`).
- **Effect on results.** None expected. The records, requests and analysis are those the registration describes. The only differences are the folder in which arm High is collected and the budget accounting that this layout makes per arm, as registered.

## D2. Ceilings raised for two runs (30 November 2026, during collection)

- **Decision.** The PI decided on cost alone, before any Study 2b outcome was computed or inspected. No accuracy, contrast, table or comparison with gold labels of Study 2b has been computed or seen by anyone; the figures used are calls, validity counts, tokens and cost.

| run | old ceiling (USD) | new ceiling (USD) | how applied |
|---|---|---|---|
| claude-fable-5-2, arm Low | 68.26 | 90.00 | The run paused on its budget line (90 percent of 68.26) at 18:26:01 UTC after 18,624 of 23,200 calls (replicate 2, 61.44 USD). It was resumed at 18:50:03 UTC through the manifest-verified path with `--budget-ceiling 90`. |
| claude-fable-5-2, arm High | 126.54 | 215.00 | It keeps running with 126.54. When it pauses on its budget line, it is resumed at once, one time only, with `--budget-ceiling 215`, and every later step uses 215. A second budget pause, or any other pause, stays paused and is reported. |

Unchanged: google/gemini-4-argon arm High (the PI decides once it has passed 6,000 calls) and the three other runs (openai/gpt-6.2-astra arms Low and High, google/gemini-4-argon arm Low).

- **Measured cost and tokens per call, research run against pilot.** Anthropic usage; input = uncached + cache read + cache write. The research figures are up to 30 November 2026, 18:50 UTC; the pilot figures are from tag v1.1.0-s2b2, synthetic scenarios.

| run | source | calls | cost per call (USD) | input tokens per call (uncached / cache read / cache write) | output tokens per call (of which reasoning) |
|---|---|---|---|---|---|
| claude-fable-5-2, arm Low | research | 18,624 | 0.003299 | 1,168.5 (224.5 / 941.7 / 2.3) | 32.3 (27.7) |
| claude-fable-5-2, arm Low | pilot | 140 | 0.002136 | 1,131.9 (221.5 / 910.4 / 0.0) | 4.5 (0.0) |
| claude-fable-5-2, arm High | research | 9,775 | 0.007460 | 1,155.8 (220.4 / 933.0 / 2.4) | 137.2 (132.6) |
| claude-fable-5-2, arm High | pilot | 140 | 0.003504 | 1,131.9 (221.5 / 864.9 / 45.5) | 27.6 (23.1) |

  Input per call is close to the pilot. The higher cost comes from output: on the CuLEmo rows Fable 5.2 bills reasoning tokens in arm Low as well (27.7 per call on average, 0.0 in the pilot), and about six times as many in arm High.
- **Unchanged.** Code (tag v1.1.0-s2b3), prompts, requests, decoding, frozen output limits, the size of arm High, the pause rules other than the one-time raise above, and the analysis.
- **Operations.** Both runs are supervised by `study2_runs/S2B-2026/logs/ops/supervise_run_v2.py` (sha256 `09dacce3dc020bed123013cb6c65ddf53f04674943e50ebcc052073d37e51d5e`, untracked like the other operations scripts). It applies the same transport rule as `supervise_run.py` and adds the one-time budget raise. For Fable 5.2 arm Low it was started at replicate 2 with ceiling 90. For Fable 5.2 arm High it waits until the original supervisor has stopped and acts only on a budget pause. `supervise_run.py` and `launch_after_study2.py` are unchanged.
- **Effect on results.** None on the records: the requests and the resume path are those of the frozen runner. The only change is how much may be spent before a run pauses.
