"""
Emometria, Study 2 result notes (Mission Section 9 item 5; DEVIATIONS.md entry of 30 November 2026).
Offline: reads analysis_study2/<study>/results.json only and writes DEVIATIONS_AND_VALIDITY.md next to it:

  1. every entry of docs/DEVIATIONS.md next to the results it could affect;
  2. the validity rate of each cell next to every contrast that uses it (primary family, secondary estimands);
  3. the direct drift comparison of the continuity model (s2h against the archived Study 1 C3 records).

Numbers only; no verdict sentence. The mapping of deviations to results is fixed below.

    python tools/study2_result_notes.py --study-id S2-2026
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import study2_guard  # noqa: E402
from study2_analysis import fmt_pp  # noqa: E402

LOW_VALIDITY = 0.95  # cells below this valid share are marked in the tables

# Each deviation of docs/DEVIATIONS.md (in table order, then the list below it) and the result rows it could affect.
DEVIATIONS = [
    {"when": "2026-11-28T14:14Z", "what": "Pilot cost rule: mean cost per call instead of a single call (1.1.0-rc2).",
     "affects": None, "note": "Pilot only; no research record, prompt, decoding or analysis change."},
    {"when": "2026-11-28T14:30Z", "what": "google/gemini-4-neon at reasoning effort low (reasoning cannot be disabled); "
     "google/gemini-4-hydrogen and openai/gpt-6.2-sol dropped (1.1.0-rc3).",
     "affects": {"models": ["google/gemini-4-neon", "claude-sonnet-5-5"]},
     "note": "Every google/gemini-4-neon row: the two confirmatory models are not identically configured "
             "(Neon reasons before answering; claude-sonnet-4-6 does not). Every claude-sonnet-5-5 row: the "
             "generalisation arm has one model, so no generalisation result is replicated on a second model."},
    {"when": "2026-11-28T14:45Z", "what": "tools/pilot_summary.py added (1.1.0-rc4).", "affects": None,
     "note": "No runtime change."},
    {"when": "2026-11-28T15:10Z", "what": "google/gemini-4-neon output limit 2048 instead of 512 (1.1.0-rc5, before "
     "registration).", "affects": {"models": ["google/gemini-4-neon"]},
     "note": "Every google/gemini-4-neon row uses the 2048 limit; no Neon research reply ended on it "
             "(docs/STUDY2_INVALID_REPLIES.md)."},
    {"when": "2026-11-29 (PI)", "what": "google/gemini-4-neon ceiling raised from 170 to 200 USD after the budget pause.",
     "affects": None, "note": "Cost only: the run completed every cell; no record, prompt, decoding or analysis change."},
    {"when": "2026-11-30 (PI)", "what": "claude-sonnet-5-5 invalid-rate pauses in arabic s2m and hindi s2m resumed "
     "as they were (every invalid reply among the first 50 had ended on the 16-token limit).",
     "affects": {"models": ["claude-sonnet-5-5"], "conditions": ["s2m"]},
     "note": "Rows of claude-sonnet-5-5 that use an s2m cell (s2x - s2m, s2m - s2b). The invalid replies stay "
             "invalid and count as incorrect (protocol 1.2 Section 4.1); in s2m they are mostly remarks on the "
             "mismatch between the wrapper's country and the content, cut off by the limit. The validity of each "
             "s2m cell is given in Section 2."},
]


def valid_share(m: dict) -> float:
    return (m["n_recorded"] - m["n_invalid"]) / m["n_expected"] if m["n_expected"] else float("nan")


def build(study_id: str) -> str:
    tables = REPO_ROOT / "analysis_study2" / study_id
    rep = json.loads((tables / "results.json").read_text(encoding="utf-8"))
    groups = rep["groups"]
    L = [f"# Deviations and validity next to the results: {study_id}", "",
         "Written by tools/study2_result_notes.py from results.json (Mission Section 9 item 5). Differences in "
         "percentage points with 95% cluster-bootstrap intervals, as in summary.md. Validity = share of the 400 "
         f"items of a cell with one of the six labels; cells below {100 * LOW_VALIDITY:.0f} percent are marked *. "
         "Numbers only; no verdict.", "", "## 1. Deviations and the results they could affect", "",
         "| deviation (docs/DEVIATIONS.md) | results it could affect |", "|---|---|"]
    for d in DEVIATIONS:
        L.append(f"| {d['when']}: {d['what']} | {d['note']} |")
    L += ["", "No deviation changed a prompt, the parser, the analysis rules or any decoding setting during the "
          "research run; every cell of every model is complete (study2_runs/S2-2026/RUN_REPORT.md).", "",
          "## 2. Validity of each cell next to the contrasts that use it", ""]
    for g in groups:
        cond = {(m["context"], m["condition"], m["replicate"]): m for m in g["conditions"]}
        dev = [d for d in DEVIATIONS if d["affects"] and g["model_id"] in d["affects"]["models"]]
        L += [f"### {g['model_id']} ({g['role']})", ""]
        if dev:
            L.append("Deviations that apply: " + "; ".join(d["when"] for d in dev) + ".")
            L.append("")
        low = [f"{c} {k} rep{r} {100 * valid_share(m):.2f}%" for (c, k, r), m in sorted(cond.items())
               if valid_share(m) < LOW_VALIDITY]
        L.append("Cells below 95 percent validity: " + ("; ".join(low) if low else "none") + ".")
        L += ["", "| context | estimand | contrast | accuracy diff | 95% CI | validity a | validity b | deviation |",
              "|---|---|---|---|---|---|---|---|"]
        rows = [r for r in g["primary"] + g["secondary"] if r["mode"] == "complete"]
        for r in rows:
            a, b = r["contrast"].split(" - ")
            ma, mb = cond.get((r["context"], a, 1)), cond.get((r["context"], b, 1))

            def v(m):
                if not m:
                    return "n/a"
                s = valid_share(m)
                return f"{100 * s:.2f}%" + ("*" if s < LOW_VALIDITY else "")
            flag = [d["when"] for d in dev if not d["affects"].get("conditions")
                    or {a, b} & set(d["affects"]["conditions"])]
            lo, hi = r.get("accuracy_ci95_low"), r.get("accuracy_ci95_high")
            L.append(f"| {r['context']} | {r.get('estimand')} | {r['contrast']} | {fmt_pp(r['accuracy_diff'])} | "
                     f"{fmt_pp(lo)} to {fmt_pp(hi)} | {v(ma)} | {v(mb)} | {', '.join(flag) or '-'} |")
        L.append("")
    L += ["## 3. Direct drift comparison (continuity model)", "",
          "s2h (the Study 1 uncited profile, byte for byte) on anthropic/claude-opus-4.6 with the Study 1 decoding, "
          "against the archived Study 1 C3 records of the same model and context (descriptive; protocol 1.2, "
          "CP1 reply Section 9 item 5). Accuracy in percent; item disagreement = share of items whose label differs.",
          "", "| model | context | pairs | accuracy s2h | accuracy Study 1 C3 | difference | item disagreement |",
          "|---|---|---|---|---|---|---|"]
    for g in groups:
        for d in g["drift"]:
            L.append(f"| {g['model_id']} | {d['context']} | {d['n_pairs']} | {100 * d['accuracy_s2h']:.2f} | "
                     f"{100 * d['accuracy_study1_c3']:.2f} | {fmt_pp(d['accuracy_difference'])} | "
                     f"{100 * d['item_disagreement']:.2f}% |")
    L.append("")
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Study 2 deviations and validity next to the results (offline)")
    ap.add_argument("--study-id", default="S2-2026")
    args = ap.parse_args(argv)
    out = REPO_ROOT / "analysis_study2" / args.study_id / "DEVIATIONS_AND_VALIDITY.md"
    study2_guard.refuse_protected_output(out)
    out.write_text(build(args.study_id), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
