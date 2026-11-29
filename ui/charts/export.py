"""Downloads of the Results screen (specification Section 6.4): chart, table, and all results. No Qt."""

from __future__ import annotations

import zipfile
from datetime import datetime
from pathlib import Path

from __about__ import VERSION
from ui import chart_style as CS
from ui.charts import CARDS, TABS, cards_for
from ui.data import tables as TB
from ui.data.tables import Table

CHART_FORMATS = ("png", "svg", "pdf")


def subtitle_for(spec, data, model) -> str:
    s = spec.subtitle
    if spec.per_model and model:
        s = f"{data.name(model)}. {s}" if s else data.name(model)
    return s


def file_stem(spec, data, model) -> str:
    stem = spec.id
    if spec.per_model and model:
        stem += "_" + TB.safe_name(data.name(model), 30)
    return stem


def save_chart(spec, data, model, path, fmt: str, png_dpi: int = 300):
    """One chart as PNG (300 dpi), SVG or PDF, with its title, subtitle and source line inside."""
    return CS.export(lambda fig: spec.draw(fig, data, model), path, fmt, spec.title, subtitle_for(spec, data, model),
                     data.source_line(), height_px=max(260, spec.height), png_dpi=png_dpi)


def table_of(spec, data, model) -> Table:
    t = spec.table(data, model)
    if spec.per_model and model:
        t = Table(f"{t.name}_{TB.safe_name(data.name(model), 20)}", f"{t.title} ({data.name(model)})", t.columns,
                  t.rows, t.note, t.formats)
    if data.source.get("practice"):
        from ui.data.runs import PRACTICE_LABEL
        t = Table(t.name, t.title, t.columns, t.rows, PRACTICE_LABEL, t.formats)
    return t


def about_sheet(data) -> dict:
    from ui.data.runs import PRACTICE_LABEL
    extra = {"Practice run": PRACTICE_LABEL} if data.source.get("practice") else {}
    return {"Source": data.source["label"], **extra, "Application": f"Emometria {VERSION}",
            "Made with": "Emometria Results screen", "Date": datetime.now().strftime("%Y-%m-%d")}


def save_table(spec, data, model, path, fmt: str):
    t = table_of(spec, data, model)
    if fmt == "csv":
        return TB.write_csv(t, path)
    return TB.write_xlsx([t], path, about=about_sheet(data))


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
                t = Table(f"{prefix}_{t.name}", t.title, t.columns, t.rows, t.note, t.formats)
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
        TB.write_xlsx(tables, out_dir / "tables" / "results.xlsx", about=about)
    if progress:
        progress("Building tables and charts", n, n)
    return {"tables": tables, "figures": figures}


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
