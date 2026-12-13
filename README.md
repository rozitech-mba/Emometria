# Emometria

**Measuring cultural context effects on LLM emotion inference**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Research Software](https://img.shields.io/badge/research-software-lightgrey)](#)
[![Release v1.1.0](https://img.shields.io/badge/release-v1.1.0-orange)](CHANGELOG.md)
[![Study 2 preregistered](https://img.shields.io/badge/Study%202-preregistered%20OSF-blue)](https://doi.org/10.17605/OSF.IO/HETK3)

Emometria is a multi-model research platform for evaluating cultural-context effects on LLM emotion inference, built on the CuLEmo benchmark (Belay et al., 2025). It was built for a controlled, four-level comparison of how progressively richer cultural context affects the accuracy with which large language models infer the emotion a person from a given culture would feel in a described situation (Study 1, release 1.0.0). Release 1.1.0 adds Study 2, a preregistered experiment that separates the components of the Study 1 cultural prompt (see [Study 2](#study-2-component-separation-emometria-110)).

This repository is the public research release accompanying the MBA dissertation cited below. It is a research artefact, not a general-purpose library or product.

## Name meaning

Emometria — from "emotion" and the Greek *-metria* ("measurement") — reflecting the platform's purpose: the systematic measurement of emotion inference across cultural contexts.

## Research question

> Does richer cultural context improve AI emotion inference?

The experiment isolates a single manipulation — the depth of cultural contextualisation supplied to a model — and measures its effect on emotion-classification accuracy across six cultures and three models, holding the underlying items and decoding parameters fixed.

## What the platform does

- Presents each benchmark item to a model under four context conditions of increasing cultural richness.
- Routes requests to three models across two providers through a single, provider-agnostic execution path.
- Records every per-item prediction, with checkpointing and a validation layer, to a reproducible on-disk structure.
- Computes descriptive and inferential statistics over the collected predictions.
- Renders the figures and tables that support the dissertation's Chapter 4.

## Experimental design overview

| Axis | Levels |
| --- | --- |
| Cultures (6) | USA, Germany, UAE, Ethiopia, India, Mexico |
| Context conditions (4) | C1 No Context · C2 Country Label · C3 Cultural Prompt · C4 Cited Cultural Prompt |
| Models (3) | Claude Opus 4.6, GPT-4o, Gemini 3 Flash Preview |
| Items per culture | 400 (CuLEmo benchmark, Belay et al., 2025) |

The four conditions are:

- **C1 — No Context:** bare classification with no cultural information.
- **C2 — Country Label:** the CuLEmo-style framing "You live in {country}".
- **C3 — Cultural Prompt:** a culturally enriched system prompt (no citations).
- **C4 — Cited Cultural Prompt:** the same enriched prompt with inline academic citations.

Total classifications:

```
4 conditions × 6 cultures × 3 models × 400 items = 28,800 classifications
```

Decoding parameters are held fixed across all providers: `temperature = 0`, `max_tokens = 16`.

## Architecture pipeline

```mermaid
flowchart LR
    A[CuLEmo Benchmark] --> B[Six Cultural Contexts]
    B --> C[Four Context Conditions C1-C4]
    C --> D[Three LLMs]
    D --> E[Validation & Checkpointing]
    E --> F[Statistical Analysis]
    F --> G[Measured Accuracy Outputs]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the module inventory, storage model, and design rationale.

## Repository structure

```
emometria/
├── __about__.py                  Platform identity (name, version, author) — single source of truth
├── config.py                     Operational configuration (model, endpoints, decoding, pricing)
├── app.py                        Thin entry point of the desktop app; screens in `ui/`
├── ui/                           Desktop interface: navigation rail, seven screens, charts, reports, settings
├── export_bundle.py              Project bundle: raw answers, tables, charts, report, prompts, checksums
├── run_experiment.py             CLI runner — equivalent alternative execution path
├── analyse_results.py            Summary statistics and per-culture breakdowns
├── statistical_analysis.py       Inferential statistics (omnibus, contrasts, trend, effect sizes)
├── statistical_visualization.py  Figures derived from the inferential statistics
├── visualize_results.py          Descriptive figures (accuracy, confusion, severity)
├── compare_models.py             Cross-model comparison statistics and figures
├── build_dissertation_export.py  Builds the consolidated Chapter 4 export package
├── build_severity_analysis.py    Error-severity breakdown for Chapter 4
├── generate_dummy_results.py     Synthetic results for testing the analysis path (no API calls)
├── requirements.txt              Python dependencies (pinned); requirements.lock: full environment
├── requirements-ui.txt           The two interface dependencies (openpyxl, python-docx), also in requirements.txt
│
├── run_study2.py                 Study 2 runner (offline by default; live is paid and guarded)
├── study2_config.py              Study 2 models, roles, decoding, prices, ceilings
├── study2_providers.py           Request bodies and calls for Anthropic and OpenRouter
├── study2_guard.py               Study 1 archive identity check (study1_manifest.json)
├── prompt_audit.py               Sentence-unit audit and partition of the cultural profiles
├── build_study2_prompts.py       Builds the Study 2 conditions from the approved partition
├── study2_analysis.py            Study 2 analysis; Study 1 reproduction; synthetic validation
├── study2_report.py              One report per comparison
├── study2_figures.py             Black-and-white figures
├── study2_sensitivity.py         Minimum detectable effects from the Study 1 inputs
├── tools/                        Reference resampling, run report, result notes, packaging, pilot tools,
│                                 ui_screenshots.py (offscreen screenshots for review)
├── tests/                        Offline tests (network blocked)
│
├── prompts/study2/               Built Study 2 prompts, decisions, manifests, cue dose, boundary sentences
├── analysis_study2/              Study 1 reproduction, synthetic validation, S2-2026 tables and figures
├── release_artifacts/            Record of the independent-check package (the zip is a release asset)
│
├── data/                         CuLEmo benchmark items (English), 400 per culture (six files)
├── prompts/                      Cultural system prompts — cited and uncited variants per culture
│
├── dissertation_ch4_export/      Authoritative consolidated numbers, tables, and figures
├── primary_run_data/             Detailed records from the primary runs (see folder README)
│   ├── claude-opus-4-6/          Claude Opus 4.6 raw per-item classifications
│   └── dissertation_results/     Per-model derived figures and statistical reports
├── appendix_d_probe/             Exploratory next-generation-model probe (Appendix D, non-inferential)
│
└── docs/                         Architecture, experimental design, results overview, checklists
```

The folder `data/` files are named by source language (`english_eng.json`, `german_eng.json`, and so on); each maps to one culture (USA, Germany, UAE, Ethiopia, India, Mexico). The mapping is defined in [run_experiment.py](run_experiment.py).

## Quick start

The full experiment makes 28,800 model calls and costs roughly **USD 47** in API fees. Do not run it casually. To confirm your environment works, run a single smoke-test classification instead:

```bash
python run_experiment.py \
  --data-dir ./data \
  --prompts-dir ./prompts \
  --output-dir ./smoke_test \
  --culture german \
  --condition 3 \
  --max-items 1
```

This sends one item to Claude Opus 4.6 under condition C3 and writes the result to `./smoke_test/`. It requires a valid `ANTHROPIC_API_KEY` (see Configuration). Use `--dry-run` to exercise the pipeline without making any API call.

## Installation

Requires Python 3.10 or newer. `requirements.txt` pins the direct dependencies; `requirements.lock` records the full environment used for Study 2.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The desktop GUI depends on PySide6 (Qt for Python), which is installed by the command above.

## Configuration and API key setup

Emometria reads provider credentials from environment variables. Copy the example file and fill in your keys:

```bash
cp .env.example .env
```

```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

- **Claude Opus 4.6** is called through the native Anthropic SDK and uses `ANTHROPIC_API_KEY`.
- **GPT-4o** and **Gemini 3 Flash Preview** are both accessed through OpenRouter and use a single `OPENROUTER_API_KEY`.

The CLI runner also accepts `--api-key` directly. The desktop GUI stores keys via Qt `QSettings`, in the operating system's standard settings location **outside this repository** — keys are never written into the project tree. See [SECURITY.md](SECURITY.md).

## How to run or inspect the project

There are two equivalent execution paths that share the same core classification logic and produce identically index-ordered output:

- **Desktop GUI (authoritative):**
  ```bash
  python app.py
  ```
  Configure the provider, model, and API key in the interface, then run conditions and cultures interactively. This is the authoritative execution path.

  The window has a navigation rail with seven screens: Setup, Prompts, Run, Results, Study 2, Export and About. Choose how to start on the Setup screen (explore the published results, practice without spending, or a new paid run with a spending ceiling).

- **Download the whole project:** `python export_bundle.py --scope study1 --out <folder>` (scopes: `study1`, `latest-run`, `study2`, `all`). The zip holds the raw answers, every table (Excel and CSV), every chart (PNG, SVG, PDF), a report (PDF, Word), the prompts as sent, a run record and SHA-256 checksums.

- **Screenshots for review:** `python tools/ui_screenshots.py --results-dir <archive>` (offscreen; nothing is sent anywhere).

- **CLI runner (equivalent alternative):**
  ```bash
  python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./results --culture german --condition 3
  ```

To inspect the project without running any model calls, browse the included artefacts in `dissertation_ch4_export/` and `primary_run_data/` (see below), or generate synthetic results for testing the analysis scripts:

```bash
python generate_dummy_results.py
```

## Study 2: component separation (Emometria 1.1.0)

Study 2 asks which part of the Study 1 cultural prompt did the work. It separates the components of that prompt (cultural exposition and label cues) under one fixed wrapper and one fixed message role, on the same CuLEmo items. The design is fixed in [docs/STUDY2_PROTOCOL.md](docs/STUDY2_PROTOCOL.md) (version 1.2) and was preregistered on OSF before any research call: [https://osf.io/hetk3](https://osf.io/hetk3), DOI [10.17605/OSF.IO/HETK3](https://doi.org/10.17605/OSF.IO/HETK3) (registered text: [docs/STUDY2_PREREGISTRATION.md](docs/STUDY2_PREREGISTRATION.md)). The frozen settings are in [docs/STUDY2_FREEZE.md](docs/STUDY2_FREEZE.md) (code tag `v1.1.0-rc5`); every deviation after the freeze is in [docs/DEVIATIONS.md](docs/DEVIATIONS.md).

Conditions, all in the system message, with the Study 1 condition 3 user message:

| code | content |
|---|---|
| s2a | wrapper without country identification (anchor) |
| s2b | wrapper with country identification (matched base) |
| s2x | wrapper, bridges, cultural content without cues |
| s2l | wrapper, bridges, label cues without content |
| s2xl | wrapper, bridges, content and cues |
| s2m | the target's wrapper and bridges with another context's content (fixed rotation; five cue contexts) |
| s2h | the Study 1 uncited profile, byte for byte |

The USA (English) context has s2a, s2b and s2x only (a content check); the five cue contexts have all seven.

Models and roles (`study2_config.py`):

| role | model | decoding | what it carries |
|---|---|---|---|
| confirmatory | claude-sonnet-4-6, google/gemini-4-neon | temperature 0 (Neon reasons before answering at effort low; its reasoning cannot be switched off) | the primary family: five cue contexts, four contrasts (s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m), Bonferroni over four |
| continuity | anthropic/claude-opus-4.6 | the Study 1 decoding | the same contrasts, and s2h against its archived Study 1 C3 records (direct drift comparison) |
| generalisation | claude-sonnet-5-5 | provider default (no sampling parameter accepted) | the same contrasts, after a replicate-agreement table |

Secondary rows (continuity and generalisation models, anchors, mismatched content, wrapper rebuild, pooled exploratory) carry intervals only, never p-values, and are never merged with the primary family.

The research run `S2-2026` (28 to 30 November 2026) made 84,800 calls: 212 cells of 400 items, every cell complete, no missing item and no transport failure, 259.57 USD. Counts, cost, pauses and resumes: [docs/STUDY2_RUN_REPORT.md](docs/STUDY2_RUN_REPORT.md); invalid replies per model, context and condition: [docs/STUDY2_INVALID_REPLIES.md](docs/STUDY2_INVALID_REPLIES.md). Results: [analysis_study2/S2-2026/summary.md](analysis_study2/S2-2026/summary.md), [SCENARIO_TABLE.md](analysis_study2/S2-2026/SCENARIO_TABLE.md) (the competing scenarios of protocol Section 4.6, criterion by criterion, without a verdict), [DEVIATIONS_AND_VALIDITY.md](analysis_study2/S2-2026/DEVIATIONS_AND_VALIDITY.md), one report per comparison under `reports/` and black-and-white figures under `figures/`.

### Two modes

`run_study2.py` runs **offline** by default: it constructs no provider client, makes no network call and writes dry-run records only under `study2_runs/_dryrun/`. **Live** mode is paid and refuses to start without `--confirm-live`, `--confirm-study <study id>`, an approved `prompts/study2/decisions.yaml`, the freeze file with its tag an ancestor of the current commit and no code, prompt, data or requirements file changed since the tag, keys in `.env`, and `--budget-ceiling`. It pauses on 5 consecutive transport failures, more than 10 percent invalid replies among the first 50 of a cell, 90 percent of the ceiling, or a provider model string that differs from the one requested; it resumes only through the manifest-verified path (run the same command again). Every command is in [docs/STUDY2_RUNBOOK.md](docs/STUDY2_RUNBOOK.md).

Provenance. Each record stores the redacted request body, the raw response text before parsing, the finish reason, provider identifiers, usage as returned (including reasoning tokens where the provider reports them), timestamps, latency, retries, decoding, and the prompt, data and code hashes; fields a provider does not supply are null and listed in `missing_fields`. Each run has a manifest, an event log and a progress table (`PROGRESS.md`).

### Reproducing every table without an API call

- **Study 1.** With the manuscript's 72 result files under `results/` (not tracked in git; identity in `study1_manifest.json`, checked by `python study2_guard.py verify`), the Chapter 4 export is rebuilt and its tables are byte-identical to the committed ones (only the sub-second part of the run times in `run_metadata.csv` differs; the figures show the same numbers but are not byte-identical), and `python study2_analysis.py reproduce-study1 --check` reproduces the published estimates with the reference resampling method; see [REPRODUCIBILITY.md](REPRODUCIBILITY.md).
- **Study 2.** The raw records are not in git; they are in the independent-check package attached to the GitHub Release (`emometria_S2-2026_independent_check.zip`, sha256 in [release_artifacts/INDEPENDENT_CHECK.md](release_artifacts/INDEPENDENT_CHECK.md)). Unzip it at the repository root, then:

  ```bash
  python study2_analysis.py analyse --study-id S2-2026 --out-dir /tmp/s2check   # about one minute
  diff analysis_study2/S2-2026/summary.md /tmp/s2check/summary.md               # no output: identical
  python study2_report.py --study-id S2-2026                                    # per-comparison reports
  python study2_figures.py --tables analysis_study2/S2-2026                     # figures
  ```

### Running a new experiment

1. Pick a new study id (for example `S3-PILOT`); never reuse `S2-2026`.
2. Build or edit prompts with the audit tool and the builder (below), then run offline: `python run_study2.py --study-id S3-PILOT --run-id run-<date>-dry --model claude-sonnet-4-6 --provider anthropic --max-items 5`. It sends nothing and writes dry-run records and `PROGRESS.md` under `study2_runs/_dryrun/S3-PILOT/`; check them.
3. Freeze: tag the commit, record models, decoding and hashes in a freeze file, and (for confirmatory work) register before the first paid call.
4. Run live with `--mode live --confirm-live --confirm-study <id> --budget-ceiling <USD>`, then analyse with `study2_analysis.py analyse --study-id <id>`.

### The audit tool

`prompt_audit.py` splits a profile into sentence units and proposes a tag for each (content, cue, wrapper, bridge); it is a candidate finder and does not prove the absence of leakage. For Study 2 the PI decided every unit; the decisions, the boundary sentences, the cue dose and the agreement of two blind codings are in `prompts/study2/` and `docs/review/`. `build_study2_prompts.py` builds the conditions from the decisions and runs a post-build audit. See [docs/STUDY2_PROMPTS.md](docs/STUDY2_PROMPTS.md).

### The synthetic example

`python study2_analysis.py validate-synthetic` builds synthetic runs with known effects (main effects without interaction, an interaction, missing items), analyses them at the registered resampling counts and writes `analysis_study2/_synthetic_validation/EXPECTED_VS_COMPUTED.md`. `python generate_dummy_results.py` writes synthetic Study 1 result files for testing the Study 1 analysis scripts. Neither makes an API call.

Study 1 identity. `study1_manifest.json` holds the sha256 of the 72 archived result files, the 12 Study 1 prompt files, the six data files and the protocol. `python study2_guard.py verify` checks the tree against it; `run_experiment.py`, the GUI and the Study 2 runner refuse output folders inside the archive or `prompts/`.

Tests: `python -m pytest tests` (network access is blocked inside every test). The interface tests run offscreen: `QT_QPA_PLATFORM=offscreen python -m pytest tests/test_ui_*.py`.

## Reproducing available analyses

The included artefacts can be inspected directly, and several analyses can be regenerated from the data in this repository. Full reproducibility is **not** claimed — the original GPT-4o and Gemini raw per-item outputs are not in the release. See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for exactly what can and cannot be reproduced.

## Included artefacts — and what is not included

Included:

- **`dissertation_ch4_export/`** — the authoritative consolidated numbers: accuracy tables, effect sizes, statistical tests, error-severity tables, six figures, and a factual `analysis_summary.md`.
- **`primary_run_data/claude-opus-4-6/`** — the original Claude Opus 4.6 primary run, raw per-item classifications (6 cultures × 4 conditions = 24 files).
- **`primary_run_data/dissertation_results/`** — rendered figures and per-model statistical reports for all three original models, plus cross-model comparison figures.
- **`appendix_d_probe/`** — the exploratory, non-inferential probe on next-generation models reported in Appendix D (raw per-item classifications). This is not the primary experiment.
- **`data/`** and **`prompts/`** — the benchmark items and the cultural system prompts.

Not included (stated for transparency):

- The original **GPT-4o** and **Gemini 3 Flash Preview** raw per-item outputs are **not** in the release. Only their derived figures and statistical reports survive, under `primary_run_data/dissertation_results/`. The authoritative consolidated numbers for all three models are in `dissertation_ch4_export/`.

## Data provenance and CuLEmo attribution

Emometria uses the **CuLEmo benchmark (Belay et al., 2025)**. CuLEmo is a third-party benchmark and must be cited separately; Emometria does not claim ownership of it. Any included dataset-derived files are provided for research transparency only. See [DATA_NOTICE.md](DATA_NOTICE.md) for the attribution, citation placeholder, and the separation between platform code and benchmark data.

## Outputs and figures

The analysis pipeline produces, per model and in aggregate: grouped accuracy charts, marginal-gain heatmaps, ordered-trend plots, per-condition confusion matrices, forest plots of planned contrasts, effect-size charts, and error-severity compositions. The six consolidated Chapter 4 figures are in `dissertation_ch4_export/figures/`, with captions in `dissertation_ch4_export/figure_captions.txt`.

## Statistical analysis summary

The inferential framework comprises:

- **Cochran's Q** — omnibus test across the four conditions.
- **McNemar with Bonferroni correction** — pairwise adjacent-condition contrasts.
- **Page's L** — ordered-trend test across C1→C4.
- **Cohen's h** — effect size for accuracy differences.
- **Paired-bootstrap confidence intervals** — 10,000 resamples, random seed 42.

The dissertation provides the justification for, and interpretation of, these tests. This repository reports the numbers; it does not reproduce the dissertation's argument. See [docs/RESULTS_OVERVIEW.md](docs/RESULTS_OVERVIEW.md).

## Limitations

- Results are specific to the CuLEmo items, the six cultures, the four conditions, and the three models studied; they do not generalise to other benchmarks, cultures, or models without further work.
- The aggregate effect of added cultural context is small and non-monotonic, not a uniform improvement.
- Model outputs may drift as providers update models; exact reproduction depends on the availability of identical model snapshots.
- The original raw per-item outputs for two of the three models are not included (see above).
- Per-call latency, retry counts, and wall-clock timestamps were not persisted by the data-collection run and cannot be recovered.

## Ethical and academic use

Emometria supports transparent research and reproducibility. It measures emotion-inference accuracy on a fixed benchmark; it makes no claim about cultural universality, about how people from any culture "really" feel, or about the superiority of any model. Cultural prompts encode documented cultural dimensions for an experimental manipulation and should not be read as definitive cultural descriptions. If you use this work, cite both Emometria and the CuLEmo benchmark (Belay et al., 2025).

## Keywords

cross-cultural emotion inference · LLM evaluation · prompt context · computational social science · AI emotion recognition · cultural AI evaluation · research software · CuLEmo · statistical analysis

## Citation

If you use Emometria in academic work, please cite the software (see [CITATION.cff](CITATION.cff)), the associated dissertation, and the CuLEmo benchmark (Belay et al., 2025) separately.

Dissertation BibTeX:

```bibtex
@mastersthesis{qzamil2026emometria,
  author = {Qzamil, Rozi},
  title  = {Does Richer Cultural Context Improve AI Emotion Inference?
            A Multi-Model, Four-Level Comparison of Cultural
            Contextualisation Depth},
  school = {University of Cumbria / Robert Kennedy College},
  year   = {2026},
  type   = {MBA dissertation}
}
```

CuLEmo benchmark (cite separately):

```bibtex
@inproceedings{belay2025culemo,
  author    = {Belay, Tadesse Destaw and Ahmed, Ahmed Haj and
               Grissom II, Alvin and Ameer, Iqra and Sidorov, Grigori and
               Kolesnikova, Olga and Yimam, Seid Muhie},
  title     = {{CuLEmo}: Cultural Lenses on Emotion --- Benchmarking {LLMs}
               for Cross-Cultural Emotion Understanding},
  booktitle = {Proceedings of the 63rd Annual Meeting of the Association
               for Computational Linguistics (Volume 1: Long Papers)},
  pages     = {18894--18909},
  year      = {2025},
  address   = {Vienna, Austria},
  publisher = {Association for Computational Linguistics},
  doi       = {10.18653/v1/2025.acl-long.925}
}
```

See [DATA_NOTICE.md](DATA_NOTICE.md) for the CuLEmo licence terms; the CuLEmo sources state them inconsistently, and benchmark-derived materials keep their original terms.

## License

Emometria's code is released under the MIT License — see [LICENSE](LICENSE). Any included CuLEmo-derived data remains under its original terms; see [DATA_NOTICE.md](DATA_NOTICE.md).

The interface bundles the fonts Inter, Source Serif 4 and JetBrains Mono under the SIL Open Font Licence 1.1; their licence files are in `ui/fonts/`. The MIT licence of Emometria does not cover them. See [NOTICE](NOTICE).

## Authorship and acknowledgement

This platform was conceived, designed, architected, implemented, and operated by Rozi Qzamil, in support of the MBA dissertation cited above. Development used contemporary AI-assisted software-engineering tools (e.g., Claude Code within VS Code) consistent with current professional engineering practice; all research design, methodological decisions, statistical analysis, and interpretation are the author's own.

---

**Maintainer:** Rozi Qzamil
**Repository:** https://github.com/rozitech-mba/emometria
