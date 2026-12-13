"""The metadata of a closed-study bundle names that study's own runs (Codex review of 1.1.0, section 3)."""

import json
from pathlib import Path

import pytest

import export_bundle as EB
from ui.data import APP_DIR
from ui.data.results import sources

RUNS = {"study2": ("S2-2026", 4), "study2b": ("S2B-2026", 6)}


def _source(kind):
    found = [s for s in sources(APP_DIR / "results", APP_DIR / "runs", APP_DIR) if s["kind"] == kind]
    if not found or not found[0]["available"]:
        pytest.skip(f"analysis_study2 of {kind} is absent")
    return found[0]


def _manifests(study_id):
    out = {}
    for root in (APP_DIR / "study2_runs", APP_DIR / "emometria_S2B-2026_independent_check" / "records"):
        for m in sorted((root / study_id).glob("run-*/run_manifest.json")):
            out.setdefault(m.parent.name, json.loads(m.read_text(encoding="utf-8")))
    return out


@pytest.mark.parametrize("kind", sorted(RUNS))
def test_the_run_record_of_a_closed_study_names_its_own_runs(kind, tmp_path):
    study_id, n = RUNS[kind]
    src = _source(kind)
    record = EB.run_record([src], tmp_path, include_cost=False, prompts_dir=APP_DIR / "prompts")
    models = record["sources"][0]["models"]
    assert len(models) == n and len({m["run_id"] for m in models}) == n
    if kind == "study2b":
        assert {m["arm"] for m in models} == {"low", "high"}
        assert not {m["model_id"] for m in models} & {"claude-sonnet-4-6", "google/gemini-4-neon"}
    manifests = _manifests(study_id)
    if not manifests:
        pytest.skip(f"the records of {study_id} are absent: the decodings cannot be compared with the manifests")
    for m in models:
        man = manifests[m["run_id"]]
        assert man["model_id"] == m["model_id"] and man["decoding"] == m["decoding"], m["run_id"]
        if kind == "study2b":
            assert man.get("arm") == m["arm"]


@pytest.mark.parametrize("kind", sorted(RUNS))
def test_the_workbook_of_a_closed_study_lists_its_models(kind):
    src = _source(kind)
    models = EB._about([src], [])["Models"]
    assert models and all(r["label"] in models for r in EB.closed_study_runs(src))


def test_study1_prompts_of_a_bundle_are_the_archive_prompts_not_an_edited_set(tmp_path, monkeypatch):
    """Codex review of 1.1.0, section 3: an edited active set never goes out as the Study 1 prompts."""
    import shutil
    edited = tmp_path / "edited"
    shutil.copytree(APP_DIR / "prompts", edited, ignore=shutil.ignore_patterns("study2"))
    (edited / "germany_cited.txt").write_text("an edited prompt\n", encoding="utf-8")
    out = tmp_path / "out1"
    EB.write_prompts(out, edited, False, [{"kind": "archive"}])
    assert (out / "germany_cited.txt").read_bytes() == (APP_DIR / "prompts" / "germany_cited.txt").read_bytes()
    assert not (out / "active_set").exists()
    out = tmp_path / "out2"
    EB.write_prompts(out, edited, False, [{"kind": "archive"}, {"kind": "run"}])
    assert (out / "active_set" / "germany_cited.txt").read_text() == "an edited prompt\n"
    assert "does not keep a copy" in (out / "active_set" / "NOTE.txt").read_text()
    out = tmp_path / "out3"
    EB.write_prompts(out, edited, True, [{"kind": "study2b"}])
    assert sorted(p.name for p in out.iterdir()) == ["study2"]
    # An archive prompt that does not match study1_manifest.json is refused.
    fake = tmp_path / "app"
    shutil.copytree(APP_DIR / "prompts", fake / "prompts", ignore=shutil.ignore_patterns("study2"))
    shutil.copyfile(APP_DIR / "study1_manifest.json", fake / "study1_manifest.json")
    (fake / "prompts" / "usa_cited.txt").write_text("changed\n", encoding="utf-8")
    monkeypatch.setattr(EB, "APP_DIR", fake)
    with pytest.raises(EB.BundleError, match="usa_cited.txt"):
        EB.write_prompts(tmp_path / "out4", edited, False, [{"kind": "archive"}])
