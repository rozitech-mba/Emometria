"""Study 2b tests (protocol 1.1; mission Section 4 items 3 and 4; PI message at Checkpoint B1, item 3d).
No test calls a provider."""

import fnmatch
import importlib.util
import json
import os
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

import run_study2 as rs
import study2_analysis as sa
import study2_config as s2cfg
import study2_providers as providers
import study2b_analyse as s2ba
import study2b_guard as s2b
import study2b_reasoning_contrast as rc

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_TAG = "v1.1.0-rc5"
FAKE_KEY = "sk-or-v1-FAKEKEYFAKEKEYFAKEKEY0123456789abcdef"
TEST_MODEL = "test/fake-s2b-model"
LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]
FIRST = {"Anthropic": "claude-fable-5-2", "OpenAI": "openai/gpt-6.2-astra", "Google": "google/gemini-4-carbon"}
REPLACEMENT = {"Anthropic": "claude-opus-5-5", "OpenAI": "openai/gpt-6.2-sol", "Google": "google/gemini-4-argon"}


def _have_tags() -> bool:
    """A git checkout with the freeze tags; a source archive has none (Codex review of 1.1.0, section 5)."""
    try:
        return all(subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{t}^{{commit}}"], cwd=REPO_ROOT,
                                  capture_output=True).returncode == 0 for t in (BASE_TAG, "v1.1.0-s2b2", "v1.1.0-s2b"))
    except OSError:
        return False


HAVE_TAGS = _have_tags()
NO_TAGS = "needs a git checkout with the freeze tags (v1.1.0-rc5, v1.1.0-s2b2, v1.1.0-s2b); a source archive has none"


def git(*args) -> str:
    if not HAVE_TAGS:
        pytest.skip(NO_TAGS)
    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, check=True).stdout.decode("utf-8")


def git_bytes(*args) -> bytes:
    if not HAVE_TAGS:
        pytest.skip(NO_TAGS)
    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, check=True).stdout


def load_pilot_summary():
    spec = importlib.util.spec_from_file_location("s2bps", REPO_ROOT / "tools/s2b_pilot_summary.py")
    ps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ps)
    return ps


# ---------------------------------------------------------------------------
# Identity with the freeze tags after the release merge (W1_003, decisions 2a and 2b)
# ---------------------------------------------------------------------------

# Permanent identity: what must never change for the records of Study 1, Study 2 and Study 2b to stay
# reproducible, byte for byte against v1.1.0-rc5 (W1_003 2a).
IDENTICAL = ("tools/study1_reference.py", "study2_report.py", "study2_sensitivity.py", "build_study2_prompts.py",
             "study1_manifest.json", "config.py", "docs/STUDY2_PROTOCOL.md")
STUDY2B_PROTOCOL_TAG = "v1.1.0-s2b"   # docs/STUDY2B_PROTOCOL.md, protocol 1.3, against the Study 2b analysis tag
CHANGES_LIST = REPO_ROOT / "docs" / "RELEASE_1.1.0_CODE_CHANGES.md"


def tracked_at_tag(prefix: str) -> list:
    if not HAVE_TAGS:     # called while the module is imported: no skip there, the tests below skip instead
        return []
    return [p for p in git("ls-tree", "-r", "--name-only", BASE_TAG, prefix).splitlines() if p]


@pytest.mark.parametrize("rel", tracked_at_tag("prompts/") + tracked_at_tag("data/") + list(IDENTICAL))
def test_byte_identical_to_rc5(rel):
    assert (REPO_ROOT / rel).read_bytes() == git_bytes("show", f"{BASE_TAG}:{rel}"), rel


def test_study2b_protocol_identical_to_the_study2b_tag():
    rel = "docs/STUDY2B_PROTOCOL.md"
    assert (REPO_ROOT / rel).read_bytes() == git_bytes("show", f"{STUDY2B_PROTOCOL_TAG}:{rel}")


def test_no_prompt_or_data_file_added():
    if not HAVE_TAGS:
        pytest.skip(NO_TAGS)
    present = {str(p.relative_to(REPO_ROOT)) for d in ("prompts", "data") for p in (REPO_ROOT / d).rglob("*")
               if p.is_file() and p.name != ".DS_Store"}
    assert present == set(tracked_at_tag("prompts/") + tracked_at_tag("data/"))


def listed_changes() -> list:
    """The paths of the table in docs/RELEASE_1.1.0_CODE_CHANGES.md (first column, in backticks)."""
    out = []
    for line in CHANGES_LIST.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*`([^`]+)`\s*\|", line)
        if m:
            out.append(m.group(1))
    return out


def release_path(p: str) -> bool:
    """What the changes list must name: code, prompts, data and every requirements file. Its own definition, not
    the runner's, so a file the runner does not read (requirements-ui.txt) is still audited (Codex review of 1.1.0)."""
    return (p.endswith(".py") or p.startswith(("prompts/", "data/"))
            or bool(re.fullmatch(r"requirements[^/]*\.(txt|lock)", p)))


def covered(path: str, entries: list) -> bool:
    return any(path == e or (e.endswith("/") and path.startswith(e)) or ("*" in e and fnmatch.fnmatch(path, e))
               for e in entries)


def test_only_the_listed_code_files_differ_from_rc5():
    """Every code, prompt, data or requirements file that differs from v1.1.0-rc5 (committed, staged, modified or
    untracked) is named in docs/RELEASE_1.1.0_CODE_CHANGES.md; nothing is deleted; and every single-file entry
    of the list still differs (W1_003 2b; replaces the two allowlists of the Study 2b freeze)."""
    # --no-renames: a moved file shows as deleted and added, so both paths are audited.
    status = [line.split("\t") for line in git("diff", "--name-status", "--no-renames", BASE_TAG).splitlines() if line]
    untracked = [p for p in git("ls-files", "--others", "--exclude-standard").splitlines() if p]
    changed = {p for s, p, *_ in status if release_path(p)} | {p for p in untracked if release_path(p)}
    deleted = {p for s, p, *_ in status if s == "D"}
    entries = listed_changes()
    assert entries, "docs/RELEASE_1.1.0_CODE_CHANGES.md lists no file"
    assert not deleted, deleted
    unlisted = sorted(p for p in changed if not covered(p, entries))
    assert not unlisted, f"changed, added or deleted but not in docs/RELEASE_1.1.0_CODE_CHANGES.md: {unlisted}"
    stale = sorted({e for e in entries if not e.endswith("/") and "*" not in e} - changed)
    assert not stale, f"listed in docs/RELEASE_1.1.0_CODE_CHANGES.md but identical to {BASE_TAG}: {stale}"
    assert not any(p.startswith(("prompts/", "data/")) for p in changed)


def test_the_changes_list_matcher():
    entries = ["ui/", "tests/test_ui_*", "run_study2.py"]
    assert covered("ui/pages/run.py", entries) and covered("tests/test_ui_data.py", entries)
    assert covered("run_study2.py", entries)
    assert not covered("uix.py", entries) and not covered("tests/test_study2.py", entries)
    assert release_path("requirements-ui.txt") and release_path("requirements.lock") and release_path("x/y.py")
    assert not release_path("docs/README.md") and not release_path("requirements/notes.md")


def test_study2_config_lines_untouched():
    """Every line of the rc5 configuration is still there, unchanged and in order (Study 2b only appends)."""
    old = git_bytes("show", f"{BASE_TAG}:study2_config.py")
    assert (REPO_ROOT / "study2_config.py").read_bytes().startswith(old)
    ns = {}
    exec(compile(old.decode("utf-8"), "rc5_study2_config", "exec"), ns)
    assert ns["MODELS"] == s2cfg.MODELS and ns["STUDY_IDS"] == s2cfg.STUDY_IDS


def test_prompt_manifest_hash_matches_protocol():
    assert sa.hashlib.sha256((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_bytes()).hexdigest() == \
        "cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e"


def test_protocol_is_version_1_3():
    """Protocol 1.3, the registered version (Study 2b merge note 3; 1.2 was 17d0a76c...)."""
    assert sa.hashlib.sha256((REPO_ROOT / "docs/STUDY2B_PROTOCOL.md").read_bytes()).hexdigest() == \
        "5e516be9591e64bfcc364846d220ed8b9dc10f123e4cb38d8f271dbe4f89b083"


@pytest.mark.parametrize("rel", ["study2_providers.py"])
def test_runner_provider_and_configuration_identical_to_the_pilot_tag(rel):
    """Protocol 1.2 Section 3.6: byte-identical between v1.1.0-s2b2 (pilot) and the research tag. Since the
    release merge run_study2.py is no longer pinned here: its changes (Study 2b merge notes 1, 2, 4, 6) are in
    docs/RELEASE_1.1.0_CODE_CHANGES.md, and the Study 2b requests are checked against v1.1.0-s2b2 by
    tests/test_study2b_request_body.py (W1_003 2d). study2_config.py left this test in W1_007 (the Study 1 API
    version, UI merge note line 53): see the next test."""
    assert (REPO_ROOT / rel).read_bytes() == git_bytes("show", f"v1.1.0-s2b2:{rel}"), rel


def test_configuration_of_the_pilot_tag_is_kept_whole_and_only_appended_to():
    """W1_007: study2_config.py is the file of v1.1.0-s2b2 followed by one appended block (the Study 1 API version
    table); no byte of the tag's file changes. That no request of Study 2 or Study 2b changes is shown by the
    request tests (tests/test_ui_request_body.py, tests/test_study2b_request_body.py,
    tests/test_release_runner_requests.py)."""
    old, new = git_bytes("show", "v1.1.0-s2b2:study2_config.py"), (REPO_ROOT / "study2_config.py").read_bytes()
    assert new.startswith(old.rstrip(b"\n") + b"\n")
    added = new[len(old.rstrip(b"\n")) + 1:].decode("utf-8")
    assert "STUDY1_ANTHROPIC_VERSIONS = {\"claude-opus-4-6\": \"2023-06-01\"}" in added
    assert [l for l in added.splitlines() if l and not l.startswith("#")] == \
        ['STUDY1_ANTHROPIC_VERSIONS = {"claude-opus-4-6": "2023-06-01"}']


# ---------------------------------------------------------------------------
# The twelve entries and their request bodies
# ---------------------------------------------------------------------------

def test_twelve_entries():
    e = s2cfg.STUDY2B_ENTRIES
    models = set(FIRST.values()) | set(REPLACEMENT.values())
    assert set(e) == {f"{m}@{a}" for m in models for a in ("low", "high")} and len(e) == 12
    for family, model in FIRST.items():
        for arm in ("low", "high"):
            assert e[f"{model}@{arm}"]["family"] == family and e[f"{model}@{arm}"]["choice"] == "first"
    for family, model in REPLACEMENT.items():
        for arm in ("low", "high"):
            cfg = e[f"{model}@{arm}"]
            assert cfg["family"] == family and cfg["choice"] == "replacement" and cfg["replaces"] == FIRST[family]
    for key, cfg in e.items():
        model, arm = key.split("@")
        assert cfg["model"] == model and cfg["arm"] == arm
        assert cfg["role"] == "confirmatory"  # the unchanged analysis computes the primary family for this role
        assert cfg["provider"] == ("anthropic" if model.startswith("claude-") else "openrouter")
        assert "max_tokens" not in cfg["decoding"]  # set by the output-limit rule, never in the table
        assert cfg["estimated_cost_per_call_usd"] is None and cfg["budget_ceiling_usd"] is None
        assert all(v > 0 for v in cfg["prices_usd_per_m"].values())
        level = "low" if arm == "low" else "high"
        if cfg["provider"] == "anthropic":
            assert cfg["decoding"]["extra"] == {"thinking": {"type": "adaptive"}, "output_config": {"effort": level}}
            assert cfg["decoding"]["temperature"] is None and "anthropic_version" not in cfg["decoding"]
        else:
            assert cfg["decoding"]["extra"] == {"reasoning": {"effort": level}}
            assert cfg["decoding"]["temperature"] == (0 if model.startswith("google/") else None)
    for model in models:  # everything except the reasoning level is the same in the two arms
        lo, hi = e[f"{model}@low"], e[f"{model}@high"]
        assert {k: v for k, v in lo.items() if k not in ("arm", "decoding")} == \
               {k: v for k, v in hi.items() if k not in ("arm", "decoding")}
        assert lo["decoding"]["temperature"] == hi["decoding"]["temperature"]


def test_study_id_and_arm_routing():
    assert s2b.model_config("S2B-PILOT", "claude-fable-5-2", "high") is s2cfg.STUDY2B_ENTRIES["claude-fable-5-2@high"]
    assert s2b.model_config("S2B-2026", "claude-fable-5-2", None) is None
    assert s2b.model_config("S2B-2026", "claude-sonnet-4-6", "low") is None
    assert s2b.model_config("S2-2026", "claude-sonnet-4-6") is s2cfg.MODELS["claude-sonnet-4-6"]
    assert s2b.model_config("S2-2026", "claude-fable-5-2", "high") is None
    assert s2b.is_pilot("S2B-PILOT") and s2b.is_pilot("S2-PILOT") and not s2b.is_pilot("S2B-2026")
    assert s2b.decoding_for("S2-2026", s2cfg.MODELS["claude-sonnet-4-6"], None) is \
        s2cfg.MODELS["claude-sonnet-4-6"]["decoding"]
    assert s2b.request_timeout("S2B-2026") == 600 and s2b.request_timeout("S2-2026") == 120


@pytest.mark.parametrize("key", sorted(s2cfg.STUDY2B_ENTRIES))
def test_request_bodies(key):
    cfg = s2cfg.STUDY2B_ENTRIES[key]
    model, arm = cfg["model"], cfg["arm"]
    decoding = s2b.decoding_for("S2B-PILOT", cfg, 4096)
    body = providers.build_request_body(cfg["provider"], model, "SYS", "USER", decoding)
    assert body["max_tokens"] == 4096 and body["model"] == model
    if cfg["provider"] == "anthropic":
        assert body["thinking"] == {"type": "adaptive"} and body["output_config"] == {"effort": arm}
        assert not set(body) & set(providers.SAMPLING_FIELDS) and "fallbacks" not in body
        assert providers.request_headers("anthropic", decoding) == {}
        import inspect
        import anthropic
        params = inspect.signature(anthropic.Anthropic(api_key="x").messages.create).parameters
        assert all(k in params for k in providers.anthropic_sdk_kwargs(body))
    else:
        assert body["reasoning"] == {"effort": arm} and body["usage"] == {"include": True}
        assert ("temperature" in body) == model.startswith("google/")


def test_anthropic_thinking_tokens_recorded():
    block = SimpleNamespace(type="text", text="joy")
    thinking = SimpleNamespace(type="thinking", thinking="")
    usage = SimpleNamespace(input_tokens=900, output_tokens=120, cache_creation_input_tokens=0,
                            cache_read_input_tokens=0, output_tokens_details=SimpleNamespace(thinking_tokens=117))
    resp = SimpleNamespace(content=[thinking, block], usage=usage, model="claude-fable-5-2", id="msg_1",
                           stop_reason="end_turn")
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: resp))
    r = providers.call("anthropic", client, {"model": "claude-fable-5-2"})
    assert r.raw_response_text == "joy" and r.usage["reasoning_tokens"] == 117 and r.usage["output_tokens"] == 120


# ---------------------------------------------------------------------------
# Output-limit ladder, one limit per model, pass and replacement rules (protocol 3.4)
# ---------------------------------------------------------------------------

def test_ladder():
    assert s2cfg.STUDY2B_OUTPUT_LIMITS == (2048, 4096, 8192, 16384)


@pytest.mark.parametrize("study, limit, ok", [
    ("S2B-PILOT", 2048, True), ("S2B-PILOT", 4096, True), ("S2B-PILOT", 8192, True), ("S2B-PILOT", 16384, True),
    ("S2B-PILOT", None, False), ("S2B-PILOT", 1024, False), ("S2B-PILOT", 32768, False),
    ("S2-2026", 2048, False), ("S2-2026", None, True), ("S2-PILOT", None, True),
])
def test_output_limit_flag(tmp_path, study, limit, ok):
    problems = s2b.output_limit_problems(study, "claude-fable-5-2", limit, tmp_path / "absent.md")
    assert (problems == []) == ok, problems


def test_research_run_needs_the_frozen_limit_in_both_arms(tmp_path):
    f = tmp_path / "STUDY2B_FREEZE.md"
    f.write_text("- Code tag: v1.1.0-s2b2\n- Frozen output limit `claude-fable-5-2`: 8192\n"
                 "- Frozen output limit `google/gemini-4-carbon`: pending\n", encoding="utf-8")
    assert s2b.frozen_output_limits(f) == {"claude-fable-5-2": 8192}  # one value per model, not per arm
    assert s2b.output_limit_problems("S2B-2026", "claude-fable-5-2", 8192, f) == []
    assert "differs from the limit frozen" in s2b.output_limit_problems("S2B-2026", "claude-fable-5-2", 4096, f)[0]
    assert "No frozen output limit" in s2b.output_limit_problems("S2B-2026", "google/gemini-4-carbon", 2048, f)[0]


def _rec(i, out, finish="stop", valid=True, model="m"):
    return {"index": i, "usage": {"output_tokens": out}, "finish_reason": finish, "valid": valid,
            "transport_failure": False, "provider_model_string": model}


def test_limit_rule_verdicts():
    ps = load_pilot_summary()
    ok = ps.limit_verdict([_rec(0, 400), _rec(1, 1024, "end_turn")], 2048)
    assert ok["satisfied"] and "met at 2048" in ok["action"]
    dbl = ps.limit_verdict([_rec(0, 400), _rec(1, 1025)], 2048, complete=False)
    assert not dbl["satisfied"] and dbl["calls_over_half"] == 1 and "double to 4096" in dbl["action"]
    assert "double to 16384" in ps.limit_verdict([_rec(0, 4097)], 8192, complete=False)["action"]
    top = ps.limit_verdict([_rec(0, 8193)], 16384, complete=False)
    assert not top["satisfied"] and "not met at 16384" in top["action"]
    cut = ps.limit_verdict([_rec(0, 100, "length")], 2048)
    assert not cut["satisfied"] and cut["calls_not_normal"] == 1
    assert not ps.limit_verdict([_rec(0, 10)], 2048, complete=False)["satisfied"]


def _run(arm, limit, satisfied=True, over=0, invalid=False, strings=True, failures=0):
    return {"arm": arm, "output_limit": limit, "model_string_matches": strings, "invalid_above_5_percent": invalid,
            "transport_failures": failures,
            "limit_rule": {"satisfied": satisfied, "calls_over_half": over, "action": "x"}}


def test_pass_rule():
    ps = load_pilot_summary()
    v = ps.model_verdict("m", [_run("high", 2048, False, over=1), _run("high", 4096), _run("low", 4096)])
    assert v["passes"] and v["limit"] == 4096 and v["verdict"] == "passes at 4096"
    v = ps.model_verdict("m", [_run("high", 2048), _run("low", 2048, invalid=True)])
    assert not v["passes"] and "arm Low fails" in v["verdict"]
    v = ps.model_verdict("m", [_run("high", 2048, strings=False), _run("low", 2048)])
    assert not v["passes"] and "arm High fails" in v["verdict"]
    v = ps.model_verdict("m", [_run("high", lim, False, over=1) for lim in (2048, 4096, 8192, 16384)])
    assert not v["passes"] and v["limit"] is None and "not met in arm High at 16384" in v["verdict"]
    v = ps.model_verdict("m", [_run("high", 2048)])
    assert not v["passes"] and "arm Low not yet piloted" in v["verdict"]
    v = ps.model_verdict("m", [_run("high", 2048), _run("low", 4096)])  # Low must run at the model's limit
    assert not v["passes"]


def test_replacement_rule_is_fixed_in_the_table():
    """A first choice that does not pass is replaced by its family's replacement, and no third model exists."""
    for family, first in FIRST.items():
        repl = [k for k, c in s2cfg.STUDY2B_ENTRIES.items() if c.get("replaces") == first]
        assert {k.split("@")[0] for k in repl} == {REPLACEMENT[family]}
    assert len({c["model"] for c in s2cfg.STUDY2B_ENTRIES.values()}) == 6


# ---------------------------------------------------------------------------
# Arms and the three sizes of arm High (protocol 3.2)
# ---------------------------------------------------------------------------

ALL_CTX = list(s2cfg.CONTEXT_ORDER)
CUE = list(s2cfg.STUDY2B_CUE_CONTEXTS)
ALL_CODES = list(s2cfg.CONDITION_CODES)
PRIM = list(s2cfg.STUDY2B_PRIMARY_CODES)


@pytest.mark.parametrize("study, arm, size, rep, ctx, codes, ok", [
    ("S2B-2026", "high", "full", 1, ALL_CTX, ALL_CODES, True),
    ("S2B-2026", "high", "full", 2, CUE, ["s2b", "s2x", "s2l", "s2xl"], True),
    ("S2B-2026", "high", "rep1", 1, ALL_CTX, ALL_CODES, True),
    ("S2B-2026", "high", "rep1", 2, CUE, ["s2b"], False),
    ("S2B-2026", "high", "primary", 1, CUE, PRIM, True),
    ("S2B-2026", "high", "primary", 1, ALL_CTX, PRIM, False),
    ("S2B-2026", "high", "primary", 1, CUE, ALL_CODES, False),
    ("S2B-2026", "high", "primary", 2, CUE, PRIM, False),
    ("S2B-2026", "high", None, 1, ALL_CTX, ALL_CODES, False),
    ("S2B-2026", "low", None, 1, ALL_CTX, ALL_CODES, True),
    ("S2B-2026", "low", "primary", 1, CUE, PRIM, False),  # arm Low is never reduced
    ("S2B-2026", None, None, 1, ALL_CTX, ALL_CODES, False),
    ("S2B-PILOT", "high", None, 1, ["german"], ALL_CODES, True),
    ("S2B-PILOT", "high", "rep1", 1, ["german"], ALL_CODES, False),
    ("S2-2026", None, None, 1, ALL_CTX, ALL_CODES, True),
    ("S2-2026", "high", None, 1, ALL_CTX, ALL_CODES, False),
])
def test_arm_and_size_rules(study, arm, size, rep, ctx, codes, ok):
    problems = s2b.arm_problems(study, arm, size, rep, ctx, codes)
    assert (problems == []) == ok, problems


def test_size_recorded():
    assert s2b.size_recorded("S2B-2026", "high", "primary") == "primary"
    assert s2b.size_recorded("S2B-2026", "low", None) == "full"
    assert s2b.size_recorded("S2B-PILOT", "high", None) is None and s2b.size_recorded("S2-2026", None, None) is None


def test_size_cells_and_calls():
    ps = load_pilot_summary()
    assert {z: 400 * len(ps.size_cells(z)) for z in ("full", "rep1", "primary")} == \
        {"full": 23_200, "rep1": 15_200, "primary": 10_000}


# ---------------------------------------------------------------------------
# Freeze check: Study 2b tags for the Study 2b study ids only
# ---------------------------------------------------------------------------

@pytest.fixture
def live_ok(monkeypatch, synthetic_prompts, synthetic_data, tmp_path):
    monkeypatch.setattr(rs, "DEFAULT_PROMPTS_DIR", synthetic_prompts)
    monkeypatch.setattr(rs, "DEFAULT_DATA_DIR", synthetic_data.parent)
    monkeypatch.setattr(rs, "git_tag_commit", lambda tag, root=None: "abc123")
    monkeypatch.setattr(rs, "git_head", lambda root=None: "def456")
    monkeypatch.setattr(rs, "git_is_ancestor", lambda a, d, root=None: a == "abc123")
    monkeypatch.setattr(rs, "code_files_changed_since", lambda c, root=None: [])
    f2 = tmp_path / "STUDY2_FREEZE.md"
    f2.write_text("- Code tag: v1.1.0-rc5\n", encoding="utf-8")
    f2b = tmp_path / "STUDY2B_FREEZE.md"
    f2b.write_text("- Code tag: v1.1.0-s2b2\n- Frozen output limit `claude-fable-5-2`: 2048\n", encoding="utf-8")
    return {"f2": f2, "f2b": f2b, "env": {"ANTHROPIC_API_KEY": "sk-ant-FAKEFAKEFAKEFAKE"}}


def live_args(tmp_path, prompts, data, study, model="claude-fable-5-2", provider="anthropic", limit="2048",
              arm="low", extra=()):
    argv = ["--study-id", study, "--run-id", "r", "--model", model, "--provider", provider,
            "--contexts", "german", "--prompts-dir", str(prompts), "--data-file", str(data),
            "--runs-root", str(tmp_path / "runs"), "--mode", "live", "--confirm-live", "--confirm-study", study,
            "--budget-ceiling", "43.8", *extra]
    if limit:
        argv += ["--output-limit", limit]
    if arm:
        argv += ["--arm", arm]
    args = rs.build_parser().parse_args(argv)
    args.contexts = ["german"]
    return args


def problems_for(args, live_ok, env=None):
    return rs.live_problems(args, freeze_file=live_ok["f2"], env=env or live_ok["env"], freeze_file_2b=live_ok["f2b"])


@pytest.mark.parametrize("study, arm", [("S2B-PILOT", "high"), ("S2B-PILOT", "low"), ("S2B-2026", "low")])
def test_study2b_ids_accept_study2b_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok, study, arm):
    assert problems_for(live_args(tmp_path, synthetic_prompts, synthetic_data, study, arm=arm), live_ok) == []


def test_study2b_high_research_needs_a_size(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-2026", arm="high")
    assert any("needs --arm-high-size" in p for p in problems_for(args, live_ok))
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-2026", arm="high",
                     extra=("--arm-high-size", "rep1"))
    assert problems_for(args, live_ok) == []


def test_study2b_ids_refuse_a_study2_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    live_ok["f2b"].write_text("- Code tag: v1.1.0-rc5\n", encoding="utf-8")
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-PILOT")
    assert any("does not belong to S2B-PILOT" in p for p in problems_for(args, live_ok))


def test_study2_ids_refuse_a_study2b_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok, monkeypatch):
    monkeypatch.setitem(s2cfg.MODELS, TEST_MODEL, {"provider": "openrouter", "decoding": {"max_tokens": 16}})
    live_ok["f2"].write_text("- Code tag: v1.1.0-s2b2\n", encoding="utf-8")
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2-2026", TEST_MODEL, "openrouter", None, None)
    assert any("does not belong to S2-2026" in p for p in problems_for(args, live_ok, {"OPENROUTER_API_KEY": FAKE_KEY}))


def test_study2b_refuses_study2_models_missing_arm_and_limit(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-PILOT", "claude-sonnet-4-6", limit=None, arm=None)
    problems = problems_for(args, live_ok)
    assert any("not in study2_config.STUDY2B_ENTRIES" in p for p in problems)
    assert any("needs --output-limit" in p for p in problems) and any("needs --arm" in p for p in problems)


def test_study2b_research_refuses_unfrozen_model(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-2026", "google/gemini-4-carbon", "openrouter")
    problems = problems_for(args, live_ok, {"OPENROUTER_API_KEY": FAKE_KEY})
    assert any("No frozen output limit for google/gemini-4-carbon" in p for p in problems)


def test_real_freeze_file_names_a_study2b_tag():
    tag = rs.freeze_tag(s2b.FREEZE_FILE_2B)
    assert tag is not None and re.fullmatch(s2cfg.STUDY2B_TAG_PATTERN, tag)


# ---------------------------------------------------------------------------
# Live runner path with a fake provider (no network)
# ---------------------------------------------------------------------------

class FakeResp:
    def __init__(self, status, payload):
        self.status_code, self._payload, self.text = status, payload, json.dumps(payload)

    def json(self):
        return self._payload


def payload(body, n, model=TEST_MODEL, out=150, reasoning=148, correct=lambda i: True):
    q = body["messages"][-1]["content"].split("\n\n")[-1]
    i = int(q.split("event ")[1].split(" ")[0])
    label = LABELS[i % 6] if correct(i) else LABELS[(i + 1) % 6]
    return 200, {"id": f"gen-{n}", "model": model,
                 "choices": [{"message": {"content": label}, "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 1000, "completion_tokens": out,
                           "completion_tokens_details": {"reasoning_tokens": reasoning}, "cost": 0.002}}


class FakeSession:
    def __init__(self, handler=None):
        self.calls, self.timeouts = [], []
        self.handler = handler or payload

    def post(self, url, json=None, timeout=None):
        self.calls.append(json)
        self.timeouts.append(timeout)
        return FakeResp(*self.handler(json, len(self.calls)))


@pytest.fixture
def s2b_env(monkeypatch):
    monkeypatch.setattr(rs, "live_problems", lambda *a, **k: [])
    monkeypatch.setattr(rs, "load_dotenv", lambda *a, **k: None)
    for arm in ("low", "high"):
        monkeypatch.setitem(s2cfg.STUDY2B_ENTRIES, f"{TEST_MODEL}@{arm}", {
            "provider": "openrouter", "role": "confirmatory", "family": "Test", "choice": "first",
            "model": TEST_MODEL, "arm": arm,
            "decoding": {"temperature": None, "extra": {"reasoning": {"effort": arm}}},
            "prices_usd_per_m": {"input": 1.0, "output": 1.0, "cache_write": 1.0, "cache_read": 0.1},
            "estimated_cost_per_call_usd": None})
    return {"OPENROUTER_API_KEY": FAKE_KEY}


def s2b_args(tmp_path, prompts, data, *extra, study="S2B-PILOT", runs_root=None, limit="2048", arm="high",
             run="run-t", contexts=("german",)):
    argv = ["--study-id", study, "--run-id", run, "--model", TEST_MODEL, "--provider", "openrouter",
            "--contexts", *contexts, "--prompts-dir", str(prompts), "--data-file", str(data),
            "--runs-root", str(runs_root or tmp_path / "runs"), "--output-limit", limit, "--arm", arm,
            "--mode", "live", "--confirm-live", "--confirm-study", study, "--budget-ceiling", "43.8", *extra]
    args = rs.build_parser().parse_args(argv)
    args.contexts = [c for c in s2cfg.CONTEXT_ORDER if c in contexts]
    return args


def go(args, session, env, out=None):
    return rs.run(args, client=session, sleep=lambda s: None, env=env, out=(out.append if out is not None else lambda *a: None))


def test_pilot_run_records_arm_limit_and_timeout(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    session = FakeSession()
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "3")
    assert go(args, session, s2b_env) == rs.EXIT_OK
    assert len(session.calls) == 21 and all(b["max_tokens"] == 2048 for b in session.calls)
    assert all(b["reasoning"] == {"effort": "high"} and "temperature" not in b for b in session.calls)
    assert set(session.timeouts) == {600}
    run_dir = tmp_path / "runs/S2B-PILOT/run-t"
    m = json.loads((run_dir / "run_manifest.json").read_text())
    assert m["role"] == "confirmatory" and m["decoding"]["max_tokens"] == 2048 and m["arm"] == "high"
    assert m["arm_high_size"] is None
    rec = json.loads((run_dir / rs.model_subdir(TEST_MODEL) / "german_s2x_rep1.json").read_text())[0]
    assert rec["study_id"] == "S2B-PILOT" and rec["usage"]["reasoning_tokens"] == 148 and rec["synthetic"]


def test_pilot_pass_stops_at_the_first_call_over_half_the_limit(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    session = FakeSession(lambda b, n: payload(b, n, out=1025 if n == 4 else 300))
    out = []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data)
    assert go(args, session, s2b_env, out) == rs.EXIT_PAUSED
    assert len(session.calls) == 4 and any("more than half of the limit 2048" in o for o in out)
    events = [json.loads(l) for l in (tmp_path / "runs/S2B-PILOT/run-t/events.jsonl").read_text().splitlines()]
    assert events[-1]["event"] == "pause" and events[-1]["reason"] == "pilot_half_limit"
    # exactly half is allowed
    session = FakeSession(lambda b, n: payload(b, n, out=1024))
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", run="run-u")
    assert go(args, session, s2b_env) == rs.EXIT_OK


def test_half_limit_rule_does_not_stop_research_runs(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    session = FakeSession(lambda b, n: payload(b, n, out=1500))
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", "--arm-high-size", "full",
                    study="S2B-2026")
    assert go(args, session, s2b_env) == rs.EXIT_OK and len(session.calls) == 7


def test_manifest_records_size_and_resume_refuses_a_change(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", "--arm-high-size", "rep1",
                    study="S2B-2026")
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_OK
    m = json.loads((tmp_path / "runs/S2B-2026/run-t/run_manifest.json").read_text())
    assert m["arm"] == "high" and m["arm_high_size"] == "rep1"
    out = []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", "--arm-high-size", "full",
                    study="S2B-2026")
    assert go(args, FakeSession(), s2b_env, out) == rs.EXIT_REFUSED and any("arm_high_size" in o for o in out)
    out = []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", study="S2B-2026", arm="low")
    assert go(args, FakeSession(), s2b_env, out) == rs.EXIT_REFUSED and any("Resume refused" in o for o in out)


def test_low_arm_records_full_size(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", study="S2B-2026", arm="low")
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_OK
    m = json.loads((tmp_path / "runs/S2B-2026/run-t/run_manifest.json").read_text())
    assert m["arm"] == "low" and m["arm_high_size"] == "full"


def test_resume_refuses_a_changed_output_limit(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1")
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_OK
    out = []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", limit="4096")
    assert go(args, FakeSession(), s2b_env, out) == rs.EXIT_REFUSED and any("decoding" in o for o in out)


@pytest.mark.parametrize("study, extra", [("S2B-PILOT", ()), ("S2B-2026", ("--arm-high-size", "full"))])
def test_model_string_mismatch_pauses_study2b(tmp_path, synthetic_prompts, synthetic_data, s2b_env, study, extra):
    session = FakeSession(lambda b, n: payload(b, n, model="test/other", out=10))
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, *extra, study=study)
    assert go(args, session, s2b_env) == rs.EXIT_PAUSED and len(session.calls) == 1


def test_pilot_pauses_after_three_consecutive_transport_failures(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    session, out = FakeSession(lambda b, n: (502, {"error": "x"})), []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data)
    assert go(args, session, s2b_env, out) == rs.EXIT_PAUSED
    assert any("failed 3 calls in a row" in o for o in out) and len(session.calls) == 9


def test_pilot_spend_is_shared_by_all_pilot_runs(tmp_path):
    root = tmp_path / "runs"
    for study, run, model, cost in (("S2B-PILOT", "a", "m1", 3.0), ("S2B-PILOT", "b", "m2", 2.0),
                                    ("S2-PILOT", "c", "m1", 50.0), ("S2-2026", "d", "m1", 99.0)):
        (root / study / run).mkdir(parents=True)
        (root / study / run / "progress.json").write_text(json.dumps({"model_id": model, "running_cost_usd": cost}))
    assert rs.other_runs_cost(root, root / "S2B-PILOT" / "x", "S2B-PILOT", "m3") == pytest.approx(5.0)


def test_study2_openrouter_timeout_unchanged(tmp_path, synthetic_prompts, synthetic_data, monkeypatch):
    monkeypatch.setattr(rs, "live_problems", lambda *a, **k: [])
    monkeypatch.setattr(rs, "load_dotenv", lambda *a, **k: None)
    monkeypatch.setitem(s2cfg.MODELS, TEST_MODEL, {"provider": "openrouter", "decoding": {"temperature": 0,
                        "max_tokens": 16, "extra": {}}, "prices_usd_per_m": {"input": 1, "output": 1}})
    argv = ["--study-id", "S2-TEST", "--run-id", "r", "--model", TEST_MODEL, "--provider", "openrouter",
            "--contexts", "german", "--conditions", "s2b", "--prompts-dir", str(synthetic_prompts),
            "--data-file", str(synthetic_data), "--runs-root", str(tmp_path / "runs"), "--max-items", "1",
            "--mode", "live", "--confirm-live", "--confirm-study", "S2-TEST", "--budget-ceiling", "5"]
    args = rs.build_parser().parse_args(argv)
    args.contexts = ["german"]
    session = FakeSession(lambda b, n: payload(b, n, out=1, reasoning=0))
    assert go(args, session, {"OPENROUTER_API_KEY": FAKE_KEY}) == rs.EXIT_OK and session.timeouts == [120]


# ---------------------------------------------------------------------------
# An S2-2026 path is never read or written by a Study 2b command
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("study2_id", s2cfg.STUDY_IDS)
@pytest.mark.parametrize("flag", ["runs_root", "data_file", "results_dir", "prompts_dir"])
def test_runner_refuses_study2_paths(tmp_path, synthetic_prompts, synthetic_data, s2b_env, study2_id, flag):
    s2_dir = tmp_path / "elsewhere" / "study2_runs" / study2_id
    s2_dir.mkdir(parents=True)
    (s2_dir / "PROGRESS.md").write_text("Study 2 progress (must not be read or written)\n")
    before = sorted(p.name for p in s2_dir.rglob("*"))
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data)
    setattr(args, flag, str(s2_dir / "sub") if flag != "data_file" else str(s2_dir / "rows.json"))
    session, out = FakeSession(), []
    assert go(args, session, s2b_env, out) == rs.EXIT_REFUSED
    assert session.calls == [] and any("Study 2 folder" in o for o in out)
    assert sorted(p.name for p in s2_dir.rglob("*")) == before


def test_runner_refuses_a_symlink_into_study2(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    target = tmp_path / "main" / "study2_runs" / "S2-2026"
    target.mkdir(parents=True)
    link = tmp_path / "innocent_runs"
    os.symlink(target, link)
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, runs_root=link)
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_REFUSED and list(target.iterdir()) == []


def test_study2b_run_writes_only_its_own_study_folder(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    root = tmp_path / "runs"
    (root / "S2-2026" / "run-x").mkdir(parents=True)
    (root / "S2-2026" / "run-x" / "progress.json").write_text(json.dumps({"model_id": TEST_MODEL,
                                                                         "running_cost_usd": 999.0}))
    stamp = {p: p.stat().st_mtime_ns for p in (root / "S2-2026").rglob("*")}
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", "--arm-high-size", "full",
                    study="S2B-2026")
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_OK
    assert {p: p.stat().st_mtime_ns for p in (root / "S2-2026").rglob("*")} == stamp
    assert sorted(p.name for p in root.iterdir()) == ["S2-2026", "S2B-2026"]
    assert json.loads((root / "S2B-2026" / "run-t" / "progress.json").read_text())["running_cost_usd"] < 1


def test_guard_accepts_study2b_paths_and_ignores_study2_commands(tmp_path):
    s2b.refuse_study2_paths("S2B-2026", [tmp_path / "study2_runs" / "S2B-2026", None, REPO_ROOT / "data"])
    s2b.refuse_study2_paths("S2-2026", [tmp_path / "study2_runs" / "S2-2026"])
    with pytest.raises(s2b.Study2PathRefused):
        s2b.refuse_study2_paths("S2B-PILOT", [tmp_path / "study2_runs" / "S2-PILOT" / "x" / ".." / "y"])


# ---------------------------------------------------------------------------
# The pilot S2B-PILOT is never analysed (Study 2 analysis entry point)
# ---------------------------------------------------------------------------

def test_analysis_entry_refuses_the_pilot(tmp_path, capsys):
    with pytest.raises(sa.AnalysisRefused, match="S2B-PILOT"):
        s2ba.check_request("S2B-PILOT", [tmp_path])
    assert s2ba.main(["--study-id", "S2B-PILOT", "--runs-root", str(tmp_path), "--out-dir", str(tmp_path / "o")]) == 2
    assert "ineligible" in capsys.readouterr().out and not (tmp_path / "o").exists()


@pytest.mark.parametrize("study", ["S2-2026", "S2-PILOT", "S2B-TEST"])
def test_analysis_entry_refuses_other_studies(tmp_path, study):
    with pytest.raises(sa.AnalysisRefused):
        s2ba.check_request(study, [tmp_path])


def test_analysis_entry_refuses_study2_paths(tmp_path):
    with pytest.raises(sa.AnalysisRefused, match="Study 2 folder"):
        s2ba.check_request("S2B-2026", [tmp_path / "study2_runs" / "S2-2026"])
    assert s2ba.main(["--study-id", "S2B-2026", "--runs-root", str(tmp_path / "S2-2026")]) == 2


def test_unchanged_analysis_refuses_pilot_records(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "2")
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_OK
    with pytest.raises(sa.AnalysisRefused, match="synthetic"):
        sa.load_study2(tmp_path / "runs", "S2B-PILOT")


# ---------------------------------------------------------------------------
# Reasoning contrast (protocol 3.3) on synthetic records with a known answer
# ---------------------------------------------------------------------------

N_BOOT = 400


def arm_cells(thresholds, reasoning, rep2_thresholds=None, context="german", size=None):
    cells = {1: {context: sa.synthetic_cells(400, thresholds)}}
    if rep2_thresholds:
        cells[2] = {context: sa.synthetic_cells(400, rep2_thresholds)}
    for rep in cells.values():
        for cell in rep[context].values():
            for r in cell.values():
                r["usage"] = {"reasoning_tokens": reasoning}
    return {"run_id": f"run-{reasoning}", "size": size, "manifest": {}, "cells": cells}


LOW_T = {"s2a": 180, "s2b": 200, "s2x": 240, "s2l": 220, "s2xl": 260, "s2m": 210, "s2h": 250}
HIGH_T = {"s2a": 200, "s2b": 220, "s2x": 300, "s2l": 230, "s2xl": 300, "s2m": 220, "s2h": 270}


def test_reasoning_contrast_known_answer():
    high = arm_cells(HIGH_T, 600, rep2_thresholds=HIGH_T, size="full")
    low = arm_cells(LOW_T, 5, rep2_thresholds=LOW_T)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    assert res["informative_about_reasoning"] and res["marking"] == ""
    by = {r["contrast"]: r for r in res["contrasts"]}
    expected = {("s2x", "s2b"): (80 - 40) / 400, ("s2l", "s2b"): (10 - 20) / 400,
                ("s2xl", "s2x"): (0 - 20) / 400, ("s2x", "s2m"): (80 - 30) / 400}
    for (a, b), value in expected.items():
        r = by[f"{a} - {b}"]
        assert r["accuracy_diff"] == pytest.approx(value) and r["n_items"] == 400
        assert r["accuracy_ci95_low"] <= value <= r["accuracy_ci95_high"]
    conds = {r["condition"]: r for r in res["conditions"]}
    assert set(conds) == set(sa.CODES)
    for code in sa.CODES:
        assert conds[code]["accuracy_diff"] == pytest.approx((HIGH_T[code] - LOW_T[code]) / 400)
    r = by["s2x - s2b"]
    assert r["mean_reasoning_tokens_high"] == 600 and r["mean_reasoning_tokens_low"] == 5
    assert r["replicate_agreement_high"] == 1.0 and r["replicate_agreement_low"] == 1.0


def test_reasoning_contrast_matches_the_arm_contrasts():
    """The difference of contrasts equals the difference of the two arms' own Study 2 contrasts."""
    high, low = arm_cells(HIGH_T, 600), arm_cells(LOW_T, 5)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    for r in res["contrasts"]:
        a, b = r["contrast"].split(" - ")
        h = sa.contrast(high["cells"][1]["german"], a, b, n_boot=N_BOOT)["accuracy_diff"]
        lo = sa.contrast(low["cells"][1]["german"], a, b, n_boot=N_BOOT)["accuracy_diff"]
        assert r["accuracy_diff"] == pytest.approx(h - lo)


def test_reasoning_contrast_marks_uninformative():
    res = rc.analyse_model("m", {"high": arm_cells(HIGH_T, 0), "low": arm_cells(LOW_T, 0)}, n_boot=N_BOOT)
    assert not res["informative_about_reasoning"] and "uninformative about reasoning" in res["marking"]
    assert all(r["marking"] == res["marking"] for r in res["contrasts"] + res["conditions"])
    assert res["contrasts"]  # still reported


@pytest.mark.parametrize("size, high_codes, high_rep2, n_conditions", [
    ("full", sa.CODES, True, 7), ("rep1", sa.CODES, False, 7), ("primary", s2cfg.STUDY2B_PRIMARY_CODES, False, 5)])
def test_reasoning_contrast_handles_each_size(size, high_codes, high_rep2, n_conditions):
    th = {c: HIGH_T[c] for c in high_codes}
    high = arm_cells(th, 600, rep2_thresholds=th if high_rep2 else None, size=size)
    low = arm_cells(LOW_T, 5, rep2_thresholds=LOW_T)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    assert res["arm_high_size"] == size and len(res["contrasts"]) == 4
    assert len(res["conditions"]) == n_conditions
    r = res["contrasts"][0]
    if high_rep2:
        assert r["replicate_agreement_high"] == 1.0
    else:
        assert r["replicate_agreement_high"] is None and "limited to replicate 1" in r["replicate_agreement_note"]


def test_reasoning_contrast_keeps_clusters_across_arms():
    """Items missing in either arm drop out of the estimand for both (complete rows only)."""
    high, low = arm_cells(HIGH_T, 600), arm_cells(LOW_T, 5)
    for i in range(10):
        r = low["cells"][1]["german"]["s2b"][i]
        r.update(predicted_emotion=None, valid=False, correct=False, transport_failure=True)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    by = {r["contrast"]: r for r in res["contrasts"]}
    assert by["s2x - s2b"]["n_items"] == 390 and by["s2x - s2m"]["n_items"] == 400


def test_reasoning_contrast_refuses_pilot_and_study2_paths(tmp_path):
    with pytest.raises(sa.AnalysisRefused, match="S2B-PILOT"):
        rc.check_request("S2B-PILOT", [tmp_path])
    with pytest.raises(sa.AnalysisRefused):
        rc.check_request("S2-2026", [tmp_path])
    with pytest.raises(sa.AnalysisRefused, match="Study 2 folder"):
        rc.check_request("S2B-2026", [tmp_path / "x" / "S2-2026"])
    assert rc.main(["--study-id", "S2B-PILOT", "--runs-root", str(tmp_path)]) == 2
    assert rc.main(["--runs-root", str(tmp_path / "S2-2026"), "--out-dir", str(tmp_path / "o")]) == 2
    assert not (tmp_path / "o").exists()


def _real_data(tmp_path, n=40):
    d = tmp_path / "data"
    d.mkdir()
    rows = [{"text_eng": f"How would you feel if event {i} happened?", "emotion_eng": LABELS[i % 6],
             "sentiment_eng": "neutral"} for i in range(n)]
    (d / "german_eng.json").write_text(json.dumps(rows), encoding="utf-8")
    return d


def test_reasoning_contrast_end_to_end(tmp_path, synthetic_prompts, s2b_env, monkeypatch):
    """Runner records of both arms (not synthetic) through the loader to the written tables."""
    data = _real_data(tmp_path)
    df = data / "german_eng.json"
    hi = s2b_args(tmp_path, synthetic_prompts, df, "--arm-high-size", "rep1", study="S2B-2026", run="run-high")
    lo = s2b_args(tmp_path, synthetic_prompts, df, study="S2B-2026", arm="low", run="run-low")
    assert go(hi, FakeSession(lambda b, n: payload(b, n, out=300, reasoning=290)), s2b_env) == rs.EXIT_OK
    assert go(lo, FakeSession(lambda b, n: payload(b, n, out=5, reasoning=0, correct=lambda i: i % 2 == 0)),
              s2b_env) == rs.EXIT_OK
    monkeypatch.setattr(rc.ref, "N_BOOT", N_BOOT)
    out = tmp_path / "analysis"
    report = rc.run("S2B-2026", tmp_path / "runs", data, out, n_boot=N_BOOT)
    m = report["models"][0]
    assert m["arm_high_size"] == "rep1" and m["informative_about_reasoning"]
    assert all(r["accuracy_diff"] == pytest.approx(0.5) for r in m["conditions"])
    assert all(r["accuracy_diff"] == pytest.approx(0.0) for r in m["contrasts"])
    assert {p.name for p in out.iterdir()} == {"reasoning_contrast.json", "reasoning_contrast_primary.csv",
                                              "reasoning_contrast_conditions.csv", "REASONING_CONTRAST.md"}


def test_reasoning_contrast_applies_the_missing_data_gate(tmp_path, synthetic_prompts, s2b_env, monkeypatch):
    """Codex review 1.3 (W1_007): a cell with more than four missing items and no recorded resume pass is refused by
    the reasoning entry point, with the gate of the within-arm analysis (study2_analysis.check_missing_gate)."""
    data = _real_data(tmp_path)
    df = data / "german_eng.json"
    hi = s2b_args(tmp_path, synthetic_prompts, df, "--arm-high-size", "rep1", study="S2B-2026", run="run-high")
    lo = s2b_args(tmp_path, synthetic_prompts, df, study="S2B-2026", arm="low", run="run-low")
    s2x_text = (synthetic_prompts / "germany_s2x.txt").read_text().strip()

    def five_fail(b, n):                     # items 0 to 4 of s2x never answer, also not in the end-of-cell pass
        q = b["messages"][-1]["content"]
        if b["messages"][0]["content"] == s2x_text and int(q.split("event ")[1].split(" ")[0]) < 5:
            return 503, {"error": "unavailable"}
        return payload(b, n, out=5, reasoning=0)
    assert go(hi, FakeSession(lambda b, n: payload(b, n, out=300, reasoning=290)), s2b_env) == rs.EXIT_OK
    assert go(lo, FakeSession(five_fail), s2b_env) == rs.EXIT_OK
    monkeypatch.setattr(rc.ref, "N_BOOT", N_BOOT)
    mpath = tmp_path / "runs" / "S2B-2026" / "run-low" / "run_manifest.json"
    man = json.loads(mpath.read_text())
    assert man["cells"]["german|s2x|rep1"]["resume_pass"]["done"]          # the runner records its pass
    rc.run("S2B-2026", tmp_path / "runs", data, tmp_path / "ok", n_boot=N_BOOT)
    del man["cells"]["german|s2x|rep1"]["resume_pass"]                     # a run stopped before the pass
    mpath.write_text(json.dumps(man))
    with pytest.raises(sa.AnalysisRefused, match="5 missing items of 40"):
        rc.run("S2B-2026", tmp_path / "runs", data, tmp_path / "refused", n_boot=N_BOOT)
    assert not (tmp_path / "refused").exists()


def test_reasoning_contrast_loader_refuses_synthetic_and_duplicate_runs(tmp_path, synthetic_prompts, synthetic_data,
                                                                       s2b_env):
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", study="S2B-2026", arm="low")
    assert go(args, FakeSession(), s2b_env) == rs.EXIT_OK
    with pytest.raises(sa.AnalysisRefused, match="synthetic"):
        rc.load_arms(tmp_path / "runs", "S2B-2026")
    data = _real_data(tmp_path)
    for run in ("run-a", "run-b"):
        a = s2b_args(tmp_path, synthetic_prompts, data / "german_eng.json", "--max-items", "1", study="S2B-2026",
                     arm="low", run=run, runs_root=tmp_path / "r2")
        assert go(a, FakeSession(), s2b_env) == rs.EXIT_OK
    with pytest.raises(sa.AnalysisRefused, match="one run id per model and arm"):
        rc.load_arms(tmp_path / "r2", "S2B-2026")


# ---------------------------------------------------------------------------
# Reasoning uptake (protocol 1.2 Section 3.3)
# ---------------------------------------------------------------------------

def set_reasoning(arm, codes, k, tokens=50):
    """Calls with index < k in the given codes bill `tokens` reasoning tokens; every other call bills 0."""
    for code in codes:
        for i, r in arm["cells"][1]["german"][code].items():
            r["usage"] = {"reasoning_tokens": tokens if i < k else 0}


def rows_by(res):
    return ({r["contrast"]: r for r in res["contrasts"]}, {r["condition"]: r for r in res["conditions"]})


@pytest.mark.parametrize("k, share, marked", [(200, 0.5, False), (199, 199 / 400, True), (201, 201 / 400, False),
                                              (400, 1.0, False), (0, 0.0, True)])
def test_reasoning_uptake_share_and_mark(k, share, marked):
    high, low = arm_cells(HIGH_T, 0), arm_cells(LOW_T, 0)
    set_reasoning(high, sa.CODES, k)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    contrasts, conditions = rows_by(res)
    for r in list(contrasts.values()) + list(conditions.values()):
        assert r["reasoning_share_high"] == pytest.approx(share) and r["reasoning_share_low"] == 0.0
        assert r["low_reasoning_uptake"] is marked
        assert r["uptake_marking"] == ("low reasoning uptake" if marked else "")


def test_reasoning_uptake_uses_the_cells_of_the_estimand():
    """The share of s2x - s2b counts the replicate 1 calls of s2x and s2b in each arm, nothing else."""
    high, low = arm_cells(HIGH_T, 0), arm_cells(LOW_T, 0)
    set_reasoning(high, ["s2x"], 400)            # every s2x call reasons, s2b none: share 400 / 800
    set_reasoning(high, ["s2l", "s2xl"], 100)    # s2xl - s2x: 100 + 400 = 500 of 800; s2l - s2b: 100 of 800
    set_reasoning(low, ["s2b"], 40)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    contrasts, conditions = rows_by(res)
    assert contrasts["s2x - s2b"]["reasoning_share_high"] == 0.5 and not contrasts["s2x - s2b"]["low_reasoning_uptake"]
    assert contrasts["s2x - s2b"]["reasoning_share_low"] == pytest.approx(40 / 800)
    assert contrasts["s2l - s2b"]["reasoning_share_high"] == pytest.approx(100 / 800)
    assert contrasts["s2l - s2b"]["low_reasoning_uptake"]
    assert contrasts["s2xl - s2x"]["reasoning_share_high"] == pytest.approx(500 / 800)
    assert contrasts["s2x - s2m"]["reasoning_share_high"] == 0.5
    assert conditions["s2x"]["reasoning_share_high"] == 1.0 and conditions["s2b"]["reasoning_share_high"] == 0.0
    assert conditions["s2b"]["low_reasoning_uptake"] and not conditions["s2x"]["low_reasoning_uptake"]
    assert conditions["s2b"]["reasoning_share_low"] == pytest.approx(40 / 400)


def test_reasoning_uptake_ignores_transport_failures_and_replicate_2():
    high = arm_cells(HIGH_T, 0, rep2_thresholds=HIGH_T, size="full")
    low = arm_cells(LOW_T, 0)
    set_reasoning(high, sa.CODES, 200)
    for code in sa.CODES:                         # replicate 2 reasons everywhere: must not count
        for r in high["cells"][2]["german"][code].values():
            r["usage"] = {"reasoning_tokens": 500}
    for i in range(200, 210):                     # ten non-reasoning calls fail: 200 of 390 answered
        high["cells"][1]["german"]["s2a"][i].update(transport_failure=True, valid=False, usage={})
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    _, conditions = rows_by(res)
    assert conditions["s2a"]["reasoning_share_high"] == pytest.approx(200 / 390)
    assert conditions["s2b"]["reasoning_share_high"] == 0.5


def test_zero_uptake_model_carries_both_marks():
    """A model whose arm High never bills reasoning: share 0, low uptake, and uninformative about reasoning."""
    res = rc.analyse_model("m", {"high": arm_cells(HIGH_T, 0), "low": arm_cells(LOW_T, 0)}, n_boot=N_BOOT)
    for r in res["contrasts"] + res["conditions"]:
        assert r["reasoning_share_high"] == 0.0 and r["low_reasoning_uptake"]
        assert r["marking"].startswith("uninformative about reasoning")
    md = rc.markdown({"models": [res], "models_without_both_arms": [], "resampling": {"n_boot": N_BOOT, "seed": 42}})
    assert "low reasoning uptake" in md and "0.000 / 0.000" in md


def test_uninformative_mark_unchanged_by_uptake():
    """High reasons on few calls (share below one half) but bills more per call than Low: low uptake only."""
    high, low = arm_cells(HIGH_T, 0), arm_cells(LOW_T, 0)
    set_reasoning(high, sa.CODES, 12, tokens=300)
    res = rc.analyse_model("m", {"high": high, "low": low}, n_boot=N_BOOT)
    assert res["informative_about_reasoning"] and res["marking"] == ""
    assert all(r["low_reasoning_uptake"] for r in res["contrasts"] + res["conditions"])


def test_half_limit_message_at_the_last_rung_names_the_replacement_rule():
    """Study 2b merge note 1."""
    last = max(rs.s2cfg.STUDY2B_OUTPUT_LIMITS)
    msg = rs.pilot_half_limit_message("german", "s2x", 3, last // 2 + 1, last)
    assert "last rung" in msg and "replacement rule of protocol 3.4" in msg and "double" not in msg
    msg = rs.pilot_half_limit_message("german", "s2x", 3, 1025, 2048)
    assert "double the limit and repeat the pass under a new run id" in msg


def test_research_budget_counts_model_and_arm(tmp_path):
    """Study 2b merge note 4: a run of one arm counts nothing from the other arm of the same model, and still
    counts an earlier run of its own model and arm."""
    root = tmp_path / "runs"
    for run, model, arm, cost in (("high-1", "m1", "high", 7.0), ("low-1", "m1", "low", 11.0),
                                  ("high-other", "m2", "high", 13.0)):
        d = root / "S2B-2026" / run
        d.mkdir(parents=True)
        (d / "progress.json").write_text(json.dumps({"model_id": model, "running_cost_usd": cost}))
        (d / "run_manifest.json").write_text(json.dumps({"model_id": model, "arm": arm}))
    me = root / "S2B-2026" / "high-2"
    assert rs.other_runs_cost(root, me, "S2B-2026", "m1", "high") == pytest.approx(7.0)
    assert rs.other_runs_cost(root, me, "S2B-2026", "m1", "low") == pytest.approx(11.0)
    assert rs.other_runs_cost(root, me, "S2B-2026", "m3", "high") == 0.0


def test_freeze_check_allows_only_the_two_merge_note_6_folders(tmp_path):
    """Study 2b merge note 6: files under tools/independent_check_s2b/ and tools/ops_s2b/ do not count as a code
    change for the runner's freeze check; any other added .py file still does."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "a.txt").write_text("x")
    for args in (["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base"]):
        subprocess.run(["git", *args], cwd=tmp_path, check=True)
    for rel in ("tools/independent_check_s2b/x.py", "tools/ops_s2b/y.py", "tools/other.py"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("print(1)\n")
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    assert rs.code_files_changed_since("HEAD", tmp_path) == ["tools/other.py"]

