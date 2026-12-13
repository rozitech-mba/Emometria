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
