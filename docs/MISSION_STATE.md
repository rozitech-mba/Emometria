# Mission state
Phase: CP2
Last completed task: 2a pilot (six models, four kept; Gemini 4 Neon at effort low, limit 512; Hydrogen and gpt-6.2-sol dropped), rc2 to rc4, OSF packet, docs/CHECKPOINT_2_REPORT.md
Next step: wait for the PI's CP2 reply (pilot accepted, per-model ceilings confirmed, OSF URL, DOI, timestamp); record the ceilings and the registration in docs/STUDY2_PREREGISTRATION.md and docs/STUDY2_FREEZE.md only (the ceilings are passed with --budget-ceiling; study2_config.py stays frozen); commit 'Record OSF registration'; start stage 1 of S2-2026 (docs/STUDY2_RUNBOOK.md section 6)
MAIN_CHECKOUT: /Users/eryndai/Documents/07_MBA_Dissertation/Emometria_releases/emometria-release
Code tag: v1.1.0-rc4
Blockers:
- none for the pilot. For CP3: the public repository is empty, so the local history (main, study2) must be pushed unchanged for the registered commit to belong to the public history (docs/GIT_RECONCILIATION.md).
Repository facts:
- origin = https://github.com/rozitech-mba/emometria (empty on 2026-11-28; nothing pushed).
- Pilot records: study2_runs/S2-PILOT/ (gitignored); runs used for CP2: run-20261128-rc2-claude-sonnet-4-6, run-20261128-rc2-anthropic--claude-opus-4.6, run-20261128-rc2-claude-sonnet-5-5, run-20261128-rc3-google--gemini-4-neon; probe output_limit_probe_google--gemini-4-neon.json. Pilot spend 1.62 USD.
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
Checkpoint replies received: CP1 2026-11-28 (docs/CP1_REPLY.md)
