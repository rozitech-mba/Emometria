"""
Emometria, Study 2b analysis entry point (docs/STUDY2B_PROTOCOL.md Section 3.3).

Runs the unchanged Study 2 analysis (study2_analysis.analyse_study, resampling in tools/study1_reference.py,
seed 42) on S2B-2026 only. It refuses the pilot S2B-PILOT, every Study 2 study id, and every path that lies in
a Study 2 study folder, so that no Study 2b command can read or write Study 2 data.

    python study2b_analyse.py --study-id S2B-2026          # writes analysis_study2/S2B-2026/
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import study2_config as s2cfg
import study2b_guard as s2b
from study2_analysis import AnalysisRefused, analyse_study

REPO_ROOT = Path(__file__).resolve().parent


def check_request(study_id: str, paths) -> None:
    """Raise AnalysisRefused unless this is an analysis of S2B-2026 on Study 2b paths."""
    if study_id == s2cfg.STUDY2B_PILOT_ID:
        raise AnalysisRefused("Refused: the pilot (S2B-PILOT) is ineligible for analysis (protocol Section 3.4).")
    if study_id != s2cfg.STUDY2B_RESEARCH_ID:
        raise AnalysisRefused(f"Refused: this entry point analyses {s2cfg.STUDY2B_RESEARCH_ID} only, not {study_id}.")
    try:
        s2b.refuse_study2_paths(study_id, paths)
    except s2b.Study2PathRefused as e:
        raise AnalysisRefused(str(e)) from e


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emometria Study 2b analysis (offline)")
    ap.add_argument("--study-id", required=True)
    ap.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    ap.add_argument("--results-dir", default=str(REPO_ROOT / "results"))
    ap.add_argument("--data-dir", default=str(REPO_ROOT / "data"))
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir) if args.out_dir else REPO_ROOT / "analysis_study2" / args.study_id
    try:
        check_request(args.study_id, (args.runs_root, args.results_dir, args.data_dir, out_dir))
        analyse_study(args.study_id, Path(args.runs_root), out_dir, Path(args.results_dir), Path(args.data_dir))
    except AnalysisRefused as e:
        print(str(e))
        return 2
    print(f"Wrote {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
