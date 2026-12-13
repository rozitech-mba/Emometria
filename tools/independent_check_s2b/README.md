# Scripts of the Study 2b independent check

Copied unchanged at the release merge (Study 2b merge note 6) from `release_artifacts/STUDY2B_independent_check_scripts.zip` (sha256 `11e3f83ffdb1ac1fed14d432787162151b2c14c3dada8353076b9eb6e87c3029`, recorded in `release_artifacts/STUDY2B_independent_check_scripts.zip.sha256`), folder `scripts/`. The check itself is described in `docs/STUDY2B_INDEPENDENT_CHECK.md`. The `tables/` folder of the zip holds the check's outputs and stays in the zip.

| file | sha256 |
|---|---|
| `audit.py` | `1a7b91dcee8a7e00c5d3d5aef0c88b59887e2b70191b47a1472aeb0b109c14b4` |
| `audit2.py` | `450375abe00b234c3232f77b26855b2d988891a59e8c1773923f1a50ca9bbf17` |
| `audit3.py` | `2c963eaf6a8a0b02a0f93c1781250b8524c176258103e2d8ed5879af29c8aa36` |
| `gen_report.py` | `79e7880a254efdf1604ce00f449e7ae818f880b552ace576a5005429ec59d62c` |
| `load.py` | `9aa0648a0ab8586e55c2f2b26dd3d7eeb5c61577937bd086e693647eadbb3c32` |
| `recompute.py` | `686731778cb5098ee61919416f0186d2060a9dfe366321d3cc1acd4747f25ba2` |
| `sensitivity.py` | `6bf4899d1e7d291136bada4dc11a33da35ddf65ed59e0f035e5217b21779e0c1` |
| `summary.py` | `d296037c53509e892be8f3e62cd8d60558e271df9bb194e87147b779ad0cf4ca` |

These scripts import no project code and are not imported by the runner, the providers, the configuration or the analysis; the runner's freeze check and the freeze guard test allow this folder (`run_study2.FREEZE_ALLOWED_PREFIXES`).

**`gen_report.py` is a formatter, not a check.** It writes the text of `docs/STUDY2B_INDEPENDENT_CHECK.md` from the tables the other scripts computed, and it is kept byte for byte as archived (sha256 above). Some of its sentences are fixed text, not results of a test it runs: the verdict of Section 1 and the scenario-check counts are written whatever tables it is given, and the line "files listed in `SHA256SUMS.txt` and verified" counts the non-empty lines of that list (line 16) without comparing any digest with the files. The checks themselves are those of `audit.py`, `audit2.py`, `audit3.py`, `recompute.py`, `sensitivity.py` and `summary.py`, and the checksums of the package are verified with `shasum -a 256 -c SHA256SUMS.txt` in the extracted folder `emometria_S2B-2026_independent_check/` (on 13 December 2026: 380 of 380 files OK). Running `gen_report.py` on other inputs does not verify anything (Codex review of 1.1.0, section 1).
