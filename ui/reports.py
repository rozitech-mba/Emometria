"""
The three reports of 1.0.0 as formatted documents (specification Section 5A, Reports):
the analysis report (analysis_report.txt), the statistical report
(statistical_report.txt and stats_report.json) and the model comparison report
(the Compare Models console report and comparison_report.json).

A document is a list of blocks: ("h1", text), ("h2", text), ("p", text),
("table", Table). It is shown in the application as HTML and saved as PDF
(through ui/pdf.py, Qt), Word (python-docx), plain text (the 1.0.0 text,
unchanged) and JSON where the 1.0.0 module writes one. No Qt here.
"""

from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path

from __about__ import VERSION
from ui import tokens as T
from ui.charts import accuracy as CA, emotions as CE, models as CM, statistics as CSt
from ui.data.tables import Table

FIXED_DOCX_TIME = datetime(2026, 1, 1, 0, 0, 0)

REPORTS = (
    ("analysis", "Analysis report", "Analyse Results (analyse_results.py)", True),
    ("statistical", "Statistical report", "Statistical Analysis (statistical_analysis.py)", True),
    ("comparison", "Model comparison report", "Compare Models (compare_models.py)", False),
)


def _pct(v):
    return None if v is None else round(100 * v, 2)


def analysis_doc(d, model) -> list:
    a = d.analysis(model)
    name = d.name(model)
    doc = [("h1", f"Analysis report: {name}"), ("p", f"{d.source_line()}. Made by Analyse Results (analyse_results.py), "
                                                     "the same numbers as analysis_report.txt.")]
    if a.get("empty"):
        return doc + [("p", f"No result files were found in {a['dir']}.")]
    s = a["report"]["summary"]
    doc += [("p", f"Cultures loaded: {', '.join(s['cultures_loaded'])}. Conditions loaded: "
                  f"{', '.join(str(c) for c in s['conditions_loaded'])}.")]
    if a["warnings"]:
        doc += [("h2", "Data warnings"), ("p", "; ".join(a["warnings"]))]
    doc += [("h2", "Overall accuracy and macro-F1 by condition"), ("table", CA.table_by_condition(d, model)),
            ("h2", "Marginal gains by culture"), ("table", CA.table_marginal(d, model)),
            ("h2", "Accuracy by culture and condition"), ("table", CA.table_grouped(d, model)),
            ("h2", "Error severity by condition"), ("p", "Mild: the same sentiment as the gold label; severe: the "
                                                         "sentiment crossed."),
            ("table", CE.table_severity(d, model)),
            ("h2", "Completeness"), ("table", CA.table_completeness(d, model))]
    return doc


def statistical_doc(d, model) -> list:
    s = d.stats(model)
    name = d.name(model)
    doc = [("h1", f"Statistical report: {name}"),
           ("p", f"{d.source_line()}. Made by Statistical Analysis (statistical_analysis.py): Cochran's Q, McNemar "
                 "tests with Bonferroni correction, Cohen's h, bootstrap intervals of the differences (10,000 "
                 "resamples, seed 42) and Page's trend test; the same numbers as statistical_report.txt and "
                 "stats_report.json.")]
    if s.get("empty"):
        return doc + [("p", s.get("error", "No result files were found."))]
    doc += [("h2", "Summary"), ("table", CSt.table_summary(d, model)),
            ("h2", "Accuracy per condition"), ("table", CSt.table_accuracies(d, model)),
            ("h2", "Normality check"), ("table", CSt.table_normality(d, model)),
            ("h2", "Omnibus test (Cochran's Q)"), ("table", CSt.table_omnibus(d, model)),
            ("h2", "Planned contrasts"), ("table", CSt.table_tests(d, model)),
            ("h2", "Monotonic trend (Page's L)"), ("table", CSt.table_trend(d, model))]
    return doc


def comparison_doc(d, model=None) -> list:
    c = d.comparison()
    doc = [("h1", "Model comparison report"),
           ("p", f"{d.source_line()}. Made by Compare Models (compare_models.py); the same numbers as "
                 "comparison_report.json and the console report.")]
    if c.get("empty"):
        return doc + [("p", "No model folders with result files were found.")]
    doc += [("h2", "Completeness grid"), ("table", CM.table_completeness(d)),
            ("h2", "Cost summary in tokens"), ("table", CM.table_tokens(d)),
            ("h2", "Rankings"), ("table", CM.table_rankings(d)),
            ("h2", "Summary per model"), ("table", CM.table_summary(d)),
            ("h2", "Model agreement"), ("table", CM.table_agreement(d)),
            ("h2", "Condition interaction"), ("table", CM.table_interaction(d)),
            ("h2", "Best model per culture and condition"), ("table", CM.table_best(d))]
    return doc


def document(kind: str, d, model=None) -> list:
    return {"analysis": analysis_doc, "statistical": statistical_doc, "comparison": comparison_doc}[kind](d, model)


def legacy_text(kind: str, d, model=None) -> str:
    """The plain text the 1.0.0 window wrote (analysis_report.txt, statistical_report.txt) or printed."""
    if kind == "analysis":
        a = d.analysis(model)
        return a.get("text", "")
    if kind == "statistical":
        return d.stats(model).get("text", "")
    return d.comparison().get("text", "")


def legacy_json(kind: str, d, model=None):
    """stats_report.json and comparison_report.json as 1.0.0 wrote them; None for the analysis report."""
    if kind == "statistical":
        s = d.stats(model)
        return None if s.get("empty") else json.dumps(s["report"], indent=2, ensure_ascii=False)
    if kind == "comparison":
        c = d.comparison()
        return None if c.get("empty") else json.dumps(c["report"], indent=2, ensure_ascii=False)
    return None


# ---------------------------------------------------------------------------
# Formats
# ---------------------------------------------------------------------------
def _fmt(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        if v != 0 and abs(v) < 0.001:
            return f"{v:.2e}"
        return f"{v:.4f}".rstrip("0").rstrip(".") if abs(v) < 1000 else f"{v:,.1f}"
    if isinstance(v, int):
        return f"{v:,}"
    return str(v)


def to_html(doc: list, title_family: str = T.SERIF, body_family: str = T.SANS) -> str:
    css = (f"body {{ font-family: '{body_family}'; color: {T.TEXT}; font-size: 10pt; }}"
           f"h1 {{ font-family: '{title_family}'; color: {T.INK}; font-size: 18pt; font-weight: 600; margin: 0 0 6px 0; }}"
           f"h2 {{ font-family: '{title_family}'; color: {T.INK}; font-size: 13pt; font-weight: 600; margin: 16px 0 6px 0; }}"
           f"p {{ margin: 4px 0 8px 0; line-height: 140%; }}"
           f"table {{ border-collapse: collapse; margin: 4px 0 10px 0; }}"
           f"th {{ background: {T.INK}; color: {T.WHITE}; font-weight: 600; padding: 4px 6px; text-align: left; }}"
           f"td {{ border-bottom: 1px solid {T.HAIRLINE}; padding: 3px 6px; }}")
    out = [f"<html><head><style>{css}</style></head><body>"]
    for kind, val in doc:
        if kind in ("h1", "h2"):
            out.append(f"<{kind}>{html.escape(val)}</{kind}>")
        elif kind == "p":
            out.append(f"<p>{html.escape(val)}</p>")
        elif kind == "table":
            out.append('<table cellspacing="0" cellpadding="3" width="100%">')
            out.append("<tr>" + "".join(f"<th>{html.escape(str(c))}</th>" for c in val.columns) + "</tr>")
            for r in val.rows:
                out.append("<tr>" + "".join(f"<td>{html.escape(_fmt(v))}</td>" for v in r) + "</tr>")
            out.append("</table>")
    out.append("</body></html>")
    return "".join(out)


def to_docx(doc: list, path: Path) -> Path:
    """Word file with headings and tables; document properties fixed so the file depends on the content only."""
    import docx
    from docx.shared import Pt, RGBColor

    def rgb(hex_colour):
        h = hex_colour.lstrip("#")
        return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    d = docx.Document()
    cp = d.core_properties
    cp.author = "Emometria"
    cp.last_modified_by = "Emometria"
    cp.created = FIXED_DOCX_TIME
    cp.modified = FIXED_DOCX_TIME
    cp.revision = 1
    styles = d.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(10)
    for kind, val in doc:
        if kind == "h1":
            h = d.add_heading(val, level=1)
            for r in h.runs:
                r.font.color.rgb = rgb(T.INK)
        elif kind == "h2":
            h = d.add_heading(val, level=2)
            for r in h.runs:
                r.font.color.rgb = rgb(T.INK)
        elif kind == "p":
            d.add_paragraph(val)
        elif kind == "table":
            t = d.add_table(rows=1, cols=len(val.columns))
            t.style = "Light Grid Accent 1"
            for i, c in enumerate(val.columns):
                t.rows[0].cells[i].text = str(c)
            for r in val.rows:
                cells = t.add_row().cells
                for i, v in enumerate(r[:len(val.columns)]):
                    cells[i].text = _fmt(v)
            for row in t.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for run in p.runs:
                            run.font.size = Pt(8)
            d.add_paragraph("")
    d.save(str(path))
    from ui.data.tables import _normalise_zip
    _normalise_zip(Path(path).read_bytes(), Path(path))
    return Path(path)


def to_text(doc: list) -> str:
    """A plain-text rendering of a document (used where no 1.0.0 text exists, such as the README)."""
    lines = []
    for kind, val in doc:
        if kind == "h1":
            lines += [val, "=" * len(val), ""]
        elif kind == "h2":
            lines += ["", val, "-" * len(val)]
        elif kind == "p":
            lines += [val, ""]
        elif kind == "table":
            lines.append(" | ".join(str(c) for c in val.columns))
            for r in val.rows:
                lines.append(" | ".join(_fmt(v) for v in r))
            lines.append("")
    return "\n".join(lines) + "\n"
