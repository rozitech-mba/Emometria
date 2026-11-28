"""Screens of the interface, offscreen (QT_QPA_PLATFORM=offscreen), with the socket guard of conftest.py.

Every test uses its own settings file (EMOMETRIA_SETTINGS_FILE), so the user's
real settings and keys are never read or changed.
"""

import json
import os
import time
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from test_ui_data import ARCHIVE, LABELS, make_data_dir, make_records, needs_archive  # noqa: E402


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance() or QApplication([])
    from ui import theme
    theme.apply(app)
    return app


@pytest.fixture
def settings_file(tmp_path, monkeypatch):
    ini = tmp_path / "settings.ini"
    monkeypatch.setenv("EMOMETRIA_SETTINGS_FILE", str(ini))
    from ui import settings as S
    S.set(S.OUTPUT_DIR, str(tmp_path / "runs"))
    S.set(S.RESULTS_DIR, str(ARCHIVE) if ARCHIVE else str(tmp_path / "no_archive"))
    S.set(S.VIZ_DIR, str(tmp_path / "visuals"))
    return ini


@pytest.fixture
def window(qapp, settings_file):
    from ui.main_window import MainWindow
    w = MainWindow()
    w.resize(1360, 900)
    w.show()
    qapp.processEvents()
    yield w
    if w.state.run is not None:
        w.state.run.shutdown()
    w.close()
    w.deleteLater()
    qapp.processEvents()


def wait_until(qapp, cond, timeout=60.0):
    end = time.time() + timeout
    while time.time() < end:
        qapp.processEvents()
        if cond():
            return True
        time.sleep(0.02)
    return False


def find(w, name, cls=QWidget):
    obj = w.findChild(cls, name)
    assert obj is not None, f"no widget named {name}"
    return obj


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
def test_start_mode_is_stored(window, qapp):
    from ui import settings as S
    page = window.pages["setup"]
    page.mode_cards["live"].clicked.emit()
    assert S.get(S.START_MODE) == "live"
    assert page.mode_cards["live"].isChecked() and not page.mode_cards["archive"].isChecked()


def test_key_test_uses_only_free_calls(window, qapp):
    from ui import keycheck, settings as S
    calls = []

    class Models:
        def list(self, **kw):
            calls.append(("models.list", kw))

    class Messages:
        def create(self, **kw):
            calls.append(("messages.create", kw))

    class Client:
        models, messages = Models(), Messages()

    assert keycheck.check_anthropic("sk-ant-test-0000", client_factory=lambda k: Client()) == "works"
    got = []

    class Resp:
        status_code = 401

    assert keycheck.check_openrouter("sk-or-test", get=lambda url, **kw: got.append(url) or Resp()) == "rejected"
    assert calls == [("models.list", {"limit": 1})] and got == [keycheck.OPENROUTER_KEY_URL]
    assert keycheck.check_anthropic("") == "not set"
    # Each key has its own Test button: the key is saved first and stays saved, then tested alone.
    page = window.pages["setup"]
    page.load()
    page.key_edits["anthropic"].setText("sk-ant-test-0000")
    seen = []
    page.test_key("anthropic", check=lambda k: seen.append(k) or "works")
    assert wait_until(qapp, lambda: page.key_tests["anthropic"].isEnabled())
    assert S.get(S.API_KEY) == "sk-ant-test-0000" and seen == ["sk-ant-test-0000"]
    assert page.key_status["anthropic"].text.text() == "Works"
    assert page.key_status["openrouter"].text.text() == "Not set"   # the other key was not touched
    page.key_edits["openrouter"].setText("sk-or-test-1111")
    page.test_key("openrouter", check=lambda k: "rejected")
    assert wait_until(qapp, lambda: page.key_tests["openrouter"].isEnabled())
    assert page.key_status["openrouter"].text.text() == "Rejected"
    assert page.key_status["anthropic"].text.text() == "Works"       # still saved and still tested
    assert S.get(S.OPENROUTER_KEY) == "sk-or-test-1111"
    assert window.findChild(QWidget, "setup_test_keys") is None       # no combined test any more
    texts = [w.text() for w in page.findChildren(type(page.key_status["anthropic"].text))]
    assert not any("sk-ant" in t or "sk-or" in t for t in texts)


def test_guarded_output_folder_is_refused(window, qapp):
    from ui import settings as S
    from ui.data import APP_DIR
    page = window.pages["setup"]
    before = S.get(S.OUTPUT_DIR)
    page.output_dir.setText(str(APP_DIR / "results"))
    page._output_changed()
    assert S.get(S.OUTPUT_DIR) == before
    assert page.output_note.isVisible() or page.output_note.text().startswith("Refused")
    assert "Refused" in page.output_note.text()


def test_stored_1_0_default_falls_back_to_runs(qapp, settings_file):
    from ui import settings as S
    from ui.data import APP_DIR
    S.set(S.OUTPUT_DIR, str(APP_DIR / "results"))
    from ui.pages.setup import SetupPage
    from ui.app_state import AppState
    page = SetupPage(AppState())
    assert S.get(S.OUTPUT_DIR) == str(APP_DIR / "runs")
    assert "Refused" in page.output_note.text()


def test_unknown_price_disables_ceiling(window, qapp):
    from ui import settings as S
    page = window.pages["setup"]
    S.set(S.PROVIDER, "anthropic")
    S.set(S.ANTHROPIC_MODEL, "claude-opus-4-6")  # Study 1 default: no price in study2_config.py
    page.load()
    assert not page.ceiling.isEnabled()
    assert "Cost not available for this model" in page.price_line.text()
    idx = next(i for i in range(page.model_combo.count()) if page.model_combo.itemData(i) == ("anthropic", "claude-sonnet-4-6"))
    page.model_combo.setCurrentIndex(idx)
    assert page.ceiling.isEnabled() and "$3.00" in page.price_line.text()


# ---------------------------------------------------------------------------
# About
# ---------------------------------------------------------------------------
def test_about_texts_from_about_module(window, qapp):
    import __about__ as A
    window.show_page("about")
    assert find(window, "about_description").text() == A.DESCRIPTION
    assert find(window, "about_authorship").text() == A.AUTHORSHIP
    assert find(window, "about_ai_note").text() == A.AI_NOTE
    assert A.VERSION in find(window, "about_citation").text()
    assert find(window, "about_licence").text() == A.LICENSE


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------
def test_displayed_prompt_equals_built_file(window, qapp):
    from ui.data import prompts as D
    from ui.data.contexts import CONTEXTS
    page = window.pages["prompts"]
    n = 0
    for c in CONTEXTS:
        built = D.built_conditions(c["key"])
        for code in ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h"):
            button = page.cond_buttons[code]
            page.select(ctx=c["key"])
            assert button.isEnabled() == (code in built)
            if code not in built:
                continue
            page.select(code=code)
            f = D.STUDY2_DIR / f"{c['prefix']}_{code}.txt"
            assert page.displayed_text() == f.read_bytes().decode("utf-8"), (c["key"], code)
            n += 1
    assert n == 38


def test_archived_prompts_read_only(window, qapp):
    page = window.pages["prompts"]
    page.select(ctx="german", code="c3")
    assert not page.editable()
    assert not page.edit_btn.isVisible()
    page.edit_btn.setChecked(True)  # even if forced, archived prompts never enter editing
    assert not page.editing
    assert page.lock_text.text() == "Archived prompts are read only"


def test_new_prompt_set_outside_prompts(window, qapp, tmp_path, monkeypatch):
    from ui import settings as S
    from ui.data import APP_DIR, prompts as D
    monkeypatch.setattr(D, "PROMPT_SETS_DIR", tmp_path / "prompt_sets")
    page = window.pages["prompts"]
    before = sorted(p.name for p in (APP_DIR / "prompts").glob("*.txt"))
    dest = page.create_set("trial wording")
    assert dest == tmp_path / "prompt_sets" / "trial wording"
    assert S.get(S.PROMPTS_DIR) == str(dest) and page.editable()
    page.select(ctx="spanish", code="c4")
    page.edit_btn.setChecked(True)
    page.editor.setPlainText(page.editor.toPlainText() + "\nOne more sentence.")
    assert window.state.prompts_unsaved and "mexico_cited.txt" in find(window, "prompts_unsaved").text()
    page.edit_btn.setChecked(False)
    written = page.save_all()
    assert written == [dest / "mexico_cited.txt"] and not window.state.prompts_unsaved
    assert (dest / "mexico_cited.txt").read_text(encoding="utf-8").endswith("One more sentence.")
    assert sorted(p.name for p in (APP_DIR / "prompts").glob("*.txt")) == before
    from study2_guard import verify_study1_manifest
    assert not [p for p in verify_study1_manifest() if p.startswith(("hash changed: prompts", "unlisted"))]


@pytest.fixture(autouse=True)
def no_modal_boxes(monkeypatch):
    """A message box would wait for a click offscreen; any box opened during a test fails it instead."""
    from PySide6.QtWidgets import QInputDialog, QMessageBox

    def refuse(*args, **kwargs):
        raise AssertionError(f"a modal box was opened: {args[1:3]}")

    for name in ("warning", "question", "information", "critical"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(refuse))
    monkeypatch.setattr(QInputDialog, "getText", staticmethod(refuse))


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
PRICED = "claude-sonnet-4-6"   # listed in study2_config.py with prices


def live_settings(tmp_path, ceiling="1.00", n=20):
    from ui import settings as S
    data = make_data_dir(tmp_path, n=n)
    S.set(S.DATA_DIR, str(data))
    S.set(S.START_MODE, "live")
    S.set(S.PROVIDER, "anthropic")
    S.set(S.ANTHROPIC_MODEL, PRICED)
    S.set(S.API_KEY, "fixture-key-not-a-real-key")
    S.set(S.CEILING, ceiling)
    return data


def fake_call(input_tokens=10000, delay=0.003):
    def call(client, system, messages, provider, model):
        time.sleep(delay)
        return "joy", {"input_tokens": input_tokens, "output_tokens": 2, "cache_creation_input_tokens": 0,
                       "cache_read_input_tokens": 0}
    return call


def test_cell_states_from_fixture_files(window, qapp, tmp_path):
    from ui import settings as S
    from ui.data.runs import write_json
    live_settings(tmp_path)
    folder = Path(S.get(S.OUTPUT_DIR)) / PRICED
    folder.mkdir(parents=True)
    write_json(folder / "german_condition1.json", make_records(20))
    write_json(folder / "german_condition2.json", make_records(5, invalid=(1,)))
    window.show_page("run")
    page = window.pages["run"]
    page.refresh_all()
    words = {k: w.state.text() for k, w in page.cell_widgets.items()}
    counts = {k: w.count.text() for k, w in page.cell_widgets.items()}
    assert words[("german", 1)] == "Done" and counts[("german", 1)] == "20/20"
    assert words[("german", 2)] == "Incomplete" and counts[("german", 2)] == "5/20"
    assert words[("english", 1)] == "Queued" and counts[("english", 1)] == "0/20"
    assert len(page.cell_widgets) == 24


def test_live_mode_refuses_to_start_without_ceiling(window, qapp, tmp_path):
    live_settings(tmp_path, ceiling="")
    page = window.pages["run"]
    page.confirm = lambda *a: True
    page.refresh_all()
    assert not page.start_btn.isEnabled()
    assert "spending ceiling" in page.why.text()
    assert page.start({"call_fn": fake_call(), "client_factory": lambda: None}) is False
    assert window.state.run.state == "idle"


def test_unknown_price_blocks_paid_run_and_says_so(window, qapp, tmp_path):
    from ui import settings as S
    live_settings(tmp_path)
    S.set(S.ANTHROPIC_MODEL, "claude-opus-4-6")
    page = window.pages["run"]
    page.refresh_all()
    assert "Cost not available for this model" in page.spend_line.text()
    assert not page.start_btn.isEnabled() and "Cost not available" in page.why.text()


def test_guarded_output_folder_refused_by_the_run(window, qapp, tmp_path):
    from ui import settings as S
    from ui.data import APP_DIR
    live_settings(tmp_path)
    S.set(S.OUTPUT_DIR, str(APP_DIR / "results"))   # set behind the Setup screen's back
    page = window.pages["run"]
    page.refresh_all()
    assert "Refused" in page.why.text() and not page.start_btn.isEnabled()
    # The engine refuses on its own as well (1.0.0 guard check kept).
    run = window.state.run
    cfg_ = page.build_config()
    cfg_.update(dry_run=True)
    run.start(cfg_)
    assert run.wait(10)
    qapp.processEvents()
    assert run.state == "error" and "Refused" in run.end_text
    assert not (APP_DIR / "results").exists() or not any((APP_DIR / "results").rglob("*claude-sonnet*"))


def test_ceiling_pauses_simulated_run_at_90_percent(window, qapp, tmp_path):
    from ui import settings as S
    live_settings(tmp_path, ceiling="0.30", n=40)
    page = window.pages["run"]
    page.confirm = lambda *a: True
    page.context.setCurrentIndex(page.context.findData("german"))
    assert page.start({"call_fn": fake_call(), "client_factory": lambda: None})
    run = window.state.run
    assert wait_until(qapp, lambda: run.state == "paused", 30)
    st = run.status()
    assert st["pause_reason"] == "ceiling"
    assert st["spent"] >= 0.9 * 0.30
    assert st["spent"] < 0.30 + 0.05                      # at most the calls already in flight
    assert wait_until(qapp, lambda: any(e["word"] == "PAUSED" and "of the $0.30 ceiling (90 percent)" in e["text"]
                                        for e in run.events), 5)
    # Every answer so far is on disk, in scenario order.
    folder = Path(S.get(S.OUTPUT_DIR)) / PRICED
    saved = sum(len(json.loads(f.read_text())) for f in folder.glob("*.json"))
    assert wait_until(qapp, lambda: sum(len(json.loads(f.read_text())) for f in folder.glob("*.json")) == run.done, 5)
    for f in folder.glob("*.json"):
        idx = [r["index"] for r in json.loads(f.read_text())]
        assert idx == list(range(len(idx)))
    # Resume is refused while the ceiling is still reached, then works after raising it.
    assert run.resume(ceiling=0.30) is False and run.state == "paused"
    S.set(S.CEILING, "100")
    page.toggle_pause()
    assert run.state == "running"
    assert wait_until(qapp, lambda: run.state == "finished", 60)
    assert sum(len(json.loads(f.read_text())) for f in folder.glob("*.json")) == 160


def test_run_card_on_every_screen(window, qapp, tmp_path):
    from ui import settings as S
    live_settings(tmp_path, ceiling="50", n=60)
    page = window.pages["run"]
    page.confirm = lambda *a: True
    page.context.setCurrentIndex(page.context.findData("german"))
    slow = fake_call(input_tokens=100, delay=0.05)
    assert page.start({"call_fn": slow, "client_factory": lambda: None})
    run = window.state.run
    assert wait_until(qapp, lambda: run.done >= 1, 20)
    window.refresh_progress()
    card = window.rail.run_card
    assert card.isVisible()
    assert "Estimating" in card.lines.text()                  # fewer than ten calls so far
    for key in ("setup", "prompts", "results", "study2", "export", "about", "run"):
        window.show_page(key)
        qapp.processEvents()
        assert card.isVisible(), key
    assert wait_until(qapp, lambda: run.done >= 15, 30)
    window.refresh_progress()
    text = card.lines.text()
    assert "of 240 calls" in text and "of $50.00" in text and "left" in text
    assert card.pct.text().endswith("%")
    assert "run " in window.windowTitle() and window.windowTitle().endswith("%")
    assert window.rail.buttons["run"].badge.endswith("%")
    assert "Cell " in find(window, "run_progress_line").text()
    run.stop()
    assert run.wait(20)
    qapp.processEvents()
    window.refresh_progress()
    assert card.isVisible() and "STOPPED BY YOU" in card.state.text()
    card.dismissed.emit()
    window.state.run.dismiss_card()
    window.refresh_progress()
    assert not card.isVisible()


def test_step_states_in_the_rail(window, qapp):
    from ui import settings as S
    S.set(S.START_MODE, "archive")
    window.state.settings_changed.emit()
    assert window.rail.buttons["run"].state == "not_needed" and window.rail.buttons["run"].badge == "Not needed"
    S.set(S.START_MODE, "live")
    S.set(S.API_KEY, "")
    window.state.settings_changed.emit()
    assert window.rail.buttons["setup"].state == "attention"
    assert window.rail.buttons["setup"].badge == "Key missing"
    assert "Next: enter an API key in Setup" in window.rail.sentence.text()


def test_start_modes_lock_the_run_screen(window, qapp, tmp_path):
    from ui import settings as S
    live_settings(tmp_path)
    page = window.pages["run"]
    for mode in ("archive", "practice"):
        S.set(S.START_MODE, mode)
        page.refresh_all()
        assert page.dry.isChecked() and not page.dry.isEnabled()
        assert "dry run" in page.lock_note.text()
    S.set(S.START_MODE, "live")
    page.refresh_all()
    assert page.dry.isEnabled() and not page.dry.isChecked()
    assert page.mode_pill.text.text() == "Live mode: paid calls"
