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


@pytest.mark.parametrize("kind", sorted(RUNS))
def test_raw_answers_of_a_closed_study_come_from_its_records(kind, tmp_path):
    """Codex review of 1.1.0, section 3: both record locations and both schemas; study, run and arm in each row."""
    import csv
    study_id, n = RUNS[kind]
    src = _source(kind)
    if EB.closed_study_records(src) is None:
        pytest.skip(f"the records of {study_id} are absent")
    EB.write_results([src], tmp_path / "results")
    EB._raw_csv(tmp_path / "results", tmp_path / "raw.csv")
    with open(tmp_path / "raw.csv", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    expected = sum(len(json.loads(f.read_text(encoding="utf-8")))
                   for f in EB.closed_study_records(src).glob("run-*/*/*_rep*.json"))
    assert expected > 0 and len(rows) == expected
    assert {r["study_id"] for r in rows} == {study_id} and len({r["run_id"] for r in rows}) == n
    if kind == "study2b":
        assert {r["arm"] for r in rows} == {"high", "low"}


def test_raw_answers_without_records_are_refused(tmp_path):
    (tmp_path / "results" / "study2b_analysis").mkdir(parents=True)
    (tmp_path / "results" / "study2b_analysis" / "primary.csv").write_text("a\n")
    with pytest.raises(EB.BundleError, match="no raw answers"):
        EB._raw_csv(tmp_path / "results", tmp_path / "raw.csv")
    assert not (tmp_path / "raw.csv").exists()


def test_study2b_records_are_found_in_the_package_folder(tmp_path):
    app = tmp_path / "app"
    run = app / "emometria_S2B-2026_independent_check" / "records" / "S2B-2026" / "run-x-high"
    run.mkdir(parents=True)
    src = {"kind": "study2b", "root": app / "analysis_study2" / "S2B-2026", "app": app}
    assert EB.closed_study_records(src) == run.parent
    (app / "study2_runs" / "S2B-2026" / "run-y-low").mkdir(parents=True)
    assert EB.closed_study_records(src) == app / "study2_runs" / "S2B-2026"


def test_two_runs_of_one_model_get_distinct_prefixes():
    """Codex review of 1.1.0, section 3: in an 'all' export no source overwrites another's files."""
    runs = [{"kind": "run", "key": f"run:{k}", "models": ["claude-sonnet-4-6"]} for k in "abc"]
    p = EB.source_prefixes([{"kind": "archive", "key": "archive", "models": []}] + runs)
    assert len(set(p.values())) == 4 and len({len(v) for k, v in p.items() if k != "archive"}) == 1


def test_the_workbook_index_names_the_real_sheets(tmp_path):
    from openpyxl import load_workbook
    from ui.data.tables import Table, write_xlsx
    tables = [Table("same_name", "First", ["a"], [[1]]), Table("same_name", "Second", ["a"], [[2]]),
              Table("Index", "A table named like the index", ["a"], [[3]])]
    write_xlsx(tables, tmp_path / "w.xlsx", about={"x": "y"}, index=True)
    wb = load_workbook(tmp_path / "w.xlsx")
    listed = [r[0].value for r in wb["Index"].iter_rows(min_row=2)]
    assert listed == wb.sheetnames[2:] and len(set(listed)) == 3


@pytest.mark.parametrize("kind", sorted(RUNS))
def test_the_date_of_a_closed_study_is_the_end_of_its_collection(kind):
    """Codex review of 1.1.0, section 3: not the modification time of a checked-out file."""
    src = _source(kind)
    assert EB.data_date([src]) == {"study2": "2026-11-30", "study2b": "2026-12-08"}[kind]
    assert EB.closed_study_date({**src, "app": Path("/nonexistent")}) == EB.COLLECTION_ENDED[Path(src["root"]).name]
