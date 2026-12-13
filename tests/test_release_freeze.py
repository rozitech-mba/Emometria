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
