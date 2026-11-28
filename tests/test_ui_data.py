"""Data layer of the interface (ui/data): pure functions, offline, no Qt.

Fixtures live in this file (tests/conftest.py is not changed); the socket guard of
conftest.py is active for every test here.
"""

import json
import os
import re
from pathlib import Path

import pytest

from ui.data import APP_DIR
from ui.data import about, messages, money, progress, prompts, runs, study1, study2, tables
from ui.data.contexts import CONTEXTS

LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]


def archive_dir():
    """The Study 1 archive: EMOMETRIA_ARCHIVE, results/ in the application folder, or MAIN_CHECKOUT/results."""
    cands = [os.environ.get("EMOMETRIA_ARCHIVE"), APP_DIR / "results"]
    state = APP_DIR / "docs" / "ui" / "UI_STATE.md"
    if state.is_file():
        m = re.search(r"MAIN_CHECKOUT: `([^`]+)`", state.read_text(encoding="utf-8"))
        if m:
            cands.append(Path(m.group(1)) / "results")
    for c in cands:
        if c and study1.is_archive(c):
            return Path(c)
    return None


ARCHIVE = archive_dir()
needs_archive = pytest.mark.skipif(ARCHIVE is None, reason="the Study 1 archive (results/) is not available here; "
                                   "set EMOMETRIA_ARCHIVE to its folder to run this test")


def make_records(n, correct_until=None, invalid=(), usage=None):
    recs = []
    for i in range(n):
        gold = LABELS[i % 6]
        ok = correct_until is None or i < correct_until
        pred = gold if ok else LABELS[(i + 1) % 6]
        valid = i not in invalid
        if not valid:
            pred, ok = "maybe", False
        recs.append({"index": i, "question": f"Synthetic scenario {i}?", "gold_emotion": gold,
                     "gold_sentiment": "neutral", "predicted_emotion": pred, "valid": valid, "correct": ok,
                     "usage": usage or {"input_tokens": 100, "output_tokens": 2, "cache_creation_input_tokens": 0,
                                        "cache_read_input_tokens": 0}})
    return recs


def make_data_dir(root, n=20):
    d = Path(root) / "data"
    d.mkdir(parents=True, exist_ok=True)
    for c in CONTEXTS:
        rows = [{"text_eng": f"Synthetic {c['key']} scenario {i}?", "emotion_eng": LABELS[i % 6],
                 "sentiment_eng": "neutral"} for i in range(n)]
        (d / c["data_file"]).write_text(json.dumps(rows), encoding="utf-8")
    return d


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------
def test_displayed_text_equals_every_built_study2_file():
    n = 0
    for c in CONTEXTS:
        for code in prompts.built_conditions(c["key"]):
            r = prompts.study2_prompt(c["key"], code)
            assert r is not None
            assert prompts.joined(r["segments"]) == r["file"].read_bytes().decode("utf-8"), (c["key"], code)
            assert all(s["id"] for s in prompts.units_only(r["segments"])), (c["key"], code)
            n += 1
    assert n == sum(len(e["built_conditions"]) for e in prompts.load_manifest()["contexts"].values())


def test_usa_shows_only_built_conditions():
    assert prompts.built_conditions("english") == ["s2a", "s2b", "s2x"]
    assert prompts.study2_prompt("english", "s2xl") is None


def test_study1_prompts_tagged_where_text_matches():
    r = prompts.study1_prompt("german", 3)
    assert prompts.joined(r["segments"]) == r["text"]
    assert all(s["id"] for s in prompts.units_only(r["segments"]))  # C3 is the source of the partition
    assert prompts.study1_prompt("german", 1) is None
    assert "You live in Germany" in prompts.study1_user_message("german", 2)


def test_side_panel_figures():
    assert prompts.partition_agreement() == (221, 221)
    assert prompts.boundary_count() == 20
    tokens, model = prompts.measured_tokens("german", "s2xl")
    assert tokens > 1000 and model
    assert prompts.measured_tokens("hindi", "s2xl") is None
    assert dict(prompts.composition("s2m"))["Cultural content"] == "Another country"
    assert dict(prompts.composition("c1"))["Wrapper"] == "No system prompt"


def test_new_prompt_set_is_written_outside_prompts(tmp_path):
    root = tmp_path / "prompt_sets"
    dest = prompts.create_prompt_set("My wording", root=root)
    assert dest.parent == root and len(list(dest.glob("*.txt"))) == 12
    assert not prompts.is_archived(dest)
    with pytest.raises(prompts.PromptSetError):
        prompts.create_prompt_set("My wording", root=root)
    with pytest.raises(prompts.PromptSetError):
        prompts.create_prompt_set("x", root=APP_DIR / "prompts" / "sets")  # refused by the archive guard
    assert not (APP_DIR / "prompts" / "sets").exists()


def test_archived_prompts_cannot_be_saved():
    with pytest.raises(prompts.PromptSetError):
        prompts.save_prompt(APP_DIR / "prompts", "germany_uncited.txt", "changed")


# ---------------------------------------------------------------------------
# Runs and money
# ---------------------------------------------------------------------------
def test_cell_states_follow_the_resume_counting(tmp_path):
    data = make_data_dir(tmp_path, n=20)
    folder = tmp_path / "runs" / "test-model"
    folder.mkdir(parents=True)
    runs.write_json(folder / "german_condition1.json", make_records(20))
    runs.write_json(folder / "german_condition2.json", make_records(7))
    rows = runs.cell_matrix(tmp_path / "runs", "test-model", data, running=("german", 3), failed=[("german", 4)])
    de = next(r for r in rows if r["key"] == "german")
    assert [c["state"] for c in de["cells"]] == ["Done", "Incomplete", "Running", "Failed"]
    assert [c["count"] for c in de["cells"]] == [20, 7, 0, 0]
    us = next(r for r in rows if r["key"] == "english")
    assert {c["state"] for c in us["cells"]} == {"Queued"}
    plan = runs.plan(tmp_path / "runs", "test-model", data, ["german"], [1, 2, 3, 4])
    assert plan["planned"] == 80 and plan["already"] == 27 and plan["remaining"] == 53
    plan = runs.plan(tmp_path / "runs", "test-model", data, ["german"], [2], max_items=5)
    assert plan["remaining"] == 5 and plan["planned"] == 12


def test_prices_cost_and_ceiling():
    p = money.price_for("anthropic", "claude-sonnet-4-6")
    assert p["input"] == 3.0 and p["output"] == 15.0
    assert money.price_for("anthropic", "claude-opus-4-6") is None  # not listed: cost not available
    assert money.price_for("openrouter", "x/y", {"model": "x/y", "prompt": "0.000001", "completion": "0.000002"})["input"] == 1.0
    assert money.price_for("openrouter", "x/y", {"model": "other", "prompt": "1", "completion": "1"}) is None
    meter = money.CeilingMeter(1.0, {"input": 1_000_000, "output": 0, "cache_write": 0, "cache_read": 0}, dry_run=False)
    assert meter.pause_at == 0.9
    assert meter.add({"input_tokens": 0.5}) is False
    assert meter.add({"input_tokens": 0.4}) is True       # 0.90 of 1.00
    dry = money.CeilingMeter(1.0, meter.prices, dry_run=True)
    assert dry.add({"input_tokens": 5}) is False and dry.spent == 0.0


# ---------------------------------------------------------------------------
# Progress indication
# ---------------------------------------------------------------------------
def by_key(steps):
    return {s["key"]: s for s in steps}


def test_step_states_from_fixture_state():
    s = by_key(progress.step_states({"start_mode": "archive"}))
    assert s["setup"]["state"] == "done" and s["run"]["state"] == "not_needed" and s["run"]["badge"] == "Not needed"
    s = by_key(progress.step_states({"start_mode": "live", "key_state": "not set"}))
    assert s["setup"]["state"] == "attention" and s["setup"]["badge"] == "Key missing"
    s = by_key(progress.step_states({"start_mode": "live", "key_state": "works", "ceiling_set": False}))
    assert s["setup"]["badge"] == "No ceiling"
    steps = progress.step_states({"start_mode": "live", "key_state": "works", "ceiling_set": False})
    assert progress.sentence(steps) == "You are at step 1 of 6. Next: set a spending ceiling in Setup"
    s = by_key(progress.step_states({"start_mode": "practice", "run_active": True, "run_pct": 44}))
    assert s["run"]["state"] == "active" and s["run"]["badge"] == "44%"
    s = by_key(progress.step_states({"start_mode": "practice", "prompts_unsaved": True}))
    assert s["prompts"]["state"] == "attention"
    s = by_key(progress.step_states({"start_mode": "practice", "latest_run_complete": True, "results_shown": True,
                                      "exported_after_change": True, "study2": {"state": "running", "pct": 12}}))
    assert [s[k]["state"] for k in progress.STEP_KEYS] == ["done", "done", "done", "done", "active", "done"]
    assert s["study2"]["badge"] == "12%"


def test_time_left_estimating_then_minutes():
    t = [0.0]
    est = progress.PaceEstimator(window=30, minimum=10, clock=lambda: t[0])
    for _ in range(5):
        t[0] += 2.0
        est.tick()
    assert progress.format_time_left(est.seconds_left(100)) == "Estimating"
    for _ in range(10):
        t[0] += 2.0
        est.tick()
    assert progress.format_time_left(est.seconds_left(2100)) == "About 1 h 10 min left"
    assert progress.format_time_left(est.seconds_left(300)) == "About 10 min left"
    est.reset()
    assert est.seconds_left(10) is None


def test_plain_language_messages():
    for text in (messages.rate_limited(8), messages.provider_retry(529, 5), messages.call_failed("no connection"),
                 messages.ceiling_pause(37.8, 42.0)):
        assert re.search(r"\.\s", text)  # more than one sentence: what happened, then what was done
        assert any(w in text for w in ("Nothing for you to do", "press Resume", "Check"))
    assert "$37.80 of the $42.00 ceiling" in messages.ceiling_pause(37.8, 42.0)
    assert messages.parse_runner_line("    Rate limited, waiting 20s...")[0] == "WAITED"
    assert messages.parse_runner_line("    API error (529): overloaded, retrying in 5s")[0] == "RETRIED"

    class E(Exception):
        status_code = 401
    assert "API key" in messages.describe_exception(E("raw provider text"))
    assert "raw provider text" not in messages.describe_exception(E("raw provider text"))


# ---------------------------------------------------------------------------
# Study 1 results
# ---------------------------------------------------------------------------
@needs_archive
def test_headlines_equal_the_accepted_reproduction_record(tmp_path):
    assert study1.manifest_matches(ARCHIVE)
    h = study1.headlines(ARCHIVE, cache_dir=tmp_path)
    assert h["values"] == study1.accepted_record()
    texts = study1.headline_texts(h["values"])
    assert [t["figure"] for t in texts] == ["+2.10", "+21.92", "-10.25"]
    assert texts[0]["interval"] == "95% interval 0.69 to 3.54, p = 0.005"
    again = study1.headlines(ARCHIVE, cache_dir=tmp_path)
    assert again["cached"] and again["values"] == h["values"]


@needs_archive
def test_germany_card_and_accuracy_table_from_the_records():
    g = study1.germany_neutral(ARCHIVE)
    rec = study1.accepted_record()["German neutral transitions C2 to C3"]
    assert g["n"] == 1200 and g["new_correct"] == rec["in_correct"] and g["new_wrong"] == rec["in_incorrect"]
    t = study1.accuracy_table(ARCHIVE)
    assert t["records"] == 28800 and all(tot == 7200 for _, tot in t["pooled"].values())


def test_empty_source_has_no_numbers(tmp_path):
    assert study1.model_folders(tmp_path) == []
    assert not study1.is_archive(tmp_path)
    assert study1.accuracy_table(tmp_path)["records"] == 0


# ---------------------------------------------------------------------------
# Tables, Study 2, About
# ---------------------------------------------------------------------------
def test_tables_are_deterministic(tmp_path):
    t = tables.Table("accuracy", "Accuracy", ["Model", "C1"], [["A", 0.5], ["B", 0.25]])
    tables.write_xlsx([t], tmp_path / "a.xlsx", about={"Source": "fixture"})
    tables.write_xlsx([t], tmp_path / "b.xlsx", about={"Source": "fixture"})
    assert (tmp_path / "a.xlsx").read_bytes() == (tmp_path / "b.xlsx").read_bytes()
    assert tables.to_csv_bytes(t) == b"Model,C1\nA,0.5\nB,0.25\n"


def test_study2_status_names_missing_files(tmp_path):
    st = study2.status(tmp_path)
    assert st["freeze"]["value"] == "docs/STUDY2_FREEZE.md is missing"
    assert st["registration"]["value"] == "docs/STUDY2_PREREGISTRATION.md is missing"
    assert st["run"]["value"] == "Not started"
    assert not list(tmp_path.iterdir())  # nothing was created
    real = study2.status()
    assert real["freeze"]["ok"] and real["registration"]["value"] == "Not registered yet"
    assert sum(study2.planned_calls().values()) == real["planned"]


def test_about_texts_come_from_the_sources():
    import __about__
    cite = about.citation()
    assert __about__.VERSION in cite and "Qzamil, R. (2026)" in cite and about.DOI_PLACEHOLDER in cite
    assert "—" not in about.name_meaning()["sentence"]
    assert about.academic_context()["title"] in __about__.ACADEMIC_CONTEXT


# ---------------------------------------------------------------------------
# Section 10 item 2: the Study 1 request in a form the pinned SDK accepts
# ---------------------------------------------------------------------------
def _request_1_0_0(system, messages, model):
    """The keyword arguments of run_experiment._call_anthropic in 1.0.0 (copied from v1.1.0-rc5)."""
    import config
    kwargs = {"model": model, "max_tokens": config.MAX_TOKENS, "temperature": config.TEMPERATURE,
              "messages": messages}
    if system:
        kwargs["system"] = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
    return kwargs


def _mock_client(seen):
    import anthropic
    import httpx2

    def handler(request):
        seen.append((dict(request.headers), json.loads(request.content)))
        return httpx2.Response(200, json={"id": "msg_fixture", "type": "message", "role": "assistant",
                                          "model": "fixture", "content": [{"type": "text", "text": "Joy."}],
                                          "stop_reason": "end_turn", "stop_sequence": None,
                                          "usage": {"input_tokens": 7, "output_tokens": 2}})
    return anthropic.Anthropic(api_key="fixture-key", max_retries=0,
                               http_client=httpx2.Client(transport=httpx2.MockTransport(handler)))


def test_study1_request_unchanged_field_by_field():
    import run_experiment as RE
    prompts_ = RE.load_system_prompts(APP_DIR / "prompts")
    n = 0
    for model in ("claude-opus-4-6", "claude-sonnet-4-6"):
        for culture, info in RE.CULTURES.items():
            for k in RE.CONDITIONS:
                req = RE.build_request(k, culture, "How would you feel if it rained?", info["country"], prompts_)
                before = _request_1_0_0(req["system"], req["messages"], model)
                after = RE.anthropic_request_kwargs(req["system"], req["messages"], model)
                sent = {key: v for key, v in after.items() if key not in ("extra_body", "extra_headers")}
                sent.update(after.get("extra_body", {}))
                assert sorted(sent) == sorted(before), (model, culture, k)
                for field in before:
                    assert sent[field] == before[field], (model, culture, k, field)
                assert "temperature" not in after          # the pinned SDK takes no temperature keyword
                n += 1
    assert n == 2 * 6 * 4


def test_study1_request_goes_through_the_pinned_sdk():
    import run_experiment as RE
    prompts_ = RE.load_system_prompts(APP_DIR / "prompts")
    for model, version in (("claude-sonnet-4-6", "2023-06-01"), ("claude-opus-4-6", None)):
        for k in RE.CONDITIONS:
            seen = []
            req = RE.build_request(k, "german", "How would you feel?", "Germany", prompts_)
            text, usage = RE.call_api(_mock_client(seen), req["system"], req["messages"], provider="anthropic",
                                      model=model)
            assert text == "joy." and usage["input_tokens"] == 7
            headers, body = seen[-1]
            assert body == _request_1_0_0(req["system"], req["messages"], model)
            if version:
                assert headers.get("anthropic-version") == version
    # The 1.0.0 form is what the pinned SDK refuses (the reason for the fix).
    import anthropic  # noqa: F401
    with pytest.raises(TypeError):
        _mock_client([]).messages.create(**_request_1_0_0(None, [{"role": "user", "content": "x"}], "m"))
