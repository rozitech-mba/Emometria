# Emometria 1.1.0: Study 2, Study 2b and the new interface

Released 14 December 2026.

Software DOI: [10.5281/zenodo.25173346](https://doi.org/10.5281/zenodo.25173346) (this version); [10.5281/zenodo.25173345](https://doi.org/10.5281/zenodo.25173345) (all versions).

Emometria 1.1.0 adds two preregistered studies on the CuLEmo items and a new desktop interface. Nothing in Study 1, its data or its reported numbers changes.

- **Study 2** separates the components of the Study 1 cultural prompt (cultural exposition and label cues) under one fixed wrapper. Registered on OSF before the first research call: https://osf.io/hetk3, DOI [10.17605/OSF.IO/HETK3](https://doi.org/10.17605/OSF.IO/HETK3) (28 November 2026). Research run S2-2026: four models in three roles, 212 cells of 400 items, 84,800 calls, no missing item, 259.57 USD (`docs/STUDY2_RUN_REPORT.md`).
- **Study 2b** runs the same separation for three flagship models (claude-fable-5-2, openai/gpt-6.2-astra, google/gemini-4-argon) at two reasoning levels. Registered on OSF before the first research call: https://osf.io/nxra9, DOI [10.17605/OSF.IO/NXRA9](https://doi.org/10.17605/OSF.IO/NXRA9) (29 November 2026). Research run S2B-2026: six runs of 23,200 calls each (139,200 calls), no missing item; 835.05 USD counted by the runner for the six runs; for the four OpenRouter runs the provider billed 859.23 USD against 574.50 USD counted by the runner; the billed cost of the two Anthropic runs was not recorded (`docs/STUDY2B_RUN_REPORT.md`).
- **The desktop interface** has a navigation rail with seven screens (Setup, Prompts, Run, Results, Studies, Export, About), three ways to start (explore the published results offline, a practice run that sends nothing, a new paid run with a spending ceiling), every 1.0.0 report, chart and table in downloadable form, and a project bundle. The Studies screen shows Study 2 and Study 2b, closed, from the tracked records; the Results screen reads the Study 1 archive, Study 2 and Study 2b; the Word report embeds its fonts.

## What is in this release

- The analysis of both studies (`analysis_study2/S2-2026/`, `analysis_study2/S2B-2026/`): the registered tables, summaries and scenario tables (criterion by criterion, without a verdict), the Study 2b reasoning contrast, and the deviations next to the results they could affect (`docs/DEVIATIONS.md`, `docs/STUDY2B_DEVIATIONS.md`).
- An independent recomputation of each study from its raw records, carried out by the AI advisor of the investigator, as each report states (`docs/STUDY2_INDEPENDENT_CHECK.md`, `docs/STUDY2B_INDEPENDENT_CHECK.md`).
- A clean-machine reproduction of this release (docs/CLEAN_MACHINE_REPRODUCTION.md): on Linux, from the four release files, without a key: every compared table byte for byte, the one-command check passed, the whole suite 522 passed, 26 skipped (they need the git history or a case-insensitive file system), none failed.
- Reproduction without any API call: every Study 1, Study 2 and Study 2b table is rebuilt from the stored records; `python -m pytest tests/test_release_reproduction.py` recomputes the registered tables of both studies and compares them byte for byte (`README.md`, `REPRODUCIBILITY.md`).
- The runner `run_study2.py` (offline by default; live mode paid and guarded by confirmation flags, a freeze check and a spending ceiling); the closed studies cannot collect again on this code.
- New Study 1 runs (`python app.py`, `run_experiment.py`) send the request body of 1.0.0, with the API-version header `2023-06-01` for `claude-sonnet-4-6` and for the default model `claude-opus-4-6`; the default model was checked with one live call approved by the PI on 13 December 2026 (`REPRODUCIBILITY.md`, A new Study 1 run).
- Every code change since the Study 2 freeze, with its reason and its effect on any result: `docs/RELEASE_1.1.0_CODE_CHANGES.md`. Full list of changes: `CHANGELOG.md`.

## Assets

| file | what | size (bytes) | sha256 |
|---|---|---|---|
| `emometria_S2-2026_independent_check_public.zip` | Study 2 records (requests redacted) and analysis. Public copy of the private record package `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e`: the home-folder prefix is written as `~` in `run_manifest.json` and `events.jsonl` only, every other file byte for byte; carries `SHA256SUMS.txt` (public files) and `SHA256SUMS_private.txt` (the private package) | 20,544,844 | `535b1b77297a0fc37c0a117087a727f1257b1caddb4004f77f61b13de53e3904` |
| `emometria_S2B-2026_independent_check.zip` | Study 2b records, run report, deviations and analysis, with `SHA256SUMS.txt` (the record package as built) | 31,474,519 | `a563fd9ef462c00942cfee22aa46f9cc109cec16d308678b7d34a1c2a6e34cc9` |
| `results.zip` | the 72 Study 1 result files and nothing else (not in git), identity in `study1_manifest.json`; deterministic (`tools/build_results_zip.py`) | 992,392 | `cafe33a88c5d6c467c12985ee2419a720624926bef452e22b220e3e4ddea987f` |
| `emometria_S2-2026_analysis_tables.zip` | `analysis_study2/S2-2026/` at tag `v1.1.0-s2` (archived from `e4842a5`, whose `analysis_study2/S2-2026/` tree is the same) | 1,360,663 | `3ffe97d6ad814f463213177adcc90d225c60d125b169ef7cbe1fa394b02ef3d1` |
| `emometria_S2B-2026_analysis_tables.zip` | `analysis_study2/S2B-2026/` at tag `v1.1.0-s2b` (`git archive`; the same tree on `main`) | 232,863 | `890811bd7a65a08a234da1d1532e060830637f618f0596cbba820429d05ad870` |
| `STUDY2B_independent_check_scripts.zip` | scripts and tables of the Study 2b independent check | 30,037 | `11e3f83ffdb1ac1fed14d432787162151b2c14c3dada8353076b9eb6e87c3029` |
| `Emometria_Results_Study2_Study2b.pdf` | presentation: the design and the results of Study 2 and Study 2b (CC BY 4.0) | 2,642,808 | `dc2a764e534921a4ebba9142c6dd28d4f6af526ab423b5393b73a41a6741598d` |
| `Emometria_System_Overview.pdf` | presentation of the application (CC BY 4.0) | 8,873,838 | `e569af6ed22aba6a63effbed733ec1c692378d92e476d9b7edbd746d41cf51bd` |
| source archive of tag `v1.1.0` (`Source code (zip)` below) | made by GitHub from the tag; every file is byte for byte equal to the tag (865 files); size and sha256 as downloaded on 14 December 2026 | 22,167,497 | `be539b1ce51bb5d88c04937ffc95224276941b03b6b5681a5401e0477de89e89` |

Each of the eight files above was scanned before publication for the home-folder path, the user name of the collecting machine, key patterns and the exact key values used in the runs: no hit. The two presentations were scanned in their text (`pdftotext`) and their metadata in the same way: no hit.

## Added after the release

| file | what | size (bytes) | sha256 |
|---|---|---|---|
| `Emometria_Results_Study2_Study2b_v4.pdf` | version 4 of the results presentation (14 December 2026); version 3 above stays as published | 2,734,045 | `99edc8421982c519c91b74d1aec355fba8d25754e8b9a817e2dde7f8e8f51371` |

Version 4 differs from version 3 in three places. The title of slide 10 said that no cue contrast is positive in Ethiopia, India and Mexico; of the 48 cue contrasts there, five point estimates are positive and none of them is below 0.05, so the title now says that no cue contrast is significantly positive. Slide 7 now states which label the cues of each context point to. A new slide 14 shows, for label cues alone, accuracy next to balanced accuracy and macro-F1, the two registered measures of redistribution: balanced accuracy is lower in 38 of 40 comparisons, while macro-F1 is higher in Germany and lower in most other comparisons. These counts are descriptive and not a new test. No table, record or number of the release changed. The file was scanned in the same way as the other files: no hit.

## Data and licences

CuLEmo-derived materials (the items and the gold labels, including those inside the records and in `results.zip`) remain under their original authors' terms and attribution (Belay et al., 2025) and are not relicensed under MIT; the CuLEmo licence statements are reproduced as found in `DATA_NOTICE.md`, which goes with the data. Emometria code is MIT. The interface fonts are under the SIL Open Font Licence 1.1 (`NOTICE`).

## Author

Rozi Qzamil, Independent Researcher, Cascais, Portugal. ORCID 0009-0008-0747-8660. How AI systems took part is stated in both registrations and quoted in `README.md`.
