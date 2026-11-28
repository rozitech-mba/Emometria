"""W3 tests: reference method, metrics, estimators, refusals, reports. Offline only."""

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

FAST = {"n_boot": 500, "n_perm": 499}


# ---------------------------------------------------------------------------
# Package-local helpers
# ---------------------------------------------------------------------------

def rec(i, gold, pred, valid=True, tf=False, question=None, **extra):
    r = {"index": i, "question": question or f"Q{i}?", "gold_emotion": gold, "predicted_emotion": pred,
         "valid": valid, "correct": valid and pred == gold, "transport_failure": tf}
    r.update(extra)
    return r


def write_run(root: Path, study="S2-2026", run="run-x", model="test/model", contexts=("german", "spanish"),
              **flags):
    cases = sa.SYNTHETIC_CASES
    for culture, case in zip(contexts, ("A_main_effects_no_interaction", "B_interaction")):
        cells = sa.synthetic_cells(thresholds=cases[case]["thresholds"], context=culture)
        for code, cell in cells.items():
            recs = []
            for i in sorted(cell):
                r = dict(cell[i], study_id=study, model_id=model, synthetic=False, dry_run=False)
                r.update(flags)
                recs.append(r)
            p = root / study / run / model.replace("/", "--") / f"{culture}_{code}_rep1.json"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(recs))
    return root


# ---------------------------------------------------------------------------
# Reference method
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
    same = ref.cluster_swap_pvalue(a, a, q, n_perm=99)
    assert same["p_value"] == 1.0  # every permutation is at least as extreme as zero


def test_whole_cluster_is_resampled_together():
    # Two rows share one question; the bootstrap must keep them together, so with all
    # clusters identical in difference the interval collapses to the point.
    a = [0, 0, 0, 0]
    b = [1, 1, 1, 1]
    r = ref.paired_difference(a, b, ["x", "x", "y", "y"], n_boot=200)
    assert r["n_clusters"] == 2 and r["ci_low"] == r["ci_high"] == 1.0


def test_study1_point_estimates_and_counts_reproduce():
    rep = sa.reproduce_study1(REPO_ROOT / "results")
    for name, pub in sa.PUBLISHED.items():
        assert round(rep[name]["estimate"], 2) == pub["estimate"], name
    assert rep["C3 to C4 changes"] == {"gained": 89, "lost": 113, "wrong_to_other_wrong": 95}
    n = rep["German neutral transitions C2 to C3"]
    assert (n["in"], n["out"], n["in_correct"], n["out_was_correct"], n["in_incorrect"], n["out_was_incorrect"]) \
        == (298, 11, 260, 10, 38, 1)


# ---------------------------------------------------------------------------
# Metrics on hand-computed examples
# ---------------------------------------------------------------------------

def test_metrics_hand_computed():
    cell = {0: rec(0, "anger", "anger"), 1: rec(1, "anger", "joy"), 2: rec(2, "joy", "joy"),
            3: rec(3, "neutral", "neutrality", valid=False)}
    m = sa.condition_metrics(cell)
    assert m["accuracy"] == pytest.approx(0.5)
    assert m["n_invalid"] == 1 and m["n_missing"] == 0
    # recall: anger 1/2, joy 1, neutral 0 (the invalid answer is a false negative of neutral)
    assert m["recall"]["anger"] == 0.5 and m["recall"]["joy"] == 1.0 and m["recall"]["neutral"] == 0.0
    assert m["recall"]["fear"] is None  # no gold support: undefined, left out of the mean
    assert m["balanced_accuracy"] == pytest.approx((0.5 + 1 + 0) / 3)
    # precision: anger 1/1, joy 1/2; neutral predicted 0 times with support 1 -> 0
    assert m["precision"]["anger"] == 1.0 and m["precision"]["joy"] == 0.5 and m["precision"]["neutral"] == 0.0
    f1_anger, f1_joy = 2 * 1 * 0.5 / 1.5, 2 * 0.5 * 1 / 1.5
    assert m["macro_f1"] == pytest.approx((f1_anger + f1_joy + 0) / 3)
    assert m["majority_label"] == "anger" and m["majority_share"] == pytest.approx(0.25)


def test_missing_handling():
    a = {0: rec(0, "joy", "joy"), 1: rec(1, "joy", None, valid=False, tf=True), 2: rec(2, "fear", "joy")}
    b = {0: rec(0, "joy", "fear"), 1: rec(1, "joy", "joy"), 2: rec(2, "fear", "fear")}
    cells = {"s2x": a, "s2b": b}
    comp = sa.contrast(cells, "s2x", "s2b", "complete", **{"n_boot": 50})
    assert comp["n_pairs"] == 2 and comp["n_excluded_missing"] == 1
    assert comp["accuracy_diff"] == pytest.approx(0.0)          # (1 - 1) / 2
    sens = sa.contrast(cells, "s2x", "s2b", "missing_as_incorrect", n_boot=50)
    assert sens["n_pairs"] == 3 and sens["accuracy_diff"] == pytest.approx((1 - 2) / 3)
    m = sa.condition_metrics(a)
    assert m["n_missing"] == 1 and m["accuracy"] == pytest.approx(1 / 3)


def test_transitions_decomposition():
    frm = {0: rec(0, "neutral", "anger"), 1: rec(1, "joy", "joy"), 2: rec(2, "fear", "joy"),
           3: rec(3, "anger", "anger")}
    to = {0: rec(0, "neutral", "neutral"), 1: rec(1, "joy", "neutral"), 2: rec(2, "fear", "sadness"),
          3: rec(3, "anger", "anger")}
    t = sa.transitions(frm, to)
    assert (t["gained"], t["lost"], t["wrong_to_other_wrong"], t["correct_to_correct"]) == (1, 1, 1, 1)
    n = t["per_label"]["neutral"]
    assert (n["in"], n["in_correct"], n["in_incorrect"]) == (2, 1, 1)
    assert t["per_label"]["joy"]["out"] == 2 and t["per_label"]["joy"]["out_was_correct"] == 1


# ---------------------------------------------------------------------------
# Estimators on the synthetic cases
# ---------------------------------------------------------------------------

def test_interaction_and_anchor_estimators():
    a = sa.synthetic_cells(thresholds=sa.SYNTHETIC_CASES["A_main_effects_no_interaction"]["thresholds"])
    b = sa.synthetic_cells(thresholds=sa.SYNTHETIC_CASES["B_interaction"]["thresholds"])
    assert sa.interaction(a, n_boot=200)["accuracy_diff"] == pytest.approx(0.0, abs=1e-12)
    ib = sa.interaction(b, n_boot=200)
    assert ib["accuracy_diff"] == pytest.approx(0.10) and ib["accuracy_ci95_low"] > 0
    assert sa.contrast(a, "s2x", "s2a", n_boot=200)["accuracy_diff"] == pytest.approx(0.15)
    assert sa.contrast(a, "s2b", "s2a", n_boot=200)["accuracy_diff"] == pytest.approx(0.05)
    assert sa.contrast(a, "s2m", "s2b", n_boot=200)["accuracy_diff"] == pytest.approx(0.025)


def test_interaction_keeps_four_conditions_together():
    # An item missing in any one of the four conditions leaves the interaction.
    c = sa.synthetic_cells(thresholds=sa.SYNTHETIC_CASES["B_interaction"]["thresholds"],
                           missing={"s2l": [5, 6]})
    assert sa.interaction(c, n_boot=100)["n_pairs"] == 398


def test_primary_family_is_four_contrasts_bonferroni_over_four():
    assert sa.PRIMARY == (("s2x", "s2b"), ("s2l", "s2b"), ("s2xl", "s2x"), ("s2x", "s2m"))
    assert sa.FAMILY_SIZE == 4
    assert ("s2m", "s2b") in sa.SECONDARY and ("s2m", "s2b") not in sa.PRIMARY
    cells = sa.synthetic_cells(thresholds=sa.SYNTHETIC_CASES["A_main_effects_no_interaction"]["thresholds"])
    r = sa.contrast(cells, "s2x", "s2m", family=4, pvalue=True, **FAST)
    assert r["family_alpha"] == 0.0125 and r["p_bonferroni"] == pytest.approx(min(1, 4 * r["p_value"]))
    assert r["accuracy_ci_family_low"] <= r["accuracy_ci95_low"]


def test_synthetic_validation_all_match(tmp_path):
    rows = sa.validate_synthetic(tmp_path, n_boot=200, n_perm=199)
    assert rows and all(r["match"] for r in rows)


# ---------------------------------------------------------------------------
# Refusals and the full driver
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("flags, message", [
    ({"dry_run": True}, "dry_run"),
    ({"synthetic": True}, "synthetic"),
])
def test_refuses_dry_run_and_synthetic(tmp_path, flags, message):
    write_run(tmp_path, **flags)
    with pytest.raises(sa.AnalysisRefused, match=message):
        sa.load_study2(tmp_path, "S2-2026")


def test_refuses_pilot(tmp_path):
    with pytest.raises(sa.AnalysisRefused, match="pilot"):
        sa.load_study2(tmp_path, "S2-PILOT")
    write_run(tmp_path, study="S2-2026", study_id="S2-PILOT")
    with pytest.raises(sa.AnalysisRefused, match="pilot"):
        sa.load_study2(tmp_path, "S2-2026")


def test_refuses_dryrun_folder(tmp_path):
    write_run(tmp_path / "_dryrun")
    with pytest.raises(sa.AnalysisRefused):
        sa.load_study2(tmp_path / "_dryrun", "S2-2026")


def test_analyse_study_end_to_end_and_reports(tmp_path):
    runs = write_run(tmp_path / "runs")
    out = tmp_path / "analysis"
    report = sa.analyse_study("S2-2026", runs, out, REPO_ROOT / "results", **FAST)
    g = report["groups"][0]
    prim = [r for r in g["primary"] if r["mode"] == "complete"]
    assert {(r["context"], r["contrast"]) for r in prim} == {
        (c, sa.contrast_name(a, b)) for c in ("german", "spanish") for a, b in sa.PRIMARY}
    assert {r["contrast"] for r in g["secondary"]} == {sa.contrast_name(a, b) for a, b in sa.SECONDARY}
    assert len(g["interaction"]) == 2 and g["pooled_exploratory"]
    for name in ("conditions", "primary", "secondary", "interaction", "transitions", "summary"):
        assert (out / (name + (".md" if name == "summary" else ".csv"))).is_file()
    cells = sa.load_study2(runs, "S2-2026")
    written = sr.write_reports(out, out / "reports", None, cells)
    assert len(written) == 16
    text = (out / "reports/test--model/spanish_s2x_vs_s2m.md").read_text()
    assert "Primary family" in text and "Bonferroni-adjusted p" in text
    assert sr.SENTENCE_EXCLUDES in text or sr.SENTENCE_INCLUDES in text
    assert "## Provenance coverage" in text
    sec = (out / "reports/test--model/german_s2m_vs_s2b.md").read_text()
    assert sr.SENTENCE_DESCRIPTIVE in sec and "cluster-swap p" not in sec


def test_figures_from_csv(tmp_path):
    import study2_figures as sf
    runs = write_run(tmp_path / "runs")
    out = tmp_path / "analysis"
    sa.analyse_study("S2-2026", runs, out, REPO_ROOT / "results", **FAST)
    written = sf.make_figures(out)
    assert len(written) == 4 and all(p.stat().st_size > 0 for p in written)


def test_sensitivity_multiplier():
    import study2_sensitivity as ss
    assert ss.multiplier(0.05 / 4) == pytest.approx(2.4977 + 0.8416, abs=1e-3)
    assert ss.mde(0.02, 0.05 / 4) == pytest.approx(0.02 * ss.multiplier(0.0125))
