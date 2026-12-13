"""The window as a whole: start, navigation, shortcuts, the feature map, colours and texts (offscreen)."""

import os
import re
import time
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QComboBox, QLineEdit, QWidget  # noqa: E402

from test_ui_pages import find, make_source, qapp, settings_file, wait_until, window  # noqa: E402,F401

ROOT = Path(__file__).resolve().parent.parent
PAGES = ("setup", "prompts", "run", "results", "study2", "export", "about")


def test_app_starts_and_every_page_builds(window, qapp):
    import app  # the thin entry point imports cleanly and keeps the 1.0.0 names
    assert hasattr(app, "main") and hasattr(app, "ApiWorker") and hasattr(app, "LogBridge")
    assert window.minimumSize().width() == 1180 and window.minimumSize().height() == 760
    assert window.rail.width() == 232
    for key in PAGES:
        window.show_page(key)
        qapp.processEvents()
        assert window.current_key() == key
        assert window.rail.buttons[key].current
    assert window.windowTitle().startswith("Emometria")


def test_navigation_and_shortcuts(window, qapp):
    from PySide6.QtTest import QTest
    for i, key in enumerate(PAGES[:6], start=1):
        window.show_page("about")
        QTest.keyClick(window, Qt.Key(Qt.Key_0 + i), Qt.ControlModifier)
        qapp.processEvents()
        assert window.current_key() == key, (i, key)
    window.rail.buttons["about"].click()
    assert window.current_key() == "about"
    window.rail.download.click()
    assert window.current_key() == "export"
    window.rail.run_card.clicked.emit()
    assert window.current_key() == "run"


def test_every_control_is_reachable_by_tab_and_named(window, qapp):
    for key in PAGES:
        window.show_page(key)
        qapp.processEvents()
        page = window.pages[key]
        for w in page.findChildren(QWidget):
            if not w.isVisibleTo(page):
                continue
            if isinstance(w, (QAbstractButton, QLineEdit, QComboBox)):
                assert w.focusPolicy() & Qt.TabFocus, (key, w.objectName(), type(w).__name__)
            if isinstance(w, QAbstractButton) and not w.text().strip():
                assert w.accessibleName() and w.toolTip(), (key, w.objectName())
    for b in window.rail.buttons.values():
        assert b.focusPolicy() & Qt.TabFocus and b.accessibleName()


def _feature_rows():
    text = (ROOT / "docs" / "ui" / "FEATURE_MAP.md").read_text(encoding="utf-8")
    t1, t2 = text.split("## Table 2", 1)
    rows1 = []
    for line in t1.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0].isdigit():
            rows1.append((cells[0], cells[1], re.findall(r"`([A-Za-z0-9_]+)`", cells[4])))
    tests = re.findall(r"`(tests/test_ui_\w+\.py)::(\w+)`|`(\w+)`", t2)
    return rows1, tests, t2


def test_every_feature_map_row_is_reachable(window, qapp, tmp_path):
    from ui import settings as S
    from ui import dialogs
    rows, _, _ = _feature_rows()
    assert len(rows) >= 38
    # The Results views are built on demand: open the tabs that carry rows of the map (fixture source).
    S.set(S.RESULTS_DIR, str(make_source(tmp_path / "src", n=10)))
    window.state.settings_changed.emit()
    window.show_page("results")
    page = window.pages["results"]
    for tab in ("accuracy", "statistics", "models", "reports"):
        page.pick_tab(tab)
        assert wait_until(qapp, lambda: page.task.text.text() in ("",) or not page.task.isVisible()
                          or page.task.bar.maximum() == 1, 180), tab
    missing = []
    for num, what, objects in rows:
        for name in objects:
            if name.endswith("Dialog"):
                cls = getattr(dialogs, name, None)
                if cls is None:
                    missing.append((num, name))
                    continue
                dlg = cls(window, fetch=False) if name == "ModelSelectorDialog" else \
                    cls(window.state and S.get(S.VIZ_DIR), window)
                assert dlg.objectName() == name
                dlg.deleteLater()
            elif window.findChild(QWidget, name) is None:
                missing.append((num, name))
    assert not missing, f"feature map rows without a control in the window: {missing}"


def test_feature_map_tests_exist():
    _, tests, t2 = _feature_rows()
    named = re.findall(r"`(tests/test_ui_\w+\.py)::(\w+)`", t2)
    bare = re.findall(r",\s*`(test_\w+)`", t2)
    sources = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "tests").glob("test_ui_*.py")}
    everything = "\n".join(sources.values())
    for path, fn in named:
        assert f"def {fn}(" in sources[Path(path).name], f"{path}::{fn}"
    for fn in bare:
        assert f"def {fn}(" in everything, fn


COLOUR = re.compile(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b|\brgba?\(\s*\d|QColor\(\s*\d|Qt\.(red|green|blue|black|white)\b")


def test_no_colour_literal_outside_tokens():
    files = [ROOT / "app.py", ROOT / "export_bundle.py"] + sorted((ROOT / "ui").rglob("*.py"))
    offenders = []
    for f in files:
        if f.name == "tokens.py" and f.parent.name == "ui":
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            if COLOUR.search(line):
                offenders.append(f"{f.relative_to(ROOT)}:{i}: {line.strip()[:80]}")
    assert not offenders, "\n".join(offenders)


def test_no_em_or_en_dashes_in_interface_text_or_documents():
    files = [ROOT / "app.py", ROOT / "export_bundle.py"] + sorted((ROOT / "ui").rglob("*.py")) + \
            [p for p in sorted((ROOT / "docs" / "ui").glob("*.md")) if p.name != "UI_REDESIGN_SPEC.md"]
    offenders = [str(f.relative_to(ROOT)) for f in files if re.search("[\u2013\u2014]", f.read_text(encoding="utf-8"))]
    assert not offenders, offenders


def test_no_emoji_in_interface():
    emoji = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
    files = sorted((ROOT / "ui").rglob("*.py")) + [ROOT / "app.py"]
    assert not [f.name for f in files if emoji.search(f.read_text(encoding="utf-8"))]


def test_fonts_are_bundled_with_licences():
    from ui import theme
    for folder, lic in (("Inter", "LICENSE.txt"), ("SourceSerif4", "LICENSE.md"), ("JetBrainsMono", "OFL.txt")):
        d = ROOT / "ui" / "fonts" / folder
        assert (d / lic).is_file() and list(d.glob("*.ttf"))
        assert "Open Font License" in (d / lic).read_text(encoding="utf-8")
    assert all(theme.fonts_loaded().values())


def test_flags_and_icons():
    flags = sorted(p.stem for p in (ROOT / "ui" / "flags").glob("*.svg"))
    assert flags == ["ethiopia", "germany", "india", "mexico", "uae", "usa"]
    for p in (ROOT / "ui" / "flags").glob("*.svg"):
        assert 'viewBox="0 0 300 200"' in p.read_text(encoding="utf-8")   # 3:2
    for p in (ROOT / "ui" / "icons").glob("*.svg"):
        t = p.read_text(encoding="utf-8")
        assert 'stroke-linecap="round"' in t and ('stroke-width="2"' in t or 'stroke-width="3"' in t), p.name
