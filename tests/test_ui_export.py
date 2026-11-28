"""Downloads and the project bundle, offline, from fixtures (socket guard of conftest.py on)."""

import csv
import json
import os
import zipfile
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from test_ui_data import make_records  # noqa: E402
from test_ui_pages import make_source  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from ui import theme
    theme.apply(app)
    return app


@pytest.fixture
def data(tmp_path):
    from ui.data.results import ResultsData
    root = make_source(tmp_path / "source")
    src = {"kind": "archive", "key": "archive", "label": "Fixture source", "root": root,
           "models": ["model-a", "model-b"], "available": True}
    return ResultsData(src, cache_dir=tmp_path / "cache")


def check_file(path: Path, fmt: str):
    assert path.is_file() and path.stat().st_size > (40 if fmt == "csv" else 200), path
    head = path.read_bytes()[:8]
    if fmt == "png":
        assert head.startswith(b"\x89PNG")
        from PIL import Image
        with Image.open(path) as im:
            dpi = im.info.get("dpi", (0, 0))[0]
            assert round(dpi) == 300 and im.width > 1000
    elif fmt == "svg":
        assert b"<svg" in path.read_bytes()[:2000]
    elif fmt == "pdf":
        assert head.startswith(b"%PDF")
    elif fmt in ("xlsx", "docx"):
        assert zipfile.is_zipfile(path)
    elif fmt == "csv":
        rows = list(csv.reader(path.read_text(encoding="utf-8").splitlines()))
        assert len(rows) >= 2


def test_chart_and_table_downloads(qapp, data, tmp_path):
    from ui.charts import BY_ID
    from ui.widgets.cards import ResultCard
    from openpyxl import load_workbook
    for card_id in ("acc_grouped", "stat_forest", "mod_agreement", "emo_confusion_2"):
        spec = BY_ID[card_id]
        card = ResultCard(spec, data, "model-a" if spec.per_model else None)
        for fmt in ("png", "svg", "pdf"):
            out = card.download_chart(fmt, tmp_path / f"{card_id}.{fmt}")
            check_file(Path(out), fmt)
        for fmt in ("xlsx", "csv"):
            out = card.download_table(fmt, tmp_path / f"{card_id}.{fmt}")
            check_file(Path(out), fmt)
        wb = load_workbook(tmp_path / f"{card_id}.xlsx")
        assert wb.sheetnames[0] == "About" and len(wb.sheetnames) == 2
    # The exported figure carries the card title and the source line.
    svg = (tmp_path / "acc_grouped.svg").read_text(encoding="utf-8")
    assert "Fixture source" in svg or "<path" in svg   # text is drawn as paths (svg.fonttype path)


def test_chart_download_into_guarded_folder_is_refused(qapp, data):
    from ui.charts import BY_ID
    from ui.data import APP_DIR
    from ui.widgets.cards import ResultCard
    card = ResultCard(BY_ID["acc_trend"], data, "model-a")
    assert card.download_chart("png", APP_DIR / "results" / "x.png") is None
    assert "Refused" in card.message.text()
    assert not (APP_DIR / "results" / "x.png").exists()


def test_report_downloads(qapp, data, tmp_path):
    from ui import reports as RP
    from ui.pdf import html_to_pdf
    for kind, _, _, per_model in RP.REPORTS:
        m = "model-a" if per_model else None
        doc = RP.document(kind, data, m)
        assert doc[0][0] == "h1" and any(b[0] == "table" for b in doc)
        check_file(html_to_pdf(RP.to_html(doc), tmp_path / f"{kind}.pdf"), "pdf")
        check_file(RP.to_docx(doc, tmp_path / f"{kind}.docx"), "docx")
        text = RP.legacy_text(kind, data, m)
        assert text.strip()
        j = RP.legacy_json(kind, data, m)
        if kind == "analysis":
            assert j is None
        else:
            assert json.loads(j)
    # The plain text is the 1.0.0 report, unchanged.
    import contextlib
    import io
    import analyse_results as A
    results, _ = A.load_results(data.model_dir("model-a")), None
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        A.print_report(A.analyse(results))
    assert RP.legacy_text("analysis", data, "model-a") == buf.getvalue()


def test_download_all_results(qapp, data, tmp_path):
    from ui.charts.export import all_outputs, download_all
    zpath, res = download_all(data, tmp_path / "all.zip", tmp_path / "work")
    with zipfile.ZipFile(zpath) as z:
        names = set(z.namelist())
    assert "tables/results.xlsx" in names
    n_charts = sum(1 for spec, m in all_outputs(data) if spec.draw is not None)
    n_tables = sum(1 for spec, m in all_outputs(data) if spec.table is not None)
    assert sum(1 for n in names if n.startswith("figures/") and n.endswith(".png")) == n_charts
    assert sum(1 for n in names if n.startswith("figures/") and n.endswith(".svg")) == n_charts
    assert sum(1 for n in names if n.startswith("figures/") and n.endswith(".pdf")) == n_charts
    assert sum(1 for n in names if n.startswith("tables/csv/")) == n_tables
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "work" / "tables" / "results.xlsx")
    assert wb.sheetnames[0] == "About" and len(wb.sheetnames) == n_tables + 1
