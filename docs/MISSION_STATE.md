# Mission state
Phase: CP3
Last completed task: CP3 report written (docs/CHECKPOINT_3_REPORT.md); tag v1.1.0 on merge e4842a5; guard fix 505066b after the tag; nothing pushed
Next step: wait for the CP3 reply (decisions D1 to D6 of the report, external reproduction test findings, Zenodo switch, push approval); then apply it as Mission Section 10 last paragraph says.
MAIN_CHECKOUT: /Users/eryndai/Documents/07_MBA_Dissertation/Emometria_releases/emometria-release
Code tag: v1.1.0 (local, on e4842a5; rc tags v1.1.0-rc1 to rc5)
Blockers:
- none. Open for CP3: the push (origin is empty; local main and the tags are pushed unchanged); 218 untracked iCloud sync copies '<name> 2.<ext>' in the working folder (deletion not permitted in this session; run tests by file name); D1 to D6 in docs/CHECKPOINT_3_REPORT.md.
Standing instructions (PI, 28 November 2026):
- claude-sonnet-5-5 (PI, 30 November 2026; docs/DEVIATIONS.md): resumed at 07:35:44 UTC after the invalid-rate pause in arabic s2m. For the rest of this run only, an invalid-rate pause is resumed at once, once per cell, when every invalid reply among the first 50 of that cell ended on the output limit; any other pattern, and any budget, model-string or transport pause, stays paused and is reported. Applied by a watcher outside the repository (log study2_runs/S2-2026/logs/sonnet55_watcher.log); it does not touch anthropic/claude-opus-4.6. Each later pause and resume of this kind is listed under the deviation entry.
- For CP3, after data collection has ended and not before: a table of invalid replies per model, context and condition, with the share that ended on the output limit.
- google/gemini-4-neon ceiling (PI, 29 November 2026; docs/DEVIATIONS.md): after a budget pause at 90 percent of 170 USD, resume at once with --budget-ceiling 200; if it pauses again at 90 percent of 200, leave it paused and report. Every other ceiling and pause rule as registered. A detached watcher (log: study2_runs/S2-2026/logs/stage1_watcher.log) applies this and starts stage 2 when Neon has finished.
- Hold on outcomes ENDED on 2026-11-29: Study 2b is registered (https://osf.io/nxra9, DOI 10.17605/OSF.IO/NXRA9, 29 November 2026, 10:25 UTC). Phase 3 starts when the Study 2 data collection is complete. Do not touch ../emometria-s2b or branch study2b. When the last Study 2 run process ends, study2_runs/S2-2026/PROGRESS.md must show every cell of every model as complete or reported incomplete (the Study 2b agent reads only that file).
- After the registration: run stage 1, stage 2, the analysis and the release work through to CP3 without stopping, as the mission and the CP1 reply say, (the outcome hold has ended).
- The Phase 4 items of CP1 reply Section 10 about app.py and the Study 1 runner (default output folder; sampling through the provider helper) belong to another agent on branch ui-refresh in ../emometria-ui. Do not implement them, do not touch that branch or worktree, do not merge ui-refresh until the PI says it is approved.
- From tag v1.1.0-rc5 on the history is never rewritten (no rebase, amend, squash or force); it is pushed unchanged at CP3.
Repository facts:
- origin = https://github.com/rozitech-mba/emometria (empty on 2026-11-28; nothing pushed).
- Pilot records: study2_runs/S2-PILOT/ (gitignored); runs used for CP2: run-20261128-rc2-claude-sonnet-4-6, run-20261128-rc2-anthropic--claude-opus-4.6, run-20261128-rc2-claude-sonnet-5-5, run-20261128-rc5-google--gemini-4-neon (rc3 Neon run superseded); probe output_limit_probe_google--gemini-4-neon.json. Pilot spend 1.62 USD.
- Single-window mode (PI instruction, accepted at CP1): no worktrees; W1, W2, W3 and the integration ran in the main checkout on branch study2. Branches study2-prompts and study2-analysis were not created, so no merges were needed.
- Not a git repository on arrival (see Blockers). Initialised 28 November 2026 with git 2.54.0.
- docs/ existed with ARCHITECTURE.md, EXPERIMENTAL_DESIGN.md, OPEN_SOURCE_RELEASE_CHECKLIST.md, RESULTS_OVERVIEW.md; the mission files were already in docs/ (no doc/ folder). The PI replaced them during Phase 1 with protocol 1.1 (sha256 83d9b674...8360957, verified), mission version 2 and launch version 2.
- results/ was absent; results.zip (77 entries) was in the repository root. Extracted outside the repository; results/ placed with the three folders, 24 files each, byte-identical to the zip content. The zip's __MACOSX metadata fork was not copied. results/ and results.zip are gitignored.
- No tests/ and no tools/ on arrival; no audit_recovered.py.
- Root modules match Mission Section 2. Extra items: .venv/ (Python 3.12.13, from requirements.txt; system Python is 3.9.6), __pycache__/, .DS_Store, .github/ISSUE_TEMPLATE/reproducibility.md.
- requirements.txt pins the direct dependencies and requirements.lock the full environment (since CP1); anthropic 2.14.0 sends API version 2026-10-21 and has no temperature keyword. The Study 1 runner and GUI would fail on a live Anthropic call with this SDK (Phase 4 item a of the CP1 reply); Study 2 code sends sampling through extra_body.
- Other result copies: primary_run_data/claude-opus-4-6/ (24 files; counts 1,130 / 1,145 / 1,209 / 1,213), appendix_d_probe/ (three models, 24 files each), primary_run_data/dissertation_results/ (figures and reports). No dummy_results/. Outside the repository: ../emometria-1.0.0.zip and ../emometria-1.0.0-final.zip.
- .env placed by the PI at CP1 (gitignored, never printed); its Anthropic key had two stray leading characters, removed on 2026-11-28 (DECISIONS_LOG.md). The desktop GUI's QSettings keys are never read by Study 2 code.
- Provisional dry runs (prompts from the proposed partition) live under study2_runs/_dryrun/ (gitignored): provisional_prompts/, S2-2026/run-20261128-provisional, S2-PILOT/run-20261128-provisional.
Checkpoint replies received: CP1 2026-11-28 (docs/CP1_REPLY.md); CP2 2026-11-28 (part A: pilot accepted, ceilings; part B: OSF registration https://osf.io/hetk3)
