"""The n of every chart, counted again from the record files, independently of the renderers (round 3, B2 and F).

expected(card id, data, model) reads the result files of the source with run_experiment.read_json and counts the
scenarios behind each bar, point, cell or row, by the definition of that chart. rows(data) compares it with the n
the chart states (its subtitle), for N_CHECK.md and the test.
"""

from __future__ import annotations

import re
from pathlib import Path

from ui.data.contexts import CONTEXT_KEYS

EMOTIONS = ("anger", "fear", "sadness", "joy", "guilt", "neutral")


def _records(d):
    """{model: {context: {condition: [records]}}} straight from the files."""
    from run_experiment import read_json
    out = {}
    for m in d.models:
        out[m] = {}
        for c in CONTEXT_KEYS:
            for k in (1, 2, 3, 4):
                f = Path(d.source["root"]) / m / f"{c}_condition{k}.json"
                if f.is_file():
                    out[m].setdefault(c, {})[k] = read_json(f)
    return out


def _span(values):
    vals = sorted({int(v) for v in values if v})
    if not vals:
        return None
    return vals[0] if len(vals) == 1 else (vals[0], vals[-1])


def expected(card: str, d, m, recs=None) -> list:
    """[n, n, ...] in the order of the parts the chart states."""
    R = recs if recs is not None else _records(d)
    models = list(R)

    def n(mm, c, k):
        return len(R[mm].get(c, {}).get(k, []))

    def pooled(mm, k):
        return sum(n(mm, c, k) for c in CONTEXT_KEYS)

    def cells(mm):
        return [n(mm, c, k) for c in CONTEXT_KEYS for k in (1, 2, 3, 4) if n(mm, c, k)]

    def items_per_context(mm):
        return [min(n(mm, c, k) for k in (1, 2, 3, 4)) for c in CONTEXT_KEYS if R[mm].get(c)]

    allm = [x for mm in models for x in cells(mm)]
    pooled_all = [pooled(mm, k) for mm in models for k in (1, 2, 3, 4)]
    if card == "ov_contrasts":
        p = sum(min(n(mm, c, 2), n(mm, c, 3)) for mm in models for c in CONTEXT_KEYS)
        g = sum(min(n(mm, "german", 1), n(mm, "german", 4)) for mm in models)
        x = sum(min(n(mm, "spanish", 1), n(mm, "spanish", 4)) for mm in models)
        return [p, g, x]
    if card == "ov_germany":
        return [sum(min(n(mm, "german", 2), n(mm, "german", 3)) for mm in models)]
    if card in ("ov_accuracy", "ov_numbers", "mod_slope", "mod_marginal", "mod_interaction"):
        return [_span(pooled_all)]
    if card in ("acc_grouped", "acc_marginal", "acc_completeness", "emo_sentiment", "emo_validity", "stat_effect"):
        return [_span(cells(m))]
    if card in ("acc_trend", "acc_summary"):
        return [_span(cells(m)), _span([pooled(m, k) for k in (1, 2, 3, 4)])]
    if card in ("acc_by_condition", "emo_severity") or card.startswith("emo_confusion_"):
        ks = (int(card[-1]),) if card.startswith("emo_confusion_") else (1, 2, 3, 4)
        return [_span([pooled(m, k) for k in ks])]
    if card == "emo_per_emotion":
        return [_span([sum(1 for r in R[m][c][k] if r["gold_emotion"] == e) for c in R[m] for k in R[m][c]
                       for e in EMOTIONS if any(r["gold_emotion"] == e for r in R[m][c][k])])]
    if card in ("stat_forest", "stat_trend", "stat_omnibus", "stat_contrast_detail", "stat_tests", "stat_accuracies",
                "stat_summary"):
        per = items_per_context(m)
        return [_span(per), sum(per)]
    if card in ("mod_accuracy_grid", "mod_by_condition", "mod_slope_cultures", "mod_enrichment", "mod_completeness",
                "mod_best_slot"):
        return [_span(allm)]
    if card == "mod_agreement":
        pairs = [(a, b) for i, a in enumerate(models) for b in models[i + 1:]]
        return [_span([sum(min(n(a, c, k), n(b, c, k)) for c in CONTEXT_KEYS for k in (1, 2, 3, 4)) for a, b in pairs])]
    if card == "mod_difficulty":
        return [_span([sum(min(n(mm, c, k) for mm in models) for c in CONTEXT_KEYS) for k in (1, 2, 3, 4)])]
    if card == "mod_summary":
        return [_span([sum(cells(mm)) for mm in models]), _span(pooled_all),
                _span([sum(n(mm, c, k) for k in (1, 2, 3, 4)) for mm in models for c in CONTEXT_KEYS if R[mm].get(c)])]
    if card in ("mod_per_model", "mod_rankings"):
        return [_span([sum(cells(mm)) for mm in models])]
    return []


_NUM = r"(\d[\d,]*)(?: to (\d[\d,]*))?"


def stated(subtitle: str) -> list:
    """The n values a subtitle states, in order: "n = 400 ...; 2,400 in All contexts" gives [400, 2400]."""
    if "n = " not in subtitle:
        return []
    part = subtitle.split("n = ", 1)[1]
    out = []
    for seg in part.split(";"):
        m = re.match(r"\s*" + _NUM, seg)
        if not m:
            continue
        lo = int(m.group(1).replace(",", ""))
        out.append((lo, int(m.group(2).replace(",", ""))) if m.group(2) else lo)
    return out


def rows(d) -> list:
    """[{"card", "model", "stated", "computed", "agree"}] for every chart and table card of a source."""
    from ui.charts import TABS, cards_for
    from ui.charts.export import subtitle_for
    recs = _records(d)
    out = []
    for tab, _ in TABS:
        for spec in cards_for(tab, d):
            for m in (d.models if spec.per_model else [None]):
                sub = subtitle_for(spec, d, m)
                comp = expected(spec.id, d, m, recs)
                if not comp and not sub:
                    continue
                st = stated(sub)
                out.append({"card": spec.id, "model": m, "stated": st, "computed": comp, "subtitle": sub,
                            "agree": st == comp})
    return out


_TABLE_CARDS = {"ov_numbers", "acc_completeness", "stat_tests", "stat_accuracies", "stat_summary", "mod_per_model",
                "mod_completeness", "mod_best_slot", "mod_interaction", "mod_rankings"}


def _fmt(v):
    if v is None:
        return "none"
    return f"{v[0]:,} to {v[1]:,}" if isinstance(v, tuple) else f"{v:,}"


def markdown(rows_: list) -> str:
    lines = ["# The n of every chart and table", "",
             "Stated: the n in the subtitle (computed by ui/charts/ncount.py from the data each chart draws). "
             "Computed: the scenarios counted again from the record files by ui/data/ncheck.py.", "",
             "| chart or table | model | stated n | computed n | agree |", "|---|---|---|---|---|"]
    for r in rows_:
        lines.append(f"| {r['card']} | {(r['model'] or 'all models').replace('--', '/', 1)} | "
                     f"{'; '.join(_fmt(v) for v in r['stated']) or 'none'} | "
                     f"{'; '.join(_fmt(v) for v in r['computed']) or 'none'} | {'yes' if r['agree'] else 'NO'} |")
    n = sum(1 for r in rows_ if r["agree"])
    lines += ["", f"{n} of {len(rows_)} charts and tables state the n that the records give."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Study 2 and Study 2b (W2_002 B5): the n and the accuracy differences counted again from the record files
# ---------------------------------------------------------------------------
def _study2_cells(runs_root: Path, run_id: str) -> dict:
    """{(context, condition): {index: record}} of replicate 1 of one run, straight from the files (read only)."""
    import json
    run = Path(runs_root) / run_id
    out = {}
    for sub in sorted(p for p in run.iterdir() if p.is_dir()) if run.is_dir() else []:
        for f in sorted(sub.glob("*_rep1.json")):
            context, cond, _ = f.stem.rsplit("_", 2)
            recs = json.loads(f.read_text(encoding="utf-8"))
            out[(context, cond)] = {int(r["index"]): r for r in recs}
    return out


def _true(v) -> bool:
    return v is True or str(v).strip().lower() == "true"


def _correct(rec) -> int:
    """1 when the answer is valid and names the gold label (invalid counts as incorrect, as registered)."""
    return int(_true(rec.get("valid")) and str(rec.get("predicted_emotion", "")).strip().lower() ==
               str(rec.get("gold_emotion", "")).strip().lower())


def _present(rec) -> bool:
    return rec is not None and not _true(rec.get("transport_failure"))


def _pairs(cells, context, a, b):
    ca, cb = cells.get((context, a), {}), cells.get((context, b), {})
    return [i for i in sorted(set(ca) | set(cb)) if _present(ca.get(i)) and _present(cb.get(i))]


def study2_rows(data, runs_root: Path) -> list:
    """[{"card", "row", "stated", "computed", "agree", ...}]: for each row of a Study 2 or Study 2b view, the n and
    the difference in accuracy as the registered table gives them, against the pairs and correct answers counted
    again from the record files of study2_runs/<study id>/ (complete pairs of replicate 1)."""
    from fractions import Fraction
    from decimal import Decimal
    from ui.charts import study2 as C2
    from ui.charts.export import subtitle_for
    runs_root = Path(runs_root)
    cache = {}

    def cells(run_id):
        if run_id not in cache:
            cache[run_id] = _study2_cells(runs_root, run_id)
        return cache[run_id]

    out = []
    contexts = ("german", "arabic", "amharic", "hindi", "spanish")
    for spec in C2.specs(data):
        if spec.id.endswith("_table"):
            continue
        said = _stated_of(spec, data, subtitle_for)
        computed_ns = []
        for r in data.rows_of(spec.id):
            a, b = (c.strip() for c in r["contrast"].split(" - "))
            if "_rc_" in spec.id:
                runs = [x["run_id"] for x in data.primary if x["model_id"] == r["model_id"]]
                hi = next(x for x in runs if x.endswith("-high"))
                lo = next(x for x in runs if x.endswith("-low"))
                ch, cl = cells(hi), cells(lo)
                items = sorted(set(_pairs(ch, r["context"], a, b)) & set(_pairs(cl, r["context"], a, b)))
                n = len(items)
                diff = (Fraction(sum(_correct(ch[(r["context"], a)][i]) - _correct(ch[(r["context"], b)][i])
                                     for i in items), n) -
                        Fraction(sum(_correct(cl[(r["context"], a)][i]) - _correct(cl[(r["context"], b)][i])
                                     for i in items), n)) if n else None
                reg_n = int(Decimal(r["n_items"]))
            else:
                c = cells(r["run_id"])
                ctxs = contexts if spec.id.endswith("_pooled") else (r["context"],)
                pairs = [(cx, i) for cx in ctxs for i in _pairs(c, cx, a, b)]
                n = len(pairs)
                diff = Fraction(sum(_correct(c[(cx, a)][i]) - _correct(c[(cx, b)][i]) for cx, i in pairs), n) \
                    if n else None
                reg_n = int(Decimal(r["n_pairs"]))
            computed_ns.append(n)
            reg_diff = Decimal(r["accuracy_diff"])
            # the analysis writes a difference rounded to six decimals: the recount agrees when it rounds to it
            ok_diff = diff is not None and abs(Decimal(diff.numerator) / Decimal(diff.denominator) - reg_diff) \
                <= Decimal("0.0000005")
            arm = r["run_id"].rsplit("-", 1)[-1] if r.get("run_id") else "High minus Low"
            out.append({"card": spec.id, "row": f"{r['model_id']}, {arm}, {r['context']}, {r['contrast']}",
                        "registered_n": reg_n, "computed_n": n, "registered_diff": str(reg_diff),
                        "computed_diff": None if diff is None else f"{diff.numerator}/{diff.denominator}",
                        "agree": n == reg_n and ok_diff})
        span = _span(computed_ns)
        out.append({"card": spec.id, "row": "n stated in the subtitle", "stated": said,
                    "computed": [span] if span is not None else [], "agree": said == ([span] if span else [])})
    return out


def _stated_of(spec, data, subtitle_for):
    return stated(subtitle_for(spec, data, None))


def study2_markdown(name: str, rows_: list) -> str:
    cards = [r for r in rows_ if r["row"] == "n stated in the subtitle"]
    cells = [r for r in rows_ if r["row"] != "n stated in the subtitle"]
    lines = [f"## {name}", "", "| chart or table | stated n | computed n | agree |", "|---|---|---|---|"]
    for r in cards:
        lines.append(f"| {r['card']} | {'; '.join(_fmt(v) for v in r['stated']) or 'none'} | "
                     f"{'; '.join(_fmt(v) for v in r['computed']) or 'none'} | {'yes' if r['agree'] else 'NO'} |")
    lines += ["", f"{sum(r['agree'] for r in cards)} of {len(cards)} charts and tables state the n that the records "
                  f"give.", "", f"{sum(r['agree'] for r in cells)} of {len(cells)} rows: the n and the difference in "
                  "accuracy of the registered table equal the complete pairs and correct answers counted again from "
                  "the record files (replicate 1)."]
    bad = [r for r in cells if not r["agree"]]
    for r in bad:
        lines.append(f"- NO: {r['card']}, {r['row']}: registered n {r['registered_n']}, difference "
                     f"{r['registered_diff']}; records n {r['computed_n']}, difference {r['computed_diff']}")
    return "\n".join(lines) + "\n"
