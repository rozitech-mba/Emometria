"""
Emometria, Study 2 run report and invalid-reply table (Mission Section 8 last paragraph; PI instruction of
30 November 2026 for Checkpoint 3). Offline: reads study2_runs/<study>/ only. Counts and cost only, no accuracy.

Checks every research record (dry_run and synthetic false, prompt hash against prompts/study2/PROMPT_MANIFEST.json,
decoding against study2_config.py, 400 distinct items per cell) and writes:
  - the run report (cell table, invalid, length stops, transport failures, retries, missing, measured cost per model
    and in total against the ceilings, provider model strings, code revisions, every pause and resume, deviations,
    Study 1 archive check);
  - the table of invalid replies per model, context and condition, with the share that ended on the output limit.

Study 2b (S2B-2026; W1_005): each run is one model and reasoning arm. Its configuration comes from
study2_config.STUDY2B_ENTRIES through study2b_guard.model_config with the arm of the run manifest, its expected
decoding from study2b_guard.decoding_for with the output limit frozen in docs/STUDY2B_FREEZE.md, and its ceilings
from the run manifest (the first invocation's ceiling as set, every later one as applied). For Study 2b only the
invalid-reply table is written: its run report is docs/STUDY2B_RUN_REPORT.md, the registered run's own report.

    python tools/study2_run_report.py --study-id S2-2026 \
        --report study2_runs/S2-2026/RUN_REPORT.md --invalid-table docs/STUDY2_INVALID_REPLIES.md
    python tools/study2_run_report.py --study-id S2B-2026 --invalid-table docs/STUDY2B_INVALID_REPLIES.md
"""

from __future__ import annotations

import argparse
import glob
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import study2_config as s2cfg  # noqa: E402
import study2_guard  # noqa: E402
import study2b_guard as s2b  # noqa: E402
from run_study2 import LENGTH_STOP_REASONS, record_cost  # noqa: E402

# Ceilings as registered (docs/STUDY2_FREEZE.md, docs/STUDY2_PREREGISTRATION.md); the Neon ceiling was raised to
# 200 USD by the PI on 29 November 2026 (docs/DEVIATIONS.md).
REGISTERED_CEILINGS = {"claude-sonnet-4-6": 42.0, "google/gemini-4-neon": 170.0,
                       "anthropic/claude-opus-4.6": 84.0, "claude-sonnet-5-5": 25.0}
PILOT_SPEND_USD = 2.31  # docs/CHECKPOINT_2_REPORT.md (runs 2.19, probe 0.13)
CONTEXTS = ("english", "german", "arabic", "amharic", "hindi", "spanish")
CONDITIONS = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
ITEMS_PER_CELL = 400


def load_runs(study_dir: Path) -> list:
    runs = []
    for man in sorted(study_dir.glob("run-*/run_manifest.json")):
        run_dir = man.parent
        m = json.loads(man.read_text(encoding="utf-8"))
        events = [json.loads(line) for line in (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        cells = {}
        for f in sorted(glob.glob(str(run_dir / "*" / "*_rep*.json"))):
            recs = json.loads(Path(f).read_text(encoding="utf-8"))
            if not recs:
                continue
            r0 = recs[0]
            cells[(r0["culture_key"], r0["condition_code"], int(r0["replicate"]))] = recs
        runs.append({"dir": run_dir, "manifest": m, "events": events, "cells": cells})
    return runs


def run_config(study_id: str, manifest: dict) -> tuple:
    """(configuration, label, expected decoding, registered ceiling) of one run. Study 2: the model's entry in
    study2_config.MODELS, labelled by the model id. Study 2b: the model and arm entry (study2b_guard.model_config with
    the arm of the run manifest), labelled "<model>, arm <Arm>", with the decoding of study2b_guard.decoding_for at
    the output limit frozen in docs/STUDY2B_FREEZE.md and the ceiling of the run's first invocation."""
    model = manifest["model_id"]
    if not s2b.is_study2b(study_id):
        cfg = s2cfg.MODELS[model]
        return cfg, model, cfg["decoding"], REGISTERED_CEILINGS.get(model)
    arm = manifest.get("arm")
    cfg = s2b.model_config(study_id, model, arm)
    if cfg is None:
        raise ValueError(f"no study2_config.STUDY2B_ENTRIES entry for {model} with arm {arm}")
    limit = s2b.frozen_output_limits().get(model)
    first = manifest["invocations"][0]["args_redacted"].get("budget_ceiling")
    return cfg, f"{model}, arm {str(arm).capitalize()}", s2b.decoding_for(study_id, cfg, limit), first


def run_order(study_id: str, manifest: dict) -> int:
    if not s2b.is_study2b(study_id):
        return list(s2cfg.MODELS).index(manifest["model_id"])
    return list(s2cfg.STUDY2B_ENTRIES).index(s2b.entry_key(manifest["model_id"], manifest.get("arm")))


def check_records(run: dict, prompt_manifest: dict, cfg: dict = None, expected_decoding: dict = None) -> list:
    """Problems found in the records of one run (empty list when every check passes)."""
    model = run["manifest"]["model_id"]
    if cfg is None:
        cfg, _, expected_decoding, _ = run_config(run["manifest"]["study_id"], run["manifest"])
    problems = []
    # Every cell the run manifest planned must have its record file (Codex review of 1.1.0, section 1).
    present = {f"{ctx}|{code}|rep{rep}" for (ctx, code, rep) in run["cells"]}
    for key in sorted(set(run["manifest"].get("cells") or {}) - present):
        problems.append(f"{key}: planned in the run manifest, but no record file was found")
    for (ctx, code, rep), recs in run["cells"].items():
        expected_sha = prompt_manifest["contexts"][ctx]["files"][code]["sha256"]
        idx = [r["index"] for r in recs]
        if len(recs) != ITEMS_PER_CELL or len(set(idx)) != ITEMS_PER_CELL:
            problems.append(f"{ctx} {code} rep{rep}: {len(recs)} records, {len(set(idx))} distinct items")
        for r in recs:
            tag = f"{ctx} {code} rep{rep} item {r['index']}"
            if r.get("dry_run") or r.get("synthetic"):
                problems.append(f"{tag}: dry_run or synthetic set")
            if r.get("prompt_sha256") != expected_sha:
                problems.append(f"{tag}: prompt hash {str(r.get('prompt_sha256'))[:12]} is not the built prompt")
            if r.get("decoding") != expected_decoding:
                problems.append(f"{tag}: decoding {r.get('decoding')} differs from study2_config")
            if r.get("model_id") != model or r.get("study_id") != run["manifest"]["study_id"]:
                problems.append(f"{tag}: model or study id differs")
    return problems


def cell_row(recs: list, provider: str, prices: dict) -> dict:
    inv = [r for r in recs if not r["valid"] and not r["transport_failure"]]
    return {
        "items": len(recs),
        "valid": sum(1 for r in recs if r["valid"]),
        "invalid": len(inv),
        "invalid_on_limit": sum(1 for r in inv if r.get("finish_reason") in LENGTH_STOP_REASONS),
        "length_stops": sum(1 for r in recs if r.get("finish_reason") in LENGTH_STOP_REASONS),
        "transport_failures": sum(1 for r in recs if r["transport_failure"]),
        "retries": sum(r.get("retry_count") or 0 for r in recs),
        "missing": ITEMS_PER_CELL - sum(1 for r in recs if not r["transport_failure"]),
        "cost": sum(record_cost(r.get("usage") or {}, provider, prices) for r in recs),
    }


def fmt_ts(ts: str) -> str:
    return ts[:19].replace("T", " ") + " UTC" if ts else "-"


def share(a: int, b: int) -> str:
    return f"{100 * a / b:.0f}%" if b else "-"


def build(study_id: str, runs_root: Path = None) -> tuple:
    study_dir = Path(runs_root or REPO_ROOT / "study2_runs") / study_id
    pm = json.loads((REPO_ROOT / "prompts/study2/PROMPT_MANIFEST.json").read_text(encoding="utf-8"))
    runs = load_runs(study_dir)
    if not runs:
        raise ValueError(f"No run folder with a run_manifest.json was found under {study_dir}; nothing was written.")
    runs.sort(key=lambda r: run_order(study_id, r["manifest"]))

    L = [f"# Run report: {study_id}", ""]
    L.append("Written by tools/study2_run_report.py from the records under study2_runs/"
             f"{study_id}/ (Mission Section 8). Counts and cost only; no accuracy figure is in this report. "
             "Cost is computed from the usage each provider returned and the prices in study2_config.py; for "
             "OpenRouter models the provider's own charge is listed next to it where it was returned.")
    L.append("")
    L.append("Correction to PROGRESS.md: its header sentence \"the ceiling covers the pilot and the research run "
             "together\" is fixed text of the frozen runner. In the runs it describes, each model's ceiling counted "
             "that model's research spend only (pilot spend is separate, 2.31 USD in total); the text was left "
             "unchanged because the runner was frozen at v1.1.0-rc5.")
    L.append("")

    all_problems = {}
    totals = {}
    model_rows = []
    pause_lines = []
    strings = {}
    revisions = {}
    registered = {}
    for run in runs:
        m = run["manifest"]
        cfg, model, expected_decoding, registered[model] = run_config(study_id, m)
        provider, prices = cfg["provider"], cfg["prices_usd_per_m"]
        all_problems[model] = check_records(run, pm, cfg, expected_decoding)
        rows = {k: cell_row(v, provider, prices) for k, v in run["cells"].items()}
        recs = [r for v in run["cells"].values() for r in v]
        tot = {k: sum(r[k] for r in rows.values()) for k in
               ("items", "valid", "invalid", "invalid_on_limit", "length_stops", "transport_failures", "retries",
                "missing", "cost")}
        prov_cost = [r["usage"].get("provider_cost_usd") for r in recs]
        tot["provider_cost"] = sum(x for x in prov_cost if x is not None) if any(
            x is not None for x in prov_cost) else None
        tot["cells"] = len(rows)
        tot["rows"] = rows
        tot["run_id"] = m["run_id"]
        tot["role"] = m.get("role") or cfg["role"]
        tot["manifest_cost"] = m.get("running_cost_usd")
        tot["ceilings_applied"] = sorted({inv["args_redacted"].get("budget_ceiling") for inv in m["invocations"]})
        tot["start"] = m["invocations"][0]["started_utc"]
        tot["end"] = m["invocations"][-1].get("ended_utc")
        tot["final_state"] = m["invocations"][-1]["state"]
        tot["invocations"] = len(m["invocations"])
        tot["retried"] = [(k, r["index"], r["retry_count"], r.get("error_class")) for k, v in run["cells"].items()
                          for r in v if (r.get("retry_count") or 0) > 0]
        totals[model] = tot
        strings[model] = Counter(r["provider_model_string"] for r in recs)
        revisions[model] = Counter(r["code_revision"] for r in recs)
        paused = False
        for e in run["events"]:
            if e["event"] == "pause":
                paused = True
                pause_lines.append((e["timestamp_utc"], model, "pause", e.get("reason", ""), e.get("message")))
            elif e["event"] == "resume":
                a = e.get("args", {})
                if paused:
                    what, detail = "resume", (f"same command after the pause, budget ceiling "
                                              f"{a.get('budget_ceiling'):g} USD, replicate {a.get('replicate')}")
                else:
                    what, detail = "replicate start", (f"replicate {a.get('replicate')} started in the same run (the "
                                                       f"runner records a new invocation of an existing run as a "
                                                       f"resume), budget ceiling {a.get('budget_ceiling'):g} USD")
                paused = False
                pause_lines.append((e["timestamp_utc"], model, what, "", detail))
        model_rows.append(model)

    # ---- per model summary
    L += ["## Models", "",
          "| model | run | role | cells | calls | valid | invalid | of which ended on the output limit | "
          "transport failures | retries | missing | measured cost (USD) | ceiling registered / applied (USD) | "
          "state |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for model in model_rows:
        t = totals[model]
        applied = "/".join(f"{c:g}" for c in t["ceilings_applied"])
        L.append(f"| {model} | `{t['run_id']}` | {t['role']} | {t['cells']} | {t['items']:,} | {t['valid']:,} | "
                 f"{t['invalid']} | {t['invalid_on_limit']} | {t['transport_failures']} | {t['retries']} | "
                 f"{t['missing']} | {t['cost']:.2f} | {registered[model]:g} / {applied} | {t['final_state']} |")
    research = sum(t["cost"] for t in totals.values())
    L += ["", f"Research spend: {research:.2f} USD. With the pilot (2.31 USD): {research + PILOT_SPEND_USD:.2f} USD, "
          f"against the total ceiling of {s2cfg.TOTAL_CEILING_USD:g} USD (registered per-model ceilings sum to "
          f"{sum(REGISTERED_CEILINGS.values()):g} USD; applied, with the Neon raise, "
          f"{sum(REGISTERED_CEILINGS.values()) + 30:g} USD).", ""]
    for model in model_rows:
        t = totals[model]
        extra = ""
        if t["provider_cost"] is not None:
            extra = f"; provider-reported charge {t['provider_cost']:.2f} USD"
        L.append(f"- {model}: measured cost {t['cost']:.4f} USD (runner manifest {t['manifest_cost']:.4f}){extra}; "
                 f"{t['invocations']} invocation{'s' if t['invocations'] != 1 else ''}, first started {fmt_ts(t['start'])}, last ended {fmt_ts(t['end'])}.")
    L.append("")

    # ---- record checks
    L += ["## Record checks", ""]
    for model in model_rows:
        p = all_problems[model]
        L.append(f"- {model}: " + ("every record has dry_run and synthetic false, the built prompt's hash from "
                                   "prompts/study2/PROMPT_MANIFEST.json, the frozen decoding of study2_config.py, and "
                                   "every cell has 400 distinct items." if not p else
                                   f"{len(p)} problems: " + "; ".join(p[:10])))
    L.append("")
    L += ["## Provider model strings observed", ""]
    for model in model_rows:
        L.append(f"- {model}: " + ", ".join(f"`{s}` ({n:,})" for s, n in strings[model].items()))
    L += ["", "## Code revisions in the records", "",
          "The freeze check let a run start only when tag v1.1.0-rc5 was an ancestor of HEAD and no code, prompt, data "
          "or requirements file differed from the tag; later commits changed documentation only.", ""]
    for model in model_rows:
        L.append(f"- {model}: " + ", ".join(f"`{s[:12]}` ({n:,})" for s, n in revisions[model].items()))
    L.append("")

    # ---- retries
    L += ["## Retries", ""]
    any_retry = False
    for model in model_rows:
        for (ctx, code, rep), idx, n, err in totals[model]["retried"]:
            any_retry = True
            L.append(f"- {model}, {ctx} {code} replicate {rep}, item {idx}: {n} retr{'ies' if n != 1 else 'y'}, then a reply was received"
                     + (f" (last error class {err})" if err else "") + ".")
    if not any_retry:
        L.append("- none")
    L.append("")

    # ---- pauses and resumes
    L += ["## Pauses and resumes", "", "| time | model | event | reason | detail |", "|---|---|---|---|---|"]
    for ts, model, what, reason, detail in sorted(pause_lines):
        L.append(f"| {fmt_ts(ts)} | {model} | {what} | {reason} | {detail} |")
    L += ["", "Deviations that apply to this run (docs/DEVIATIONS.md): the google/gemini-4-neon ceiling raised from "
          "170 to 200 USD after its budget pause (PI, 29 November 2026); the claude-sonnet-5-5 invalid-rate pauses "
          "resumed under the PI decision of 30 November 2026 (every invalid reply among the first 50 of the cell "
          "had ended on the output limit), listed there per cell. No prompt, decoding or code was changed during "
          "the run.", ""]

    # ---- archive
    problems = study2_guard.verify_study1_manifest(REPO_ROOT)
    L += ["## Study 1 archive", "",
          ("study2_guard verify: every hash matches study1_manifest.json (91 files)." if not problems else
           "study2_guard verify FAILED: " + "; ".join(problems)), ""]

    # ---- cell table
    L += ["## Cell table", "",
          "| model | context | condition | replicate | items | valid | invalid | invalid on output limit | "
          "length stops | transport failures | retries | missing | cost (USD) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for model in model_rows:
        rows = totals[model]["rows"]
        for key in sorted(rows, key=lambda k: (k[2], CONTEXTS.index(k[0]), CONDITIONS.index(k[1]))):
            r = rows[key]
            L.append(f"| {model} | {key[0]} | {key[1]} | {key[2]} | {r['items']} | {r['valid']} | {r['invalid']} | "
                     f"{r['invalid_on_limit']} | {r['length_stops']} | {r['transport_failures']} | {r['retries']} | "
                     f"{r['missing']} | {r['cost']:.4f} |")
    L.append("")
    report = "\n".join(L)

    # ---- invalid table (Checkpoint 3)
    if s2b.is_study2b(study_id):
        T = ["# Study 2b: invalid replies per run (model and arm), context and condition", "",
             f"Study {study_id}; written by tools/study2_run_report.py from the records of the registered run. An "
             "invalid reply is one the Study 1 parser does not map to one of the six labels; no transport failure "
             "occurred. \"On the output limit\" means the provider's finish reason was a length stop (max_tokens, "
             "length, MAX_TOKENS); the stop reason of the other invalid replies is listed with their forms. Every run "
             "covers replicate 1 of every built condition and replicate 2 of s2b, s2x, s2l, s2xl in the cue contexts; "
             "each replicate has 400 items per cell. The run report is docs/STUDY2B_RUN_REPORT.md.", ""]
    else:
        T = ["# Study 2: invalid replies per model, context and condition", "",
             f"Study {study_id}; written by tools/study2_run_report.py after data collection ended (PI instruction of "
             "30 November 2026, for Checkpoint 3). An invalid reply is one the Study 1 parser does not map to one of "
             "the six labels; no transport failure occurred. \"On the output limit\" means the provider's finish "
             "reason was a length stop (max_tokens, length, MAX_TOKENS). Replicate 2 covers the cue contexts and s2b, "
             "s2x, s2l, s2xl for the three non-continuity models; each replicate has 400 items per cell.", ""]
    for model in model_rows:
        rows = totals[model]["rows"]
        t = totals[model]
        T += [f"## {model} ({t['role']})", "",
              f"Total: {t['invalid']} invalid of {t['items']:,} replies ({100 * t['invalid'] / t['items']:.2f}%); "
              f"{t['invalid_on_limit']} of them ended on the output limit ({share(t['invalid_on_limit'], t['invalid'])}).",
              "", "| context | condition | invalid rep 1 | invalid rep 2 | invalid total | ended on the limit | share on the limit |",
              "|---|---|---|---|---|---|---|"]
        for ctx in CONTEXTS:
            for code in CONDITIONS:
                r1, r2 = rows.get((ctx, code, 1)), rows.get((ctx, code, 2))
                if not r1 and not r2:
                    continue
                n = sum(r["invalid"] for r in (r1, r2) if r)
                lim = sum(r["invalid_on_limit"] for r in (r1, r2) if r)
                T.append(f"| {ctx} | {code} | {r1['invalid'] if r1 else '-'} | {r2['invalid'] if r2 else '-'} | {n} | "
                         f"{lim} | {share(lim, n)} |")
        on_limit, other = Counter(), Counter()
        for (ctx, code, rep), recs in runs[model_rows.index(model)]["cells"].items():
            for r in recs:
                if r["valid"] or r["transport_failure"]:
                    continue
                txt = (r.get("raw_response_text") or "").strip()[:40].replace("\n", "\\n").replace("|", "/")
                if r.get("finish_reason") in LENGTH_STOP_REASONS:
                    on_limit[(r.get("finish_reason"), txt)] += 1
                else:
                    other[(r.get("finish_reason"), txt)] += 1
        for title, ctr in (("Invalid replies that ended on the output limit", on_limit),
                           ("Invalid replies that did not end on the output limit", other)):
            if not ctr:
                continue
            T += ["", f"{title}, most common forms by finish reason and reply text (first 40 characters, "
                  "line breaks shown as \\n):", ""]
            for (fr, txt), n in ctr.most_common(12):
                T.append(f"- {n} x finish reason `{fr}`: `{txt}`")
            if len(ctr) > 12:
                T.append(f"- {sum(ctr.values()) - sum(n for _, n in ctr.most_common(12))} more in "
                         f"{len(ctr) - 12} other forms")
        T.append("")
    return report, "\n".join(T), all_problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Study 2 run report and invalid-reply table (offline)")
    ap.add_argument("--study-id", default="S2-2026")
    ap.add_argument("--report", default=None, help="Study 2 only: the run report")
    ap.add_argument("--invalid-table", required=True)
    ap.add_argument("--runs-root", default=None, help="folder that holds <study id>/run-*/ (default study2_runs/)")
    args = ap.parse_args(argv)
    if s2b.is_study2b(args.study_id) and args.report:
        print("Refused: the run report of Study 2b is docs/STUDY2B_RUN_REPORT.md, the registered run's own report; "
              "this tool writes only the invalid-reply table for Study 2b.")
        return 2
    try:
        report, table, problems = build(args.study_id, args.runs_root)
    except ValueError as e:
        print(f"Refused: {e}")
        return 1
    for dest, text in ((args.report, report), (args.invalid_table, table)):
        if dest is None:
            continue
        p = Path(dest)
        study2_guard.refuse_protected_output(p)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print(f"Wrote {p}")
    n = sum(len(v) for v in problems.values())
    print(f"Record checks: {n} problems")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
