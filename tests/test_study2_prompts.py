"""W2 tests: sentence partition, audit, builder, s2m rotation, pilot set. No network."""

import json
import shutil
from pathlib import Path

import pytest
import yaml

import build_study2_prompts as builder
import prompt_audit as pa
from study2_config import S2M_DONOR

REPO_ROOT = Path(__file__).resolve().parent.parent
SYNTH = REPO_ROOT / "prompts" / "study2" / "_synthetic"
VALID = {"anger", "fear", "sadness", "joy", "guilt", "neutral"}


# ---------------------------------------------------------------------------
# Package-local fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def synthetic_decisions(tmp_path):
    """A copy of the synthetic decisions file and its fictional profiles in a temporary root."""
    root = tmp_path / "root"
    (root / "prompts/study2/_synthetic").mkdir(parents=True)
    for p in SYNTH.glob("*_uncited.txt"):
        shutil.copyfile(p, root / "prompts/study2/_synthetic" / p.name)
    d = root / "decisions.yaml"
    shutil.copyfile(SYNTH / "decisions_synthetic.yaml", d)
    return root, d


@pytest.fixture(scope="module")
def provisional_build(tmp_path_factory):
    """Provisional build of the real proposed partition (for template and rotation checks)."""
    out = tmp_path_factory.mktemp("provisional")
    m = builder.build(REPO_ROOT / "prompts/study2/decisions.yaml", out, provisional=True)
    return out, m


def blocks(path: Path) -> list:
    return path.read_text(encoding="utf-8").split("\n\n")


# ---------------------------------------------------------------------------
# Splitting and ids
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("culture", list(pa.CONTEXTS))
def test_split_is_stable_and_reconstructs(culture):
    prefix, cc = pa.CONTEXTS[culture]
    text = (REPO_ROOT / "prompts" / f"{prefix}_uncited.txt").read_text(encoding="utf-8")
    a, b = pa.split_units(text, cc), pa.split_units(text, cc)
    assert a == b
    assert pa.join_units(a) == text.strip()
    assert [u["id"] for u in a] == [f"{cc}-{i:02d}" for i in range(1, len(a) + 1)]
    assert sum(u["kind"] == "heading" for u in a) == 5


def test_split_handles_abbreviations_and_quotes():
    s = pa.split_sentences('Phrases (e.g., inshallah) matter. "How do I feel?" is the frame. Next one.')
    assert s == ["Phrases (e.g., inshallah) matter.", '"How do I feel?" is the frame.', "Next one."]


# ---------------------------------------------------------------------------
# Detector
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("sentence, tag", [
    ("Freedonia shows 40% neutral labels.", "cues/numeric"),
    ("When in doubt, Freedonian norms may favour neutral.", "cues/directive"),
    ("Annotators in the benchmark rarely chose joy for these items.", "cues/benchmark_reference"),
])
def test_each_cue_class_detected(sentence, tag):
    units = pa.audit_text("Opening sentence here.\n\n" + sentence, "ZZ")
    assert units[-1]["auto_tag"] == tag


def test_mixed_for_crafted_sentence():
    units = pa.audit_text("Opening.\n\nFreedonia shows 30% anger in the dataset, reflecting strong norms of order.", "ZZ")
    assert units[-1]["auto_tag"] == "mixed"


def test_known_numeric_cues_are_candidates():
    """The known numbers are a check on the detector, not its definition."""
    expected = {"german": "87%", "arabic": "58%", "amharic": "29.5%", "hindi": "57%", "spanish": "48%"}
    for culture, number in expected.items():
        prefix, cc = pa.CONTEXTS[culture]
        res = pa.audit_file(REPO_ROOT / "prompts" / f"{prefix}_uncited.txt", cc)
        hits = [u for u in res["units"] if number in u["text"]]
        assert hits and all(u["auto_tag"] in ("cues/numeric", "mixed") for u in hits), culture
    de = pa.audit_file(REPO_ROOT / "prompts/germany_uncited.txt", "DE")["units"]
    assert any(u["auto_tag"] == "cues/directive" and "favour neutral" in u["text"] for u in de)


# ---------------------------------------------------------------------------
# Unit list and proposals
# ---------------------------------------------------------------------------

def test_sentences_json_reveals_no_proposal():
    data = json.loads((REPO_ROOT / "prompts/study2/SENTENCES.json").read_text(encoding="utf-8"))
    assert data == pa.sentences_unit_list()  # committed file is current
    for u in data["units"]:
        assert set(u) == {"id", "context", "text", "position"}
    # Everything except the verbatim profile text ("mixed feelings" occurs in the USA profile).
    text = json.dumps({**data, "units": [{k: v for k, v in u.items() if k != "text"} for u in data["units"]]})
    for word in ("auto_tag", "wrapper/", "cues/", "mixed", "confidence", "reason", "s2a_text"):
        assert word not in text


def test_decisions_are_approved_as_the_pi_decided():
    d = yaml.safe_load((REPO_ROOT / "prompts/study2/decisions.yaml").read_text(encoding="utf-8"))
    assert set(d["contexts"]) == set(pa.CONTEXTS)
    rows = {}
    for culture, ctx in d["contexts"].items():
        assert ctx["status"] == "approved" and ctx["decided_by"] == "PI" and ctx["date"] == "2026-11-28"
        for r in ctx["sentences"]:
            assert r["tag"] in pa.TAGS and "auto_tag" in r
            if r["tag"] == "mixed":
                assert r["resolution"]["action"] in ("assign", "split", "remove")
            rows[r["id"]] = r
        pa.final_units(ctx["sentences"])
    assert rows["ET-43"]["tag"] == "content" and rows["MX-14"]["tag"] == "content"
    assert "resolution" not in rows["MX-14"]  # whole sentence, no split
    cues = {c: [u["id"] for u in pa.cue_package(v["sentences"])] for c, v in d["contexts"].items()}
    assert cues == {"english": [], "german": ["DE-36", "DE-37", "DE-42b", "DE-43"], "arabic": ["AE-38", "AE-41b"],
                    "amharic": ["ET-09", "ET-39", "ET-42b"], "hindi": ["IN-36", "IN-41b"], "spanish": ["MX-38"]}


def test_decisions_are_reproducible_from_audit_review_and_approval():
    audits = {c: pa.audit_file(REPO_ROOT / "prompts" / f"{p}_uncited.txt", cc)
              for c, (p, cc) in pa.CONTEXTS.items()}
    approval = yaml.safe_load((REPO_ROOT / "prompts/study2/approval_cp1.yaml").read_text(encoding="utf-8"))
    decisions = pa.approve(pa.propose(audits, pa.load_review(REPO_ROOT / "prompts/study2/review.yaml")), approval)
    committed = yaml.safe_load((REPO_ROOT / "prompts/study2/decisions.yaml").read_text(encoding="utf-8"))
    assert decisions == committed
    report = (REPO_ROOT / "prompts/study2/CANDIDATES_REPORT.md").read_text(encoding="utf-8")
    assert pa.candidates_report(decisions) == report


def test_rule_texts_follow_protocol_1_2():
    """Codex findings 3 and 5: the recorded bridge rule names s2m; the line is protocol 1.2 Section 3.2."""
    d = yaml.safe_load((REPO_ROOT / "prompts/study2/decisions.yaml").read_text(encoding="utf-8"))
    report = (REPO_ROOT / "prompts/study2/CANDIDATES_REPORT.md").read_text(encoding="utf-8")
    manifest = json.loads((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_text(encoding="utf-8"))
    for rules in (d["rules"], manifest["rules"]):
        assert "(s2x, s2l, s2xl, s2m)" in rules["bridge"] and "(s2a, s2b)" in rules["bridge"]
    assert "(a) it states or compares how often a label" in d["rules"]["line_drawn"]
    assert "addresses the classification task" not in d["rules"]["line_drawn"]
    assert "(s2x, s2l, s2xl, s2m)" in report and "(a) it states or compares" in report
    assert "nothing is built from it until the PI approves" not in report  # finding 2: corrected statement
    assert "superseded by the build from the approved" in report


def test_boundary_sentences_are_current_and_complete():
    d = yaml.safe_load((REPO_ROOT / "prompts/study2/decisions.yaml").read_text(encoding="utf-8"))
    notes_path = REPO_ROOT / "docs/review/agreement_boundary_notes.json"
    notes = json.loads(notes_path.read_text()) if notes_path.is_file() else {}
    text = (REPO_ROOT / "prompts/study2/BOUNDARY_SENTENCES.md").read_text(encoding="utf-8")
    assert pa.boundary_markdown(d, notes) == text
    for uid in ("ET-43", "MX-14", "US-14", "DE-27", "ET-25", "IN-37"):
        assert f"| {uid} |" in text
    manifest = json.loads((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["records"]["BOUNDARY_SENTENCES.md"]["sha256"] == builder.sha256_bytes(text.encode("utf-8"))


def test_cue_dose(tmp_path):
    text = builder.cue_dose(REPO_ROOT / "prompts/study2/decisions.yaml", token_counter=lambda t: len(t.split()))
    assert "| german | 4 | 1 | 3 | 0 | DE-36, DE-37, DE-42b, DE-43 |" in text
    assert "| english | 0 | 0 | 0 | 0 | none |" in text
    committed = (REPO_ROOT / "prompts/study2/CUE_DOSE.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("| german"):
            assert line.rsplit("|", 2)[0] in committed  # everything but the counted column matches


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def test_builder_refuses_unapproved(tmp_path, synthetic_decisions):
    root, d = synthetic_decisions
    data = yaml.safe_load(d.read_text())
    for ctx in data["contexts"].values():
        ctx["status"] = "proposed"
    d.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    out = tmp_path / "out"
    with pytest.raises(builder.BuildRefused):
        builder.build(d, out, source_root=root)
    assert not out.exists()  # nothing written
    data["contexts"]["freedonia"]["status"] = "approved"
    d.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    m = builder.build(d, out, source_root=root)
    assert m["_status_code"] == 2
    assert m["contexts"]["ruritania"]["built_conditions"] == []
    assert not list(out.glob("ruritania_*"))
    # s2m needs the donor approved too.
    assert "s2m" not in m["contexts"]["freedonia"]["built_conditions"]
    assert "not approved" in m["contexts"]["freedonia"]["not_built"]["s2m"]


def test_builder_refuses_protected_out_dirs(tmp_path):
    d = REPO_ROOT / "prompts/study2/decisions.yaml"
    with pytest.raises(builder.BuildRefused):
        builder.build(d, REPO_ROOT / "prompts", provisional=True)
    with pytest.raises(builder.BuildRefused):
        builder.build(d, REPO_ROOT / "prompts/study2", provisional=True)
    with pytest.raises(builder.BuildRefused):  # Codex finding 2: nothing below prompts/study2/ either
        builder.build(d, REPO_ROOT / "prompts/study2/provisional", provisional=True)
    assert not (REPO_ROOT / "prompts/study2/provisional").exists()


def test_builder_refuses_changed_source(tmp_path, synthetic_decisions):
    root, d = synthetic_decisions
    f = root / "prompts/study2/_synthetic/freedonia_uncited.txt"
    f.write_text(f.read_text() + " Extra.")
    with pytest.raises(builder.BuildRefused):
        builder.build(d, tmp_path / "out", source_root=root)


def test_slot_order_and_byte_exact_s2h(tmp_path, synthetic_decisions):
    root, d = synthetic_decisions
    out = tmp_path / "out"
    m = builder.build(d, out, source_root=root)
    xl = (out / "freedonia_s2xl.txt").read_text()
    order = ["You are an emotion classification system with expertise",   # wrapper opening
             "When making your prediction",                                # bridge (open)
             "**Display rules.**", "**Appraisal patterns.**",             # content
             "Freedonia shows 61% neutral labels", "When in doubt",        # cues
             "Use this cultural knowledge"]                                # bridge (close)
    positions = [xl.index(s) for s in order]
    assert positions == sorted(positions)
    assert (out / "freedonia_s2h.txt").read_bytes() == (root / "prompts/study2/_synthetic/freedonia_uncited.txt").read_bytes()
    a = (out / "freedonia_s2a.txt").read_text()
    assert a == ("You are an emotion classification system. Your task is to select the single most likely "
                 "emotion from a fixed set: joy, fear, sadness, anger, guilt, or neutral.")
    b = (out / "freedonia_s2b.txt").read_text()
    assert "Freedonia" in b and "When making your prediction" not in b and "Use this cultural" not in b
    files = m["contexts"]["freedonia"]["files"]
    assert set(files) == {"s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h"}
    assert files["s2l"]["sentence_ids"] == ["ZF-01", "ZF-02", "ZF-03", "ZF-04", "ZF-10", "ZF-12", "ZF-11"]


def test_bridges_only_around_a_filled_slot(tmp_path, synthetic_decisions):
    """Codex finding 4: an empty content slot gives s2x no bridges."""
    root, d = synthetic_decisions
    data = yaml.safe_load(d.read_text())
    for r in data["contexts"]["ruritania"]["sentences"]:
        if r["tag"] == "content":
            r["tag"] = "cues/numeric"
    d.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    out = tmp_path / "out"
    builder.build(d, out, source_root=root)
    x = (out / "ruritania_s2x.txt").read_text()
    assert "When making your prediction" not in x and "Use this cultural knowledge" not in x
    assert x == (out / "ruritania_s2b.txt").read_text()
    assert "When making your prediction" in (out / "ruritania_s2l.txt").read_text()


def test_post_build_audit(tmp_path, synthetic_decisions):
    root, d = synthetic_decisions
    data = yaml.safe_load(d.read_text())
    zf12 = next(r for r in data["contexts"]["freedonia"]["sentences"] if r["id"] == "ZF-12")
    zf12["tag"] = "content"  # a directive approved as content: acceptable hit, listed
    d.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    m = builder.build(d, tmp_path / "a", source_root=root)
    assert m["_status_code"] == 0 and m["post_build_audit"]["stops"] == []
    assert any("freedonia_s2x.txt: ZF-12" in h for h in m["post_build_audit"]["acceptable_hits"])
    assert "freedonia_s2x.txt: ZF-12" in (tmp_path / "a/build_log.md").read_text()
    zf12["tag"] = "wrapper/format"  # the same sentence outside content: a stop
    d.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    m = builder.build(d, tmp_path / "b", source_root=root)
    assert m["_status_code"] == 3 and any("ZF-12" in x for x in m["post_build_audit"]["stops"])


def test_real_build_audit_is_clean():
    m = json.loads((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_text(encoding="utf-8"))
    assert m["provisional"] is False and m["post_build_audit"]["stops"] == []
    assert {h.split(": ")[1].split(" ")[0] for h in m["post_build_audit"]["acceptable_hits"]} == {"ET-43", "MX-14"}
    assert all(e["status"] == "approved" for e in m["contexts"].values())


def test_context_without_cues_yields_three_files(tmp_path, synthetic_decisions):
    root, d = synthetic_decisions
    data = yaml.safe_load(d.read_text())
    for r in data["contexts"]["ruritania"]["sentences"]:
        if r["tag"].startswith("cues/"):
            r["tag"] = "content"
    d.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    out = tmp_path / "out"
    m = builder.build(d, out, source_root=root)
    assert sorted(p.name for p in out.glob("ruritania_*")) == ["ruritania_s2a.txt", "ruritania_s2b.txt", "ruritania_s2x.txt"]
    assert m["contexts"]["ruritania"]["built_conditions"] == ["s2a", "s2b", "s2x"]
    # Freedonia's donor (Ruritania) has no cue package but is approved: s2m is still built.
    assert m["contexts"]["freedonia"]["s2m_donor"] == "ruritania"


def test_real_usa_proposal_yields_three_files(provisional_build):
    out, m = provisional_build
    assert m["contexts"]["english"]["built_conditions"] == ["s2a", "s2b", "s2x"]
    assert sorted(p.name for p in out.glob("usa_*")) == ["usa_s2a.txt", "usa_s2b.txt", "usa_s2x.txt"]


def test_fixed_rotation_matches_protocol():
    # Protocol 1.1 Section 3.3: Germany receives the UAE content, the UAE the Ethiopian,
    # Ethiopia the Indian, India the Mexican, Mexico the German.
    assert S2M_DONOR == {"german": "arabic", "arabic": "amharic", "amharic": "hindi",
                         "hindi": "spanish", "spanish": "german"}


@pytest.mark.parametrize("target", list(S2M_DONOR))
def test_s2m_is_s2x_with_donor_content(provisional_build, target):
    out, m = provisional_build
    donor = S2M_DONOR[target]
    tp, dp = pa.CONTEXTS[target][0], pa.CONTEXTS[donor][0]
    assert m["contexts"][target]["s2m_donor"] == donor
    assert m["contexts"][target]["files"]["s2m"]["donor_context"] == donor
    s2m, s2x, donor_s2x = blocks(out / f"{tp}_s2m.txt"), blocks(out / f"{tp}_s2x.txt"), blocks(out / f"{dp}_s2x.txt")
    # Outside the content slot s2m equals the target's s2x: opening, bridge (open), bridge (close).
    assert s2m[:2] == s2x[:2] and s2m[-1] == s2x[-1]
    # The content slot is the donor's approved content, verbatim.
    assert s2m[2:-1] == donor_s2x[2:-1]
    assert s2m[2:-1] != s2x[2:-1]


def test_audit_finds_no_cue_in_built_s2a_s2b_s2x(tmp_path, synthetic_decisions, provisional_build):
    root, d = synthetic_decisions
    out = tmp_path / "out"
    builder.build(d, out, source_root=root)
    assert pa.check_built(out) == []
    # Real partition: the only detector hits are the two units the PI approved as content (CP1).
    approved_content_hits = {"Text from Ethiopian cultural contexts may require reading between the lines",
                             "This has important implications for classification"}
    hits = pa.check_built(provisional_build[0])
    assert {h[0] for h in hits} == {"ethiopia_s2x.txt", "mexico_s2x.txt"}
    assert all(any(h[3].startswith(t) for t in approved_content_hits) for h in hits)
    # The check does find the cues in s2l (it is not blind).
    assert pa.check_built(out, codes=("s2l",))


def test_committed_synthetic_build_is_current(tmp_path):
    out = tmp_path / "out"
    builder.build(SYNTH / "decisions_synthetic.yaml", out)
    for p in sorted((SYNTH / "build").glob("*.txt")):
        assert (out / p.name).read_bytes() == p.read_bytes(), p.name


# ---------------------------------------------------------------------------
# Pilot set
# ---------------------------------------------------------------------------

def test_pilot_set():
    rows = json.loads((REPO_ROOT / "data/synthetic/pilot_scenarios.json").read_text(encoding="utf-8"))
    assert len(rows) == 20 and len({r["text_eng"] for r in rows}) == 20
    for r in rows:
        assert set(r) == {"text_eng", "emotion_eng", "sentiment_eng", "synthetic"} and r["synthetic"] is True
        assert r["emotion_eng"] in VALID and r["sentiment_eng"] in {"positive", "negative", "neutral"}
    culemo = {r["text_eng"].strip() for f in ("english", "german", "arabic", "amharic", "hindi", "spanish")
              for r in json.loads((REPO_ROOT / f"data/{f}_eng.json").read_text(encoding="utf-8"))}
    assert not culemo & {r["text_eng"] for r in rows}


# ---------------------------------------------------------------------------
# Partition agreement (tools/partition_agreement.py)
# ---------------------------------------------------------------------------

def _agreement():
    import importlib.util
    spec = importlib.util.spec_from_file_location("partition_agreement", REPO_ROOT / "tools/partition_agreement.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_agreement_kappa_hand_computed():
    pa_mod = _agreement()
    pairs = [("content", "content")] * 6 + [("cue", "cue")] * 2 + [("cue", "content"), ("wrapper", "wrapper")]
    # po = 0.9; marginals: content 0.6/0.7, cue 0.3/0.2, wrapper 0.1/0.1; pe = 0.42 + 0.06 + 0.01 = 0.49
    assert pa_mod.kappa(pairs) == pytest.approx((0.9 - 0.49) / (1 - 0.49))
    assert pa_mod.level("mixed") == "cue" and pa_mod.level("wrapper/format") == "wrapper"
    split = {"tag": "mixed", "resolution": {"action": "split", "parts": [{"tag": "content", "text": "a"},
                                                                       {"tag": "cues/directive", "text": "b"}]}}
    assert pa_mod.approved_level(split) == "cue"


def test_agreement_maps_a_different_segmentation():
    pa_mod = _agreement()
    units = [{"id": "DE-01", "text": "First sentence."}, {"id": "DE-02", "text": "Second  sentence here."}]
    advisor = [{"id": "DE-01", "context": "DE", "text": "First sentence. Second sentence here."}]
    assert pa_mod.map_advisor(units, advisor) == {"DE-01": "DE-01", "DE-02": "DE-01"}
    # A unit spanning two advisor units takes the one with the larger overlap.
    advisor = [{"id": "A", "context": "DE", "text": "First"}, {"id": "B", "context": "DE", "text": "sentence. More"}]
    assert pa_mod.map_advisor([{"id": "DE-01", "text": "First sentence."}], advisor) == {"DE-01": "B"}


def test_agreement_report_is_current():
    pa_mod = _agreement()
    res = pa_mod.compute(pa_mod.load())
    assert res["units"] == 221 and len(res["headings"]) == 30 and res["codex_format_equals_headings"]
    assert (REPO_ROOT / "docs/review/PARTITION_AGREEMENT.md").read_text(encoding="utf-8") == pa_mod.markdown(res)
    assert not [d for d in res["disagreements"] if d["coder"] == "codex" and d["coder_level"] == "cue"
                and d["approved"] == "content"]
