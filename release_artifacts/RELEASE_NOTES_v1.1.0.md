# Emometria 1.1.0: Study 2

Emometria 1.1.0 adds **Study 2**, a preregistered experiment that separates the components of the Study 1 cultural prompt (cultural exposition and label cues) under one fixed wrapper, on the CuLEmo items. Preregistration: https://osf.io/hetk3, DOI [10.17605/OSF.IO/HETK3](https://doi.org/10.17605/OSF.IO/HETK3) (28 November 2026), registered before the first research call. Nothing in Study 1, its data or its reported numbers changes.

## What is in this release

- **Study 2 runner** (`run_study2.py`): offline by default (no network, dry-run records only); live mode paid and guarded (confirmation flags, freeze check, budget ceiling, pause rules, manifest-verified resume), with full per-record provenance.
- **Prompts and partition** (`prompts/study2/`): seven conditions (s2a, s2b, s2x, s2l, s2xl, s2m, s2h) built from a partition decided by the PI, with the audit tool (`prompt_audit.py`), the builder, boundary sentences, cue dose and the agreement of two blind codings.
- **Research run S2-2026** (28 to 30 November 2026): four models in three roles (confirmatory: claude-sonnet-4-6, google/gemini-4-neon; continuity: anthropic/claude-opus-4.6; generalisation: claude-sonnet-5-5), 212 cells of 400 items, 84,800 calls, no missing item, no transport failure, 259.57 USD. Run report: `docs/STUDY2_RUN_REPORT.md`; invalid replies: `docs/STUDY2_INVALID_REPLIES.md`; deviations: `docs/DEVIATIONS.md`.
- **Analysis** (`analysis_study2/S2-2026/`): primary family (confirmatory models, five cue contexts, four contrasts, Bonferroni over four), secondary estimands with intervals only, replicate stability, interaction, drift, `SCENARIO_TABLE.md`, `DEVIATIONS_AND_VALIDITY.md`, 172 comparison reports and 16 black-and-white figures, all computed offline at the registered resampling counts.
- **Reproducibility**: every Study 1 and Study 2 table can be rebuilt without an API call (`README.md`, `REPRODUCIBILITY.md`).

## Assets

| file | what | sha256 |
|---|---|---|
| Study 2 independent-check package, public copy (built at release time) | Study 2 records (requests redacted) and analysis; home-folder prefix replaced by `~` in `run_manifest.json` and `events.jsonl` only; both SHA256 lists | to be filled at release; private record `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e` |
| `results.zip` | the 72 Study 1 result files (not in git), with the CuLEmo licence notice of `DATA_NOTICE.md` | `9f59afffd7723206de5468323f0799dc9b8b49bd476c87a377f9d917eeb43355` |
| `emometria_S2-2026_analysis_tables.zip` | `analysis_study2/S2-2026/` at tag `v1.1.0-s2` (archived from `e4842a5`, whose `analysis_study2/S2-2026/` tree is the same) | `3ffe97d6ad814f463213177adcc90d225c60d125b169ef7cbe1fa394b02ef3d1` |

CuLEmo-derived materials (items and gold labels, including those inside the records) remain under their original authors' terms and are not relicensed under MIT (`DATA_NOTICE.md`). Emometria code is MIT.

Full list of changes: `CHANGELOG.md`.
