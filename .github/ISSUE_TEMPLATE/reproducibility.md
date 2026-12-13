---
name: Reproducibility report
about: Report a problem reproducing an analysis, figure, or classification run
title: "[reproducibility] "
labels: reproducibility
assignees: ''
---

<!--
Emometria is a completed research release. Please read REPRODUCIBILITY.md first:
it states what can be reproduced and with which files. The raw records are assets
of the release, not in git (results.zip for Study 1, the record packages for
Study 2 and Study 2b). If your problem is covered there, there may be nothing to fix.
-->

## Environment

- **Operating system:** (e.g. macOS 14.5, Ubuntu 22.04, Windows 11)
- **Python version:** (output of `python --version`)
- **Install method:** (e.g. `pip install -r requirements.txt` in a fresh venv)

## Execution path

- [ ] Desktop application (`app.py`)
- [ ] Study 1 command-line runner (`run_experiment.py`)
- [ ] Study 2 / Study 2b runner (`run_study2.py`)
- [ ] Reproduction test (`tests/test_release_reproduction.py`)
- [ ] Analysis / visualisation script (please name it)

## Provider / model (if a live run is involved)

- **Provider:** (Anthropic / OpenRouter / not applicable)
- **Model:** (e.g. Claude Opus 4.6 / GPT-4o / claude-sonnet-4-6 / google/gemini-4-argon / not applicable)

## Exact command or action

```
# Paste the exact command you ran, or describe the exact GUI steps.
# Redact any API keys.
```

## Observed output

<!-- What happened. Paste the relevant output or error, with API keys removed. -->

## Expected output

<!-- What you expected to happen, and (if relevant) which file or figure in the
     repository you were comparing against. -->

## Additional context

<!-- Anything else that helps: which artefact directory you were working from
     (dissertation_ch4_export/, primary_run_data/, appendix_d_probe/, analysis_study2/), etc. -->
