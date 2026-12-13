"""Study 2 view of the Results screen (specification Section 6.4): presents the files of
study2_analysis.py, one card per primary contrast and model, the scenario table and the cue dose.
It computes nothing. Chart drawing is plain matplotlib; cards() builds the Qt cards."""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path

import numpy as np

from __about__ import VERSION
from ui import chart_style as CS, tokens as T
from ui.charts.base import CardSpec
from ui.data.contexts import BY_KEY
from ui.data.study2 import QUESTIONS
from ui.data.tables import Table

CUE_CODES = ("s2l", "s2xl")


class Study2Source:
    """The minimal data object the cards need (source line and display names)."""

    def __init__(self, adir):
        self.adir = Path(adir)
        self.source = {"label": "Study 2", "kind": "study2"}

    def source_line(self):
        return f"Emometria {VERSION}, Study 2 ({self.adir.name})"

    def name(self, m):
        return m


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def grouped(rows):
    out = OrderedDict()
    order = {q[0]: i for i, q in enumerate(QUESTIONS)}
    for r in sorted(rows, key=lambda r: (order.get(r["contrast"], 99), r.get("model_id", ""))):
        out.setdefault((r["contrast"], r.get("model_id", "")), []).append(r)
    return out


def specs(rows, dose) -> list:
    out = []
    questions = {q[0]: q for q in QUESTIONS}
    for (contrast, model), rs in grouped(rows).items():
        q = questions.get(contrast)
        cues = any(c in contrast for c in CUE_CODES)

        def draw(fig, data, m, rs=rs):
            ax = CS.subplots(fig)[0][0]
            CS.style_axes(ax, grid_axis="x")
            y = np.arange(len(rs))[::-1]
            for yi, r in zip(y, rs):
                est, lo, hi = (_f(r["accuracy_diff"]), _f(r["accuracy_ci95_low"]), _f(r["accuracy_ci95_high"]))
                if est is None:
                    continue
                c = T.CHART_POSITIVE if est >= 0 else T.CHART_NEGATIVE
                ax.plot([100 * lo, 100 * hi], [yi, yi], color=c, linewidth=5, solid_capstyle="round")
                ax.scatter([100 * est], [yi], s=60, color=c, edgecolor=T.WHITE, linewidth=1.5, zorder=4)
                ax.annotate(f"{100 * est:+.2f} [{100 * lo:.2f}, {100 * hi:.2f}]", (100 * hi, yi), xytext=(8, 0),
                            textcoords="offset points", va="center", fontsize=8, color=T.TEXT)
            ax.axvline(0, color=T.MUTED, linewidth=1.2)
            ax.set_yticks(y)
            ax.set_yticklabels([BY_KEY.get(r.get("context"), {}).get("country", r.get("context")) for r in rs])
            ax.set_xlabel("Accuracy difference, percentage points, 95% cluster-bootstrap interval")

        def table(data, m, rs=rs, cues=cues):
            cols = ["Context", "Difference", "CI low", "CI high", "Family CI low", "Family CI high", "p",
                    "Bonferroni p", "Pairs"] + (["Cue units", "Cue tokens"] if cues else [])
            body = []
            for r in rs:
                line = [r.get("context"), _f(r["accuracy_diff"]), _f(r["accuracy_ci95_low"]),
                        _f(r["accuracy_ci95_high"]), _f(r.get("accuracy_ci_family_low")),
                        _f(r.get("accuracy_ci_family_high")), _f(r.get("p_value")), _f(r.get("p_bonferroni")),
                        r.get("n_pairs")]
                if cues:
                    dz = dose.get(r.get("context"), {})
                    line += [dz.get("units"), dz.get("tokens")]
                body.append(line)
            return Table(f"study2_{contrast.replace(' - ', '_vs_')}_{m.replace('/', '_')}",
                         f"{contrast}, {m}", cols, body)

        sub = (q[2] if q else contrast) + f" {model}."
        if cues:
            sub += " Cue dose per context in the table (prompts/study2/CUE_DOSE.md)."
        out.append((CardSpec(f"s2_{contrast.replace(' - ', '_vs_')}_{model.replace('/', '_')}", "study2",
                             f"{q[1] if q else contrast}: {contrast}", sub, draw, table, per_model=False,
                             height=60 + 38 * len(rs), sources=("study2",)), model))
    return out


def cards(rows, dose, adir) -> list:
    from ui.data.study2 import scenario_table
    from ui.widgets.base import Card, card_header
    from ui.widgets.cards import ResultCard, make_table_widget
    from PySide6.QtWidgets import QTextBrowser
    data = Study2Source(adir)
    out = []
    for spec, model in specs(rows, dose):
        card = ResultCard(spec, data, model)
        card.layout().addWidget(make_table_widget(spec.table(data, model)))
        out.append(card)
    md = scenario_table(adir)
    if md:
        c = Card(padding=(22, 18, 22, 20), spacing=12)
        c.setObjectName("s2_scenario_table")
        c.lay.addWidget(card_header("Scenario table", "The competing scenarios of the protocol, with the observed "
                                                      "numbers (SCENARIO_TABLE.md); no verdict is given"))
        v = QTextBrowser()
        v.setProperty("flat", True)
        v.setMarkdown(md)
        v.setMinimumHeight(360)
        c.lay.addWidget(v)
        out.append(c)
    if dose:
        c = Card(padding=(22, 18, 22, 20), spacing=12)
        c.setObjectName("s2_cue_dose")
        c.lay.addWidget(card_header("Cue dose per context", "Cue units and the token length of the cues slot "
                                                            "(prompts/study2/CUE_DOSE.md)"))
        t = Table("cue_dose", "Cue dose", ["Context", "Cue units", "Unit ids", "Tokens"],
                  [[k, v["units"], v["ids"], v["tokens"]] for k, v in dose.items()])
        c.lay.addWidget(make_table_widget(t))
        out.append(c)
    return out
