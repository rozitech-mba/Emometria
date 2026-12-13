# Contributing

Thank you for your interest in Emometria.

Please read this first: **Emometria is a research artefact, not an actively maintained product.** It was built for an MBA dissertation (Study 1) and extended in version 1.1.0 with two preregistered studies (Study 2 and Study 2b) and a new desktop interface. The released code, data, records and results are a fixed record of that work. Contributions are welcome in a specific and limited sense, described below.

## What is welcome

Contributions that improve the transparency and usefulness of the release, via **issues**, are welcome:

- Reproducibility problems: for example, an analysis script that does not run on a clean environment, or a table that does not reproduce from the records.
- Documentation corrections and clarifications.
- Analysis or visualisation improvements that do not alter the reported results.

Please use the issue templates where they apply (see [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/)).

## What must not change

- **Do not change historical experimental results.** The raw per-item data, the records of Study 2 and Study 2b, the derived statistics, the registered tables, the figures and the dissertation exports are a fixed scientific record. Pull requests that alter results, statistical outputs or figures will not be accepted.
- **Preserve methodological transparency.** Any documentation or tooling change should keep the distinction between the authoritative consolidated numbers of Study 1 (`dissertation_ch4_export/`), the primary run data (`primary_run_data/`), the exploratory probe (`appendix_d_probe/`) and the registered analyses of Study 2 and Study 2b (`analysis_study2/`) clear and honest.

## How contributions are handled

- **Pull requests are not actively reviewed.** Because this is a completed research release, there is no active review or release cadence. Opening an issue is the most reliable way to have something noticed.
- **For substantial extensions** (new models, new cultural contexts, new conditions, or anything that builds on this work as a starting point for new research), please contact the author rather than submitting a large pull request. A new study takes its own study id, freeze and, for confirmatory work, a registration (`README.md`, "Running a new experiment").

## Maintainer

Rozi Qzamil: https://github.com/rozitech-mba/Emometria
