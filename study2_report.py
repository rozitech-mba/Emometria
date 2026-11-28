"""
Emometria, Study 2 evaluation reports: one markdown file per comparison, per
model and context, from the analysis output (results.json) of study2_analysis.py.

Each report gives: the prompts compared (file, sha256, word count), the data
source, the metrics of both conditions, the differences with intervals, labels
gained and lost, stability where replicate 2 exists, provenance coverage and
missing items. Numbers and pre-specified sentences only.

    python study2_report.py --study-id S2-2026
    python study2_report.py --tables analysis_study2/_synthetic_validation/tables --no-records
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import study2_analysis as sa

REPO_ROOT = Path(__file__).resolve().parent

SENTENCE_EXCLUDES = "The 95 percent interval excludes zero."
SENTENCE_INCLUDES = ("The 95 percent interval includes zero. This is not evidence of no effect "
                     "(protocol Section 4.6).")
SENTENCE_DESCRIPTIVE = "Descriptive comparison (secondary estimand); no p-value is reported."


def pp(x):
    return sa.fmt_pp(x)


def pct(x):
    return "n/a" if x is None else f"{100 * x:.2f}"


def provenance_coverage(cells: dict) -> dict:
    """Share of records with each provider field present, and the missing_fields lists seen."""
    fields = ("provider_model_string", "provider_response_id", "raw_response_text", "finish_reason",
              "latency_ms")
    n = 0
    present = Counter()
    missing_lists = Counter()
    for cell in cells.values():
        for r in cell.values():
            n += 1
            for f in fields:
                if r.get(f) is not None:
                    present[f] += 1
            missing_lists[", ".join(r.get("missing_fields") or []) or "(none)"] += 1
    return {"records": n, "present": {f: present[f] / n if n else None for f in fields},
            "missing_fields_lists": dict(missing_lists)}


def report_markdown(study_id, group, context, row, kind, cond, prompt_manifest, stability, provenance,
                    transitions, data_source) -> str:
    a, b = row["contrast"].split(" - ")
    files = ((prompt_manifest or {}).get("contexts", {}).get(context, {}) or {}).get("files", {})
    lines = [f"# {row['contrast']}: {group['model_id']}, {context}", "",
             f"Study {study_id}, run {group['run_id']}. Comparison type: {kind}. Replicate 1. "
             f"Differences are {a} minus {b} in percentage points; items pairwise complete.", "",
             "## Prompts compared", "", "| condition | file | sha256 | words |", "|---|---|---|---|"]
    for c in (a, b):
        f = files.get(c, {})
        lines.append(f"| {c} | {f.get('file', 'n/a')} | {f.get('sha256', 'n/a')} | {f.get('words', 'n/a')} |")
    lines += ["", f"Data source: {data_source}", "", "## Metrics", "",
              "| condition | items | missing | invalid | accuracy | balanced accuracy | macro-F1 | majority-label share |",
              "|---|---|---|---|---|---|---|---|"]
    for c in (a, b):
        m = cond.get(c)
        if m:
            lines.append(f"| {c} | {m['n_items']} | {m['n_missing']} | {m['n_invalid']} | {pct(m['accuracy'])} | "
                         f"{pct(m['balanced_accuracy'])} | {pct(m['macro_f1'])} | {pct(m['majority_share'])} "
                         f"({m['majority_label']}) |")
    lines += ["", "## Differences and uncertainty", "", "| metric | difference | 95% interval |", "|---|---|---|"]
    for k in ("accuracy", "balanced_accuracy", "macro_f1", "majority_share"):
        if f"{k}_diff" in row:
            lines.append(f"| {k.replace('_', ' ')} | {pp(row[f'{k}_diff'])} | {pp(row[f'{k}_ci95_low'])} to "
                         f"{pp(row[f'{k}_ci95_high'])} |")
    lines.append("")
    if "p_value" in row:
        lines += [f"Primary family: family-adjusted interval {pp(row['accuracy_ci_family_low'])} to "
                  f"{pp(row['accuracy_ci_family_high'])} (alpha {row['family_alpha']:.4f}); cluster-swap p = "
                  f"{row['p_value']:.4f}; Bonferroni-adjusted p = {row['p_bonferroni']:.4f}.", ""]
    else:
        lines += [SENTENCE_DESCRIPTIVE, ""]
    excludes = row["accuracy_ci95_low"] > 0 or row["accuracy_ci95_high"] < 0
    lines += [SENTENCE_EXCLUDES if excludes else SENTENCE_INCLUDES, "",
              f"Pairs: {row['n_pairs']} items in {row['n_clusters']} scenario clusters; "
              f"{row['n_excluded_missing']} items excluded because a response was missing.", ""]
    if transitions:
        lines += ["## Labels gained and lost", "",
                  f"Changed predictions: {transitions['changed']} (gained {transitions['gained']}, lost "
                  f"{transitions['lost']}, wrong to other wrong {transitions['wrong_to_other_wrong']}).", "",
                  "| label | predictions into label | of which correct | out of label | of which were correct |",
                  "|---|---|---|---|---|"]
        for lab, t in transitions["per_label"].items():
            if t["in"] or t["out"]:
                lines.append(f"| {lab} | {t['in']} | {t['in_correct']} | {t['out']} | {t['out_was_correct']} |")
        lines.append("")
    if stability:
        lines += ["## Stability (replicate 1 against replicate 2)", "",
                  "| condition | item agreement | accuracy rep 1 | accuracy rep 2 | spread |", "|---|---|---|---|---|"]
        for s in stability:
            lines.append(f"| {s['condition']} | {pct(s['item_agreement'])} | {pct(s['accuracy_rep1'])} | "
                         f"{pct(s['accuracy_rep2'])} | {pp(s['accuracy_spread'])} |")
        lines.append("")
    if provenance:
        lines += ["## Provenance coverage", "", f"Records: {provenance['records']}.", "",
                  "| field | share present |", "|---|---|"]
        for f, v in provenance["present"].items():
            lines.append(f"| {f} | {pct(v)} |")
        lines += ["", "missing_fields lists observed: "
                  + "; ".join(f"[{k}] x {v}" for k, v in provenance["missing_fields_lists"].items()), ""]
    return "\n".join(lines)


def write_reports(tables: Path, out_dir: Path, prompt_manifest: dict = None, cells: dict = None) -> list:
    results = json.loads((Path(tables) / "results.json").read_text(encoding="utf-8"))
    written = []
    for g in results["groups"]:
        cond = {}
        for m in g["conditions"]:
            if m["replicate"] == 1:
                cond.setdefault(m["context"], {})[m["condition"]] = m
        trans = {(t["context"], t["contrast"]): t for t in g["transitions"]}
        rows = [(r, "primary") for r in g["primary"] if r["mode"] == "complete"]
        rows += [(r, "secondary") for r in g["secondary"]]
        for row, kind in rows:
            ctx = row["context"]
            stab = [s for s in g["stability"] if s["context"] == ctx
                    and s["condition"] in row["contrast"].split(" - ")]
            prov = None
            if cells is not None:
                prov = provenance_coverage({k: v for k, v in cells.items()
                                            if k[0] == g["run_id"] and k[2] == ctx
                                            and k[3] in row["contrast"].split(" - ")})
            text = report_markdown(results["study_id"], g, ctx, row, kind, cond.get(ctx, {}), prompt_manifest,
                                   stab, prov, trans.get((ctx, row["contrast"])),
                                   "synthetic records built by study2_analysis.synthetic_cells (not CuLEmo data)"
                                   if results["study_id"] == "SYNTHETIC-VALIDATION"
                                   else f"data/{ctx}_eng.json (CuLEmo, as archived for Study 1)")
            name = f"{ctx}_{row['contrast'].replace(' - ', '_vs_')}.md"
            path = Path(out_dir) / g["model_id"].replace("/", "--").replace(":", "-") / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text + "\n", encoding="utf-8")
            written.append(path)
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Study 2 evaluation reports")
    ap.add_argument("--study-id", default=None)
    ap.add_argument("--tables", default=None, help="folder with results.json (default analysis_study2/<study_id>)")
    ap.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    ap.add_argument("--no-records", action="store_true", help="skip provenance coverage (synthetic tables)")
    args = ap.parse_args(argv)
    tables = Path(args.tables) if args.tables else REPO_ROOT / "analysis_study2" / args.study_id
    pm_path = REPO_ROOT / "prompts" / "study2" / "PROMPT_MANIFEST.json"
    pm = json.loads(pm_path.read_text(encoding="utf-8")) if pm_path.is_file() else None
    cells = None
    if not args.no_records:
        try:
            cells = sa.load_study2(Path(args.runs_root), args.study_id)
        except sa.AnalysisRefused as e:
            print(str(e))
            return 2
    written = write_reports(tables, tables / "reports", pm, cells)
    print(f"Wrote {len(written)} reports under {tables / 'reports'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
