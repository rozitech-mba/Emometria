"""Every number shown in more than one place, with its value in each place (round 2, I3).

The places are read from the outputs themselves: the text of the screen tables, the text drawn on the charts (in
drawing order), the tables of the reports, and the workbook cells as their number format shows them. A row agrees
when every place shows the same string.
"""

from __future__ import annotations

from ui import format as F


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
        return F.share_pct(value)
    if fmt.startswith("+0.00"):
        return F.points(value)
    if fmt.startswith("[<0.0001]"):
        return F.p_value(value)
    if fmt == "#,##0":
        return F.count(value)
    return str(value)


def rows(d) -> list:
    """[{"quantity", "places": {place: shown}}] for the quantities that appear in more than one place."""
    from ui import reports as RP
    from ui.charts import BY_ID
    from ui.charts import accuracy as CA, overview as OV, models as CM
    from ui.charts.base import COND_NAME
    from ui.data.contexts import ctx_short
    from ui.data import tables as TB
    out = []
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
                      "sheet, accuracy_by_model_and_condition": _xlsx_shown(
                          F.workbook_value(sheet.rows[i][3 * k], "share"), "0.0")}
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
                places = {"screen and chart, acc_grouped": labels[j * n_ctx + i],
                          "table, acc_by_context": shown[i][j + 1],
                          "sheet, acc_by_context": _xlsx_shown(F.workbook_value(row[j + 1], "share"), "0.0")}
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
                      "sheet, headline_contrasts": _xlsx_shown(tbl.rows[i][1], "+0.00;-0.00;0.00")}
            out.append({"quantity": f"Headline contrast, {h['short']}", "places": places})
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
    for r in out:
        vals = set(r["places"].values())
        r["agree"] = len(vals) == 1
    return out


def markdown(rows_: list) -> str:
    lines = ["# Numbers shown in more than one place", "",
             "Produced by tools/ui_screenshots.py (ui/data/crosscheck.py) from the outputs themselves: screen "
             "tables, chart labels in drawing order, report tables and workbook cells through their number format.",
             "", "| quantity | places and values | all agree |", "|---|---|---|"]
    for r in rows_:
        places = "; ".join(f"{k}: {v}" for k, v in r["places"].items())
        lines.append(f"| {r['quantity']} | {places} | {'yes' if r['agree'] else 'NO'} |")
    n = sum(1 for r in rows_ if r["agree"])
    lines += ["", f"{n} of {len(rows_)} quantities agree in every place."]
    return "\n".join(lines) + "\n"
