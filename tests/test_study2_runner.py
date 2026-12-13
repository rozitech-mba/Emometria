"""W1 tests: core runner, guards, providers. No test calls a provider."""

import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import run_experiment
import run_study2 as rs
import study2_config as s2cfg
import study2_guard as guard
import study2_providers as providers

REPO_ROOT = Path(__file__).resolve().parent.parent
FAKE_KEY = "sk-or-v1-FAKEKEYFAKEKEYFAKEKEY0123456789abcdef"
TEST_MODEL = "test/fake-model-1"
LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]


# ---------------------------------------------------------------------------
# Helpers (package-local fixtures)
# ---------------------------------------------------------------------------

def make_args(tmp_path, prompts_dir, data_file, *extra, study="S2-TEST", run="run-test",
              conditions=("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h"), contexts=("german",)):
    argv = ["--study-id", study, "--run-id", run, "--model", TEST_MODEL, "--provider", "openrouter",
            "--contexts", *contexts, "--conditions", *conditions, "--prompts-dir", str(prompts_dir),
            "--data-file", str(data_file), "--runs-root", str(tmp_path / "runs"), *extra]
    args = rs.build_parser().parse_args(argv)
    args.contexts = [c for c in s2cfg.CONTEXT_ORDER if c in set(args.contexts)]
    return args


class FakeResp:
    def __init__(self, status, payload):
        self.status_code = status
        self._payload = payload
        self.text = json.dumps(payload)

    def json(self):
        return self._payload


class FakeSession:
    """Scripted OpenRouter session. handler(body, n) returns (status, payload)."""

    def __init__(self, handler=None):
        self.calls = []
        self.handler = handler or self.default

    @staticmethod
    def default(body, n):
        question = body["messages"][-1]["content"].split("\n\n")[-1]
        i = int(question.split("event ")[1].split(" ")[0])
        return 200, ok_payload(LABELS[i % 6].capitalize() + ".", n)

    def post(self, url, json=None, timeout=None):
        self.calls.append(json)
        status, payload = self.handler(json, len(self.calls))
        return FakeResp(status, payload)


def ok_payload(text, n, model=TEST_MODEL):
    return {"id": f"gen-{n}", "model": model,
            "choices": [{"message": {"content": text}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 1000, "completion_tokens": 2,
                      "completion_tokens_details": {"reasoning_tokens": 0}, "cost": 0.001}}


@pytest.fixture
def live_env(monkeypatch):
    """Live mode with every precondition satisfied by stubs; a fake key in the environment."""
    monkeypatch.setattr(rs, "live_problems", lambda *a, **k: [])
    monkeypatch.setitem(s2cfg.MODELS, TEST_MODEL, {
        "provider": "openrouter",
        "decoding": {"temperature": 0, "max_tokens": 16, "extra": {}},
        "prices_usd_per_m": {"input": 1.0, "output": 1.0, "cache_write": 1.0, "cache_read": 0.1},
        "estimated_cost_per_call_usd": None,
    })
    monkeypatch.setattr(rs, "load_dotenv", lambda *a, **k: None)
    return {"OPENROUTER_API_KEY": FAKE_KEY}


def run_live(args, env, session):
    args.mode = "live"
    args.confirm_live = True
    args.confirm_study = args.study_id
    if args.budget_ceiling is None:
        args.budget_ceiling = 1000.0
    return rs.run(args, client=session, sleep=lambda s: None, env=env, out=lambda *a: None)


def read_records(tmp_path, study, run, culture, code, rep=1, dry=False):
    base = tmp_path / "runs" / ("_dryrun" if dry else "") / study / run / rs.model_subdir(TEST_MODEL)
    return json.loads((base / f"{culture}_{code}_rep{rep}.json").read_text())


# ---------------------------------------------------------------------------
# Guards
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", guard.PROTECTED_DIRS)
def test_guard_refuses_protected_dirs(name):
    with pytest.raises(guard.ArchiveWriteRefused):
        guard.refuse_protected_output(REPO_ROOT / name / "sub")
    with pytest.raises(guard.ArchiveWriteRefused):
        guard.refuse_protected_output(REPO_ROOT / name)


def test_guard_allows_study2_runs_and_resolves_dotdot():
    assert guard.refuse_protected_output(REPO_ROOT / "study2_runs") == (REPO_ROOT / "study2_runs").resolve()
    with pytest.raises(guard.ArchiveWriteRefused):
        guard.refuse_protected_output(REPO_ROOT / "study2_runs" / ".." / "results")


def test_guard_refuses_protected_dir_that_is_a_symlink(tmp_path):
    # A checkout whose results/ is a symlink to an archive kept elsewhere (found by the external-test dry run).
    root, elsewhere = tmp_path / "repo", tmp_path / "archive"
    root.mkdir()
    elsewhere.mkdir()
    (root / "results").symlink_to(elsewhere, target_is_directory=True)
    for p in (root / "results", root / "results" / "sub", root / "study2_runs" / ".." / "results" / "x"):
        with pytest.raises(guard.ArchiveWriteRefused):
            guard.refuse_protected_output(p, repo_root=root)
    with pytest.raises(guard.ArchiveWriteRefused):
        guard.refuse_protected_output(elsewhere / "sub", repo_root=root)  # the target itself
    assert guard.refuse_protected_output(root / "study2_runs", repo_root=root) == (root / "study2_runs").resolve()


def test_legacy_cli_refuses_archive_output(tmp_path):
    args = SimpleNamespace(data_dir=str(REPO_ROOT / "data"), prompts_dir=str(REPO_ROOT / "prompts"),
                           output_dir=str(REPO_ROOT / "results"), model="claude-opus-4-6",
                           dry_run=True, provider="anthropic")
    with pytest.raises(guard.ArchiveWriteRefused):
        run_experiment.run_experiment(args)
    assert not (REPO_ROOT / "results" / "claude-opus-4-6").exists()


def _legacy_args(tmp_path, **over):
    a = SimpleNamespace(data_dir=str(REPO_ROOT / "data"), prompts_dir=str(REPO_ROOT / "prompts"),
                        output_dir=str(tmp_path / "runs"), model="claude-opus-4-6", provider="anthropic",
                        api_key="placeholder", culture="german", condition=3, max_items=1, rerun_invalid=False,
                        overwrite=False, dry_run=False)
    for k, v in over.items():
        setattr(a, k, v)
    return a


@pytest.mark.parametrize("rerun_invalid", [False, True])
def test_legacy_cli_refuses_mixing_a_practice_file_and_a_paid_run(tmp_path, monkeypatch, rerun_invalid):
    """Codex review of 1.1.0, section 5: dropping --dry-run must not continue the practice file with paid calls,
    and a dry run must not add practice predictions to a paid file. No call is made."""
    def no_call(**kw):
        raise AssertionError("a provider call was made")
    monkeypatch.setattr(run_experiment, "call_api", no_call)
    d = tmp_path / "runs" / run_experiment.model_subdir("claude-opus-4-6")
    d.mkdir(parents=True)
    f = d / "german_condition3.json"
    row = {"index": 0, "question": "q", "gold_emotion": "joy", "gold_sentiment": "positive", "valid": False,
           "correct": False, "usage": {}}
    f.write_text(json.dumps([{**row, "predicted_emotion": "DRYRUN"}]))
    with pytest.raises(SystemExit, match="practice"):
        run_experiment.run_experiment(_legacy_args(tmp_path, rerun_invalid=rerun_invalid))
    f.write_text(json.dumps([{**row, "predicted_emotion": "joy", "valid": True, "correct": True},
                             {**row, "index": 1, "predicted_emotion": "maybe"}]))
    before = f.read_bytes()
    with pytest.raises(SystemExit, match="paid predictions"):
        run_experiment.run_experiment(_legacy_args(tmp_path, dry_run=True, max_items=2, rerun_invalid=rerun_invalid))
    assert f.read_bytes() == before


def test_study1_default_model_sends_the_recorded_api_version():
    """W1_007 (UI merge note line 53): the Study 1 default model gets the API version of
    study2_config.STUDY1_ANTHROPIC_VERSIONS; the body is unchanged (tests/test_ui_request_body.py)."""
    msgs = [{"role": "user", "content": "q"}]
    k = run_experiment.anthropic_request_kwargs(None, msgs, "claude-opus-4-6")
    assert k["extra_headers"] == {"anthropic-version": "2023-06-01"} and k["extra_body"] == {"temperature": 0}
    assert run_experiment.anthropic_request_kwargs(None, msgs, "claude-sonnet-4-6")["extra_headers"] == \
        {"anthropic-version": "2023-06-01"}                      # from MODELS, as before
    assert "extra_headers" not in run_experiment.anthropic_request_kwargs(None, msgs, "claude-unlisted-model")


def test_legacy_gui_refuses_archive_output():
    app = pytest.importorskip("app")
    messages = []
    fake_self = SimpleNamespace(bridge=SimpleNamespace(message=SimpleNamespace(emit=messages.append)))
    config = {"data_dir": str(REPO_ROOT / "data"), "output_dir": str(REPO_ROOT / "primary_run_data"),
              "prompts_dir": str(REPO_ROOT / "prompts"), "model": "x"}
    with pytest.raises(guard.ArchiveWriteRefused) as exc:
        app.MainWindow._run_experiment(fake_self, config)
    assert "Choose another output folder" in str(exc.value)


def test_study1_manifest_verifies_and_detects_change(tmp_path):
    assert guard.verify_study1_manifest(REPO_ROOT) == []
    # A copy of the archive with one byte changed is detected.
    copy = tmp_path / "results"
    shutil.copytree(REPO_ROOT / "results", copy)
    f = copy / "openai--gpt-4o" / "german_condition3.json"
    f.write_bytes(f.read_bytes() + b" ")
    problems = guard.verify_study1_manifest(REPO_ROOT, results_dir=copy)
    assert problems == [f"hash changed: results/openai--gpt-4o/german_condition3.json "
                        f"(expected {guard.sha256_file(REPO_ROOT / 'results/openai--gpt-4o/german_condition3.json')[:12]}, "
                        f"found {guard.sha256_file(f)[:12]})"]


def test_runner_refuses_protected_runs_root(tmp_path, synthetic_prompts, synthetic_data):
    args = make_args(tmp_path, synthetic_prompts, synthetic_data)
    args.runs_root = str(REPO_ROOT / "appendix_d_probe" / "x")
    assert rs.run(args, out=lambda *a: None) == rs.EXIT_REFUSED


# ---------------------------------------------------------------------------
# Offline mode and dry-run isolation
# ---------------------------------------------------------------------------

def test_offline_constructs_no_client(tmp_path, synthetic_prompts, synthetic_data, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("a provider client was constructed in offline mode")
    monkeypatch.setattr(providers, "make_client", boom)
    import anthropic
    import requests
    monkeypatch.setattr(anthropic, "Anthropic", boom)
    monkeypatch.setattr(requests, "Session", boom)
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "5")
    assert rs.run(args, out=lambda *a: None) == rs.EXIT_OK


def test_dry_run_isolation_and_token_counts(tmp_path, synthetic_prompts, synthetic_data):
    args = make_args(tmp_path, synthetic_prompts, synthetic_data)
    assert rs.run(args, out=lambda *a: None) == rs.EXIT_OK
    runs = tmp_path / "runs"
    assert sorted(p.name for p in runs.iterdir()) == ["_dryrun"]
    recs = read_records(tmp_path, "S2-TEST", "run-test", "german", "s2x", dry=True)
    assert len(recs) == 60 and all(r["dry_run"] is True for r in recs)
    assert all(r["predicted_emotion"] is None and r["valid"] is False for r in recs)
    manifest = json.loads((runs / "_dryrun/S2-TEST/run-test/run_manifest.json").read_text())
    tc = manifest["token_counts"]["german|s2x|rep1"]
    assert tc["calls"] == 60 and "estimate" in tc["method"]
    assert tc["estimated_input_tokens_total"] == sum(r["token_estimate"]["estimated_input_tokens"] for r in recs)


# ---------------------------------------------------------------------------
# Live-mode refusals
# ---------------------------------------------------------------------------

def live_args(tmp_path, prompts_dir, data_file, **over):
    args = make_args(tmp_path, prompts_dir, data_file, study="S2-PILOT")
    args.mode = "live"
    args.confirm_live = True
    args.confirm_study = "S2-PILOT"
    args.budget_ceiling = 50.0
    args.model = TEST_MODEL
    for k, v in over.items():
        setattr(args, k, v)
    return args


@pytest.fixture
def live_ok(monkeypatch, synthetic_prompts, synthetic_data, tmp_path):
    """Every live precondition met: approved decisions, freeze tag at HEAD, model, key."""
    monkeypatch.setattr(rs, "DEFAULT_PROMPTS_DIR", synthetic_prompts)
    monkeypatch.setattr(rs, "DEFAULT_DATA_DIR", synthetic_data.parent)
    freeze = tmp_path / "STUDY2_FREEZE.md"
    freeze.write_text("# Freeze\n\n- Code tag: v1.1.0-rc1\n", encoding="utf-8")
    monkeypatch.setattr(rs, "git_tag_commit", lambda tag, root=None: "abc123")
    monkeypatch.setattr(rs, "git_head", lambda root=None: "def456")
    monkeypatch.setattr(rs, "git_is_ancestor", lambda a, d, root=None: a == "abc123")
    monkeypatch.setattr(rs, "code_files_changed_since", lambda c, root=None: [])
    monkeypatch.setitem(s2cfg.MODELS, TEST_MODEL, {"provider": "openrouter",
                                                   "decoding": {"temperature": 0, "max_tokens": 16}})
    return {"freeze": freeze, "env": {"OPENROUTER_API_KEY": FAKE_KEY}}


def test_live_preconditions_all_met(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data)
    assert rs.live_problems(args, freeze_file=live_ok["freeze"], env=live_ok["env"]) == []


@pytest.mark.parametrize("change, expected", [
    ({"confirm_live": False}, "--confirm-live"),
    ({"confirm_study": "S2-2026"}, "--confirm-study S2-PILOT"),
    ({"contexts": ["english", "german"]}, "not approved for context english"),
    ({"budget_ceiling": None}, "--budget-ceiling"),
    ({"model": "unknown/model"}, "not in study2_config.MODELS"),
])
def test_live_refusals(tmp_path, synthetic_prompts, synthetic_data, live_ok, change, expected):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, **change)
    problems = rs.live_problems(args, freeze_file=live_ok["freeze"], env=live_ok["env"])
    assert any(expected in p for p in problems), problems


def test_live_refuses_missing_freeze(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data)
    problems = rs.live_problems(args, freeze_file=tmp_path / "absent.md", env=live_ok["env"])
    assert any("missing or has no 'Code tag:'" in p for p in problems)


def test_live_refuses_mismatched_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok, monkeypatch):
    monkeypatch.setattr(rs, "git_is_ancestor", lambda a, d, root=None: False)
    args = live_args(tmp_path, synthetic_prompts, synthetic_data)
    problems = rs.live_problems(args, freeze_file=live_ok["freeze"], env=live_ok["env"])
    assert any("is not part of the current history" in p for p in problems)


def test_live_refuses_code_changed_since_the_tag(tmp_path, synthetic_prompts, synthetic_data, live_ok, monkeypatch):
    monkeypatch.setattr(rs, "code_files_changed_since", lambda c, root=None: ["run_study2.py"])
    args = live_args(tmp_path, synthetic_prompts, synthetic_data)
    problems = rs.live_problems(args, freeze_file=live_ok["freeze"], env=live_ok["env"])
    assert any("differ from the freeze tag" in p and "run_study2.py" in p for p in problems)


def test_code_path_filter_and_real_git_helpers():
    assert rs._is_code_path("run_study2.py") and rs._is_code_path("prompts/study2/germany_s2x.txt")
    assert rs._is_code_path("requirements.lock") and not rs._is_code_path("docs/CHECKPOINT_2_REPORT.md")
    head = rs.git_head(REPO_ROOT)
    if head is None:
        pytest.skip("not a git checkout (for example a source archive); the git helpers need one")
    assert rs.git_is_ancestor(head, head, REPO_ROOT)
    assert not rs.git_is_ancestor("0" * 40, head, REPO_ROOT)


def test_live_refuses_missing_key_and_unapproved_file(tmp_path, synthetic_prompts, synthetic_data, live_ok):
    (synthetic_prompts / "decisions.yaml").write_text("contexts:\n  german:\n    status: proposed\n")
    args = live_args(tmp_path, synthetic_prompts, synthetic_data)
    problems = rs.live_problems(args, freeze_file=live_ok["freeze"], env={})
    assert any("OPENROUTER_API_KEY is not set" in p for p in problems)
    assert any("not approved for context german" in p for p in problems)


def test_live_refusal_sends_nothing(tmp_path, synthetic_prompts, synthetic_data):
    session = FakeSession()
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--mode", "live")
    code = rs.run(args, client=session, env={}, out=lambda *a: None)
    assert code == rs.EXIT_REFUSED and session.calls == []


# ---------------------------------------------------------------------------
# Requests and records
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("code", s2cfg.CONDITION_CODES)
def test_request_construction_all_codes(synthetic_prompts, code):
    q = "How would you feel if a test happened?"
    req = rs.build_request(code, "german", q, synthetic_prompts)
    from tests.conftest import SYNTHETIC_PROMPTS
    assert req["system"] == SYNTHETIC_PROMPTS[code].strip()
    assert req["messages"] == [{"role": "user",
                                "content": f"{run_experiment.CLASSIFICATION_INSTRUCTION}\n\n{q}"}]
    decoding = {"temperature": 0, "max_tokens": 16}
    a = providers.build_request_body("anthropic", "m", req["system"], req["messages"][0]["content"], decoding)
    assert a["system"][0]["cache_control"] == {"type": "ephemeral"} and a["temperature"] == 0
    o = providers.build_request_body("openrouter", "m", req["system"], req["messages"][0]["content"], decoding)
    assert o["messages"][0] == {"role": "system", "content": req["system"]}
    assert o["messages"][1] == req["messages"][0]


def test_s2h_request_equals_study1_c3(tmp_path):
    d = tmp_path / "p"
    d.mkdir()
    shutil.copyfile(REPO_ROOT / "prompts" / "germany_uncited.txt", d / "germany_s2h.txt")
    q = "How would you feel if someone refused your gift before accepting it?"
    s2 = rs.build_request("s2h", "german", q, d)
    s1 = run_experiment.build_request(3, "german", q, "Germany",
                                      run_experiment.load_system_prompts(REPO_ROOT / "prompts"))
    assert s2["system"] == s1["system"] and s2["messages"] == s1["messages"]


@pytest.mark.parametrize("raw, parsed, valid", [
    # Study 1 strips punctuation from the ends of the whole string, then takes the first
    # word, so a comma after the first of several words stays and the answer is invalid.
    (" Neutral.", "neutral", True), ("JOY", "joy", True), ("anger, mostly", "anger,", False),
    ("I feel sad", "i", False), ("", "", False), (".", "", False), (None, None, False),
])
def test_parser_is_study1_normalisation(raw, parsed, valid):
    assert rs.parse_prediction(raw) == parsed
    assert (rs.parse_prediction(raw) in run_experiment.VALID_EMOTIONS) is valid


def _ctx():
    return {"study_id": "S2-TEST", "run_id": "r", "replicate": 1, "model_id": TEST_MODEL,
            "provider": "openrouter", "decoding": {"temperature": 0, "max_tokens": 16},
            "code_revision": "abc", "secrets": ()}


def test_record_schema_and_null_handling():
    item = {"text_eng": "Q?", "emotion_eng": "Joy ", "sentiment_eng": "positive"}
    resp = providers.ProviderResponse(raw_response_text="joy", provider_model_string=TEST_MODEL,
                                      provider_response_id=None, finish_reason=None,
                                      usage={"input_tokens": 10, "output_tokens": 1},
                                      latency_ms=5, retry_count=0)
    rec = rs.make_record(item=item, index=0, ctx=_ctx(), code="s2x", culture_key="german",
                         prompt_sha="p", user_message="u", body={"b": 1}, response=resp)
    assert set(rs.RECORD_FIELDS) <= set(rec)
    assert rec["gold_emotion"] == "joy" and rec["correct"] is True and rec["valid"] is True
    assert rec["provider_response_id"] is None and rec["finish_reason"] is None
    assert "provider_response_id" in rec["missing_fields"] and "finish_reason" in rec["missing_fields"]
    assert "usage.cache_read_input_tokens" in rec["missing_fields"]
    assert rec["usage"]["cache_read_input_tokens"] is None  # never inferred as 0


def test_invalid_stays_invalid():
    item = {"text_eng": "Q?", "emotion_eng": "neutral", "sentiment_eng": "neutral"}
    resp = providers.ProviderResponse("Neutrality", TEST_MODEL, "id", "stop", {}, 1, 0)
    rec = rs.make_record(item=item, index=0, ctx=_ctx(), code="s2x", culture_key="german",
                         prompt_sha="p", user_message="u", body={}, response=resp)
    assert rec["predicted_emotion"] == "neutrality" and not rec["valid"] and not rec["correct"]
    assert rec["raw_response_text"] == "Neutrality"


# ---------------------------------------------------------------------------
# Manifest, resume, interleaving, checkpointing, replicates
# ---------------------------------------------------------------------------

def test_manifest_contents(tmp_path, synthetic_prompts, synthetic_data, live_env):
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "3")
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_OK
    m = json.loads((tmp_path / "runs/S2-TEST/run-test/run_manifest.json").read_text())
    for key in ("model_id", "provider", "endpoint", "invocations", "data_files", "prompt_files",
                "decoding", "package_version", "python_version", "started_utc", "ended_utc",
                "counts", "interleave", "budget_ceiling_usd", "running_cost_usd"):
        assert key in m, key
    assert m["invocations"][0]["code_revision"]
    assert m["counts"]["items"] == 21 and m["counts"]["valid"] == 21
    assert m["data_files"]["german"]["sha256"] == guard.sha256_file(synthetic_data)
    assert m["prompt_files"]["german_s2x"]["sha256"] == guard.sha256_file(synthetic_prompts / "germany_s2x.txt")
    events = [json.loads(l)["event"] for l in (tmp_path / "runs/S2-TEST/run-test/events.jsonl").read_text().splitlines()]
    assert events[0] == "start" and "cell_incomplete" in events and events[-1] == "finish"
    assert (tmp_path / "runs/S2-TEST/PROGRESS.md").is_file()


def test_resume_positive(tmp_path, synthetic_prompts, synthetic_data, live_env):
    session = FakeSession()
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "10")
    assert run_live(args, live_env, session) == rs.EXIT_OK
    assert len(session.calls) == 70
    args = make_args(tmp_path, synthetic_prompts, synthetic_data)
    assert run_live(args, live_env, session) == rs.EXIT_OK
    assert len(session.calls) == 420  # 60 items x 7 conditions, nothing repeated
    recs = read_records(tmp_path, "S2-TEST", "run-test", "german", "s2l")
    assert [r["index"] for r in recs] == list(range(60))
    m = json.loads((tmp_path / "runs/S2-TEST/run-test/run_manifest.json").read_text())
    assert len(m["invocations"]) == 2


def _start_offline(tmp_path, synthetic_prompts, synthetic_data):
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "4")
    assert rs.run(args, out=lambda *a: None) == rs.EXIT_OK
    return tmp_path / "runs/_dryrun/S2-TEST/run-test"


@pytest.mark.parametrize("field, value", [
    ("study_id", "S2-OTHER"), ("model_id", "other/model"),
    ("decoding", {"temperature": 0.5, "max_tokens": 16, "extra": {}}),
])
def test_resume_refuses_manifest_mismatch(tmp_path, synthetic_prompts, synthetic_data, field, value):
    run_dir = _start_offline(tmp_path, synthetic_prompts, synthetic_data)
    mp = run_dir / "run_manifest.json"
    m = json.loads(mp.read_text())
    m[field] = value
    mp.write_text(json.dumps(m))
    out = []
    args = make_args(tmp_path, synthetic_prompts, synthetic_data)
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any(f"Resume refused: {field}" in o for o in out)


def test_resume_refuses_changed_data(tmp_path, synthetic_prompts, synthetic_data):
    _start_offline(tmp_path, synthetic_prompts, synthetic_data)
    rows = json.loads(synthetic_data.read_text())
    rows[0]["text_eng"] += " changed"
    synthetic_data.write_text(json.dumps(rows))
    out = []
    assert rs.run(make_args(tmp_path, synthetic_prompts, synthetic_data), out=out.append) == rs.EXIT_REFUSED
    assert any("data file for german changed" in o for o in out)


def test_resume_refuses_changed_prompt(tmp_path, synthetic_prompts, synthetic_data):
    _start_offline(tmp_path, synthetic_prompts, synthetic_data)
    (synthetic_prompts / "germany_s2x.txt").write_text("edited", encoding="utf-8")
    out = []
    assert rs.run(make_args(tmp_path, synthetic_prompts, synthetic_data), out=out.append) == rs.EXIT_REFUSED
    assert any("prompt file for german_s2x changed" in o for o in out)


def test_resume_refuses_tampered_record(tmp_path, synthetic_prompts, synthetic_data):
    run_dir = _start_offline(tmp_path, synthetic_prompts, synthetic_data)
    f = run_dir / rs.model_subdir(TEST_MODEL) / "german_s2b_rep1.json"
    recs = json.loads(f.read_text())
    recs[2]["prompt_sha256"] = "0" * 64
    f.write_text(json.dumps(recs))
    out = []
    assert rs.run(make_args(tmp_path, synthetic_prompts, synthetic_data), out=out.append) == rs.EXIT_REFUSED
    assert any("german_s2b_rep1.json record 2 has prompt_sha256" in o for o in out)


def test_resume_refuses_records_without_manifest(tmp_path, synthetic_prompts, synthetic_data):
    run_dir = _start_offline(tmp_path, synthetic_prompts, synthetic_data)
    (run_dir / "run_manifest.json").unlink()
    out = []
    assert rs.run(make_args(tmp_path, synthetic_prompts, synthetic_data), out=out.append) == rs.EXIT_REFUSED
    assert any("run_manifest.json is missing" in o for o in out)


def test_resume_refuses_changed_condition_set(tmp_path, synthetic_prompts, synthetic_data):
    _start_offline(tmp_path, synthetic_prompts, synthetic_data)
    out = []
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, conditions=("s2b", "s2x"))
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any("was started with conditions" in o for o in out)


def test_interleave_determinism_and_recording(tmp_path, synthetic_prompts, synthetic_data, live_env):
    m1, s1 = rs.interleave_seed("S2-2026", "a/b", "german", 1)
    m2, s2 = rs.interleave_seed("S2-2026", "a/b", "german", 2)
    assert m1 == "S2-2026|a/b|german|1" and s1 != s2
    o1 = rs.interleave_orders(s1, ["s2x", "s2b", "s2a"], 50)
    assert o1 == rs.interleave_orders(s1, ["s2a", "s2b", "s2x"], 50)  # order of the flag is irrelevant
    assert len({tuple(o) for o in o1}) > 1  # shuffled, not constant
    session = FakeSession()
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "5")
    assert run_live(args, live_env, session) == rs.EXIT_OK
    m = json.loads((tmp_path / "runs/S2-TEST/run-test/run_manifest.json").read_text())
    entry = m["interleave"]["german|rep1"]
    expected = rs.interleave_orders(entry["seed"], entry["codes"], 60)
    assert entry["orders"] == expected
    # Calls within each item follow the recorded order.
    sys_to_code = {(synthetic_prompts / f"germany_{c}.txt").read_text().strip(): c for c in s2cfg.CONDITION_CODES}
    issued = [sys_to_code[b["messages"][0]["content"]] for b in session.calls]
    assert issued == [c for i in range(5) for c in expected[i]]


def test_per_file_checkpointing(tmp_path, synthetic_prompts, synthetic_data, live_env, monkeypatch):
    sizes = []
    real = rs.checkpoint

    def spy(records_by_code, paths):
        sizes.append({c: len(r) for c, r in records_by_code.items()})
        real(records_by_code, paths)
    monkeypatch.setattr(rs, "checkpoint", spy)
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "30")
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_OK
    assert {c: 25 for c in s2cfg.CONDITION_CODES} in sizes
    for code in s2cfg.CONDITION_CODES:
        assert len(read_records(tmp_path, "S2-TEST", "run-test", "german", code)) == 30


def test_replicate_naming_and_restriction(tmp_path, synthetic_prompts, synthetic_data, live_env):
    out = []
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--replicate", "2")
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any("not run for s2a, s2m, s2h" in o for o in out)
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--replicate", "2", "--max-items", "2",
                     conditions=("s2b", "s2x", "s2l", "s2xl"))
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_OK
    d = tmp_path / "runs/S2-TEST/run-test" / rs.model_subdir(TEST_MODEL)
    assert sorted(p.name for p in d.iterdir()) == [f"german_{c}_rep2.json" for c in ("s2b", "s2l", "s2x", "s2xl")]
    assert all(r["replicate"] == 2 for r in read_records(tmp_path, "S2-TEST", "run-test", "german", "s2x", rep=2))


def test_replicate_2_refused_for_s2m(tmp_path, synthetic_prompts, synthetic_data):
    out = []
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--replicate", "2", conditions=("s2b", "s2m"))
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any("not run for s2m" in o for o in out)


def test_usa_without_cue_files_is_refused_for_s2l(tmp_path, synthetic_prompts, synthetic_data):
    out = []
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, contexts=("english",),
                     conditions=("s2b", "s2l"))
    assert rs.run(args, out=out.append) == rs.EXIT_REFUSED
    assert any("usa_s2l.txt" in o for o in out)


def test_usa_skips_unbuilt_conditions_per_prompt_manifest(tmp_path, synthetic_prompts, synthetic_data):
    (synthetic_prompts / "PROMPT_MANIFEST.json").write_text(json.dumps({"contexts": {
        "english": {"built_conditions": ["s2a", "s2b", "s2x"]},
        "german": {"built_conditions": list(s2cfg.CONDITION_CODES)}}}))
    out = []
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "2",
                     contexts=("english", "german"))
    assert rs.run(args, out=out.append) == rs.EXIT_OK
    assert any(o.startswith("english: s2l, s2xl, s2m, s2h not built") for o in out)
    d = tmp_path / "runs/_dryrun/S2-TEST/run-test" / rs.model_subdir(TEST_MODEL)
    assert sorted(p.name for p in d.glob("english_*")) == [f"english_{c}_rep1.json" for c in ("s2a", "s2b", "s2x")]
    assert len(list(d.glob("german_*"))) == 7


# ---------------------------------------------------------------------------
# Transport failures, pauses, budget, redaction
# ---------------------------------------------------------------------------

def test_transport_failure_recorded_and_end_of_cell_pass(tmp_path, synthetic_prompts, synthetic_data, live_env):
    state = {"item3_s2x_attempts": 0}
    s2x_text = (synthetic_prompts / "germany_s2x.txt").read_text().strip()

    def handler(body, n):
        q = body["messages"][-1]["content"]
        is_s2x = body["messages"][0]["content"] == s2x_text
        if is_s2x and "event 3 " in q:
            state["item3_s2x_attempts"] += 1
            if state["item3_s2x_attempts"] <= 3:  # fails all three attempts, recovers on the pass
                return 500, {"error": "server"}
        if is_s2x and "event 7 " in q:
            return 503, {"error": "unavailable"}  # never recovers
        return FakeSession.default(body, n)

    args = make_args(tmp_path, synthetic_prompts, synthetic_data)
    assert run_live(args, live_env, FakeSession(handler)) == rs.EXIT_OK
    recs = read_records(tmp_path, "S2-TEST", "run-test", "german", "s2x")
    assert recs[3]["transport_failure"] is False and recs[3]["valid"] is True
    r7 = recs[7]
    assert r7["transport_failure"] is True and r7["predicted_emotion"] is None and r7["valid"] is False
    assert r7["error_class"] == "http_503" and r7["retry_count"] == 2
    progress = (tmp_path / "runs/S2-TEST/PROGRESS.md").read_text()
    assert "german|s2x|rep1: items 7" in progress
    events = [json.loads(l) for l in (tmp_path / "runs/S2-TEST/run-test/events.jsonl").read_text().splitlines()]
    assert any(e["event"] == "end_of_cell_retry" and e["index"] == 3 and e["recovered"] for e in events)
    assert sum(e["event"] == "retry" for e in events) >= 6


def test_consecutive_failures_pause(tmp_path, synthetic_prompts, synthetic_data, live_env):
    args = make_args(tmp_path, synthetic_prompts, synthetic_data)
    out = []
    args.mode, args.confirm_live, args.confirm_study, args.budget_ceiling = "live", True, "S2-TEST", 100.0
    code = rs.run(args, client=FakeSession(lambda b, n: (502, {"error": "x"})), sleep=lambda s: None,
                  env=live_env, out=out.append)
    assert code == rs.EXIT_PAUSED
    assert any("failed 5 calls in a row" in o and "Resume with the same command" in o.replace("resume", "Resume") for o in out)
    progress = json.loads((tmp_path / "runs/S2-TEST/run-test/progress.json").read_text())
    assert progress["state"] == "paused"


def test_budget_pause(tmp_path, synthetic_prompts, synthetic_data, live_env):
    # 1000 input + 2 output tokens at 1 USD per M = 0.001002 USD per call; ceiling 0.02 USD
    # pauses at 90 percent (0.018 USD), i.e. on call 18.
    session = FakeSession()
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--budget-ceiling", "0.02")
    assert run_live(args, live_env, session) == rs.EXIT_PAUSED
    assert len(session.calls) == 18
    events = [json.loads(l) for l in (tmp_path / "runs/S2-TEST/run-test/events.jsonl").read_text().splitlines()]
    assert any(e["event"] == "pause" and e["reason"] == "budget" for e in events)
    # Everything issued before the pause is on disk.
    total = sum(len(read_records(tmp_path, "S2-TEST", "run-test", "german", c)) for c in s2cfg.CONDITION_CODES)
    assert total == 18


def test_end_of_cell_retries_obey_the_ceiling(tmp_path, synthetic_prompts, synthetic_data, live_env):
    """Codex review of 1.1.0: a retry of the end-of-cell pass is a paid call, checked like any other.
    Items 0-2 fail all three attempts; the 57 others cost 0.057114 USD, under 90 percent of 0.064 USD
    (0.0576). The first retry recovers and crosses it: the run pauses before the second retry."""
    attempts = {}

    def handler(body, n):
        i = int(body["messages"][-1]["content"].split("event ")[1].split(" ")[0])
        if i < 3:
            attempts[i] = attempts.get(i, 0) + 1
            if attempts[i] <= 3:
                return 500, {"error": "server"}
        return FakeSession.default(body, n)

    session = FakeSession(handler)
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--budget-ceiling", "0.064", conditions=("s2a",))
    assert run_live(args, live_env, session) == rs.EXIT_PAUSED
    assert len(session.calls) == 57 + 9 + 1
    events = [json.loads(l) for l in (tmp_path / "runs/S2-TEST/run-test/events.jsonl").read_text().splitlines()]
    assert [e["index"] for e in events if e["event"] == "end_of_cell_retry"] == [0]
    assert any(e["event"] == "pause" and e["reason"] == "budget" for e in events)


@pytest.mark.parametrize("ceiling", [float("inf"), float("nan"), -1.0, 0.0])
def test_live_refuses_a_ceiling_that_is_not_finite_and_positive(tmp_path, synthetic_prompts, synthetic_data,
                                                                live_ok, ceiling):
    args = live_args(tmp_path, synthetic_prompts, synthetic_data, budget_ceiling=ceiling)
    problems = rs.live_problems(args, freeze_file=live_ok["freeze"], env=live_ok["env"])
    assert any("finite positive number" in p for p in problems), problems


def test_a_resume_above_the_ceiling_makes_no_call(tmp_path, synthetic_prompts, synthetic_data, live_env):
    """Codex review of 1.1.0: the spending rule is checked before the first call of a resume, not only after it."""
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--budget-ceiling", "0.02")
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_PAUSED          # paused at 90 percent (18 calls)
    again = FakeSession()
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--budget-ceiling", "0.02")
    assert run_live(args, live_env, again) == rs.EXIT_PAUSED
    assert again.calls == []


def test_invalid_rate_pause(tmp_path, synthetic_prompts, synthetic_data, live_env):
    session = FakeSession(lambda b, n: (200, ok_payload("I am not sure", n)))
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, conditions=("s2b",))
    assert run_live(args, live_env, session) == rs.EXIT_PAUSED
    assert len(session.calls) == 50


def test_model_string_mismatch_pauses_research_run(tmp_path, synthetic_prompts, synthetic_data, live_env):
    session = FakeSession(lambda b, n: (200, ok_payload("joy", n, model="test/other-model")))
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, study="S2-2026", conditions=("s2b",))
    out = []
    args.mode, args.confirm_live, args.confirm_study, args.budget_ceiling = "live", True, "S2-2026", 100.0
    assert rs.run(args, client=session, sleep=lambda s: None, env=live_env, out=out.append) == rs.EXIT_PAUSED
    assert len(session.calls) == 1 and any("test/other-model" in o for o in out)


def test_secret_redaction(tmp_path, synthetic_prompts, synthetic_data, live_env):
    # The fake key appears in the environment and inside a provider error body.
    def handler(body, n):
        if n == 1:
            return 401, {"error": f"invalid key {FAKE_KEY}"}
        return FakeSession.default(body, n)
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "3")
    assert run_live(args, live_env, FakeSession(handler)) == rs.EXIT_OK
    for p in (tmp_path / "runs").rglob("*"):
        if p.is_file():
            text = p.read_text(encoding="utf-8")
            assert FAKE_KEY not in text, p
            assert "FAKEKEYFAKEKEY" not in text, p
    assert rs.redact({"api_key": "x", "h": f"Bearer {FAKE_KEY}", "n": [FAKE_KEY]}) == \
        {"api_key": "[REDACTED]", "h": "Bearer [REDACTED]", "n": ["[REDACTED]"]}


def test_provider_429_retry_policy():
    waits = []
    responses = [FakeResp(429, {"error": "rate"}), FakeResp(429, {"error": "rate"}),
                 FakeResp(200, ok_payload("joy", 3))]
    session = SimpleNamespace(post=lambda url, json=None, timeout=None: responses.pop(0))
    r = providers.call("openrouter", session, {"model": "m"}, sleep=waits.append)
    assert r.retry_count == 2 and waits == [10, 20] and r.raw_response_text == "joy"
    assert r.usage["reasoning_tokens"] == 0 and r.usage["provider_cost_usd"] == 0.001


def test_provider_errors_back_off_then_fail():
    waits = []
    session = SimpleNamespace(post=lambda url, json=None, timeout=None: FakeResp(500, {"error": "x"}))
    with pytest.raises(providers.TransportFailure) as exc:
        providers.call("openrouter", session, {"model": "m"}, sleep=waits.append)
    assert waits == [5, 10] and exc.value.error_class == "http_500" and exc.value.retry_count == 2


def test_anthropic_response_mapping():
    import anthropic
    block = SimpleNamespace(type="text", text="Sadness")
    usage = SimpleNamespace(input_tokens=900, output_tokens=2, cache_creation_input_tokens=0,
                            cache_read_input_tokens=850)
    resp = SimpleNamespace(content=[block], usage=usage, model="claude-x", id="msg_1", stop_reason="end_turn")
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: resp))
    r = providers.call("anthropic", client, {"model": "claude-x"})
    assert (r.raw_response_text, r.provider_model_string, r.provider_response_id, r.finish_reason) == \
        ("Sadness", "claude-x", "msg_1", "end_turn")
    assert r.usage["cache_read_input_tokens"] == 850 and r.usage["reasoning_tokens"] is None


def test_token_count_uses_exact_request(synthetic_prompts):
    import study2_token_count as tc
    seen = []

    def count_tokens(**kw):
        seen.append(kw)
        return SimpleNamespace(input_tokens=100 + len(seen))
    client = SimpleNamespace(messages=SimpleNamespace(count_tokens=count_tokens))
    out = tc.count(client, "claude-x", ["german"], ["s2b", "s2x"], synthetic_prompts,
                   REPO_ROOT / "data", 3)
    assert out["counts"]["german|s2b"]["n"] == 3 and out["counts"]["german|s2x"]["input_tokens_mean"] == 105.0
    assert seen[0]["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert seen[0]["messages"][0]["content"].startswith(run_experiment.CLASSIFICATION_INSTRUCTION)


def test_anthropic_sampling_and_version_travel_without_sdk_keywords():
    """anthropic 2.x has no temperature keyword: it must go through extra_body, the version via headers."""
    seen = {}
    block = SimpleNamespace(type="text", text="joy")
    usage = SimpleNamespace(input_tokens=1, output_tokens=1, cache_creation_input_tokens=0, cache_read_input_tokens=0)
    resp = SimpleNamespace(content=[block], usage=usage, model="m", id="i", stop_reason="end_turn")
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: seen.update(kw) or resp))
    decoding = {"temperature": 0, "max_tokens": 16, "anthropic_version": "2023-06-01"}
    body = providers.build_request_body("anthropic", "m", "SYS", "U", decoding)
    assert body["temperature"] == 0 and "anthropic_version" not in body
    providers.call("anthropic", client, body, headers=providers.request_headers("anthropic", decoding))
    assert "temperature" not in seen and seen["extra_body"] == {"temperature": 0}
    assert seen["extra_headers"] == {"anthropic-version": "2023-06-01"}
    import inspect
    import anthropic
    params = inspect.signature(anthropic.Anthropic(api_key="x").messages.create).parameters
    assert all(k in params for k in seen)  # every keyword we pass exists in the installed SDK
    nodefault = providers.build_request_body("anthropic", "m", "SYS", "U", {"temperature": None, "max_tokens": 16})
    assert "temperature" not in nodefault
    assert providers.request_headers("openrouter", decoding) == {}


def test_record_cost():
    prices = {"input": 5.0, "output": 25.0, "cache_write": 6.25, "cache_read": 0.5}
    a = rs.record_cost({"input_tokens": 100, "output_tokens": 2, "cache_creation_input_tokens": 1000,
                        "cache_read_input_tokens": 0}, "anthropic", prices)
    assert a == pytest.approx((100 * 5 + 2 * 25 + 1000 * 6.25) / 1e6)
    o = rs.record_cost({"input_tokens": 1100, "output_tokens": 2, "cache_read_input_tokens": 1000},
                       "openrouter", prices)
    assert o == pytest.approx((100 * 5 + 2 * 25 + 1000 * 0.5) / 1e6)


# ---------------------------------------------------------------------------
# CP1 reply: budget basis, resume pass, role, usage accounting
# ---------------------------------------------------------------------------

def _progress(root, study, run, model, cost):
    d = root / study / run
    d.mkdir(parents=True, exist_ok=True)
    (d / "progress.json").write_text(json.dumps({"run_id": run, "model_id": model, "running_cost_usd": cost}))


def test_budget_basis_pilot_shared_research_per_model(tmp_path):
    runs = tmp_path / "runs"
    _progress(runs, "S2-PILOT", "run-a", "m/a", 1.0)
    _progress(runs, "S2-PILOT", "run-b", "m/b", 2.0)
    _progress(runs, "S2-2026", "run-c", "m/a", 10.0)
    _progress(runs, "S2-2026", "run-d", "m/b", 20.0)
    me = runs / "S2-PILOT" / "run-me"
    assert rs.other_runs_cost(runs, me, "S2-PILOT", "m/a") == 3.0      # every pilot run counts
    me = runs / "S2-2026" / "run-me"
    assert rs.other_runs_cost(runs, me, "S2-2026", "m/a") == 10.0      # only the same model
    assert rs.other_runs_cost(runs, me, "S2-2026", "m/z") == 0.0


def test_research_budget_ignores_other_models(tmp_path, synthetic_prompts, synthetic_data, live_env):
    _progress(tmp_path / "runs", "S2-TEST", "run-other", "other/model", 1000.0)
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "3", "--budget-ceiling", "1")
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_OK


def test_resume_pass_and_role_recorded(tmp_path, synthetic_prompts, synthetic_data, live_env, monkeypatch):
    monkeypatch.setitem(s2cfg.MODELS[TEST_MODEL], "role", "confirmatory")
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, conditions=("s2b", "s2x"))
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_OK
    m = json.loads((tmp_path / "runs/S2-TEST/run-test/run_manifest.json").read_text())
    assert m["role"] == "confirmatory"
    assert m["cells"]["german|s2x|rep1"]["resume_pass"]["done"] is True
    assert m["cells"]["german|s2x|rep1"]["resume_pass"]["missing_after"] == 0


def test_incomplete_cell_has_no_resume_pass(tmp_path, synthetic_prompts, synthetic_data, live_env):
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "5", conditions=("s2b",))
    assert run_live(args, live_env, FakeSession()) == rs.EXIT_OK
    m = json.loads((tmp_path / "runs/S2-TEST/run-test/run_manifest.json").read_text())
    assert "resume_pass" not in m["cells"]["german|s2b|rep1"]


def test_openrouter_requests_usage_accounting():
    body = providers.build_request_body("openrouter", "m", "S", "U", {"temperature": None, "max_tokens": 16,
                                                                        "extra": {"reasoning": {"effort": "none"}}})
    assert body["usage"] == {"include": True} and body["reasoning"] == {"effort": "none"}
    assert "temperature" not in body  # provider default sampling: no sampling parameter sent


def _pilot_session(prompt_tokens_by_call):
    def handler(body, n):
        payload = ok_payload(LABELS[n % 6], n)
        payload["usage"]["prompt_tokens"] = prompt_tokens_by_call(n)
        return 200, payload
    return FakeSession(handler)


def test_pilot_cost_rule_uses_the_mean_cost_per_call(tmp_path, synthetic_prompts, synthetic_data, live_env,
                                                     monkeypatch):
    """rc2: one expensive call (a cache write) does not pause the pilot; the mean decides."""
    # 1000 input + 2 output tokens at 1 USD per M = 0.001002 USD; estimate 0.001 USD; threshold 0.0015.
    monkeypatch.setitem(s2cfg.MODELS[TEST_MODEL], "estimated_cost_per_call_usd", 0.001)
    session = _pilot_session(lambda n: 2500 if n == 2 else 1000)   # call 2 costs 2.5 times the estimate
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "3", study="S2-PILOT")
    assert run_live(args, live_env, session) == rs.EXIT_OK


def test_pilot_cost_rule_pauses_when_the_mean_is_too_high(tmp_path, synthetic_prompts, synthetic_data, live_env,
                                                          monkeypatch):
    monkeypatch.setitem(s2cfg.MODELS[TEST_MODEL], "estimated_cost_per_call_usd", 0.001)
    session = _pilot_session(lambda n: 2000)                        # every call costs twice the estimate
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, study="S2-PILOT")
    assert run_live(args, live_env, session) == rs.EXIT_PAUSED
    assert len(session.calls) == len(s2cfg.CONDITION_CODES)        # checked once a full item was issued
    events = [json.loads(l) for l in (tmp_path / "runs/S2-PILOT/run-test/events.jsonl").read_text().splitlines()]
    assert any(e["event"] == "pause" and e["reason"] == "pilot_cost_per_call" and "mean cost" in e["message"]
               for e in events)


def test_pilot_summary_cost_split():
    import importlib.util
    spec = importlib.util.spec_from_file_location("pilot_summary", REPO_ROOT / "tools/pilot_summary.py")
    ps = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ps)
    prices = {"input": 3.0, "output": 15.0, "cache_write": 3.75, "cache_read": 0.3}
    inp, out = ps.split_cost({"input_tokens": 100, "output_tokens": 4, "cache_creation_input_tokens": 1000,
                              "cache_read_input_tokens": 0}, "anthropic", prices)
    assert inp == pytest.approx((100 * 3 + 1000 * 3.75) / 1e6) and out == pytest.approx(4 * 15 / 1e6)
    inp, out = ps.split_cost({"input_tokens": 1100, "output_tokens": 200, "cache_read_input_tokens": 1000},
                             "openrouter", prices)
    assert inp == pytest.approx((100 * 3 + 1000 * 0.3) / 1e6) and out == pytest.approx(200 * 15 / 1e6)


def test_length_stops_counted_in_progress(tmp_path, synthetic_prompts, synthetic_data, live_env):
    """CP2 reply: replies that end on the output limit are counted per cell; they stay invalid."""
    def handler(body, n):
        payload = ok_payload("I am", n)
        payload["choices"][0]["finish_reason"] = "length" if n % 2 else "stop"
        return 200, payload
    args = make_args(tmp_path, synthetic_prompts, synthetic_data, "--max-items", "4", conditions=("s2b",))
    assert run_live(args, live_env, FakeSession(handler)) == rs.EXIT_OK
    progress = json.loads((tmp_path / "runs/S2-TEST/run-test/progress.json").read_text())
    cell = progress["cells"]["german|s2b|rep1"]
    assert cell["length_stops"] == 2 and cell["invalid"] == 4
    md = (tmp_path / "runs/S2-TEST/PROGRESS.md").read_text()
    assert "ended on output limit" in md and "| 2 |" in md
    assert rs.cell_counts([{"finish_reason": "max_tokens", "valid": False}], "anthropic", {})["length_stops"] == 1
