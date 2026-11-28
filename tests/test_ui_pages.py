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
    # The page runs the checks in the background and shows a word per key.
    S.set(S.API_KEY, "sk-ant-test-0000")
    page = window.pages["setup"]
    page.load()
    job = page.test_both_keys(anthropic_check=lambda k: "works", openrouter_check=lambda k: "not set")
    assert wait_until(qapp, lambda: page.test_keys.isEnabled())
    assert page.key_status["anthropic"].text.text() == "Works"
    assert page.key_status["openrouter"].text.text() == "Not set"
    assert "sk-ant" not in page.key_task.text.text()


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
