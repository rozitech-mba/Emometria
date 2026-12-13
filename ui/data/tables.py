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
    name: str                 # file-safe name, also the Excel sheet name (designed to fit 31 characters)
    title: str
    columns: list
    rows: list
    note: str = ""
    formats: dict = field(default_factory=dict)  # legacy: column -> format string (kept for old callers)
    kinds: dict = field(default_factory=dict)    # column -> kind of ui.format (share, points, p, stat, count, ...)
    meta: dict = field(default_factory=dict)     # for the Index sheet: chart, n, unit, models

    def kind(self, column) -> str:
        return self.kinds.get(column, "text")

    def headers(self) -> list:
        """Column names with their unit (percent, points) for CSV and the workbook."""
        from ui import format as F
        return [F.header(c, self.kind(c)) for c in self.columns]

    def display_rows(self) -> list:
        """Every cell as the screen and the reports show it; every number passes through ui.format."""
        from ui import format as F
        out = []
        for r in self.rows:
            line = []
            for c, v in zip(self.columns, r):
                k = self.kinds.get(c)
                if k is None and isinstance(v, (int, float)) and not isinstance(v, bool):
                    k = "count" if isinstance(v, int) else "stat"
                line.append(F.cell(v, k or "text"))
            out.append(line)
        return out

    def display_columns(self) -> list:
        return self.headers()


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
    """Exact values in percent and percentage points, the unit in the header."""
    from ui import format as F
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    from ui.data.runs import PRACTICE_LABEL
    if table.note == PRACTICE_LABEL:
        buf.write(f"# {PRACTICE_LABEL}\n")   # E3: a practice table never travels without its label
    w.writerow(table.headers())
    for r in table.rows:
        w.writerow([_cell(F.workbook_value(v, table.kind(c))) for c, v in zip(table.columns, r)])
    return buf.getvalue().encode("utf-8")


def write_csv(table: Table, path: Path) -> Path:
    Path(path).write_bytes(to_csv_bytes(table))
    return Path(path)


class SheetNameTooLong(ValueError):
    pass


def _sheet_title(name: str, used: set, strict: bool = False) -> str:
    base = re.sub(r"[\[\]\*\?/\\:]", "_", name)
    if len(base) > 31:
        if strict:
            raise SheetNameTooLong(f"sheet name longer than 31 characters: {base}")
        base = base[:31]
    base = base or "Sheet"
    title, k = base, 2
    while title.lower() in used:
        suffix = f"_{k}"
        title = base[:31 - len(suffix)] + suffix
        k += 1
    used.add(title.lower())
    return title


def write_xlsx(tables: list, path: Path, about: dict = None, index: bool = False, strict_names: bool = False) -> Path:
    """One workbook, one sheet per table; "Index" first when index is set, then "About" when about is given.

    Cells hold the exact value (percent and percentage points for shares and differences) and show it through a
    number format, so a p-value below 0.0001 is kept as computed and reads "< 0.0001".
    """
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from ui import format as F
    wb = Workbook()
    wb.properties.creator = "Emometria"
    wb.properties.created = FIXED_TIME
    wb.properties.modified = FIXED_TIME
    wb.properties.lastModifiedBy = "Emometria"
    used = {"index", "about"}          # one set for the whole workbook, so that the Index names the real sheets
    from ui.data.runs import PRACTICE_LABEL
    if any(t.note == PRACTICE_LABEL for t in tables):
        about = {**(about or {}), "Practice run": PRACTICE_LABEL}
    titles = [None] * len(tables)
    for i, t in enumerate(tables):                         # names first, so the Index can list them
        titles[i] = _sheet_title(t.name, used, strict_names)
    first = wb.active
    sheets_before = []
    if index:
        first.title = "Index"
        first.append(["Sheet", "Title", "Chart file", "n", "Unit", "Model identifier"])
        for c in first[1]:
            c.font = Font(bold=True)
        for t, title in zip(tables, titles):
            m = t.meta or {}
            first.append([title, t.title, m.get("chart", ""), m.get("n", ""), m.get("unit", ""), m.get("models", "")])
        for col, wdt in zip("ABCDEF", (34, 70, 44, 30, 26, 60)):
            first.column_dimensions[col].width = wdt
        first.freeze_panes = "A2"                      # round 3, E9: the header row stays in view
        sheets_before.append(first)
    if about is not None:
        ab = first if not index else wb.create_sheet()
        ab.title = "About"
        ab.append(["Field", "Value"])
        ab["A1"].font = Font(bold=True)
        ab["B1"].font = Font(bold=True)
        for k, v in about.items():
            ab.append([str(k), _cell(v)])
        ab.column_dimensions["A"].width = 24
        ab.column_dimensions["B"].width = 100
        for row in ab.iter_rows(min_row=2):
            row[1].alignment = Alignment(wrap_text=True, vertical="top")
        sheets_before.append(ab)
    if sheets_before:
        sheets = [wb.create_sheet() for _ in tables]
    else:
        sheets = [first] + [wb.create_sheet() for _ in tables[1:]]
    for ws, t, title in zip(sheets, tables, titles):
        ws.title = title
        ws.append(t.headers())
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in t.rows:
            ws.append([("yes" if v else "no") if isinstance(v, bool) else F.workbook_value(v, t.kind(c))
                       for c, v in zip(t.columns, r)])
        for j, col in enumerate(t.columns, start=1):
            fmt = F.XLSX_FORMAT.get(t.kind(col))
            if fmt:
                for row in ws.iter_rows(min_row=2, min_col=j, max_col=j):
                    for cell in row:
                        if isinstance(cell.value, (int, float)) and not isinstance(cell.value, bool):
                            cell.number_format = fmt
        disp = t.display_rows()
        for i, col in enumerate(t.headers(), start=1):
            width = max([len(str(col))] + [len(r[i - 1]) for r in disp[:200] if i - 1 < len(r)])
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
