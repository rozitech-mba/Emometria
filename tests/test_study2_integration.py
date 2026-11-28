"""Integration tests: prompts -> runner -> analysis -> reports -> figures, offline end to end.

The runner is driven in live mode against a scripted fake provider (no network; the
socket guard in conftest.py is active), so the records have the real live format.
"""

import json
import random
from pathlib import Path

import pytest

import build_study2_prompts as builder
import run_study2 as rs
import study2_analysis as sa
import study2_config as s2cfg
import study2_figures as sf
import study2_guard as guard
import study2_report as sr

REPO_ROOT = Path(__file__).resolve().parent.parent
MODEL = "test/integration-model"
LABELS = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]


class ScriptedProvider:
    """Answers with the gold label with a probability that depends on the condition, so that
    contrasts are non-trivial; deterministic per (system prompt, question)."""

    def __init__(self, gold_by_question):
        self.gold = gold_by_question
        self.calls = 0

    def post(self, url, json=None, timeout=None):
        self.calls += 1
        system = json["messages"][0]["content"]
        question = json["messages"][-1]["content"].split("\n\n")[-1]
        rng = random.Random(f"{system}|{question}")
        p = 0.4 + min(len(system), 6000) / 20000
        gold = self.gold[question]
        label = gold if rng.random() < p else LABELS[(LABELS.index(gold) + 1) % 6]
        payload = {"id": f"gen-{self.calls}", "model": MODEL,
                   "choices": [{"message": {"content": label.capitalize()}, "finish_reason": "stop"}],
                   "usage": {"prompt_tokens": 1200, "completion_tokens": 1,
                             "completion_tokens_details": {"reasoning_tokens": 0}}}
        return type("R", (), {"status_code": 200, "text": "", "json": lambda self: payload})()


N_ITEMS = 40


@pytest.fixture(scope="module")
def pipeline(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("integration")
    prompts = tmp / "prompts"
    builder.build(REPO_ROOT / "prompts/study2/decisions.yaml", prompts, provisional=True)
    # A 40-row data folder (the first 40 archived rows of each context), so that every cell is complete.
    data = tmp / "data"
    data.mkdir()
    gold = {}
    for culture in ("german", "spanish"):
        rows = json.loads((REPO_ROOT / f"data/{culture}_eng.json").read_text(encoding="utf-8"))[:N_ITEMS]
        (data / f"{culture}_eng.json").write_text(json.dumps(rows), encoding="utf-8")
        for row in rows:
            gold[row["text_eng"]] = row["emotion_eng"].strip().lower()
    mp = pytest.MonkeyPatch()
    try:
        mp.setattr(rs, "live_problems", lambda *a, **k: [])
        mp.setattr(rs, "load_dotenv", lambda *a, **k: None)
        mp.setitem(s2cfg.MODELS, MODEL, {"provider": "openrouter", "role": "confirmatory",
                                         "decoding": {"temperature": 0, "max_tokens": 16, "extra": {}},
                                         "prices_usd_per_m": {"input": 1.0, "output": 1.0}})
        provider = ScriptedProvider(gold)
        runs = tmp / "runs"
        for rep, codes in ((1, list(s2cfg.CONDITION_CODES)), (2, list(s2cfg.REPLICATE_2_CODES))):
            args = rs.build_parser().parse_args([
                "--study-id", "S2-2026", "--run-id", "run-int", "--model", MODEL, "--provider", "openrouter",
                "--contexts", "german", "spanish", "--conditions", *codes, "--replicate", str(rep),
                "--prompts-dir", str(prompts), "--data-dir", str(data), "--runs-root", str(runs),
                "--mode", "live", "--confirm-live", "--confirm-study", "S2-2026", "--budget-ceiling", "100"])
            args.contexts = [c for c in s2cfg.CONTEXT_ORDER if c in set(args.contexts)]
            assert rs.run(args, client=provider, sleep=lambda s: None,
                          env={"OPENROUTER_API_KEY": "sk-or-v1-x" * 3}, out=lambda *a: None) == rs.EXIT_OK
        out = tmp / "analysis"
        report = sa.analyse_study("S2-2026", runs, out, REPO_ROOT / "results", data, n_boot=300, n_perm=299)
        yield {"tmp": tmp, "runs": runs, "out": out, "report": report, "provider": provider, "prompts": prompts,
               "data": data}
    finally:
        mp.undo()


def test_volumes(pipeline):
    # 40 items x (7 rep-1 codes + 4 rep-2 codes) x 2 contexts
    assert pipeline["provider"].calls == N_ITEMS * 11 * 2
    d = pipeline["runs"] / "S2-2026/run-int" / rs.model_subdir(MODEL)
    assert len(list(d.glob("*_rep1.json"))) == 14 and len(list(d.glob("*_rep2.json"))) == 8


def test_records_carry_prompt_hashes_of_the_built_files(pipeline):
    manifest = json.loads((pipeline["prompts"] / "PROMPT_MANIFEST.json").read_text())
    d = pipeline["runs"] / "S2-2026/run-int" / rs.model_subdir(MODEL)
    recs = json.loads((d / "spanish_s2m_rep1.json").read_text())
    assert {r["prompt_sha256"] for r in recs} == {manifest["contexts"]["spanish"]["files"]["s2m"]["sha256"]}
    assert manifest["contexts"]["spanish"]["s2m_donor"] == "german"


def test_analysis_covers_the_registered_plan(pipeline):
    g = pipeline["report"]["groups"][0]
    prim = {(r["context"], r["contrast"]) for r in g["primary"] if r["mode"] == "complete"}
    assert prim == {(c, sa.contrast_name(a, b)) for c in ("german", "spanish") for a, b in sa.PRIMARY}
    assert all(r["p_bonferroni"] == pytest.approx(min(1, 4 * r["p_value"]))
               for r in g["primary"] if r["mode"] == "complete")
    assert {r["contrast"] for r in g["secondary"]} == {sa.contrast_name(a, b) for a, b in sa.SECONDARY}
    assert len(g["interaction"]) == 2 and len(g["stability"]) == 8
    assert all(s["n_pairs"] == N_ITEMS for s in g["stability"])
    assert g["role"] == "confirmatory"
    assert g["drift"] == []  # the test model is not a Study 1 model string


def test_reports_and_figures(pipeline):
    pm = json.loads((pipeline["prompts"] / "PROMPT_MANIFEST.json").read_text())
    cells = sa.load_study2(pipeline["runs"], "S2-2026")
    written = sr.write_reports(pipeline["out"], pipeline["out"] / "reports", pm, cells)
    assert len(written) == 16
    text = (pipeline["out"] / "reports" / rs.model_subdir(MODEL) / "german_s2x_vs_s2m.md").read_text()
    assert pm["contexts"]["german"]["files"]["s2m"]["sha256"] in text
    assert "## Stability" in text and "| s2x |" in text  # s2x has replicate 2; s2m does not
    assert "| provider_response_id | 100.00 |" in text
    assert len(sf.make_figures(pipeline["out"])) == 4


def test_offline_dry_run_is_refused_by_the_analysis(pipeline, tmp_path):
    args = rs.build_parser().parse_args([
        "--study-id", "S2-2026", "--run-id", "run-dry", "--model", MODEL, "--provider", "openrouter",
        "--contexts", "german", "--prompts-dir", str(pipeline["prompts"]), "--max-items", "3",
        "--runs-root", str(tmp_path)])
    assert rs.run(args, out=lambda *a: None) == rs.EXIT_OK
    with pytest.raises(sa.AnalysisRefused):
        sa.load_study2(tmp_path / "_dryrun", "S2-2026")
    assert not (tmp_path / "S2-2026").exists()


def test_archive_unchanged_after_the_pipeline(pipeline):
    assert guard.verify_study1_manifest(REPO_ROOT) == []


def test_a_partial_run_is_refused_by_the_missing_gate(pipeline, tmp_path, monkeypatch):
    """A 5-item run on the real 400-row data leaves 395 missing items and no resume pass: the analysis
    refuses (PI ruling on Codex finding 7). A run on another data file is refused on its data hash."""
    with pytest.raises(sa.AnalysisRefused, match="does not match the data hash"):
        sa.analyse_study("S2-2026", pipeline["runs"], tmp_path / "x", REPO_ROOT / "results", n_boot=50, n_perm=49)
    monkeypatch.setattr(rs, "live_problems", lambda *a, **k: [])
    monkeypatch.setitem(s2cfg.MODELS, MODEL, {"provider": "openrouter", "role": "confirmatory",
                                              "decoding": {"temperature": 0, "max_tokens": 16, "extra": {}}})
    gold = {r["text_eng"]: r["emotion_eng"].strip().lower()
            for r in json.loads((REPO_ROOT / "data/german_eng.json").read_text(encoding="utf-8"))}
    args = rs.build_parser().parse_args([
        "--study-id", "S2-2026", "--run-id", "run-part", "--model", MODEL, "--provider", "openrouter",
        "--contexts", "german", "--conditions", "s2b", "--prompts-dir", str(pipeline["prompts"]),
        "--max-items", "5", "--runs-root", str(tmp_path / "runs"), "--mode", "live", "--confirm-live",
        "--confirm-study", "S2-2026", "--budget-ceiling", "100"])
    assert rs.run(args, client=ScriptedProvider(gold), sleep=lambda s: None,
                  env={"OPENROUTER_API_KEY": "sk-or-v1-x" * 3}, out=lambda *a: None) == rs.EXIT_OK
    with pytest.raises(sa.AnalysisRefused, match="395 missing items of 400"):
        sa.analyse_study("S2-2026", tmp_path / "runs", tmp_path / "y", REPO_ROOT / "results", n_boot=50, n_perm=49)
