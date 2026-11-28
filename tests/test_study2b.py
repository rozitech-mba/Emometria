"""Study 2b tests (docs/STUDY2B_MISSION.md Section 4 items 3 and 4). No test calls a provider."""

import json
import os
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

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_TAG = "v1.1.0-rc5"
FAKE_KEY = "sk-or-v1-FAKEKEYFAKEKEYFAKEKEY0123456789abcdef"
TEST_MODEL = "test/fake-s2b-model"
LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]
FIRST = {"Anthropic": "claude-opus-5-5", "OpenAI": "openai/gpt-6.2-astra", "Google": "google/gemini-4-argon"}
REPLACEMENT = {"Anthropic": "claude-opus-5", "OpenAI": "openai/gpt-6.2-sol", "Google": "google/gemini-4-carbon"}


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, check=True).stdout.decode("utf-8")


def git_bytes(*args) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, check=True).stdout


# ---------------------------------------------------------------------------
# Item 3: identity with v1.1.0-rc5
# ---------------------------------------------------------------------------

IDENTICAL = ("tools/study1_reference.py", "study2_analysis.py", "study2_sensitivity.py", "study2_report.py",
             "study2_figures.py", "build_study2_prompts.py", "study2_guard.py", "study1_manifest.json",
             "run_experiment.py", "config.py", "requirements.txt", "requirements.lock",
             "docs/STUDY2_PROTOCOL.md")

# Code files that may differ from v1.1.0-rc5, each listed with its changed lines in docs/STUDY2B_FREEZE.md.
ALLOWED_MODIFIED = {"study2_config.py", "run_study2.py", "study2_providers.py", "__about__.py"}
ALLOWED_ADDED = {"study2b_guard.py", "study2b_analyse.py", "tools/s2b_pilot_summary.py", "tests/test_study2b.py"}


def tracked_at_tag(prefix: str) -> list:
    return [p for p in git("ls-tree", "-r", "--name-only", BASE_TAG, prefix).splitlines() if p]


@pytest.mark.parametrize("rel", tracked_at_tag("prompts/") + tracked_at_tag("data/") + list(IDENTICAL))
def test_byte_identical_to_rc5(rel):
    assert (REPO_ROOT / rel).read_bytes() == git_bytes("show", f"{BASE_TAG}:{rel}"), rel


def test_no_prompt_or_data_file_added():
    present = {str(p.relative_to(REPO_ROOT)) for d in ("prompts", "data") for p in (REPO_ROOT / d).rglob("*")
               if p.is_file() and p.name != ".DS_Store"}
    assert present == set(tracked_at_tag("prompts/") + tracked_at_tag("data/"))


def test_only_the_listed_code_files_differ_from_rc5():
    status = [line.split("\t") for line in git("diff", "--name-status", BASE_TAG).splitlines() if line]
    untracked = [p for p in git("ls-files", "--others", "--exclude-standard").splitlines() if p]
    modified = {p for s, p, *_ in status if s == "M" and rs._is_code_path(p)}
    added = {p for s, p, *_ in status if s == "A" and rs._is_code_path(p)}
    added |= {p for p in untracked if rs._is_code_path(p)}
    deleted = {p for s, p, *_ in status if s == "D"}
    assert modified <= ALLOWED_MODIFIED, modified - ALLOWED_MODIFIED
    assert added <= ALLOWED_ADDED, added - ALLOWED_ADDED
    assert not deleted


def test_study2_config_lines_untouched():
    """Every line of the rc5 configuration is still there, unchanged and in order (Study 2b only appends)."""
    old = git_bytes("show", f"{BASE_TAG}:study2_config.py")
    assert (REPO_ROOT / "study2_config.py").read_bytes().startswith(old)
    ns = {}
    exec(compile(old.decode("utf-8"), "rc5_study2_config", "exec"), ns)
    assert ns["MODELS"] == s2cfg.MODELS and ns["STUDY_IDS"] == s2cfg.STUDY_IDS
    assert not set(s2cfg.MODELS) & set(s2cfg.STUDY2B_MODELS)


def test_prompt_manifest_hash_matches_protocol():
    assert sa.hashlib.sha256((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_bytes()).hexdigest() == \
        "cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e"


# ---------------------------------------------------------------------------
# Item 4: model entries and decoding
# ---------------------------------------------------------------------------

def test_study2b_model_table():
    m = s2cfg.STUDY2B_MODELS
    assert set(m) == set(FIRST.values()) | set(REPLACEMENT.values())
    for family, model in FIRST.items():
        assert m[model]["family"] == family and m[model]["choice"] == "first"
    for family, model in REPLACEMENT.items():
        assert m[model]["family"] == family and m[model]["choice"] == "replacement"
        assert m[model]["replaces"] == FIRST[family]
    for model, cfg in m.items():
        assert cfg["role"] == "confirmatory"  # the analysis computes the primary family for this role
        assert cfg["provider"] == ("anthropic" if model.startswith("claude-") else "openrouter")
        assert "max_tokens" not in cfg["decoding"]  # set by the output-limit rule, never in the table
        assert cfg["estimated_cost_per_call_usd"] is None and cfg["budget_ceiling_usd"] is None
        assert all(v > 0 for v in cfg["prices_usd_per_m"].values())
        extra = cfg["decoding"]["extra"]
        if cfg["provider"] == "anthropic":
            assert extra == {"thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}
            assert cfg["decoding"]["temperature"] is None and "anthropic_version" not in cfg["decoding"]
        else:
            assert extra == {"reasoning": {"effort": "low"}}
            assert cfg["decoding"]["temperature"] == (0 if model.startswith("google/") else None)


def test_study_id_routing():
    assert s2b.models_for("S2B-PILOT") is s2cfg.STUDY2B_MODELS and s2b.models_for("S2B-2026") is s2cfg.STUDY2B_MODELS
    assert s2b.models_for("S2-2026") is s2cfg.MODELS and s2b.models_for("S2-PILOT") is s2cfg.MODELS
    assert s2b.is_pilot("S2B-PILOT") and s2b.is_pilot("S2-PILOT") and not s2b.is_pilot("S2B-2026")
    d = s2b.decoding_for("S2-2026", s2cfg.MODELS["claude-sonnet-4-6"], None)
    assert d is s2cfg.MODELS["claude-sonnet-4-6"]["decoding"]


@pytest.mark.parametrize("model", sorted(s2cfg.STUDY2B_MODELS))
def test_request_bodies(model):
    cfg = s2cfg.STUDY2B_MODELS[model]
    decoding = s2b.decoding_for("S2B-PILOT", cfg, 2048)
    body = providers.build_request_body(cfg["provider"], model, "SYS", "USER", decoding)
    assert body["max_tokens"] == 2048 and body["model"] == model
    if cfg["provider"] == "anthropic":
        assert body["thinking"] == {"type": "adaptive"} and body["output_config"] == {"effort": "low"}
        assert not set(body) & set(providers.SAMPLING_FIELDS)
        assert providers.request_headers("anthropic", decoding) == {}
        import inspect
        import anthropic
        params = inspect.signature(anthropic.Anthropic(api_key="x").messages.create).parameters
        assert all(k in params for k in providers.anthropic_sdk_kwargs(body))
    else:
        assert body["reasoning"] == {"effort": "low"} and body["usage"] == {"include": True}
        assert ("temperature" in body) == model.startswith("google/")


def test_anthropic_thinking_tokens_recorded():
    block = SimpleNamespace(type="text", text="joy")
    thinking = SimpleNamespace(type="thinking", thinking="")
    usage = SimpleNamespace(input_tokens=900, output_tokens=120, cache_creation_input_tokens=0,
                            cache_read_input_tokens=0, output_tokens_details=SimpleNamespace(thinking_tokens=117))
    resp = SimpleNamespace(content=[thinking, block], usage=usage, model="claude-opus-5-5", id="msg_1",
                           stop_reason="end_turn")
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: resp))
    r = providers.call("anthropic", client, {"model": "claude-opus-5-5"})
    assert r.raw_response_text == "joy" and r.usage["reasoning_tokens"] == 117 and r.usage["output_tokens"] == 120


# ---------------------------------------------------------------------------
# Item 4: output-limit rule (protocol Section 3.4)
# ---------------------------------------------------------------------------

def test_ladder():
    assert s2cfg.STUDY2B_OUTPUT_LIMITS == (2048, 4096, 8192)


@pytest.mark.parametrize("study, limit, ok", [
    ("S2B-PILOT", 2048, True), ("S2B-PILOT", 4096, True), ("S2B-PILOT", 8192, True),
    ("S2B-PILOT", None, False), ("S2B-PILOT", 1024, False), ("S2B-PILOT", 16384, False),
    ("S2-2026", 2048, False), ("S2-2026", None, True), ("S2-PILOT", None, True),
])
def test_output_limit_flag(tmp_path, study, limit, ok):
    problems = s2b.output_limit_problems(study, "claude-opus-5-5", limit, tmp_path / "absent.md")
    assert (problems == []) == ok, problems


def test_research_run_needs_the_frozen_limit(tmp_path):
    f = tmp_path / "STUDY2B_FREEZE.md"
    f.write_text("- Code tag: v1.1.0-s2b1\n- Frozen output limit `claude-opus-5-5`: 4096\n"
                 "- Frozen output limit `google/gemini-4-argon`: pending\n", encoding="utf-8")
    assert s2b.frozen_output_limits(f) == {"claude-opus-5-5": 4096}
    assert s2b.output_limit_problems("S2B-2026", "claude-opus-5-5", 4096, f) == []
    assert "differs from the limit frozen" in s2b.output_limit_problems("S2B-2026", "claude-opus-5-5", 2048, f)[0]
    assert "No frozen output limit" in s2b.output_limit_problems("S2B-2026", "google/gemini-4-argon", 2048, f)[0]


def _rec(i, out, finish="stop"):
    return {"index": i, "usage": {"output_tokens": out}, "finish_reason": finish}


def test_limit_rule_verdicts():
    import importlib.util
    spec = importlib.util.spec_from_file_location("s2bps", REPO_ROOT / "tools/s2b_pilot_summary.py")
    ps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ps)
    ok = ps.limit_verdict([_rec(0, 400), _rec(1, 1024, "end_turn")], 2048)
    assert ok["satisfied"] and "freeze the output limit at 2048" in ok["action"]
    dbl = ps.limit_verdict([_rec(0, 400), _rec(1, 1025)], 2048)
    assert not dbl["satisfied"] and dbl["calls_over_half"] == 1 and "double to 4096" in dbl["action"]
    rep = ps.limit_verdict([_rec(0, 4097)], 8192)
    assert not rep["satisfied"] and "replace the model" in rep["action"]
    cut = ps.limit_verdict([_rec(0, 100, "length")], 2048)
    assert not cut["satisfied"] and cut["calls_not_stop"] == 1


# ---------------------------------------------------------------------------
# Freeze check (mission 4.2): Study 2b tags for the Study 2b study ids only
# ---------------------------------------------------------------------------

@pytest.fixture
def live_ok(monkeypatch, synthetic_prompts, tmp_path):
    monkeypatch.setattr(rs, "DEFAULT_PROMPTS_DIR", synthetic_prompts)
    monkeypatch.setattr(rs, "git_tag_commit", lambda tag, root=None: "abc123")
    monkeypatch.setattr(rs, "git_head", lambda root=None: "def456")
    monkeypatch.setattr(rs, "git_is_ancestor", lambda a, d, root=None: a == "abc123")
    monkeypatch.setattr(rs, "code_files_changed_since", lambda c, root=None: [])
    f2 = tmp_path / "STUDY2_FREEZE.md"
    f2.write_text("- Code tag: v1.1.0-rc5\n", encoding="utf-8")
    f2b = tmp_path / "STUDY2B_FREEZE.md"
    f2b.write_text("- Code tag: v1.1.0-s2b1\n- Frozen output limit `claude-opus-5-5`: 2048\n", encoding="utf-8")
    return {"f2": f2, "f2b": f2b, "env": {"ANTHROPIC_API_KEY": "sk-ant-FAKEFAKEFAKEFAKE"}}


def live_args(tmp_path, prompts, data, study, model="claude-opus-5-5", provider="anthropic", limit="2048"):
    argv = ["--study-id", study, "--run-id", "r", "--model", model, "--provider", provider,
            "--contexts", "german", "--prompts-dir", str(prompts), "--data-file", str(data),
            "--runs-root", str(tmp_path / "runs"), "--mode", "live", "--confirm-live", "--confirm-study", study,
            "--budget-ceiling", "8.8"]
    if limit:
        argv += ["--output-limit", limit]
    return rs.build_parser().parse_args(argv)


@pytest.mark.parametrize("study", s2cfg.STUDY2B_IDS)
def test_study2b_ids_accept_study2b_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok, study):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, study)
    assert rs.live_problems(args, freeze_file=live_ok["f2"], env=live_ok["env"], freeze_file_2b=live_ok["f2b"]) == []


def test_study2b_ids_refuse_a_study2_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    live_ok["f2b"].write_text("- Code tag: v1.1.0-rc5\n", encoding="utf-8")
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-PILOT")
    problems = rs.live_problems(args, freeze_file=live_ok["f2"], env=live_ok["env"], freeze_file_2b=live_ok["f2b"])
    assert any("does not belong to S2B-PILOT" in p for p in problems)


def test_study2_ids_refuse_a_study2b_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok, monkeypatch):
    monkeypatch.setitem(s2cfg.MODELS, TEST_MODEL, {"provider": "openrouter", "decoding": {"max_tokens": 16}})
    live_ok["f2"].write_text("- Code tag: v1.1.0-s2b1\n", encoding="utf-8")
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2-2026", TEST_MODEL, "openrouter", None)
    problems = rs.live_problems(args, freeze_file=live_ok["f2"], env={"OPENROUTER_API_KEY": FAKE_KEY},
                                freeze_file_2b=live_ok["f2b"])
    assert any("does not belong to S2-2026" in p for p in problems)


def test_study2b_refuses_study2_models_and_missing_limit(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-PILOT", "claude-sonnet-4-6", limit=None)
    problems = rs.live_problems(args, freeze_file=live_ok["f2"], env=live_ok["env"], freeze_file_2b=live_ok["f2b"])
    assert any("not in study2_config.STUDY2B_MODELS" in p for p in problems)
    assert any("needs --output-limit" in p for p in problems)


def test_study2b_research_refuses_unfrozen_model(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, "S2B-2026", "google/gemini-4-argon", "openrouter")
    problems = rs.live_problems(args, freeze_file=live_ok["f2"], env={"OPENROUTER_API_KEY": FAKE_KEY},
                                freeze_file_2b=live_ok["f2b"])
    assert any("No frozen output limit for google/gemini-4-argon" in p for p in problems)


def test_real_freeze_file_names_a_study2b_tag():
    tag = rs.freeze_tag(s2b.FREEZE_FILE_2B)
    assert tag is not None and __import__("re").fullmatch(s2cfg.STUDY2B_TAG_PATTERN, tag)


# ---------------------------------------------------------------------------
# Live runner path with a fake provider (no network)
# ---------------------------------------------------------------------------

class FakeResp:
    def __init__(self, status, payload):
        self.status_code, self._payload, self.text = status, payload, json.dumps(payload)

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, handler=None):
        self.calls, self.handler = [], handler or self.default

    @staticmethod
    def default(body, n, model=TEST_MODEL):
        q = body["messages"][-1]["content"].split("\n\n")[-1]
        i = int(q.split("event ")[1].split(" ")[0])
        return 200, {"id": f"gen-{n}", "model": model,
                     "choices": [{"message": {"content": LABELS[i % 6]}, "finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 1000, "completion_tokens": 150,
                               "completion_tokens_details": {"reasoning_tokens": 148}, "cost": 0.002}}

    def post(self, url, json=None, timeout=None):
        self.calls.append(json)
        return FakeResp(*self.handler(json, len(self.calls)))


@pytest.fixture
def s2b_env(monkeypatch):
    monkeypatch.setattr(rs, "live_problems", lambda *a, **k: [])
    monkeypatch.setattr(rs, "load_dotenv", lambda *a, **k: None)
    monkeypatch.setitem(s2cfg.STUDY2B_MODELS, TEST_MODEL, {
        "provider": "openrouter", "role": "confirmatory", "family": "Test", "choice": "first",
        "decoding": {"temperature": None, "extra": {"reasoning": {"effort": "low"}}},
        "prices_usd_per_m": {"input": 1.0, "output": 1.0, "cache_write": 1.0, "cache_read": 0.1},
        "estimated_cost_per_call_usd": None})
    return {"OPENROUTER_API_KEY": FAKE_KEY}


def s2b_args(tmp_path, prompts, data, *extra, study="S2B-PILOT", runs_root=None, limit="2048"):
    argv = ["--study-id", study, "--run-id", "run-t", "--model", TEST_MODEL, "--provider", "openrouter",
            "--contexts", "german", "--prompts-dir", str(prompts), "--data-file", str(data),
            "--runs-root", str(runs_root or tmp_path / "runs"), "--output-limit", limit,
            "--mode", "live", "--confirm-live", "--confirm-study", study, "--budget-ceiling", "8.8", *extra]
    args = rs.build_parser().parse_args(argv)
    args.contexts = ["german"]
    return args


def test_pilot_run_records_limit_and_role(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    session = FakeSession()
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "3")
    assert rs.run(args, client=session, sleep=lambda s: None, env=s2b_env, out=lambda *a: None) == rs.EXIT_OK
    assert len(session.calls) == 21 and all(b["max_tokens"] == 2048 for b in session.calls)
    assert all(b["reasoning"] == {"effort": "low"} and "temperature" not in b for b in session.calls)
    run_dir = tmp_path / "runs/S2B-PILOT/run-t"
    m = json.loads((run_dir / "run_manifest.json").read_text())
    assert m["role"] == "confirmatory" and m["decoding"]["max_tokens"] == 2048
    rec = json.loads((run_dir / rs.model_subdir(TEST_MODEL) / "german_s2x_rep1.json").read_text())[0]
    assert rec["study_id"] == "S2B-PILOT" and rec["usage"]["reasoning_tokens"] == 148 and rec["synthetic"]


def test_resume_refuses_a_changed_output_limit(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1")
    assert rs.run(args, client=FakeSession(), sleep=lambda s: None, env=s2b_env, out=lambda *a: None) == rs.EXIT_OK
    out = []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", limit="4096")
    assert rs.run(args, client=FakeSession(), sleep=lambda s: None, env=s2b_env, out=out.append) == rs.EXIT_REFUSED
    assert any("decoding" in o for o in out)


@pytest.mark.parametrize("study", s2cfg.STUDY2B_IDS)
def test_model_string_mismatch_pauses_study2b(tmp_path, synthetic_prompts, synthetic_data, s2b_env, study):
    session = FakeSession(lambda b, n: FakeSession.default(b, n, model="test/other"))
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, study=study)
    assert rs.run(args, client=session, sleep=lambda s: None, env=s2b_env, out=lambda *a: None) == rs.EXIT_PAUSED
    assert len(session.calls) == 1


def test_pilot_pauses_after_three_consecutive_transport_failures(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    session = FakeSession(lambda b, n: (502, {"error": "x"}))
    out = []
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data)
    assert rs.run(args, client=session, sleep=lambda s: None, env=s2b_env, out=out.append) == rs.EXIT_PAUSED
    assert any("failed 3 calls in a row" in o for o in out) and len(session.calls) == 9


def test_pilot_spend_is_shared_by_all_pilot_runs(tmp_path):
    root = tmp_path / "runs"
    for study, run, model, cost in (("S2B-PILOT", "a", "m1", 3.0), ("S2B-PILOT", "b", "m2", 2.0),
                                    ("S2-PILOT", "c", "m1", 50.0), ("S2-2026", "d", "m1", 99.0)):
        (root / study / run).mkdir(parents=True)
        (root / study / run / "progress.json").write_text(json.dumps({"model_id": model, "running_cost_usd": cost}))
    me = root / "S2B-PILOT" / "x"
    assert rs.other_runs_cost(root, me, "S2B-PILOT", "m3") == pytest.approx(5.0)


# ---------------------------------------------------------------------------
# Item 4: an S2-2026 path is never read or written by a Study 2b command
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("study2_id", s2cfg.STUDY_IDS)
@pytest.mark.parametrize("flag", ["runs_root", "data_file", "results_dir", "prompts_dir"])
def test_runner_refuses_study2_paths(tmp_path, synthetic_prompts, synthetic_data, s2b_env, study2_id, flag):
    s2_dir = tmp_path / "elsewhere" / "study2_runs" / study2_id
    s2_dir.mkdir(parents=True)
    sentinel = s2_dir / "PROGRESS.md"
    sentinel.write_text("Study 2 progress (must not be read or written)\n")
    before = sorted(p.name for p in s2_dir.rglob("*"))
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data)
    setattr(args, flag, str(s2_dir / "sub") if flag != "data_file" else str(s2_dir / "rows.json"))
    session, out = FakeSession(), []
    assert rs.run(args, client=session, sleep=lambda s: None, env=s2b_env, out=out.append) == rs.EXIT_REFUSED
    assert session.calls == [] and any("Study 2 folder" in o for o in out)
    assert sorted(p.name for p in s2_dir.rglob("*")) == before


def test_runner_refuses_a_symlink_into_study2(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    target = tmp_path / "main" / "study2_runs" / "S2-2026"
    target.mkdir(parents=True)
    link = tmp_path / "innocent_runs"
    os.symlink(target, link)
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, runs_root=link)
    assert rs.run(args, client=FakeSession(), sleep=lambda s: None, env=s2b_env, out=lambda *a: None) == rs.EXIT_REFUSED
    assert list(target.iterdir()) == []


def test_study2b_run_writes_only_its_own_study_folder(tmp_path, synthetic_prompts, synthetic_data, s2b_env):
    root = tmp_path / "runs"
    (root / "S2-2026" / "run-x").mkdir(parents=True)
    (root / "S2-2026" / "run-x" / "progress.json").write_text(json.dumps({"model_id": TEST_MODEL,
                                                                         "running_cost_usd": 999.0}))
    stamp = {p: p.stat().st_mtime_ns for p in (root / "S2-2026").rglob("*")}
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "1", study="S2B-2026")
    assert rs.run(args, client=FakeSession(), sleep=lambda s: None, env=s2b_env, out=lambda *a: None) == rs.EXIT_OK
    assert {p: p.stat().st_mtime_ns for p in (root / "S2-2026").rglob("*")} == stamp
    assert sorted(p.name for p in root.iterdir()) == ["S2-2026", "S2B-2026"]
    progress = json.loads((root / "S2B-2026" / "run-t" / "progress.json").read_text())
    assert progress["running_cost_usd"] < 1  # the S2-2026 cost was not read into the Study 2b budget


def test_guard_accepts_study2b_paths_and_ignores_study2_commands(tmp_path):
    s2b.refuse_study2_paths("S2B-2026", [tmp_path / "study2_runs" / "S2B-2026", None, REPO_ROOT / "data"])
    s2b.refuse_study2_paths("S2-2026", [tmp_path / "study2_runs" / "S2-2026"])  # Study 2 commands unaffected
    with pytest.raises(s2b.Study2PathRefused):
        s2b.refuse_study2_paths("S2B-PILOT", [tmp_path / "study2_runs" / "S2-PILOT" / "x" / ".." / "y"])


# ---------------------------------------------------------------------------
# Item 4: the pilot S2B-PILOT is never analysed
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
    """Even through the Study 2 loader, S2B-PILOT records are refused (they are synthetic)."""
    args = s2b_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "2")
    assert rs.run(args, client=FakeSession(), sleep=lambda s: None, env=s2b_env, out=lambda *a: None) == rs.EXIT_OK
    with pytest.raises(sa.AnalysisRefused, match="synthetic"):
        sa.load_study2(tmp_path / "runs", "S2B-PILOT")
