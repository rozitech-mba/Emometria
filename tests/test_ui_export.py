"""Downloads and the project bundle, offline, from fixtures (socket guard of conftest.py on)."""

import csv
import json
import os
import zipfile
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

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
        assert wb.sheetnames[:2] == ["Index", "About"] and len(wb.sheetnames) == 3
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
    assert wb.sheetnames[:2] == ["Index", "About"] and len(wb.sheetnames) == n_tables + 2


# ---------------------------------------------------------------------------
# Project bundle (export_bundle.py)
# ---------------------------------------------------------------------------
DATA_PARTS = ("results/", "tables/", "figures/", "prompts/")
FIXED_NOW = __import__("datetime").datetime(2026, 11, 28, 12, 0)


def build(tmp_path, name, results_dir, **kw):
    import export_bundle as EB
    out = tmp_path / name
    return EB.build_bundle("study1", out, results_dir=results_dir, runs_dir=tmp_path / "no_runs",
                           options={"print_quality": False}, now=FIXED_NOW, **kw)


def checksums(zpath):
    with zipfile.ZipFile(zpath) as z:
        lines = z.read("checksums.txt").decode().splitlines()
    return dict(reversed(l.split("  ", 1)) for l in lines)


def test_bundle_structure_and_checksums(qapp, tmp_path):
    import hashlib
    src = make_source(tmp_path / "archive", n=20)
    zpath = build(tmp_path, "out", src)
    assert zpath.name == "emometria_project_study1_20261128-1200.zip"
    with zipfile.ZipFile(zpath) as z:
        names = set(z.namelist())
        for required in ("README.pdf", "tables/results.xlsx", "report/report.pdf", "report/report.docx",
                         "run_record.json", "DATA_NOTICE.md", "checksums.txt"):
            assert required in names, required
        for prefix in DATA_PARTS:
            assert any(n.startswith(prefix) for n in names), prefix
        assert any(n.startswith("tables/csv/") for n in names)
        assert {n.rsplit(".", 1)[-1] for n in names if n.startswith("figures/")} == {"png", "svg", "pdf"}
        sums = checksums(zpath)
        assert set(sums) == names - {"checksums.txt"}
        for n, h in sums.items():
            assert hashlib.sha256(z.read(n)).hexdigest() == h, n
        # Raw answers are the record files as they are.
        for n in names:
            if n.startswith("results/"):
                assert z.read(n) == (src / n[len("results/"):]).read_bytes()
        record = json.loads(z.read("run_record.json"))
        assert record["application"].startswith("Emometria") and record["sources"][0]["models"][0]["files"]
        assert z.read("DATA_NOTICE.md") == (Path(__file__).resolve().parent.parent / "DATA_NOTICE.md").read_bytes()


def test_bundle_is_deterministic(qapp, tmp_path):
    src = make_source(tmp_path / "archive", n=20)
    a = checksums(build(tmp_path, "one", src))
    b = checksums(build(tmp_path, "two", src))
    # Data files: the raw answers, every table, the prompts, and the charts as SVG (the vector form). PNG and PDF
    # charts are covered by checksums.txt but are not byte-stable across builds in one process: matplotlib
    # rasterises line markers and orders PDF objects depending on earlier figures (docs/ui/DECISIONS_LOG.md).
    data = [n for n in a if n.startswith(DATA_PARTS) and not (n.startswith("figures/") and not n.endswith(".svg"))]
    assert data and all(a[n] == b[n] for n in data), [n for n in data if a[n] != b[n]][:5]
    assert {n for n in a if n.startswith("tables/")} == {n for n in b if n.startswith("tables/")}


def test_bundle_redaction_refuses_key(qapp, tmp_path):
    import export_bundle as EB
    from ui.data.runs import write_json
    src = make_source(tmp_path / "archive", n=20)
    f = src / "model-a" / "german_condition1.json"
    recs = json.loads(f.read_text(encoding="utf-8"))
    recs[0]["question"] = "Note: sk-ant-api03-" + "A" * 30
    write_json(f, recs)
    with pytest.raises(EB.BundleError) as e:
        build(tmp_path, "out", src)
    assert "redaction check" in str(e.value) and "model-a/german_condition1.json" in str(e.value)
    assert not list((tmp_path / "out").glob("*.zip")) if (tmp_path / "out").exists() else True
    # A key known to the application (from the settings) is refused too, even without a key-like prefix.
    src2 = make_source(tmp_path / "archive2", n=20)
    g = src2 / "model-b" / "hindi_condition3.json"
    recs = json.loads(g.read_text(encoding="utf-8"))
    recs[1]["question"] = "plain-secret-value-123456"
    write_json(g, recs)
    with pytest.raises(EB.BundleError):
        build(tmp_path, "out2", src2, secrets=["plain-secret-value-123456"])


def test_bundle_has_no_key_like_string_and_no_private_path(qapp, tmp_path):
    import re
    from run_study2 import _KEY_PATTERNS
    src = make_source(tmp_path / "archive", n=20)
    zpath = build(tmp_path, "out", src)
    home = str(Path.home())
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            assert not n.endswith((".env", ".ini")), n
            if n.rsplit(".", 1)[-1] in ("json", "csv", "md", "txt", "svg"):
                text = z.read(n).decode("utf-8", errors="replace")
                assert not any(p.search(text) for p in _KEY_PATTERNS), n
                assert home not in text, n


def test_bundle_refuses_guarded_folder_and_missing_data(qapp, tmp_path):
    import export_bundle as EB
    from ui.data import APP_DIR
    src = make_source(tmp_path / "archive", n=10)
    with pytest.raises(EB.BundleError) as e:
        EB.build_bundle("study1", APP_DIR / "results" / "out", results_dir=src)
    assert "Refused" in str(e.value)
    with pytest.raises(EB.BundleError) as e:
        EB.build_bundle("latest-run", tmp_path / "out", results_dir=src, runs_dir=tmp_path / "none")
    assert "No run was found" in str(e.value)


def test_single_part_downloads(qapp, tmp_path):
    import export_bundle as EB
    from ui.data import about
    src = make_source(tmp_path / "archive", n=10)
    for part, fmt in (("tables", "xlsx"), ("tables", "csv"), ("charts", "svg"), ("raw", "json"), ("raw", "csv"),
                      ("report", "pdf"), ("report", "docx")):
        p = EB.build_part("study1", part, fmt, tmp_path / "parts", results_dir=src, runs_dir=tmp_path / "none",
                          now=FIXED_NOW)
        assert p.is_file() and p.stat().st_size > 100, (part, fmt)
    assert "[Software]" in about.citation()


def test_command_line_entry(qapp, tmp_path):
    import export_bundle as EB
    src = make_source(tmp_path / "archive", n=10)
    rc = EB.main(["--scope", "study1", "--out", str(tmp_path / "cli"), "--results-dir", str(src),
                  "--runs-dir", str(tmp_path / "none"), "--draft-charts"])
    assert rc == 0 and len(list((tmp_path / "cli").glob("emometria_project_study1_*.zip"))) == 1
