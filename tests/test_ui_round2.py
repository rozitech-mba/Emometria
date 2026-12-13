"""UI corrections, round 2 (docs/ui/UI_ROUND2_CORRECTIONS.md), offscreen, temporary settings stores only."""

import os
import re
import zipfile
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtWidgets import QLabel, QWidget  # noqa: E402

from test_ui_data import ARCHIVE, APP_DIR, make_records, needs_archive  # noqa: E402,F401
from test_ui_pages import find, make_source, qapp, settings_file, wait_until, window  # noqa: E402,F401

FOLDERS = ("google--gemini-3-flash-preview", "anthropic--claude-opus-4.6", "openai--gpt-4o")   # shuffled on purpose
CONTEXT_ORDER = ["USA", "Germany", "UAE", "Ethiopia", "India", "Mexico"]
# Identifiers that contain digits and are names, not numbers.
NAMES = re.compile(r"\bC[1-4]\b|S2-[A-Z]+|Opus 4\.6|claude-opus-4\.6|GPT-4o|gpt-4o|Gemini 3 Flash|gemini-3-flash-preview"
                   r"|Emometria \d+\.\d+\.\d+(-rc\d+)?|1\.1\.0-rc\d+|df = 3|study1_reference|Study [12]b?|Section \d+"
                   r"|seed 42|_opus46|_gpt4o|_gem3flash|opus46|gpt4o|gem3flash|STUDY1|\b2026-\d\d-\d\d\b|three"
                   r"|\b19,999\b|\b10,000\b|version 1\.1|Macro-F1|F1\b|0\.05 level")


@pytest.fixture(scope="module")
def fixture_data(tmp_path_factory):
    from ui.data.results import ResultsData
    root = make_source(tmp_path_factory.mktemp("src") / "archive", models=FOLDERS, n=40)
    src = {"kind": "run", "key": "fixture", "label": "Fixture", "root": root, "models": list(FOLDERS),
           "available": True}
    return ResultsData(src, tmp_path_factory.mktemp("cache"))


@pytest.fixture(scope="module")
def archive_data(tmp_path_factory):
    if ARCHIVE is None:
        pytest.skip("the Study 1 archive is not available here")
    from ui.data.results import ResultsData, sources
    src = [s for s in sources(ARCHIVE, tmp_path_factory.mktemp("none")) if s["kind"] == "archive"][0]
    return ResultsData(src, tmp_path_factory.mktemp("cache"))


def _render(d, tmp_path, only=None):
    """Draw every chart of a source as the export draws it; return [(spec, model, info)]."""
    from ui import chart_style as CS, format as F
    from ui.charts import TABS, cards_for
    from ui.charts.export import source_line, subtitle_for
    out = []
    for tab, _ in TABS:
        for spec in cards_for(tab, d):
            if spec.draw is None or (only and spec.id not in only):
                continue
            for m in (d.models if spec.per_model else [None]):
                info = {}
                F.SEEN.clear()

                def inspect(fig, info=info):
                    info["problems"] = CS.text_collisions(fig)
                    main = fig.subfigs[1]
                    from matplotlib.text import Text
                    info["texts"] = [t.get_text() for t in CS.drawn_texts(main)]
                    info["seen"] = set(F.SEEN)
                    info["colours"] = _colours(main)
                    info["all_texts"] = [t.get_text() for t in fig.findobj(Text) if t.get_text()]
                    info["fonts"] = [(c.get_text().get_text(), c.get_text().get_fontfamily()) for a in main.axes
                                     for tb in a.tables for c in tb.get_celld().values()]
                    info["axes"] = [a for a in main.axes]
                CS.export(lambda fig, s=spec, mm=m: s.draw(fig, d, mm), tmp_path / f"{spec.id}_{m}.png", "png",
                          spec.title, subtitle_for(spec, d, m), source_line(spec, d, m),
                          height_px=max(260, spec.height), png_dpi=40, inspect=inspect)
                info["subtitle"] = subtitle_for(spec, d, m)
                info["source"] = source_line(spec, d, m)
                out.append((spec, m, info))
    return out


def _colours(fig):
    from matplotlib.colors import to_hex
    from matplotlib.lines import Line2D
    from matplotlib.patches import FancyBboxPatch, Rectangle
    found = set()
    for ax in fig.axes:
        for p in ax.patches:
            if isinstance(p, (Rectangle, FancyBboxPatch)) and p.get_visible() and p is not ax.patch:
                found.add(to_hex(p.get_facecolor()).upper())
        for ln in ax.get_lines():
            if ln in ax.get_xgridlines() + ax.get_ygridlines() or not ln.get_visible():
                continue
            found.add(to_hex(ln.get_color()).upper())
    return found


def _unformatted(text: str, seen: set) -> str:
    """What is left of a text after every string made by ui.format and every name with digits is removed."""
    rest = NAMES.sub(" ", text)
    for s_ in sorted(seen, key=len, reverse=True):
        if s_ and any(ch.isdigit() for ch in s_):
            rest = rest.replace(s_, " ")
    return rest if re.search(r"\d", rest) else ""


# ---------------------------------------------------------------------------
# A. One formatting module
# ---------------------------------------------------------------------------
def test_house_number_forms():
    from ui import format as F
    assert F.share(count=1218, total=2400) == "50.8%"                 # A2: half up from the exact counts
    assert F.share(0.5075) == "50.8%" and F.share(count=1217, total=2400) == "50.7%"
    assert F.points(2.1) == "+2.10 points" and F.points_from(-0.1075) == "-10.75 points"     # A4
    assert F.points(-0.0001) == "0.00 points" and F.number(-0.001) == "0.00"                # A8: zero has no sign
    assert F.p(0) == "p < 0.0001" and F.p(0.00005) == "p < 0.0001" and F.p(1.44e-04) == "p = 0.0001"   # A5
    assert F.p(0.00505) == "p = 0.0051" and F.perm_p(0.00505) == "p = 0.00505"   # round 3, A2
    assert "e" not in F.p_value(2.76e-04)
    assert F.stat("Cochran's Q", 41.3) == "Cochran's Q = 41.30" and F.count_of(1212, 2400) == "1,212 of 2,400"
    assert F.money(5.1, 42) == "$5.10 of $42.00"


def test_every_number_on_every_chart_passes_through_the_module(fixture_data, tmp_path):
    """A1, A3, A8: every text with a digit in the plot area is made by ui.format (or is a name with digits)."""
    bad = []
    for spec, m, info in _render(fixture_data, tmp_path):
        for t in info["texts"]:
            rest = _unformatted(t, info["seen"])
            if rest:
                bad.append((spec.id, m, t))
            assert not re.search(r"(?<![\w.])-0(\.0+)?(?![\d.])", t), (spec.id, t)     # A8
            assert not re.search(r"\d[eE][-+]\d", t), (spec.id, t)                      # A5
    assert not bad, sorted(set((b[0], b[2]) for b in bad))[:40]


def _all_tables(d):
    from ui import format as F
    from ui.charts import TABS, cards_for
    from ui.charts.export import table_of
    F.SEEN.clear()
    out = []
    for tab, _ in TABS:
        for spec in cards_for(tab, d):
            for m in (d.models if spec.per_model else [None]):
                if spec.table is not None:
                    out.append((spec, m, table_of(spec, d, m)))
                disp = spec.extra.get("display")
                if disp:
                    out.append((spec, m, disp(d, m)))
    return out


def test_every_table_cell_passes_through_the_module(fixture_data):
    """A1, A3: every numeric cell has a kind of ui.format; every displayed number came from it."""
    from ui import format as F
    for spec, m, t in _all_tables(fixture_data):
        rows = t.display_rows()
        for c in t.columns:
            vals = [r[t.columns.index(c)] for r in t.rows]
            if any(isinstance(v, float) for v in vals):
                assert t.kind(c) != "text", (spec.id, t.name, c)          # no raw proportion reaches the screen
        for r in rows:
            for c, cell in zip(t.columns, r):
                assert not _unformatted(cell, F.SEEN), (spec.id, t.name, cell)
                if t.kind(c) in ("text", None) and t.name != "normality":   # A3 (W and p are named per row)
                    assert not re.fullmatch(r"0\.\d{2,}", cell), (spec.id, t.name, c, cell)


@needs_archive
def test_the_same_share_is_the_same_everywhere(archive_data):
    """A2: 1,218 of 2,400 (Claude Opus 4.6, C4, all contexts) is 50.8% on Overview and on Accuracy."""
    from ui.charts import accuracy as A, overview as O
    d = archive_data
    m = "anthropic--claude-opus-4.6"
    row = [r for r in d.accuracy_table()["rows"] if r["name"] == "Claude Opus 4.6"][0]
    assert row["cells"][4] == (1218, 2400)
    assert O.numbers_display(d).rows[0][4] == "50.8"            # "(%)" in the header (round 3, E6)
    trend = A.table_trend(d, m)
    assert trend.display_rows()[3][1] == "50.8" and trend.headers()[1].endswith("(%)")   # round 3, E6
    summ = A.summary_display(d, m)
    assert summ.display_rows()[-1][4] == "50.8"


@needs_archive
def test_headline_p_is_printed_as_the_reproduction_record_prints_it(archive_data):
    """A6: four decimals, the same string as analysis_study2/STUDY1_REPRODUCTION.md."""
    from ui.data import study1
    texts = study1.headline_texts(archive_data.headlines()["values"])
    rec = (APP_DIR / "analysis_study2" / "STUDY1_REPRODUCTION.md").read_text(encoding="utf-8")
    m = re.search(r"\| pooled C3 - C2, cluster-swap p \| [\d.]+ \| ([\d.]+) \|", rec)
    assert m.group(1) == "0.00505"                      # the record prints the permutation p as its fraction (87c8399)
    assert texts[0]["p_text"] == "p = 0.00505"            # round 3, A2: the permutation p as its fraction gives it


def test_statistic_names_and_significance_levels(fixture_data, tmp_path):
    """A7, A9."""
    from ui.charts import statistics as ST
    m = fixture_data.models[0]
    n = ST.table_normality(fixture_data, m)
    assert n.columns[1:] == ["Shapiro-Wilk W", "p", "Normally distributed (0.05 level)"]
    for spec, mm, info in _render(fixture_data, tmp_path, only={"stat_trend", "stat_omnibus"}):
        assert "0.05 level" in info["subtitle"]
    for spec, mm, t in _all_tables(fixture_data):
        text = " ".join([t.title] + list(t.columns) + [str(c) for r in t.rows for c in r])
        if "ignificant" in text:
            assert "0.05 level" in text, (spec.id, t.name)


# ---------------------------------------------------------------------------
# B. Names and order
# ---------------------------------------------------------------------------
FORBIDDEN = ("Rich prompt (uncited)", "Rich prompt (cited)", "Rich + cited", "To country", "To rich", "To cited",
             "->", "Best culture", "Worst culture", "Best accuracy", "Best gain", "Enrichment gain",
             "made it worse", "largest gain")


def test_contexts_and_models_in_the_fixed_order(fixture_data):
    """B1, B2: every table with a context or model column lists them in the order of the house standard."""
    assert fixture_data.models == ["anthropic--claude-opus-4.6", "openai--gpt-4o", "google--gemini-3-flash-preview"]
    names = ["Claude Opus 4.6", "GPT-4o", "Gemini 3 Flash"]
    for spec, m, t in _all_tables(fixture_data):
        for col in ("Context", "Scope"):
            if col in t.columns:
                seq = [r[t.columns.index(col)] for r in t.rows if r[t.columns.index(col)] in CONTEXT_ORDER]
                firsts = list(dict.fromkeys(seq))
                assert firsts == [c for c in CONTEXT_ORDER if c in firsts], (spec.id, t.name, firsts)
        if "Model" in t.columns:
            seq = list(dict.fromkeys(r[t.columns.index("Model")] for r in t.rows if r[t.columns.index("Model")] in
                                     names))
            if t.name not in ("rankings", "condition_interaction"):              # ranked by value on purpose
                assert seq == [n for n in names if n in seq], (spec.id, t.name, seq)


def test_names_conditions_and_context_wording(fixture_data, tmp_path):
    """B3 to B7: identifiers in the source line, one name per condition, "context", no superlatives."""
    for spec, m, info in _render(fixture_data, tmp_path):
        text = " ".join(info["all_texts"])
        for word in FORBIDDEN:
            assert word not in text, (spec.id, word)
        assert "ulture" not in info["subtitle"] + spec.title, spec.id
        src = info["source"]
        assert "table " in src and "Emometria" in src, src
        for folder in ([m] if m else fixture_data.models):
            assert folder.replace("--", "/", 1) in src, (spec.id, src)        # B3: the identifier as sent
        if spec.id == "emo_per_emotion":                                   # n per emotion in each panel title
            assert all("n = " in t for t in info["texts"] if t.endswith("per bar")), spec.id
        else:
            assert "n = " in info["subtitle"] or spec.id in ("ov_contrasts",), (spec.id, info["subtitle"])   # C3
    for spec, m, t in _all_tables(fixture_data):
        blob = " ".join([t.title] + [str(c) for c in t.columns] + [str(v) for r in t.rows for v in r])
        for word in FORBIDDEN:
            assert word not in blob, (spec.id, t.name, word)
        assert "ulture" not in t.title + " ".join(map(str, t.columns)), (spec.id, t.name)


# ---------------------------------------------------------------------------
# C. One chart grammar
# ---------------------------------------------------------------------------
def test_colours_mean_conditions_models_or_a_loss(fixture_data, tmp_path):
    """C1: the ordered blues, the three model colours, orange for a loss, ink and neutral; nothing else."""
    from ui import tokens as T
    allowed = {c.upper() for c in (*T.RAMP, *T.MODEL_SERIES, *T.MODEL_OUTLINE, T.PRIMARY, T.ACCENT, T.INK,
                                   T.TRACK, T.WHITE, T.MUTED, T.OFF_LINE, T.NEUTRAL_BAR, T.LINE, T.HAIRLINE,
                                   T.CHART_GRID, T.CHART_AXIS)}
    for spec, m, info in _render(fixture_data, tmp_path):
        assert info["colours"] <= allowed, (spec.id, info["colours"] - allowed)


def test_no_label_touches_a_label_a_bar_a_line_or_the_frame(fixture_data, tmp_path):
    """C6, on every chart."""
    bad = [(s.id, m, i["problems"][:3]) for s, m, i in _render(fixture_data, tmp_path) if i["problems"]]
    assert not bad, bad


@needs_archive
def test_no_collision_on_the_study1_archive(archive_data, tmp_path):
    bad = [(s.id, m, i["problems"][:3]) for s, m, i in _render(archive_data, tmp_path) if i["problems"]]
    assert not bad, bad
    assert not _screen_collisions(archive_data)


def _screen_collisions(d):
    """C6 at the width of the card on the screen (a half-width card is narrower than the export)."""
    import matplotlib
    from ui import chart_style as CS
    from ui.charts import TABS, cards_for
    bad = []
    for tab, _ in TABS:
        for spec in cards_for(tab, d):
            if spec.draw is None:
                continue
            for m in (d.models if spec.per_model else [None]):
                fig = CS.figure(700 if spec.span == 2 else 480, spec.height)
                with matplotlib.rc_context(CS.rc()):
                    spec.draw(fig, d, m)
                CS.apply_fonts(fig)
                p = CS.text_collisions(fig)
                if p:
                    bad.append((spec.id, m, p[:3]))
    return bad


def test_no_collision_at_the_screen_width(fixture_data):
    assert not _screen_collisions(fixture_data)


def test_shared_scales_slope_note_confusion_shares_and_table_fonts(fixture_data, tmp_path):
    """C4, C7, C8, C9."""
    res = {(s.id, m): i for s, m, i in _render(fixture_data, tmp_path, only={
        "stat_forest", "stat_contrast_detail", "mod_slope", "emo_confusion_1", "acc_summary", "mod_summary"})}
    m0 = fixture_data.models[0]
    for cid in ("stat_forest", "stat_contrast_detail"):
        axes = [a for a in res[(cid, m0)]["axes"] if a.axison]
        lims = {tuple(round(v, 6) for v in a.get_xlim()) for a in axes}
        assert len(lims) == 1, (cid, lims)
    assert "The axis does not start at zero." in res[("mod_slope", None)]["texts"]
    conf = [t for t in res[("emo_confusion_1", m0)]["texts"] if "%" in t]
    assert conf and all(re.fullmatch(r"\d{1,3}\.\d%\n\(\d[\d,]*\)", t) for t in conf), conf[:3]
    from ui import chart_style as CS
    sans = CS.register_fonts()["sans"]
    for cid, m in (("acc_summary", m0), ("mod_summary", None)):
        cells = [f for t, f in res[(cid, m)]["fonts"] if t.strip()]
        assert cells and all(f[0] == sans for f in cells), (cid, cells[:3])


def test_forest_rows_carry_their_estimate_and_no_promised_stars(fixture_data, tmp_path):
    """C5."""
    (spec, m, info), = _render(fixture_data, tmp_path, only={"stat_forest"})[:1]
    assert "star" not in info["subtitle"]
    rows = [t for t in info["texts"] if t.endswith("]") and "points [" in t]
    assert len(rows) == 3 * 7


# ---------------------------------------------------------------------------
# D. Tables on screen, E. reports, F. workbook
# ---------------------------------------------------------------------------
def test_completeness_one_line_per_cell(tmp_path):
    """D4."""
    from ui.charts.accuracy import completeness_rows
    recs = make_records(400, invalid=(1, 2, 3))
    for r in recs[1:4]:
        r["predicted_emotion"] = "unknown"
    rows, notes = completeness_rows({"english": {1: recs, 2: make_records(400), 3: make_records(400),
                                                 4: make_records(400)}}, 400)
    assert notes == ["USA, C1: 3 of 400 replies outside the six labels"]


def test_reports_fit_the_page_and_carry_author_footer_and_note(qapp, fixture_data, tmp_path):
    """E1, E2, D5."""
    from PySide6.QtPdf import QPdfDocument
    from ui import reports as RP
    from ui.charts.statistics import NOTE_1_0
    from ui.data import identity as I
    from ui.data.about import citation
    from ui.pdf import html_to_pdf
    m = fixture_data.models[1]
    for kind in ("analysis", "statistical", "comparison"):
        doc = RP.document(kind, fixture_data, m)
        assert all(len(v.columns) <= RP.MAX_COLS for k, v in doc if k == "table"), kind
        assert ("small", f"Cite as: {citation()}") in doc and any(I.ORCID in v for k, v in doc if k == "small")
        path = html_to_pdf(RP.to_html(doc), tmp_path / f"{kind}.pdf", title=kind, footer=RP.footer_text(fixture_data))
        q = QPdfDocument()
        q.load(str(path))
        assert q.metaData(QPdfDocument.MetaDataField.Author) == "Rozi Qzamil"
        last = " ".join(q.getAllText(q.pageCount() - 1).text().split())
        assert f"page {q.pageCount()} of {q.pageCount()}" in last and "Emometria" in last
        RP.to_docx(doc, tmp_path / f"{kind}.docx", footer=RP.footer_text(fixture_data))
        with zipfile.ZipFile(tmp_path / f"{kind}.docx") as z:
            xml = "".join(z.read(n).decode() for n in z.namelist() if n.startswith("word/footer"))
            core = z.read("docProps/core.xml").decode()
        assert "NUMPAGES" in xml and "PAGE" in xml and "Rozi Qzamil" in core
        if kind == "statistical":
            assert ("p", NOTE_1_0) in doc


def test_workbook_index_about_names_units_and_exact_values(fixture_data, tmp_path):
    """F1 to F4."""
    from openpyxl import load_workbook
    from ui.charts.export import build_all
    from ui.data import identity as I
    res = build_all(fixture_data, tmp_path, formats=(), write_workbook=False)
    from ui.charts.export import about_sheet
    from ui.data import tables as TB
    TB.write_xlsx(res["tables"], tmp_path / "r.xlsx", about=about_sheet(fixture_data), index=True, strict_names=True)
    wb = load_workbook(tmp_path / "r.xlsx")
    assert wb.sheetnames[:2] == ["Index", "About"]
    idx = [[c.value for c in r] for r in wb["Index"].iter_rows()]
    assert idx[0] == ["Sheet", "Title", "Chart file", "n", "Unit", "Model identifier"]
    assert [r[0] for r in idx[1:]] == [t.name for t in res["tables"]] == wb.sheetnames[2:]
    about = {r[0].value: r[1].value for r in wb["About"].iter_rows(min_row=2)}
    assert I.ORCID in about["ORCID iD"] and "Qzamil" in about["Citation"] and "CuLEmo" in about[
        "Licence of the scenario texts"]
    assert "anthropic/claude-opus-4.6" in about["Models"]
    for t in res["tables"]:
        ws = wb[t.name]
        heads = [c.value for c in ws[1]]
        for j, c in enumerate(t.columns):
            if t.kind(c) in ("share", "share_pct"):
                assert heads[j].endswith("(%)"), (t.name, heads[j])
            if t.kind(c) in ("points", "points_prop"):
                assert heads[j].endswith("(points)"), (t.name, heads[j])
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, str):
                    assert not re.search(r"\(\d+%\)|\(complete\)|^\d[\d.,]*$", cell.value), (t.name, cell.value)
                elif isinstance(cell.value, float):
                    assert cell.number_format != "General", (t.name, cell.coordinate)


@needs_archive
def test_workbook_of_the_archive_has_no_cut_sheet_name(archive_data, tmp_path):
    from ui.charts.export import build_all
    from ui.data import tables as TB
    res = build_all(archive_data, tmp_path, formats=(), write_workbook=False)
    TB.write_xlsx(res["tables"], tmp_path / "r.xlsx", index=True, strict_names=True)   # raises if one is cut
    assert all(len(t.name) <= 31 for t in res["tables"])


# ---------------------------------------------------------------------------
# G. The Germany account
# ---------------------------------------------------------------------------
@needs_archive
def test_germany_account_adds_up_everywhere(archive_data):
    from ui.charts.overview import table_germany
    from ui.data import study1
    g = archive_data.germany()
    assert (g["new_correct"], g["new_wrong"], g["lost_other"], g["net"]) == (260, 38, 21, 233)   # unchanged values
    acc = study1.germany_accounts(g)
    assert [v for _, v in acc["correct"]] == [260, 4, -21, -10] and sum(v for _, v in acc["correct"]) == 233
    assert sum(v for _, v in acc["neutral"]) == g["neutral_c3"] == 834
    rows = {r[0]: r[1] for r in table_germany(archive_data).rows}
    assert rows["Correct-answer account: Wrong in C2, correct in C3 with another answer"] == 4
    assert rows["Correct-answer account: Correct in C2 on neutral, wrong in C3"] == -10


# ---------------------------------------------------------------------------
# H. Screens
# ---------------------------------------------------------------------------
def test_path_field_shortens_in_the_middle(qapp):
    """H1."""
    from ui.widgets.base import PathEdit
    e = PathEdit()
    e.resize(160, 40)
    long = "~/Documents/a/very/long/folder/name/that/does/not/fit/runs"
    e.setText(long)
    shown = e.displayText()
    assert "…" in shown and shown.startswith("~/") and shown.endswith("runs")
    assert e.text() == long and e.toolTip() == long


def _first_ink_column(img, threshold=110, light_text=False):
    """The first column with a text pixel: dark text on a light field, or light text on an ink field."""
    for x in range(2, img.width()):              # the frame line itself is not text
        for y in range(img.height() // 4, 3 * img.height() // 4):
            c = img.pixelColor(x, y)
            lum = (c.red() + c.green() + c.blue()) / 3
            if (lum > 215) if light_text else (lum < threshold):
                return x
    return None


def test_every_input_has_left_padding(window, qapp):
    """H2: the text of every line edit, spin box and drop-down starts at least 8 px inside its frame."""
    from PySide6.QtWidgets import QAbstractSpinBox, QComboBox, QLineEdit
    checked = 0
    for key in ("setup", "run", "prompts", "export"):
        window.show_page(key)
        page = window.pages[key]
        if key == "setup":
            page.adv_toggle.setChecked(True)
        qapp.processEvents()
        for w in page.findChildren(QWidget):
            if not w.isVisibleTo(page) or w.width() < 40:
                continue
            if isinstance(w, QLineEdit) and isinstance(w.parent(), (QAbstractSpinBox, QComboBox)):
                continue
            if isinstance(w, (QLineEdit, QAbstractSpinBox, QComboBox)):
                txt = w.currentText() if isinstance(w, QComboBox) else w.text()
                if not txt or (isinstance(w, QLineEdit) and w.echoMode() != QLineEdit.Normal):
                    continue
                img = w.grab().toImage()
                x = _first_ink_column(img, light_text=bool(w.property("onInk")))
                assert x is None or x >= 8, (key, w.objectName(), type(w).__name__, txt, x)
                checked += 1
    assert checked >= 8


def test_locked_ticked_box_shows_its_tick():
    """H3."""
    from ui import tokens as T
    qss = T.stylesheet("ICONS")
    assert "QCheckBox::indicator:checked:disabled" in qss
    block = qss.split("QCheckBox::indicator:checked:disabled", 1)[1].split("}", 1)[0]
    assert "check-white.svg" in block and T.MUTED in block


def test_run_legend_names_every_cell_state_and_only_the_newest_line_is_highlighted(window, qapp):
    """H4."""
    page = window.pages["run"]
    legend = find(page, "run_cells_legend")
    words = [w.text() for w in legend.findChildren(QLabel) if w.text()]
    assert words == ["Done", "Running", "Incomplete", "Queued", "Failed"]
    run = window.state.run
    run.events[:] = [{"time": "12:00:02", "word": "PAUSED", "text": "Paused.", "key": ""},
                     {"time": "12:00:01", "word": "RUNNING", "text": "Germany, C1: 76 of 400.", "key": "x"}]
    page._shown_events = None
    page._render_activity()
    rows = [f for f in page.findChildren(QWidget, "act")]
    assert [f.property("newest") for f in rows] == [True, False]


def test_every_screen_ends_with_its_content(window, qapp):
    """H5: no empty page below the content (the live window does not scroll into it)."""
    for key in ("setup", "prompts", "run", "results", "study2", "export", "about"):
        window.show_page(key)
        page = window.pages[key]
        if key == "prompts":
            page.select(ctx="german", code="s2xl")
        for _ in range(10):
            qapp.processEvents()
        kids = [c for c in page.body.children() if isinstance(c, QWidget) and c.isVisible()]
        bottom = max(c.geometry().bottom() for c in kids)
        if page.body.height() > page.viewport().height():                     # a page that scrolls
            assert page.body.height() - bottom <= 40, (key, page.body.height(), bottom)


def test_study2_identifiers_do_not_break_and_rows_align(window, qapp):
    """H6."""
    window.show_page("study2")
    page = window.pages["study2"]
    qapp.processEvents()
    for ident in ("google/gemini-4-neon", "anthropic/claude-opus-4.6", "claude-sonnet-4-6", "claude-sonnet-5-5"):
        lab = find(page, f"study2_model_{ident.replace('/', '_')}", QLabel)
        assert not lab.wordWrap() and lab.width() >= lab.fontMetrics().horizontalAdvance(ident), ident
    for part in ("wrapper", "country", "cues"):
        ys = {find(page, f"study2_cond_{c}_{part}", QLabel).mapTo(page.body, QPoint(0, 0)).y()
              for c in ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m")}
        assert len(ys) == 1, (part, ys)


def test_about_mono_links_roles_and_card_heights(window, qapp):
    """H7: no ligature, DOI lines in one column, the three roles quoted, cards as tall as their content."""
    import shutil
    import subprocess
    from PySide6.QtGui import QFont
    from ui.data import identity as I
    window.show_page("about")
    page = window.pages["about"]
    qapp.processEvents()
    a, b = find(page, "about_registration_study_2", QLabel), find(page, "about_registration_study_2b", QLabel)
    assert a.mapTo(page.body, QPoint(0, 0)).x() == b.mapTo(page.body, QPoint(0, 0)).x()
    for lab in (a, b, find(page, "about_repository", QLabel)):
        assert lab.font().featureValue(QFont.Tag("liga")) == 0
    assert find(page, "about_ai_roles", QLabel).text() == I.ROLES
    if shutil.which("git"):
        r = subprocess.run(["git", "-C", str(APP_DIR), "show", "study2:docs/STUDY2_PREREGISTRATION.md"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            assert r.stdout.splitlines()[20].startswith("- " + I.ROLES[:-1])
    ai = find(page, "about_ai_source", QLabel)
    card = ai.parentWidget()
    assert card.height() - (ai.geometry().bottom()) <= 40


# ---------------------------------------------------------------------------
# I. Numbers shown in more than one place
# ---------------------------------------------------------------------------
def test_numbers_shown_in_several_places_agree(fixture_data):
    """I3, on a fixture with three models (the archive is checked by the screenshot tool, NUMBERS.md)."""
    from ui.data import crosscheck as X
    rows = X.rows(fixture_data)
    assert len(rows) >= 12 * 3
    assert all(len(r["places"]) >= 3 for r in rows)
    assert [r for r in rows if not r["agree"]] == []
    assert "all agree" in X.markdown(rows)
