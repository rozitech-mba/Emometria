# Changelog

All notable changes to Emometria are documented in this file.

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
