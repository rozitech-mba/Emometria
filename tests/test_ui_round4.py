"""The six closing points after round 3, offscreen, temporary settings stores only."""

import os
import re
import zipfile

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtCore import QPoint, QRect, Qt  # noqa: E402
from PySide6.QtWidgets import QLabel, QTableWidget, QWidget  # noqa: E402

from test_ui_data import ARCHIVE, needs_archive  # noqa: E402,F401
from test_ui_pages import find, make_source, qapp, settings_file, wait_until, window  # noqa: E402,F401
from test_ui_round2 import FOLDERS, archive_data, fixture_data  # noqa: E402,F401

CONDS = ["C1 No context", "C2 Country label", "C3 Rich prompt", "C4 Rich prompt, cited"]


def _y(w, root):
    return w.mapTo(root, QPoint(0, 0)).y()


@needs_archive
def test_headline_band_on_common_lines(window, qapp):
    """1: the three figures, the three interval lines and the three sentences stand on common lines."""
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source("archive")
    page.pick_tab("overview")
    assert wait_until(qapp, lambda: page.findChild(QWidget, "headline_2") is not None, 120)
    for _ in range(10):
        qapp.processEvents()
    for name in ("headline", "headline_interval", "headline_note"):
        tops = {_y(find(page, f"{name}_{i}", QLabel), page.body) for i in range(3)}
        assert len(tops) == 1, (name, tops)


def _cut_cells(table: QTableWidget):
    """Cells whose text does not fit: a word wider than the column, or more lines than the row holds."""
    fm = table.fontMetrics()
    bad = []
    for j in range(table.columnCount()):
        if table.isColumnHidden(j):
            continue
        width = table.horizontalHeader().sectionSize(j) - 24          # 12 px padding on each side
        for i in range(table.rowCount()):
            item = table.item(i, j)
            if item is None or table.isRowHidden(i) or not item.text():
                continue
            text = item.text()
            if any(fm.horizontalAdvance(word) > width + 1 for word in text.split()):
                bad.append((text, "word"))
                continue
            need = fm.boundingRect(QRect(0, 0, max(width, 1), 100000), Qt.TextWordWrap, text).height()
            if need > table.rowHeight(i) - 2:
                bad.append((text, "lines", width, fm.horizontalAdvance(text), need, table.rowHeight(i)))
    return bad


def test_no_cell_text_is_cut_on_any_screen(window, qapp, tmp_path):
    """2: every table on every screen, every Results tab, with the three Study 1 model names."""
    from ui import settings as S
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "src", models=FOLDERS, n=10)))
    window.state.settings_changed.emit()
    checked = 0
    for key in ("setup", "prompts", "run", "study2", "export", "about"):
        window.show_page(key)
        qapp.processEvents()
        for t in window.pages[key].findChildren(QTableWidget):
            if t.isVisible():
                assert not _cut_cells(t), (key, t.accessibleName(), _cut_cells(t)[:3])
                checked += 1
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source("archive")
    from ui.charts import cards_for
    for tab in ("overview", "accuracy", "emotions", "statistics", "models", "reports"):
        page.pick_tab(tab)
        want = [c.id for c in cards_for(tab, page.data()) if c.draw is None and c.table is not None]
        assert wait_until(qapp, lambda: all(page.findChild(QWidget, cid) is not None for cid in want)
                          and (not page.task.isVisible() or page.task.text.text() == ""), 180), tab
        for _ in range(15):
            qapp.processEvents()
        from ui.widgets.cards import AutoTable
        for size in ((1360, 900), (1360, 4000), (1180, 760)):     # the full-length capture resizes the window
            window.resize(*size)
            for _ in range(15):
                qapp.processEvents()
            for t in page.findChildren(AutoTable):
                if t.isVisible():
                    assert not _cut_cells(t), (tab, size, t.accessibleName(), _cut_cells(t)[:3])
                    checked += 1
        window.resize(1360, 900)
    assert checked >= 12                  # every table card of the six tabs and the other screens


def test_legends_read_in_order_at_every_width(fixture_data):
    """3: C1, C2, C3, C4 in reading order, at any width of the chart."""
    import matplotlib
    from ui import chart_style as CS
    from ui.charts import BY_ID
    for cid in ("ov_accuracy", "acc_grouped", "emo_sentiment"):
        spec = BY_ID[cid]
        for width in (300, 380, 480, 560, 700, 900):
            fig = CS.figure(width, spec.height)
            with matplotlib.rc_context(CS.rc()):
                spec.draw(fig, fixture_data, fixture_data.models[0] if spec.per_model else None)
            fig.canvas.draw() if fig.canvas else None
            from matplotlib.backends.backend_agg import FigureCanvasAgg
            FigureCanvasAgg(fig).draw()
            r = fig.canvas.get_renderer()
            texts = [t for lg in fig.legends + [a.get_legend() for a in fig.axes if a.get_legend()]
                     for t in lg.get_texts()]
            boxes = sorted(((-round(t.get_window_extent(r).y0), round(t.get_window_extent(r).x0), t.get_text())
                            for t in texts))
            assert [b[2] for b in boxes] == CONDS, (cid, width, [b[2] for b in boxes])


def test_notes_are_information_unless_a_failure_or_pause(window, qapp, tmp_path):
    """4: icon and text on one line; primary tint and the info icon for information."""
    from ui import settings as S
    from ui.widgets.base import Note
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "src", n=10)))
    window.state.settings_changed.emit()
    window.show_page("results")
    page = window.pages["results"]
    page.pick_tab("statistics")
    assert wait_until(qapp, lambda: page.findChild(QWidget, "statistics_note") is not None, 120)
    for _ in range(10):
        qapp.processEvents()
    notes = [n for n in window.findChildren(Note)]
    assert notes
    for n in notes:
        assert n.tone == "info" and n.objectName() == "noteInfo", n.text.text()[:40]
    note = page.findChild(QWidget, "statistics_note").findChild(Note)
    icon = [w for w in note.findChildren(QLabel) if w is not note.text][0]
    assert abs(icon.geometry().top() - note.text.geometry().top()) <= 4          # on the line of the text
    assert note.height() <= note.text.height() + 30                               # no empty line above or below
    from ui import tokens as T
    assert f"QFrame#noteInfo {{ background: {T.PRIMARY_SOFT}" in T.stylesheet("I")


def test_word_footer_one_font_and_size(fixture_data, tmp_path):
    """5: the Footer style carries Inter at 8 pt; no run of the footer has another size or font."""
    from ui import reports as RP, tokens as T
    path = RP.to_docx(RP.document("analysis", fixture_data, fixture_data.models[0]), tmp_path / "a.docx",
                      footer=RP.footer_text(fixture_data))
    with zipfile.ZipFile(path) as z:
        footer = "".join(z.read(n).decode() for n in z.namelist() if n.startswith("word/footer"))
        styles = z.read("word/styles.xml").decode()
    assert 'w:pStyle w:val="Footer"' in footer
    block = styles.split('w:styleId="Footer"', 1)[1].split("</w:style>", 1)[0]
    assert '<w:sz w:val="16"/>' in block and f'w:ascii="{T.SANS}"' in block
    assert set(re.findall(r'<w:sz w:val="(\d+)"/>', footer)) <= {"16"}
    assert set(re.findall(r'w:ascii="([^"]+)"', footer)) <= {T.SANS}


def test_per_emotion_subtitle_states_the_n_once(fixture_data):
    """6: one statement of n, with the range computed from the data."""
    from ui.charts import BY_ID
    from ui.charts.export import subtitle_for
    from ui.data import ncheck as N
    sub = subtitle_for(BY_ID["emo_per_emotion"], fixture_data, fixture_data.models[0])
    assert len(re.findall(r"\bn\b", sub)) == 1 and "n per" not in sub
    assert N.stated(sub) == N.expected("emo_per_emotion", fixture_data, fixture_data.models[0])
