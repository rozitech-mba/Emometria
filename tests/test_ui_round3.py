"""UI corrections, round 3 (docs/ui/UI_ROUND3_CORRECTIONS.md), offscreen, temporary settings stores only."""

import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtWidgets import QLabel, QWidget  # noqa: E402

from test_ui_data import ARCHIVE, APP_DIR, make_records, needs_archive  # noqa: E402,F401
from test_ui_pages import find, make_source, qapp, settings_file, wait_until, window  # noqa: E402,F401
from test_ui_round2 import FOLDERS, archive_data, fixture_data  # noqa: E402,F401

SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")
needs_libreoffice = pytest.mark.skipif(SOFFICE is None, reason="LibreOffice (soffice) is not installed here; the "
                                       "conversion check is skipped")


# ---------------------------------------------------------------------------
# A. Rounding and the permutation p
# ---------------------------------------------------------------------------
def test_boundary_cases_round_half_up_on_the_decimal_value():
    """A2: 0.00505, 2.625 and 1,218 of 2,400, as a spreadsheet rounds them."""
    from ui import format as F
    assert F.p(0.00505) == "p = 0.0051"                       # a p-value of a test: four decimals, half up
    assert F.perm_p(0.00505) == "p = 0.00505"                 # a permutation p: exactly as its fraction gives it
    assert F.points(2.625) == "+2.63 points" and F.number(2.625) == "2.63"
    assert F.share(count=1218, total=2400) == "50.8%"
    assert F.points(-0.004) == "0.00 points" and F.money(2.625) == "$2.63"


def test_the_headline_permutation_is_on_record():
    """A2: 19,999 assignments in tools/study1_reference.py; p = (1 + 100) / (19,999 + 1) = 0.00505."""
    from fractions import Fraction
    spec = (APP_DIR / "tools" / "study1_reference.py").read_text(encoding="utf-8")
    n_perm = int(re.search(r"^N_PERM\s*=\s*([\d_]+)", spec, re.M).group(1).replace("_", ""))
    p = json.loads((APP_DIR / "analysis_study2" / "STUDY1_REPRODUCTION.json").read_text())["pooled C3 - C2"]["p"]
    exceed = Fraction(p).limit_denominator(n_perm + 1) * (n_perm + 1) - 1
    assert n_perm == 19999 and exceed == 100 and Fraction(101, 20000) == Fraction(str(p))


def test_every_p_value_shown_twice_agrees(fixture_data):
    """A4: the cross-check has the p-values, read from the workbook as a spreadsheet shows it."""
    from ui.data import crosscheck as X
    rows = X.rows(fixture_data)
    ps = [r for r in rows if r["quantity"].startswith(("p, ", "Bonferroni p"))]
    assert len(ps) >= 3 * (7 * 2 + 7 * 3 * 2)
    assert [r for r in rows if not r["agree"]] == []
    assert X.rows.via == ("LibreOffice" if SOFFICE else "decimal half-up under the number format")


# ---------------------------------------------------------------------------
# B. The n of every chart
# ---------------------------------------------------------------------------
def test_every_chart_states_the_n_of_its_data(fixture_data):
    """B2: the stated n of every chart and table equals the scenarios counted again from the record files."""
    from ui.data import ncheck as N
    rows = N.rows(fixture_data)
    assert len(rows) >= 60
    bad = [(r["card"], r["model"], r["stated"], r["computed"]) for r in rows if not r["agree"]]
    assert not bad, bad[:5]


@needs_archive
def test_the_n_of_the_ten_charts_of_the_list(archive_data):
    """B1, B3: the true n of the ten cases of the list, and 9,600 in the per-model analysis."""
    from ui.charts import BY_ID, models as CM
    from ui.charts.export import subtitle_for
    from ui.data import ncheck as N
    d = archive_data
    m = d.models[0]
    want = {"mod_slope": [2400], "mod_marginal": [2400], "mod_agreement": [9600], "mod_difficulty": [2400],
            "mod_summary": [9600, 2400, 1600], "emo_severity": [2400], "emo_confusion_1": [2400],
            "acc_by_condition": [2400], "acc_trend": [400, 2400], "acc_summary": [400, 2400]}
    for cid, n in want.items():
        spec = BY_ID[cid]
        assert N.stated(subtitle_for(spec, d, m if spec.per_model else None)) == n, cid
    rows = N.rows(d)
    assert all(r["agree"] for r in rows), [r for r in rows if not r["agree"]][:3]
    t = CM.table_per_model(d)
    assert [r[5] for r in t.rows if r[1] == "All contexts" and r[2] == "All conditions"] == [9600, 9600, 9600]


# ---------------------------------------------------------------------------
# C. Statistics note; D. Word reports
# ---------------------------------------------------------------------------
def test_statistics_screen_starts_with_the_1_0_note(window, qapp, tmp_path):
    """C1."""
    from ui import settings as S
    from ui.charts.statistics import NOTE_1_0
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "src", n=10)))
    window.state.settings_changed.emit()
    window.show_page("results")
    page = window.pages["results"]
    page.pick_tab("statistics")
    assert wait_until(qapp, lambda: page.findChild(QWidget, "statistics_note") is not None, 120)
    note = page.findChild(QWidget, "statistics_note")
    assert NOTE_1_0 in " ".join(w.text() for w in note.findChildren(QLabel))
    lay = note.parentWidget().layout()
    assert lay.indexOf(note) == 0                       # the first card follows the note, not the tabs


def test_word_reports_in_the_house_design(fixture_data, tmp_path):
    """D1: Source Serif 4 titles, Inter text, ink header, hairline rules, no built-in table style or banding."""
    from ui import reports as RP, tokens as T
    doc = RP.document("statistical", fixture_data, fixture_data.models[0])
    path = RP.to_docx(doc, tmp_path / "s.docx", footer=RP.footer_text(fixture_data))
    with zipfile.ZipFile(path) as z:
        styles = z.read("word/styles.xml").decode()
        body = z.read("word/document.xml").decode()
    assert f'w:ascii="{T.SANS}"' in styles and f'w:ascii="{T.SERIF}"' in styles
    assert "w:tblStyle" not in body and "LightGrid" not in body
    assert f'w:fill="{T.INK.lstrip("#")}"' in body
    assert f'w:color="{T.HAIRLINE.lstrip("#")}"' in body
    assert "w:noWrap" in body


def _pdf_text(path):
    from PySide6.QtPdf import QPdfDocument
    q = QPdfDocument()
    q.load(str(path))
    return " ".join(" ".join(q.getAllText(i).text() for i in range(q.pageCount())).split())


@needs_libreoffice
def test_word_report_and_workbook_open_in_libreoffice(qapp, fixture_data, tmp_path):
    """D2: LibreOffice converts the Word report and the workbook; the first table of the Word report reads as in
    the PDF of the same report."""
    from ui import reports as RP
    from ui.charts.export import about_sheet, build_all
    from ui.data import tables as TB
    from ui.pdf import html_to_pdf
    doc = RP.document("statistical", fixture_data, fixture_data.models[0])
    RP.to_docx(doc, tmp_path / "s.docx")
    html_to_pdf(RP.to_html(doc), tmp_path / "s.pdf", title="s")
    out = tmp_path / "lo"
    prof = tmp_path / "profile"
    r = subprocess.run([SOFFICE, f"-env:UserInstallation=file://{prof}", "--headless", "--convert-to", "pdf",
                        "--outdir", str(out), str(tmp_path / "s.docx")], capture_output=True, timeout=300)
    assert r.returncode == 0 and (out / "s.pdf").is_file(), r.stderr
    first = [v for k, v in doc if k == "table"][0]
    cells = first.headers() + [c for row in first.display_rows() for c in row]
    # line breaks inside a long cell are not text; LibreOffice's PDF writes the hyphen of a substituted font
    # (Inter is not installed system-wide) as U+FFFE in its text layer
    squash = lambda x: re.sub(r"[\s\u00ad\ufffe-]", "", x)
    word_text, our_text = squash(_pdf_text(out / "s.pdf")), squash(_pdf_text(tmp_path / "s.pdf"))
    for c in cells:
        assert squash(c) in our_text, ("Qt PDF", c)
        assert squash(c) in word_text, ("LibreOffice PDF of the Word report", c, word_text[:400])
    res = build_all(fixture_data, tmp_path / "wb", formats=(), write_workbook=False)
    TB.write_xlsx(res["tables"][:3], tmp_path / "w.xlsx", about=about_sheet(fixture_data), index=True)
    r = subprocess.run([SOFFICE, f"-env:UserInstallation=file://{prof}", "--headless", "--convert-to", "pdf",
                        "--outdir", str(out), str(tmp_path / "w.xlsx")], capture_output=True, timeout=300)
    assert r.returncode == 0 and (out / "w.pdf").is_file(), r.stderr


# ---------------------------------------------------------------------------
# E. Small faults
# ---------------------------------------------------------------------------
def test_no_tick_label_is_a_rounded_label_of_another_value(fixture_data, tmp_path):
    """E1: every numeric tick label is its tick value, not a rounding of it; the slope note appears once."""
    from test_ui_round2 import _render
    from ui import chart_style as CS
    bad = []
    for spec, m, info in _render(fixture_data, tmp_path):
        for ax in info["axes"]:
            if not ax.axison or not ax.get_visible():
                continue
            for axis, getter in ((ax.xaxis, 0), (ax.yaxis, 1)):
                for tk in axis._update_ticks():
                    text = tk.label1.get_text()
                    m_ = re.fullmatch(r"[+\-−]?([\d,]+(?:\.\d+)?)%?", text.strip())
                    if not m_ or not tk.label1.get_visible():
                        continue
                    shown = float(text.replace(",", "").replace("%", "").replace("−", "-").replace("+", ""))
                    places = len(m_.group(1).split(".")[1]) if "." in m_.group(1) else 0
                    if abs(round(tk.get_loc(), places) - tk.get_loc()) > 1e-9 or abs(shown - tk.get_loc()) > 1e-6:
                        bad.append((spec.id, text, tk.get_loc()))
        if spec.id == "mod_slope":
            assert info["texts"].count("The axis does not start at zero.") + \
                info["subtitle"].count("does not start at zero") == 1
    assert not bad, sorted(set(bad))[:10]
    del CS


def test_no_cell_is_cut_and_tables_are_as_wide_as_their_content(window, qapp, tmp_path):
    """E2, E8: no ellipsis; a clear gap between columns; a table only as wide as its content needs."""
    from PySide6.QtCore import Qt
    from ui import settings as S
    from ui.widgets.cards import AutoTable
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "src", models=FOLDERS, n=10)))
    window.state.settings_changed.emit()
    window.show_page("results")
    page = window.pages["results"]
    for tab in ("statistics", "models"):
        page.pick_tab(tab)
        assert wait_until(qapp, lambda: not page.task.isVisible() or page.task.text.text() == "", 180)
        for _ in range(10):
            qapp.processEvents()
        tables = [t for t in page.findChildren(AutoTable) if t.isVisible()]
        assert tables, tab
        for t in tables:
            assert t.textElideMode() == Qt.ElideNone
            assert t.content_width() <= t.viewport().width() + 2, (tab, t.accessibleName())
            card_w = t.parentWidget().width()
            if t.natural + 60 < card_w:
                assert t.width() <= t.natural + 4, (tab, t.accessibleName(), t.width(), t.natural)
            fm = t.fontMetrics()
            from PySide6.QtWidgets import QHeaderView
            for j in range(t.columnCount()):
                if t.horizontalHeader().sectionResizeMode(j) == QHeaderView.Stretch:
                    continue                                  # the one column that wraps in a narrow card
                widest = max([fm.horizontalAdvance(t.item(i, j).text()) for i in range(t.rowCount())
                              if t.item(i, j)] + [0])
                assert t.horizontalHeader().sectionSize(j) >= widest + 16, (tab, t.accessibleName(), j)
    norm = [t for t in page.findChildren(AutoTable) if "Normality" in t.accessibleName()]
    if norm:
        assert norm[0].item(0, 0).text() == "Shapiro-Wilk W"


def test_study2_texts_and_content_row(window, qapp):
    """E3."""
    window.show_page("study2")
    page = window.pages["study2"]
    qapp.processEvents()
    # E3 named the column "planned calls" before the run; a closed study shows the calls done of the planned ones
    # (W2_002 B2), and the screen of a study without a run record keeps "planned calls" (the page derives it).
    assert find(page, "study2_col_calls", QLabel).text() == "calls, done of planned"
    lab = find(page, "study2_cond_s2m_content", QLabel)
    assert lab.heightForWidth(lab.width()) <= lab.parentWidget().height()          # the third line is not clipped


def test_study2_badge_does_not_depend_on_navigation(window, qapp):
    """E4: the badge is read from the Study 2 files, the same on every screen and in any order of visits."""
    from ui.data import APP_DIR, study2 as D
    want = D.status(APP_DIR)["rail"]
    seen = []
    for order in (("setup", "prompts", "study2", "run"), ("study2", "about", "setup")):
        for key in order:
            window.show_page(key)
            window.refresh_progress()
            qapp.processEvents()
            seen.append(dict(window.state.study2_state))
    assert all(s == want for s in seen), seen


def test_after_a_pause_the_newest_line_is_the_pause(window, qapp):
    """E5: a progress line that arrives after the pause updates its own line below the PAUSED line."""
    run = window.state.run
    run.state = "paused"
    run.events[:] = [{"time": "12:00:02", "word": "PAUSED", "text": "Paused.", "key": ""},
                     {"time": "12:00:01", "word": "RUNNING", "text": "Germany, C1: 75 of 400.", "key": "x"}]
    run._add_event("RUNNING", "Germany, C1: 76 of 400.", "x")
    assert [e["word"] for e in run.events[:2]] == ["PAUSED", "RUNNING"]
    assert run.events[1]["text"] == "Germany, C1: 76 of 400."
    run.state = "idle"


def test_units_named_once_and_counts_whole(fixture_data):
    """E6, E7."""
    from ui.charts import statistics as ST
    from test_ui_round2 import _all_tables
    for spec, m, t in _all_tables(fixture_data):
        heads = t.headers()
        for j, h in enumerate(heads):
            if h.endswith("(points)") or h.endswith("(%)"):
                for r in t.display_rows():
                    assert "points" not in r[j] and not r[j].endswith("%"), (t.name, h, r[j])
    tr = ST.table_trend(fixture_data, fixture_data.models[0])
    for r in tr.display_rows():
        assert not r[1].endswith(".00") and "." not in r[1], r[1]


def test_workbook_values_index_charts_and_frozen_header(fixture_data, tmp_path):
    """E9: no float noise; every table drawn by a chart names it; the Index header row is frozen."""
    from openpyxl import load_workbook
    from ui.charts.export import about_sheet, build_all
    from ui.data import tables as TB
    res = build_all(fixture_data, tmp_path, formats=(), write_workbook=False)
    TB.write_xlsx(res["tables"], tmp_path / "r.xlsx", about=about_sheet(fixture_data), index=True)
    wb = load_workbook(tmp_path / "r.xlsx")
    assert wb["Index"].freeze_panes == "A2"
    charts = {r[0].value: r[2].value for r in wb["Index"].iter_rows(min_row=2)}
    assert charts["accuracy_by_model_and_condition"] == "ov_accuracy.png"
    for name in ("planned_contrasts_opus46", "accuracies_opus46", "per_model_analysis", "condition_interaction"):
        assert charts[name], name
    for ws in wb.worksheets[2:]:
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value, float):
                    assert not re.search(r"(0000000|9999999)\d$", repr(c.value)), (ws.title, c.coordinate, c.value)
