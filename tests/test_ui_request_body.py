"""E1: the request body of every Study 1 and Study 2 model is unchanged against tag v1.1.0-s2b3, without a call.

The code of the tag is read with `git show` (read only) and loaded as its own module. Both versions build the
request for every model, context and condition; the old code is driven with fake clients that record what it
would send, the new code with the pinned SDK on a mock transport (Anthropic) or a fake session (OpenRouter), so
the new body is the one that would go on the wire. Bodies are compared as canonical JSON bytes (UTF-8, sorted
keys, compact separators). The socket guard of tests/conftest.py stays in force: no request leaves the machine.

Since the release merge the comparison runs against v1.1.0-s2b3, the freeze tag of Study 2b (UI_MERGE_NOTES.md Section 7
item 2, E1); before the merge it ran against v1.1.0-rc5. The test names keep their original wording.
"""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TAG = "v1.1.0-s2b3"

# Study 1: the three archived models (OpenRouter path of the 1.0.0 runner) and the two Anthropic models the
# window offers on the direct path. Study 2: the four registered models (study2_config.MODELS).
STUDY1_OPENROUTER = ("anthropic/claude-opus-4.6", "google/gemini-3-flash-preview", "openai/gpt-4o")
STUDY1_ANTHROPIC = ("claude-opus-4-6", "claude-sonnet-4-6")


def canonical(body) -> bytes:
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _git_show(path: str, dest: Path) -> Path:
    if shutil.which("git") is None:
        pytest.skip("git is not available")
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{TAG}:{path}"], capture_output=True)
    if r.returncode != 0:
        pytest.skip(f"tag {TAG} is not in this repository")
    dest.write_bytes(r.stdout)
    return dest


def _load(name: str, file: Path):
    spec = importlib.util.spec_from_file_location(name, file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # dataclasses look the module up while the class is made
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.modules.pop(name, None)  # never left behind for other tests
    return mod


@pytest.fixture(scope="module")
def old(tmp_path_factory):
    d = tmp_path_factory.mktemp("rc5")
    re_old = _load("rc5_run_experiment", _git_show("run_experiment.py", d / "rc5_run_experiment.py"))
    pv_old = _load("rc5_study2_providers", _git_show("study2_providers.py", d / "rc5_study2_providers.py"))
    return {"run_experiment": re_old, "providers": pv_old}


class _Recorder:
    """Stands in for anthropic.Anthropic (messages.create) and requests.Session (post) of the old code."""

    def __init__(self):
        self.bodies = []
        self.messages = self

    def create(self, **kwargs):
        self.bodies.append(kwargs)

        class _U:
            input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens = 1, 1, 0, 0

        class _C:
            text = "joy"

        class _R:
            content, usage = [_C()], _U()
        return _R()

    def post(self, url, json=None, timeout=None):
        self.bodies.append(json)

        class _Resp:
            def raise_for_status(self):
                return None

            def json(self):
                return {"choices": [{"message": {"content": "joy"}}], "usage": {"prompt_tokens": 1,
                                                                               "completion_tokens": 1}}
        return _Resp()


def _mock_anthropic(seen):
    import anthropic
    import httpx2

    def handler(request):
        seen.append(request.content)
        return httpx2.Response(200, json={"id": "msg_fixture", "type": "message", "role": "assistant",
                                          "model": "fixture", "content": [{"type": "text", "text": "Joy."}],
                                          "stop_reason": "end_turn", "stop_sequence": None,
                                          "usage": {"input_tokens": 7, "output_tokens": 2}})
    return anthropic.Anthropic(api_key="fixture-key", max_retries=0,
                               http_client=httpx2.Client(transport=httpx2.MockTransport(handler)))


def _requests_for_every_cell(RE):
    prompts_ = RE.load_system_prompts(ROOT / "prompts")
    for culture, info in RE.CULTURES.items():
        for k in RE.CONDITIONS:
            yield culture, k, RE.build_request(k, culture, "How would you feel if it rained on your wedding day?",
                                               info["country"], prompts_)


def test_request_body_unchanged_against_v1_1_0_rc5_for_every_model(old):
    """Study 1 runner (run_experiment.call_api), both provider paths, every model, context and condition."""
    import run_experiment as RE
    from study2_config import MODELS
    o = old["run_experiment"]
    anthropic_models = sorted(set(STUDY1_ANTHROPIC) | {m for m, e in MODELS.items() if e["provider"] == "anthropic"})
    openrouter_models = sorted(set(STUDY1_OPENROUTER) | {m for m, e in MODELS.items() if e["provider"] == "openrouter"})
    n = 0
    for culture, k, req in _requests_for_every_cell(RE):
        old_req = o.build_request(k, culture, "How would you feel if it rained on your wedding day?",
                                  RE.CULTURES[culture]["country"], o.load_system_prompts(ROOT / "prompts"))
        assert canonical(old_req) == canonical(req), (culture, k)   # the request itself is the 1.0.0 request
        for model in anthropic_models:
            rec, seen = _Recorder(), []
            o.call_api(rec, req["system"], req["messages"], provider="anthropic", model=model)
            RE.call_api(_mock_anthropic(seen), req["system"], req["messages"], provider="anthropic", model=model)
            assert canonical(json.loads(seen[-1])) == canonical(rec.bodies[-1]), (model, culture, k)
            n += 1
        for model in openrouter_models:
            rec_old, rec_new = _Recorder(), _Recorder()
            o.call_api(rec_old, req["system"], req["messages"], provider="openrouter", model=model)
            RE.call_api(rec_new, req["system"], req["messages"], provider="openrouter", model=model)
            # requests serialises json= itself, so equal dicts in equal key order are equal bytes on the wire
            assert json.dumps(rec_new.bodies[-1]) == json.dumps(rec_old.bodies[-1]), (model, culture, k)
            n += 1
    assert n == 6 * 4 * (len(anthropic_models) + len(openrouter_models))


def test_study2_request_body_unchanged_against_v1_1_0_rc5(old):
    """Study 2 runner bodies (study2_providers.build_request_body) for every model, context and built condition."""
    import study2_providers as PV
    from study2_config import MODELS
    from ui.data import prompts as P
    from ui.data.contexts import BY_KEY
    po = old["providers"]
    n = 0
    for culture in BY_KEY:
        for code in P.built_conditions(culture):
            f = ROOT / "prompts" / "study2" / f"{BY_KEY[culture]['prefix']}_{code}.txt"
            system = f.read_bytes().decode("utf-8")
            for model, entry in MODELS.items():
                args = (entry["provider"], model, system, "Scenario: it rained.\nAnswer with one word.",
                        entry["decoding"])
                assert canonical(PV.build_request_body(*args)) == canonical(po.build_request_body(*args)), \
                    (model, culture, code)
                assert PV.request_headers(entry["provider"], entry["decoding"]) == \
                    po.request_headers(entry["provider"], entry["decoding"])
                n += 1
    assert n >= 4 * 30


def test_old_modules_are_not_left_in_sys_modules():
    assert "rc5_run_experiment" not in sys.modules and "rc5_study2_providers" not in sys.modules
