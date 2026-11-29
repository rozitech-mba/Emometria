"""
Tables: one structure for every table card, written as CSV or Excel.

Both writers are deterministic: the same table gives the same bytes. Excel
workbooks get fixed document properties and fixed zip entry times (openpyxl
would otherwise stamp the current time), so that a bundle built twice from the
same data has identical checksums.
"""

from __future__ import annotations

import csv
import io
import re
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

FIXED_TIME = datetime(2026, 1, 1, 0, 0, 0)
ZIP_TIME = (2026, 1, 1, 0, 0, 0)


@dataclass
class Table:
    name: str                 # file-safe name, also the Excel sheet name
    title: str
    columns: list
    rows: list
    note: str = ""
    formats: dict = field(default_factory=dict)  # column -> format string for display, e.g. "{:.1%}"

    def display_rows(self) -> list:
        out = []
        for r in self.rows:
            line = []
            for c, v in zip(self.columns, r):
                fmt = self.formats.get(c)
                if fmt and isinstance(v, (int, float)) and not isinstance(v, bool):
                    line.append(fmt.format(v))
                else:
                    line.append("" if v is None else str(v))
            out.append(line)
        return out


def safe_name(text: str, limit: int = 60) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_").lower()
    return s[:limit] or "table"


def _cell(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return repr(round(v, 10))
    return str(v)


def to_csv_bytes(table: Table) -> bytes:
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    from ui.data.runs import PRACTICE_LABEL
    if table.note == PRACTICE_LABEL:
        buf.write(f"# {PRACTICE_LABEL}\n")   # E3: a practice table never travels without its label
    w.writerow(table.columns)
    for r in table.rows:
        w.writerow([_cell(v) for v in r])
    return buf.getvalue().encode("utf-8")


def write_csv(table: Table, path: Path) -> Path:
    Path(path).write_bytes(to_csv_bytes(table))
    return Path(path)


def _sheet_title(name: str, used: set) -> str:
    base = re.sub(r"[\[\]\*\?/\\:]", "_", name)[:31] or "Sheet"
    title, k = base, 2
    while title.lower() in used:
        suffix = f"_{k}"
        title = base[:31 - len(suffix)] + suffix
        k += 1
    used.add(title.lower())
    return title


def write_xlsx(tables: list, path: Path, about: dict = None) -> Path:
    """One workbook, one sheet per table; a first sheet "About" when about is given."""
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    wb.properties.creator = "Emometria"
    wb.properties.created = FIXED_TIME
    wb.properties.modified = FIXED_TIME
    wb.properties.lastModifiedBy = "Emometria"
    used = set()
    first = wb.active
    from ui.data.runs import PRACTICE_LABEL
    if any(t.note == PRACTICE_LABEL for t in tables):
        about = {**(about or {}), "Practice run": PRACTICE_LABEL}
    if about is not None:
        first.title = _sheet_title("About", used)
        first.append(["Field", "Value"])
        first["A1"].font = Font(bold=True)
        first["B1"].font = Font(bold=True)
        for k, v in about.items():
            first.append([str(k), _cell(v)])
        first.column_dimensions["A"].width = 24
        first.column_dimensions["B"].width = 90
        sheets = [wb.create_sheet() for _ in tables]
    else:
        sheets = [first] + [wb.create_sheet() for _ in tables[1:]]
    for ws, t in zip(sheets, tables):
        ws.title = _sheet_title(t.name, used)
        ws.append(list(t.columns))
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in t.rows:
            ws.append([("yes" if v else "no") if isinstance(v, bool) else v for v in r])
        for i, col in enumerate(t.columns, start=1):
            width = max([len(str(col))] + [len(_cell(r[i - 1])) for r in t.rows[:200] if i - 1 < len(r)])
            ws.column_dimensions[ws.cell(1, i).column_letter].width = min(60, max(10, width + 2))
    buf = io.BytesIO()
    wb.save(buf)
    return _normalise_zip(buf.getvalue(), Path(path))


def _normalise_zip(data: bytes, path: Path) -> Path:
    """Rewrite a zip with fixed entry times and order, so the bytes depend on the content only."""
    src = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            zi = zipfile.ZipInfo(info.filename, ZIP_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o600 << 16
            payload = src.read(info.filename)
            if info.filename == "docProps/core.xml":
                # openpyxl stamps the save time as "modified"; use the fixed time instead.
                payload = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                                 rb"\g<1>" + FIXED_TIME.strftime("%Y-%m-%dT%H:%M:%SZ").encode() + rb"\g<2>", payload)
            dst.writestr(zi, payload)
    Path(path).write_bytes(out.getvalue())
    return Path(path)
