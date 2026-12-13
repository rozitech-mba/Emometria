"""Downloads of the Results screen (specification Section 6.4): chart, table, and all results. No Qt."""

from __future__ import annotations

import zipfile
from datetime import datetime
from pathlib import Path

from __about__ import VERSION
from ui import chart_style as CS
from ui.charts import CARDS, TABS, cards_for
from ui.data import tables as TB
from dataclasses import replace

from ui.data.tables import Table

CHART_FORMATS = ("png", "svg", "pdf")


def n_text(spec, data, model) -> str:
    """The n of a card, computed from the data it draws (round 3, B2)."""
    from ui.charts import ncount
    return ncount.text(ncount.n_parts(spec.id, data, model))


def subtitle_for(spec, data, model) -> str:
    s = spec.subtitle(data, model) if callable(spec.subtitle) else spec.subtitle
    n = n_text(spec, data, model)
    if n:
        s = f"{s.rstrip('.')}; {n}." if s else f"{n}."
    if spec.per_model and model:
        s = f"{data.name(model)}. {s}" if s else data.name(model)
    return s


def file_stem(spec, data, model) -> str:
    stem = spec.id
    if spec.per_model and model:
        from ui.data.contexts import sheet_model
        stem += "_" + sheet_model(model)
    return stem


def models_of(spec, data, model) -> list:
    """The model folders a chart or table draws from."""
    if hasattr(data, "models_of"):              # Study 2 and Study 2b name the models of each card
        return data.models_of(spec)
    return [model] if (spec.per_model and model) else list(data.models)


def study_of(data) -> str:
    if data.kind == "archive" and data.is_study1():
        return "Study 1"
    return data.source["label"]


def source_line(spec, data, model, sheet: str = None) -> str:
    """Study, Emometria version, the table (sheet) drawn from, and the model identifiers as sent (round 2, C3)."""
    from ui.data.contexts import model_id
    sheet = sheet or (table_of(spec, data, model).name if spec.table is not None else spec.id)
    ids = ", ".join(model_id(m) for m in models_of(spec, data, model))
    line = f"Source: {study_of(data)}, Emometria {VERSION}, table {sheet}"
    if ids:
        line += f"; model{'s' if ',' in ids else ''} {ids}"
    n = n_text(spec, data, model)
    if n:
        line += f"; {n}"
    if data.source.get("practice"):
        from ui.data.runs import PRACTICE_LABEL
        line += f". {PRACTICE_LABEL}"
    return line


def save_chart(spec, data, model, path, fmt: str, png_dpi: int = 300):
    """One chart as PNG (300 dpi), SVG or PDF, with its title, subtitle and full source line inside."""
    return CS.export(lambda fig: spec.draw(fig, data, model), path, fmt, spec.title, subtitle_for(spec, data, model),
                     source_line(spec, data, model), height_px=max(260, spec.height), png_dpi=png_dpi)


def table_of(spec, data, model) -> Table:
    """The table of a card; per-model tables get a short model token, so a sheet name is never cut (F2)."""
    from ui.data.contexts import model_id, sheet_model
    t = spec.table(data, model)
    meta = dict(t.meta)
    meta["n"] = n_text(spec, data, model) or meta.get("n", "")           # B2: the Index takes the computed n
    chart_of = spec.extra.get("chart_of")                                  # E9: the chart drawn from this table
    if chart_of:
        from ui.charts import BY_ID
        meta.setdefault("chart", f"{file_stem(BY_ID[chart_of], data, model)}.png")
    meta.setdefault("chart", f"{file_stem(spec, data, model)}.png" if spec.draw is not None else "")
    meta.setdefault("models", ", ".join(model_id(m) for m in models_of(spec, data, model)))
    if spec.per_model and model:
        t = replace(t, name=f"{t.name}_{sheet_model(model)}", title=f"{t.title} ({data.name(model)})")
    t = replace(t, meta=meta)
    if data.source.get("practice"):
        from ui.data.runs import PRACTICE_LABEL
        t = replace(t, note=PRACTICE_LABEL)
    return t


def about_sheet(data) -> dict:
    """F1: author line, ORCID iD, citation, licence note for the CuLEmo texts and the model identifiers."""
    from ui.data import identity as I
    from ui.data.about import citation
    from ui.data.contexts import model_id
    from ui.data.runs import PRACTICE_LABEL
    extra = {"Practice run": PRACTICE_LABEL} if data.source.get("practice") else {}
    return {"Source": data.source["label"], **extra, "Application": f"Emometria {VERSION}",
            "Made with": "Emometria Results screen", "Date": datetime.now().strftime("%Y-%m-%d"),
            "Author": f"{I.AUTHOR}, {I.AFFILIATION}", "ORCID iD": I.ORCID, "Citation": citation(),
            "Licence of the scenario texts": "CuLEmo scenario texts " + dict(I.LICENCES)["CuLEmo scenario texts"],
            "Models": ", ".join(model_id(m) for m in data.models),
            "Units": "Shares in percent, differences in percentage points; each column header names its unit; "
                     "cells hold exact values"}


def save_table(spec, data, model, path, fmt: str):
    t = table_of(spec, data, model)
    if fmt == "csv":
        return TB.write_csv(t, path)
    return TB.write_xlsx([t], path, about=about_sheet(data), index=True)


def all_outputs(data, progress=None, fixed_date: str = None):
    """Yield (kind, spec, model) for every chart and table of every tab and model of a source."""
    items = []
    for tab, _ in TABS:
        for spec in cards_for(tab, data):
            models = data.models if spec.per_model else [None]
            for m in models:
                items.append((spec, m))
    return items


def build_all(data, out_dir: Path, progress=None, formats=CHART_FORMATS, about_date: str = None, prefix: str = "",
              png_dpi: int = 300, write_workbook: bool = True):
    """Write every table (one workbook and CSV files) and every chart in the given formats into out_dir.

    Returns {"tables": [paths], "figures": [paths]}.
    """
    out_dir = Path(out_dir)
    (out_dir / "tables" / "csv").mkdir(parents=True, exist_ok=True)
    (out_dir / "figures").mkdir(parents=True, exist_ok=True)
    items = all_outputs(data)
    tables, figures = [], []
    n = len(items)
    for i, (spec, m) in enumerate(items):
        if progress:
            progress(f"Building tables and charts: {spec.title}", i, n)
        if spec.table is not None:
            t = table_of(spec, data, m)
            if prefix:
                t = replace(t, name=f"{prefix}_{t.name}")
            tables.append(t)
            TB.write_csv(t, out_dir / "tables" / "csv" / f"{t.name}.csv")
        if spec.draw is not None:
            stem = (f"{prefix}_" if prefix else "") + file_stem(spec, data, m)
            for fmt in formats:
                figures.append(save_chart(spec, data, m, out_dir / "figures" / f"{stem}.{fmt}", fmt, png_dpi))
    about = about_sheet(data)
    if about_date is not None:
        about["Date"] = about_date
    if write_workbook:
        TB.write_xlsx(tables, out_dir / "tables" / "results.xlsx", about=about, index=True)
    if progress:
        progress("Building tables and charts", n, n)
    return {"tables": tables, "figures": figures}


def download_all_closed_study(src: dict, zip_path: Path, work_dir: Path, progress=None):
    """'Download all results' of Study 2 or Study 2b (Codex review of 1.1.0, section 3): the study's own exporter
    (export_bundle.study2_outputs: every table as CSV, one workbook, every chart in three formats)."""
    import export_bundle as EB
    work_dir = Path(work_dir)
    if progress:
        progress("Building tables and charts", 0, 1)
    tables = EB.study2_outputs(src, work_dir, CHART_FORMATS, 300)
    TB.write_xlsx(tables, work_dir / "tables" / "results.xlsx", about=EB._about([src], []), index=True)
    files = sorted(p for p in work_dir.rglob("*") if p.is_file())
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for i, f in enumerate(files):
            if progress:
                progress("Packing the zip file", i, len(files))
            z.write(f, f.relative_to(work_dir).as_posix())
    return Path(zip_path), {"tables": sorted(work_dir.glob("tables/csv/*.csv")) + [work_dir / "tables" / "results.xlsx"],
                            "figures": sorted((work_dir / "figures").glob("*"))}


def download_all(data, zip_path: Path, work_dir: Path, progress=None):
    """'Download all results': one zip with every table (Excel and CSV) and every chart in three formats."""
    res = build_all(data, work_dir, progress)
    zip_path = Path(zip_path)
    files = sorted(p for p in Path(work_dir).rglob("*") if p.is_file())
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for i, p in enumerate(files):
            if progress:
                progress("Packing the zip file", i, len(files))
            z.write(p, p.relative_to(work_dir).as_posix())
    return zip_path, res
