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
    """The Study 1 archive: EMOMETRIA_ARCHIVE, or results/ of this repository (its ignored, verified copy).
    The tests never read another checkout (release merge, 13 December 2026)."""
    cands = [os.environ.get("EMOMETRIA_ARCHIVE"), APP_DIR / "results"]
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
    assert progress.sentence(steps) == "Next: set a spending ceiling in Setup"   # D1: only the next action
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
    assert texts[0]["interval"] == "95% interval [0.69, 3.54], p = 0.00505"    # round 3, A2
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
    st = study2.status(tmp_path, "S2B")
    assert st["freeze"]["value"] == "docs/STUDY2B_FREEZE.md is missing"
    assert st["registration"]["value"] == "docs/STUDY2B_PREREGISTRATION.md is missing"
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("study, tag, reg, calls", [
    ("S2", "v1.1.0-rc5", "Registered 28 November 2026, DOI 10.17605/OSF.IO/HETK3", "84,800 of 84,800 calls, complete"),
    ("S2B", "v1.1.0-s2b3", "Registered 29 November 2026, DOI 10.17605/OSF.IO/NXRA9",
     "139,200 of 139,200 calls, complete"),
])
def test_closed_studies_read_complete_from_the_tracked_record(tmp_path, study, tag, reg, calls):
    """W2_002 B1 and B6: a fresh clone (tracked files only, no study2_runs/) shows both studies complete, from the
    registration text and record, the freeze record, the run report and the analysis folder."""
    import shutil
    import subprocess
    folders = ("docs", "prompts/study2", "analysis_study2")
    if (APP_DIR / ".git").exists():
        tracked = subprocess.run(["git", "ls-files", *folders], cwd=APP_DIR,
                                 capture_output=True, text=True, check=True).stdout.split()
    else:   # a source archive holds tracked files only (W1_009, from the advisor's clean-machine run)
        tracked = sorted(p.relative_to(APP_DIR).as_posix() for f in folders for p in (APP_DIR / f).rglob("*")
                         if p.is_file())
    assert tracked
    root = tmp_path / "clone"
    for rel in tracked:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(APP_DIR / rel, root / rel)
    assert not (root / "study2_runs").exists()
    for r in (root, APP_DIR):
        st = study2.status(r, study)
        assert st["freeze"] == {"ok": True, "value": tag}
        assert st["registration"]["ok"] and st["registration"]["value"] == reg
        assert st["run"]["ok"] and st["run"]["value"] == calls and st["run"]["state"] == "complete"
        assert sum(study2.planned_calls(r, study=study).values()) == st["planned"]
        assert st["rail"]["state"] == "analysed"
        foot = study2.footer(st)
        assert "only reads its tracked records" in foot and "not registered" not in foot
    assert study2.rail_state(root)["state"] == "analysed"


def test_about_texts_come_from_the_sources():
    import __about__
    cite = about.citation()
    assert __about__.VERSION in cite and "Qzamil, R. (2026)" in cite
    # B5: no bracket placeholder; since the release (W1_020) the citation ends with the software DOI of 1.1.0
    assert "[" not in cite.replace("[Software]", "") and cite.endswith(f"{__about__.REPOSITORY}. "
                                                                         "https://doi.org/10.5281/zenodo.25173346")
    assert "\u2014" not in about.name_meaning()["sentence"]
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


# ---------------------------------------------------------------------------
# UI corrections, round 1
# ---------------------------------------------------------------------------
def test_rail_line_keeps_only_the_next_action():
    """D1: the line under the rail names the next action only, never the step number."""
    for snap in ({}, {"start_mode": "practice"}, {"start_mode": "live", "key_state": "untested"},
                 {"start_mode": "practice", "run_active": True, "run_pct": 5},
                 {"start_mode": "archive", "results_shown": True, "exported_after_change": True}):
        line = progress.sentence(progress.step_states(snap))
        assert line.startswith("Next: ") or line.startswith("Nothing is waiting"), line
        assert "step" not in line.lower().replace("follow the", "").split("next:")[0]
        assert "of 6" not in line


def test_one_rule_for_every_tick():
    """D2: a tick follows the state of files and settings only; the rule is stated once."""
    base = {"start_mode": "practice", "latest_run_complete": True, "results_shown": True,
            "exported_after_change": True}
    s = by_key(progress.step_states(base))
    assert all(s[k]["state"] == "done" for k in ("setup", "prompts", "run", "results", "export"))
    for key, change in (("run", {"latest_run_complete": False}), ("results", {"results_shown": False}),
                        ("export", {"exported_after_change": False}), ("prompts", {"prompts_unsaved": True}),
                        ("setup", {"start_mode": ""})):
        s = by_key(progress.step_states({**base, **change}))
        assert s[key]["state"] != "done", key
    assert "Moving between screens never sets or clears a tick" in progress.TICK_RULE


@pytest.mark.parametrize("state, text, ok, rail", [
    ("not registered", "Not registered yet", False, "frozen"),
    ("registered", "Registered 28 November 2026, DOI 10.17605/OSF.IO/HETK3", True, "registered"),
    ("run not started", "calls planned, not started", True, "registered"),
    ("running", "calls, running", True, "running"),
    ("paused", "calls, paused", True, "paused"),
    ("complete", "calls, complete", True, "run complete"),
])
def test_study2_tiles_follow_the_registration_record_and_the_run(tmp_path, state, text, ok, rail):
    """C1: the tiles come from the registration record and study2_runs/; the footer never contradicts them."""
    root = study2_fixture(tmp_path, state)
    st = study2.status(root)
    assert st["registration"]["ok"] is ok
    tile = st["registration"]["value"] if state in ("not registered", "registered") else st["run"]["value"]
    assert text in tile, tile
    assert st["rail"]["state"] == rail
    foot = study2.footer(st)
    if ok:
        assert foot.startswith("Study 2 was registered on 28 November 2026 before the research run "
                               "(DOI 10.17605/OSF.IO/HETK3).")          # round 3, E3
    else:
        assert "not registered yet" in foot and "was registered" not in foot
    if state == "complete":
        assert st["run"]["ok"] and st["run"]["value"].startswith(f"{st['planned']:,} of {st['planned']:,}")


def study2_fixture(tmp_path, state) -> Path:
    """A copy of the inputs Study 2 reads, with the registration record and PROGRESS.md of the given state."""
    import shutil
    root = tmp_path / "app"
    (root / "docs").mkdir(parents=True)
    (root / "prompts").mkdir()
    shutil.copy(APP_DIR / "docs" / "STUDY2_FREEZE.md", root / "docs" / "STUDY2_FREEZE.md")
    shutil.copytree(APP_DIR / "prompts" / "study2", root / "prompts" / "study2")
    prereg = (APP_DIR / "docs" / "STUDY2_PREREGISTRATION.md").read_text(encoding="utf-8")
    head = prereg.split("## 11.")[0] if "## 11." in prereg else prereg
    if state == "not registered":           # a true "not registered": the record section before it was filled
        prereg = head + "## 11. Registration record\n\nTo be completed after registration on OSF.\n"
    else:
        record = ("## 11. Registration record\n\nRegistered on OSF on 28 November 2026, in the name of Rozi Qzamil "
                  "only. URL https://osf.io/hetk3; DOI 10.17605/OSF.IO/HETK3 (https://doi.org/10.17605/OSF.IO/HETK3); "
                  "licence CC-By Attribution 4.0 International.\n")
        prereg = head + record
    (root / "docs" / "STUDY2_PREREGISTRATION.md").write_text(prereg, encoding="utf-8")
    if state in ("running", "paused", "complete"):
        planned = study2.planned_calls(root)
        words = {"running": ("finished", "running"), "paused": ("finished", "paused"),
                 "complete": ("finished", "finished")}[state]
        lines = ["# Progress: S2-2026", ""]
        models = list(planned)
        for i, m in enumerate(models):
            w = words[0] if i == 0 else words[1]
            lines.append(f"- run `run-x-{i}`, model `{m}`, PID 1, state **{w}**, mode live, cost so far 1.5 USD, "
                         f"ceiling 42.0")
        lines += ["", "| model | context | condition | replicate | items done | valid | invalid | retries | "
                      "transport failures | missing | ended on output limit | cost so far (USD) | ceiling (USD) | "
                      "state |", "|" + "---|" * 14]
        for i, m in enumerate(models):
            n = planned[m] if (state == "complete" or i == 0) else planned[m] // 2
            lines.append(f"| {m} | german | s2a | 1 | {n} | {n} | 0 | 0 | 0 | 0 | 0 | 1.5 | 42.0 | complete |")
        p = root / "study2_runs" / "S2-2026"
        p.mkdir(parents=True)
        (p / "PROGRESS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root


def test_study2b_record_form_is_read_too(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "STUDY2_PREREGISTRATION.md").write_text(
        "# x\n\n## 11. Registration record\n\nURL https://osf.io/nxra9; DOI 10.17605/OSF.IO/NXRA9; registered "
        "29 November 2026, 10:25 UTC.\n", encoding="utf-8")
    assert study2.registration(tmp_path)["value"] == "Registered 29 November 2026, DOI 10.17605/OSF.IO/NXRA9"


def test_primary_family_is_the_registered_one():
    """C5: names and order of the registration (Section 8), descriptions of protocol Section 4.3."""
    protocol = (APP_DIR / "docs" / "STUDY2_PROTOCOL.md").read_text(encoding="utf-8")
    sec = protocol.split("### 4.3 Primary confirmatory family", 1)[1].split("###", 1)[0]
    listed = re.findall(r"^\d\. (S2-\w+ minus S2-\w+): (.+)$", sec, re.M)
    assert [(n, t) for _, n, t in study2.QUESTIONS] == listed
    assert study2.FAMILY_TITLE == "Primary confirmatory family"
    assert [c for c, _, _ in study2.QUESTIONS] == ["s2x - s2b", "s2l - s2b", "s2xl - s2x", "s2x - s2m"]


def test_study2_models_table_money_and_names():
    """C2 and C3: ceilings with two decimals; S2-H is the historical bridge. W2_002 B3: the ceiling in force, the
    registered one beside it where a recorded deviation changed it, with the deviation named."""
    from ui.widgets.base import money as fmt
    rows = study2.models()
    assert [fmt(r["registered"]) for r in rows] == ["$42.00", "$170.00", "$84.00", "$25.00"]
    assert [fmt(r["ceiling"]) for r in rows] == ["$42.00", "$200.00", "$84.00", "$25.00"]
    assert fmt(study2.total_ceiling()) == "$321.00" and fmt(study2.total_ceiling(in_force=True)) == "$351.00"
    neon = rows[1]
    assert neon["id"] == "google/gemini-4-neon" and "docs/DEVIATIONS.md" in neon["deviation"]
    assert "google/gemini-4-neon: $200.00 (registered $170.00)" in study2.ceiling_note()
    # W2_003: the billed amount only where it differs by one cent or more (165.555 against 165.55: not shown)
    assert neon["billed"] is None and all(r["billed"] is None for r in rows)
    h = [c for c in study2.CONDITION_CARDS if c[0] == "s2h"][0]
    assert h[2] == "Historical bridge" and study2.SUB_LINES["s2h"] == "the original Study 1 prompt"


def test_tags_are_the_registered_category_names():
    """D12a: every tag carries the category name of the coding rules (docs/STUDY2_PROTOCOL.md 3.1 and 3.2)."""
    protocol = (APP_DIR / "docs" / "STUDY2_PROTOCOL.md").read_text(encoding="utf-8")
    for _, lab in prompts.TAG_LABELS.values():
        head = lab.split(":")[0]
        assert head in protocol, lab
        if lab.startswith("CUES: "):
            assert f"`{lab.split(': ')[1]}`" in protocol, lab      # the three cue classes, as written
        elif ":" in lab:
            assert f"WRAPPER opening   (verbatim from the original profile: role framing, country identification, " \
                   f"task instruction)" in protocol and lab.split(": ")[1] in protocol, lab
    for lab in prompts.BRIDGE_LABELS.values():
        assert lab in protocol
    seen = set()
    for c in ("english", "german", "arabic", "amharic", "hindi", "spanish"):
        for code in prompts.built_conditions(c):
            seen |= {s["label"] for s in prompts.study2_prompt(c, code)["segments"] if s["kind"] != "sep"}
    assert seen <= {lab for _, lab in prompts.TAG_LABELS.values()} | set(prompts.BRIDGE_LABELS.values()) | \
        {prompts.DONOR_LABEL}, seen


def test_legend_lines_come_from_the_coding_rules():
    """D12b: each legend line is a phrase of the rules."""
    protocol = " ".join((APP_DIR / "docs" / "STUDY2_PROTOCOL.md").read_text(encoding="utf-8").split())
    for kind, name, text in prompts.LEGEND:
        core = text.split(", resolved by")[0].split(", so that")[0].replace("listed as a boundary sentence",
                                                                           "listed as boundary sentences")
        if kind == "cue" and name == "mixed":
            core = "mix content and cue"
        if kind == "boundary":
            core = "kept as content and listed as boundary sentences in the partition record"
        assert core in protocol, (name, core)


def test_every_boundary_sentence_is_marked():
    """D12c: the 20 units of BOUNDARY_SENTENCES.md carry the mark, and only they do."""
    ids = prompts.boundary_ids()
    assert len(ids) == 20 == prompts.boundary_count()
    marked = set()
    for c in ("english", "german", "arabic", "amharic", "hindi", "spanish"):
        for code in prompts.built_conditions(c):
            for s in prompts.study2_prompt(c, code)["segments"]:
                if s.get("boundary"):
                    marked.add(s["id"])
                    assert s["id"] in ids
    assert marked == set(ids)


def test_coding_text_in_the_words_of_the_registration():
    """D12: what the two coders were, and that 221 covers all six contexts."""
    rec = prompts.coding_record()
    text = prompts.coding_sentences(rec, prompts.boundary_count())
    assert rec["agreed"] == rec["units"] == 221 and sum(rec["contexts"].values()) == 221 and len(rec["contexts"]) == 6
    for phrase in ("each without knowledge of the automatic proposal and of the other coding",
                   "a model-assisted advisor, on its own segmentation of 221 units, before any proposal existed",
                   "Codex, from the unit list, under the definitions of protocol version 1.1", "all six contexts",
                   "20 boundary sentences are listed openly in prompts/study2/BOUNDARY_SENTENCES.md"):
        assert phrase in text, phrase
    assert "borderline" not in text


def test_about_identity_follows_the_house_standard():
    """B1 to B6."""
    from ui.data import identity as I
    assert I.AFFILIATION_LINE == "Independent Researcher, Cascais, Portugal. ORCID 0009-0008-0747-8660"
    assert I.CREDENTIAL == ("MBA in Artificial Intelligence, awarded with Distinction (University of Cumbria, "
                            "delivered with Robert Kennedy College, 2026)")
    assert I.DIRECTED == "Research conceived, designed and directed by Rozi Qzamil."
    assert dict(I.REGISTRATIONS) == {"Study 2": "https://doi.org/10.17605/OSF.IO/HETK3",
                                     "Study 2b": "https://doi.org/10.17605/OSF.IO/NXRA9"}
    lic = dict(I.LICENCES)
    assert lic["Code"] == "MIT" and lic["Registration texts and presentations"] == "CC BY 4.0"
    assert "SIL Open Font License 1.1" in lic.values()


def test_ai_disclosure_is_the_registration_wording():
    """B3 and release item C1: the AI assistance of both studies, word for word from the registration texts (the
    Markdown bold label and code marks removed); the texts live in __about__.py and identity.py only re-exports."""
    import __about__ as A
    from ui.data import identity as I
    texts = {21: A.AI_ROLES_STUDY2, 27: A.AI_DISCLOSURE_STUDY2, 28: A.AI_DISCLOSURE_STUDY2B}
    for study, path, lines in A.AI_SOURCES:
        reg = (APP_DIR / path).read_text(encoding="utf-8").splitlines()
        for n in lines:
            line = re.sub(r"^- (\*\*[^*]+\*\* )?", "", reg[n - 1]).replace("`", "")
            assert line.startswith(texts[n]), (study, n)
            assert n == 21 or line == texts[n], (study, n)       # line 21 is quoted from its opening
    assert I.AI_DISCLOSURE is A.AI_DISCLOSURE_STUDY2 and I.ROLES is A.AI_ROLES_STUDY2
    assert I.CREDENTIAL is A.CREDENTIAL and I.LICENCES is A.LICENCES and A.VERSION == "1.1.0"


def test_software_doi_is_set_in_one_place(monkeypatch):
    """Release item C2: the doi field of CITATION.cff is the one place that adds the software DOI to every citation;
    since the release (W1_020) it holds the DOI of version 1.1.0."""
    import __about__ as A
    data = about.citation_data()
    repo = data.get("repository-code", A.REPOSITORY)          # the citation takes the URL from CITATION.cff
    assert data["doi"] == "10.5281/zenodo.25173346"
    assert about.citation().endswith(f"{repo}. https://doi.org/10.5281/zenodo.25173346")
    monkeypatch.setattr(about, "citation_data", lambda path=None: {**data, "doi": "10.5281/zenodo.1"})
    assert about.citation().endswith(f"{repo}. https://doi.org/10.5281/zenodo.1")


def test_glance_tiles_never_show_a_sentence(tmp_path):
    """B7: without the archive the tile reads "Study 1 archive", muted "not on this computer"."""
    tiles = about.glance(tmp_path / "none", APP_DIR / "data")
    assert tiles[3] == ("Study 1 archive", "not on this computer", True)
    for fig, _, _ in tiles:
        assert len(fig.split()) <= 3


def test_practice_folder_is_labelled_everywhere(tmp_path):
    """E3: a practice run's numbers never travel without the label."""
    from ui.data import results as RS
    folder = tmp_path / "runs" / "claude-sonnet-4-6"
    folder.mkdir(parents=True)
    rec = [{"id": i, "predicted_emotion": "DRYRUN", "valid": False, "usage": {}} for i in range(3)]
    runs.write_json(folder / "german_condition1.json", rec)
    assert runs.is_practice_folder(folder)
    src = [s for s in RS.sources(tmp_path / "none", tmp_path / "runs", tmp_path) if s["kind"] == "run"][0]
    assert src["practice"] and src["label"].endswith(runs.PRACTICE_LABEL)
    t = tables.Table("x", "X", ["a"], [[1]], runs.PRACTICE_LABEL)
    assert tables.to_csv_bytes(t).decode().startswith(f"# {runs.PRACTICE_LABEL}")
    out = tables.write_xlsx([t], tmp_path / "x.xlsx")
    from openpyxl import load_workbook
    wb = load_workbook(out)
    assert ["Practice run", runs.PRACTICE_LABEL] in [[c.value for c in r] for r in wb["About"].iter_rows()]
    rec[0]["predicted_emotion"] = "joy"
    runs.write_json(folder / "german_condition1.json", rec)
    assert not runs.is_practice_folder(folder)


def test_study2b_models_arms_ceilings_and_billed():
    """W2_002 B2 and B3: Study 2b per model and arm, with output limit, calls, spent of the ceiling in force; D2 and D4
    named; the billed amount where the provider's charge differs from the runner's measure."""
    from ui.widgets.base import money as fmt
    rows = study2.models(study="S2B")
    assert [(r["id"], r["arm"]) for r in rows] == [(m, a) for m in ("claude-fable-5-2", "openai/gpt-6.2-astra",
                                                                    "google/gemini-4-argon") for a in ("low", "high")]
    assert all(r["calls"] == r["done"] == 23200 for r in rows)
    assert [r["limit"] for r in rows] == [2048, 2048, 2048, 2048, 8192, 8192]
    assert [fmt(r["ceiling"]) for r in rows] == ["$90.00", "$215.00", "$197.98", "$232.28", "$45.33", "$400.00"]
    assert [r["deviation"] for r in rows] == ["D2", "D2", None, None, None, "D4"]
    assert [fmt(r["billed"]) if r["billed"] is not None else None for r in rows] == \
        [None, None, None, None, "$41.72", "$599.11"]
    note = study2.ceiling_note(study="S2B")
    assert "D2 and D4 of docs/STUDY2B_DEVIATIONS.md" in note and "arm High $400.00 (registered $169.14)" in note
    assert all(("effort" in r["decoding"]) or ("reasoning" in r["decoding"]) for r in rows), [r["decoding"] for r in rows]


# ---------------------------------------------------------------------------
# W2_002 B4 and B5: the Results views of Study 2 and Study 2b against the registered tables and the records
# ---------------------------------------------------------------------------
def _study_data(study):
    from ui.charts import study2 as C2
    return C2.Study2Source(study2.analysis_dir(APP_DIR, study), study)


@pytest.mark.parametrize("study, n_rows", [("S2", 296), ("S2B", 1104)])     # S2B: 924, and 180 pair cells (W2_005)
def test_study_views_show_the_registered_tables_in_every_place(study, n_rows):
    """Each difference, interval, permutation p and n: registered table (house form of its exact value), screen
    table, chart label and workbook cell (through LibreOffice when installed) show the same digits."""
    from ui.data import crosscheck as X
    rows = X.study2_rows(_study_data(study))
    assert len(rows) == n_rows
    assert [r for r in rows if not r["agree"]] == []
    assert any(r["places"].get("registered table, primary.csv") == "+13.75" for r in rows) or study == "S2B"


def _runs_root(study):
    """The record files: EMOMETRIA_STUDY2_RUNS (a folder holding S2-2026/ and S2B-2026/, read only), the ignored
    study2_runs/ of the workspace, or the folder of the unzipped record package where the documents put it
    (emometria_S2B-2026_independent_check/records/, W1_007); the test is skipped where none holds them (a fresh
    clone)."""
    import os
    sid = study2.STUDIES[study]["id"]
    for base in (os.environ.get("EMOMETRIA_STUDY2_RUNS"), APP_DIR / "study2_runs",
                 APP_DIR / f"emometria_{sid}_independent_check" / "records"):
        if base and (Path(base) / sid).is_dir():
            return Path(base) / sid
    pytest.skip("the Study 2 record files are not in this workspace")


@pytest.mark.parametrize("study, n_cells, n_cards", [("S2", 72, 5), ("S2B", 228, 9)])
def test_study_views_n_and_differences_recounted_from_the_records(study, n_cells, n_cards):
    from ui.data import ncheck as N
    rows = N.study2_rows(_study_data(study), _runs_root(study))
    cards = [r for r in rows if r["row"] == "n stated in the subtitle"]
    assert len(cards) == n_cards and len(rows) - len(cards) == n_cells
    assert [r for r in rows if not r["agree"]] == []


def test_study_views_follow_the_house_standard():
    """Signed points, intervals in points, p in five decimals (never 0.00), context display names, registered and
    plain contrast names, the n, a source line; Study 2b per model and arm, with the reasoning contrast (no test)
    and the exploratory pooled table labelled so; sheet names within 31 characters; no long dash."""
    from ui.charts import study2 as C2
    from ui.charts.export import source_line, subtitle_for, table_of
    for study in ("S2", "S2B"):
        d = _study_data(study)
        specs = C2.specs(d)
        titles = [s.title for s in specs]
        assert "S2-X minus S2-B, cultural content alone" in titles
        assert "Pooled across the cue contexts (exploratory)" in titles
        for s in specs:
            t = table_of(s, d, None)
            assert len(t.name) <= 31
            sub, src = subtitle_for(s, d, None), source_line(s, d, None)
            assert "n = " in sub and src.startswith(f"Source: {study2.STUDIES[study]['name']}, Emometria ")
            for text in [s.title, sub, src] + [c for row in s.extra.get("display", s.table)(d, None).display_rows()
                                                for c in row]:
                assert "\u2013" not in text and "\u2014" not in text and "0.00 " != text
            if "display" in s.extra:
                disp = s.extra["display"](d, None)
                shown = disp.display_rows()
                if "Context" in disp.columns:
                    ctx = {r[disp.columns.index("Context")] for r in shown}
                    assert ctx <= {"Germany", "UAE", "Ethiopia", "India", "Mexico"}, ctx
                for col in ("Permutation p", "Bonferroni p"):
                    if col in disp.columns:
                        ps = [r[disp.columns.index(col)] for r in shown]
                        assert all(re.fullmatch(r"\d\.\d{5}", p) and float(p) > 0 for p in ps), ps
                diff = next(c for c in ("Difference", C2.RC_DIFF) if c in disp.columns)
                assert all(re.fullmatch(r"[+-]?\d+\.\d\d", r[disp.columns.index(diff)]) for r in shown)
                assert all(re.fullmatch(r"\[-?\d+\.\d\d, -?\d+\.\d\d\]", r[disp.columns.index("95% interval")])
                           for r in shown)
        if study == "S2B":
            assert [e for e in d.entries] == [(m, a) for m in ("claude-fable-5-2", "openai/gpt-6.2-astra",
                                                                "google/gemini-4-argon") for a in ("low", "high")]
            rc = [s for s in specs if s.id.startswith("s2b_rc_")]
            assert len(rc) == 8 and all("not a test" in s.subtitle or "no p-value" in s.subtitle for s in rc)
            assert all("p" not in [c.split()[-1] for c in s.extra.get("display", s.table)(d, None).columns]
                       for s in rc)


# CFF 1.2.0 root keys (https://citation-file-format.github.io/1.2.0/schema.json); `year` is not one of them.
CFF_1_2_0_KEYS = {"abstract", "authors", "cff-version", "commit", "contact", "date-released", "doi", "identifiers",
                  "keywords", "license", "license-url", "message", "preferred-citation", "references", "repository",
                  "repository-artifact", "repository-code", "title", "type", "url", "version"}


def test_citation_of_the_interface_reads_the_year_of_the_release_date():
    """W1_015: the year comes from date-released; W1_020: the software DOI of version 1.1.0 ends the citation."""
    assert about.citation() == ("Qzamil, R. (2026). Emometria: Measuring Cultural Context Effects on LLM Emotion "
                                "Inference (version 1.1.0) [Software]. https://github.com/rozitech-mba/Emometria. "
                                "https://doi.org/10.5281/zenodo.25173346")


def test_citation_file_uses_only_keys_of_the_cff_1_2_0_schema():
    """W1_015: GitHub and Zenodo validate CITATION.cff; every top-level key must be a CFF 1.2.0 key."""
    data = about.citation_data()
    assert data and set(data) <= CFF_1_2_0_KEYS, sorted(set(data) - CFF_1_2_0_KEYS)
    assert str(data["date-released"]) == "2026-12-14"
