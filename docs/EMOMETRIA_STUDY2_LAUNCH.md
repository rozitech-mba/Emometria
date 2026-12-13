# Emometria Study 2: launch map and prompts

Version 2, 28 November 2026 (protocol 1.1). Written by the advisor for the investigator; "you" is the investigator and "I" is the advisor. This file goes with `EMOMETRIA_STUDY2_MISSION.md` (the full mission for the agent) and `STUDY2_PROTOCOL.md` (the protocol). Here: what you do before the start, which prompt goes into which window, and the templates of your replies at the three stops.

The notes were written in Hebrew. This is their English translation, made for release 1.1.0; the prompts, commands and reply templates were in English and are unchanged. The Hebrew original is in the history of the repository, at tag `v1.1.0-rc5`.

The rule: the agent works alone from the start of the build to the release and stops three times only (CP1 after the build, CP2 after the pilot, CP3 before the public release). Everything else is decided in advance in the mission file.

---

## 0. Preparation (you, once, about 10 minutes)

In the Emometria working folder (the git repository with `app.py`, `run_experiment.py`, `prompts/`, `data/`):

1. Create `docs/` if it does not exist. Copy `STUDY2_PROTOCOL.md`, `EMOMETRIA_STUDY2_MISSION.md` and `EMOMETRIA_STUDY2_LAUNCH.md` into `docs/`. Do not edit the protocol file (its sha256 is checked).
2. Make sure `results/` exists in the repository root with the three folders `anthropic--claude-opus-4.6`, `openai--gpt-4o`, `google--gemini-3-flash-preview` (24 files each; the content of `results.zip`). It may stay untracked by git.
3. Copy `audit_recovered.py` (the manuscript's analysis script) and any file it imports into `tools/` in the repository.
4. `.env` is not needed yet. API keys enter only after CP1 (step 6 below).
5. Open three VS Code windows: Window 1 on the repository folder; Windows 2 and 3 will open the worktree folders that Window 1 creates (`../emometria-s2prompts`, `../emometria-s2analysis`, next to the repository). Open a Claude Code panel in each.

---

## 1. The windows

| window | folder | role | prompt | when |
|---|---|---|---|---|
| 1 | the main repository (branch `study2`) | Task 1.0, W1 (runner), the integration, then every later phase up to the release | L1, then L4, then the replies CP1 / CP2 / CP3 | now |
| 2 | `../emometria-s2prompts` | W2: audit, sentence partition, prompt build, synthetic set | L2 | when Window 1 reports "worktrees ready" |
| 3 | `../emometria-s2analysis` | W3: reproduction of Study 1, the analysis module, sensitivity, figures | L3 | when Window 1 reports "worktrees ready" |
| 4 (Codex) | the main repository | blind coding and then a review at CP1; a review at CP3 | R1a, R1b, R3 | when the CP1 / CP3 report is ready |

The alternative in one window: instead of L1, L2, L3 and L4, paste L-ALL into Window 1 only. The same mission, without worktrees, in the order W1, W2, W3, integration.

---

## 2. Prompts for Window 1

### L1 (Window 1, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. You are the Window 1 agent (main checkout). Execute Mission Task 1.0 now (reconciliation, branch study2, worktrees, data identity gate). Report "worktrees ready" in the fixed form as soon as step 3 of Task 1.0 is done, then continue with package W1 (core runner) without waiting. When W1 is complete (tests green, committed on study2), update docs/MISSION_STATE.md and report in the fixed form. Do not start the integration until I say that Windows 2 and 3 are done. No live mode, no paid calls.
~~~~

### L4 (Window 1, same conversation, after Windows 2 and 3 report done)

~~~~
Windows 2 and 3 are done (branches study2-prompts and study2-analysis are committed). Run the Phase 1 integration of docs/EMOMETRIA_STUDY2_MISSION.md Section 5: merge, requirements, version 1.1.0-dev, pre-registration draft, Gate B material without spending, full test suite, README and REPRODUCIBILITY sections, commit, docs/CHECKPOINT_1_REPORT.md. Stop at CP1 with the fixed-form report. No live mode, no paid calls.
~~~~

### L-RESUME (Window 1, any new conversation, if the previous one was lost)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md and docs/STUDY2_PROTOCOL.md completely, then docs/MISSION_STATE.md. Continue the mission from "Next step". Report in the fixed form when the current phase ends or at the next checkpoint.
~~~~

---

## 3. Prompts for Windows 2 and 3

### L2 (Window 2, folder `../emometria-s2prompts`, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. You are the Window 2 agent, package W2 (prompts and partition) in worktree branch study2-prompts. Follow Mission Section 5, W2, and the ownership rules of Section 4 item 22: edit only the files W2 owns; never write into the main checkout. Create your own .venv from requirements.txt plus pytest and PyYAML. Run prompt_audit.py on the six uncited profiles, write CANDIDATES_REPORT.md and decisions.yaml (status: proposed), build once from a synthetic decisions file to prove the template, write the pilot set and docs/STUDY2_PROMPTS.md, run your tests, commit on study2-prompts with explicit file lists. Report in the fixed form. No live mode, no paid calls.
~~~~

### L3 (Window 3, folder `../emometria-s2analysis`, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. You are the Window 3 agent, package W3 (analysis) in worktree branch study2-analysis. Follow Mission Section 5, W3, and the ownership rules of Section 4 item 22: edit only the files W3 owns; read Study 1 data from MAIN_CHECKOUT/results/ (path in docs/MISSION_STATE.md) read-only; never write into the main checkout. Create your own .venv from requirements.txt plus pytest. Locate audit_recovered.py, run it unchanged and write analysis_study2/STUDY1_REPRODUCTION.md; implement study2_analysis.py, study2_report.py, study2_sensitivity.py, the synthetic validation, the figure script, docs/STUDY2_ANALYSIS.md and the tests; commit on study2-analysis with explicit file lists. Report in the fixed form. No live mode, no paid calls.
~~~~

---

## 4. The alternative in one window

### L-ALL (Window 1, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. Run the whole mission in this single window and checkout: Task 1.0 (without creating worktrees), then packages W1, W2 and W3 in that order on branch study2, then the integration. Stop at CP1 with docs/CHECKPOINT_1_REPORT.md and the fixed-form report. No live mode, no paid calls.
~~~~

---

## 5. Independent review in Codex (Window 4, read only)

### R1a (at CP1, Codex, new conversation): blind coding. Run this BEFORE R1b.

~~~~
You are an independent coder. Do not open or search these files at any point: prompts/study2/CANDIDATES_REPORT.md, prompts/study2/decisions.yaml, docs/CHECKPOINT_1_REPORT.md, prompt_audit.py and any other file under prompts/study2/ except SENTENCES.json. Read only: prompts/study2/SENTENCES.json (the unit list) and docs/STUDY2_PROTOCOL.md Section 3.2 (the definitions). Assign exactly one tag to every unit: wrapper/role, wrapper/country_identification, wrapper/task_instruction, wrapper/format, wrapper/bridge (a sentence that only introduces or refers back to the cultural knowledge), content, cues/numeric, cues/directive, cues/benchmark_reference, or mixed (cultural exposition and a label cue in one unit; then name the cue class and quote the cue part). A label cue is anything that conveys which answers are expected or steers the choice of label: proportions or counts of labels or sentiment, instructions favouring or disfavouring a label, references to the dataset, benchmark, annotators or respondents. Write one new file, docs/review/blind_coding_codex.json: a list of {id, tag, cue_part (or null), note (at most 12 words)}. Create no other file and edit nothing. Finish with the count of units per tag and nothing else.
~~~~

### R1b (at CP1, Codex, a NEW conversation after R1a is finished): review

~~~~
You are an independent reviewer. Do not edit any file. Read docs/STUDY2_PROTOCOL.md, docs/EMOMETRIA_STUDY2_MISSION.md, prompts/study2/CANDIDATES_REPORT.md, prompts/study2/decisions.yaml, build_study2_prompts.py, study2_analysis.py, tests/test_study2_analysis.py and docs/CHECKPOINT_1_REPORT.md. Report only discrepancies, each with file, line or sentence id, what the protocol or mission requires, and what the artefact does. Check in particular: (1) the bridge rule and the opening-sentence split, (2) that the s2m builder uses the fixed donor rotation of protocol Section 3.3, verbatim donor content, the target context's wrapper, and only the five cue contexts, (3) that study2_analysis.py clusters by exact question string, keeps all four factorial conditions together per cluster for the interaction, treats invalid as incorrect, handles missing items as the mission states, applies Bonferroni over four for the primary family only (s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m), and refuses dry-run, synthetic and S2-PILOT files, (4) that the cost table arithmetic matches 15,200 + 8,000 calls per model and 15,200 for the continuity run. No praise, no summary of what is fine.
~~~~

### R3 (at CP3, before you approve the push)

~~~~
You are an independent reviewer. Do not edit any file. On branch main at tag v1.1.0: search the tree and the git history for API keys or key-like strings, confirm .env and raw study2_runs data are not tracked, read README.md, REPRODUCIBILITY.md, DATA_NOTICE.md, CITATION.cff and CHANGELOG.md for claims that the repository cannot support (reproducibility, licensing, versions, DOIs), and run the documented offline reproduction commands for one Study 1 table and one Study 2 table without network access. Report only problems, each with file and line.
~~~~

---

## 6. The templates of your replies at the stops (Window 1)

Before you reply at CP1 and at CP3, send me `docs/CHECKPOINT_n_REPORT.md`. At CP1 also: `prompts/study2/SENTENCES.json`, `prompts/study2/decisions.yaml`, `docs/review/blind_coding_codex.json` and the output of R1b. I compare the agent's proposal, the blind coding by Codex and my own blind coding (made before I saw the proposal), compute the agreement, and return the `docs/review/` files to you together with the reply. I return the full reply to you, with the recommendation for every sentence.

### CP1 reply

~~~~
Checkpoint 1 decisions.
Partition: approved as proposed, except the following sentence ids (format "id: new tag" or "id: split | <tag>: <sentence 1> | <tag>: <sentence 2>" or "id: remove"):
<LIST OR "none">
Bridge rule: <as proposed | include in all conditions | omit in all conditions>
Opening-sentence split: <as proposed | keep the full sentence in s2a>
Review files: docs/review/ contains the blind codings and PARTITION_AGREEMENT.md (placed by me).
Models: <MODEL_1_ID via anthropic>, <MODEL_2_ID via openrouter>   (or: as recommended)
Continuity run: <yes | no>
Budget ceiling: <AMOUNT> USD for the pilot, replicate 1, replicate 2 and the continuity run together
Keys: placed in .env (ANTHROPIC_API_KEY, OPENROUTER_API_KEY). Never print them.
Apply the decisions, freeze v1.1.0-rc1, run the pilot, and stop at CP2.
~~~~

### CP2 reply

~~~~
Checkpoint 2. Pilot accepted. OSF registration: URL <URL>, DOI <DOI>, timestamp <TIMESTAMP UTC>.
Record it, start the research run S2-2026 as in the mission, run the analysis when the run is complete, and stop at CP3.
~~~~

### CP3 reply

~~~~
Checkpoint 3. External reproduction test findings: <PASTE THE TESTER'S NOTES, or "none">. Fix them first. The Zenodo switch for rozitech-mba/emometria is on. Push approved. Create the GitHub Release v1.1.0 and tell me when to read the Zenodo DOI.
~~~~

After the DOI: `Zenodo DOI: <DOI>. Add the badge and the citation line, commit and push. Then the final report.`

---

## 7. Your manual steps (the agent cannot do them)

- **After CP1, before the pilot**: create `.env` in the repository root with `ANTHROPIC_API_KEY=...` and `OPENROUTER_API_KEY=...` (the file is gitignored). Paste keys only into that file, never into a chat.
- **After the pilot (CP2)**: on osf.io create a project (for example "Emometria Study 2: component separation"), upload the five files listed in `docs/osf_packet/`, create a registration, paste the field texts from `docs/osf_packet/`, submit, and copy the registration URL, the DOI and the timestamp into the CP2 reply.
- **Before CP3**: give `docs/EXTERNAL_REPRO_TEST.md` to one person who has never seen the project and collect their notes (they go into the CP3 reply). Then, on zenodo.org, sign in with GitHub and turn the switch on for `rozitech-mba/emometria` in the GitHub repositories list. It must be on before the Release is created, otherwise no DOI is minted.
- **During the run (2b)**: nothing. You can read `study2_runs/S2-2026/PROGRESS.md` at any time. If the run pauses (budget, failures, model string), the agent reports in the fixed form and waits for one word: `resume` or `stop`.

---

## 8. What counts as done

See Mission Section 12 (Definition of done). The agent's last report ticks every line. After it we move to the paper (Manuscript v3.0), which is not part of this mission.
