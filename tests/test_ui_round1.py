"""UI corrections, round 1: the window-level checks (offscreen, temporary settings stores only)."""

import os
import zipfile
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QApplication, QComboBox, QLabel, QLineEdit, QWidget  # noqa: E402

from test_ui_data import make_data_dir, make_records  # noqa: E402,F401
from test_ui_pages import find, make_source, qapp, settings_file, wait_until, window  # noqa: E402,F401

PAGES = ("setup", "prompts", "run", "results", "study2", "export", "about")


# ---------------------------------------------------------------------------
# A1: own settings store, one import of the 1.0.0 keys
# ---------------------------------------------------------------------------
def _ini(path: Path, values: dict):
    from PySide6.QtCore import QSettings
    s = QSettings(str(path), QSettings.IniFormat)
    for k, v in values.items():
        s.setValue(k, v)
    s.sync()


def _read_ini(path: Path) -> dict:
    from PySide6.QtCore import QSettings
    s = QSettings(str(path), QSettings.IniFormat)
    return {k: s.value(k) for k in s.allKeys()}


LEGACY_VALUES = {"api_key": "sk-ant-legacy-0000\n", "openrouter_api_key": "sk-or-legacy-1111",
                 "provider": "openrouter", "openrouter_model": "openai/gpt-4o", "parallel_requests": "3",
                 "data_dir": "/elsewhere/data", "prompts_dir": "/elsewhere/prompts", "output_dir": "/elsewhere/results",
                 "viz_dir": "/elsewhere/visuals"}


@pytest.fixture
def stores(tmp_path, monkeypatch):
    own, legacy = tmp_path / "own.ini", tmp_path / "legacy.ini"
    monkeypatch.setenv("EMOMETRIA_SETTINGS_FILE", str(own))
    monkeypatch.setenv("EMOMETRIA_LEGACY_SETTINGS_FILE", str(legacy))
    return own, legacy


def test_settings_store_is_its_own(stores):
    from ui import settings as S
    own, legacy = stores
    assert S.STORE_APP == "Emometria 1.1" and S.LEGACY_APP == "Emometria"
    S.set(S.PROVIDER, "anthropic")
    assert own.is_file() and not legacy.exists()      # the 1.0.0 store is never written


def test_import_takes_only_the_two_keys_provider_model_and_parallel(stores):
    from ui import settings as S
    own, legacy = stores
    _ini(legacy, LEGACY_VALUES)
    before = legacy.read_bytes()
    assert S.import_from_1_0_0()
    got = _read_ini(own)
    assert got[S.API_KEY] == "sk-ant-legacy-0000"                  # cleaned of the line break
    assert got[S.OPENROUTER_KEY] == "sk-or-legacy-1111"
    assert got[S.PROVIDER] == "openrouter" and got[S.OPENROUTER_MODEL] == "openai/gpt-4o"
    assert str(got[S.PARALLEL]) == "3"
    for folder in ("data_dir", "prompts_dir", "output_dir", "viz_dir"):
        assert folder not in got, folder                          # folders always start from the defaults
    assert legacy.read_bytes() == before                          # the 1.0.0 store is unchanged
    assert S.output_dir() == S.defaults()[S.OUTPUT_DIR]


def test_import_happens_once_and_never_over_own_values(stores):
    from ui import settings as S
    own, legacy = stores
    _ini(legacy, LEGACY_VALUES)
    S.set(S.API_KEY, "sk-ant-own-2222")
    assert not S.import_from_1_0_0()
    assert S.get(S.API_KEY) == "sk-ant-own-2222" and S.get(S.OPENROUTER_KEY) in (None, "")
    own.unlink()
    assert S.import_from_1_0_0()
    _ini(legacy, {**LEGACY_VALUES, "api_key": "sk-ant-changed-3333"})
    assert not S.import_from_1_0_0()                              # the marker stops a second import
    assert S.get(S.API_KEY) == "sk-ant-legacy-0000"


def test_no_import_without_a_1_0_0_store(stores):
    from ui import settings as S
    own, legacy = stores
    assert not S.import_from_1_0_0()
    assert not legacy.exists()


# ---------------------------------------------------------------------------
# A2: no screen and no exported file shows the home path
# ---------------------------------------------------------------------------
def _screen_texts(window):
    out = []
    for w in window.findChildren(QWidget):
        if isinstance(w, QLabel):
            out.append(w.text())
        elif isinstance(w, QLineEdit):
            out.append(w.text())
            out.append(w.placeholderText())
        elif isinstance(w, QComboBox):
            out += [w.itemText(i) for i in range(w.count())]
        elif isinstance(w, QAbstractButton):
            out.append(w.text())
        out.append(w.toolTip())
        out.append(w.accessibleName())
    return out


def test_no_screen_shows_the_home_path(qapp, settings_file, tmp_path, monkeypatch):
    from ui import settings as S
    from ui.main_window import MainWindow
    real_home = str(Path.home())
    fake_home = tmp_path / "home"
    (fake_home / "Elsewhere" / "runs").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(fake_home))
    assert str(Path.home()) == str(fake_home)
    S.set(S.OUTPUT_DIR, str(fake_home / "Elsewhere" / "runs"))
    S.set(S.RESULTS_DIR, str(fake_home / "Elsewhere" / "no_archive"))
    w = MainWindow()
    w.resize(1360, 900)
    w.show()
    try:
        for key in PAGES:
            w.show_page(key)
            qapp.processEvents()
        texts = _screen_texts(w)
        for t in texts:
            assert real_home not in t, t
            assert str(fake_home) not in t, t
        assert any("~/Elsewhere/runs" in t for t in texts)         # outside the app folder: "~"
        assert Path(S.defaults()[S.OUTPUT_DIR]).name == "runs"
    finally:
        if w.state.run is not None:
            w.state.run.shutdown()
        w.close()
        w.deleteLater()
        qapp.processEvents()


def _pdf_text(path: Path) -> str:
    from PySide6.QtPdf import QPdfDocument
    doc = QPdfDocument()
    doc.load(str(path))
    return "\n".join(doc.getAllText(i).text() for i in range(doc.pageCount()))


def test_no_exported_file_shows_the_home_path(qapp, tmp_path, monkeypatch):
    """Every file of a Study 1 bundle: text, JSON, CSV, the PDF texts and the XML inside docx and xlsx."""
    import export_bundle as EB
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("HOME", str(fake_home))
    src = make_source(fake_home / "Elsewhere" / "archive", n=10)
    zpath = EB.build_bundle("study1", fake_home / "Elsewhere" / "out", results_dir=src,
                            runs_dir=fake_home / "no_runs", options={"print_quality": False})
    real_home = os.path.expanduser("~" + os.environ.get("USER", "")) if os.environ.get("USER") else None
    needles = [str(fake_home), str(tmp_path)] + ([real_home] if real_home and real_home != "~" else [])
    work = tmp_path / "unzipped"
    with zipfile.ZipFile(zpath) as z:
        z.extractall(work)
    checked = 0
    for f in sorted(work.rglob("*")):
        if not f.is_file():
            continue
        if f.suffix == ".pdf":
            text = _pdf_text(f)
        elif f.suffix in (".docx", ".xlsx"):
            with zipfile.ZipFile(f) as inner:
                text = "\n".join(inner.read(n).decode("utf-8", "replace") for n in inner.namelist()
                                 if n.endswith(".xml"))
        elif f.suffix == ".png":
            continue
        else:
            text = f.read_bytes().decode("utf-8", "replace")
        for n in needles:
            assert n not in text, (f.relative_to(work), n)
        checked += 1
    assert checked > 20
    assert (work / "README.pdf").is_file() and (work / "run_record.json").is_file()
    # B5: README.pdf carries the one citation, and its text copies out as written (no private glyph codes)
    from ui.data import about
    readme = " ".join(_pdf_text(work / "README.pdf").split())
    assert " ".join(about.citation().split()) in readme
    for part in ("0009-0008-0747-8660", "(University of Cumbria, delivered with Robert Kennedy College, 2026)",
                 "OSF.IO/HETK3"):
        assert part in readme, part
    assert not any(0xE000 <= ord(ch) <= 0xF8FF for ch in readme)


# ---------------------------------------------------------------------------
# D15 and D17
# ---------------------------------------------------------------------------
def test_titles_resolve_to_source_serif_semibold(window, qapp):
    from PySide6.QtGui import QFontInfo
    for key in ("setup", "about", "study2"):
        window.show_page(key)
        qapp.processEvents()
    for name in ("pageTitle", "prompts_title"):
        lab = window.findChild(QLabel, name)
        if lab is None:
            continue
        info = QFontInfo(lab.font())
        assert info.family() == "Source Serif 4", (name, info.family())
        assert lab.font().weight() >= 600
    titles = [w for w in window.findChildren(QLabel) if w.objectName() == "pageTitle"]
    assert titles
    for t in titles:
        assert QFontInfo(t.font()).family() == "Source Serif 4"


def test_one_top_level_window_after_every_screen(window, qapp):
    """D17: no parentless widget becomes a window of its own."""
    for key in PAGES:
        window.show_page(key)
        qapp.processEvents()
    window.show_page("run")
    qapp.processEvents()
    tops = [w for w in QApplication.topLevelWidgets() if w.isVisible() and w.isWindow()
            and not (w.windowFlags() & (Qt.ToolTip | Qt.Popup) == (Qt.ToolTip | Qt.Popup))
            and w.windowType() in (Qt.Window, Qt.Dialog)]
    assert tops == [window], [(type(w).__name__, w.objectName(), getattr(w, "text", lambda: "")()) for w in tops]


# ---------------------------------------------------------------------------
# Setup and Run: D3 to D9, D13, D16, E2, E3
# ---------------------------------------------------------------------------
def test_every_dropdown_has_the_chevron():
    from ui import tokens as T
    qss = T.stylesheet("ICONS")
    assert "QComboBox::down-arrow" in qss and "ICONS/chevron-down-primary.svg" in qss
    assert "ICONS/chevron-down-white.svg" in qss


def test_run_screen_without_a_model_and_without_a_ceiling(window, qapp):
    from ui import settings as S
    S.set(S.PROVIDER, "openrouter")
    S.set(S.OPENROUTER_MODEL, "")
    S.set(S.START_MODE, "live")
    S.set(S.CEILING, "")
    window.state.settings_changed.emit()
    window.show_page("run")
    page = window.pages["run"]
    page.dry.setChecked(False)
    page.refresh_all()
    qapp.processEvents()
    assert page.cells_note.text() == "No model selected yet."                         # D5
    assert not page.spend_bar.isVisible()                                              # D6
    assert find(page, "run_contexts_note").text() == ("All scenarios are in English. The six contexts are the "
                                                       "country sets of CuLEmo.")       # D7
    keys = {w.text() for w in page.findChildren(QLabel)}
    assert {"english", "german", "arabic", "amharic", "hindi", "spanish"} <= keys
    for lang in ("German", "Arabic", "Amharic", "Hindi", "Spanish"):
        assert lang not in keys
    combo = find(page, "run_max_items", QComboBox)                                     # D9: a dropdown
    assert combo.currentText() == "All" and page.max_value() is None
    combo.setEditText("20")
    assert page.max_value() == 20
    S.set(S.CEILING, "42")
    window.state.settings_changed.emit()
    page.refresh_all()
    S.set(S.ANTHROPIC_MODEL, "claude-sonnet-4-6")
    S.set(S.PROVIDER, "anthropic")
    page.refresh_all()
    qapp.processEvents()
    assert page.t_spend.unit.text() == "of $42.00 ceiling"                             # D16
    assert page.spend_bar.isVisible()


def test_buttons_take_focus_from_the_keyboard_only(window, qapp):
    """D13: a mouse click never leaves a focus ring."""
    for key in PAGES:
        window.show_page(key)
        qapp.processEvents()
        for b in window.pages[key].findChildren(QAbstractButton):
            if b.focusPolicy() != Qt.NoFocus:
                assert b.focusPolicy() == Qt.TabFocus, (key, b.objectName(), b.text())
    assert window.rail.download.property("kind") == "onInk"                             # D14


def test_cost_summary_downloads_next_to_the_log(window, qapp, tmp_path):
    """E2: the cost summary of the run as Excel and CSV."""
    from openpyxl import load_workbook
    page = window.pages["run"]
    btn = find(page, "run_cost_summary")
    assert btn.menu() is not None and [a.text() for a in btn.menu().actions()] == ["Excel", "CSV"]
    x = page.save_cost_summary("xlsx", tmp_path / "cost_summary.xlsx")
    c = page.save_cost_summary("csv", tmp_path / "cost_summary.csv")
    assert c.read_text(encoding="utf-8").splitlines()[0] == "Quantity,Value"
    rows = [[v.value for v in r] for r in load_workbook(x)["cost_summary"].iter_rows()]
    assert rows[0] == ["Quantity", "Value"] and ["Calls planned", 0] in rows


def test_practice_run_is_labelled_on_run_and_results(window, qapp, tmp_path):
    """E3: the label is on the Run screen and on the Results source and view."""
    from ui import settings as S
    from ui.data import runs as R
    out = Path(S.get(S.OUTPUT_DIR))
    folder = out / "claude-sonnet-4-6"
    folder.mkdir(parents=True)
    R.write_json(folder / "german_condition1.json",
                 [{"id": i, "predicted_emotion": "DRYRUN", "valid": False, "usage": {}} for i in range(3)])
    S.set(S.PROVIDER, "anthropic")
    S.set(S.ANTHROPIC_MODEL, "claude-sonnet-4-6")
    window.state.settings_changed.emit()
    window.show_page("run")
    window.pages["run"].refresh_all()
    assert window.pages["run"].cells_note.text().endswith("Practice run, no model was called.")
    window.show_page("results")
    page = window.pages["results"]
    labels = [s["label"] for s in page.sources if s["kind"] == "run"]
    assert labels and all(lab.endswith(R.PRACTICE_LABEL) for lab in labels)


# ---------------------------------------------------------------------------
# Prompts: D10, D11, D12
# ---------------------------------------------------------------------------
def test_prompts_screen_marks_boundary_sentences_and_has_the_legend(window, qapp):
    from ui.data import prompts as D
    window.show_page("prompts")
    page = window.pages["prompts"]
    page.select(ctx="german", code="s2xl")
    qapp.processEvents()
    assert find(page, "prompts_exact_note").text() == "Text is shown exactly as sent, including Markdown marks."
    marks = page.findChildren(QLabel, "prompts_boundary_mark")
    shown = [m for m in marks if m.isVisibleTo(page)]
    assert len(shown) == 4 and all(m.text() == "Boundary" for m in shown)               # DE-26, 27, 38, 39
    legend = find(page, "prompts_legend")
    names = [w.text() for w in legend.findChildren(QLabel)]
    for _, name, text in D.LEGEND:
        assert name in names and text in names
    coding = find(page, "prompts_coding_text").text()
    assert "Codex, from the unit list" in coding and "boundary" in coding and "borderline" not in coding


def test_prompts_side_column_stays_in_view(window, qapp):
    window.resize(1360, 760)
    window.show_page("prompts")
    page = window.pages["prompts"]
    page.select(ctx="german", code="s2xl")
    qapp.processEvents()
    bar = page.verticalScrollBar()
    assert bar.maximum() > 400
    bar.setValue(bar.maximum() // 2)
    qapp.processEvents()
    side = page.side_box
    top = side.mapTo(page.viewport(), side.rect().topLeft()).y() + page.side.contentsMargins().top()
    assert 0 <= top <= 40, top


def test_setup_hero_sentence(window, qapp):
    """D8."""
    window.show_page("setup")
    assert window.pages["setup"].band_text.text() == (
        "Emometria gives the same scenarios, 400 per cultural context, to a language model under different cultural "
        "prompts, and measures what changes.")


def test_mismatched_content_is_readable_without_colour(window, qapp):
    """C4: S2-M says "from another country" in words on its card."""
    window.show_page("study2")
    page = window.pages["study2"]
    assert find(page, "study2_cond_s2m_content").text() == "Content: from another country"
    assert find(page, "study2_cond_s2h_name").text() == "Historical bridge"
    assert find(page, "study2_cond_s2h_sub").text() == "the original Study 1 prompt"
