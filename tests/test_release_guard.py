"""The archive guard by filesystem identity, and on the final write destinations (Codex review of 1.1.0, section 4).

Every test works on a temporary stand-in repository, so a failing guard can never write into the real archive.
"""

import functools
import os
from pathlib import Path

import pytest

import run_study2 as rs
import study2_guard as g


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    for name in g.PROTECTED_DIRS:
        (root / name).mkdir(parents=True)
    return root


def _case_insensitive(folder: Path) -> bool:
    probe = folder / "CaseProbe"
    probe.mkdir()
    try:
        return (folder / "caseprobe").exists()
    finally:
        probe.rmdir()


def test_a_case_variant_of_a_protected_folder_is_refused(repo):
    if not _case_insensitive(repo):
        pytest.skip("this filesystem is case-sensitive: Results/ is another folder here")
    with pytest.raises(g.ArchiveWriteRefused):
        g.refuse_protected_output(repo / "Results" / "x", repo_root=repo)
    with pytest.raises(g.ArchiveWriteRefused):
        g.refuse_protected_output(repo / "PROMPTS", repo_root=repo)


def test_a_link_to_a_protected_folder_under_another_name_is_refused(repo, tmp_path):
    link = tmp_path / "elsewhere"
    link.mkdir()
    (link / "out").symlink_to(repo / "results", target_is_directory=True)
    with pytest.raises(g.ArchiveWriteRefused):
        g.refuse_protected_output(link / "out" / "x", repo_root=repo)
    assert g.refuse_protected_output(link / "fine", repo_root=repo) == (link / "fine").resolve()


def test_the_runner_refuses_a_run_folder_that_is_a_link_into_the_archive(repo, tmp_path, monkeypatch):
    """The runs root is allowed, but the run folder inside it is a link into results/: nothing is written."""
    monkeypatch.setattr(rs, "refuse_protected_output", functools.partial(g.refuse_protected_output, repo_root=repo))
    runs = tmp_path / "runs"
    (runs / "_dryrun" / "S3-T").mkdir(parents=True)
    (runs / "_dryrun" / "S3-T" / "run-x").symlink_to(repo / "results", target_is_directory=True)
    out = []
    args = rs.build_parser().parse_args(["--study-id", "S3-T", "--run-id", "run-x", "--model", "claude-sonnet-4-6",
                                         "--provider", "anthropic", "--max-items", "1", "--runs-root", str(runs)])
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any("Refused" in o for o in out)
    assert os.listdir(repo / "results") == []
