"""The request of every Study 2b model and arm is unchanged against tag v1.1.0-s2b2, the pilot tag (W1_003 2d).

study2_providers.py and study2_config.py are pinned byte for byte to v1.1.0-s2b2 by
tests/test_study2b.py::test_runner_provider_and_configuration_identical_to_the_pilot_tag; run_study2.py changed at
the release merge (Study 2b merge notes 1, 2, 4 and 6), so this test checks the request itself. One script builds,
for both Study 2b study ids, every model and arm (study2_config.STUDY2B_ENTRIES) and every output limit of the
ladder, the request body, the request headers and the read timeout, through study2b_guard.decoding_for and
study2_providers.build_request_body / request_headers, as run_study2.py does. The script runs twice, on the code of
this checkout and on the four files of the tag (read with `git show`, read only, into a temporary folder), each in
its own interpreter, and the two outputs must be equal byte for byte. Nothing is sent: no client is constructed.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TAG = "v1.1.0-s2b2"
FILES = ("study2_config.py", "study2b_guard.py", "study2_providers.py", "config.py")

SCRIPT = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import study2_config as c, study2b_guard as g, study2_providers as p
system = "You are an emotion classification system. Your task is to select one emotion."
user = "Choose the best emotion you feel for the given question.\n\nHow would you feel if it rained?"
out = {}
for key, cfg in sorted(c.STUDY2B_ENTRIES.items()):
    model, arm = key.split("@")
    for sid in c.STUDY2B_IDS:
        for limit in c.STUDY2B_OUTPUT_LIMITS:
            dec = g.decoding_for(sid, cfg, limit)
            out[f"{sid}|{key}|{limit}"] = {"body": p.build_request_body(cfg["provider"], model, system, user, dec),
                                           "headers": p.request_headers(cfg["provider"], dec),
                                           "timeout": g.request_timeout(sid)}
print(json.dumps(out, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
'''


def _run(tree: Path) -> dict:
    r = subprocess.run([sys.executable, "-I", "-c", SCRIPT, str(tree)], cwd=tree, capture_output=True, text=True,
                       check=True)
    return json.loads(r.stdout)


@pytest.fixture(scope="module")
def tag_tree(tmp_path_factory):
    if shutil.which("git") is None:
        pytest.skip("git is not available")
    d = tmp_path_factory.mktemp("s2b2")
    for f in FILES:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{TAG}:{f}"], capture_output=True)
        if r.returncode != 0:
            pytest.skip(f"tag {TAG} is not in this repository")
        (d / f).write_bytes(r.stdout)
    return d


def test_study2b_requests_unchanged_against_the_pilot_tag(tag_tree):
    new, old = _run(ROOT), _run(tag_tree)
    arms = {k.split("|")[1].split("@")[1] for k in new}
    assert arms == {"low", "high"}                      # both arms of every model are covered
    assert len(new) == len(old) and len(new) >= 2 * 2 * 4 * 3
    assert sorted(new) == sorted(old)
    for k in new:
        assert json.dumps(new[k], sort_keys=True) == json.dumps(old[k], sort_keys=True), k


def test_every_study2b_model_has_both_arms():
    import study2_config as c
    models = {}
    for key in c.STUDY2B_ENTRIES:
        model, arm = key.split("@")
        models.setdefault(model, set()).add(arm)
    assert models and all(arms == {"low", "high"} for arms in models.values()), models
