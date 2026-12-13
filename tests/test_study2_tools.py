"""Tests for the post-collection tools: run report, result notes and the independent-check package."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))

import build_independent_check as bic  # noqa: E402
import study2_result_notes as notes  # noqa: E402
import study2_run_report as rr  # noqa: E402

FAKE_KEY = "sk-ant-api03-" + "Z" * 40


def rec(i, valid=True, finish="end_turn", tf=False, retries=0):
    return {"index": i, "valid": valid, "transport_failure": tf, "finish_reason": finish, "retry_count": retries,
            "usage": {"input_tokens": 100, "output_tokens": 5}}


def test_cell_row_separates_invalid_on_the_limit_from_other_invalid():
    recs = [rec(i) for i in range(395)] + [rec(395, False, "max_tokens"), rec(396, False, "max_tokens"),
                                            rec(397, False, "end_turn"), rec(398, False, "length"),
                                            rec(399, True, "max_tokens", retries=2)]
    row = rr.cell_row(recs, "anthropic", {"input": 3.0, "output": 15.0})
    assert row["invalid"] == 4 and row["invalid_on_limit"] == 3
    assert row["length_stops"] == 4  # a valid reply can also end on the limit; counted, not invalid
    assert row["valid"] == 396 and row["missing"] == 0 and row["retries"] == 2
    assert abs(row["cost"] - 400 * (100 * 3.0 + 5 * 15.0) / 1e6) < 1e-12


def test_cell_row_counts_transport_failures_as_missing():
    recs = [rec(i) for i in range(399)] + [rec(399, False, None, tf=True)]
    row = rr.cell_row(recs, "openrouter", {"input": 1.0, "output": 1.0})
    assert row["transport_failures"] == 1 and row["missing"] == 1 and row["invalid"] == 0


def test_share_formatting():
    assert rr.share(0, 0) == "-" and rr.share(3, 4) == "75%"


def test_redaction_scan_finds_keys_and_env_values_without_returning_them(tmp_path, monkeypatch):
    monkeypatch.setattr(bic, "REPO_ROOT", tmp_path)
    a = tmp_path / "a.json"
    a.write_text(json.dumps({"h": f"Bearer {'x' * 30}"}))      # each kind in its own file (Codex review of 1.1.0)
    k = tmp_path / "k.json"
    k.write_text(json.dumps({"k": FAKE_KEY}))
    b = tmp_path / "b.txt"
    b.write_text("plain secretvalue-0123456789abcdef text")
    c = tmp_path / "c.txt"
    c.write_text("nothing here: claude-sonnet-4-6, max_tokens 16")
    hits = bic.scan([a, k, b, c], ["secretvalue-0123456789abcdef"])
    paths = {h[0] for h in hits}
    assert paths == {"a.json", "k.json", "b.txt"}
    assert all(FAKE_KEY not in kind and "secretvalue" not in kind for _, kind in hits)


def test_env_secrets_reads_only_key_values(tmp_path):
    env = tmp_path / ".env"
    env.write_text("# comment\nANTHROPIC_API_KEY=" + "a" * 20 + "\nOTHER=1234567890123456789\nSHORT_KEY=abc\n")
    assert bic.env_secrets(env) == ["a" * 20]


def test_package_is_deterministic_and_lists_every_file(tmp_path, monkeypatch):
    for sub in ("study2_runs/S2-T/run-1", "analysis_study2/S2-T"):
        (tmp_path / sub).mkdir(parents=True)
    (tmp_path / "study2_runs/S2-T/run-1/x.json").write_text("[1, 2]")
    (tmp_path / "study2_runs/S2-T/run-1/run_manifest.json").write_text("{}")
    (tmp_path / "analysis_study2/S2-T/summary.md").write_text("# s")
    (tmp_path / "analysis_study2/S2-T/results.json").write_text("{}")
    monkeypatch.setattr(bic, "REPO_ROOT", tmp_path)
    d1, hits, n = bic.build("S2-T", tmp_path / "out1")
    d2, _, _ = bic.build("S2-T", tmp_path / "out2")
    assert not hits and n == 4
    assert d1.read_bytes() == d2.read_bytes()
    with zipfile.ZipFile(d1) as z:
        names = z.namelist()
        sums = z.read("SHA256SUMS.txt").decode()
        members = {n: z.read(n) for n in names if n != "SHA256SUMS.txt"}
    assert "study2_runs/S2-T/run-1/x.json" in names and "analysis_study2/S2-T/summary.md" in names
    # Every member is listed once, under its own name, with the digest of its own bytes (Codex review of 1.1.0).
    listed = dict(reversed(line.split("  ", 1)) for line in sums.splitlines())
    assert sorted(listed) == sorted(members) and len(sums.splitlines()) == len(members) == 4
    assert all(hashlib.sha256(members[n]).hexdigest() == listed[n] for n in members)


def test_package_refused_on_a_hit(tmp_path, monkeypatch):
    (tmp_path / "study2_runs/S2-T").mkdir(parents=True)
    (tmp_path / "analysis_study2/S2-T").mkdir(parents=True)
    (tmp_path / "study2_runs/S2-T/log.txt").write_text(FAKE_KEY)
    (tmp_path / "study2_runs/S2-T/run-1").mkdir()
    (tmp_path / "study2_runs/S2-T/run-1/run_manifest.json").write_text("{}")
    (tmp_path / "analysis_study2/S2-T/results.json").write_text("{}")
    monkeypatch.setattr(bic, "REPO_ROOT", tmp_path)
    dest, hits, _ = bic.build("S2-T", tmp_path / "out")
    assert dest is None and hits and not (tmp_path / "out").exists()


def test_result_notes_mark_low_validity_and_the_deviation(tmp_path, monkeypatch):
    def cond(ctx, code, inv):
        return {"context": ctx, "condition": code, "replicate": 1, "n_expected": 400, "n_recorded": 400,
                "n_invalid": inv}
    row = {"mode": "complete", "context": "arabic", "contrast": "s2x - s2m", "estimand": "secondary",
           "accuracy_diff": 0.05, "accuracy_ci95_low": 0.01, "accuracy_ci95_high": 0.09}
    res = {"groups": [{"model_id": "claude-sonnet-5-5", "role": "generalisation",
                       "conditions": [cond("arabic", "s2x", 0), cond("arabic", "s2m", 80)],
                       "primary": [], "secondary": [row], "drift": []}]}
    out = tmp_path / "analysis_study2" / "S2-T"
    out.mkdir(parents=True)
    (out / "results.json").write_text(json.dumps(res))
    monkeypatch.setattr(notes, "REPO_ROOT", tmp_path)
    text = notes.build("S2-T")
    line = [l for l in text.splitlines() if l.startswith("| arabic | secondary | s2x - s2m")][0]
    assert "100.00%" in line and "80.00%*" in line and "2026-11-30 (PI)" in line
    assert "arabic s2m rep1 80.00%" in text


# Exploratory valid-pairs table (Checkpoint 3 reply, item B)
import study2_valid_pairs as vp  # noqa: E402


def _cell(preds, golds, questions):
    out = {}
    for i, (p, g, q) in enumerate(zip(preds, golds, questions)):
        valid = p in ("anger", "fear", "sadness", "joy", "guilt", "neutral")
        out[i] = {"index": i, "question": q, "gold_emotion": g, "predicted_emotion": p if valid else None,
                  "valid": valid, "transport_failure": False}
    return out


def test_valid_pairs_drop_items_invalid_in_either_condition_and_match_hand_values():
    n = 12
    golds = ["joy"] * n
    qs = [f"q{i}" for i in range(n)]
    # s2x: 9 correct, 1 wrong, 2 invalid (items 10, 11); s2m: 4 correct, 4 wrong, 4 invalid (items 0 to 3)
    x = _cell(["joy"] * 9 + ["anger"] + ["xx", "yy"], golds, qs)
    m = _cell(["zz"] * 4 + ["joy"] * 4 + ["anger"] * 4, golds, qs)
    cells = {"s2x": x, "s2m": m}
    kept = vp.both_valid(cells, "s2x", "s2m")
    assert sorted(kept["s2x"]) == sorted(kept["s2m"]) == list(range(4, 10))
    items = {i: (q, "joy") for i, q in enumerate(qs)}
    rows = vp.group_rows({"german": cells}, "generalisation", {"german": items},
                         {("m", "german", "s2x - s2m"): {"accuracy_diff": "0.0833333", "n_pairs": "12"}}, "m",
                         n_boot=200)
    r = [r for r in rows if r["contrast"] == "s2x - s2m"][0]
    # valid pairs 4..9: s2x correct on 4..8 (5 of 6, item 9 is anger), s2m correct on 4..7 (4 of 6)
    assert r["n_valid_pairs"] == 6
    assert abs(r["accuracy_diff_valid_pairs"] - (5 / 6 - 4 / 6)) < 1e-12
    assert r["family"] == "secondary" and r["estimand"].startswith("primary contrast on a generalisation")
    assert abs(r["change_pp"] - 100 * (1 / 6 - 0.0833333)) < 1e-6
    assert r["accuracy_ci95_low_valid_pairs"] <= r["accuracy_diff_valid_pairs"] <= r["accuracy_ci95_high_valid_pairs"]


def test_valid_pairs_family_labels_follow_role_and_context():
    conf = vp.contrasts_for("german", "confirmatory")
    assert [c[2] for c in conf[:4]] == ["primary family"] * 4 and all(c[2] == "secondary" for c in conf[4:])
    usa = vp.contrasts_for("english", "confirmatory")
    assert usa[0][:3] == ("s2x", "s2b", "secondary")
    assert all(c[2] == "secondary" for c in vp.contrasts_for("german", "continuity"))


def test_valid_pairs_outputs_are_headed_exploratory(tmp_path, monkeypatch):
    md = vp.markdown([], "S2-T")
    assert md.startswith("# Exploratory, not registered")
    # The CSV is headed as well, on its first line (Codex review of 1.1.0).
    monkeypatch.setattr(vp, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(vp, "run", lambda study_id: [])
    (tmp_path / "analysis_study2" / "S2-T").mkdir(parents=True)
    assert vp.main(["--study-id", "S2-T"]) == 0
    first = (tmp_path / "analysis_study2" / "S2-T" / "exploratory_valid_pairs.csv").read_text().splitlines()[0]
    assert first.startswith("# Exploratory, not registered")


# Run report tool, Study 2b path (W1_005)
import study2b_guard as s2b_guard  # noqa: E402


def _s2b_run(root, model="claude-fable-5-2", arm="high", decoding=None, invalid_on_limit=3, other_invalid=2):
    """One synthetic S2B-2026 run with one full cell (german s2x, replicate 1, 400 items)."""
    cfg = s2b_guard.model_config("S2B-2026", model, arm)
    dec = decoding or s2b_guard.decoding_for("S2B-2026", cfg, s2b_guard.frozen_output_limits()[model])
    pm = json.loads((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_text())
    sha = pm["contexts"]["german"]["files"]["s2x"]["sha256"]
    run = root / "S2B-2026" / f"run-x-{arm}"
    (run / "m").mkdir(parents=True)
    (run / "events.jsonl").write_text("")
    (run / "run_manifest.json").write_text(json.dumps({
        "study_id": "S2B-2026", "run_id": run.name, "model_id": model, "arm": arm, "role": "confirmatory",
        "running_cost_usd": 0.0, "invocations": [
            {"started_utc": "2026-11-30T13:00:00Z", "ended_utc": "2026-11-30T14:00:00Z", "state": "finished",
             "args_redacted": {"budget_ceiling": 100.0, "replicate": 1}},
            {"started_utc": "2026-11-30T15:00:00Z", "ended_utc": "2026-11-30T16:00:00Z", "state": "finished",
             "args_redacted": {"budget_ceiling": 150.0, "replicate": 2}}]}))
    recs = []
    for i in range(400):
        bad_limit, bad_other = i < invalid_on_limit, invalid_on_limit <= i < invalid_on_limit + other_invalid
        recs.append({"index": i, "culture_key": "german", "condition_code": "s2x", "replicate": 1,
                     "valid": not (bad_limit or bad_other), "transport_failure": False,
                     "finish_reason": "max_tokens" if bad_limit else "end_turn", "retry_count": 0,
                     "usage": {"input_tokens": 100, "output_tokens": 5}, "prompt_sha256": sha, "decoding": dec,
                     "model_id": model, "study_id": "S2B-2026", "dry_run": False, "synthetic": False,
                     "provider_model_string": model, "code_revision": "abc", "raw_response_text":
                     "x" * 50 if bad_limit else ("disgust" if bad_other else "joy")})
    (run / "m" / "german_s2x_rep1.json").write_text(json.dumps(recs))
    return run


def test_run_report_tool_handles_a_study2b_run(tmp_path):
    _s2b_run(tmp_path)
    report, table, problems = rr.build("S2B-2026", tmp_path)
    assert sum(len(v) for v in problems.values()) == 0, problems
    assert table.startswith("# Study 2b: invalid replies per run (model and arm)")
    assert "## claude-fable-5-2, arm High (confirmatory)" in table
    assert "Total: 5 invalid of 400 replies (1.25%); 3 of them ended on the output limit (60%)." in table
    assert "| german | s2x | 5 | - | 5 | 3 | 60% |" in table
    assert "- 2 x finish reason `end_turn`: `disgust`" in table
    assert "| 100 / 100/150 |" in report   # ceiling as set (first invocation) / as applied


def test_run_report_tool_flags_a_study2b_decoding_that_is_not_the_frozen_one(tmp_path):
    cfg = s2b_guard.model_config("S2B-2026", "claude-fable-5-2", "high")
    wrong = s2b_guard.decoding_for("S2B-2026", cfg, 4096)       # frozen limit is 2048
    _s2b_run(tmp_path, decoding=wrong)
    _, _, problems = rr.build("S2B-2026", tmp_path)
    assert any("decoding" in p for v in problems.values() for p in v)


def test_run_report_tool_writes_no_study2b_run_report(tmp_path):
    _s2b_run(tmp_path)
    assert rr.main(["--study-id", "S2B-2026", "--runs-root", str(tmp_path), "--report", str(tmp_path / "r.md"),
                    "--invalid-table", str(tmp_path / "t.md")]) == 2
    assert not (tmp_path / "r.md").exists() and not (tmp_path / "t.md").exists()


# Codex review of 1.1.0, section 1: no success on missing inputs
def test_run_report_refuses_an_empty_records_root(tmp_path):
    (tmp_path / "S2B-2026").mkdir()
    with pytest.raises(ValueError):
        rr.build("S2B-2026", tmp_path)
    assert rr.main(["--study-id", "S2B-2026", "--runs-root", str(tmp_path),
                    "--invalid-table", str(tmp_path / "t.md")]) == 1
    assert not (tmp_path / "t.md").exists()


def test_run_report_reports_a_planned_cell_without_records(tmp_path):
    run = _s2b_run(tmp_path)
    man = json.loads((run / "run_manifest.json").read_text())
    man["cells"] = {"german|s2x|rep1": {}, "german|s2b|rep1": {}}
    (run / "run_manifest.json").write_text(json.dumps(man))
    _, _, problems = rr.build("S2B-2026", tmp_path)
    assert any("german|s2b|rep1: planned in the run manifest" in p for v in problems.values() for p in v)


def test_package_refused_without_records_or_analysis(tmp_path, monkeypatch):
    monkeypatch.setattr(bic, "REPO_ROOT", tmp_path)
    (tmp_path / "analysis_study2/S2-T").mkdir(parents=True)
    (tmp_path / "analysis_study2/S2-T/results.json").write_text("{}")
    with pytest.raises(ValueError):
        bic.build("S2-T", tmp_path / "out")
    (tmp_path / "study2_runs/S2-T/run-1").mkdir(parents=True)
    (tmp_path / "study2_runs/S2-T/run-1/run_manifest.json").write_text("{}")
    (tmp_path / "analysis_study2/S2-T/results.json").unlink()
    with pytest.raises(ValueError):
        bic.build("S2-T", tmp_path / "out")
    assert not (tmp_path / "out").exists()


# Codex review of 1.1.0, section 1: the packaging tools
import build_public_package as bpp  # noqa: E402
import build_results_zip as brz  # noqa: E402


def _private_zip(path, home):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("study2_runs/S2-T/run-1/run_manifest.json", f'{{"data_dir": "{home}/x/data"}}')
        z.writestr("study2_runs/S2-T/run-1/m/german_s2x_rep1.json", "[]")
        z.writestr("SHA256SUMS.txt", "abc  study2_runs/S2-T/run-1/run_manifest.json\n")
    return path


def test_public_copy_refused_when_another_home_path_remains(tmp_path):
    priv = _private_zip(tmp_path / "p.zip", "/Users/collector")
    (tmp_path / "out.zip").write_bytes(b"previous")
    with pytest.raises(ValueError):
        bpp.build(priv, tmp_path / "out.zip", "/Users/builder")       # the builder's home, not the collector's
    assert (tmp_path / "out.zip").read_bytes() == b"previous"            # destination untouched
    r = bpp.build(priv, tmp_path / "out.zip", "/Users/collector")
    assert r["redacted_files"] == 1
    with zipfile.ZipFile(tmp_path / "out.zip") as z:
        assert b"/Users/" not in z.read("study2_runs/S2-T/run-1/run_manifest.json")
        assert "SHA256SUMS_private.txt" in z.namelist()


def test_residual_home_paths_of_any_user_are_found():
    assert bpp.residual_home_paths({"a": b"/Users/x/y", "b": b"/home/x/y", "c": b"C:\\Users\\x\\y",
                                    "d": b"~/y and /usr/lib"}) == ["a", "b", "c"]


def test_results_zip_checks_every_input_before_writing(tmp_path):
    repo = tmp_path / "repo"
    names = [f"results/m/c{i}_condition1.json" for i in range(72)]
    for n in names:
        (repo / n).parent.mkdir(parents=True, exist_ok=True)
        (repo / n).write_text(n)
    import hashlib
    files = {n: hashlib.sha256(n.encode()).hexdigest() for n in names}
    files[names[-1]] = "0" * 64                                          # the last file does not match
    (repo / "study1_manifest.json").write_text(json.dumps({"files": files}))
    (tmp_path / "results.zip").write_bytes(b"previous")
    with pytest.raises(ValueError):
        brz.build(tmp_path / "results.zip", repo)
    assert (tmp_path / "results.zip").read_bytes() == b"previous"
    assert not list(tmp_path.glob("*.partial"))

