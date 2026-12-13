"""Every number shown in more than one place, with its value in each place (round 2, I3; round 3, A4).

The places are read from the outputs themselves: the text of the screen tables, the text drawn on the charts (in
drawing order), the tables of the reports, and the workbook cells as a spreadsheet shows them: through a
LibreOffice rendering of the workbook when LibreOffice is installed, otherwise through decimal half-up rounding of
the cell value under its number format. A row agrees when every place shows the same digits (a unit that a
header names is not repeated in its cells, so "50.8%" and "50.8" are the same value).
"""

from __future__ import annotations

import csv
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from ui import format as F

SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")
# CSV of every sheet, "save cell contents as shown" (LibreOffice filter options, token 9 true, token 12 -1).
CSV_FILTER = "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,true,false,false,-1"


def libreoffice_sheets(xlsx: Path) -> dict:
    """{sheet name: rows as shown} from a LibreOffice headless conversion, or {} when LibreOffice is absent."""
    if not SOFFICE:
        return {}
    out = Path(tempfile.mkdtemp(prefix="emometria_lo_"))
    profile = out / "profile"
    cmd = [SOFFICE, f"-env:UserInstallation=file://{profile}", "--headless", "--convert-to", CSV_FILTER,
           "--outdir", str(out), str(xlsx)]
    subprocess.run(cmd, capture_output=True, timeout=300)
    sheets = {}
    stem = Path(xlsx).stem
    for f in out.glob(f"{stem}-*.csv"):
        name = f.stem[len(stem) + 1:]
        with open(f, newline="", encoding="utf-8") as fh:
            sheets[name] = list(csv.reader(fh))
    shutil.rmtree(out, ignore_errors=True)
    return sheets


def norm(text: str) -> str:
    """The digits of a shown value: without "p = ", "%", " points" or thousands separators."""
    t = str(text).strip().replace("p = ", "").replace(" points", "").replace("%", "").replace(",", "")
    return t


def _chart_texts(spec, d, model):
    """The value labels of a chart, in the order they were drawn."""
    from matplotlib.figure import Figure
    from ui import chart_style as CS
    fig = Figure(figsize=(9, max(260, spec.height) / 96), dpi=96)
    spec.draw(fig, d, model)
    out = []
    for ax in fig.axes:
        out += [t.get_text() for t in ax.texts]
    CS.drawn_texts(fig)
    return out


def _xlsx_shown(value, fmt: str) -> str:
    """What a workbook cell shows: the exact value through its number format (percent and points)."""
    if value is None:
        return ""
    if fmt == "0.0":
        return F.share_pct(value, unit=False)
    if fmt == "0.00000":
        return F.perm_p_value(value)
    if fmt.startswith("+0.00"):
        return F.points(value, unit=False)
    if fmt.startswith("[<0.0001]"):
        return F.p_value(value)
    if fmt == "#,##0":
        return F.count(value)
    return str(value)


class Sheets:
    """The workbook as a spreadsheet shows it (LibreOffice), or the cell values under their number formats."""

    def __init__(self, d):
        from ui.charts.export import build_all
        self.tmp = Path(tempfile.mkdtemp(prefix="emometria_x_"))
        res = build_all(d, self.tmp, formats=())
        self.tables = {t.name: t for t in res["tables"]}
        self.lo = libreoffice_sheets(self.tmp / "tables" / "results.xlsx")
        self.via = "LibreOffice" if self.lo else "decimal half-up under the number format"

    def shown(self, sheet: str, row: int, col: int) -> str:
        """Row and column of the table (0-based, without the header)."""
        if self.lo and sheet in self.lo:
            return self.lo[sheet][row + 1][col]
        t = self.tables[sheet]
        kind = t.kind(t.columns[col])
        v = F.workbook_value(t.rows[row][col], kind)
        return _xlsx_shown(v, F.XLSX_FORMAT.get(kind, ""))


def rows(d, sheets: "Sheets" = None) -> list:
    """[{"quantity", "places": {place: shown}}] for the quantities that appear in more than one place."""
    from ui import reports as RP
    from ui.charts import BY_ID
    from ui.charts import accuracy as CA, overview as OV, models as CM
    from ui.charts.base import COND_NAME
    from ui.data.contexts import ctx_short
    from ui.data import tables as TB
    out = []
    sheets = sheets or Sheets(d)
    # 1. Accuracy per model and condition, all contexts together
    t = d.accuracy_table()
    disp = OV.numbers_display(d)
    bars = _chart_texts(BY_ID["ov_accuracy"], d, None)
    sheet = OV.table_numbers(d)
    comp = {(r[0], r[1], r[2]): r for r in CM.table_per_model(d).display_rows()} if len(d.models) > 1 else {}
    for i, r in enumerate(t["rows"]):
        for k in (1, 2, 3, 4):
            c, n = r["cells"][k]
            if not n:
                continue
            places = {"screen, The numbers": disp.rows[i][k], "chart, ov_accuracy": bars[i * 4 + (k - 1)],
                      "sheet, accuracy_by_model_and_condition": sheets.shown("accuracy_by_model_and_condition", i,
                                                                             3 * k)}
            key = (r["name"], "All contexts", COND_NAME[k])
            if key in comp:
                places["report, comparison"] = comp[key][3]
            out.append({"quantity": f"Accuracy, {r['name']}, {COND_NAME[k]}, all contexts "
                                    f"({F.count_of(c, n)})", "places": places})
    # 2. Accuracy per model, context and condition
    for m in d.models:
        tab = CA.table_grouped(d, m)
        shown = tab.display_rows()
        labels = _chart_texts(BY_ID["acc_grouped"], d, m)
        doc = RP.analysis_doc(d, m)
        rep = [v for kind, v in doc if kind == "table" and v.name == "acc_by_context"]
        rep_rows = rep[0].display_rows() if rep else []
        conds = tab.columns[1:]
        n_ctx = len(tab.rows)
        for j, cname in enumerate(conds):
            for i, row in enumerate(tab.rows):
                from ui.data.contexts import sheet_model
                places = {"screen and chart, acc_grouped": labels[j * n_ctx + i],
                          "table, acc_by_context": shown[i][j + 1],
                          "sheet, acc_by_context": sheets.shown(f"acc_by_context_{sheet_model(m)}", i, j + 1)}
                if rep_rows:
                    places["report, analysis"] = rep_rows[i][j + 1]
                out.append({"quantity": f"Accuracy, {d.name(m)}, {row[0]}, {cname}", "places": places})
    # 3. Headline contrasts and the Germany account (Study 1 archive only)
    if d.is_study1():
        from ui.data import study1
        texts = study1.headline_texts(d.headlines()["values"])
        side = [x for x in _chart_texts(BY_ID["ov_contrasts"], d, None)]
        tbl = OV.table_contrasts(d)
        for i, h in enumerate(texts):
            places = {"screen, headline band": f"{h['figure']} points", "chart, ov_contrasts": side[i].split(" [")[0],
                      "table and report, headline_contrasts": tbl.display_rows()[i][1],
                      "sheet, headline_contrasts": sheets.shown("headline_contrasts", i, 1)}
            out.append({"quantity": f"Headline contrast, {h['short']}", "places": places})
            if h.get("p_text"):                                       # A4: the headline p-value in every place
                pl = {"screen, headline band": h["interval"].split(", ")[-1],
                      "chart, ov_contrasts": side[i].split("\n")[-1],
                      "table and report, headline_contrasts": tbl.display_rows()[i][4],
                      "sheet, headline_contrasts": sheets.shown("headline_contrasts", i, 4)}
                out.append({"quantity": f"Headline permutation p, {h['short']}", "places": pl})
        g = d.germany()
        acc = study1.germany_accounts(g)
        gt = {r[0]: r[1] for r in OV.table_germany(d).rows}
        chart = _chart_texts(BY_ID["ov_germany"], d, None)
        for text, v in acc["correct"] + [("Net", acc["net"])]:
            key = "Net change in correct answers (C3 minus C2)" if text == "Net" else f"Correct-answer account: {text}"
            places = {"screen, Germany card": F.signed_count(v), "chart, ov_germany": next(
                (chart[i - 1] for i, x in enumerate(chart) if x == text), ""),
                "sheet, germany_neutral": F.signed_count(gt[key])}
            out.append({"quantity": f"Germany, {text}", "places": places})
    # 4. p-values of the statistics (trend, omnibus, planned contrasts): chart, screen table, report and sheet
    from ui.charts import statistics as ST
    from ui.data.contexts import sheet_model
    for m in d.models:
        rep = d.stats(m)
        if rep.get("empty"):
            continue
        sm = sheet_model(m)
        doc = RP.statistical_doc(d, m)
        doc_tables = [v for kind, v in doc if kind == "table"]
        for card, table_fn, sheet, pcol in (("stat_trend", ST.table_trend, f"trend_test_{sm}", 3),
                                            ("stat_omnibus", ST.table_omnibus, f"omnibus_test_{sm}", 3)):
            labels = [x for x in _chart_texts(BY_ID[card], d, m) if ", p " in x or "p = " in x]
            t = table_fn(d, m)
            shown = t.display_rows()
            rept = [x for x in doc_tables if x.name == t.name]
            for i, r in enumerate(t.rows):
                pl = {f"chart, {card}": re.search(r"p (?:= )?((?:< )?[\d.]+)", labels[i]).group(1),
                      f"screen table, {t.name}": shown[i][pcol],
                      f"sheet, {sheet}": sheets.shown(sheet, i, pcol)}
                if rept:
                    pl["report, statistical"] = rept[0].display_rows()[i][pcol]
                out.append({"quantity": f"p, {t.title}, {d.name(m)}, {r[0]}", "places": pl})
        tests = ST.table_tests(d, m)
        shown = tests.display_rows()
        blocks = {x.title: x.display_rows() for x in doc_tables if x.name == "planned_contrasts"}
        disp = ST.tests_display(d, m).display_rows()
        for i, r in enumerate(tests.rows):
            step = r[1]
            bi = [x for x in tests.rows if x[1] == step].index(r)
            for label, col, bcol, dcol in (("p", 6, 4, 4), ("Bonferroni p", 7, 5, 5)):
                pl = {"screen table, The tests": disp[i][dcol], "sheet, planned_contrasts": sheets.shown(
                    f"planned_contrasts_{sm}", i, col), "download table, planned_contrasts": shown[i][col]}
                if step in blocks:
                    pl["report, statistical"] = blocks[step][bi][bcol]
                out.append({"quantity": f"{label}, {step}, {d.name(m)}, {r[0]}", "places": pl})
    for r in out:
        vals = {norm(v) for v in r["places"].values()}
        r["agree"] = len(vals) == 1
    rows.via = sheets.via
    return out


def markdown(rows_: list) -> str:
    lines = ["# Numbers shown in more than one place", "",
             "Produced by tools/ui_screenshots.py (ui/data/crosscheck.py) from the outputs themselves: screen "
             "tables, chart labels in drawing order, report tables, and workbook cells as a spreadsheet shows them "
             f"(read through: {getattr(rows, 'via', 'the number formats')}). A unit named by a column header is not "
             "repeated in its cells, so 50.8% and 50.8 are the same value.",
             "", "| quantity | places and values | all agree |", "|---|---|---|"]
    for r in rows_:
        places = "; ".join(f"{k}: {v}" for k, v in r["places"].items())
        lines.append(f"| {r['quantity']} | {places} | {'yes' if r['agree'] else 'NO'} |")
    n = sum(1 for r in rows_ if r["agree"])
    lines += ["", f"{n} of {len(rows_)} quantities agree in every place."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Study 2 and Study 2b (W2_002 B5): every number of the Results views against the registered tables
# ---------------------------------------------------------------------------
class StudySheets:
    """The workbook of a study's Results view (as the export writes it), as a spreadsheet shows it."""

    def __init__(self, data):
        from export_bundle import study2_outputs
        from ui.data import tables as TB
        self.tmp = Path(tempfile.mkdtemp(prefix="emometria_s2x_"))
        src = {"root": data.adir, "study": data.study, "app": data.root}
        tables = study2_outputs(src, self.tmp, formats=(), png_dpi=96)
        self.tables = {t.name: t for t in tables}
        TB.write_xlsx(tables, self.tmp / "results.xlsx", about={"Source": data.source["label"]}, index=True)
        self.lo = libreoffice_sheets(self.tmp / "results.xlsx")
        self.via = "LibreOffice" if self.lo else "decimal half-up under the number format"

    def shown(self, sheet: str, row: int, col: int) -> str:
        if self.lo and sheet in self.lo:
            return self.lo[sheet][row + 1][col]
        t = self.tables[sheet]
        kind = t.kind(t.columns[col])
        return _xlsx_shown(F.workbook_value(t.rows[row][col], kind), F.XLSX_FORMAT.get(kind, ""))

    def cleanup(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def _side_labels(spec, data):
    """The value labels beside a forest chart, in drawing order."""
    from matplotlib.figure import Figure
    fig = Figure(figsize=(9, max(260, spec.height) / 96), dpi=96)
    spec.draw(fig, data, None)
    return [t.get_text() for ax in fig.axes for t in ax.texts]


def study2_rows(data, sheets: "StudySheets" = None) -> list:
    """[{"quantity", "places", "agree"}]: each difference, interval, p-value and n of a Study 2 or Study 2b view in
    the registered table (house form of its exact value), the screen table, the chart label and the workbook."""
    from decimal import Decimal
    from ui.charts import study2 as C2
    from ui.data.contexts import ctx_short
    own = sheets is None
    sheets = sheets or StudySheets(data)
    name = data.source["label"]
    reg = {"primary": "primary.csv", "rc": "reasoning_contrast_primary.csv", "pooled": "pooled_exploratory.csv"}

    def pp(v):
        return F.points(Decimal(v) * 100, unit=False)

    def iv(lo, hi):
        return F.interval(Decimal(lo) * 100, Decimal(hi) * 100)

    from export_bundle import study2_report_blocks
    from ui.charts.export import subtitle_for
    report = {}                                              # {table card title: {column: shown values}}
    title = None
    for kind_, v in study2_report_blocks({"root": data.adir, "study": data.study, "app": data.root}):
        if kind_ == "h3":
            title = v
        elif kind_ == "table" and title:
            cols = report.setdefault(title, {})
            for j, c in enumerate(v.columns):
                cols.setdefault(c, [row[j] for row in v.display_rows()])
    out = []
    by_id = {s.id: s for s in C2.specs(data)}
    for sid, spec in by_id.items():
        if sid.endswith("_table") or spec.draw is None and not sid.endswith("_pooled"):
            continue
        rows = data.rows_of(sid)
        kind = "rc" if "_rc_" in sid else ("pooled" if sid.endswith("_pooled") else "primary")
        tspec = by_id.get(f"{sid}_table", spec)
        disp = tspec.extra["display"](data, None)
        dcols, drows = disp.columns, disp.display_rows()
        t = tspec.table(data, None)
        side = _side_labels(spec, data) if spec.draw is not None else []
        for i, r in enumerate(rows):
            who = r["model_id"] + (f", arm {C2.arm_of(r['run_id']).capitalize()}" if data.study == "S2B" and
                                   kind != "rc" else "")
            where = ctx_short(r["context"]) if kind != "pooled" else "five contexts pooled"
            head = f"{name}, {C2.contrast_title(r['contrast'])}" + (", arm High minus arm Low" if kind == "rc" else "")
            diff_col = "High minus Low" if kind == "rc" else "Difference"
            ddiff = C2.RC_DIFF if kind == "rc" else diff_col        # the screen header of the reasoning table
            q = [("difference", pp(r["accuracy_diff"]), dcols.index(ddiff), t.columns.index(diff_col)),
                 ("95% interval", iv(r["accuracy_ci95_low"], r["accuracy_ci95_high"]), dcols.index("95% interval"),
                  None)]
            if kind == "primary":
                q += [("permutation p", F.perm_p_value(Decimal(r["p_value"])), dcols.index("Permutation p"),
                       t.columns.index("Permutation p")),
                      ("Bonferroni p", F.perm_p_value(Decimal(r["p_bonferroni"])), dcols.index("Bonferroni p"),
                       t.columns.index("Bonferroni p"))]
            if kind == "rc":                          # W2_005: the pair cells, arm High / arm Low
                def share_of(v):
                    return F.share(Decimal(v)) if v not in (None, "") else "not given"
                q += [("tokens, High / Low", f"{F.number(Decimal(r['mean_reasoning_tokens_high']), 1)} / "
                       f"{F.number(Decimal(r['mean_reasoning_tokens_low']), 1)}", dcols.index("Tokens,\nHigh / Low"),
                       None),
                      ("uptake, High / Low", f"{share_of(r['reasoning_share_high'])} / "
                       f"{share_of(r['reasoning_share_low'])}", dcols.index("Uptake,\nHigh / Low"),
                       ("Reasoning uptake, High", "Reasoning uptake, Low")),
                      ("agreement, High / Low", f"{share_of(r['replicate_agreement_high'])} / "
                       f"{share_of(r['replicate_agreement_low'])}", dcols.index("Agreement,\nHigh / Low"),
                       ("Replicate agreement, High", "Replicate agreement, Low"))]
            nkey = "n_items" if kind == "rc" else "n_pairs"
            ncol = "Scenarios" if kind == "rc" else "Scenario pairs"
            q.append(("n", F.count(int(Decimal(r[nkey]))), None, t.columns.index(ncol)))
            for label, registered, dcol, tcol in q:
                places = {f"registered table, {reg[kind]}": registered}
                if dcol is None:                      # the n is stated once, in the subtitle of the card (D1)
                    places[f"screen, subtitle of {sid}"] = re.search(r"n = ([\d,]+)", subtitle_for(
                        spec, data, None)).group(1)
                else:
                    places[f"screen, {disp.name}"] = drows[i][dcol]
                if label == "95% interval":
                    lo, hi = t.columns.index("CI low"), t.columns.index("CI high")
                    # a bound in the workbook carries the sign of its column's number format (+0.00;-0.00); an
                    # interval on screen has no sign on its bounds (house standard example), so a plus is dropped
                    bounds = [sheets.shown(t.name, i, c).lstrip("+") for c in (lo, hi)]
                    places[f"sheet, {t.name} (CI low, CI high)"] = f"[{bounds[0]}, {bounds[1]}]"
                elif isinstance(tcol, tuple):             # a pair: the two workbook cells, as a spreadsheet shows them
                    pair = [sheets.shown(t.name, i, t.columns.index(c)) for c in tcol]
                    places[f"sheet, {t.name} ({tcol[0]}, {tcol[1]})"] = f"{pair[0]} / {pair[1]}"
                elif tcol is not None:                    # (the mean tokens: the workbook keeps two decimals)
                    places[f"sheet, {t.name}"] = sheets.shown(t.name, i, tcol)
                rep = report.get(tspec.title, {}).get(dcols[dcol]) if dcol is not None else None
                if rep is not None:
                    places["report, Study 2 section"] = rep[i]
                if side and label in ("difference", "95% interval"):
                    lab = side[i]
                    places[f"chart, {sid}"] = lab.split(" points ")[0] if label == "difference" else \
                        lab.split(" points ")[1]
                out.append({"quantity": f"{head}, {who}, {where}: {label}", "places": places})
    for r in out:
        r["agree"] = len({norm(v) for v in r["places"].values()}) == 1
    if own:
        sheets.cleanup()
    study2_rows.via = sheets.via
    return out
