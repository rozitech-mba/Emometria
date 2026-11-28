"""Emotions and errors tab: V4, V5, V6 and A5 to A9, in the shared style."""

from __future__ import annotations

import numpy as np

import visualize_results as V
from ui import chart_style as CS, tokens as T
from ui.charts.base import COND_NAME, COND_SHORT, CardSpec, grouped_bars, heatmap, no_data
from ui.charts.accuracy import _cultures, _conds, _res
from ui.data.tables import Table


# V6 / A7
def draw_per_emotion(fig, d, model):
    res = _res(d, model)
    cultures, conds = _cultures(res), _conds(res)
    if not cultures:
        return no_data(fig)
    axes = CS.subplots(fig, 2, 3, sharey=True)
    colours = CS.contexts_palette(len(cultures))
    x = np.arange(len(conds))
    w = 0.8 / len(cultures)
    handles = None
    for idx, emotion in enumerate(V.EMOTIONS):
        ax = axes.flat[idx]
        for j, (c, colour) in enumerate(zip(cultures, colours)):
            vals = [V.per_emotion_acc(res[c][k]).get(emotion, 0) if V.has_condition(res, c, k) else 0 for k in conds]
            ax.bar(x + (j - (len(cultures) - 1) / 2) * w, vals, w * 0.9, color=colour, label=V.CULTURE_LABELS[c],
                   linewidth=0)
        ax.set_title(emotion.capitalize(), loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels([COND_SHORT[k] for k in conds])
        CS.pct_axis(ax, 1.0)
        if idx == 0:
            handles = ax.get_legend_handles_labels()
    CS.fig_legend(fig, *handles)


def table_per_emotion(d, model):
    res = _res(d, model)
    conds = _conds(res)
    rows = []
    for emotion in V.EMOTIONS:
        for c in _cultures(res):
            rows.append([emotion, V.CULTURE_LABELS[c]] + [V.per_emotion_acc(res[c][k]).get(emotion, 0)
                                                          if V.has_condition(res, c, k) else None for k in conds])
    return Table("accuracy_per_emotion", "Accuracy per emotion, culture and condition",
                 ["Emotion", "Culture"] + [COND_NAME[k] for k in conds], rows)


# V4 / A8
def _confusion(res, k):
    items = [r for c in V.CULTURES_ORDER if V.has_condition(res, c, k) for r in res[c][k]]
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
        heatmap(ax, norm, V.EMOTIONS, V.EMOTIONS, lambda v: f"{v:.0%}", CS.sequential_cmap(), vmin=0, vmax=1,
                sub=[[f"({int(n)})" for n in row] for row in m], size=7.5)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Gold")
        ax.tick_params(axis="x", rotation=30)

    def table(d, model):
        m = _confusion(_res(d, model), k)
        rows = [] if m is None else [[V.EMOTIONS[i]] + [int(v) for v in m[i]] for i in range(len(V.EMOTIONS))]
        return Table(f"confusion_matrix_c{k}", f"Confusion matrix, {COND_NAME[k]} (counts; rows gold, columns predicted)",
                     ["Gold"] + V.EMOTIONS, rows)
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
    b1 = ax.bar(x, severe, 0.5, color=T.ACCENT, label="Severe: wrong sentiment", linewidth=0)
    b2 = ax.bar(x, mild, 0.5, bottom=severe, color=T.RAMP[1], label="Mild: right sentiment, wrong emotion", linewidth=0)
    for i in range(len(conds)):
        ax.annotate(f"{mild[i] + severe[i]:,}", (x[i], mild[i] + severe[i]), xytext=(0, 4), textcoords="offset points",
                    ha="center", fontsize=8.5, color=T.TEXT)
        ax.annotate(f"{severe[i]:,}", (x[i], severe[i] / 2), ha="center", va="center", fontsize=8, color=T.INK)
        ax.annotate(f"{mild[i]:,}", (x[i], severe[i] + mild[i] / 2), ha="center", va="center", fontsize=8, color=T.INK)
    ax.set_xticks(x)
    ax.set_xticklabels([COND_NAME[k] for k in conds])
    ax.set_ylabel("Number of errors")
    ax.set_ylim(0, max(m + s for m, s in zip(mild, severe)) * 1.15)
    CS.legend(ax)


def table_severity(d, model):
    a = d.analysis(model)
    rows = []
    if not a.get("empty"):
        for label, v in a["report"]["per_condition"].items():
            es = v["error_severity"]
            rows.append(["All cultures", label, es["mild"], es["severe"], es["total_errors"]])
        for country, cr in a["report"]["per_culture"].items():
            for label, v in cr.items():
                es = v["error_severity"]
                rows.append([country, label, es["mild"], es["severe"], es["total_errors"]])
    return Table("error_severity", "Error severity (mild = same sentiment, severe = crossed sentiment)",
                 ["Scope", "Condition", "Mild", "Severe", "Total errors"], rows)


# A5 / A6
def _per_culture_metric(a, key):
    pc = a["report"]["per_culture"]
    labels = list(next(iter(pc.values())).keys()) if pc else []
    return pc, labels


def make_metric(key, title, name):
    def draw(fig, d, model):
        a = d.analysis(model)
        if a.get("empty"):
            return no_data(fig)
        pc, labels = _per_culture_metric(a, key)
        ax = CS.subplots(fig)[0][0]
        countries = list(pc.keys())
        grouped_bars(ax, countries, [(lab, [pc[c].get(lab, {}).get(key) for c in countries], T.RAMP[i])
                                     for i, lab in enumerate(labels)], label_size=6.0, labels=key != "validity_rate")
        ax.set_ylabel(title)
        CS.legend(ax)

    def table(d, model):
        a = d.analysis(model)
        rows = []
        if not a.get("empty"):
            for label, v in a["report"]["per_condition"].items():
                rows.append(["All cultures", label, v[key], v["macro_f1"], v["validity_rate"], v["n_items"]])
            for country, cr in a["report"]["per_culture"].items():
                for label, v in cr.items():
                    rows.append([country, label, v[key], v["macro_f1"], v["validity_rate"], v["n_items"]])
        return Table(name, f"{title}, macro-F1 and validity by culture and condition",
                     ["Scope", "Condition", title, "Macro-F1", "Validity rate", "Items"], rows)
    return draw, table


_conf = {k: make_confusion(k) for k in (1, 2, 3, 4)}
_sent = make_metric("sentiment_accuracy", "Sentiment accuracy", "sentiment_accuracy")
_val = make_metric("validity_rate", "Validity rate", "validity_and_f1")

CARDS = [
    CardSpec("emo_per_emotion", "emotions", "Accuracy per emotion", "By culture and condition, one panel per emotion",
             draw_per_emotion, table_per_emotion,
             legacy=("visualize_results.plot_per_emotion_accuracy", "analyse_results.per_emotion_accuracy"), height=480),
] + [
    CardSpec(f"emo_confusion_{k}", "emotions", f"Confusion matrix, {COND_NAME[k]}",
             "Share of each gold label predicted as each label, with counts", _conf[k][0], _conf[k][1],
             legacy=("visualize_results.plot_confusion_matrix", "analyse_results.confusion_matrix"), height=330, span=1)
    for k in (1, 2, 3, 4)
] + [
    CardSpec("emo_severity", "emotions", "Error severity", "Errors that keep the sentiment (mild) or cross it (severe)",
             draw_severity, table_severity, legacy=("visualize_results.plot_error_severity",
                                                     "analyse_results.error_severity"), height=300),
    CardSpec("emo_sentiment", "emotions", "Sentiment accuracy", "Positive, negative or neutral read correctly",
             _sent[0], _sent[1], legacy=("analyse_results.sentiment_accuracy",), height=300),
    CardSpec("emo_validity", "emotions", "Validity", "Share of replies that are one of the six labels",
             _val[0], _val[1], legacy=("analyse_results.validity_rate", "analyse_results.macro_f1"), height=300),
]
