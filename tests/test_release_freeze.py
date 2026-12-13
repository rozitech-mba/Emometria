"""The closed studies cannot collect again on the release code (W1_003 2e).

The runner's freeze check (run_study2.live_problems) is unchanged: a live run needs the study's freeze tag
(docs/STUDY2_FREEZE.md: v1.1.0-rc5 for the Study 2 ids; docs/STUDY2B_FREEZE.md: v1.1.0-s2b3 for the Study 2b ids)
in the history and no code, prompt, data or requirements file changed since it. The release code changed such files
after both tags, so a live run of every closed study id must be refused, for that reason. No client is built and no
call is made: live_problems only reads files and git.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

import run_study2 as rs
import study2_config as s2cfg

ROOT = Path(__file__).resolve().parent.parent
FAKE_ENV = {"ANTHROPIC_API_KEY": "placeholder-anthropic", "OPENROUTER_API_KEY": "placeholder-openrouter"}

CLOSED = {
    "S2-PILOT": ["--model", "claude-sonnet-4-6", "--provider", "anthropic"],
    "S2-2026": ["--model", "claude-sonnet-4-6", "--provider", "anthropic"],
    "S2B-PILOT": ["--model", "claude-fable-5-2", "--provider", "anthropic", "--arm", "low", "--output-limit", "2048"],
    "S2B-2026": ["--model", "claude-fable-5-2", "--provider", "anthropic", "--arm", "low", "--output-limit", "2048"],
}


def _git_checkout() -> bool:
    if shutil.which("git") is None:
        return False
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "v1.1.0-rc5^{commit}"], capture_output=True)
    return r.returncode == 0


@pytest.mark.parametrize("study_id", sorted(CLOSED))
def test_live_run_of_a_closed_study_is_refused_on_the_release_code(study_id):
    if not _git_checkout():
        pytest.skip("needs a git checkout with the freeze tags")
    assert study_id in s2cfg.STUDY_IDS + s2cfg.STUDY2B_IDS
    args = rs.build_parser().parse_args(["--study-id", study_id, "--run-id", "run-release-check", *CLOSED[study_id],
                                         "--mode", "live", "--confirm-live", "--confirm-study", study_id,
                                         "--budget-ceiling", "1"])
    problems = rs.live_problems(args, env=FAKE_ENV)
    freeze = [p for p in problems if "differ from the freeze tag" in p]
    assert freeze, problems
    tag = "v1.1.0-s2b3" if study_id.startswith("S2B") else "v1.1.0-rc5"
    assert f"freeze tag {tag}" in freeze[0]


# ---------------------------------------------------------------------------
# Codex review of 1.1.0, section 4: other spellings, unregistered ids, the entry point
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("spelling", ["S2-2026/", "./S2-2026", "S2-2026/../S2-2026", "s2b-2026/x", ""])
def test_a_study_id_that_is_not_one_folder_name_is_refused_before_anything(tmp_path, spelling):
    args = rs.build_parser().parse_args(["--study-id", spelling, "--run-id", "r", "--model", "claude-sonnet-4-6",
                                         "--provider", "anthropic", "--max-items", "1",
                                         "--runs-root", str(tmp_path / "runs")])
    out = []
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any("is not allowed" in o for o in out) and not (tmp_path / "runs").exists()


@pytest.mark.parametrize("study_id", ["s2-2026", "S2b-2026", "s2-pilot"])
def test_another_case_of_a_closed_study_id_is_refused_live(study_id):
    args = rs.build_parser().parse_args(["--study-id", study_id, "--run-id", "r", *CLOSED["S2-2026"], "--mode", "live",
                                         "--confirm-live", "--confirm-study", study_id, "--budget-ceiling", "1"])
    assert any("another spelling of the study" in p for p in rs.live_problems(args, env=FAKE_ENV))


def test_a_study_id_without_a_registered_freeze_is_refused_live():
    args = rs.build_parser().parse_args(["--study-id", "S3-NEW", "--run-id", "r", *CLOSED["S2-2026"], "--mode", "live",
                                         "--confirm-live", "--confirm-study", "S3-NEW", "--budget-ceiling", "1"])
    assert any("need a registered freeze" in p for p in rs.live_problems(args, env=FAKE_ENV))


@pytest.mark.parametrize("study_id", sorted(CLOSED))
def test_the_entry_point_refuses_a_closed_study_without_building_a_client(study_id, tmp_path, monkeypatch):
    """Through run_study2.run, not only live_problems: refused, nothing written, no provider client constructed."""
    if not _git_checkout():
        pytest.skip("needs a git checkout with the freeze tags")

    def no_client(*a, **k):
        raise AssertionError("a provider client was constructed for a closed study")
    monkeypatch.setattr(rs.providers, "make_client", no_client)
    monkeypatch.setattr(rs, "load_dotenv", lambda *a, **k: None)
    args = rs.build_parser().parse_args(["--study-id", study_id, "--run-id", "run-release-check", *CLOSED[study_id],
                                         "--mode", "live", "--confirm-live", "--confirm-study", study_id,
                                         "--budget-ceiling", "1", "--runs-root", str(tmp_path / "runs")])
    out = []
    assert rs.run(args, env=FAKE_ENV, out=out.append) == rs.EXIT_REFUSED
    assert any("differ from the freeze tag" in o for o in out)
    assert not (tmp_path / "runs" / study_id).exists()


# ---------------------------------------------------------------------------
# The freeze check itself (Codex review of 1.1.0, section 4): untracked files, tag names, data files
# ---------------------------------------------------------------------------

def _git_repo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text("ignored/\n")
    (tmp_path / "a.py").write_text("x = 1\n")
    for a in (["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base"],
              ["tag", "v9.9.9-t"]):
        subprocess.run(["git", *a], cwd=tmp_path, check=True)
    return tmp_path


def test_an_untracked_run_file_counts_as_a_change_an_ignored_one_does_not(tmp_path):
    repo = _git_repo(tmp_path)
    (repo / "data").mkdir()
    (repo / "data" / "german_eng.json").write_text("[]")
    (repo / "helper.py").write_text("y = 2\n")
    (repo / "ignored").mkdir()
    (repo / "ignored" / "z.py").write_text("z = 3\n")
    (repo / "notes.md").write_text("text\n")
    assert rs.code_files_changed_since("HEAD", repo) == ["data/german_eng.json", "helper.py"]


def test_only_a_tag_name_resolves_as_the_freeze_tag(tmp_path):
    repo = _git_repo(tmp_path)
    assert rs.git_tag_commit("v9.9.9-t", repo)
    for not_a_tag in ("HEAD", "HEAD~0", "v9.9.9-t~0", "v9.9.9-t^{commit}", "main", "master", "v0-absent", ""):
        assert rs.git_tag_commit(not_a_tag, repo) is None, not_a_tag


def test_live_mode_reads_data_only_from_the_data_folder(tmp_path):
    for extra in (["--data-file", str(tmp_path / "rows.json")], ["--data-dir", str(tmp_path)]):
        args = rs.build_parser().parse_args(["--study-id", "S2-2026", "--run-id", "run-x", "--model",
                                             "claude-sonnet-4-6", "--provider", "anthropic", *extra])
        args.mode, args.confirm_live, args.confirm_study, args.budget_ceiling = "live", True, "S2-2026", 10.0
        assert any("reads data only from" in p for p in rs.live_problems(args, env=FAKE_ENV)), extra
    args = rs.build_parser().parse_args(["--study-id", "S2-2026", "--run-id", "run-x", "--model",
                                         "claude-sonnet-4-6", "--provider", "anthropic"])
    args.mode, args.confirm_live, args.confirm_study, args.budget_ceiling = "live", True, "S2-2026", 10.0
    assert not any("reads data only from" in p for p in rs.live_problems(args, env=FAKE_ENV))
