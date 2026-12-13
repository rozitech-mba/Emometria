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


MAX_COLS = 7        # what an A4 page in portrait holds without breaking a word or a number


def fit(t: Table, max_cols: int = MAX_COLS) -> list:
    """E1: a table that fits an A4 page without breaking a word or a number: wide tables are split into blocks
    of at most max_cols columns, each repeating the first column (the same in Word)."""
    if len(t.columns) <= max_cols:
        return [t]
    from dataclasses import replace
    keep = 1 if len(t.columns) < 3 or t.kind(t.columns[1]) != "text" else 2   # the label columns stay
    rest = list(range(keep, len(t.columns)))
    step = max_cols - keep
    out = []
    for i in range(0, len(rest), step):
        idx = list(range(keep)) + rest[i:i + step]
        out.append(replace(t, columns=[t.columns[j] for j in idx], rows=[[r[j] for j in idx] for r in t.rows]))
    return out


def tables(t: Table) -> list:
    return [("table", x) for x in fit(t)]


def contrast_blocks(d, model) -> list:
    """E1: the planned contrasts as one block per contrast, contexts as rows."""
    t = CSt.table_tests(d, model)
    out = []
    for step in dict.fromkeys(r[1] for r in t.rows):
        rows = [[r[0], r[4], r[10], r[11], r[6], r[7], r[9]] for r in t.rows if r[1] == step]
        cols = ["Scope", "Difference", "CI low", "CI high", "p", "Bonferroni p", "Cohen's h"]
        out += [("h3", step), ("table", Table("planned_contrasts", step, cols, rows,
                                               kinds={"Difference": "points_prop", "CI low": "points_prop",
                                                      "CI high": "points_prop", "p": "p", "Bonferroni p": "p",
                                                      "Cohen's h": "stat"}))]
    return out


def author_block() -> list:
    """E2: the author line of house standard Section 7 and the citation, on the first page."""
    from ui.data import identity as I
    from ui.data.about import citation
    return [("small", f"{I.AUTHOR}. {I.AFFILIATION_LINE}."), ("small", f"Cite as: {citation()}")]


def _contexts_loaded(s) -> str:
    from ui.data.contexts import ctx_short, order_contexts
    return ", ".join(ctx_short(c) for c in order_contexts(s["cultures_loaded"]))


def analysis_doc(d, model) -> list:
    from ui.data.contexts import cond_name
    a = d.analysis(model)
    name = d.name(model)
    doc = [("h1", f"Analysis report: {name}")] + author_block() + \
          [("p", f"{d.source_line()}, model {model.replace('--', '/', 1)}. Made by Analyse Results "
                 "(analyse_results.py), the same numbers as analysis_report.txt.")]
    if a.get("empty"):
        return doc + [("p", "No result files were found for this model.")]
    s = a["report"]["summary"]
    doc += [("p", f"Contexts loaded: {_contexts_loaded(s)}. Conditions loaded: "
                  f"{'; '.join(cond_name(c) for c in s['conditions_loaded'])}.")]
    doc += [("h2", "Accuracy, macro-F1, sentiment accuracy and validity by condition")] + \
        tables(CA.table_by_condition(d, model)) + \
        [("h2", "Change between adjacent conditions, by context")] + tables(CA.table_marginal(d, model)) + \
        [("h2", "Accuracy by context and condition")] + tables(CA.table_grouped(d, model)) + \
        [("h2", "Error severity by condition"), ("p", "Mild: the same sentiment as the gold label; severe: the "
                                                      "sentiment crossed.")] + \
        tables(CE.table_severity(d, model)) + \
        [("h2", "Completeness and replies outside the six labels")] + tables(CA.table_completeness(d, model))
    return doc


def statistical_doc(d, model) -> list:
    s = d.stats(model)
    name = d.name(model)
    doc = [("h1", f"Statistical report: {name}")] + author_block() + \
          [("p", CSt.NOTE_1_0),
           ("p", f"{d.source_line()}, model {model.replace('--', '/', 1)}. Made by Statistical Analysis "
                 "(statistical_analysis.py): Cochran's Q, McNemar tests with Bonferroni correction, Cohen's h, "
                 "bootstrap intervals of the differences (10,000 resamples, seed 42) and Page's trend test; the same "
                 "numbers as statistical_report.txt and stats_report.json.")]
    if s.get("empty"):
        return doc + [("p", s.get("error", "No result files were found."))]
    doc += [("h2", "Summary")] + tables(CSt.table_summary(d, model)) + \
        [("h2", "Accuracy per condition")] + tables(CSt.accuracies_display(d, model)) + \
        [("h2", "Normality check")] + tables(CSt.table_normality(d, model)) + \
        [("h2", "Omnibus test (Cochran's Q)")] + tables(CSt.table_omnibus(d, model)) + \
        [("h2", f"Planned contrasts ({CSt.LEVEL_MCNEMAR})"),
         ("p", "Differences and interval bounds in percentage points.")] + contrast_blocks(d, model) + \
        [("h2", "Monotonic trend (Page's L)")] + tables(CSt.table_trend(d, model))
    return doc


def comparison_doc(d, model=None) -> list:
    c = d.comparison()
    doc = [("h1", "Model comparison report")] + author_block() + \
          [("p", f"{d.source_line()}; models {', '.join(m.replace('--', '/', 1) for m in d.models)}. Made by "
                 "Compare Models (compare_models.py); the same numbers as comparison_report.json and the console "
                 "report.")]
    if c.get("empty"):
        return doc + [("p", "No model folders with result files were found.")]
    doc += [("h2", "Completeness grid")] + tables(CM.table_completeness(d)) + \
        [("h2", "Token usage")] + tables(CM.table_tokens(d)) + \
        [("h2", "Rankings")] + tables(CM.table_rankings(d)) + \
        [("h2", "Summary per model")] + tables(CM.table_summary(d)) + \
        [("h2", "Model agreement")] + tables(CM.table_agreement(d)) + \
        [("h2", "Condition interaction")] + tables(CM.table_interaction(d)) + \
        [("h2", "Model with the highest accuracy per context and condition")] + tables(CM.table_best(d))
    return doc


def document(kind: str, d, model=None) -> list:
    return {"analysis": analysis_doc, "statistical": statistical_doc, "comparison": comparison_doc}[kind](d, model)


def footer_text(d=None, date: str = None) -> str:
    """E2: Emometria version, study and date (the page numbers are added per page)."""
    study = "Study 1" if (d is not None and d.kind == "archive" and d.is_study1()) else \
        (d.source["label"] if d is not None else "Emometria")
    return f"Emometria {VERSION}, {study}, {date or datetime.now().strftime('%Y-%m-%d')}"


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


def _rows(t: Table):
    return t.headers(), t.display_rows()


def to_html(doc: list, title_family: str = T.SERIF, body_family: str = T.SANS) -> str:
    css = (f"body {{ font-family: '{body_family}'; color: {T.TEXT}; font-size: 10pt; }}"
           f"h1 {{ font-family: '{title_family}'; color: {T.INK}; font-size: 18pt; font-weight: 600; margin: 0 0 6px 0; }}"
           f"h2 {{ font-family: '{title_family}'; color: {T.INK}; font-size: 13pt; font-weight: 600; margin: 16px 0 6px 0; }}"
           f"h3 {{ font-family: '{body_family}'; color: {T.INK}; font-size: 10pt; font-weight: 600; margin: 8px 0 4px 0; }}"
           f"p {{ margin: 4px 0 8px 0; line-height: 140%; }}"
           f"p.small {{ color: {T.MUTED}; font-size: 8.5pt; margin: 0 0 4px 0; }}"
           f"table {{ border-collapse: collapse; margin: 4px 0 10px 0; font-size: 8.5pt; }}"
           f"th {{ background: {T.INK}; color: {T.WHITE}; font-weight: 600; padding: 4px 6px; }}"
           f"td {{ border-bottom: 1px solid {T.HAIRLINE}; padding: 3px 6px; white-space: nowrap; }}")
    out = [f"<html><head><style>{css}</style></head><body>"]
    for kind, val in doc:
        if kind in ("h1", "h2", "h3"):
            out.append(f"<{kind}>{html.escape(val)}</{kind}>")
        elif kind == "p":
            out.append(f"<p>{html.escape(val)}</p>")
        elif kind == "small":
            out.append(f'<p class="small">{html.escape(val)}</p>')
        elif kind == "table":
            cols, rows = _rows(val)
            num = [val.kind(c) not in ("text", None) for c in val.columns]
            align = ["right" if n else "left" for n in num]
            out.append('<table cellspacing="0" cellpadding="3" width="100%">')
            out.append("<thead><tr>" + "".join(f'<th align="{a}">{html.escape(str(c))}</th>'
                                               for c, a in zip(cols, align)) + "</tr></thead>")
            for r in rows:
                out.append("<tr>" + "".join(f'<td align="{a}">{html.escape(v)}</td>' for v, a in zip(r, align))
                           + "</tr>")
            out.append("</table>")
    out.append("</body></html>")
    return "".join(out)


# Release item C4: the fonts of the Word report travel inside it. Word embeds TrueType fonts per family and style
# (ECMA-376 Part 1, 17.8.3: w:embedRegular and w:embedBold in the font table, obfuscated font parts, and
# w:embedTrueTypeFonts in the settings); Word for Windows and Word for Mac (16.17 and later) read them. The four
# files are static TrueType fonts under the SIL Open Font License 1.1, whose embedding flags (OS/2 fsType 0) allow
# it. Where a reader cannot use them, the font table names the fallback that exists on macOS and on Windows.
EMBEDDED_FONTS = (
    # (family, {style: file under ui/fonts}, family class, fallback on macOS and Windows)
    (T.SANS, {"Regular": "Inter/Inter-Regular.ttf", "Bold": "Inter/Inter-Bold.ttf"}, "swiss", "Arial"),
    (T.SERIF, {"Regular": "SourceSerif4/SourceSerif4-Regular.ttf", "Bold": "SourceSerif4/SourceSerif4-Bold.ttf"},
     "roman", "Georgia"),
)
_FONT_NS = "6f2b6c1e-6d1a-4d36-9a3c-5b1e2f0c7a10"         # fixed, so a font key and the file depend on nothing else


def _font_key(family: str, style: str) -> str:
    import uuid
    return "{" + str(uuid.uuid5(uuid.UUID(_FONT_NS), f"{family} {style}")).upper() + "}"


def _obfuscate(data: bytes, key: str) -> bytes:
    """ECMA-376 Part 1, 17.8.1: the first 32 bytes XOR the 16 bytes of the key GUID, read from right to left."""
    k = bytes.fromhex(key.strip("{}").replace("-", ""))[::-1]
    b = bytearray(data)
    for i in range(32):
        b[i] ^= k[i % 16]
    return bytes(b)


def embed_fonts(d) -> None:
    """Embed EMBEDDED_FONTS in a python-docx Document (font table, font parts, settings)."""
    from docx.opc.packuri import PackURI
    from docx.opc.part import Part
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import qn
    from fontTools.ttLib import TTFont
    fonts_dir = Path(__file__).resolve().parent / "fonts"
    ft = next(r.target_part for r in d.part.rels.values() if r.reltype.endswith("/fontTable"))
    root = parse_xml(ft.blob)
    n = 0
    for family, files, cls, fallback in EMBEDDED_FONTS:
        for old in root.findall(qn("w:font")):
            if old.get(qn("w:name")) == family:
                root.remove(old)
        font = OxmlElement("w:font")
        font.set(qn("w:name"), family)
        alt = OxmlElement("w:altName")
        alt.set(qn("w:val"), fallback)
        font.append(alt)
        tt = TTFont(fonts_dir / files["Regular"])
        pan = tt["OS/2"].panose
        el = OxmlElement("w:panose1")
        el.set(qn("w:val"), "".join(f"{getattr(pan, f):02X}" for f in (
            "bFamilyType", "bSerifStyle", "bWeight", "bProportion", "bContrast", "bStrokeVariation", "bArmStyle",
            "bLetterForm", "bMidline", "bXHeight")))
        font.append(el)
        for tag, val in (("w:charset", "00"), ("w:family", cls), ("w:pitch", "variable")):
            el = OxmlElement(tag)
            el.set(qn("w:val"), val)
            font.append(el)
        for style in ("Regular", "Bold"):
            n += 1
            key = _font_key(family, style)
            blob = _obfuscate((fonts_dir / files[style]).read_bytes(), key)
            part = Part(PackURI(f"/word/fonts/font{n}.odttf"),
                        "application/vnd.openxmlformats-officedocument.obfuscatedFont", blob, d.part.package)
            rid = ft.relate_to(part, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font")
            el = OxmlElement(f"w:embed{style}")
            el.set(qn("r:id"), rid)
            el.set(qn("w:fontKey"), key)
            font.append(el)
        root.append(font)
    from lxml import etree
    ft._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    st = d.settings.element
    if st.find(qn("w:embedTrueTypeFonts")) is None:
        el = OxmlElement("w:embedTrueTypeFonts")
        before = ("w:writeProtection", "w:view", "w:zoom", "w:removePersonalInformation", "w:removeDateAndTime",
                  "w:doNotDisplayPageBoundaries", "w:displayBackgroundShape", "w:printPostScriptOverText",
                  "w:printFractionalCharacterWidth", "w:printFormsData")
        prev = [c for c in st if c.tag in {qn(t) for t in before}]
        if prev:
            prev[-1].addnext(el)
        else:
            st.insert(0, el)


_ADVANCES = {}


def _text_pt(text: str, bold: bool = False, size: float = 8.5) -> float:
    """The width of a text in points, set in Inter at the size of the Word tables (font metrics, no renderer)."""
    key = "Bold" if bold else "Regular"
    if key not in _ADVANCES:
        from fontTools.ttLib import TTFont
        f = TTFont(Path(__file__).resolve().parent / "fonts" / "Inter" / f"Inter-{key}.ttf")
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        _ADVANCES[key] = ({c: hmtx[g][0] for c, g in cmap.items()}, upm)
    adv, upm = _ADVANCES[key]
    return sum(adv.get(ord(ch), upm // 2) for ch in text) * size / upm


WORD_TEXT_DXA = 8640                                     # the text width of the Word report (A4 or Letter, 1.25 in)


def _needs(cols, rows, num):
    """([natural width], [narrowest width without breaking a number or a word]) of each column, in dxa."""
    pad = 2 * 108 + 40                                   # Word's default cell margins and a little air
    need, floor = [], []
    for i, c in enumerate(cols):
        head_word = max((_text_pt(w, True) for w in str(c).split()), default=0)
        body = [str(r[i]) for r in rows if i < len(r)]
        full = max([_text_pt(v) for v in body] + [head_word])
        words = max([_text_pt(w) for v in body for w in v.split()] + [head_word])
        need.append(int(full * 20) + pad)
        floor.append(int((full if num[i] else words) * 20) + pad)
    return need, floor


def fits_word_page(cols, rows, num, avail_dxa: int = WORD_TEXT_DXA) -> bool:
    return sum(_needs(cols, rows, num)[1]) <= avail_dxa


def word_blocks(t, avail_dxa: int = WORD_TEXT_DXA) -> list:
    """A table in blocks that fit the Word page without breaking a number or a word; each block repeats the label
    columns (the leading text columns)."""
    from dataclasses import replace
    num = [t.kind(c) not in ("text", None) for c in t.columns]
    keep = next((i for i, n in enumerate(num) if n), len(num)) or 1
    cols, rows = _rows(t)
    if fits_word_page(cols, rows, num, avail_dxa) or keep >= len(num):
        return [t]
    out, block = [], []
    for j in range(keep, len(num)):
        idx = list(range(keep)) + block + [j]
        if block and not fits_word_page([cols[k] for k in idx], [[r[k] for k in idx] for r in rows],
                                        [num[k] for k in idx], avail_dxa):
            out.append(list(range(keep)) + block)
            block = []
        block.append(j)
    out.append(list(range(keep)) + block)
    return [replace(t, columns=[t.columns[j] for j in idx], rows=[[r[j] for j in idx] for r in t.rows])
            for idx in out]


def column_widths(cols, rows, num, avail_dxa: int) -> list:
    """Column widths in twentieths of a point for a Word table (release item C4, D1): a column is as wide as its
    widest number or label and its longest header word, so no number and no word breaks; label columns give way
    first when the page is too narrow (they wrap between words); any width left over is shared out."""
    need, floor = _needs(cols, rows, num)
    total = sum(need)
    if total > avail_dxa:                                # labels wrap between words, down to their longest word
        over = total - avail_dxa
        give = [n - f for n, f in zip(need, floor)]
        room = sum(give)
        if room:
            need = [n - (over * g // room if room >= over else g) for n, g in zip(need, give)]
    elif total < avail_dxa:
        extra = avail_dxa - total
        need = [n + extra * n // total for n in need]
    return need


def to_docx(doc: list, path: Path, footer: str = "") -> Path:
    """Word file in the house design of the PDF (round 3, D1): titles in Source Serif 4, text in Inter, the table
    header in ink with white text, hairline row rules, no banding, numbers right-aligned and never wrapped; footer
    with version, study, date and page x of y. Fixed properties, so the file depends on the content only. The two
    fonts are embedded (release item C4, EMBEDDED_FONTS); the font table names Arial and Georgia as fallbacks."""
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor
    from ui.data import identity as I

    def rgb(hex_colour):
        h = hex_colour.lstrip("#")
        return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    def font_of(target, name):
        """Set a font name for every script (python-docx sets the Latin one only)."""
        rpr = target.element.get_or_add_rPr() if hasattr(target, "element") else target._element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts")
            rpr.insert(0, fonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(attr), name)
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):   # a theme font would win
            fonts.attrib.pop(qn(attr), None)

    def shade(cell, hex_colour):
        tcpr = cell._tc.get_or_add_tcPr()
        sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear")
        sh.set(qn("w:color"), "auto")
        sh.set(qn("w:fill"), hex_colour.lstrip("#"))
        tcpr.append(sh)

    def bottom_rule(cell, hex_colour, size=4):
        tcpr = cell._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        for side in ("top", "left", "right"):
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
        el = OxmlElement("w:bottom")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:color"), hex_colour.lstrip("#"))
        borders.append(el)
        tcpr.append(borders)

    def field(par, code):
        run = par.add_run()
        for tag, attr in (("w:fldChar", "begin"), ("w:instrText", code), ("w:fldChar", "end")):
            el = OxmlElement(tag)
            if tag == "w:fldChar":
                el.set(qn("w:fldCharType"), attr)
            else:
                el.set(qn("xml:space"), "preserve")
                el.text = attr
            run._r.append(el)
        return run

    d = docx.Document()
    cp = d.core_properties
    cp.author = I.AUTHOR
    cp.last_modified_by = I.AUTHOR
    cp.created = FIXED_DOCX_TIME
    cp.modified = FIXED_DOCX_TIME
    cp.revision = 1
    normal = d.styles["Normal"]
    normal.font.name = T.SANS
    normal.font.size = Pt(10)
    normal.font.color.rgb = rgb(T.TEXT)
    font_of(normal, T.SANS)
    for level, size in ((1, 18), (2, 13), (3, 10.5)):
        st = d.styles[f"Heading {level}"]
        family = T.SERIF if level < 3 else T.SANS
        st.font.name = family
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = rgb(T.INK)
        font_of(st, family)
    # One font and one size for the whole footer, page numbers included: the Footer style carries them, so the
    # numbers Word fills into the PAGE and NUMPAGES fields take them as well (closing point 5).
    fst = d.styles["Footer"]
    fst.font.name = T.SANS
    fst.font.size = Pt(8)
    fst.font.color.rgb = rgb(T.MUTED)
    font_of(fst, T.SANS)
    sec = d.sections[0]
    fp = sec.footer.paragraphs[0]
    fp.style = fst
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.add_run(f"{footer or f'Emometria {VERSION}'}, page ")
    field(fp, "PAGE")
    fp.add_run(" of ")
    field(fp, "NUMPAGES")
    for r in fp.runs:
        r.font.size = Pt(8)
        r.font.color.rgb = rgb(T.MUTED)
        r.font.name = T.SANS
        font_of(r, T.SANS)
    # a table wider than the page goes in blocks that fit it (release item C4)
    doc = [x for kind, val in doc for x in ([("table", b) for b in word_blocks(val)] if kind == "table"
                                             else [(kind, val)])]
    for kind, val in doc:
        if kind in ("h1", "h2", "h3"):
            d.add_heading(val, level={"h1": 1, "h2": 2, "h3": 3}[kind])
        elif kind == "p":
            d.add_paragraph(val)
        elif kind == "small":
            p = d.add_paragraph(val)
            for r in p.runs:
                r.font.size = Pt(8.5)
                r.font.color.rgb = rgb(T.MUTED)
        elif kind == "table":
            cols, rows = _rows(val)
            num = [val.kind(c) not in ("text", None) for c in val.columns]
            t = d.add_table(rows=1, cols=len(cols))     # no built-in style: no grid, no banding, no bold column
            t.autofit = True
            for i, c in enumerate(cols):
                cell = t.rows[0].cells[i]
                cell.text = str(c)
                shade(cell, T.INK)
            for r in rows:
                cells = t.add_row().cells
                for i, v in enumerate(r[:len(cols)]):
                    cells[i].text = v
            for ri, row in enumerate(t.rows):
                for i, cell in enumerate(row.cells):
                    if ri > 0:
                        bottom_rule(cell, T.HAIRLINE)
                    for p in cell.paragraphs:
                        if num[i]:
                            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                        for run in p.runs:
                            run.font.size = Pt(8.5)
                            run.font.bold = ri == 0
                            run.font.color.rgb = rgb(T.WHITE if ri == 0 else T.TEXT)
                    if ri > 0 and num[i]:                        # a number never breaks across lines
                        cell._tc.get_or_add_tcPr().append(OxmlElement("w:noWrap"))
                        for p in cell.paragraphs:
                            for run in p.runs:
                                run.text = run.text.replace(" ", "\u00a0")
            sec_ = d.sections[0]
            widths = column_widths(cols, rows, num, (sec_.page_width - sec_.left_margin - sec_.right_margin) // 635)
            layout = OxmlElement("w:tblLayout")                  # the widths below, in Word and in LibreOffice
            layout.set(qn("w:type"), "fixed")
            t._tbl.tblPr.append(layout)
            for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
                gc.set(qn("w:w"), str(w))
            for row in t.rows:
                for cell, w in zip(row.cells, widths):
                    tcw = cell._tc.get_or_add_tcPr().get_or_add_tcW()
                    tcw.set(qn("w:w"), str(w))
                    tcw.set(qn("w:type"), "dxa")
            d.add_paragraph("")
    embed_fonts(d)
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
        elif kind == "h3":
            lines += ["", val]
        elif kind == "small":
            lines += [val]
        elif kind == "table":
            cols, rows = _rows(val)
            lines.append(" | ".join(str(c) for c in cols))
            for r in rows:
                lines.append(" | ".join(r))
            lines.append("")
    return "\n".join(lines) + "\n"
