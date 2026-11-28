# Changelog

All notable changes to Emometria are documented in this file.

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
