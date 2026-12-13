"""Screens of the interface, offscreen (QT_QPA_PLATFORM=offscreen), with the socket guard of conftest.py.

Every test uses its own settings file (EMOMETRIA_SETTINGS_FILE), so the user's
real settings and keys are never read or changed.
"""

import json
import os
import time
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QWidget  # noqa: E402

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
    assert "is not used. New runs go to" in page.output_note.text()


def test_stored_1_0_default_falls_back_to_runs(qapp, settings_file):
    from ui import settings as S
    from ui.data import APP_DIR
    S.set(S.OUTPUT_DIR, str(APP_DIR / "results"))
    from ui.pages.setup import SetupPage
    from ui.app_state import AppState
    page = SetupPage(AppState())
    assert S.output_dir() == str(APP_DIR / "runs")              # new runs go to runs/
    assert S.get(S.OUTPUT_DIR) == str(APP_DIR / "results")      # the shared store is not changed
    assert page.output_dir.text() == "runs"                      # A2: shown relative to the application folder
    # A3: one short muted line under "Save new runs to"
    assert page.output_note.text() == ("The saved folder is inside the Study 1 archive and is not used. New runs go "
                                       "to runs.")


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
    from PySide6.QtWidgets import QLabel
    from ui.data import about as AB, identity as I
    window.show_page("about")
    assert find(window, "about_description").text() == A.DESCRIPTION
    # B1: authorship in the order of the house standard
    assert find(window, "about_affiliation").text().startswith("Independent Researcher, Cascais, Portugal. ORCID ")
    assert "0009-0008-0747-8660" in find(window, "about_affiliation").text()
    assert find(window, "about_credential").text() == I.CREDENTIAL
    assert find(window, "about_authorship").text() == "Research conceived, designed and directed by Rozi Qzamil."
    # B2
    assert find(window, "about_study1_lead").text().startswith(
        "Study 1 is the experiment of the author's MBA dissertation (degree awarded with Distinction)")
    assert find(window, "about_academic").text() == "University of Cumbria, delivered with Robert Kennedy College, 2026"
    assert find(window, "about_new_studies").text() == "Study 2 and Study 2b are new preregistered studies."
    # B3, B4, B5, B6
    assert find(window, "about_ai_note").text() == I.AI_DISCLOSURE
    assert find(window, "about_ai_note_2b").text() == A.AI_DISCLOSURE_STUDY2B          # C1: both studies
    assert "docs/STUDY2B_PREREGISTRATION.md, Section 3 (Disclosures), line 28" in find(window, "about_ai_source").text()
    assert find(window, "about_version").text() == "Version 1.1.0"
    assert "HETK3" in find(window, "about_registration_study_2").text()
    assert "NXRA9" in find(window, "about_registration_study_2b").text()
    cite = find(window, "about_citation").text()
    assert A.VERSION in cite and "[" not in cite.replace("[Software]", "") and cite == AB.citation()
    assert find(window, "export_citation").text() == cite        # one source for About and Export
    lic = " ".join(w.text() for w in find(window, "about_licence").findChildren(QLabel))
    for terms in ("MIT", "CC BY 4.0", "SIL Open Font License 1.1", "under their original terms"):
        assert terms in lic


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
    assert page.build_config()["output_dir"] == str(APP_DIR / "runs")   # the guarded folder is never used
    # The engine refuses on its own as well (1.0.0 guard check kept).
    run = window.state.run
    cfg_ = page.build_config()
    cfg_.update(dry_run=True, output_dir=str(APP_DIR / "results"))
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


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
def make_source(root, models=("model-a", "model-b"), n=30):
    """A results source with complete synthetic cells (every model, context and condition)."""
    from ui.data.contexts import CONTEXTS
    from ui.data.runs import write_json
    for mi, m in enumerate(models):
        for c in CONTEXTS:
            for k in (1, 2, 3, 4):
                f = Path(root) / m / f"{c['key']}_condition{k}.json"
                f.parent.mkdir(parents=True, exist_ok=True)
                recs = make_records(n, correct_until=n // 2 + k * 2 + mi)
                for r in recs:
                    r["question"] = f"{c['key']} scenario {r['index']}?"
                write_json(f, recs)
    return Path(root)


def _inventory():
    import re as _re
    from ui.data import APP_DIR
    text = (APP_DIR / "docs" / "ui" / "OUTPUT_INVENTORY.md").read_text(encoding="utf-8")
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 6 and _re.match(r"^[A-Z]\d+$", cells[0]):
            rows.append({"id": cells[0], "output": cells[1], "by": cells[2], "tab": cells[3],
                         "cards": _re.findall(r"`([a-z0-9_]+)`", cells[4]) +
                                  ([f"emo_confusion_{k}" for k in (2, 3)] if "to" in cells[4] and "confusion" in cells[4] else []),
                         "downloads": cells[5]})
    return text, rows


def _code_outputs():
    """From the code: every plot_* and fig_* function, and every analysis function the three reports call."""
    import ast
    from ui.data import APP_DIR
    out = set()
    for mod in ("visualize_results", "statistical_visualization", "compare_models"):
        tree = ast.parse((APP_DIR / f"{mod}.py").read_text(encoding="utf-8"))
        out |= {n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith(("plot_", "fig_"))}
    for mod, entry in (("analyse_results", "analyse"), ("statistical_analysis", "run_analysis")):
        tree = ast.parse((APP_DIR / f"{mod}.py").read_text(encoding="utf-8"))
        defs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == entry)
        called = {c.func.id for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)}
        out |= (called & defs) - {"accuracy", "score_items"}
        out.add(entry)
    out |= {"print_report", "check_completeness", "print_completeness_grid", "print_cost_summary", "print_rankings",
            "analyse_per_model", "model_agreement", "item_difficulty", "condition_interaction", "best_model_per_slot",
            "build_report"}
    return out


def test_output_inventory_has_view_and_download(window, qapp):
    from ui.charts import BY_ID, CARDS
    text, rows = _inventory()
    code = _code_outputs()
    missing = [name for name in sorted(code) if f"`{name}`" not in text]
    assert not missing, f"outputs in the code without an inventory row: {missing}"
    widgets = {"report_analysis", "report_statistical", "report_comparison", "legacy_visualize", "legacy_stat_plots",
               "legacy_compare_models", "run_cells", "run_spend_tile", "run_show_log", "run_cost_summary"}
    for r in rows:
        assert r["cards"], r["id"]
        for card in r["cards"]:
            if card in widgets:
                continue
            assert card in BY_ID, f"{r['id']}: no view {card}"
            spec = BY_ID[card]
            if "Chart" in r["downloads"]:
                assert spec.draw is not None, f"{r['id']}: {card} has no chart download"
            if "Table" in r["downloads"]:
                assert spec.table is not None, f"{r['id']}: {card} has no table download"
    # Every legacy figure function has its own renderer.
    legacy = " ".join(" ".join(c.legacy) for c in CARDS)
    for name in sorted(n for n in code if n.startswith(("plot_", "fig_"))):
        assert name in legacy, f"no renderer for {name}"
    # The widget outputs exist in the window (the report cards once the Reports tab is built).
    for name in ("run_cells", "run_spend_tile", "run_show_log", "run_cost_summary", "legacy_visualize"):
        if name != "legacy_visualize":
            find(window, name)


def test_results_empty_state_without_data(window, qapp, tmp_path):
    from ui import settings as S
    S.set(S.RESULTS_DIR, str(tmp_path / "nothing_here"))
    window.state.settings_changed.emit()
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source("archive")
    qapp.processEvents()
    texts = " ".join(w.text() for w in page.findChildren(type(page.dl_note)) if w.isVisible())
    assert "No Study 1 results were found" in texts and str(tmp_path / "nothing_here") in texts
    assert not page.findChildren(QWidget, "headline_0")
    assert page.findChild(QWidget, "ov_numbers") is None


@needs_archive
def test_headlines_equal_reproduction_record(window, qapp):
    from ui.data import study1
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source("archive")
    page.pick_tab("overview")
    assert wait_until(qapp, lambda: page.findChild(QWidget, "headline_2") is not None, 90)
    rec = study1.accepted_record()
    shown = [find(page, f"headline_{i}").text() for i in range(3)]
    assert shown == [f"{rec[k]['estimate']:+.2f}" for k in ("pooled C3 - C2", "Germany C4 - C1", "Mexico C4 - C1")]
    lo, hi = rec["pooled C3 - C2"]["ci"]
    assert find(page, "headline_interval_0").text() == \
        f"95% interval [{lo:.2f}, {hi:.2f}], p = {rec['pooled C3 - C2']['p']:.5f}"   # round 3, A2: permutation p
    assert wait_until(qapp, lambda: window.state.results_shown, 60)


def test_every_tab_builds_from_a_fixture_source(window, qapp, tmp_path):
    from ui import settings as S
    from ui.charts import TABS
    make_source(tmp_path / "archive_like")
    S.set(S.RESULTS_DIR, str(tmp_path / "archive_like"))
    window.state.settings_changed.emit()
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source("archive")
    for tab, _ in TABS:
        page.pick_tab(tab)
        assert wait_until(qapp, lambda: not page.task.isVisible() or page.task.bar.maximum() == 1, 120), tab
        assert wait_until(qapp, lambda: page.task.text.text() in ("",) or not page.task.isVisible(), 60), tab
    for name in ("acc_grouped", "emo_confusion_4", "stat_forest", "mod_agreement", "report_statistical",
                 "ov_numbers"):
        assert page.findChild(QWidget, name) is not None, name
    assert page.findChild(QWidget, "ov_contrasts") is None   # headline cards need the Study 1 archive


# ---------------------------------------------------------------------------
# Study 2
# ---------------------------------------------------------------------------
def test_study2_screen_missing_file_states(window, qapp, tmp_path):
    """Missing files are named for both studies; nothing is created (a fixture of a workspace without records)."""
    page = window.pages["study2"]
    empty = tmp_path / "empty_app"
    empty.mkdir()
    page.root = empty
    page.show_study("S2")
    assert find(page, "study2_tile_1_value").text() == "docs/STUDY2_FREEZE.md is missing"
    assert find(page, "study2_tile_2_value").text() == "docs/STUDY2_PREREGISTRATION.md is missing"
    assert find(page, "study2_tile_3_value").text() == "Not started"
    assert "not registered yet" in find(page, "study2_footer").text()
    page.show_study("S2B")
    assert find(page, "study2_tile_1_value").text() == "docs/STUDY2B_FREEZE.md is missing"
    assert find(page, "study2_tile_2_value").text() == "docs/STUDY2B_PREREGISTRATION.md is missing"
    assert not list(empty.iterdir())             # nothing was created
    page.root = None
    page.show_study("S2")


@pytest.mark.parametrize("study, tag, reg, calls, rows, total", [
    ("S2", "v1.1.0-rc5", "Registered 28 November 2026, DOI 10.17605/OSF.IO/HETK3", "84,800 of 84,800 calls, complete",
     4, "Spending ceilings in total: $351.00 in force ($321.00 registered)"),
    ("S2B", "v1.1.0-s2b3", "Registered 29 November 2026, DOI 10.17605/OSF.IO/NXRA9",
     "139,200 of 139,200 calls, complete", 6, "Spending ceilings in total: $1,180.59 in force ($839.53 registered)"),
])
def test_study2_screen_shows_the_closed_studies_complete(window, qapp, study, tag, reg, calls, rows, total):
    """W2_002 B1 to B3: both closed studies complete from the tracked record, behind one switch; models per arm in
    Study 2b; the ceiling in force with its note; the billed amount where it differs."""
    window.show_page("study2")
    page = window.pages["study2"]
    page.root = None
    find(page, f"study2_switch_{study.lower()}", QPushButton).click()
    qapp.processEvents()
    assert page.study == study
    assert find(page, "study2_tile_1_value").text() == tag
    assert find(page, "study2_tile_2_value").text() == reg
    assert find(page, "study2_tile_3_value").text() == calls
    assert window.state.study2_state["state"] == "analysed"
    assert find(page, "study2_col_calls", QLabel).text() == "calls, done of planned"
    assert find(page, "study2_col_ceiling", QLabel).text() == "spent of ceiling"
    assert find(page, "study2_total_ceiling", QLabel).text() == total
    note = find(page, "study2_ceiling_note", QLabel).text()
    if study == "S2":
        assert find(page, "study2_model_google_gemini-4-neon", QLabel) is not None
        assert "google/gemini-4-neon: $200.00 (registered $170.00)" in note and "docs/DEVIATIONS.md" in note
    else:
        for m in ("claude-fable-5-2", "openai_gpt-6.2-astra", "google_gemini-4-argon"):
            for arm in ("low", "high"):
                assert find(page, f"study2_model_{m}_{arm}", QLabel) is not None
        assert "D2 and D4 of docs/STUDY2B_DEVIATIONS.md" in note
        billed = [w.text() for w in page.findChildren(QLabel) if (w.objectName() or "").startswith("study2_billed_")
                  and w.objectName() != "study2_billed_note"]
        assert any("$599.11" in t for t in billed) and any("$41.72" in t for t in billed)
    # Read only: no control on this screen starts or changes a run.
    assert not [b for b in page.findChildren(QPushButton) if any(w in b.text().lower() for w in ("run", "start"))]
    find(page, "study2_switch_s2", QPushButton).click()


def test_setup_says_how_to_get_the_archive(window, qapp, tmp_path):
    """Release item C3: without the Study 1 archive, Setup names results.zip on the release page of 1.1.0 and the
    folder results/; with the archive the note is hidden."""
    from ui import settings as S
    S.set(S.RESULTS_DIR, str(tmp_path / "no_archive"))
    window.state.settings_changed.emit()
    window.show_page("setup")
    page = window.pages["setup"]
    page.load()
    qapp.processEvents()
    note = find(page, "setup_archive_missing")
    text = find(page, "setup_archive_missing_text", QLabel).text()
    assert note.isVisible()
    assert "results.zip" in text and "https://github.com/rozitech-mba/Emometria/releases/tag/v1.1.0" in text
    assert "results/" in text
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "archive", n=4)))
    page.load()
    assert not note.isVisible()


def _shown_texts(widget) -> list:
    """Every text a reader sees in a widget tree: labels, buttons, tool tips, text views, table cells, list items."""
    from PySide6.QtWidgets import QAbstractButton, QComboBox, QTableWidget, QTextBrowser
    out = []
    for w in [widget] + widget.findChildren(QWidget):
        if isinstance(w, (QLabel, QAbstractButton)):
            out.append(w.text())
        if isinstance(w, QTextBrowser):
            out.append(w.toPlainText())
        if isinstance(w, QComboBox):
            out += [w.itemText(i) for i in range(w.count())]
        if isinstance(w, QTableWidget):
            out += [w.horizontalHeaderItem(c).text() for c in range(w.columnCount()) if w.horizontalHeaderItem(c)]
            out += [w.item(r, c).text() for r in range(w.rowCount()) for c in range(w.columnCount()) if w.item(r, c)]
        if w.toolTip():
            out.append(w.toolTip())
    return out


def test_no_long_dash_on_any_screen(window, qapp):
    """Release item C7: no en dash and no em dash in a text of the interface. Prompt texts and benchmark items are
    shown exactly as they are, so a text that is part of a prompt file or a data file is left out."""
    from ui.data import APP_DIR
    sources = " ".join(p.read_text(encoding="utf-8", errors="replace") for p in
                       list((APP_DIR / "prompts").rglob("*.txt")) + list((APP_DIR / "data").glob("*.json")))
    bad = []
    for key in ("setup", "prompts", "run", "results", "study2", "export", "about"):
        window.show_page(key)
        qapp.processEvents()
        pages = [key]
        if key == "study2":
            window.pages["study2"].show_study("S2B")
            qapp.processEvents()
        if key == "results":
            for src in ("study2", "study2b"):
                window.pages["results"].pick_source(src)
                qapp.processEvents()
                bad += [(src, t) for t in _shown_texts(window.pages["results"]) if any(
                    d in t for d in ("\u2013", "\u2014"))]
        for t in _shown_texts(window.pages[key]):
            if any(d in t for d in ("\u2013", "\u2014")) and t.strip() not in sources:
                bad.append((pages[0], t[:80]))
    window.pages["study2"].show_study("S2")
    window.pages["results"].pick_source("archive")
    assert bad == []


def test_results_views_of_both_closed_studies(window, qapp):
    """W2_002 B4: the Results screen has a view of Study 2 and one of Study 2b; the Study 2 screen opens the view of
    the study shown; every card of the view is built, with its chart or its table."""
    from ui.charts import study2 as C2
    from ui.data import study2 as D
    window.show_page("results")
    page = window.pages["results"]
    keys = [s["key"] for s in page.sources]
    assert "study2" in keys and "study2b" in keys
    for key, study in (("study2", "S2"), ("study2b", "S2B")):
        page.pick_source(key)
        qapp.processEvents()
        view = page.stack.currentWidget()
        assert view.objectName() == f"results_view_{key}"
        assert not page.tabs.isVisible()
        data = C2.Study2Source(D.analysis_dir(D.APP_DIR, study), study)
        for spec in C2.specs(data):
            card = view.findChild(QWidget, spec.id)
            assert card is not None, spec.id
            assert getattr(card, "canvas", None) is not None or getattr(card, "table", None) is not None
        assert view.findChild(QWidget, f"{data.prefix}_scenario_table") is not None
    s2 = window.pages["study2"]
    window.show_page("study2")
    s2.show_study("S2B")
    s2.open_results()
    qapp.processEvents()
    assert window.pages["results"].source_key == "study2b"
    s2.show_study("S2")
    page.pick_source("archive")


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------
def test_export_screen_builds_the_project_file(window, qapp, tmp_path):
    from ui import settings as S
    src = make_source(tmp_path / "archive_like", n=10)
    S.set(S.RESULTS_DIR, str(src))
    window.state.settings_changed.emit()
    window.show_page("export")
    page = window.pages["export"]
    page.refresh()
    assert page.scope.currentData() == "study1"
    assert find(page, "export_filename").text().startswith("emometria_project_study1_")
    shown = []
    page.notify = shown.append
    page.opt_quality.setChecked(False)
    page.download_project(folder=str(tmp_path / "out"))
    assert page.progress_dialog is not None
    assert wait_until(qapp, lambda: bool(shown) or "not written" in page.task.text.text(), 300)
    assert shown and shown[0].is_file() and shown[0].name.startswith("emometria_project_study1_")
    assert "Saved" in page.task.text.text()
    window.refresh_progress()
    assert window.rail.buttons["export"].state == "done"
    # A guarded folder is refused with the guard's message; nothing is written.
    from ui.data import APP_DIR
    shown.clear()
    page.download_project(folder=str(APP_DIR / "results" / "x"))
    assert wait_until(qapp, lambda: page.go.isEnabled(), 60)
    assert "Refused" in page.task.text.text() and not shown


@pytest.fixture(scope="session", autouse=True)
def _qt_teardown():
    """Delete every window and finished task while the QApplication still exists (clean interpreter exit)."""
    yield
    import gc
    app = QApplication.instance()
    if app is None:
        return
    for w in app.topLevelWidgets():
        w.close()
        w.deleteLater()
    app.processEvents()
    from ui import tasks
    tasks._live.clear()
    gc.collect()
    app.processEvents()



def test_guarded_folders_of_another_checkout_are_refused(window, qapp, tmp_path):
    """The settings store is shared: folders of another Emometria checkout must be guarded too."""
    from ui import settings as S
    from ui.data import prompts as D
    from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
    other = tmp_path / "other_checkout"
    (other / "results" / "m").mkdir(parents=True)
    (other / "prompts").mkdir()
    (other / "study1_manifest.json").write_text("{}", encoding="utf-8")
    for p in (other / "results", other / "results" / "m", other / "prompts", other / "primary_run_data" / "x"):
        with pytest.raises(ArchiveWriteRefused):
            refuse_protected_output(p)
    assert refuse_protected_output(other / "runs") == (other / "runs").resolve()
    assert D.is_archived(other / "prompts")
    with pytest.raises(D.PromptSetError):
        D.save_prompt(other / "prompts", "germany_uncited.txt", "changed")
    S.set(S.OUTPUT_DIR, str(other / "results"))
    window.state.settings_changed.emit()
    page = window.pages["run"]
    page.refresh_all()
    assert S.output_dir() != str(other / "results") and S.get(S.OUTPUT_DIR) == str(other / "results")
    assert page.build_config()["output_dir"] == S.output_dir()
    run = window.state.run
    cfg_ = page.build_config()
    cfg_.update(dry_run=True, output_dir=str(other / "results"))
    run.start(cfg_)
    assert run.wait(10)
    qapp.processEvents()
    assert run.state == "error" and "Refused" in run.end_text
    assert [p.name for p in (other / "results").iterdir()] == ["m"]



def test_pasted_key_with_line_break_is_cleaned(window, qapp):
    from ui import settings as S
    S.set(S.API_KEY, "sk-ant-abc\ndef ")
    assert S.api_key("anthropic") == "sk-ant-abcdef"
    page = window.pages["setup"]
    page.load()
    seen = []
    page.test_key("anthropic", check=lambda k: seen.append(k) or "works")
    assert wait_until(qapp, lambda: page.key_tests["anthropic"].isEnabled())
    assert seen == ["sk-ant-abcdef"]


def test_model_field_shows_the_real_choice(window, qapp):
    from ui import settings as S
    S.set(S.PROVIDER, "openrouter")
    S.set(S.OPENROUTER_MODEL, "No model selected")
    page = window.pages["setup"]
    page.load()
    assert page.model_combo.currentText() == "No model chosen yet"
    assert page.provider_combo.currentText().startswith("OpenRouter")          # D3: provider is its own choice
    assert page.choose_or.isVisible() is page.choose_or.isVisibleTo(page)
    assert page.choose_or.text() == "Choose an OpenRouter model"
    assert page.price_line.text() == "Choose a model to set a spending ceiling."   # D4
