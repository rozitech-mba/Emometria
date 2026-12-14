# Open-source release checklist

This checklist records the release of version 1.0.0 as it was prepared, and that is its purpose. In version 1.1.0 two of its open items were done (dependencies pinned in `requirements.txt` and `requirements.lock`; the full CuLEmo citation in `DATA_NOTICE.md`); the release of 1.1.0 is described in `CHANGELOG.md` and `release_artifacts/RELEASE_NOTES_v1.1.0.md`.

This checklist records the public-presentation layer prepared for the Emometria v1.0.0 research release. It documents what has been added around the platform; it does not alter the platform's scientific behaviour.

## Prepared for this release

- [x] **README.md**: title, description, name meaning, research question, experimental design, architecture pipeline (Mermaid), repository structure, quick start, installation, configuration, run instructions, artefacts and exclusions, data provenance, statistical summary, limitations, ethical-use note, citation, licence, authorship.
- [x] **LICENSE**: MIT License, "Copyright (c) 2026 Rozi Qzamil", with a note that CuLEmo-derived data remains under its original terms.
- [x] **CITATION.cff**: software citation metadata (version 1.0.0, MIT, repository), with a dissertation reference. No DOI invented.
- [x] **DATA_NOTICE.md**: CuLEmo attribution, separation of platform code from benchmark data, citation placeholder (no invented DOI).
- [x] **REPRODUCIBILITY.md**: honest account of what can and cannot be reproduced, cost (~USD 47) and runtime, workflow, artefact inspection, primary-vs-probe distinction, drift note.
- [x] **.env.example**: placeholder credentials (`ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`), reflecting that OpenRouter covers both GPT-4o and Gemini.
- [x] **.gitignore**: Python/research ignore rules; research artefacts intentionally retained.
- [x] **requirements.txt**: reviewed against actual imports; complete and unchanged.
- [x] **SECURITY.md**: key-handling guidance; private reporting; research-platform scope.
- [x] **CONTRIBUTING.md**: research-artefact contribution policy; results must not change.
- [x] **CHANGELOG.md**: single 1.0.0 initial-release entry.
- [x] **docs/ARCHITECTURE.md**: pipeline, design principles, module inventory, storage model, validation, configuration, limitations.
- [x] **docs/EXPERIMENTAL_DESIGN.md**: cultures, conditions, models, prompt construction, rationale.
- [x] **docs/RESULTS_OVERVIEW.md**: careful factual results summary.
- [x] **docs/OPEN_SOURCE_RELEASE_CHECKLIST.md**: this file.
- [x] **.github/ISSUE_TEMPLATE/reproducibility.md**: reproducibility issue template.
- [x] **Repository-structure documentation**: documented in README and ARCHITECTURE; existing folder READMEs (`primary_run_data/`, `appendix_d_probe/`) retained.
- [x] **Secrets scan**: confirmation pass found no committed keys, tokens, private absolute paths, or stray cache/temporary files. Credentials are read only from environment variables, CLI arguments, or GUI `QSettings`.

## Consistency guarantees

- [x] All documents match `__about__.py`: name **Emometria**, version **1.0.0**, author **Rozi Qzamil**, the description verbatim, and the CuLEmo benchmark credit.
- [x] No invented DOIs anywhere.
- [x] Emometria described as a research **platform**, never a "framework" or "toolkit"; CuLEmo described only as the benchmark.
- [x] British English throughout the documentation; no hype vocabulary; no emoji in headings or body.

## Remaining optional improvements

These are not required for the release and are left to the author's discretion:

- [x] **Archive a release on Zenodo** to obtain a citable DOI, then add the DOI badge and update `CITATION.cff` and `DATA_NOTICE.md` with the real identifiers. Done for 1.1.0 (14 December 2026): DOI 10.5281/zenodo.25173346 (this version), 10.5281/zenodo.25173345 (all versions).
- [ ] **Tag a GitHub release** `v1.0.0` matching `__about__.py`.
- [x] **Add the authoritative CuLEmo citation** (full bibliographic details and DOI) once confirmed from the original source, replacing the placeholder in `DATA_NOTICE.md`. Done: `CITATION.cff` carries the ACL 2025 citation with DOI 10.18653/v1/2025.acl-long.925, and `DATA_NOTICE.md` the same citation.
- [ ] **Pin dependency versions** in `requirements.txt` if exact-environment reproduction becomes a priority.
- [ ] **Add a CI smoke check** that imports the modules and runs `generate_dummy_results.py` through the analysis path, if the repository becomes actively maintained.
