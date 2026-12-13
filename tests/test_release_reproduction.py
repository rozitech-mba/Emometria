"""The registered tables of Study 2 and Study 2b are reproduced from the records by the code of this release
(W1_003 2c). This is the one-command check of docs/EXTERNAL_REPRO_TEST.md.

For S2-2026 (study2_analysis.py analyse) and S2B-2026 (study2b_analyse.py and study2b_reasoning_contrast.py) the
tables are recomputed from the records into a temporary folder, each in its own interpreter, and compared byte for
byte with the committed files under analysis_study2/. The only difference allowed is the group heading of
SCENARIO_TABLE.md, which names the run since the release merge (Study 2b merge note 5): "## <model> (<role>, run
<run id>)" is compared as "## <model> (<role>)". Every other byte must be equal.

The records are not in git. They are found where a reader puts them by unzipping a record package at the
repository root: study2_runs/S2-2026/ (Study 2 package), and study2_runs/S2B-2026/ or
emometria_S2B-2026_independent_check/records/S2B-2026/ (Study 2b package). The Study 1 archive results/ is needed
as well (unzip results.zip into results/). Where records or archive are absent, the test is skipped with a message
that says what to unzip. No network: the analysis is offline.
"""

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = {"S2-2026": "emometria_S2-2026_independent_check.zip", "S2B-2026": "emometria_S2B-2026_independent_check.zip"}
CANDIDATES = {
    "S2-2026": [ROOT / "study2_runs"],
    "S2B-2026": [ROOT / "study2_runs", ROOT / "emometria_S2B-2026_independent_check" / "records"],
}
HEADING = re.compile(r"^(## .+ \([a-z]+), run [^)]+\)$", re.MULTILINE)


def runs_root(study_id: str):
    """The folder that holds <study_id>/run-*/ with records, or None."""
    for root in CANDIDATES[study_id]:
        if any((root / study_id).glob("run-*/*/*_rep*.json")):
            return root
    return None


def need(study_id: str) -> Path:
    root = runs_root(study_id)
    if root is None:
        pytest.skip(f"the records of {study_id} are absent: unzip {PACKAGES[study_id]} at the repository root")
    if not (ROOT / "results").is_dir():
        pytest.skip("the Study 1 archive is absent: unzip results.zip into results/ "
                    "(and check it with python study2_guard.py verify)")
    return root


def run(*args):
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


def compare(out: Path, committed: Path) -> list:
    """Names of the files written to out; asserts each equals its committed copy."""
    written = sorted(p.name for p in out.iterdir() if p.is_file())
    assert written, f"nothing was written to {out}"
    for name in written:
        new, old = (out / name).read_bytes(), (committed / name).read_bytes()
        if name == "SCENARIO_TABLE.md":
            new = HEADING.sub(r"\1)", new.decode("utf-8")).encode("utf-8")
        assert new == old, f"{committed.name}/{name} differs from the recomputed table"
    return written


def test_study2_tables_reproduced_from_the_records(tmp_path):
    root = need("S2-2026")
    out = tmp_path / "S2-2026"
    run("study2_analysis.py", "analyse", "--study-id", "S2-2026", "--runs-root", str(root), "--out-dir", str(out))
    written = compare(out, ROOT / "analysis_study2" / "S2-2026")
    assert {"results.json", "summary.md", "primary.csv", "SCENARIO_TABLE.md"} <= set(written)


def test_study2b_tables_and_reasoning_contrast_reproduced_from_the_records(tmp_path):
    root = need("S2B-2026")
    out, rc = tmp_path / "S2B-2026", tmp_path / "S2B-2026-reasoning"
    run("study2b_analyse.py", "--study-id", "S2B-2026", "--runs-root", str(root), "--out-dir", str(out))
    run("study2b_reasoning_contrast.py", "--study-id", "S2B-2026", "--runs-root", str(root), "--out-dir", str(rc))
    committed = ROOT / "analysis_study2" / "S2B-2026"
    written = compare(out, committed) + compare(rc, committed)
    assert {"results.json", "summary.md", "SCENARIO_TABLE.md", "REASONING_CONTRAST.md"} <= set(written)


def test_heading_rule_allows_only_the_run_name():
    assert HEADING.sub(r"\1)", "## m/x (confirmatory, run run-1)\n") == "## m/x (confirmatory)\n"
    assert HEADING.sub(r"\1)", "## m/x (confirmatory)\n") == "## m/x (confirmatory)\n"
    assert HEADING.sub(r"\1)", "| a | b, run c) |\n") == "| a | b, run c) |\n"
