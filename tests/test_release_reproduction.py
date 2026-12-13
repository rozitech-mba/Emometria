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

import csv
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = {"S2-2026": "unzip emometria_S2-2026_independent_check_public.zip 'study2_runs/*' at the repository root",
            "S2B-2026": "unzip emometria_S2B-2026_independent_check.zip at the repository root"}
# Every file each analysis writes (Codex review of 1.1.0, section 2): a missing table fails the test.
ANALYSIS_OUTPUTS = {"results.json", "conditions.csv", "primary.csv", "secondary.csv", "interaction.csv",
                    "stability.csv", "transitions.csv", "drift.csv", "pooled_exploratory.csv", "summary.md",
                    "SCENARIO_TABLE.md"}
REASONING_OUTPUTS = {"REASONING_CONTRAST.md", "reasoning_contrast.json", "reasoning_contrast_conditions.csv",
                     "reasoning_contrast_primary.csv"}
CANDIDATES = {
    "S2-2026": [ROOT / "study2_runs"],
    "S2B-2026": [ROOT / "study2_runs", ROOT / "emometria_S2B-2026_independent_check" / "records"],
}
HEADING = re.compile(r"^(## .+ \([a-z]+), run [^)]+\)$", re.MULTILINE)
NEW_HEADING = re.compile(r"^## (.+) \(([a-z]+), run ([^)]+)\)$", re.MULTILINE)
OLD_HEADING = re.compile(r"^## (.+) \(([a-z]+)\)$", re.MULTILINE)


def runs_root(study_id: str):
    """The folder that holds <study_id>/run-*/ with records, or None."""
    for root in CANDIDATES[study_id]:
        if any((root / study_id).glob("run-*/*/*_rep*.json")):
            return root
    return None


def need(study_id: str) -> Path:
    root = runs_root(study_id)
    if root is None:
        pytest.skip(f"the records of {study_id} are absent: {PACKAGES[study_id]}")
    # Only Study 2 compares with the archived Study 1 records (the continuity model's drift table).
    if study_id == "S2-2026" and not (ROOT / "results").is_dir():
        pytest.skip("the Study 1 archive is absent: unzip results.zip at the repository root (it creates results/) "
                    "and check it with python study2_guard.py verify")
    return root


def run(*args):
    r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


def check_headings(new: str, old: str, committed: Path):
    """Each new heading names a run that belongs to its model and role (conditions.csv of the committed analysis),
    in the order of the committed headings, every run once."""
    owner = {}
    with open(committed / "conditions.csv", newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            owner[r["run_id"]] = (r["model_id"], r["role"])
    heads, olds = NEW_HEADING.findall(new), OLD_HEADING.findall(old)
    assert heads and len(heads) == len(olds), (len(heads), len(olds))
    assert [(m, role) for m, role, _ in heads] == olds
    assert len({run for _, _, run in heads}) == len(heads)
    for model, role, run in heads:
        assert owner.get(run) == (model, role), (model, role, run)


def compare(out: Path, committed: Path, expected: set) -> list:
    """Names of the files written to out; they must be exactly `expected`, each equal to its committed copy."""
    written = sorted(p.name for p in out.iterdir() if p.is_file())
    assert set(written) == expected, sorted(set(written) ^ expected)
    for name in written:
        new, old = (out / name).read_bytes(), (committed / name).read_bytes()
        if name == "SCENARIO_TABLE.md":
            check_headings(new.decode("utf-8"), old.decode("utf-8"), committed)
            # The run the interface names under each committed section is the run recomputed there (Codex review).
            from ui.data.study2 import scenario_runs
            assert [run for _, _, run in NEW_HEADING.findall(new.decode("utf-8"))] == scenario_runs(committed)
            new = HEADING.sub(r"\1)", new.decode("utf-8")).encode("utf-8")
        assert new == old, f"{committed.name}/{name} differs from the recomputed table"
    return written


def test_study2_tables_reproduced_from_the_records(tmp_path):
    root = need("S2-2026")
    out = tmp_path / "S2-2026"
    run("study2_analysis.py", "analyse", "--study-id", "S2-2026", "--runs-root", str(root), "--out-dir", str(out))
    compare(out, ROOT / "analysis_study2" / "S2-2026", ANALYSIS_OUTPUTS)


def test_study2b_tables_and_reasoning_contrast_reproduced_from_the_records(tmp_path):
    root = need("S2B-2026")
    out, rc = tmp_path / "S2B-2026", tmp_path / "S2B-2026-reasoning"
    run("study2b_analyse.py", "--study-id", "S2B-2026", "--runs-root", str(root), "--out-dir", str(out))
    run("study2b_reasoning_contrast.py", "--study-id", "S2B-2026", "--runs-root", str(root), "--out-dir", str(rc))
    committed = ROOT / "analysis_study2" / "S2B-2026"
    compare(out, committed, ANALYSIS_OUTPUTS)
    compare(rc, committed, REASONING_OUTPUTS)


def test_a_wrong_or_missing_run_in_a_heading_is_caught(tmp_path):
    (tmp_path / "conditions.csv").write_text("run_id,model_id,role\nrun-a,m/x,confirmatory\nrun-b,m/x,confirmatory\n")
    old = "## m/x (confirmatory)\n\n## m/x (confirmatory)\n"
    check_headings("## m/x (confirmatory, run run-a)\n\n## m/x (confirmatory, run run-b)\n", old, tmp_path)
    for bad in ("## m/x (confirmatory, run run-a)\n\n## m/x (confirmatory, run run-a)\n",     # the same run twice
                "## m/x (confirmatory, run run-a)\n\n## m/x (confirmatory, run run-z)\n",     # an unknown run
                "## m/x (confirmatory, run run-a)\n\n## m/x (confirmatory)\n"):              # a missing run
        with pytest.raises(AssertionError):
            check_headings(bad, old, tmp_path)


def test_heading_rule_allows_only_the_run_name():
    assert HEADING.sub(r"\1)", "## m/x (confirmatory, run run-1)\n") == "## m/x (confirmatory)\n"
    assert HEADING.sub(r"\1)", "## m/x (confirmatory)\n") == "## m/x (confirmatory)\n"
    assert HEADING.sub(r"\1)", "| a | b, run c) |\n") == "| a | b, run c) |\n"
