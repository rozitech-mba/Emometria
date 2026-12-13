# Changelog

All notable changes to Emometria are documented in this file.

## 1.1.0 (Study 2 release, 30 November 2026)

Study 2 of Emometria: component separation of the Study 1 cultural prompt, preregistered on OSF before the first research call (https://osf.io/hetk3, DOI 10.17605/OSF.IO/HETK3, 28 November 2026). Nothing in Study 1, its data or its reported numbers changes; the Study 1 archive is verified against `study1_manifest.json`.

Summary of the development line (1.1.0-dev, rc1 to rc5; entries below):

- Study 2 runner `run_study2.py` with two explicit modes (offline by default; live paid and guarded), run isolation, per-record provenance, interleaving, replicates, manifest-verified resume, pause rules, cost tracking and `PROGRESS.md`; providers in `study2_providers.py`; models, roles and decoding in `study2_config.py`.
- Seven conditions (s2a, s2b, s2x, s2l, s2xl, s2m, s2h) built from a partition decided by the PI (`prompt_audit.py`, `build_study2_prompts.py`, `prompts/study2/`), with boundary sentences, cue dose and the agreement of two blind codings.
- Analysis on the Study 1 reference resampling method (`tools/study1_reference.py`): primary family on the confirmatory models, secondary estimands, replicate stability, interaction, drift, pooled exploratory rows; scenario table; exact Study 1 reproduction check; synthetic validation.
- Freeze and pilot: rc1 freeze; rc2 pilot cost rule; rc3 pilot rules (Gemini 4 Neon at reasoning effort low; two models dropped); rc4 pilot summary tool; rc5 Neon output limit 2048. All recorded in `docs/DEVIATIONS.md` and `docs/STUDY2_FREEZE.md`.

Interface (merged from branch ui-refresh):

- Interface redesign: navigation rail with step states and a run card, seven screens in the colours of the logo, plain-language progress, money and failure messages (docs/ui/UI_REDESIGN_SPEC.md version 3).
- Spending ceiling for paid runs from the interface: the run pauses by itself at 90 percent; cost from the usage each response returns and the model's price; unknown price disables paid runs.
- Every 1.0.0 report, chart and table in six Results tabs, each downloadable (charts PNG 300 dpi, SVG, PDF; tables Excel, CSV; reports PDF, Word, text, JSON); "Download all results"; the project bundle (`export_bundle.py`).
- Prompt sets: archived prompts are read only; edits go to `prompt_sets/<name>/`.
- Fix: the default folder for new runs is `runs/` (the old default `results/` is refused by the archive guard).
- Fix: the Study 1 runner sends sampling settings in the form the pinned Anthropic SDK accepts (through `study2_providers`), with an unchanged request body.

New in 1.1.0 after rc5:

- Research run `S2-2026` complete (28 to 30 November 2026): four models, 212 cells, 84,800 calls, no missing item, no transport failure, 259.57 USD. Run report `docs/STUDY2_RUN_REPORT.md`; invalid replies per model, context and condition `docs/STUDY2_INVALID_REPLIES.md`. Two run decisions by the PI are in `docs/DEVIATIONS.md` (Neon ceiling 200 USD; Sonnet 5.5 invalid-rate pauses resumed).
- Analysis outputs under `analysis_study2/S2-2026/` (tables, `summary.md`, `SCENARIO_TABLE.md`, 172 comparison reports, 16 figures, `DEVIATIONS_AND_VALIDITY.md`).
- New offline tools: `tools/study2_run_report.py` (record checks, run report, invalid-reply table), `tools/study2_result_notes.py` (deviations and cell validity next to the results; continuity drift table), `tools/build_independent_check.py` (redaction test and deterministic independent-check package; sha256 in `release_artifacts/INDEPENDENT_CHECK.md`).
- `study2_figures.py`: forest-plot legend lists all four contrasts (presentation only).
- `study2_guard.py` (found in the release dry run; before tag `v1.1.0-s2`): a protected folder that is itself a symlink (for example `results/` linked to an archive kept elsewhere) is now refused under its own name and under its target; before, the guard resolved the symlink first and let the write through. A test that needs a git checkout now skips in a source archive.
- Checkpoint 3: the PI's independent check of the results (`docs/STUDY2_INDEPENDENT_CHECK.md`, scripts in `tools/independent_check/`; all 40 primary contrasts, the 212 cells and the drift table agree); an exploratory, not registered table of every contrast on pairs with two valid replies (`tools/study2_valid_pairs.py`, `analysis_study2/S2-2026/exploratory_valid_pairs.csv` and `.md`); `results.zip` and a home-folder-redacted copy of the independent-check package planned as release assets (`DATA_NOTICE.md`). Tag `v1.1.0-s2` marks Study 2 complete; the public release `v1.1.0` will also carry the interface update and Study 2b.
- Documentation: README (Study 2, the two modes, offline reproduction of every table, new experiments, the audit tool, the synthetic example), REPRODUCIBILITY (identity hashes, tags, registration, exact commands), DATA_NOTICE (CuLEmo licence statements as found; benchmark-derived materials are not relicensed), CITATION 1.1.0, `docs/EXTERNAL_REPRO_TEST.md`.

## 1.1.0-rc5 (28 November 2026)

- CP2 reply: Gemini 4 Neon output limit 2048 (was 512); replies that end on the output limit are counted per cell in progress.json and PROGRESS.md. Per-model ceilings recorded in the freeze file. From this tag on the history is never rewritten.

## 1.1.0-rc4 (28 November 2026)

- Pilot reporting tool tools/pilot_summary.py (summary per model, cost table from measured usage, proposed per-model ceilings) and its test. No runtime change.

## 1.1.0-rc3 (28 November 2026)

- Pilot rules applied (docs/STUDY2_FREEZE.md): Gemini 4 Neon runs at reasoning effort low with a 512-token output limit (reasoning cannot be disabled on Gemini 4); Gemini 4 Hydrogen (reserve) and GPT-6.2 Sol (generalisation) dropped. New tool: tools/output_limit_probe.py.

## 1.1.0-rc2 (28 November 2026)

- Operational defect fixed after the first pilot calls: the pilot cost rule now compares the mean cost per call (over the calls answered, once a full interleaved item has been issued) with 1.5 times the estimate, instead of a single call; a cache write had paused the pilot. Recorded in docs/DEVIATIONS.md. No prompt, decoding, model or analysis change.

## 1.1.0-rc1 (Study 2 freeze, 28 November 2026)

Frozen for Study 2 against protocol version 1.2 (docs/STUDY2_FREEZE.md).

- Partition approved by the PI (prompts/study2/decisions.yaml); 38 prompts built; post-build audit; boundary sentences and cue dose recorded; agreement of two blind codings reported (docs/review/PARTITION_AGREEMENT.md, tools/partition_agreement.py).
- Model set with roles: confirmatory (claude-sonnet-4-6, google/gemini-4-neon with google/gemini-4-hydrogen as reserve), continuity (anthropic/claude-opus-4.6), generalisation (claude-sonnet-5-5, openai/gpt-6.2-sol); two decoding regimes (temperature 0; provider default).
- Analysis: the 17 findings of the CP1 review fixed (expected item set and missing gate, six-class divisors, neutral share, identity checks, empty contrasts, stability intervals, interaction breakdown, truthful resampling counts, archive-side refusals); roles and the primary-family scope of protocol 1.2; scenario table; exact Study 1 reproduction check.
- Runner: per-model budget ceilings (pilot ceiling shared), resume pass recorded per cell, role in the manifest, OpenRouter usage accounting, freeze check by tag ancestry and unchanged code.
- Pinned dependencies (requirements.txt) and the full environment (requirements.lock).

## 1.1.0-dev (Study 2 build, not released)

Study 2 component separation (docs/STUDY2_PROTOCOL.md, version 1.1). Nothing in Study 1, its data or its reported numbers changes.

- New Study 2 runner `run_study2.py` with two explicit modes (offline, live), run isolation under `study2_runs/`, per-record provenance, interleaving, replicates, verified resume, pause rules, cost tracking and `PROGRESS.md`; providers in `study2_providers.py`, configuration in `study2_config.py`.
- Seven Study 2 conditions (s2a, s2b, s2x, s2l, s2xl, s2m, s2h); s2m uses the fixed donor rotation of protocol 1.1.
- Study 1 archive guard and identity manifest (`study2_guard.py`, `study1_manifest.json`); `run_experiment.py` and the GUI refuse output folders inside the archive or `prompts/`.
- Prompt audit and partition (`prompt_audit.py`, `prompts/study2/SENTENCES.json`, `CANDIDATES_REPORT.md`, `decisions.yaml` with status proposed) and the template builder `build_study2_prompts.py`.
- Analysis (`study2_analysis.py`, `study2_report.py`, `study2_sensitivity.py`, `study2_figures.py`) on the Study 1 reference resampling method `tools/study1_reference.py`; Study 1 reproduction and synthetic validation under `analysis_study2/`.
- Gate B material without spending (`study2_gate_b.py`, `docs/STUDY2_GATE_B.md`).
- Anthropic requests send sampling fields through `extra_body` and can pin an API version per model (anthropic 2.x has no temperature keyword and sends API version 2026-10-21).
- Test suite under `tests/` (pytest; network blocked in every test). `pytest` and `PyYAML` added to `requirements.txt`.

## 1.0.0 — Initial public research release

- Initial Emometria research platform release accompanying the MBA dissertation
- Multi-model cross-cultural emotion-inference experimental pipeline
- Included analysis artefacts and dissertation-supporting outputs
- Documentation, reproducibility notes, and citation metadata
