"""
Screenshots of the interface for review (docs/ui/UI_REDESIGN_SPEC.md Section 9).

Renders every screen offscreen at 1360 x 900, scale 2, with the Study 1 archive
loaded and a simulated run in progress (a local fake replaces the provider call:
nothing is sent anywhere), so that the rail shows the step states and the run
card on every screen. Writes docs/ui/screenshots/01_setup.png to 07_about.png,
08_results_accuracy.png to 12_results_reports.png, and one exported chart
13_chart_export.png; full-length images of every screen go to
docs/ui/screenshots/full/.

    python tools/ui_screenshots.py --results-dir results
    python tools/ui_screenshots.py --review      # the review pack of UI corrections round 1, item F

The review pack is one zip under docs/ui/review/ (not committed): full-length
screenshots of every screen; the six Results tabs with the Study 1 archive (read
only); Setup with the advanced settings open; Run during a practice run, paused
at a ceiling and with a failure message; Study 2 and Study 2b from the tracked
records of the repository the tool runs in (read only); the analysis and
statistical reports as PDF and Word; the tables workbook; every chart as PNG;
NUMBERS.md and N_CHECK.md, Study 2 and Study 2b included. It holds no key and no
raw answer. The tool uses only the repository it runs in: the Study 1 archive is
its ignored results/, the Study 2 records (for N_CHECK) are EMOMETRIA_STUDY2_RUNS
or its ignored study2_runs/.

    python tools/ui_screenshots.py --study-checks OUT_DIR    # NUMBERS_STUDY2.md and N_CHECK_STUDY2.md

The settings live in a temporary file; the user's settings and keys are never
read or changed. Every provider call is a local fake: nothing is sent anywhere.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_DIR))
os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop
os.environ["QT_SCALE_FACTOR"] = "2"
os.environ["EMOMETRIA_SETTINGS_FILE"] = str(Path(tempfile.mkdtemp(prefix="emometria_shots_")) / "settings.ini")

OUT = APP_DIR / "docs" / "ui" / "screenshots"
LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]
MODEL = "claude-sonnet-4-6"


def default_archive() -> Path:
    """The Study 1 archive of the repository the tool runs in (its ignored results/; W2_002 item C5)."""
    return APP_DIR / "results"


def fixture_records(data_file: Path, n: int) -> list:
    rows = json.loads(data_file.read_text(encoding="utf-8"))[:n]
    out = []
    for i, r in enumerate(rows):
        gold = r["emotion_eng"].strip().lower()
        pred = gold if i % 2 == 0 else LABELS[(LABELS.index(gold) + 1) % 6] if gold in LABELS else "neutral"
        out.append({"index": i, "question": r["text_eng"], "gold_emotion": gold,
                    "gold_sentiment": r["sentiment_eng"].strip().lower(), "predicted_emotion": pred, "valid": True,
                    "correct": pred == gold, "usage": {"input_tokens": 1170, "output_tokens": 4,
                                                       "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}})
    return out


def prepare_run_folder(runs: Path):
    """Cells already answered, as in the Main mock-up (two contexts done, a third in progress)."""
    from run_experiment import CULTURES
    from ui.data.runs import write_json
    folder = runs / MODEL
    folder.mkdir(parents=True, exist_ok=True)
    data = APP_DIR / "data"
    for c in ("amharic", "arabic", "english"):
        for k in (1, 2, 3, 4):
            write_json(folder / f"{c}_condition{k}.json", fixture_records(data / CULTURES[c]["file"], 400))
    write_json(folder / "german_condition1.json", fixture_records(data / CULTURES["german"]["file"], 400))
    write_json(folder / "german_condition2.json", fixture_records(data / CULTURES["german"]["file"], 120))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render the screenshots of the interface (offscreen)")
    ap.add_argument("--results-dir", default=str(default_archive()))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args(argv)
    out = Path(args.out)
    (out / "full").mkdir(parents=True, exist_ok=True)

    from PySide6.QtWidgets import QApplication
    app = QApplication(["emometria-screenshots"])
    from ui import settings as S, theme
    theme.apply(app)
    runs = Path(tempfile.mkdtemp(prefix="emometria_runs_")) / "runs"
    prepare_run_folder(runs)
    from ui.data import paths as PATHS
    PATHS.ALIASES += [str(runs.parent), str(Path(args.results_dir).parent)]   # I1: paths as in an installation
    S.set(S.RESULTS_DIR, args.results_dir)
    S.set(S.OUTPUT_DIR, str(runs))
    S.set(S.START_MODE, "live")
    S.set(S.PROVIDER, "anthropic")
    S.set(S.ANTHROPIC_MODEL, MODEL)
    S.set(S.API_KEY, "fixture-value-not-a-key")
    S.set_json(S.KEY_STATUS, {"anthropic": "works"})
    S.set(S.CEILING, "42.00")

    from ui.main_window import MainWindow
    w = MainWindow()
    w.resize(1360, 900)
    w.show()

    def settle(cond=lambda: False, timeout=2.0):
        end = time.time() + timeout
        while time.time() < end:
            app.processEvents()
            if cond():
                break
            time.sleep(0.02)
        for _ in range(8):
            app.processEvents()
            time.sleep(0.01)

    def fake_call(client, system, messages, provider, model):
        time.sleep(0.35)   # a local fake: nothing leaves the computer
        return "neutral", {"input_tokens": 1170, "output_tokens": 4, "cache_creation_input_tokens": 0,
                           "cache_read_input_tokens": 0}

    run_page = w.pages["run"]
    run_page.confirm = lambda *a: True
    w.show_page("run")
    assert run_page.start({"call_fn": fake_call, "client_factory": lambda: None}), run_page.why.text()
    settle(timeout=6.0)                                   # enough calls for a time estimate

    def shoot(name, key=None):
        if key:
            w.show_page(key)
        w.refresh_progress()
        settle()
        w.grab().save(str(out / f"{name}.png"))
        page = w.stack.currentWidget()
        h = page.widget().sizeHint().height()
        w.resize(1360, max(900, min(h + 10, 6000)))
        settle(timeout=0.6)
        w.grab().save(str(out / "full" / f"{name}.png"))
        w.resize(1360, 900)
        settle(timeout=0.3)

    for name, key in (("01_setup", "setup"), ("02_prompts", "prompts"), ("03_run", "run")):
        shoot(name, key)
    results = w.pages["results"]
    w.show_page("results")
    results.pick_source("archive")

    def built():
        t = results.task
        return not t.isVisible() or (t.bar.maximum() > 0 and t.bar.value() == t.bar.maximum()
                                     and "Drawing" in t.text.text()) or t.text.text() == ""

    results.pick_tab("overview")
    settle(built, 120)
    settle(lambda: not results.task.isVisible(), 30)
    shoot("04_results")
    for name, key in (("05_study2", "study2"), ("06_export", "export"), ("07_about", "about")):
        shoot(name, key)
    w.show_page("results")
    for name, tab in (("08_results_accuracy", "accuracy"), ("09_results_emotions", "emotions"),
                      ("10_results_statistics", "statistics"), ("11_results_models", "models"),
                      ("12_results_reports", "reports")):
        results.pick_tab(tab)
        settle(built, 180)
        settle(lambda: not results.task.isVisible(), 60)
        shoot(name)
    # One exported chart, as a download produces it.
    from ui.charts import BY_ID
    from ui.charts.export import save_chart
    d = results.data()
    spec = BY_ID["ov_contrasts"] if d.is_study1() else BY_ID["ov_accuracy"]
    save_chart(spec, d, None, out / "13_chart_export.png", "png")
    w.state.run.shutdown()
    print("Wrote", ", ".join(sorted(p.name for p in out.glob("*.png"))))
    return 0


# ---------------------------------------------------------------------------
# Review pack (UI corrections, round 1, item F)
# ---------------------------------------------------------------------------
REVIEW = APP_DIR / "docs" / "ui" / "review"


def study_checks(runs_root: Path = None) -> tuple:
    """NUMBERS and N_CHECK sections of the Results views of Study 2 and Study 2b (W2_002 item B5): every number in
    registered table, screen, chart, workbook and report; the n and the differences counted again from the record
    files. The records are read from EMOMETRIA_STUDY2_RUNS or the repository's ignored study2_runs/ (read only)."""
    from ui.charts import study2 as C2
    from ui.data import crosscheck as X, ncheck as N, study2 as D2
    runs_root = Path(runs_root or os.environ.get("EMOMETRIA_STUDY2_RUNS") or APP_DIR / "study2_runs")
    numbers, ns = ["", "# Study 2 and Study 2b", ""], ["", "# Study 2 and Study 2b", ""]
    totals = {"numbers": [0, 0], "cells": [0, 0], "cards": [0, 0]}
    for study in ("S2", "S2B"):
        name, sid = D2.STUDIES[study]["name"], D2.STUDIES[study]["id"]
        data = C2.Study2Source(D2.analysis_dir(APP_DIR, study), study)
        rows_ = X.study2_rows(data)
        numbers += [f"## {name}", "", "| quantity | places and values | all agree |", "|---|---|---|"]
        numbers += [f"| {r['quantity']} | {'; '.join(f'{k}: {v}' for k, v in r['places'].items())} | "
                    f"{'yes' if r['agree'] else 'NO'} |" for r in rows_]
        agree = sum(r["agree"] for r in rows_)
        numbers += ["", f"{agree} of {len(rows_)} quantities agree in every place (workbook read through "
                        f"{X.study2_rows.via}).", ""]
        totals["numbers"][0] += agree
        totals["numbers"][1] += len(rows_)
        if (runs_root / sid).is_dir():
            nrows = N.study2_rows(data, runs_root / sid)
            ns.append(N.study2_markdown(name, nrows))
            cards = [r for r in nrows if r["row"] == "n stated in the subtitle"]
            cells = [r for r in nrows if r["row"] != "n stated in the subtitle"]
            totals["cards"][0] += sum(r["agree"] for r in cards)
            totals["cards"][1] += len(cards)
            totals["cells"][0] += sum(r["agree"] for r in cells)
            totals["cells"][1] += len(cells)
        else:
            ns += [f"## {name}", "", f"The record files of {sid} are not in this workspace; not counted.", ""]
    numbers.append(f"Study 2 and Study 2b: {totals['numbers'][0]} of {totals['numbers'][1]} quantities agree in "
                   f"every place.")
    ns.append(f"Study 2 and Study 2b: {totals['cards'][0]} of {totals['cards'][1]} charts and tables state the n "
              f"that the records give; {totals['cells'][0]} of {totals['cells'][1]} rows agree with the records.")
    return "\n".join(numbers) + "\n", "\n".join(ns) + "\n", totals


def review(results_dir: Path) -> Path:
    import shutil
    import zipfile
    from PySide6.QtWidgets import QApplication
    app = QApplication(["emometria-review"])
    from ui import settings as S, theme
    import ui.run_engine as RE_
    theme.apply(app)
    tmp = Path(tempfile.mkdtemp(prefix="emometria_review_"))
    pack = tmp / "review_pack"
    shots = pack / "screenshots"
    shots.mkdir(parents=True)

    from ui.data import paths as PATHS

    def new_runs(name):
        d = tmp / name / "runs"
        d.mkdir(parents=True)
        PATHS.ALIASES.append(str(tmp / name))        # I1: shown as "runs/..." as in a normal installation
        return d

    PATHS.ALIASES.append(str(Path(results_dir).parent))   # the archive reads "results"
    S.set(S.RESULTS_DIR, str(results_dir))
    S.set(S.OUTPUT_DIR, str(new_runs("main")))
    S.set(S.START_MODE, "live")
    S.set(S.PROVIDER, "anthropic")
    S.set(S.ANTHROPIC_MODEL, MODEL)
    S.set(S.API_KEY, "fixture-value-not-a-key")
    S.set_json(S.KEY_STATUS, {"anthropic": "works"})
    S.set(S.CEILING, "42.00")

    from ui.main_window import MainWindow
    w = MainWindow()
    w.resize(1360, 900)
    w.show()

    def settle(cond=lambda: False, timeout=2.0):
        end = time.time() + timeout
        while time.time() < end:
            app.processEvents()
            if cond():
                break
            time.sleep(0.02)
        for _ in range(8):
            app.processEvents()
            time.sleep(0.01)

    def full(name, key=None):
        if key:
            w.show_page(key)
        w.refresh_progress()
        settle()
        page = w.stack.currentWidget()
        for _ in range(3):   # the content grows as wrapped text gets its final width; measure until stable
            body = page.widget()
            h = max(body.sizeHint().height(), body.minimumSizeHint().height(), body.heightForWidth(page.viewport().width()))
            w.resize(1360, max(900, min(h + 60, 8000)))
            settle(timeout=0.6)
        w.grab().save(str(shots / f"{name}.png"))
        w.resize(1360, 900)
        settle(timeout=0.3)

    w.pages["study2"].root = None            # the tracked records of the repository the tool runs in
    w._refresh_study2_state(force=True)               # E4: the badge reads the Study 2 files, on every screen
    # Every screen, full length
    full("01_setup", "setup")
    setup = w.pages["setup"]
    setup.adv_toggle.setChecked(True)
    full("02_setup_advanced_open", "setup")
    setup.adv_toggle.setChecked(False)
    full("03_prompts", "prompts")
    w.pages["prompts"].select(ctx="german", code="s2xl")
    full("04_prompts_germany_s2xl_boundary_marks", "prompts")
    full("05_run_idle", "run")
    full("06_study2", "study2")
    full("07_export", "export")
    full("08_about", "about")
    # The six Results tabs with the Study 1 archive (read only)
    results = w.pages["results"]
    w.show_page("results")
    results.pick_source("archive")

    def built():
        t = results.task
        return not t.isVisible() or t.text.text() == ""

    for i, tab in enumerate(("overview", "accuracy", "emotions", "statistics", "models", "reports"), start=9):
        results.pick_tab(tab)
        settle(built, 240)
        settle(lambda: not results.task.isVisible(), 60)
        full(f"{i:02d}_results_{tab}")

    run_page = w.pages["run"]
    run_page.confirm = lambda *a: True

    scene = [0]

    def fresh_run(mode, ceiling):
        scene[0] += 1
        if w.state.run is not None and w.state.run.state in ("running", "paused"):
            w.state.run.stop()
            settle(lambda: w.state.run.state not in ("running", "paused"), 20)
        S.set(S.OUTPUT_DIR, str(new_runs(f"run_{scene[0]}_{mode}")))
        S.set(S.START_MODE, mode)
        S.set(S.CEILING, ceiling)
        w.state.settings_changed.emit()
        w.show_page("run")
        run_page.context.setCurrentIndex(run_page.context.findData("german"))
        run_page.refresh_all()
        settle()

    # Run during a practice run: the dry path is slowed here, in this process only, so that the screenshot
    # catches it in progress (nothing is sent; the records say DRYRUN).
    original = RE_.build_request

    def slow_build(*a, **kw):
        time.sleep(0.08)
        return original(*a, **kw)
    RE_.build_request = slow_build
    fresh_run("practice", "")
    run_page.dry.setChecked(True)
    assert run_page.start({"client_factory": lambda: None}), run_page.why.text()
    settle(timeout=4.0)
    full("15_run_practice_in_progress", "run")
    w.state.run.stop()
    settle(lambda: w.state.run.state not in ("running", "paused"), 20)
    RE_.build_request = original

    def fake_call(client, system, messages, provider, model):
        time.sleep(0.03)
        return "neutral", {"input_tokens": 1170, "output_tokens": 4, "cache_creation_input_tokens": 0,
                           "cache_read_input_tokens": 0}
    fresh_run("live", "0.30")
    run_page.dry.setChecked(False)
    assert run_page.start({"call_fn": fake_call, "client_factory": lambda: None}), run_page.why.text()
    settle(lambda: w.state.run.state == "paused", 60)
    full("16_run_paused_at_ceiling", "run")

    calls = [0]

    def failing_call(client, system, messages, provider, model):
        calls[0] += 1
        if calls[0] > 25:
            raise ConnectionError("The connection to the provider was closed (local fake for the review pack)")
        return fake_call(client, system, messages, provider, model)
    fresh_run("live", "42.00")
    run_page.dry.setChecked(False)
    assert run_page.start({"call_fn": failing_call, "client_factory": lambda: None}), run_page.why.text()
    settle(lambda: w.state.run.state == "paused", 60)
    full("17_run_failure_message", "run")
    w.state.run.stop()
    settle(lambda: w.state.run.state not in ("running", "paused"), 20)

    # Reports (PDF and Word), the tables workbook and every chart as PNG, from the Study 1 archive
    from ui import reports as REP
    from ui.charts.export import build_all
    from ui.pdf import html_to_pdf
    d = results.data_by_source.get("archive") or results.data()
    rep = pack / "reports"
    rep.mkdir()
    for m in d.models:
        for kind in ("analysis", "statistical"):
            doc = REP.document(kind, d, m)
            stem = f"{kind}_report_{m}"
            html_to_pdf(REP.to_html(doc), rep / f"{stem}.pdf", title=doc[0][1], footer=REP.footer_text(d))
            REP.to_docx(doc, rep / f"{stem}.docx", footer=REP.footer_text(d))
    work = tmp / "outputs"
    build_all(d, work, formats=("png",), png_dpi=300)            # C2: the charts at 300 dpi, as downloaded
    shutil.copytree(work / "figures", pack / "charts")
    chart_dpi = 300
    (pack / "tables").mkdir()
    shutil.copyfile(work / "tables" / "results.xlsx", pack / "tables" / "results.xlsx")
    w.state.run.shutdown()

    # C2: the pack stays under 30 MB; if the 300 dpi charts would pass it, the pack holds 150 dpi copies and says so
    def pack_size():
        return sum(f.stat().st_size for f in pack.rglob("*") if f.is_file())
    if pack_size() > 27e6:
        shutil.rmtree(pack / "charts")
        build_all(d, tmp / "outputs150", formats=("png",), png_dpi=150, write_workbook=False)
        shutil.copytree(tmp / "outputs150" / "figures", pack / "charts")
        chart_dpi = 150
    # One line per item of the round 3 list; every number shown in more than one place; the n of every chart.
    report = APP_DIR / "docs" / "ui" / "UI_ROUND3_REPORT.md"
    if report.is_file():
        text = report.read_text(encoding="utf-8")
        table = text[text.index("| item |"):] if "| item |" in text else text
        note = ("" if chart_dpi == 300 else "The charts in this pack are 150 dpi copies, so that the pack stays under "
                "30 MB; the download from the application is 300 dpi.\n\n")
        (pack / "CHANGES.md").write_text("# Changes, UI corrections round 3\n\n" + note + table, encoding="utf-8")
    from ui.data import crosscheck as X, ncheck as N
    rows_ = X.rows(d)
    (pack / "NUMBERS.md").write_text(X.markdown(rows_), encoding="utf-8")
    assert all(r["agree"] for r in rows_), [r for r in rows_ if not r["agree"]][:3]
    nrows = N.rows(d)
    (pack / "N_CHECK.md").write_text(N.markdown(nrows), encoding="utf-8")
    assert all(r["agree"] for r in nrows), [r for r in nrows if not r["agree"]][:3]
    s_numbers, s_n, totals = study_checks()
    with open(pack / "NUMBERS.md", "a", encoding="utf-8") as fh:
        fh.write(s_numbers)
    with open(pack / "N_CHECK.md", "a", encoding="utf-8") as fh:
        fh.write(s_n)
    assert totals["numbers"][0] == totals["numbers"][1] and totals["cells"][0] == totals["cells"][1], totals
    print(f"Charts at {chart_dpi} dpi; NUMBERS.md via {X.rows.via}")
    # No key and no raw answer: the pack holds images, reports, one workbook, charts and three Markdown files.
    allowed = {".png", ".pdf", ".docx", ".xlsx", ".md"}
    stray = [p for p in pack.rglob("*") if p.is_file() and p.suffix not in allowed]
    assert not stray, stray
    REVIEW.mkdir(parents=True, exist_ok=True)
    zpath = REVIEW / f"ui_review_round3_{time.strftime('%Y%m%d_%H%M')}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(pack.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(pack).as_posix())
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Wrote {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")
    return zpath


def closing(results_dir: Path) -> Path:
    """The small pack after round 3: screenshots 09 and 12, the three emo_per_emotion charts, one Word report and
    the summary lines of NUMBERS.md and N_CHECK.md (the full pack is built in a temporary folder only)."""
    import shutil
    import zipfile
    global REVIEW
    keep_review = REVIEW
    REVIEW = Path(tempfile.mkdtemp(prefix="emometria_full_pack_"))
    try:
        full = review(results_dir)
    finally:
        REVIEW = keep_review
    picks = ["screenshots/09_results_overview.png", "screenshots/12_results_statistics.png"]
    out = REVIEW / f"ui_review_closing_{time.strftime('%Y%m%d_%H%M')}.zip"
    REVIEW.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(full) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        names = src.namelist()
        picks += sorted(n for n in names if n.startswith("charts/emo_per_emotion_"))
        picks += [sorted(n for n in names if n.startswith("reports/statistical_report_") and n.endswith(".docx"))[0]]
        for n in picks:
            dst.writestr(n, src.read(n))
        summary = ["# Summary lines", ""]
        for md in ("NUMBERS.md", "N_CHECK.md"):
            last = [ln for ln in src.read(md).decode("utf-8").splitlines() if ln.strip()][-1]
            summary.append(f"{md}: {last}")
        dst.writestr("SUMMARY.md", "\n".join(summary) + "\n")
    shutil.rmtree(full.parent, ignore_errors=True)
    print(f"Wrote {out} ({out.stat().st_size / 1e6:.1f} MB): {', '.join(picks)}")
    return out


if __name__ == "__main__":
    if "--study-checks" in sys.argv[1:]:
        out_dir = Path(sys.argv[sys.argv.index("--study-checks") + 1])
        out_dir.mkdir(parents=True, exist_ok=True)
        s_numbers, s_n, totals = study_checks()
        (out_dir / "NUMBERS_STUDY2.md").write_text(s_numbers, encoding="utf-8")
        (out_dir / "N_CHECK_STUDY2.md").write_text(s_n, encoding="utf-8")
        print(totals)
        sys.exit(0)
    if "--closing" in sys.argv[1:]:
        closing(Path(default_archive()))
        sys.exit(0)
    if "--review" in sys.argv[1:]:
        argv = [a for a in sys.argv[1:] if a != "--review"]
        ap = argparse.ArgumentParser(description="Build the review pack (offscreen)")
        ap.add_argument("--results-dir", default=str(default_archive()))
        review(Path(ap.parse_args(argv).results_dir))
        sys.exit(0)
    sys.exit(main())
