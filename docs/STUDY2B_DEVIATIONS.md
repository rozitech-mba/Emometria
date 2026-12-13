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

## D3. Both claude-fable-5-2 runs paused on the provider's credit error and resumed (1 December 2026)

- **What happened.** From 30 November 2026, 20:00:55 UTC, every request of the Study 2b Anthropic key returned HTTP 400 with this error text: `{'type': 'error', 'error': {'type': 'invalid_request_error', 'message': 'Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits.'}}`. The four OpenRouter runs were not affected.

| run | first failure (UTC) | paused (consecutive transport failures) | automatic resume (rule of the PI) | paused again, left paused | failed calls | attempts with the error text | records written for failed calls |
|---|---|---|---|---|---|---|---|
| claude-fable-5-2, arm Low (replicate 2) | 30 Nov 20:00:56 | 30 Nov 20:01:59 | 30 Nov 20:16:59 | 30 Nov 20:18:22 | 10 | 30 | 10 transport-failure records (no reply, no prediction) |
| claude-fable-5-2, arm High (replicate 1) | 30 Nov 20:00:55 | 30 Nov 20:01:59 | 30 Nov 20:16:59 | 30 Nov 20:18:23 | 10 | 30 | 10 transport-failure records (no reply, no prediction) |

  At the second pause, arm Low had 22,608 records (76.62 of 90.00 USD) and arm High 11,832 records (88.67 of 126.54 USD). The rejected calls are not billed. The one-time 215 USD raise of D2 was armed for a budget pause only; its waiting supervisor saw a transport pause and ended at 20:19:03 UTC without acting.
- **Checks.** At 1 December 09:05:37 UTC, after the PI raised the monthly spend limit, a minimal request (claude-fable-5-2, user message "ping", output limit 16, not written into any study folder) returned the same HTTP 400. At 09:10:59 UTC a free `GET /v1/models` returned HTTP 200 with organisation id `0026003f-e3e6-4f65-a824-ac63bee91a03`, and the same check request again returned the same HTTP 400. After the PI added 150 USD of credit, the check request at 09:16:23 UTC returned HTTP 200.
- **Resume** (PI instruction, 1 December 2026), through the manifest-verified path of the frozen runner:

| run | resumed (UTC) | ceiling | rules after the resume |
|---|---|---|---|
| claude-fable-5-2, arm Low | 1 Dec 09:16:53 (replicate 2) | 90.00 USD (D2) | any pause stays paused and is reported (the run's one transport retry is already used) |
| claude-fable-5-2, arm High | 1 Dec 09:16:57 (replicate 1, then replicate 2) | 215.00 USD, directly (D2) | the one-time raise of D2 is used by this resume; a budget pause at 90 percent of 215 (193.50 USD), or any other pause, stays paused and is reported |

  No other supervisor acts on either run.
- **Records.** No record was edited or deleted. Each failed call left one record marked `transport_failure` (error class `http_400`) at its item. The runner's registered end-of-cell pass retries these items with the same settings and replaces the record in place. Before the resume, every closed cell of both runs held 400 records with distinct item numbers 0 to 399, and all 20 transport-failure records were in cells that were still open.
- **Unchanged.** No outcome of Study 2b had been computed or inspected by anyone. Code (tag v1.1.0-s2b3), prompts, requests, decoding, frozen output limits and analysis are unchanged; the ceilings are those of D2.

## D4. Ceiling of google/gemini-4-argon arm High raised (2 December 2026, during collection)

- **Decision.** The PI decided on cost alone, before any Study 2b outcome was computed or inspected. No accuracy, contrast, table or comparison with gold labels of Study 2b has been computed or seen by anyone; the figures used are calls, validity counts, tokens and cost.

| run | old ceiling (USD) | new ceiling (USD) | how applied |
|---|---|---|---|
| google/gemini-4-argon, arm High | 169.14 | 350.00 | It keeps running with 169.14. When it pauses on its budget line (152.23), it is resumed at once, one time only, through the manifest-verified path with `--budget-ceiling 350`, and every later step uses 350. A second budget pause, or any other pause, stays paused and is reported. Armed 2 December 2026, 07:27:01 UTC. |

- **Measured cost and tokens per call, research run against pilot.** OpenRouter usage, no cached tokens. The research figures are the 6,800 calls of replicate 1 recorded up to 2 December 2026, 07:07:37 UTC; the pilot figures are run `run-20261128-s2b2-google--gemini-4-argon-high-L8192` (tag v1.1.0-s2b2, synthetic scenarios, 140 calls). "Runner" is the cost the frozen runner counts against the ceiling (`run_study2.record_cost`, tokens times the prices in study2_config, 2.00 / 10.00 USD per million input / output tokens); "billed" is the cost OpenRouter returns with each call (`usage.provider_cost_usd` in the records).

| source | calls | cost per call, runner (USD) | cost per call, billed (USD) | input tokens per call | output tokens per call (of which reasoning) | calls ended on the output limit |
|---|---|---|---|---|---|---|
| research | 6,800 | 0.011826 | 0.017211 | 683.8 | 1,045.8 (1,040.3) | 119 |
| pilot | 140 | 0.004704 | 0.004704 | 704.2 | 329.6 (324.3) | 0 |

  Input per call is close to the pilot. The higher cost comes from output: on the CuLEmo rows Gemini 4 Argon bills about three times as many reasoning tokens per call as on the pilot's synthetic scenarios.
- **Projection given to the PI and its method.** At 6,100 calls (2 December 2026, 02:23 UTC) the projected total was about 286 USD in runner units: each remaining cell is projected from what the same cell cost in arm Low of the same model (`run-20261129-google--gemini-4-argon-low`, complete), multiplied by the ratio of arm High to arm Low cost on the items both arms have done (8.25 then, 8.31 at 6,800 calls). A flat projection from the mean cost per call gave 270 USD. Pace 158 calls per hour (last 24 hours).
- **Price change found while this entry was written.** From 1 December 2026, about 13:00 UTC, OpenRouter bills every google/gemini-4-argon call at exactly twice the runner's prices (every call before that hour has billed cost equal to runner cost; every call after it twice the runner cost). OpenRouter's public model listing of 2 December 2026 gives 4.00 / 20.00 USD per million input / output tokens. The pilot and openai/gpt-6.2-astra are unaffected (billed equals runner cost in all 46,400 Astra calls). Consequences, at 6,800 calls:
  - arm High: runner cost 80.42 USD, billed 117.03 USD. Projected total 287.8 USD in runner units, about 532 USD billed.
  - arm Low (complete): runner cost 34.64 USD, billed 41.72 USD.
  - The frozen runner counts against the ceiling in runner units, so the budget line of 152.23 is reached at about 261 USD billed, and the line under the new ceiling (315.00 in runner units) lies above the projected total of 287.8, so no second budget pause is expected.
  This was reported to the PI on 2 December 2026 together with this entry; the one-time raise stays armed as decided unless the PI decides otherwise.
- **Unchanged.** Code (tag v1.1.0-s2b3), prompts, requests, decoding, frozen output limits, the size of arm High, the pause rules other than the one-time raise above, and the analysis. The price table in study2_config is not changed (a code change).
- **Operations.** The raise is applied by `study2_runs/S2B-2026/logs/ops/supervise_run_v2.py` (sha256 `09dacce3dc020bed123013cb6c65ddf53f04674943e50ebcc052073d37e51d5e`, untracked, the script used for claude-fable-5-2 arm High in D2), started with `--wait-terminal --raise-once 350` and the step commands of `launch_after_study2.py` (sha256 `34d77c7fcda1c2badec4a1b3f38a9871101e71ce434cde3442275e0a5b6eac08`). It waits until the original supervisor (`supervise_run.py`, sha256 `c865618b5d7235a5f503d9bb7082deae623a029b5314ecc5146c5d2e9f05c701`) has written a terminal event and no process of the run is active, and acts only on a budget pause; until then only the original supervisor acts on the run.
- **Effect on results.** None on the records: the requests and the resume path are those of the frozen runner. The only change is how much may be spent before the run pauses.

- **Confirmation by the PI (decision A, 2 December 2026, about 11:45 UTC).** Taken on cost alone, before any Study 2b outcome was computed or inspected. google/gemini-4-argon arm High runs to completion as registered, both replicates; the ceiling of 350.00 USD in the runner's units stands, confirmed knowing that the billed total is projected at about 532 USD since the provider's price change of 1 December. Figures at the confirmation (records up to 2 December 2026, 11:44:44 UTC):

| run | calls | cost counted by the runner (USD) | cost billed by OpenRouter (USD) | projected total, runner (USD) | projected total, billed (USD) |
|---|---|---|---|---|---|
| google/gemini-4-argon, arm High | 7,150 of 23,200 | 85.91 | 128.02 | about 288 | about 532 (about 404 still to be billed) |
| google/gemini-4-argon, arm Low (complete) | 23,200 | 34.64 | 41.72 | 34.64 | 41.72 |

  Funding: the PI added 250 USD of credit to the OpenRouter account and raised the credit limit of the study's key to 1,200 USD. Read at 11:49 UTC with `GET /api/v1/key` and `GET /api/v1/credits` (free, key not printed): key limit 1,200.00, used 621.54, remaining 578.46; account credits 3,910.00, used 3,377.24, balance 532.76. The smaller of the two (532.76) covers the projected 408 USD with a margin of 31 percent (at least 15 percent required: 469.20).
  From this decision on, every cost table of the run report and of Checkpoint B2 gives both figures per run: the cost counted by the runner and the cost billed by the provider.

- **Amendment: ceiling raised once more, 350.00 to 400.00 (PI decision of 3 December 2026, about 07:45 UTC).** Taken on cost alone, before any Study 2b outcome was computed or inspected. The ceiling of google/gemini-4-argon arm High is raised from 350.00 to 400.00 USD in the runner's units (pause line 360.00). Reason given by the PI: the cost per context has risen with each context (German 29.71, Arabic 39.36, Amharic 44.08 USD in runner units), and the cumulative projection of 305 leaves 10 USD under the 315 pause line of 350.
  Cost trend at the decision: the completed cells of this run in the order they ran (records up to 3 December 2026, 07:35:27 UTC). The runner runs all conditions of a context together, so the cells of a context close at the same time; within a context the rows follow the order of conditions. Runner cost is in the runner's prices; billed cost is OpenRouter's (equal to runner cost until 1 December 13:04 UTC, twice it after); the ratio is the runner cost of the cell over the runner cost of the same cell in arm Low.

| # | cell (context, condition, replicate) | closed (UTC) | calls | runner cost (USD) | billed cost (USD) | ratio to arm Low |
|---|---|---|---|---|---|---|
| 1 | english, s2a, rep 1 | 30 Nov 20:06 | 400 | 2.1804 | 2.1804 | 13.25 |
| 2 | english, s2b, rep 1 | 30 Nov 20:06 | 400 | 3.4840 | 3.4840 | 18.61 |
| 3 | english, s2x, rep 1 | 30 Nov 20:06 | 400 | 5.6810 | 5.6810 | 6.19 |
| 4 | german, s2a, rep 1 | 1 Dec 11:36 | 400 | 2.2246 | 2.2246 | 13.40 |
| 5 | german, s2b, rep 1 | 1 Dec 11:36 | 400 | 3.4987 | 3.4987 | 19.42 |
| 6 | german, s2x, rep 1 | 1 Dec 11:36 | 400 | 6.0379 | 6.0379 | 7.36 |
| 7 | german, s2l, rep 1 | 1 Dec 11:36 | 400 | 2.1193 | 2.1193 | 7.80 |
| 8 | german, s2xl, rep 1 | 1 Dec 11:36 | 400 | 3.5149 | 3.5149 | 3.93 |
| 9 | german, s2m, rep 1 | 1 Dec 11:36 | 400 | 8.3860 | 8.3860 | 9.55 |
| 10 | german, s2h, rep 1 | 1 Dec 11:36 | 400 | 3.9322 | 3.9322 | 4.42 |
| 11 | arabic, s2a, rep 1 | 2 Dec 07:07 | 400 | 2.1513 | 4.1716 | 12.97 |
| 12 | arabic, s2b, rep 1 | 2 Dec 07:07 | 400 | 4.3015 | 8.3465 | 22.38 |
| 13 | arabic, s2x, rep 1 | 2 Dec 07:07 | 400 | 8.2700 | 15.8954 | 9.32 |
| 14 | arabic, s2l, rep 1 | 2 Dec 07:07 | 400 | 2.9618 | 5.7244 | 11.30 |
| 15 | arabic, s2xl, rep 1 | 2 Dec 07:07 | 400 | 6.1297 | 11.7790 | 6.49 |
| 16 | arabic, s2m, rep 1 | 2 Dec 07:07 | 400 | 8.5827 | 16.6170 | 9.44 |
| 17 | arabic, s2h, rep 1 | 2 Dec 07:07 | 400 | 6.9612 | 13.4409 | 7.34 |
| 18 | amharic, s2a, rep 1 | 3 Dec 07:35 | 400 | 2.1648 | 4.3297 | 13.16 |
| 19 | amharic, s2b, rep 1 | 3 Dec 07:35 | 400 | 4.9956 | 9.9911 | 27.85 |
| 20 | amharic, s2x, rep 1 | 3 Dec 07:35 | 400 | 9.3493 | 18.6985 | 10.48 |
| 21 | amharic, s2l, rep 1 | 3 Dec 07:35 | 400 | 5.1017 | 10.2033 | 17.27 |
| 22 | amharic, s2xl, rep 1 | 3 Dec 07:35 | 400 | 7.0151 | 14.0302 | 7.18 |
| 23 | amharic, s2m, rep 1 | 3 Dec 07:35 | 400 | 8.6671 | 17.3342 | 8.90 |
| 24 | amharic, s2h, rep 1 | 3 Dec 07:35 | 400 | 6.7892 | 13.5783 | 6.98 |
| | **total** | | **9,600** | **124.50** | **205.20** | **8.81** (cumulative) |

  Projections at the decision (13,600 calls left; method of D4: remaining cells from the same cells in arm Low times the ratio; every remaining call billed at twice the runner cost):

| ratio used | ratio | projected runner total (USD) | projected billed total (USD) |
|---|---|---|---|
| cumulative, 24 cells | 8.81 | 305.1 | 566.4 |
| last three completed cells (amharic s2xl, s2m, s2h) | 7.69 | 282.1 | 520.4 |
| Amharic context, 7 cells (sensitivity) | 9.89 | about 327 | about 611 |

  How applied (the running step is not interrupted): the one-time raise to 350 held by supervisor v2 (PID 82476, which runs the present step) stands; a second budget pause (at 315.00) is resumed once at 400.00 through the manifest-verified path; a budget pause at the 400 ceiling (pause line 360.00) stays paused and is reported. The transport rule of decision A (D5, at most six resumes) is unchanged. Operations: `study2_runs/S2B-2026/logs/ops/supervise_run_v4.py` (sha256 `1482341b821e2c488c455da4e52f32db1175769ebbe9757c125d48022f808994`, untracked) is `supervise_run_v3.py` with the single raise replaced by an ordered list of raises (`--raise-steps 350,400`; raises already applied by an earlier supervisor count). Rehearsed offline with the stub in place of the runner and no paid call (eight scenarios: second budget pause after v2's raise resumed at 400 in replicate 1 and in replicate 2; 350 then 400 after a transport handover; a budget pause at 400 left paused; invalid-rate and model-string pauses left paused; six transport resumes unchanged). Started 3 December 2026, 07:51:11 UTC (PID 75054) with `--wait-terminal --raise-steps 350,400 --max-transport-resumes 6`, in place of the waiting supervisor v3 (PID 7184, stopped at 07:51 UTC; it had written no event and never acted). Only one supervisor acts on the run: v2 until it writes a terminal event, then v4.
  Funding, read at 07:50 UTC with `GET /api/v1/key` and `GET /api/v1/credits` (free, key not printed), after the PI added 100 USD of credit and raised the key limit to 1,300 USD: key limit 1,300.00, used 699.87, remaining 600.13; account credits 4,010.00, used 3,483.58, balance 526.42. Billed spend still possible up to the 360 pause line: 2 x (360.00 - 124.50) = 471.00 USD. The smaller of the two (526.42) covers it with a margin of 11.8 percent, below the 15 percent asked (541.65 needed; 15.23 USD short); reported to the PI.
- **Budget steps applied** (appended as they happen):
  - 4 December 2026: budget pause at 06:44:52 UTC at runner cost 152.25 USD (90 percent of 169.14); resumed at 06:44:53 UTC at the 350.00 ceiling by supervisor v5 (`supervise_run_v5.py`, D6), event `budget_raised_resume`, step 1 of 2.
  - 8 December 2026: budget pause at 06:52:36 UTC at runner cost 315.01 USD (90 percent of 350.00); resumed at 06:52:37 UTC (runner event `resume`) at the 400.00 ceiling by supervisor v5, event `budget_raised_resume` at 06:52:36, step 2 of 2 (the last step; pause line 360.00). Recorded on 9 December 2026: the row was due on 8 December and was written late.

## D5. google/gemini-4-argon arm High paused on transport failures and resumed (2 December 2026)

- **Reason.** Loss of the PI's network connection. Every failed call ended with `ConnectionError` to openrouter.ai; no provider error was returned.
- **Times (UTC) and counts.**

| time | event |
|---|---|
| 08:53:58 | last call answered before the loss (7,034 records in the run) |
| 09:05:32 to 09:12:32 | five transport failures in a row (Amharic, item 32, conditions s2x, s2l, s2xl, s2h, s2b), each after three attempts; the runner paused (reason `consecutive_transport_failures`) |
| 09:12:32 to 09:27:33 | the original supervisor waited 15 minutes and resumed once (the pause rule) |
| 09:27:50 to 09:28:50 | five more transport failures in a row (Amharic, item 32 conditions s2a, s2m; item 33 conditions s2h, s2x, s2xl); paused again at 09:28:50. The original supervisor left the run paused; the waiting supervisor v2 of D4 recorded `no_action` (not a budget pause) and stopped |
| 10:43 to 10:44 | checks: all 7,034 records verify with the runner's own checks (17 closed cells, 400 distinct items each, no missing item in a closed cell); openrouter.ai answers (model listing, Gemini 4 Argon endpoints) and the key is accepted (HTTP 200), without a paid call |
| 10:44:02 | resumed through the manifest-verified path with the present ceiling (169.14 USD), under one supervisor v2 (PID 82476) that keeps the transport rule (its one retry is used, so a further transport pause stays paused) and the one-time raise to 350 USD of D4 |

  Ten items (Amharic, item 32 in seven conditions, item 33 in three conditions) have transport-failure records in the seven open Amharic cells of replicate 1. They are run again only by the runner's registered end-of-cell pass, which replaces those records in place; no record was edited or deleted. Loss of collection time: 1 hour 50 minutes (08:53:58 to 10:44:02).
- **Provider spending limit.** At the 10:43 check the OpenRouter key had 32.31 USD of its limit left; the PI raised the limit to 900 USD (281.71 USD left at 10:55 UTC).
- **Unchanged.** Code (tag v1.1.0-s2b3), prompts, requests, decoding, frozen output limits, the ceiling and the one-time raise of D4, the pause rules and the analysis. No outcome of Study 2b has been computed or inspected.
- **Transport rule for the rest of this run (PI decision A, item 3, 2 December 2026).** After a pause on consecutive transport failures the supervisor waits 15 minutes, checks that openrouter.ai answers (public model listing HTTP 200 and listing google/gemini-4-argon; the study's key accepted by `GET /api/v1/key`, HTTP 200; the key is never written anywhere) and resumes through the manifest-verified path; if openrouter.ai does not answer it waits 15 minutes again and checks again. At most six such resumes in total, counted from this decision; after that the run stays paused. A budget pause after the one-time raise of D4, an invalid-rate pause or a model-string pause stays paused and is reported, as before.
  Applied by `study2_runs/S2B-2026/logs/ops/supervise_run_v3.py` (sha256 `e47e73296718139a62b005dc8e2c48c29e392dad1cc79fe79ed3b98f1a2d0297`, untracked like the other operations scripts), started 2 December 2026, 11:51:01 UTC (PID 7184) with `--wait-terminal --raise-once 350 --max-transport-resumes 6` and the step commands of `launch_after_study2.py`. The running step was not interrupted: v3 waits until the present supervisor v2 (PID 82476) has written a terminal event and no process of the run is active, then decides from that event. It reads the one-time raise and its own resumes from the status file after that wait, so a raise already applied by v2 is not applied again. Until then only v2 and its runner act on the run; v2 keeps the one-time raise of D4, and a transport pause under v2 ends v2 (its one retry is used) and is handed to v3. Rehearsed offline before it was started, with a stub in place of the runner and no paid call: transport pause and resume, the six-resume limit, the raise once only, the raise not repeated after v2 used it, second budget pause and invalid-rate pause left paused.
- **3 December 2026:** from 07:51 UTC the transport rule is applied by `supervise_run_v4.py` (sha256 `1482341b821e2c488c455da4e52f32db1175769ebbe9757c125d48022f808994`, PID 75054), which keeps the rule of v3 unchanged (D4, amendment); v3 never acted.
- **Further transport pauses and resumes of this run** (appended as they happen):

| pause (UTC) | reason | resume (UTC) | resume n of 6 | items with transport-failure records |
|---|---|---|---|---|
| 5 Dec 02:40:32 | five failed calls in a row (`consecutive_transport_failures`), each `ConnectionError` to openrouter.ai after three attempts, failures from 02:33:32; last answered call 02:22:10; v5's checks failed every 15 minutes from 02:56 to 05:46 | 5 Dec 06:01:33, by v5 through the manifest-verified path (runner event `resume` 06:01:34); 3 h 39 min lost (02:22:10 to 06:01:34) | 1 | five, Spanish rep 1: s2a items 162 and 163, s2m item 162, s2xl item 162, s2b item 163; waiting for the runner's end-of-cell pass |
- **3 December 2026:** from 19:12 UTC the transport rule is applied, unchanged, by `supervise_run_v5.py` (D6).

## D6. google/gemini-4-argon arm High paused on the invalid-rate rule and resumed (3 December 2026)

- **What happened.** At 10:56:39 UTC the runner paused the run (reason `invalid_rate`): "6 of the first 50 responses in hindi s2h are invalid (above 10 percent)". Cell Hindi, condition s2h, replicate 1; 9,948 records in the run. Supervisor v2 left the run paused and stopped; the waiting supervisor v4 recorded `no_action` (an invalid-rate pause was not among the pauses it resumes) and stopped. No process of the run was active during the pause.
- **Cause, read from the fields valid, transport_failure, finish_reason and usage only** (no outcome field). Each of the six invalid responses ended on the output limit: finish reason `length` with 8,192 output tokens, the frozen output limit of this model (docs/STUDY2B_FREEZE.md). None is a parser failure.

| item index | finish reason | output tokens |
|---|---|---|
| 0 | length | 8,192 |
| 11 | length | 8,192 |
| 13 | length | 8,192 |
| 17 | length | 8,192 |
| 39 | length | 8,192 |
| 40 | length | 8,192 |

- **Decision of the PI (3 December 2026),** taken on the cause of the pause alone, before any Study 2b outcome is computed or inspected: resume the run with the same command and the frozen output limit. An output-limit stop is a response of the model under the registered configuration; it is recorded as invalid, as the protocol registers, and the limit is not changed. Study 2 handled its invalid-rate pauses of claude-sonnet-5-5 the same way.
- **Resume.** OpenRouter read before the resume, at 19:12:03 UTC (`GET /api/v1/key`, `GET /api/v1/credits`, free, key not printed): key limit 1,300.00, used 711.08, remaining 588.92; account credits 4,110.00, used 3,572.19, balance 537.81. Resumed through the manifest-verified path at 19:12:14 UTC (runner event `resume`) with the present ceiling (169.14 USD). Length of the pause: 8 hours 15 minutes 35 seconds (10:56:39 to 19:12:14). No record was edited or deleted; the six records stay invalid.
- **Standing rule for the rest of this run (same decision, item 3).** Every invalid-rate pause in which all the invalid responses of the paused cell's first 50 are output-limit stops at the frozen limit is resumed by the supervisor through the manifest-verified path and appended to the table below, with no limit on their number. An invalid-rate pause with any other cause, or a model-string pause, stays paused and is reported. The budget steps 350 and 400 of D4 and the transport rule of six resumes of D5 are unchanged.
  Applied by `study2_runs/S2B-2026/logs/ops/supervise_run_v5.py` (sha256 `04e35f3896ab959b3928a56634715d3c28a849ffce8ae87a7c321d89e5b817c7`, untracked like the other operations scripts): `supervise_run_v4.py` plus this rule. After an invalid-rate pause it reads the cell named in the runner's pause message, takes its first 50 records, and resumes when the invalid ones (transport failures excluded) are exactly as many as the message says and each has finish reason `length` (or `max_tokens`) and output tokens equal to the command's `--output-limit`; it reads only valid, transport_failure, finish_reason, index and usage.output_tokens. A second invalid-rate pause in a cell already resumed under the rule stays paused (loop guard; the runner checks a cell once, at its 50th response). Raises and transport resumes already used are counted from the status file (none so far). Rehearsed offline before it was started, with a stub in place of the runner and a copy of the run's status file, no paid call, eleven scenarios: resume to the end; an invalid-rate pause of limit stops resumed (replicate 1 and replicate 2); one invalid response not a limit stop, one limit stop below the frozen limit, and a count different from the message each left paused; the same cell twice left paused; budget pauses resumed at 350 and 400 and the third left paused; six transport resumes and the seventh pause left paused; a model-string pause left paused; four invalid-rate resumes mixed with a transport resume and a budget raise. The rule was also checked on the real Hindi s2h cell (read only), which it accepts. Started 3 December 2026, 19:12:13 UTC (PID 88131, runner PID 88133) without `--wait-terminal`, with `--raise-steps 350,400 --max-transport-resumes 6` and the step commands of `launch_after_study2.py`. It is the only supervisor on the run.
- **Unchanged.** Code (tag v1.1.0-s2b3), prompts, requests, decoding, the frozen output limit (8,192), the ceilings and raises of D4, the transport rule of D5, the pause rules of the runner and the analysis. No outcome of Study 2b has been computed or inspected.
- **Further invalid-rate pauses resumed under the standing rule** (appended as they happen):

| pause (UTC) | cell | invalid of first 50 | stop reasons | resume (UTC) |
|---|---|---|---|---|
| 6 Dec 2026, 16:08:44 | amharic, s2x, rep 2 | 6 (items 0, 5, 10, 33, 39, 40) | all six `length`, 8,192 output tokens | 6 Dec 2026, 16:08:45 (runner event `resume`; supervisor v5 event `invalid_rate_limit_stops_resume`, n 1; pause about 1 s) |

- **Invalid-rate pauses left paused under the standing rule** (appended as they happen; each waits for the PI):

| pause (UTC) | cell | invalid of first 50 | stop reasons | state |
|---|---|---|---|---|
| 7 Dec 2026, 06:11:02 | hindi, s2xl, rep 2 | 6 (items 1, 11, 17, 22, 39, 40) | five `length` at 8,192 output tokens; item 17 finish reason `error`, 0 input and 0 output tokens, no response text, 0 USD billed, latency 17.4 s, not a transport failure, model string `google/gemini-4-argon` | left paused by supervisor v5 at 06:11:03 (event `invalid_rate_not_resumed`, then `left_paused`; v5 exited); no process of the run is active; waiting for the PI |

- **Hindi s2xl, replicate 2 (pause of 7 December 2026, 06:11:02 UTC).**
  - *Facts of item 17*, read from non-outcome fields only (index, valid, transport_failure, finish_reason, usage, latency, provider response id, model string): finish reason `error`, 0 input and 0 output tokens, no response text, 0 USD billed, latency 17.4 s, a provider response id present, model string `google/gemini-4-argon`, not a transport failure. The provider returned an error as the response; it is neither a parser failure nor an output-limit stop. The frozen runner recorded it as invalid, and its registered end-of-cell pass reruns transport failures only, so it stays as recorded. The five other invalid responses of the cell's first 50 (items 1, 11, 22, 39, 40) are output-limit stops (`length`, 8,192 output tokens).
  - *Decision of the PI (7 December 2026)*, taken on the cause of the pause alone, before any Study 2b outcome is computed or inspected: (1) resume with the same command and the frozen output limit, supervisor v5 as the only supervisor with `--start-step 2` and its counts read from the status file; item 17 stays an invalid record as the frozen runner recorded it; no record is edited and nothing is rerun outside the runner's registered pass. (2) The standing rule is not extended: a later invalid-rate pause in which any invalid response is not an output-limit stop at the frozen limit stays paused and is reported at once; the budget step to 400, the transport rule and the automatic resume of pauses made only of output-limit stops are unchanged.
  - *Resume.* OpenRouter read before the resume, at 08:44:11 UTC (`GET /api/v1/key`, `GET /api/v1/credits`, free, key not printed): key limit 1,300.00, used 998.55, remaining 301.45; account credits 4,910.00, used 4,387.90, balance 522.10. Supervisor v5 (`supervise_run_v5.py`, sha256 `04e35f3896ab959b3928a56634715d3c28a849ffce8ae87a7c321d89e5b817c7`, unchanged) started at 08:44:11 UTC without `--wait-terminal`, with `--start-step 2 --raise-steps 350,400 --max-transport-resumes 6` and the step commands of `launch_after_study2.py` (PID 82368, runner PID 82370); counts read from the status file: ceiling 350.00 (last start event), budget raise 1 of 2 used, transport resumes 1 of 6, invalid-rate resumes 1 (cell amharic s2x rep 2). Resumed through the manifest-verified path at 08:44:12 UTC (runner event `resume`). Length of the pause: 2 hours 33 minutes 9 seconds (06:11:03 to 08:44:12). No record was edited or deleted.
