"""
Screenshots of the interface for review (docs/ui/UI_REDESIGN_SPEC.md Section 9).

Renders every screen offscreen at 1360 x 900, scale 2, with the Study 1 archive
loaded and a simulated run in progress (a local fake replaces the provider call:
nothing is sent anywhere), so that the rail shows the step states and the run
card on every screen. Writes docs/ui/screenshots/01_setup.png to 07_about.png,
08_results_accuracy.png to 12_results_reports.png, and one exported chart
13_chart_export.png; full-length images of every screen go to
docs/ui/screenshots/full/.

    python tools/ui_screenshots.py --results-dir /path/to/results

The settings live in a temporary file; the user's settings and keys are never
read or changed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_DIR))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["QT_SCALE_FACTOR"] = "2"
os.environ["EMOMETRIA_SETTINGS_FILE"] = str(Path(tempfile.mkdtemp(prefix="emometria_shots_")) / "settings.ini")

OUT = APP_DIR / "docs" / "ui" / "screenshots"
LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]
MODEL = "claude-sonnet-4-6"


def default_archive() -> Path:
    if (APP_DIR / "results").is_dir():
        return APP_DIR / "results"
    state = APP_DIR / "docs" / "ui" / "UI_STATE.md"
    if state.is_file():
        m = re.search(r"MAIN_CHECKOUT: `([^`]+)`", state.read_text(encoding="utf-8"))
        if m:
            return Path(m.group(1)) / "results"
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


if __name__ == "__main__":
    sys.exit(main())
