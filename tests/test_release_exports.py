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
