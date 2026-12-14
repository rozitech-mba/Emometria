# Emometria

<p align="center"><img src="ui/assets/emometria_logo.png" alt="Emometria logo" width="320"></p>

**Measuring cultural context effects on LLM emotion inference**

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Release v1.1.0](https://img.shields.io/badge/release-v1.1.0-orange)](CHANGELOG.md)
[![Study 2 preregistered](https://img.shields.io/badge/Study%202-preregistered%20OSF-blue)](https://doi.org/10.17605/OSF.IO/HETK3)
[![Study 2b preregistered](https://img.shields.io/badge/Study%202b-preregistered%20OSF-blue)](https://doi.org/10.17605/OSF.IO/NXRA9)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25173345.svg)](https://doi.org/10.5281/zenodo.25173345)

Emometria is a research platform for measuring how the cultural context given to a large language model changes the emotion it infers for a person in a given cultural context in a described situation. It is built on the CuLEmo benchmark (Belay et al., 2025): 400 situations for each of six cultural contexts, each with a gold emotion label from six classes (anger, fear, sadness, joy, guilt, neutral). It runs the experiments, keeps a provenance record of every call, and rebuilds every reported table from the stored records without calling a model. Version 1.1.0 holds three studies and a desktop application. It is a research record, not a general-purpose library.

## The research

| study | question | status | size | registration |
|---|---|---|---|---|
| Study 1 (MBA dissertation) | Does richer cultural context improve AI emotion inference? Four context conditions (C1 no context, C2 country label, C3 cultural prompt, C4 cited cultural prompt), six cultural contexts, three models (Claude Opus 4.6, GPT-4o, Gemini 3 Flash Preview) | complete; published with Emometria 1.0.0 | 28,800 classifications (4 conditions x 6 cultural contexts x 3 models x 400 items) | not preregistered |
| Study 2 | Which component of the Study 1 cultural prompt changes accuracy: the cultural exposition, the label cues, or both? Seven conditions under one fixed wrapper and one message role (protocol 1.2) | complete: registered 28 November 2026, collected 28 to 30 November 2026, analysed, independently checked | 84,800 calls in 212 cells of 400 items, four models in three roles, 259.57 USD ([docs/STUDY2_RUN_REPORT.md](docs/STUDY2_RUN_REPORT.md)) | OSF, [DOI 10.17605/OSF.IO/HETK3](https://doi.org/10.17605/OSF.IO/HETK3) |
| Study 2b | The same component separation for three flagship models (claude-fable-5-2, openai/gpt-6.2-astra, google/gemini-4-argon) at two reasoning levels, Low and High (protocol 1.3) | complete: registered 29 November 2026, collected 30 November to 8 December 2026, analysed, independently checked | six runs of 23,200 calls each (139,200 calls); 835.05 USD counted by the runner for the six runs; for the four OpenRouter runs the provider billed 859.23 USD against 574.50 USD counted by the runner; the billed cost of the two Anthropic runs was not recorded ([docs/STUDY2B_RUN_REPORT.md](docs/STUDY2B_RUN_REPORT.md)) | OSF, [DOI 10.17605/OSF.IO/NXRA9](https://doi.org/10.17605/OSF.IO/NXRA9) |

Where each result, deviation and check is:

- **Study 1**: the consolidated numbers, tables and figures of Chapter 4 are in [dissertation_ch4_export/](dissertation_ch4_export/) ([analysis_summary.md](dissertation_ch4_export/analysis_summary.md)); the raw per-item outputs of all three models are the release asset `results.zip` (see [Getting the Study 1 archive](#getting-the-study-1-archive)); the Claude Opus 4.6 raw outputs are also in [primary_run_data/claude-opus-4-6/](primary_run_data/claude-opus-4-6/); the reference reproduction of the published estimates is [analysis_study2/STUDY1_REPRODUCTION.md](analysis_study2/STUDY1_REPRODUCTION.md). An exploratory probe of newer models (Appendix D, not inferential) is in [appendix_d_probe/](appendix_d_probe/).
- **Study 2**: protocol [docs/STUDY2_PROTOCOL.md](docs/STUDY2_PROTOCOL.md); registered text [docs/STUDY2_PREREGISTRATION.md](docs/STUDY2_PREREGISTRATION.md); frozen settings [docs/STUDY2_FREEZE.md](docs/STUDY2_FREEZE.md); results [analysis_study2/S2-2026/summary.md](analysis_study2/S2-2026/summary.md) and [SCENARIO_TABLE.md](analysis_study2/S2-2026/SCENARIO_TABLE.md); deviations [docs/DEVIATIONS.md](docs/DEVIATIONS.md), shown next to the results they could affect in [DEVIATIONS_AND_VALIDITY.md](analysis_study2/S2-2026/DEVIATIONS_AND_VALIDITY.md); invalid replies [docs/STUDY2_INVALID_REPLIES.md](docs/STUDY2_INVALID_REPLIES.md); independent check [docs/STUDY2_INDEPENDENT_CHECK.md](docs/STUDY2_INDEPENDENT_CHECK.md).
- **Study 2b**: protocol [docs/STUDY2B_PROTOCOL.md](docs/STUDY2B_PROTOCOL.md); registered text [docs/STUDY2B_PREREGISTRATION.md](docs/STUDY2B_PREREGISTRATION.md); frozen settings [docs/STUDY2B_FREEZE.md](docs/STUDY2B_FREEZE.md); results [analysis_study2/S2B-2026/summary.md](analysis_study2/S2B-2026/summary.md), [SCENARIO_TABLE.md](analysis_study2/S2B-2026/SCENARIO_TABLE.md) and the reasoning contrast [REASONING_CONTRAST.md](analysis_study2/S2B-2026/REASONING_CONTRAST.md); deviations D1 to D6 [docs/STUDY2B_DEVIATIONS.md](docs/STUDY2B_DEVIATIONS.md); run report [docs/STUDY2B_RUN_REPORT.md](docs/STUDY2B_RUN_REPORT.md); invalid replies [docs/STUDY2B_INVALID_REPLIES.md](docs/STUDY2B_INVALID_REPLIES.md); independent check [docs/STUDY2B_INDEPENDENT_CHECK.md](docs/STUDY2B_INDEPENDENT_CHECK.md).

This README gives no result figure. A visual summary of the design and the results of Study 2 and Study 2b is the presentation Emometria_Results_Study2_Study2b_v4.pdf (version 4 of 14 December 2026; version 3, Emometria_Results_Study2_Study2b.pdf, stays as published), and the application is presented in Emometria_System_Overview.pdf; both are assets of the release (CC BY 4.0). The registered tables and summaries named above are the record of the results; the scenario tables state, criterion by criterion, which competing scenario the observed numbers match, without a verdict.

A map of every document in [docs/](docs/) is in [docs/README.md](docs/README.md).

## Three ways to start

The desktop application offers the same three choices on its Setup screen.

1. **Explore the published results (free, offline).** Open the archived predictions and rebuild every table and figure. No key and no network call. Needs the Study 1 archive (below).
2. **A practice run that sends nothing (free).** A dry run: every screen and every file works, no request leaves the computer. In the terminal: `python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs/practice --culture german --condition 3 --max-items 1 --dry-run`. Keep practice and paid runs in separate output folders: the runner refuses to continue a practice file with paid calls, or a paid file with a dry run.
3. **A new paid run with a spending ceiling.** Real requests to a model, from the desktop application or `run_study2.py`. You set a ceiling first; the run pauses by itself at 90 percent of it. Cost is computed from the usage each response returns and the model's price; a model without a known price cannot be run live. See [Running a new experiment](#running-a-new-experiment).

## Installation

Emometria 1.1.0 was built and tested with Python 3.12 (3.12.13). Developed on macOS. The clean-machine reproduction of this release ran on Linux (docs/CLEAN_MACHINE_REPRODUCTION.md). `requirements.lock` holds the full environment of the release; `requirements.txt` the pinned direct dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.lock
```

The desktop application uses PySide6 (Qt for Python), installed by the command above.

### Getting the Study 1 archive

The 72 raw result files of Study 1 (three models x six cultural contexts x four conditions) are not in git. They are the asset `results.zip` of the release v1.1.0 (https://github.com/rozitech-mba/Emometria/releases/tag/v1.1.0; 992,392 bytes, sha256 `cafe33a88c5d6c467c12985ee2419a720624926bef452e22b220e3e4ddea987f`). Unzip it at the repository root so that the files are in `results/`, then check them against the identity manifest:

```bash
unzip results.zip                  # creates results/ with the 72 files
python study2_guard.py verify      # every hash must match study1_manifest.json
```

The archive is read only: every runner and the desktop application refuse to write into `results/`, `primary_run_data/`, `appendix_d_probe/`, `dissertation_ch4_export/` and `prompts/`.

## The desktop application

```bash
python app.py
```

The window has a navigation rail with seven screens: Setup, Prompts, Run, Results, Studies, Export and About. The tests of the interface run offscreen: `QT_QPA_PLATFORM=offscreen python -m pytest tests/test_ui_*.py`.

- **Setup.** API keys (each with its own Test button; keys stay on this computer, outside the repository) and the choice of how to start. Where the Study 1 archive is not on the computer, the screen says how to get it (results.zip of the release).
- **Prompts.** Every sentence of the system prompts of the chosen condition and cultural context. Archived prompts are read only; edits are saved as a prompt set under `prompt_sets/<name>/`.
- **Run.** One main action (Run, Pause run, Resume) next to Stop, progress in plain language, the cost so far against the spending ceiling.
- **Results.** The sources are the Study 1 archive, Study 2, Study 2b and each run folder. Every report, chart and table of version 1.0.0 in six tabs (Overview, Accuracy, Emotions and errors, Statistics, Models, Reports), and the registered tables of Study 2 and Study 2b (their scenario tables word for word), each downloadable: charts as PNG at 300 dpi, SVG and PDF; tables as Excel and CSV; reports as PDF, Word, text and JSON. Bars of plain accuracy state the number of items and carry no interval in 1.1.0, because the frozen reference method gives intervals for contrasts only.
- **Studies.** Study 2 and Study 2b, both closed, read from the tracked records: freeze, registration, the run (with the ceilings in force, including those raised by a recorded deviation) and the registered results. Read only: no control on this screen starts or changes a run.
- **Export.** The project bundle: the raw answers, every table, every chart, a report, the prompts as sent, a run record and SHA-256 checksums. In the terminal: `python export_bundle.py --scope study1 --out <folder>` (scopes `study1`, `latest-run`, `study2`, `study2b`, `all`).
- **About.** Identity, version, citation, registrations and licences.

![The Setup screen: keys and the three ways to start](docs/ui/screenshots/readme_setup.png)

![The Results screen: the overview of the Study 1 archive](docs/ui/screenshots/readme_results_overview.png)

![The Studies screen, Study 2b: code frozen, registered before the run, research run complete](docs/ui/screenshots/readme_studies.png)

Screenshots for review are made offscreen with `python tools/ui_screenshots.py --results-dir <archive>`; nothing is sent anywhere.

The figure files written by the version 1.0.0 scripts (`visualize_results.py`, `statistical_visualization.py`, `compare_models.py`) are kept as the historical figures of the dissertation, unchanged, as is `statistical_analysis.py`, so that they reproduce the outputs of the dissertation.

## Reproducing every table without an API call

Full detail, hashes and tags: [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

**Study 1.** With `results/` in place (above):

```bash
python study2_guard.py verify                      # the archive matches study1_manifest.json
python study2_analysis.py reproduce-study1 --check # the published estimates with the reference resampling method
( mkdir -p /tmp/emometria_repro && cd /tmp/emometria_repro && ln -s <repository>/results results
  PYTHONPATH=<repository> python <repository>/build_dissertation_export.py
  PYTHONPATH=<repository> python <repository>/build_severity_analysis.py
  diff -r -x run_metadata.csv <repository>/dissertation_ch4_export ./dissertation_ch4_export )
```

The parentheses keep the `cd` inside a subshell, so the next command starts at the repository root again. The Chapter 4 tables are rebuilt byte for byte; the figures show the same numbers but are not byte-identical (plotting library version). `run_metadata.csv` is left out of the comparison: the script takes the run start and end times from file modification times, and every file of `results.zip` carries the same fixed timestamp (so that the zip rebuilds byte for byte), so the rebuilt run windows have zero length. The original run times are those of the tracked `dissertation_ch4_export/run_metadata.csv` (three windows on 22 May).

**Study 2 and Study 2b.** The raw records are not in git; they are the record packages attached to the release. From the Study 2 package take only its records, so that the tracked tables you compare with stay as they are: `unzip emometria_S2-2026_independent_check_public.zip 'study2_runs/*'` puts them in `study2_runs/S2-2026/`. Unzip the Study 2b package whole at the repository root: `unzip emometria_S2B-2026_independent_check.zip` puts its records in `emometria_S2B-2026_independent_check/records/S2B-2026/` (it touches no tracked file). Then one command recomputes every registered table of both studies from the records and compares it byte for byte with `analysis_study2/`:

```bash
python -m pytest tests/test_release_reproduction.py     # three to seven minutes, depending on the computer; skipped with a message if the records are absent
```

Or step by step:

```bash
python study2_analysis.py analyse --study-id S2-2026 --out-dir /tmp/s2check
diff analysis_study2/S2-2026/summary.md /tmp/s2check/summary.md
python study2b_analyse.py --study-id S2B-2026 --runs-root emometria_S2B-2026_independent_check/records --out-dir /tmp/s2bcheck
python study2b_reasoning_contrast.py --study-id S2B-2026 --runs-root emometria_S2B-2026_independent_check/records --out-dir /tmp/s2bcheck
diff analysis_study2/S2B-2026/summary.md /tmp/s2bcheck/summary.md
```

The one expected difference is in `SCENARIO_TABLE.md`: since this release its group headings name the run (`## <model> (<role>, run <run id>)`); every number is equal.

## Running a new experiment

- **Keys.** Copy `.env.example` to `.env` and fill in `ANTHROPIC_API_KEY` (Anthropic models) and `OPENROUTER_API_KEY` (models through OpenRouter). Never put a key on the command line or in a file under git. The desktop application keeps its keys in the operating system's settings store, outside the repository.
- **Cost.** Every live run of the desktop application and of `run_study2.py` needs a spending ceiling and pauses at 90 percent of it. The Study 1 command-line runner `run_experiment.py` has no ceiling: limit its calls with `--max-items`. For scale: the full Study 1 cost roughly 47 USD, as recorded for version 1.0.0; the Study 2 research run 259.57 USD ([docs/STUDY2_RUN_REPORT.md](docs/STUDY2_RUN_REPORT.md)); the Study 2b research run 835.05 USD counted by the runner for the six runs, while the provider billed 859.23 USD for the four OpenRouter runs against 574.50 USD counted by the runner for those four, and the billed cost of the two Anthropic runs was not recorded ([docs/STUDY2B_RUN_REPORT.md](docs/STUDY2B_RUN_REPORT.md)).
- **The archive guard.** The desktop application writes new runs to `runs/`; `run_experiment.py` writes to the folder named with `--output-dir` (for example `./runs`); `run_study2.py` writes to `study2_runs/<study id>/`. Every writer refuses the archive folders listed above.
- **The freeze rule.** `run_study2.py` runs offline by default (no client, no network, dry-run records only). Live mode refuses to start without `--confirm-live`, `--confirm-study <study id>`, an approved partition, keys in `.env`, a budget ceiling, and a freeze: the study's freeze file names a code tag that must be in the history, with no code, prompt, data or requirements file changed since. Studies 2 and 2b are closed: their study ids, in any spelling, are refused on the release code (tested). Live mode refuses a study id without a registered freeze file, so a new study needs its own study id, freeze file and tag in the code (and, for confirmatory work, a registration) before its first paid call. Every command is in [docs/STUDY2_RUNBOOK.md](docs/STUDY2_RUNBOOK.md); the audit tool for building new prompt conditions is `prompt_audit.py` ([docs/STUDY2_PROMPTS.md](docs/STUDY2_PROMPTS.md)).

## Repository layout

```
emometria/
├── __about__.py                  Platform identity (name, version, author)
├── app.py                        Thin entry point of the desktop app; screens in ui/
├── ui/                           Desktop interface: screens, widgets, charts, reports, settings, run engine
├── export_bundle.py              Project bundle
├── config.py                     Study 1 configuration (default model, endpoints, decoding, prices)
├── run_experiment.py             Study 1 runner (command line)
├── analyse_results.py, statistical_analysis.py, statistical_visualization.py,
│   visualize_results.py, compare_models.py, build_dissertation_export.py,
│   build_severity_analysis.py    Study 1 analysis and the Chapter 4 export (version 1.0.0, unchanged)
├── generate_dummy_results.py     Synthetic Study 1 results for testing the analysis (no API call)
├── run_study2.py                 Study 2 and Study 2b runner (offline by default; live is paid and guarded)
├── study2_config.py              Models, roles, decoding, prices of Study 2 and Study 2b
├── study2_providers.py           Request bodies and calls for Anthropic and OpenRouter
├── study2_guard.py, study2b_guard.py   Archive identity and the Study 2b rules
├── prompt_audit.py, build_study2_prompts.py   Partition audit and the builder of the Study 2 conditions
├── study2_analysis.py, study2_report.py, study2_figures.py, study2_sensitivity.py   Study 2 analysis
├── study2b_analyse.py, study2b_reasoning_contrast.py   Study 2b analysis (the unchanged Study 2 analysis)
├── requirements.txt, requirements.lock, requirements-ui.txt
├── tools/                        Reference resampling, run reports, result notes, packaging, pilot tools,
│                                 the independent checks (independent_check/, independent_check_s2b/),
│                                 the Study 2b operations scripts (ops_s2b/), ui_screenshots.py
├── tests/                        Offline tests (network blocked in every test)
├── data/                         CuLEmo items (English), 400 per context; data/synthetic/ for pilots 
├── prompts/                      Study 1 cultural prompts; prompts/study2/ the built Study 2 conditions
├── dissertation_ch4_export/      Study 1 consolidated numbers, tables and figures
├── primary_run_data/             Study 1 Claude Opus 4.6 raw outputs and per-model derived reports
├── appendix_d_probe/             Exploratory probe of newer models (Appendix D, not inferential)
├── analysis_study2/              Study 1 reproduction, synthetic validation, S2-2026 and S2B-2026 results
├── release_artifacts/            Records of the release packages (the zips are release assets)
└── docs/                         Protocols, registrations, freeze files, deviations, reports (map: docs/README.md)
```

## Data and licences

- **Emometria code**: MIT License ([LICENSE](LICENSE)).
- **CuLEmo** (Belay et al., 2025): the items in `data/` and the gold labels in every result file and record are derived from CuLEmo. They remain under their original authors' terms and attribution and are not relicensed under MIT. The CuLEmo sources state their licence inconsistently; [DATA_NOTICE.md](DATA_NOTICE.md) reproduces the statements as found.
- **Fonts**: the interface bundles Inter, Source Serif 4 and JetBrains Mono under the SIL Open Font Licence 1.1; their licence files are in `ui/fonts/`. The MIT licence of Emometria does not cover them ([NOTICE](NOTICE)).
- **Registrations**: the OSF registrations of Study 2 and Study 2b are public under CC BY 4.0.
- **Model outputs** in the records were returned by the providers' APIs and are included as research records; provider terms apply to the models.

## Limitations

- Results are specific to the CuLEmo items, the six cultural contexts, the prompt conditions and the models studied; they do not generalise to other benchmarks, cultural contexts or models without further work.
- Providers update their models. A live re-run may not reproduce the stored predictions; the stored records are the fixed record of what the models returned at the time.
- The script that produced the dissertation's Study 1 intervals was not preserved. `tools/study1_reference.py` reproduces every published point estimate and count exactly and the interval bounds to within 0.11 percentage points ([analysis_study2/STUDY1_REPRODUCTION.md](analysis_study2/STUDY1_REPRODUCTION.md)).
- Study 1 did not persist per-call latency, retry counts or wall-clock timestamps; Study 2 and Study 2b do.
- Deviations from the registered plans are recorded, with their reasons and the results they could affect, in [docs/DEVIATIONS.md](docs/DEVIATIONS.md) and [docs/STUDY2B_DEVIATIONS.md](docs/STUDY2B_DEVIATIONS.md).

## How to cite

Cite the software with [CITATION.cff](CITATION.cff) (GitHub shows it as "Cite this repository"), cite the registrations of Study 2 (DOI 10.17605/OSF.IO/HETK3) and Study 2b (DOI 10.17605/OSF.IO/NXRA9) for those studies, and cite the dissertation for Study 1. Cite the CuLEmo benchmark separately. Software DOI: [10.5281/zenodo.25173346](https://doi.org/10.5281/zenodo.25173346) for this version, 1.1.0; [10.5281/zenodo.25173345](https://doi.org/10.5281/zenodo.25173345) for all versions (it resolves to the latest).

Dissertation:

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

CuLEmo benchmark:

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

## Authorship

Rozi Qzamil, Independent Researcher, Cascais, Portugal. ORCID [0009-0008-0747-8660](https://orcid.org/0009-0008-0747-8660).

MBA in Artificial Intelligence, awarded with Distinction (University of Cumbria, delivered with Robert Kennedy College, 2026)

## AI assistance

The registrations state the role of AI systems in these words.

Study 2 ([docs/STUDY2_PREREGISTRATION.md](docs/STUDY2_PREREGISTRATION.md), line 27):

> The advisor and the development agent are AI systems (Anthropic Claude models); Codex is an OpenAI system. Three of the four models under test (claude-sonnet-4-6, anthropic/claude-opus-4.6, claude-sonnet-5-5) belong to the same provider family as the advisor and the development agent. Every decision recorded as the investigator's was taken by the investigator.

Study 2b ([docs/STUDY2B_PREREGISTRATION.md](docs/STUDY2B_PREREGISTRATION.md), line 28):

> **AI systems involved.** The code changes, the pilots and this text were prepared by the development agent of Study 2b, Claude Opus 5.5 (model identifier `claude-opus-5-5`) in Claude Code, under the instructions of the investigator, who decides and registers; claude-opus-5-5 is the Anthropic replacement model of this study (not run, because the first choice passed). The design, including the choice to test claude-fable-5-2, was prepared with a model-assisted advisor whose session is configured for the identifier claude-fable-5-2, the Anthropic model under test; the serving model of such a session can differ from the configured identifier. The model was selected by the rule of protocol Section 3.1, and outcomes are scored automatically against fixed gold labels. For Study 2 the partition was also blind-coded by Codex (OpenAI). No AI system saw a CuLEmo response of a Study 2b model before registration; pilot responses are to synthetic scenarios only.

After the registrations, AI systems of the same kinds worked under the direction of the investigator, who took every decision. Development agents (Anthropic Claude models in Claude Code) supervised the data collection, ran the registered analyses and prepared this release. The advisor (an Anthropic Claude model) carried out the independent recomputation of both studies and the clean-machine reproduction of this release, as each report states. Codex (an OpenAI system) reviewed the code of the release.

## Documents

[docs/README.md](docs/README.md) maps every document: the scientific record (protocols, registered texts, freeze files, deviations, run reports, independent checks, analysis folders) and the working record of the process.

Repository: https://github.com/rozitech-mba/Emometria
