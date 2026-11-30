"""
Emometria, Study 2: EXPLORATORY, NOT REGISTERED sensitivity table (PI, Checkpoint 3 reply, item B).

Every contrast of the primary family and of the secondary contrasts (replicate 1, every model, every context where
both cells exist) recomputed on the pairs in which BOTH replies are valid, with the number of valid pairs and a
95 percent cluster-bootstrap interval (10,000 resamples, seed 42; no p-value). The registered analysis counts an
invalid reply as incorrect; this table drops the item from the pair instead. It replaces nothing: the registered
results are those of study2_analysis.py.

Reuses study2_analysis.contrast unchanged: the cells handed to it keep only the items valid in both conditions,
so the excluded items count as missing and the pairwise-complete mode leaves them out.

    python tools/study2_valid_pairs.py --study-id S2-2026
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import study2_analysis as sa  # noqa: E402
import study2_guard  # noqa: E402
from study1_reference import N_BOOT, SEED  # noqa: E402

HEADING = "Exploratory, not registered"
FIELDS = ["model_id", "role", "context", "family", "estimand", "contrast", "n_pairs_registered",
          "accuracy_diff_registered", "n_valid_pairs", "accuracy_diff_valid_pairs", "accuracy_ci95_low_valid_pairs",
          "accuracy_ci95_high_valid_pairs", "change_pp", "n_clusters", "n_boot", "seed"]


def both_valid(cells: dict, a: str, b: str) -> dict:
    """The two cells restricted to the items whose replies are valid in both."""
    keep = {i for i, r in cells[a].items()
            if sa.status_of(r) not in ("missing", "invalid") and sa.status_of(cells[b].get(i)) not in ("missing", "invalid")}
    return {a: {i: cells[a][i] for i in keep}, b: {i: cells[b][i] for i in keep}}


def contrasts_for(culture: str, role: str) -> list:
    """(minuend, subtrahend, family label, estimand) as in study2_analysis.analyse_group."""
    out = []
    main = sa.PRIMARY if culture in sa.CUE_CONTEXTS else sa.USA_CHECK
    for a, b in main:
        if culture not in sa.CUE_CONTEXTS:
            out.append((a, b, "secondary", "USA content check"))
        elif role == "confirmatory":
            out.append((a, b, "primary family", "primary family"))
        else:
            out.append((a, b, "secondary", f"primary contrast on a {role} model"))
    for a, b in sa.SECONDARY:
        est = "anchor" if b == "s2a" else ("mismatched content" if a == "s2m" else "wrapper rebuild")
        out.append((a, b, "secondary", est))
    return out


def group_rows(cells_by_context: dict, role: str, items_by_context: dict, registered: dict, model_id: str,
               n_boot: int = N_BOOT, seed: int = SEED) -> list:
    rows = []
    for culture in [c for c in sa.CONTEXT_ORDER if c in cells_by_context]:
        cells, items = cells_by_context[culture], items_by_context.get(culture)
        for a, b, family, estimand in contrasts_for(culture, role):
            if a not in cells or b not in cells:
                continue
            name = sa.contrast_name(a, b)
            r = sa.contrast(both_valid(cells, a, b), a, b, "complete", items=items, n_boot=n_boot, seed=seed)
            reg = registered.get((model_id, culture, name)) or {}
            reg_diff = float(reg["accuracy_diff"]) if reg.get("accuracy_diff") not in (None, "") else None
            diff = r.get("accuracy_diff")
            rows.append({
                "model_id": model_id, "role": role, "context": culture, "family": family, "estimand": estimand,
                "contrast": name, "n_pairs_registered": reg.get("n_pairs"),
                "accuracy_diff_registered": reg_diff, "n_valid_pairs": r["n_pairs"],
                "accuracy_diff_valid_pairs": diff, "accuracy_ci95_low_valid_pairs": r.get("accuracy_ci95_low"),
                "accuracy_ci95_high_valid_pairs": r.get("accuracy_ci95_high"),
                "change_pp": (100 * (diff - reg_diff)) if diff is not None and reg_diff is not None else None,
                "n_clusters": r.get("n_clusters"), "n_boot": n_boot, "seed": seed})
    return rows


def registered_rows(tables: Path) -> dict:
    out = {}
    for name in ("primary.csv", "secondary.csv"):
        for r in csv.DictReader(open(tables / name, encoding="utf-8")):
            if r["mode"] == "complete":
                out[(r["model_id"], r["context"], r["contrast"])] = r
    return out


def run(study_id: str, n_boot: int = N_BOOT) -> list:
    runs_root, tables = REPO_ROOT / "study2_runs", REPO_ROOT / "analysis_study2" / study_id
    cells = sa.load_study2(runs_root, study_id)
    manifests = sa.load_manifests(runs_root, study_id)
    items_by_context = {}
    for (run_id, _, culture, _, _) in cells:
        if culture not in items_by_context:
            sha = (((manifests.get(run_id) or {}).get("data_files") or {}).get(culture) or {}).get("sha256")
            items_by_context[culture] = sa.load_items(REPO_ROOT / "data", culture, sha)
    groups = {}
    for (run_id, model_id, culture, code, rep), cell in cells.items():
        if rep == 1:
            groups.setdefault((run_id, model_id), {}).setdefault(culture, {})[code] = cell
    registered = registered_rows(tables)
    rows = []
    for (run_id, model_id), g in sorted(groups.items(), key=lambda kv: (
            sa.ROLE_ORDER.index(sa.role_of(kv[0][1], manifests.get(kv[0][0]))), kv[0][1])):
        rows += group_rows(g, sa.role_of(model_id, manifests.get(run_id)), items_by_context, registered, model_id,
                           n_boot)
    return rows


def fmt(x, nd=2):
    return "n/a" if x is None else f"{100 * x:+.{nd}f}"


def markdown(rows: list, study_id: str) -> str:
    fam = [r for r in rows if r["family"] == "primary family" and r["change_pp"] is not None]
    big = max(fam, key=lambda r: abs(r["change_pp"])) if fam else None
    L = [f"# {HEADING}: contrasts on pairs with two valid replies ({study_id})", "",
         f"**{HEADING}.** Requested by the PI at Checkpoint 3 after the registered analysis was complete. The "
         "registered analysis counts an invalid reply as incorrect (protocol 1.2 Section 4.1); here each contrast is "
         "recomputed on the items whose replies are valid in both conditions. Replicate 1; accuracy difference in "
         "percentage points; 95 percent cluster-bootstrap interval (10,000 resamples, seed 42, clusters by the "
         "trimmed question); no p-value. The registered results stand. Full table: `exploratory_valid_pairs.csv`.", ""]
    if big:
        L += [f"Primary family (confirmatory models): largest change of a point estimate {abs(big['change_pp']):.2f} "
              f"points ({big['model_id']}, {big['context']}, {big['contrast']}).", ""]
    moved = sorted([r for r in rows if r["change_pp"] is not None and abs(r["change_pp"]) >= 1.0],
                   key=lambda r: -abs(r["change_pp"]))
    L += ["Rows whose point estimate changes by 1 point or more:", "",
          "| model | role | context | contrast | registered (400 pairs) | valid pairs | n valid pairs | 95% CI | change |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in moved:
        L.append(f"| {r['model_id']} | {r['role']} | {r['context']} | {r['contrast']} | "
                 f"{fmt(r['accuracy_diff_registered'])} | {fmt(r['accuracy_diff_valid_pairs'])} | {r['n_valid_pairs']} | "
                 f"{fmt(r['accuracy_ci95_low_valid_pairs'])} to {fmt(r['accuracy_ci95_high_valid_pairs'])} | "
                 f"{r['change_pp']:+.2f} |")
    if not moved:
        L.append("| none | | | | | | | | |")
    L += ["", f"{len(rows)} rows in total ({sum(r['family'] == 'primary family' for r in rows)} primary family, "
          f"{sum(r['family'] == 'secondary' for r in rows)} secondary).", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=f"{HEADING}: contrasts on valid pairs (offline)")
    ap.add_argument("--study-id", default="S2-2026")
    args = ap.parse_args(argv)
    rows = run(args.study_id)
    out = REPO_ROOT / "analysis_study2" / args.study_id
    csv_path, md_path = out / "exploratory_valid_pairs.csv", out / "exploratory_valid_pairs.md"
    for p in (csv_path, md_path):
        study2_guard.refuse_protected_output(p)
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        fh.write(f"# {HEADING}. Contrasts recomputed on pairs with two valid replies; registered results stand.\n")
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
    md_path.write_text(markdown(rows, args.study_id), encoding="utf-8")
    print(f"Wrote {csv_path} and {md_path} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
