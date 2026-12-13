"""Interface downloads of the closed studies (Codex review of 1.1.0, section 3). Offline; offscreen."""

import os
import zipfile

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"   # never a window on the desktop

from test_ui_pages import qapp, settings_file, wait_until, window  # noqa: E402,F401


@pytest.mark.parametrize("kind", ["study2", "study2b"])
def test_download_all_results_of_a_closed_study(window, qapp, tmp_path, kind):
    """'Download all results' writes the study's tables and charts; it no longer says there are none."""
    window.show_page("results")
    page = window.pages["results"]
    page.pick_source(kind)
    if not page.source().get("available"):
        pytest.skip(f"analysis_study2 of {kind} is absent")
    job = page.download_all(tmp_path / "all.zip")
    assert job is not None, page.dl_note.text()
    assert wait_until(qapp, lambda: (tmp_path / "all.zip").is_file() and page.dl_all.isEnabled(), 300)
    with zipfile.ZipFile(tmp_path / "all.zip") as z:
        names = set(z.namelist())
    assert "tables/results.xlsx" in names
    assert any(n.startswith("tables/csv/") for n in names)
    for fmt in ("png", "svg", "pdf"):
        assert any(n.startswith("figures/") and n.endswith(f".{fmt}") for n in names), fmt


def test_reasoning_cards_show_uptake_agreement_and_marks_of_the_registered_table():
    """Protocol 3.3: uptake per arm, replicate agreement per arm and the marks stand beside every reasoning contrast."""
    import csv
    from ui.charts import study2 as C2
    from ui.data import APP_DIR
    from ui.data import study2 as D
    adir = D.analysis_dir(APP_DIR, "S2B")
    if not (adir / "reasoning_contrast_primary.csv").is_file():
        pytest.skip("analysis_study2/S2B-2026 is absent")
    reg = {(r["model_id"], r["context"], r["contrast"]): r
           for r in csv.DictReader(open(adir / "reasoning_contrast_primary.csv", encoding="utf-8"))}
    d = C2.Study2Source(adir, "S2B", APP_DIR)
    specs = [s for s in C2.specs(d) if s.id.startswith("s2b_rc_") and not s.id.endswith("_table")]
    assert len(specs) == 4
    seen = 0
    for spec in specs:
        t = spec.table(d, None)
        col = {c: i for i, c in enumerate(t.columns)}
        for row in t.rows:
            contrast = next(c for c, tok in C2.TOKEN.items() if spec.id == f"s2b_rc_{tok}")
            r = next(v for (m, ctx, c), v in reg.items() if m == row[0] and c == contrast
                     and C2.ctx_short(ctx) == row[1])
            for name, key in (("Reasoning uptake, High", "reasoning_share_high"),
                              ("Reasoning uptake, Low", "reasoning_share_low"),
                              ("Replicate agreement, High", "replicate_agreement_high"),
                              ("Replicate agreement, Low", "replicate_agreement_low")):
                assert row[col[name]] == float(r[key]), (spec.id, row[:2], name)
            assert row[col["Marks"]] == C2.reasoning_marks(r)
            seen += 1
    assert seen == len(reg)
    assert C2.reasoning_marks({"low_reasoning_uptake": "True", "informative_about_reasoning": "False"}) == \
        "uninformative about reasoning; low reasoning uptake"
