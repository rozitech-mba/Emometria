"""Emotions and errors tab: V4, V5, V6 and A5 to A9, in the shared style.

Round 2: one panel per emotion with the six contexts on the axis and the four conditions as the ordered blues;
confusion matrices with shares to one decimal next to the counts; contexts in the order of the house standard.
"""

from __future__ import annotations

import numpy as np

import visualize_results as V
from ui import chart_style as CS, format as F, tokens as T
from ui.charts.accuracy import _conds, _cultures, _res, n_text
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, grouped_bars, heatmap, no_data
from ui.data.contexts import cond_number, ctx_short, order_contexts
from ui.data.tables import Table


def _emo_counts(items, emotion):
    sel = [r for r in items if r["gold_emotion"] == emotion]
    return sum(1 for r in sel if r["correct"]), len(sel)


# V6 / A7: one panel per emotion; contexts on the axis; the conditions as the ordered blues
def draw_per_emotion(fig, d, model):
    res = _res(d, model)
    cultures, conds = _cultures(res), _conds(res)
    if not cultures:
        return no_data(fig)
    axes = CS.subplots(fig, 3, 2, sharey=True)
    for idx, emotion in enumerate(V.EMOTIONS):
        ax = axes.flat[idx]
        series = []
        for k in conds:
            cn = [_emo_counts(res[c][k], emotion) if V.has_condition(res, c, k) else None for c in cultures]
            series.append((COND_NAME[k], [(100 * x[0] / x[1]) if x and x[1] else None for x in cn], T.RAMP[k - 1],
                           [F.share(count=x[0], total=x[1]) if x and x[1] else None for x in cn]))
        grouped_bars(ax, [ctx_short(c) for c in cultures], series, label_size=5.0)
        ax.tick_params(axis="x", labelsize=7)
        n_by = [(_emo_counts(res[c][conds[0]], emotion)[1] if V.has_condition(res, c, conds[0]) else 0)
                for c in cultures]
        ax.set_title(f"{emotion.capitalize()}, n = {F.count(min(n_by))} to {F.count(max(n_by))} per bar",
                     loc="left", fontsize=8)
        if idx == 0:
            handles = ax.get_legend_handles_labels()
    for row in axes:
        row[0].set_ylabel("Accuracy (%)", fontsize=7.5)
    CS.fig_legend(fig, *handles)


def table_per_emotion(d, model):
    res = _res(d, model)
    conds = _conds(res)
    rows = []
    for emotion in V.EMOTIONS:
        for c in _cultures(res):
            line = [emotion, ctx_short(c)]
            ns = []
            for k in conds:
                if V.has_condition(res, c, k):
                    cc, n = _emo_counts(res[c][k], emotion)
                    line.append(cc / n if n else None)
                    ns.append(n)
                else:
                    line.append(None)
            line.append(ns[0] if ns else None)
            rows.append(line)
    cols = ["Emotion", "Context"] + [COND_NAME[k] for k in conds] + ["n per condition"]
    return Table("acc_per_emotion", "Accuracy per emotion, context and condition", cols, rows,
                 kinds={**{COND_NAME[k]: "share" for k in conds}, "n per condition": "count"},
                 meta={"unit": "percent", "n": "n per emotion and context in the last column"})


# V4 / A8
def _confusion(res, k):
    items = [r for c in order_contexts(V.CULTURES_ORDER) if V.has_condition(res, c, k) for r in res[c][k]]
    return V.confusion_counts(items) if items else None


def make_confusion(k):
    def draw(fig, d, model):
        m = _confusion(_res(d, model), k)
        if m is None:
            return no_data(fig, f"No data for {COND_NAME[k]}")
        rs = m.sum(axis=1, keepdims=True)
        rs[rs == 0] = 1
        norm = m / rs
        ax = CS.subplots(fig)[0][0]
        CS.style_axes(ax, grid_axis="")
        sub = [[f"({F.count(int(n))})" for n in row] for row in m]
        shares = [[F.share(count=int(m[i][j]), total=int(m[i].sum())) if m[i].sum() else "n/a"
                   for j in range(m.shape[1])] for i in range(m.shape[0])]
        heatmap(ax, norm, V.EMOTIONS, V.EMOTIONS, None, CS.sequential_cmap(), vmin=0, vmax=1, size=6.5,
                texts=[[f"{shares[i][j]}\n{sub[i][j]}" for j in range(m.shape[1])] for i in range(m.shape[0])])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Gold")
        ax.tick_params(axis="x", rotation=30)

    def table(d, model):
        m = _confusion(_res(d, model), k)
        rows = [] if m is None else [[V.EMOTIONS[i]] + [int(v) for v in m[i]] + [int(m[i].sum())]
                                     for i in range(len(V.EMOTIONS))]
        cols = ["Gold"] + V.EMOTIONS + ["n (gold)"]
        return Table(f"confusion_c{k}", f"Confusion matrix, {COND_NAME[k]} (counts; rows gold, columns predicted)",
                     cols, rows, kinds={c: "count" for c in cols[1:]},
                     meta={"unit": "counts", "n": "n per gold label in the last column"})
    return draw, table


# V5 / A9
def draw_severity(fig, d, model):
    res = _res(d, model)
    conds = _conds(res)
    if not conds:
        return no_data(fig)
    mild, severe = [], []
    for k in conds:
        items = [r for c in V.CULTURES_ORDER if V.has_condition(res, c, k) for r in res[c][k]]
        m, s = V.error_severity_counts(items)
        mild.append(m)
        severe.append(s)
    ax = CS.subplots(fig)[0][0]
    x = np.arange(len(conds))
    ax.bar(x, severe, 0.5, color=T.ACCENT, label="Severe: wrong sentiment", linewidth=0)
    ax.bar(x, mild, 0.5, bottom=severe, color=T.RAMP[1], label="Mild: right sentiment, wrong emotion", linewidth=0)
    for i in range(len(conds)):
        ax.annotate(F.count(mild[i] + severe[i]), (x[i], mild[i] + severe[i]), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=8, color=T.TEXT)
        for y, v in ((severe[i] / 2, severe[i]), (severe[i] + mild[i] / 2, mild[i])):
            t = ax.annotate(F.count(v), (x[i], y), ha="center", va="center", fontsize=7.5, color=T.INK)
            t.set_gid("inside")
    ax.set_xticks(x)
    ax.set_xticklabels([COND_NAME[k] for k in conds], fontsize=7.5)
    ax.set_ylabel("Number of errors")
    ax.yaxis.set_major_formatter(F.axis_count())
    top = max(m + s for m, s in zip(mild, severe))
    ax.set_ylim(0, max(top, 1) * 1.18)
    CS.legend(ax)


def table_severity(d, model):
    a = d.analysis(model)
    rows = []
    if not a.get("empty"):
        pcond = sorted(a["report"]["per_condition"].items(), key=lambda kv: cond_number(kv[0]) or 9)
        for label, v in pcond:
            es = v["error_severity"]
            rows.append(["All contexts", COND_NAME.get(cond_number(label), label), es["mild"], es["severe"],
                         es["total_errors"]])
        for country in order_contexts(a["report"]["per_culture"].keys()):
            cr = a["report"]["per_culture"][country]
            for label, v in sorted(cr.items(), key=lambda kv: cond_number(kv[0]) or 9):
                es = v["error_severity"]
                rows.append([ctx_short(country), COND_NAME.get(cond_number(label), label), es["mild"], es["severe"],
                             es["total_errors"]])
    cols = ["Scope", "Condition", "Mild", "Severe", "Total errors"]
    return Table("error_severity", "Error severity (mild = same sentiment, severe = crossed sentiment)", cols, rows,
                 kinds={c: "count" for c in cols[2:]}, meta={"unit": "errors", "n": "errors per cell"})


# A5 / A6
def make_metric(key, title, name):
    def draw(fig, d, model):
        a = d.analysis(model)
        if a.get("empty"):
            return no_data(fig)
        pc = a["report"]["per_culture"]
        countries = order_contexts(pc.keys())
        labels = sorted(next(iter(pc.values())).keys(), key=lambda lab: cond_number(lab) or 9) if pc else []
        ax = CS.subplots(fig)[0][0]
        series = []
        for lab in labels:
            vals = [pc[c].get(lab, {}).get(key) for c in countries]
            k = cond_number(lab) or 1
            series.append((COND_NAME.get(k, lab), [None if v is None else 100 * v for v in vals], T.RAMP[k - 1],
                           [F.share(v) if v is not None else None for v in vals]))
        grouped_bars(ax, [ctx_short(c) for c in countries], series, label_size=5.5)
        ax.set_ylabel(f"{title} (%)")
        CS.legend(ax)

    def table(d, model):
        a = d.analysis(model)
        rows = []
        if not a.get("empty"):
            for label, v in sorted(a["report"]["per_condition"].items(), key=lambda kv: cond_number(kv[0]) or 9):
                rows.append(["All contexts", COND_NAME.get(cond_number(label), label), v[key], v["macro_f1"],
                             v["validity_rate"], v["n_items"]])
            for country in order_contexts(a["report"]["per_culture"].keys()):
                cr = a["report"]["per_culture"][country]
                for label, v in sorted(cr.items(), key=lambda kv: cond_number(kv[0]) or 9):
                    rows.append([ctx_short(country), COND_NAME.get(cond_number(label), label), v[key], v["macro_f1"],
                                 v["validity_rate"], v["n_items"]])
        cols = ["Scope", "Condition", title, "Macro-F1", "Validity rate", "Items"]
        return Table(name, f"{title}, macro-F1 and validity by context and condition", cols, rows,
                     kinds={title: "share", "Macro-F1": "share", "Validity rate": "share", "Items": "count"},
                     meta={"unit": "percent", "n": "items per cell in the last column"})
    return draw, table


_conf = {k: make_confusion(k) for k in (1, 2, 3, 4)}
_sent = make_metric("sentiment_accuracy", "Sentiment accuracy", "sentiment_acc")
_val = make_metric("validity_rate", "Validity rate", "validity_f1")


def _sub(text, what="scenarios per bar"):
    def f(d, m):
        try:
            n = n_text(_res(d, m), what)
        except Exception:  # noqa: BLE001
            n = ""
        return f"{text}; {n}." if n else text
    return f


CARDS = [
    CardSpec("emo_per_emotion", "emotions", "Accuracy per emotion",
             "Percent correct; one panel per emotion, the six contexts on the axis, the four conditions as bars; n "
             "per emotion and context in each panel title and in the table", draw_per_emotion, table_per_emotion,
             legacy=("visualize_results.plot_per_emotion_accuracy", "analyse_results.per_emotion_accuracy"), height=620),
] + [
    CardSpec(f"emo_confusion_{k}", "emotions", f"Confusion matrix, {COND_NAME[k]}",
             _sub("Share of each gold label predicted as each label (percent of the row), with counts",
                  "scenarios per context and condition"), _conf[k][0], _conf[k][1],
             legacy=("visualize_results.plot_confusion_matrix", "analyse_results.confusion_matrix"), height=340, span=1)
    for k in (1, 2, 3, 4)
] + [
    CardSpec("emo_severity", "emotions", "Error severity",
             _sub("Number of errors that keep the sentiment (mild) or cross it (severe)",
                  "scenarios per context and condition"),
             draw_severity, table_severity, legacy=("visualize_results.plot_error_severity",
                                                     "analyse_results.error_severity"), height=300),
    CardSpec("emo_sentiment", "emotions", "Sentiment accuracy",
             _sub("Positive, negative or neutral read correctly, percent"),
             _sent[0], _sent[1], legacy=("analyse_results.sentiment_accuracy",), height=320),
    CardSpec("emo_validity", "emotions", "Validity",
             _sub("Share of replies that are one of the six labels, percent"),
             _val[0], _val[1], legacy=("analyse_results.validity_rate", "analyse_results.macro_f1"), height=320),
]
