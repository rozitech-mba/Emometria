"""W3 tests: reference method, metrics, estimators, refusals, roles, reports. Offline only.

Codex review findings 6 to 17 (docs/review/CODEX_REVIEW_CP1.md) each have a test marked with the
finding number."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

import study2_analysis as sa
import study2_report as sr

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))
import study1_reference as ref  # noqa: E402

FAST = {"n_boot": 400, "n_perm": 399}
A_THRESH = sa.SYNTHETIC_CASES["A_main_effects_no_interaction"]["thresholds"]
B_THRESH = sa.SYNTHETIC_CASES["B_interaction"]["thresholds"]


# ---------------------------------------------------------------------------
# Package-local helpers
# ---------------------------------------------------------------------------

def rec(i, gold, pred, valid=True, tf=False, question=None, **extra):
    r = {"index": i, "question": question or f"Q{i}?", "gold_emotion": gold, "predicted_emotion": pred,
         "valid": valid, "correct": valid and pred == gold, "transport_failure": tf}
    r.update(extra)
    return r


def synthetic_data_dir(tmp_path, contexts=("german", "spanish"), n=400):
    d = tmp_path / "data"
    d.mkdir(exist_ok=True)
    for c in contexts:
        rows = [{"text_eng": f"{c} synthetic scenario {i}?", "emotion_eng": sa.LABELS[i % 6], "sentiment_eng": "x"}
                for i in range(n)]
        (d / f"{c}_eng.json").write_text(json.dumps(rows))
    return d


def write_run(root: Path, study="S2-2026", run="run-x", model="test/model", contexts=("german", "spanish"),
              role="confirmatory", missing=None, resume_pass=False, drop=None, **flags):
    cases = (A_THRESH, B_THRESH)
    manifest = {"model_id": model, "role": role, "cells": {}, "data_files": {}}
    for culture, th in zip(contexts, cases):
        cells = sa.synthetic_cells(thresholds=th, context=culture, missing=(missing or {}).get(culture))
        for code, cell in cells.items():
            recs = []
            for i in sorted(cell):
                if drop and i in drop.get((culture, code), ()):
                    continue
                r = dict(cell[i], study_id=study, model_id=model, synthetic=False, dry_run=False)
                r.update(flags)
                recs.append(r)
            p = root / study / run / model.replace("/", "--") / f"{culture}_{code}_rep1.json"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(recs))
            manifest["cells"][f"{culture}|{code}|rep1"] = {"resume_pass": {"done": True}} if resume_pass else {}
    (root / study / run / "run_manifest.json").write_text(json.dumps(manifest))
    return root


# ---------------------------------------------------------------------------
# Reference method and Study 1 reproduction
# ---------------------------------------------------------------------------

def test_cluster_is_trimmed_question():
    idx, g = ref.cluster_index(["A?", " A? ", "B?", "A?\n"])
    assert g == 2 and list(idx) == [0, 0, 1, 0]


def test_bootstrap_and_permutation_deterministic_and_plus_one():
    a = [1, 0, 0, 1, 0, 1, 0, 0] * 10
    b = [1, 1, 0, 1, 1, 1, 0, 1] * 10
    q = [f"q{i}" for i in range(80)]
    r1, r2 = ref.paired_difference(a, b, q, n_boot=300), ref.paired_difference(a, b, q, n_boot=300)
    assert r1 == r2 and r1["estimate"] == pytest.approx(0.375)
    p = ref.cluster_swap_pvalue(a, b, q, n_perm=999)
    assert p["p_value"] == (1 + p["exceedances"]) / 1000 and p["p_value"] >= 1 / 1000
    assert ref.cluster_swap_pvalue(a, a, q, n_perm=99)["p_value"] == 1.0


def test_whole_cluster_is_resampled_together():
    r = ref.paired_difference([0, 0, 0, 0], [1, 1, 1, 1], ["x", "x", "y", "y"], n_boot=200)
    assert r["n_clusters"] == 2 and r["ci_low"] == r["ci_high"] == 1.0


def test_study1_reproduction_equals_the_accepted_record():
    """CP1 reply Section 2: point estimates and counts equal the published values; intervals and
    p-values equal the accepted record exactly (seed fixed)."""
    rep = sa.reproduce_study1(REPO_ROOT / "results")
    for name, pub in sa.PUBLISHED.items():
        assert round(rep[name]["estimate"], 2) == pub["estimate"], name
    assert rep["C3 to C4 changes"] == {"gained": 89, "lost": 113, "wrong_to_other_wrong": 95}
    n = rep["German neutral transitions C2 to C3"]
    assert (n["in"], n["out"], n["in_correct"], n["out_was_correct"], n["in_incorrect"], n["out_was_incorrect"]) \
        == (298, 11, 260, 10, 38, 1)
    assert sa.check_reproduction(rep) == []


# ---------------------------------------------------------------------------
# Metrics (findings 9, 12, 13)
# ---------------------------------------------------------------------------

def test_metrics_hand_computed_six_class_divisor_and_neutral_share():
    """Findings 12 and 13: balanced accuracy and macro-F1 divide by six; the majority-label measure is
    the neutral share even where anger is the most frequent gold label."""
    cell = {0: rec(0, "anger", "anger"), 1: rec(1, "anger", "joy"), 2: rec(2, "joy", "joy"),
            3: rec(3, "neutral", "neutrality", valid=False)}
    m = sa.condition_metrics(cell)
    assert m["accuracy"] == pytest.approx(0.5) and m["n_invalid"] == 1 and m["n_missing"] == 0
    assert m["recall"]["anger"] == 0.5 and m["recall"]["joy"] == 1.0 and m["recall"]["neutral"] == 0.0
    assert m["recall"]["fear"] == 0.0  # no gold support: contributes 0
    assert m["balanced_accuracy"] == pytest.approx((0.5 + 1 + 0) / 6)
    assert m["precision"]["anger"] == 1.0 and m["precision"]["joy"] == 0.5
    f1 = 2 * 1 * 0.5 / 1.5
    assert m["macro_f1"] == pytest.approx((f1 + f1) / 6)
    assert m["majority_label"] == "neutral" and m["neutral_share"] == 0.0
    assert m["gold_support"] == {"anger": 2, "fear": 0, "sadness": 0, "joy": 1, "guilt": 0, "neutral": 1}


def test_metric_arrays_divide_by_six_in_every_draw():
    cm = np.zeros((2, 6, 8))
    cm[0, 0, 0] = 5          # draw 0: only anger has support
    cm[1, :, :6] = np.eye(6)  # draw 1: every label once, all correct
    m = sa.metric_arrays(cm)
    assert m["balanced_accuracy"][0] == pytest.approx(1 / 6) and m["balanced_accuracy"][1] == pytest.approx(1)
    assert list(m["unsupported"]) == [True, False]


def test_draws_without_gold_support_are_reported():
    """Finding 12: the number of draws in which a label had no gold support is reported per interval."""
    cells = sa.synthetic_cells(n=24, thresholds={"s2x": 20, "s2b": 10})
    r = sa.contrast(cells, "s2x", "s2b", n_boot=500)
    assert 0 < r["draws_with_label_without_gold_support"] <= 500
    assert r["labels_without_gold_support"] == ""


def test_cell_accuracy_uses_recorded_responses():
    """Finding 9: one correct, one incorrect, one transport failure gives accuracy 1/2; the
    missing-as-incorrect value 1/3 appears only as the sensitivity field."""
    cell = {0: rec(0, "joy", "joy"), 1: rec(1, "joy", None, valid=False, tf=True), 2: rec(2, "fear", "joy")}
    m = sa.condition_metrics(cell)
    assert m["accuracy"] == pytest.approx(0.5) and m["n_missing"] == 1 and m["n_recorded"] == 2
    assert m["accuracy_missing_as_incorrect"] == pytest.approx(1 / 3)


# ---------------------------------------------------------------------------
# Missing items and identity (findings 6, 7, 8, 10, 11)
# ---------------------------------------------------------------------------

def test_absent_rows_count_as_missing_against_the_archive():
    """Finding 6: the expected item set is the archived rows; absent records are missing."""
    cells = sa.synthetic_cells(thresholds={"s2x": 240, "s2b": 200})
    items = sa.item_table([cells["s2x"]])
    for c in cells.values():
        for i in range(395, 400):
            del c[i]
    m = sa.condition_metrics(cells["s2x"], items)
    assert m["n_expected"] == 400 and m["n_missing"] == 5 and m["n_recorded"] == 395
    sens = sa.contrast(cells, "s2x", "s2b", "missing_as_incorrect", items=items, n_boot=100)
    assert sens["n_pairs"] == 400 and sens["n_expected"] == 400
    comp = sa.contrast(cells, "s2x", "s2b", items=items, n_boot=100)
    assert comp["n_pairs"] == 395 and comp["n_excluded_missing"] == 5


def test_missing_gate_refuses_without_resume_pass(tmp_path):
    """Finding 7: more than 4 missing items without a recorded resume pass is refused."""
    data = synthetic_data_dir(tmp_path)
    runs = write_run(tmp_path / "runs", missing={"german": {"s2x": [1, 2, 3, 4, 5]}})
    with pytest.raises(sa.AnalysisRefused, match="records no resume pass"):
        sa.analyse_study("S2-2026", runs, tmp_path / "out", REPO_ROOT / "results", data, **FAST)
    runs = write_run(tmp_path / "runs2", missing={"german": {"s2x": [1, 2, 3, 4, 5]}}, resume_pass=True)
    rep = sa.analyse_study("S2-2026", runs, tmp_path / "out2", REPO_ROOT / "results", data, **FAST)
    assert any(m["n_missing"] == 5 for m in rep["groups"][0]["conditions"])
    # Four missing items need no resume pass.
    runs = write_run(tmp_path / "runs3", missing={"german": {"s2x": [1, 2, 3, 4]}})
    sa.analyse_study("S2-2026", runs, tmp_path / "out3", REPO_ROOT / "results", data, **FAST)


def test_absent_rows_trigger_the_gate(tmp_path):
    data = synthetic_data_dir(tmp_path)
    runs = write_run(tmp_path / "runs", drop={("german", "s2b"): range(390, 400)})
    with pytest.raises(sa.AnalysisRefused, match="german\\|s2b\\|rep1 has 10 missing"):
        sa.analyse_study("S2-2026", runs, tmp_path / "out", REPO_ROOT / "results", data, **FAST)


def test_empty_contrast_is_reported_not_raised():
    """Finding 8: a condition with a transport failure on every row gives an empty contrast."""
    cells = sa.synthetic_cells(n=30, thresholds={"s2x": 20, "s2b": 10, "s2l": 15, "s2xl": 25},
                               missing={"s2x": list(range(30))})
    r = sa.contrast(cells, "s2x", "s2b", n_boot=100)
    assert r["n_pairs"] == 0 and r["accuracy_diff"] is None and "note" in r
    assert sa.interaction(cells, n_boot=100)["accuracy_diff"] is None
    assert sa.drift(cells["s2x"], cells["s2b"])["n_pairs"] == 0
    assert sa.stability(cells["s2x"], cells["s2b"], n_boot=100)["item_agreement"] is None
    res = sa.analyse_group({"german": cells}, "confirmatory", n_boot=100, n_perm=99)
    assert any(r["accuracy_diff"] is None for r in res["primary"])


def test_conflicting_question_identity_is_refused():
    """Finding 10: records at the same index must carry the same question and gold label."""
    a = {0: rec(0, "joy", "joy", question="A?"), 1: rec(1, "fear", "fear", question="B?")}
    b = {0: rec(0, "fear", "fear", question="B?"), 1: rec(1, "joy", "joy", question="A?")}
    with pytest.raises(sa.AnalysisRefused, match="conflicting question"):
        sa.contrast({"s2x": a, "s2b": b}, "s2x", "s2b", n_boot=50)
    items = {0: ("A?", "joy"), 1: ("B?", "fear")}
    with pytest.raises(sa.AnalysisRefused):
        sa.condition_metrics(b, items)
    with pytest.raises(sa.AnalysisRefused, match="not an archived row"):
        sa.condition_metrics({5: rec(5, "joy", "joy", question="C?")}, items)


@pytest.mark.parametrize("marker", [{"dry_run": True}, {"synthetic": True}, {"study_id": "S2-PILOT"}])
def test_archive_side_refuses_marked_records(tmp_path, marker):
    """Finding 11: the Study 1 side applies the same exclusions."""
    d = tmp_path / "anthropic--claude-opus-4.6"
    d.mkdir()
    (d / "german_condition3.json").write_text(json.dumps([dict(rec(0, "joy", "joy"), **marker)]))
    with pytest.raises(sa.AnalysisRefused):
        sa.load_study1(tmp_path, "anthropic--claude-opus-4.6", "german", 3)


# ---------------------------------------------------------------------------
# Estimands (findings 14, 15, 16)
# ---------------------------------------------------------------------------

def test_family_intervals_only_on_complete_rows():
    """Finding 14."""
    res = sa.analyse_group({"german": sa.synthetic_cells(thresholds=A_THRESH)}, "confirmatory", **FAST)
    comp = [r for r in res["primary"] if r["mode"] == "complete"]
    sens = [r for r in res["primary"] if r["mode"] == "missing_as_incorrect"]
    assert len(comp) == 4 and len(sens) == 4
    assert all("family_alpha" in r and "p_value" in r for r in comp)
    assert all("family_alpha" not in r and "p_value" not in r and "accuracy_ci_family_low" not in r for r in sens)
    assert all(r["p_bonferroni"] == pytest.approx(min(1, 4 * r["p_value"])) for r in comp)


def test_interaction_reports_neutral_share_and_component_transitions():
    """Finding 15."""
    i = sa.interaction(sa.synthetic_cells(thresholds=B_THRESH), n_boot=200)
    assert i["accuracy_diff"] == pytest.approx(0.10) and i["accuracy_ci95_low"] > 0
    assert "neutral_share_diff" in i and "neutral_share_ci95_low" in i
    comp = i["component_transitions"]
    assert comp["s2l to s2xl"]["gained"] == 80 and comp["s2b to s2x"]["gained"] == 40


def test_interaction_keeps_four_conditions_together():
    c = sa.synthetic_cells(thresholds=B_THRESH, missing={"s2l": [5, 6]})
    assert sa.interaction(c, n_boot=100)["n_pairs"] == 398


def test_stability_has_intervals():
    """Finding 16."""
    c = sa.synthetic_cells(thresholds={"r1": 240, "r2": 230})
    s = sa.stability(c["r1"], c["r2"], n_boot=300)
    assert s["item_agreement"] == pytest.approx(390 / 400) and s["accuracy_spread"] == pytest.approx(-10 / 400)
    assert s["item_agreement_ci95_low"] <= s["item_agreement"] <= s["item_agreement_ci95_high"]
    assert s["accuracy_spread_ci95_low"] <= s["accuracy_spread"] <= s["accuracy_spread_ci95_high"]


def test_interaction_and_anchor_estimators():
    a = sa.synthetic_cells(thresholds=A_THRESH)
    assert sa.interaction(a, n_boot=200)["accuracy_diff"] == pytest.approx(0.0, abs=1e-12)
    assert sa.contrast(a, "s2x", "s2a", n_boot=200)["accuracy_diff"] == pytest.approx(0.15)
    assert sa.contrast(a, "s2b", "s2a", n_boot=200)["accuracy_diff"] == pytest.approx(0.05)
    assert sa.contrast(a, "s2m", "s2b", n_boot=200)["accuracy_diff"] == pytest.approx(0.025)


def test_synthetic_validation_all_match_and_states_counts(tmp_path):
    """Finding 17: the summary states the resampling counts actually used."""
    rows = sa.validate_synthetic(tmp_path, n_boot=200, n_perm=199)
    assert rows and all(r["match"] for r in rows)
    summary = (tmp_path / "tables/summary.md").read_text()
    assert "200 resamples" in summary and "199 assignments" in summary and "NOT the registered" in summary
    committed = (REPO_ROOT / "analysis_study2/_synthetic_validation/tables/summary.md").read_text()
    assert "10000 resamples" in committed and "19999 assignments" in committed
    assert "the registered counts" in committed


# ---------------------------------------------------------------------------
# Roles (CP1 reply Section 9; protocol 1.2 Sections 4.3 and 4.4)
# ---------------------------------------------------------------------------

def test_primary_family_scope_confirmatory_cue_contexts_only():
    usa = sa.synthetic_cells(thresholds={k: A_THRESH[k] for k in ("s2a", "s2b", "s2x")}, context="english")
    de = sa.synthetic_cells(thresholds=A_THRESH, context="german")
    res = sa.analyse_group({"english": usa, "german": de}, "confirmatory", **FAST)
    assert {r["context"] for r in res["primary"]} == {"german"}
    usa_rows = [r for r in res["secondary"] if r["context"] == "english"]
    assert {r["contrast"] for r in usa_rows} == {"s2x - s2b", "s2x - s2a", "s2b - s2a"}
    assert all("p_value" not in r for r in usa_rows)
    assert any(r["estimand"].startswith("USA content check") for r in usa_rows)


@pytest.mark.parametrize("role", ["generalisation", "continuity"])
def test_secondary_roles_have_no_primary_family(role):
    res = sa.analyse_group({"german": sa.synthetic_cells(thresholds=A_THRESH)}, role, **FAST)
    assert res["primary"] == []
    four = [r for r in res["secondary"] if r["contrast"] in {sa.contrast_name(a, b) for a, b in sa.PRIMARY}]
    assert len([r for r in four if r["mode"] == "complete"]) == 4
    assert all("p_value" not in r and r["role"] == role for r in res["secondary"])


def test_continuity_drift_is_the_direct_comparison():
    rows = json.loads((REPO_ROOT / "data/german_eng.json").read_text())
    s2h = {i: rec(i, r["emotion_eng"].strip().lower(), r["emotion_eng"].strip().lower(), question=r["text_eng"])
           for i, r in enumerate(rows)}
    items = sa.load_items(REPO_ROOT / "data", "german")
    res = sa.analyse_group({"german": {"s2h": s2h}}, "continuity", {"german": items}, REPO_ROOT / "results",
                           "anthropic/claude-opus-4.6", **FAST)
    d = res["drift"][0]
    assert d["estimand"] == "direct drift comparison" and d["study1_folder"] == "anthropic--claude-opus-4.6"
    assert d["n_pairs"] == 400 and d["accuracy_s2h"] == 1.0


def test_generalisation_summary_shows_replicate_agreement_first(tmp_path):
    g = sa.synthetic_cells(thresholds=A_THRESH)
    rep2 = {"german": {k: v for k, v in sa.synthetic_cells(thresholds=A_THRESH).items() if k in sa.FACTORIAL}}
    res = sa.analyse_group({"german": g, "_rep2": rep2}, "generalisation", **FAST)
    res.update({"run_id": "r", "model_id": "gen/model"})
    text = sa.summary_markdown({"study_id": "T", "resampling": {"n_boot": 400, "n_perm": 399, "seed": 42},
                                "groups": [res]})
    assert text.index("Replicate agreement") < text.index("| context | estimand |")


def test_scenario_table_per_model_grouped_by_role(tmp_path):
    data = synthetic_data_dir(tmp_path)
    write_run(tmp_path / "runs", run="run-c", model="conf/model", role="confirmatory")
    write_run(tmp_path / "runs", run="run-g", model="gen/model", role="generalisation")
    sa.analyse_study("S2-2026", tmp_path / "runs", tmp_path / "out", REPO_ROOT / "results", data, **FAST)
    text = (tmp_path / "out/SCENARIO_TABLE.md").read_text()
    assert text.index("## conf/model (confirmatory, run run-c)") < text.index("## gen/model (generalisation, run run-g)")
    assert "| content and cues interact |" in text and "verdict" not in text.split("\n", 3)[3].lower()


# ---------------------------------------------------------------------------
# Refusals, driver, reports, figures
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("flags, message", [({"dry_run": True}, "dry_run"), ({"synthetic": True}, "synthetic")])
def test_refuses_dry_run_and_synthetic(tmp_path, flags, message):
    write_run(tmp_path, **flags)
    with pytest.raises(sa.AnalysisRefused, match=message):
        sa.load_study2(tmp_path, "S2-2026")


def test_refuses_pilot(tmp_path):
    with pytest.raises(sa.AnalysisRefused, match="pilot"):
        sa.load_study2(tmp_path, "S2-PILOT")
    write_run(tmp_path, study_id="S2-PILOT")
    with pytest.raises(sa.AnalysisRefused, match="pilot"):
        sa.load_study2(tmp_path, "S2-2026")


def test_refuses_dryrun_folder(tmp_path):
    write_run(tmp_path / "_dryrun")
    with pytest.raises(sa.AnalysisRefused):
        sa.load_study2(tmp_path / "_dryrun", "S2-2026")


def test_analyse_study_end_to_end_reports_and_figures(tmp_path):
    import study2_figures as sf
    data = synthetic_data_dir(tmp_path)
    runs = write_run(tmp_path / "runs")
    out = tmp_path / "analysis"
    report = sa.analyse_study("S2-2026", runs, out, REPO_ROOT / "results", data, **FAST)
    g = report["groups"][0]
    assert g["role"] == "confirmatory"
    prim = {(r["context"], r["contrast"]) for r in g["primary"] if r["mode"] == "complete"}
    assert prim == {(c, sa.contrast_name(a, b)) for c in ("german", "spanish") for a, b in sa.PRIMARY}
    for name in sa.TABLES:
        assert (out / f"{name}.csv").is_file()
    assert (out / "summary.md").is_file() and (out / "SCENARIO_TABLE.md").is_file()
    cells = sa.load_study2(runs, "S2-2026")
    cue = {"spanish": {"units": "1", "numeric": "1", "directive": "0", "benchmark_reference": "0", "ids": "MX-38",
                       "words": "43", "tokens_estimate": "80", "tokens_counted": "58"}}
    written = sr.write_reports(out, out / "reports", None, cells, cue)
    assert len(written) == 16
    text = (out / "reports/test--model/spanish_s2l_vs_s2b.md").read_text()
    assert "Primary family" in text and "Cue dose (spanish" in text and "Model role: confirmatory" in text
    assert "neutral share" in text and "Bootstrap draws in which a label had no gold support" in text
    sec = (out / "reports/test--model/german_s2m_vs_s2b.md").read_text()
    assert sr.SENTENCE_DESCRIPTIVE in sec and "cluster-swap p" not in sec and "Cue dose" not in sec
    assert len(sf.make_figures(out)) == 4


def test_cue_dose_rows_parse_committed_file():
    rows = sr.cue_dose_rows()
    assert rows["german"]["units"] == "4" and rows["english"]["units"] == "0"


def test_sensitivity_multiplier():
    import study2_sensitivity as ss
    assert ss.multiplier(0.05 / 4) == pytest.approx(2.4977 + 0.8416, abs=1e-3)
    assert ss.mde(0.02, 0.05 / 4) == pytest.approx(0.02 * ss.multiplier(0.0125))
