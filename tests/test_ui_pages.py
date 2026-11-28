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
