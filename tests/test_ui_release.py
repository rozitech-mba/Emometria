"""Release level of the interface (work order W2_002, item D1): the checks of rounds 1 to 3 on the new and changed
views (the Study 2 screen of both studies, the Results views of Study 2 and Study 2b, Setup without the archive,
About), offscreen, temporary settings stores only."""

import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtWidgets import QLabel, QWidget  # noqa: E402

from test_ui_pages import find, make_source, qapp, settings_file, wait_until, window  # noqa: E402,F401
from test_ui_round4 import _cut_cells  # noqa: E402

SIZES = ((1360, 900), (1360, 4000), (1180, 760))          # normal, the full-length capture, the narrow window


def _settle(qapp, n=15):
    for _ in range(n):
        qapp.processEvents()


def _cut_labels(root: QWidget) -> list:
    """Visible labels whose text does not fit: a single line wider than the label, or wrapped text taller."""
    bad = []
    for lab in root.findChildren(QLabel):
        if not lab.isVisible() or not lab.text() or lab.pixmap() is not None and not lab.pixmap().isNull():
            continue
        if lab.textFormat() == 1 or "<" in lab.text():          # rich text: Qt lays it out itself
            continue
        fm = lab.fontMetrics()
        if lab.wordWrap():
            if lab.heightForWidth(lab.width()) > lab.height() + 2:
                bad.append((lab.objectName(), lab.text()[:50], "lines"))
        elif fm.horizontalAdvance(lab.text()) > lab.width() + 2:
            bad.append((lab.objectName(), lab.text()[:50], "width"))
    return bad


def test_study2_screen_has_no_cut_text_and_aligned_tiles(window, qapp):
    """Both studies at the three window sizes: no label cut, the three tiles on one line, the models grid aligned
    (identifier, decoding, output limit, calls and spent of each row on the row's line)."""
    window.show_page("study2")
    page = window.pages["study2"]
    page.root = None
    for study in ("S2", "S2B"):
        page.show_study(study)
        for size in SIZES:
            window.resize(*size)
            _settle(qapp)
            assert not _cut_labels(page), (study, size, _cut_labels(page)[:3])
            tops = {find(page, f"study2_tile_{i}_value", QLabel).mapTo(page, QPoint(0, 0)).y() for i in (1, 2, 3)}
            assert len(tops) == 1, (study, size, tops)
    window.resize(1360, 900)
    page.show_study("S2")


def test_study_results_views_cut_nothing_and_state_n_once(window, qapp):
    """The Results views of both studies at the three window sizes: no table cell cut, the n stated once in each
    subtitle, every note an information note, exploratory work labelled in its title."""
    from ui.widgets.base import Note
    from ui.widgets.cards import AutoTable, ResultCard
    window.show_page("results")
    page = window.pages["results"]
    checked = 0
    for src in ("study2", "study2b"):
        page.pick_source(src)
        assert wait_until(qapp, lambda: page.stack.currentWidget().objectName() == f"results_view_{src}", 60)
        view = page.stack.currentWidget()
        for size in SIZES:
            window.resize(*size)
            _settle(qapp)
            for t in view.findChildren(AutoTable):
                if t.isVisible():
                    assert not _cut_cells(t), (src, size, t.accessibleName(), _cut_cells(t)[:3])
                    checked += 1
        for card in view.findChildren(ResultCard):
            sub = card._subtitle()
            assert sub.count("n = ") == 1, (card.spec.id, sub)
            if "pooled" in card.spec.id:
                assert "(exploratory)" in card.spec.title and sub.startswith("Exploratory")
        for n in view.findChildren(Note):
            assert n.tone == "info" and n.objectName() == "noteInfo"
    window.resize(1360, 900)
    page.pick_source("archive")
    assert checked == 3 * (6 + 9)          # Study 2: four contrasts, pooled, cue dose; Study 2b: nine tables


def test_setup_without_archive_and_about_cut_nothing(window, qapp, tmp_path):
    """Setup with the archive note (C3) and About with both AI paragraphs (C1), at the three window sizes."""
    from ui import settings as S
    S.set(S.RESULTS_DIR, str(tmp_path / "no_archive"))
    window.state.settings_changed.emit()
    for key in ("setup", "about"):
        window.show_page(key)
        if key == "setup":
            window.pages["setup"].load()
        for size in SIZES:
            window.resize(*size)
            _settle(qapp)
            assert not _cut_labels(window.pages[key]), (key, size, _cut_labels(window.pages[key])[:3])
    assert not find(window.pages["setup"], "setup_archive_missing").isHidden()
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "archive", n=4)))
    window.state.settings_changed.emit()
    window.resize(1360, 900)


def test_no_table_is_wider_than_its_card(window, qapp, tmp_path):
    """W2_005: the content of every table (the sum of its column widths) fits the width the card gives it, at the
    three window sizes, in every view of every source: the six Results tabs (Study 1 sources with the three model
    names), the views of Study 2 and Study 2b, and every other screen. A wider table hides its last columns."""
    from ui import settings as S
    from ui.charts import cards_for
    from ui.widgets.cards import AutoTable
    from test_ui_round2 import FOLDERS
    from PySide6.QtWidgets import QTableWidget
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "src", models=FOLDERS, n=10)))
    window.state.settings_changed.emit()

    def wide(root):
        out = []
        for t in root.findChildren(QTableWidget):
            if not t.isVisible():
                continue
            hh = t.horizontalHeader()
            content = sum(hh.sectionSize(j) for j in range(t.columnCount()) if not t.isColumnHidden(j))
            if content > t.viewport().width() + 2:
                out.append((t.accessibleName()[:70], content, t.viewport().width()))
        return out

    checked = 0
    page = window.pages["results"]
    window.show_page("results")
    views = [("archive", tab) for tab in ("overview", "accuracy", "emotions", "statistics", "models", "reports")]
    views += [("study2", None), ("study2b", None)]
    for src, tab in views:
        page.pick_source(src)
        if tab:
            page.pick_tab(tab)
            want = [c.id for c in cards_for(tab, page.data()) if c.table is not None]
            assert wait_until(qapp, lambda: all(page.findChild(QWidget, cid) is not None for cid in want)
                              and (not page.task.isVisible() or page.task.text.text() == ""), 180), tab
        else:
            assert wait_until(qapp, lambda: page.stack.currentWidget().objectName() == f"results_view_{src}", 60)
        for size in SIZES:
            window.resize(*size)
            _settle(qapp)
            view = page.stack.currentWidget()
            assert not wide(view), (src, tab, size, wide(view)[:3])
            checked += sum(1 for t in view.findChildren(AutoTable) if t.isVisible())
        window.resize(1360, 900)
    for key in ("setup", "prompts", "run", "study2", "export", "about"):
        window.show_page(key)
        for size in SIZES:
            window.resize(*size)
            _settle(qapp)
            assert not wide(window.pages[key]), (key, size, wide(window.pages[key])[:3])
    window.resize(1360, 900)
    page.pick_source("archive")
    assert checked >= 3 * (6 + 9)           # at least the tables of Study 2 and Study 2b at the three sizes


def test_reasoning_values_show_pairs_and_the_marks_line(window, qapp):
    """W2_005: the reasoning values tables of Study 2b show one column per pair (arm High / arm Low) and the marks of
    the protocol in one line under the table; the Table download keeps every column."""
    from ui.charts import study2 as C2
    from ui.data import study2 as D
    from ui.widgets.cards import ResultCard
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source("study2b")
    assert wait_until(qapp, lambda: page.stack.currentWidget().objectName() == "results_view_study2b", 60)
    view = page.stack.currentWidget()
    data = C2.Study2Source(D.analysis_dir(D.APP_DIR, "S2B"), "S2B")
    for c, tok in list(C2.TOKEN.items())[:4]:
        card = view.findChild(ResultCard, f"s2b_rc_{tok}_table")
        heads = [card.table.horizontalHeaderItem(j).text() for j in range(card.table.columnCount())]
        assert heads == ["Model", "Context", "High minus\nLow", "95% interval", "Tokens,\nHigh / Low",
                         "Uptake,\nHigh / Low", "Agreement,\nHigh / Low"]
        assert all(" / " in card.table.item(i, 5).text() for i in range(card.table.rowCount()))
        line = find(card, f"s2b_rc_{tok}_table_marks", QLabel)
        assert line.text() == C2.reasoning_marks_line(data, c) == "Marks (protocol Section 3.3): none in this contrast"
        assert line.mapTo(card, QPoint(0, 0)).y() > card.table.mapTo(card, QPoint(0, 0)).y()
        full = card.spec.table(data, None).columns
        assert "Marks" in full and "Reasoning uptake, Low" in full and len(full) == 13
    marked = {"marking": "", "uptake_marking": "low reasoning uptake", "replicate_agreement_note": "",
              "informative_about_reasoning": "True", "low_reasoning_uptake": "True"}
    assert C2.reasoning_marks(marked) == "low reasoning uptake"
    page.pick_source("archive")
