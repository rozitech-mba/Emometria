"""
The 1.0.0 analyses, computed by the legacy modules themselves (specification Section 5A).

Nothing here re-derives a number: every quantity comes from a function of
analyse_results.py, visualize_results.py, statistical_analysis.py or
compare_models.py. Their printed reports are captured as text, exactly as the
1.0.0 window captured them for "Print to Log" and "Export to File".
"""

from __future__ import annotations

import contextlib
import io
from pathlib import Path


def _quiet(fn, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        value = fn(*args, **kwargs)
    return value, buf.getvalue()


def analysis(model_dir) -> dict:
    """Analyse Results for one model folder: report, report text (analysis_report.txt), warnings."""
    import analyse_results as A
    results, load_log = _quiet(A.load_results, Path(model_dir))
    if not results:
        return {"empty": True, "dir": str(model_dir)}
    report = A.analyse(results)
    _, text = _quiet(A.print_report, report)
    warnings = [line.strip()[len("WARNING:"):] for line in load_log.splitlines() if line.strip().startswith("WARNING:")]
    return {"empty": False, "dir": str(model_dir), "results": results, "report": report, "text": text,
            "warnings": warnings, "completeness": A.check_completeness(results)}


def visual(model_dir) -> dict:
    """The data the Visualize Results figures are drawn from, and their warnings."""
    import visualize_results as V
    results = V.load_results(Path(model_dir))
    ok, warnings = V.validate_results(results)
    return {"results": results, "complete": ok, "warnings": warnings}


def statistics(model_dir) -> dict:
    """Statistical Analysis for one model folder: report (stats_report.json) and text (statistical_report.txt)."""
    import statistical_analysis as St
    results = St.load_results(Path(model_dir))
    if not results:
        return {"empty": True}
    try:
        report, text = _quiet(St.run_analysis, results)
    except Exception as e:  # noqa: BLE001 (incomplete folders make the 1.0.0 arrays unequal)
        return {"empty": True, "error": f"The statistical tests need all four conditions with the same scenarios "
                                       f"in every context ({type(e).__name__})."}
    return {"empty": False, "report": report, "text": text}


def comparison(root, models=None) -> dict:
    """Compare Models over every model folder of a results source (or only the given folders)."""
    import compare_models as C
    all_results = C.discover_models(Path(root))
    if models is not None:
        all_results = {m: r for m, r in all_results.items() if m in set(models)}
    if not all_results:
        return {"empty": True}
    _, grid_text = _quiet(C.print_completeness_grid, all_results)
    _, cost_text = _quiet(C.print_cost_summary, all_results)
    per_model = C.analyse_per_model(all_results)
    agree = C.model_agreement(all_results)
    diff = C.item_difficulty(all_results)
    interact = C.condition_interaction(per_model)
    best = C.best_model_per_slot(per_model)
    _, rank_text = _quiet(C.print_rankings, per_model)
    report = C.build_report(per_model, agree, diff, interact, best)
    usage = {}
    for model, results in all_results.items():
        items = [r for cd in results.values() for its in cd.values() for r in its]
        usage[model] = C.token_usage(items)
    return {"empty": False, "all_results": all_results, "per_model": per_model, "agree": agree,
            "difficulty": diff, "interaction": interact, "best": best, "report": report, "usage": usage,
            "text": grid_text + cost_text + rank_text}


def legacy_figures_visualize(model_dir, out_dir, fmt: str, log=print) -> list:
    """Write the seven Visualize Results files exactly as 1.0.0 _visualize_worker did."""
    import visualize_results as V
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    V.setup_style()
    results = V.load_results(Path(model_dir))
    conditions = sorted(set(c for cd in results.values() for c in cd.keys()))
    written = []
    for fn, name in ((V.plot_grouped_accuracy, "grouped_accuracy"), (V.plot_marginal_gains, "marginal_gains"),
                     (V.plot_accuracy_trend, "accuracy_trend"), (V.plot_error_severity, "error_severity"),
                     (V.plot_per_emotion_accuracy, "per_emotion_accuracy"), (V.plot_summary_table, "summary_table")):
        _quiet(fn, results, out_dir / f"{name}.{fmt}")
        written.append(out_dir / f"{name}.{fmt}")
        log(f"Saved {name}.{fmt}")
    for cond in conditions:
        _quiet(V.plot_confusion_matrix, results, cond, out_dir / f"confusion_cond{cond}.{fmt}")
        written.append(out_dir / f"confusion_cond{cond}.{fmt}")
        log(f"Saved confusion_cond{cond}.{fmt}")
    _reset_style()
    return written


def legacy_figures_statistics(report: dict, json_path, out_dir, fmt: str, log=print) -> list:
    """Write stats_report.json (when missing) and the five Statistical Plots files as 1.0.0 did."""
    import json
    import statistical_visualization as SV
    json_path, out_dir = Path(json_path), Path(out_dir)
    if not json_path.is_file():
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        log(f"Stats report saved to {json_path}")
    report = json.loads(json_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    SV.setup_style()
    written = []
    for fn, name in ((SV.plot_forest, "forest_plot"), (SV.plot_effect_sizes, "effect_sizes"),
                     (SV.plot_trend_significance, "trend_significance"), (SV.plot_omnibus_summary, "omnibus_summary"),
                     (SV.plot_contrast_detail, "contrast_detail")):
        _quiet(fn, report, out_dir / f"{name}.{fmt}")
        written.append(out_dir / f"{name}.{fmt}")
        log(f"Saved {name}.{fmt}")
    _reset_style()
    return written


def legacy_figures_compare(cmp: dict, out_dir, fmt: str, export_report: bool, log=print) -> list:
    """Write the Compare Models figure files and comparison_report.json as 1.0.0 _compare_models_worker did."""
    import json
    import compare_models as C
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    C.setup_style()
    pm, ar = cmp["per_model"], cmp["all_results"]
    steps = ((C.fig_accuracy_grid, (pm, ar, out_dir, fmt)), (C.fig_model_by_condition, (pm, out_dir, fmt)),
             (C.fig_enrichment_gain, (pm, out_dir, fmt)), (C.fig_slope_chart, (pm, out_dir, fmt)),
             (C.fig_marginal_heatmap, (pm, out_dir, fmt)), (C.fig_agreement_matrix, (cmp["agree"], ar, out_dir, fmt)),
             (C.fig_item_difficulty, (cmp["difficulty"], out_dir, fmt)), (C.fig_summary_table, (pm, out_dir, fmt)))
    for i, (fn, args) in enumerate(steps, start=1):
        _quiet(fn, *args)
        log(f"Figure {i} saved")
    if export_report:
        p = out_dir / "comparison_report.json"
        p.write_text(json.dumps(cmp["report"], indent=2, ensure_ascii=False))
        log(f"JSON report saved to {p}")
    _reset_style()
    return sorted(out_dir.glob(f"*.{fmt}"))


def _reset_style():
    """The legacy setup_style() functions change matplotlib's global settings; restore the defaults."""
    import matplotlib as mpl
    mpl.rcParams.update({k: v for k, v in mpl.rcParamsDefault.items() if k != "backend"})
