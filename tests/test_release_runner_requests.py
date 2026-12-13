"""What run_study2.py sends for Study 2b equals the registered requests (Codex review of 1.1.0, section 2).

tests/test_study2b_request_body.py compares the request helpers of this checkout with the pilot tag; it does not load
the runner. This test goes through run_study2.run itself: for every closed Study 2b run whose records are present
(the six model-arm runs of S2B-2026), the runner of this checkout runs in live mode against a fake transport (no
network, no key: an Anthropic client stand-in with messages.create, or an OpenRouter session stand-in with post) for
the first three items of two cells. Every request that reaches the transport (body, API-version headers, read
timeout) is compared with what the runner wrote, and the written request with the registered record of the same
run, context, condition and item: body and request_sha256 must be equal.

The records are not in git; they are found where a reader unzips the Study 2b package (README, Study 2b). Where
they are absent, the test is skipped with a message that says what to unzip.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import run_study2 as rs
import study2_config as s2cfg
import study2_providers as providers
import study2b_guard as s2b

ROOT = Path(__file__).resolve().parent.parent
CELLS = (("german", "s2a"), ("german", "s2x"))
ITEMS = 3


def closed_runs():
    for root in (ROOT / "study2_runs", ROOT / "emometria_S2B-2026_independent_check" / "records"):
        found = sorted((root / "S2B-2026").glob("run-*/run_manifest.json"))
        if found:
            return found
    return []


RUNS = closed_runs()


class AnthropicStandIn:
    """client.messages.create(**kwargs), as the Anthropic SDK is called by study2_providers."""

    def __init__(self):
        self.sent = []
        self.messages = self

    def create(self, **kwargs):
        kwargs = dict(kwargs)
        headers = kwargs.pop("extra_headers", {})
        body = {**kwargs, **kwargs.pop("extra_body", {})}
        self.sent.append({"body": body, "headers": headers, "timeout": None})
        return SimpleNamespace(id=f"msg-{len(self.sent)}", model=body["model"], stop_reason="end_turn",
                               content=[SimpleNamespace(type="text", text="Joy")],
                               usage=SimpleNamespace(input_tokens=1000, output_tokens=5, output_tokens_details=None,
                                                     cache_creation_input_tokens=0, cache_read_input_tokens=0))


class OpenRouterStandIn:
    """session.post(url, json=, timeout=), as study2_providers calls the OpenRouter session."""

    def __init__(self):
        self.sent = []

    def post(self, url, json=None, timeout=None):
        self.sent.append({"body": json, "headers": {}, "timeout": timeout})
        payload = {"id": f"gen-{len(self.sent)}", "model": json["model"],
                   "choices": [{"message": {"content": "Joy"}, "finish_reason": "stop"}],
                   "usage": {"prompt_tokens": 1000, "completion_tokens": 5,
                             "completion_tokens_details": {"reasoning_tokens": 3}, "cost": 0.001}}
        return SimpleNamespace(status_code=200, text="{}", json=lambda: payload)


@pytest.mark.skipif(not RUNS, reason="the records of S2B-2026 are absent: unzip "
                                     "emometria_S2B-2026_independent_check.zip at the repository root")
@pytest.mark.parametrize("manifest", RUNS, ids=[m.parent.name for m in RUNS])
def test_the_runner_sends_the_registered_study2b_requests(manifest, tmp_path, monkeypatch):
    man = json.loads(manifest.read_text(encoding="utf-8"))
    model, provider, arm = man["model_id"], man["provider"], man["arm"]
    monkeypatch.setattr(rs, "live_problems", lambda *a, **k: [])    # the freeze check is tested elsewhere
    monkeypatch.setattr(rs, "load_dotenv", lambda *a, **k: None)
    client = AnthropicStandIn() if provider == "anthropic" else OpenRouterStandIn()
    argv = ["--study-id", "S2B-2026", "--run-id", man["run_id"], "--model", model, "--provider", provider,
            "--arm", arm, "--output-limit", str(man["decoding"]["max_tokens"]), "--contexts", "german",
            "--conditions", *sorted({c for _, c in CELLS}), "--max-items", str(ITEMS),
            "--runs-root", str(tmp_path / "runs"), "--mode", "live", "--confirm-live", "--confirm-study", "S2B-2026",
            "--budget-ceiling", "1000"]
    if man.get("arm_high_size"):
        argv += ["--arm-high-size", man["arm_high_size"]]
    args = rs.build_parser().parse_args(argv)
    args.contexts = ["german"]
    out = []
    assert rs.run(args, client=client, sleep=lambda s: None, env={"ANTHROPIC_API_KEY": "placeholder",
                                                                 "OPENROUTER_API_KEY": "placeholder"},
                  out=out.append) == rs.EXIT_OK, out[-5:]
    assert len(client.sent) == len(CELLS) * ITEMS

    written = {}
    for culture, code in CELLS:
        new = tmp_path / "runs" / "S2B-2026" / man["run_id"] / rs.model_subdir(model) / f"{culture}_{code}_rep1.json"
        old = manifest.parent / rs.model_subdir(model) / f"{culture}_{code}_rep1.json"
        registered = {r["index"]: r for r in json.loads(old.read_text(encoding="utf-8"))}
        for r in json.loads(new.read_text(encoding="utf-8")):
            reg = registered[r["index"]]
            assert r["request_body_redacted"] == reg["request_body_redacted"], (culture, code, r["index"])
            assert r["request_sha256"] == reg["request_sha256"], (culture, code, r["index"])
            assert r["decoding"] == reg["decoding"]
            written[rs.canonical_json(r["request_body_redacted"])] = r
    decoding = s2b.decoding_for("S2B-2026", s2b.model_config("S2B-2026", model, arm), man["decoding"]["max_tokens"])
    for sent in client.sent:
        assert rs.canonical_json(sent["body"]) in written                      # sent exactly as recorded
        assert sent["headers"] == providers.request_headers(provider, decoding)
        if provider == "openrouter":
            assert sent["timeout"] == s2b.request_timeout("S2B-2026")
