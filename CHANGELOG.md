# Changelog

All notable changes to Emometria are documented in this file.

## After the release, 14 December 2026

- The software DOI is recorded: 10.5281/zenodo.25173346 for version 1.1.0 and 10.5281/zenodo.25173345 for all versions, in `CITATION.cff` (`doi` and `identifiers`), `README.md` (badge and How to cite), `DATA_NOTICE.md` and the release notes. The citation of the interface carries the DOI. No other change; the tag `v1.1.0` is unchanged.
- A further release asset, `Emometria_Results_Study2_Study2b_v4.pdf` (version 4 of the results presentation; version 3 stays as published): the title of slide 10 says that no cue contrast is significantly positive in Ethiopia, India and Mexico (five of the 48 point estimates are positive, none below 0.05); slide 7 states which label the cues of each context point to; a new slide 14 shows accuracy next to balanced accuracy and macro-F1 for label cues alone (descriptive counts). No table, record or number changed.

## 1.1.0 (Study 2, Study 2b and the new interface; 14 December 2026)

Emometria 1.1.0 adds two preregistered studies and a new desktop interface. Study 2 separates the components of the Study 1 cultural prompt (cultural exposition and label cues) under one fixed wrapper (OSF, DOI 10.17605/OSF.IO/HETK3, registered 28 November 2026). Study 2b runs the same separation for three flagship models at two reasoning levels (OSF, DOI 10.17605/OSF.IO/NXRA9, registered 29 November 2026). Both were registered before their first research call. Nothing in Study 1, its data or its reported numbers changes; the Study 1 archive is verified against `study1_manifest.json`.

### Study 2

Summary of the development line (1.1.0-dev, rc1 to rc5; entries below):

- Study 2 runner `run_study2.py` with two explicit modes (offline by default; live paid and guarded), run isolation, per-record provenance, interleaving, replicates, manifest-verified resume, pause rules, cost tracking and `PROGRESS.md`; providers in `study2_providers.py`; models, roles and decoding in `study2_config.py`.
- Seven conditions (s2a, s2b, s2x, s2l, s2xl, s2m, s2h) built from a partition decided by the PI (`prompt_audit.py`, `build_study2_prompts.py`, `prompts/study2/`), with boundary sentences, cue dose and the agreement of two blind codings.
- Analysis on the Study 1 reference resampling method (`tools/study1_reference.py`): primary family on the confirmatory models, secondary estimands, replicate stability, interaction, drift, pooled exploratory rows; scenario table; exact Study 1 reproduction check; synthetic validation.
- Freeze and pilot: rc1 freeze; rc2 pilot cost rule; rc3 pilot rules (Gemini 4 Neon at reasoning effort low; two models dropped); rc4 pilot summary tool; rc5 Neon output limit 2048. All recorded in `docs/DEVIATIONS.md` and `docs/STUDY2_FREEZE.md`.

After rc5:

- Research run `S2-2026` complete (28 to 30 November 2026): four models, 212 cells, 84,800 calls, no missing item, no transport failure, 259.57 USD. Run report `docs/STUDY2_RUN_REPORT.md`; invalid replies per model, context and condition `docs/STUDY2_INVALID_REPLIES.md`. Two run decisions by the PI are in `docs/DEVIATIONS.md` (Neon ceiling 200 USD; Sonnet 5.5 invalid-rate pauses resumed).
- Analysis outputs under `analysis_study2/S2-2026/` (tables, `summary.md`, `SCENARIO_TABLE.md`, 172 comparison reports, 16 figures, `DEVIATIONS_AND_VALIDITY.md`).
- New offline tools: `tools/study2_run_report.py` (record checks, run report, invalid-reply table), `tools/study2_result_notes.py` (deviations and cell validity next to the results; continuity drift table), `tools/build_independent_check.py` (redaction test and deterministic independent-check package; sha256 in `release_artifacts/INDEPENDENT_CHECK.md`).
- `study2_figures.py`: forest-plot legend lists all four contrasts (presentation only).
- `study2_guard.py` (found in the release dry run; before tag `v1.1.0-s2`): a protected folder that is itself a symlink (for example `results/` linked to an archive kept elsewhere) is now refused under its own name and under its target; before, the guard resolved the symlink first and let the write through. A test that needs a git checkout now skips in a source archive.
- Checkpoint 3: the PI's independent check of the results (`docs/STUDY2_INDEPENDENT_CHECK.md`, scripts in `tools/independent_check/`; all 40 primary contrasts, the 212 cells and the drift table agree); an exploratory, not registered table of every contrast on pairs with two valid replies (`tools/study2_valid_pairs.py`, `analysis_study2/S2-2026/exploratory_valid_pairs.csv` and `.md`); `results.zip` and a home-folder-redacted copy of the independent-check package planned as release assets (`DATA_NOTICE.md`). Tag `v1.1.0-s2` marks Study 2 complete; the public release `v1.1.0` will also carry the interface update and Study 2b.

### Study 2b

- Registration: OSF, https://osf.io/nxra9, DOI 10.17605/OSF.IO/NXRA9, 29 November 2026, 10:25 UTC, protocol 1.3 (`docs/STUDY2B_PROTOCOL.md`, `docs/STUDY2B_PREREGISTRATION.md`).
- Freeze tags: `v1.1.0-s2b1` (protocol 1.0, pilot of the smallest reasoning level), `v1.1.0-s2b2` (protocol 1.1, two reasoning arms, the pilot that stands), `v1.1.0-s2b3` (protocol 1.2, reasoning uptake rule; the code of every Study 2b research call); `v1.1.0-s2b` marks the state after Checkpoint B2. Frozen settings and output limits in `docs/STUDY2B_FREEZE.md`; models and arms in `docs/STUDY2B_MODELS.md`.
- Research run `S2B-2026` (30 November to 8 December 2026): six runs, three models by two reasoning arms, each 23,200 calls (139,200 calls), no missing item, no transport failure. Runner cost by run: claude-fable-5-2 Low 78.40 USD, High 182.15 USD; openai/gpt-6.2-astra Low 83.87 USD, High 134.53 USD; google/gemini-4-argon Low 34.64 USD, High 321.45 USD; 835.05 USD in total by the runner's price table; the four OpenRouter runs were billed 859.23 USD (RUN_REPORT.md in the Study 2b record package).
- Deviations (`docs/STUDY2B_DEVIATIONS.md`): D1 arm High collected in a separate runs folder; D2 ceilings raised for two runs; D3 both claude-fable-5-2 runs paused on the provider's credit error and resumed; D4 ceiling of google/gemini-4-argon arm High raised; D5 google/gemini-4-argon arm High paused on transport failures and resumed; D6 google/gemini-4-argon arm High paused on the invalid-rate rule and resumed.
- Analysis outputs under `analysis_study2/S2B-2026/`: the unchanged Study 2 analysis per model and arm (tables, `summary.md`, `SCENARIO_TABLE.md`) and the reasoning contrast (`REASONING_CONTRAST.md`, `reasoning_contrast*.csv`, `reasoning_contrast.json`), from `study2b_analyse.py` and `study2b_reasoning_contrast.py`.
- Independent check: `docs/STUDY2B_INDEPENDENT_CHECK.md`, scripts in `tools/independent_check_s2b/` (from `STUDY2B_independent_check_scripts.zip`, sha256 recorded in `release_artifacts/`).
- Changes at the release merge (`docs/STUDY2B_MERGE_NOTES.md`): (1) at the last rung of the output-limit ladder the pause says that the limit rule is not met and the replacement rule applies; (2) the help of `--output-limit` prints the ladder from the configuration; (3) the protocol test checks protocol 1.3, the registered version; (4) the research budget is counted per model and arm; (5) the scenario table names the run in each heading; (6) the scripts of the independent check and the operations scripts enter as `tools/independent_check_s2b/` and `tools/ops_s2b/`, allowed by the runner's freeze check; (7) the launcher enters with the home path written as `~`. None changes a request, a record or a result.

### Interface (merged from branch ui-refresh)

- Interface redesign: navigation rail with step states and a run card, seven screens in the colours of the logo, plain-language progress, money and failure messages (docs/ui/UI_REDESIGN_SPEC.md version 3).
- Spending ceiling for paid runs from the interface: the run pauses by itself at 90 percent; cost from the usage each response returns and the model's price; unknown price disables paid runs.
- Every 1.0.0 report, chart and table in six Results tabs, each downloadable (charts PNG 300 dpi, SVG, PDF; tables Excel, CSV; reports PDF, Word, text, JSON); "Download all results"; the project bundle (`export_bundle.py`).
- Prompt sets: archived prompts are read only; edits go to `prompt_sets/<name>/`.
- Fix: the default folder for new runs is `runs/` (the old default `results/` is refused by the archive guard).
- Fix: the Study 1 runner sends sampling settings in the form the pinned Anthropic SDK accepts (through `study2_providers`), with an unchanged request body.
- The closed Studies 2 and 2b are read from the tracked record: the fifth screen, Studies, holds both (freeze, registration, run, registered results), with the ceilings in force where a recorded deviation raised them.
- Results views of Study 2 and Study 2b: the Results screen reads the sources Study 1 archive, Study 2 and Study 2b, in the tabs Overview, Accuracy, Emotions and errors, Statistics, Models and Reports; the registered scenario tables are shown word for word; the export scopes are `study1`, `latest-run`, `study2`, `study2b` and `all`.
- The Word report embeds the fonts Inter and Source Serif 4 (SIL OFL 1.1).
- Setup says how to get the Study 1 archive where it is not on the computer (results.zip of the release).
- Identity, academic context, AI disclosure, registrations and licences in `__about__.py`; the redaction check of the project bundle allows the frozen `prompts/study2/PROMPT_MANIFEST.json` by its registered sha256.

### Release merge and checks

- The three lines were merged into `main` in a repository outside any synced folder; the history is published unchanged.
- Freeze tests after the merge: a permanent identity test (prompts, data, the Study 1 manifest, the reference resampling method, the frozen report and sensitivity scripts, the prompt builder, the Study 1 configuration, both protocols); `docs/RELEASE_1.1.0_CODE_CHANGES.md` lists every code file changed since the Study 2 freeze with reason and effect, and a test fails on any unlisted change; the Study 1, Study 2 and Study 2b request bodies are byte-identical to their freeze tags (`tests/test_ui_request_body.py`, `tests/test_study2b_request_body.py`); a live run of each closed study id is refused (`tests/test_release_freeze.py`).
- One-command reproduction: `tests/test_release_reproduction.py` recomputes every registered table of S2-2026 and S2B-2026 from the records and compares it byte for byte with `analysis_study2/`.
- `analysis_study2/STUDY1_REPRODUCTION.md` prints the Study 1 permutation p as 0.00505, its exact value (was rounded to 0.0050); the JSON record is unchanged.
- `tools/build_public_package.py`: the public copy of a record package, with the home-folder prefix written as `~` in run manifests and event logs only and both SHA256 lists.
- Dependencies: openpyxl 3.1.5 and python-docx 1.2.0 (with et_xmlfile 2.0.0 and lxml 6.2.0) for the interface. `NOTICE` for the bundled font licences.
- From the advisor's clean-machine run of the second candidate (W1_009): the tracked-record test of the closed studies runs from a source archive without git (it lists the files from the disk).
- Bundle determinism, from 28 fresh builds on a Linux machine (W1_009): answers, tables, prompts and PNG charts are byte-identical; every SVG chart is equal to the sixth decimal of its numbers (two charts came in two forms one coordinate apart by 0.000001; cause not established). The determinism test checks exactly that; decision 14 of docs/ui/DECISIONS_LOG.md, docs/ui/UI_REPORT.md and two docstrings say so.
- After the final look-through (W2_005, merged in W1_008): the Study 2b reasoning values tables fit their card (pairs arm High / arm Low, the marks in one line under the table, also in the exported report); the run line of the scenario tables uses the interface's typeface.
- `CITATION.cff` is valid CFF 1.2.0 (checked with cffconvert 2.0.0): the top-level `year` is removed, the abstract names both studies, the author's affiliation is given; the citation of the interface takes its year from `date-released`, with unchanged text.
- `docs/EMOMETRIA_STUDY2_LAUNCH.md`, the launch notes of 28 November 2026, translated from Hebrew into English for the release (everything public is in English, PI decision of 29 November 2026); the Hebrew original stays in the history at tag `v1.1.0-rc5`.
- Review: a read-only review by Codex CLI of the candidate at `f1662a6` (`docs/CODEX_REVIEW_1.1.0.md`). Every real finding fixed in its own commit with a test where the tests had a gap: the archive guard by filesystem identity, study ids and the registered freeze, the freeze check on untracked files, tag names and data, the spending ceiling on retries and resumes, closed-study exports (metadata, raw answers, reasoning cards, scenario sections, prompts, file names, dates), packaging tools that refuse missing inputs and residual home paths, and stricter release tests. Left at first for the PI and then decided (W1_007): the missing-data gate of the reasoning contrast, the paid check of the default Study 1 model, the account figures; still open: the clean-machine report (`docs/CODEX_REVIEW_1.1.0_RESPONSE.md`).
- `study2b_reasoning_contrast.py` applies the registered missing-data gate of the within-arm analysis (Codex review 1.3); every reasoning output is unchanged.
- The Study 1 default model `claude-opus-4-6` sends the API version `2023-06-01` (`study2_config.STUDY1_ANTHROPIC_VERSIONS`, UI merge note line 53); checked on 13 December 2026 with one live call approved by the PI: HTTP 200, stop reason `end_turn`, a valid label, 103 input and 5 output tokens, 0.00064 USD. No Study 2 or Study 2b request changes.
- Documentation: README rewritten for 1.1.0; `docs/README.md`, a map of the documents; REPRODUCIBILITY, DATA_NOTICE and the external reproduction test cover Study 2b; CITATION 1.1.0 with the author's ORCID iD.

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

## 1.0.0: Initial public research release

- Initial Emometria research platform release accompanying the MBA dissertation
- Multi-model cross-cultural emotion-inference experimental pipeline
- Included analysis artefacts and dissertation-supporting outputs
- Documentation, reproducibility notes, and citation metadata
