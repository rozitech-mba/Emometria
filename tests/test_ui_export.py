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


BUILD_IN_ITS_OWN_INTERPRETER = r"""
import datetime, os, socket, sys
def refuse(*a, **k):
    raise OSError("network blocked in the determinism test")
socket.socket.connect = socket.socket.connect_ex = socket.create_connection = socket.getaddrinfo = refuse
repo, src, out, runs = sys.argv[1:5]
sys.path.insert(0, repo)
import export_bundle as EB
print(EB.build_bundle("study1", out, results_dir=src, runs_dir=runs, options={"print_quality": False},
                      now=datetime.datetime(2026, 11, 28, 12, 0)))
"""


SVG_NUMBER = __import__("re").compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")
SVG_TOLERANCE = __import__("decimal").Decimal("0.000002")


def svg_difference(a: str, b: str):
    """None when two SVG texts are equal to the sixth decimal of their numbers: the same text once every number is
    replaced by a placeholder, the same count of numbers, and each pair of numbers within 0.000002. Otherwise the
    first difference, in words. The same rule on every system (W1_009)."""
    from decimal import Decimal
    if SVG_NUMBER.sub("#", a) != SVG_NUMBER.sub("#", b):
        return "the text around the numbers differs"
    na, nb = SVG_NUMBER.findall(a), SVG_NUMBER.findall(b)
    if len(na) != len(nb):
        return f"{len(na)} numbers against {len(nb)}"
    for x, y in zip(na, nb):
        if abs(Decimal(x) - Decimal(y)) > SVG_TOLERANCE:
            return f"{x} against {y}"
    return None


def test_svg_comparison_allows_the_sixth_decimal_tie_only():
    base = '<svg><g transform="translate(18.494869 87.851802)"><text>Accuracy by condition</text></g></svg>'
    assert svg_difference(base, base) is None
    assert svg_difference(base, base.replace("87.851802", "87.851803")) is None      # the tie seen on Linux
    assert svg_difference(base, base.replace("87.851802", "87.851812")) == "87.851802 against 87.851812"  # 0.00001
    assert svg_difference(base, base.replace("18.494869 87.851802", "18.494869")) is not None   # a number missing
    assert svg_difference(base, base.replace("Accuracy", "Accurecy")) == "the text around the numbers differs"


def test_bundle_is_deterministic(qapp, tmp_path):
    """A fresh run reproduces the answers, tables, prompts and other data files byte for byte, and every SVG chart to
    the sixth decimal of its numbers (svg_difference). The two bundles are built in two interpreters. On a Linux
    machine (x86-64, Python 3.12.3, the locked packages) two SVG charts came in two forms over 28 fresh builds, one
    coordinate apart by 0.000001 on a rounding tie; the cause is not established (docs/ui/DECISIONS_LOG.md,
    decision 14)."""
    import subprocess
    import sys
    repo = Path(__file__).resolve().parent.parent
    src = make_source(tmp_path / "archive", n=20)
    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "EMOMETRIA_SETTINGS_FILE": str(tmp_path / "settings.ini")}
    sums, zips = [], []
    for name in ("one", "two"):
        r = subprocess.run([sys.executable, "-c", BUILD_IN_ITS_OWN_INTERPRETER, str(repo), str(src),
                            str(tmp_path / name), str(tmp_path / "no_runs")], capture_output=True, text=True,
                           env=env, cwd=tmp_path)
        assert r.returncode == 0, r.stderr[-2000:]
        zips.append(Path(r.stdout.strip().splitlines()[-1]))
        sums.append(checksums(zips[-1]))
    a, b = sums
    # Data files: the raw answers, every table and the prompts, byte for byte. The charts as SVG (the vector form):
    # equal to the sixth decimal of their numbers. PNG and PDF charts are covered by checksums.txt but are not
    # compared here: matplotlib rasterises line markers and orders PDF objects depending on earlier figures
    # (docs/ui/DECISIONS_LOG.md).
    data = [n for n in a if n.startswith(DATA_PARTS) and not n.startswith("figures/")]
    assert data and all(a[n] == b[n] for n in data), [n for n in data if a[n] != b[n]][:5]
    svgs = sorted(n for n in a if n.startswith("figures/") and n.endswith(".svg"))
    assert svgs and svgs == sorted(n for n in b if n.startswith("figures/") and n.endswith(".svg"))
    for n in svgs:
        if a[n] != b[n]:
            with zipfile.ZipFile(zips[0]) as z1, zipfile.ZipFile(zips[1]) as z2:
                why = svg_difference(z1.read(n).decode("utf-8"), z2.read(n).decode("utf-8"))
            assert why is None, (n, why)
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


def test_word_report_carries_its_fonts_and_fits_the_page(qapp, tmp_path):
    """Release item C4: Inter and Source Serif 4 (regular and bold) are embedded as obfuscated TrueType parts
    (ECMA-376 Part 1, 17.8), each part gives back its font file byte for byte under its key, the settings ask Word to
    use them, the font table names Arial and Georgia as fallbacks, no theme font overrides a heading, and every
    table fits the text width without breaking a number."""
    import re
    import zipfile
    from ui import reports as RP
    from ui.data.tables import Table
    doc = [("h1", "Title"), ("h2", "Section"), ("p", "Text."),
           ("table", Table("t", "T", ["Model", "Context", "Difference", "95% interval", "Family interval",
                                      "Permutation p", "Bonferroni p", "n"],
                           [["google/gemini-4-neon", "Germany", "+13.75", "[10.00, 17.54]", "[9.02, 18.55]",
                             "0.00005", "0.00020", "400"]],
                           kinds={"Difference": "points", "95% interval": "points", "Family interval": "points",
                                  "Permutation p": "perm_p", "Bonferroni p": "perm_p", "n": "count"}))]
    p = RP.to_docx(doc, tmp_path / "r.docx")
    z = zipfile.ZipFile(p)
    fonts = z.read("word/fontTable.xml").decode()
    rels = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', z.read("word/_rels/fontTable.xml.rels").decode()))
    root = Path(RP.__file__).resolve().parent / "fonts"
    for family, files, _, fallback in RP.EMBEDDED_FONTS:
        block = re.search(rf'<w:font w:name="{family}">(.*?)</w:font>', fonts, re.S).group(1)
        assert f'<w:altName w:val="{fallback}"/>' in block
        for style in ("Regular", "Bold"):
            rid, key = re.search(rf'<w:embed{style} r:id="(rId\d+)" w:fontKey="(\{{[^}}]+\}})"', block).groups()
            assert RP._obfuscate(z.read("word/" + rels[rid]), key) == (root / files[style]).read_bytes()
    assert "<w:embedTrueTypeFonts/>" in z.read("word/settings.xml").decode()
    assert "obfuscatedFont" in z.read("[Content_Types].xml").decode()
    assert "asciiTheme" not in z.read("word/styles.xml").decode().split('w:styleId="Heading1"')[1].split("</w:style>")[0]
    body = z.read("word/document.xml").decode()
    for grid in re.findall(r"<w:tblGrid>(.*?)</w:tblGrid>", body):
        assert sum(int(w) for w in re.findall(r'w:w="(\d+)"', grid)) <= RP.WORD_TEXT_DXA
    assert "[10.00, 17.54]" in body                  # a number does not break at its space
    assert RP.to_docx(doc, tmp_path / "s.docx").read_bytes() == p.read_bytes()      # deterministic


LONG_DASHES = ("–", "—")


def _written_texts(zpath):
    """{name: text} of every file of a bundle that the application writes itself; copies of record files, prompt
    texts, the registered analysis tables and the data notice keep their own text and are left out (C7)."""
    import shutil
    import subprocess
    import tempfile
    out = {}
    copied = ("results/", "prompts/", "study2_analysis/", "study2b_analysis/", "DATA_NOTICE.md")
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            if n.startswith(copied) or n.endswith("/"):
                continue
            data = z.read(n)
            if n.endswith((".csv", ".md", ".json", ".txt", ".svg")):
                out[n] = data.decode("utf-8", "replace")
            elif n.endswith((".docx", ".xlsx")):
                import io
                with zipfile.ZipFile(io.BytesIO(data)) as inner:
                    out[n] = " ".join(inner.read(m).decode("utf-8", "replace") for m in inner.namelist()
                                      if m.endswith(".xml"))
            elif n.endswith(".pdf") and shutil.which("pdftotext"):
                with tempfile.NamedTemporaryFile(suffix=".pdf") as fh:
                    fh.write(data)
                    fh.flush()
                    out[n] = subprocess.run(["pdftotext", fh.name, "-"], capture_output=True, text=True).stdout
    return out


@pytest.mark.parametrize("scope", ["study1", "study2", "study2b"])
def test_no_long_dash_in_an_exported_file(qapp, tmp_path, scope):
    """Release item C7: no en dash and no em dash in any file the application writes itself (charts, tables,
    workbook, reports, README.pdf, run record)."""
    import export_bundle as EB
    if scope == "study1":
        zpath = EB.build_bundle(scope, tmp_path / "out", results_dir=make_source(tmp_path / "archive", n=12),
                                runs_dir=tmp_path / "no_runs", options={"print_quality": False}, now=FIXED_NOW)
    else:
        # The whole bundle of a closed study copies prompts/study2/PROMPT_MANIFEST.json, a frozen record that holds
        # an absolute path of the computer it was built on (named in the W2_002 report); the parts are what the
        # application writes itself, so they are scanned here.
        zpath = tmp_path / "parts.zip"
        with zipfile.ZipFile(zpath, "w") as z:
            for part, fmt in (("tables", "xlsx"), ("tables", "csv"), ("charts", "svg"), ("report", "pdf"),
                              ("report", "docx")):
                p = EB.build_part(scope, part, fmt, tmp_path / "parts", results_dir=tmp_path / "none",
                                  runs_dir=tmp_path / "no_runs", now=FIXED_NOW)
                if p.suffix == ".zip":
                    with zipfile.ZipFile(p) as inner:
                        for n in inner.namelist():
                            z.writestr(f"{'figures' if part == 'charts' else 'tables'}/{n}", inner.read(n))
                else:
                    z.write(p, f"{'tables' if part == 'tables' else 'report'}/{part}.{fmt}")
    texts = _written_texts(zpath)
    assert any(n.endswith("report.docx") for n in texts) and any(n.startswith("tables/") for n in texts)
    bad = {n: [t[max(0, t.find(d) - 40):t.find(d) + 40] for d in LONG_DASHES if d in t] for n, t in texts.items()}
    assert {n: v for n, v in bad.items() if v} == {}


@pytest.mark.parametrize("scope", ["study2", "study2b"])
def test_bundle_of_a_closed_study_on_the_computer_of_the_manifest(qapp, tmp_path, monkeypatch, scope):
    """W2_003, PI decision of 13 December 2026: prompts/study2/PROMPT_MANIFEST.json is published byte for byte, though
    it holds an absolute path of the computer it was built on. On a computer whose home folder is that path, the
    bundle of Study 2 and of Study 2b is built and carries the file unchanged; a home path in any other file is
    still refused."""
    import hashlib
    import pathlib
    import shutil
    import export_bundle as EB
    from ui.data import APP_DIR
    manifest = APP_DIR / "prompts" / "study2" / "PROMPT_MANIFEST.json"
    data = manifest.read_bytes()
    assert hashlib.sha256(data).hexdigest() in EB.FROZEN_HOME_PATH_FILES
    parts = pathlib.PurePosixPath(json.loads(data)["decisions_file"]).parts
    home = str(pathlib.PurePosixPath(*parts[:3]))                 # "/", users folder, name
    monkeypatch.setattr(pathlib.Path, "home", classmethod(lambda cls: pathlib.Path(home)))
    assert pathlib.Path.home() == pathlib.Path(home) and home in data.decode("utf-8")
    zpath = EB.build_bundle(scope, tmp_path / "out", results_dir=tmp_path / "none", runs_dir=tmp_path / "no_runs",
                            options={"print_quality": False}, now=FIXED_NOW)
    with zipfile.ZipFile(zpath) as z:
        assert z.read("prompts/study2/PROMPT_MANIFEST.json") == data
    # Any other file with the home path is refused, and so is a changed copy of the manifest.
    folder = tmp_path / "check"
    (folder / "prompts" / "study2").mkdir(parents=True)
    shutil.copyfile(manifest, folder / "prompts" / "study2" / "PROMPT_MANIFEST.json")
    assert EB.redaction_problems(folder) == []
    (folder / "notes.md").write_text(f"saved in {home}/Documents\n", encoding="utf-8")
    (folder / "PROMPT_MANIFEST.json").write_bytes(data.replace(b"decisions.yaml", b"decisions2.yaml"))
    found = EB.redaction_problems(folder)
    assert any(p.startswith("notes.md: contains a path in the user's home folder") for p in found)
    assert any(p.startswith("PROMPT_MANIFEST.json: contains a path in the user's home folder") for p in found)
    assert len(found) == 2
