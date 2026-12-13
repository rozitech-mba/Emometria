"""Results views of Study 2 and Study 2b (release item C6), in the chart language of the other Results tabs.

They present the registered tables of analysis_study2/<study id>/ and compute nothing:
  - per primary contrast a forest chart and its table, by the registered and the plain name ("S2-X minus S2-B,
    cultural content alone"); one panel per confirmatory model (Study 2) or per model and arm (Study 2b);
    differences and intervals in percentage points; cluster-swap permutation p-values exactly as their fractions
    give them; the n of every row;
  - Study 2b: the reasoning contrast, arm High minus arm Low (a registered secondary estimand: intervals, no test);
  - the contrasts pooled across the five cue contexts, labelled exploratory;
  - the scenario table as registered, and for Study 2 the cue dose.
Numbers keep the exact decimal of the registered table (a string read from the CSV) up to ui.format, so that the
screen, the chart, the report and the workbook show the digits the table gives.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import numpy as np

from ui import chart_style as CS, format as F, tokens as T
from ui.charts.base import CardSpec, no_data, sign_colour
from ui.data import study2 as D
from ui.data.contexts import ctx_key, ctx_rank, ctx_short
from ui.data.tables import Table

PRIMARY = [q[0] for q in D.QUESTIONS]
CUE_CODES = ("s2l", "s2xl")
TOKEN = {"s2x - s2b": "x_b", "s2l - s2b": "l_b", "s2xl - s2x": "xl_x", "s2x - s2m": "x_m",
         "s2x - s2a": "x_a", "s2b - s2a": "b_a", "s2m - s2b": "m_b", "s2h - s2xl": "h_xl"}
ARMS = ("low", "high")
PROVIDER_ORDER = ("claude", "anthropic/", "openai/", "google/")
POINT_COLS = ("Difference", "CI low", "CI high", "Family CI low", "Family CI high", "High minus Low")


def _dec(v):
    """The exact decimal of a table cell, or None."""
    if v in (None, ""):
        return None
    return Decimal(str(v))


def _fl(v):
    d = _dec(v)
    return None if d is None else float(d)


def _pp(v):
    """A proportion of the table in percentage points, exactly."""
    d = _dec(v)
    return None if d is None else d * 100


def arm_of(run_id: str):
    return next((a for a in ARMS if str(run_id).endswith(f"-{a}")), None)


def _model_rank(m: str) -> int:
    return next((i for i, p in enumerate(PROVIDER_ORDER) if m.startswith(p)), len(PROVIDER_ORDER))


def is_study2_kind(kind: str) -> bool:
    return kind in ("study2", "study2b")


class Study2Source:
    """The data object of one study's Results views: its rows, its entries (model, or model and arm), its names."""

    def __init__(self, adir, study: str = None, root: Path = None):
        self.adir = Path(adir)
        self.study = study or ("S2B" if "S2B" in self.adir.name else "S2")
        self.root = Path(root) if root is not None else D.APP_DIR
        cfg = D.STUDIES[self.study]
        self.prefix = "s2" if self.study == "S2" else "s2b"
        self.kind = "study2" if self.study == "S2" else "study2b"
        self.primary = [r for r in self._csv("primary.csv") if r.get("mode") == "complete"]
        self.pooled = [r for r in self._csv("pooled_exploratory.csv") if r.get("mode", "complete") == "complete"]
        self.reasoning = self._csv("reasoning_contrast_primary.csv") if self.study == "S2B" else []
        models = sorted(dict.fromkeys(r["model_id"] for r in self.primary), key=lambda m: (_model_rank(m), m))
        if self.study == "S2B":
            self.entries = [(m, a) for m in models for a in ARMS
                            if any(r["model_id"] == m and arm_of(r["run_id"]) == a for r in self.primary)]
        else:
            self.entries = [(m, None) for m in models]
        self.models = models
        self.source = {"label": cfg["name"], "kind": self.kind, "root": self.adir, "models": models}

    def _csv(self, name):
        p = self.adir / name
        return D.read_csv(p) if p.is_file() else []

    # names
    def is_study1(self):
        return False

    def name(self, m):
        return m

    def entry_name(self, entry) -> str:
        m, arm = entry
        return m if arm is None else f"{m}, arm {arm.capitalize()}"

    def source_line(self) -> str:
        from __about__ import VERSION
        return f"Emometria {VERSION}, {self.source['label']}"

    # rows
    def primary_rows(self, contrast, entry):
        m, arm = entry
        rs = [r for r in self.primary if r["contrast"] == contrast and r["model_id"] == m
              and (arm is None or arm_of(r["run_id"]) == arm)]
        return sorted(rs, key=lambda r: ctx_rank(r["context"]))

    def reasoning_rows(self, contrast, model):
        rs = [r for r in self.reasoning if r["contrast"] == contrast and r["model_id"] == model]
        return sorted(rs, key=lambda r: ctx_rank(r["context"]))

    def pooled_rows(self):
        codes = list(TOKEN)
        models = sorted(dict.fromkeys(r["model_id"] for r in self.pooled), key=lambda m: (
            m not in self.models, _model_rank(m), m))
        out = []
        for c in codes:
            for m in models:
                for a in (ARMS if self.study == "S2B" else (None,)):
                    out += [r for r in self.pooled if r["contrast"] == c and r["model_id"] == m and
                            (a is None or arm_of(r["run_id"]) == a)]
        return out

    # the models and the n of a card (ui/charts/export.py and ui/charts/ncount.py ask here)
    def models_of(self, spec):
        if spec.id.endswith("_pooled"):
            return sorted(dict.fromkeys(r["model_id"] for r in self.pooled), key=lambda m: (
                m not in self.models, _model_rank(m), m))
        return list(self.models)

    def rows_of(self, card: str) -> list:
        base = card[:-len("_table")] if card.endswith("_table") else card
        if base.endswith("_pooled"):
            return self.pooled_rows()
        for c, tok in TOKEN.items():
            if base == f"{self.prefix}_{tok}":
                return [r for e in self.entries for r in self.primary_rows(c, e)]
            if base == f"s2b_rc_{tok}":
                return [r for m in self.models for r in self.reasoning_rows(c, m)]
        return []

    def n_parts_of(self, card: str) -> list:
        rows = self.rows_of(card)
        if not rows:
            return []
        if "_rc_" in card:
            ns, what = [r["n_items"] for r in rows], "scenarios per row, in each arm"
        elif card.endswith("_pooled"):
            ns, what = [r["n_pairs"] for r in rows], "scenario pairs per row (five contexts together)"
        else:
            ns, what = [r["n_pairs"] for r in rows], "scenario pairs per row"
        vals = sorted({int(Decimal(v)) for v in ns if v not in (None, "")})
        if not vals:
            return []
        return [(vals[0] if len(vals) == 1 else (vals[0], vals[-1]), what)]


def contrast_title(contrast: str) -> str:
    return D.contrast_title(contrast)


# ---------------------------------------------------------------------------
# Forest chart: one panel per entry, a shared scale, the value of every row beside it (as stat_forest)
# ---------------------------------------------------------------------------
PANEL_PX = 140


def _forest(fig, panels, title_of):
    """panels: [(entry, [(context label, est, lo, hi)])], in percentage points (Decimals)."""
    n = len(panels)
    axes = CS.subplots(fig, n, 2, sharex="col", gridspec_kw={"width_ratios": [3.2, 1.6], "hspace": 0.12,
                                                             "wspace": 0.02})
    mono = CS.register_fonts()["mono"]
    allv = [float(v) for _, pts in panels for p in pts for v in p[2:] if v is not None] or [1.0]
    lim = max(abs(min(allv)), abs(max(allv)), 1.0) * 1.15
    for i, (entry, pts) in enumerate(panels):
        ax, side = axes[i]
        CS.style_axes(ax, grid_axis="x")
        side.axis("off")
        y = np.arange(len(pts))[::-1]
        for yi, (lab, est, lo, hi) in zip(y, pts):
            if est is None:
                continue
            c = sign_colour(float(est))
            ax.plot([float(lo), float(hi)], [yi, yi], color=c, linewidth=2.5, solid_capstyle="round")
            ax.scatter([float(est)], [yi], s=26, color=c, zorder=4, edgecolor=T.WHITE, linewidth=1)
            side.text(0.02, yi, F.points_with_interval(est, lo, hi), va="center", fontsize=6.5, color=T.TEXT,
                      family=mono, transform=side.transData)
        for a in (ax, side):
            a.set_ylim(-0.6, len(pts) - 0.4)
        side.set_xlim(0, 1)
        ax.axvline(0, color=T.MUTED, linewidth=1.0, linestyle="--")
        ax.set_yticks(y)
        ax.set_yticklabels([p[0] for p in pts], fontsize=7)
        ax.set_title(title_of(entry), loc="left", fontsize=8)
        ax.set_xlim(-lim, lim)
        ax.xaxis.set_major_formatter(F.axis_points())
        ax.tick_params(axis="x", labelbottom=True)      # D2: the scale under every panel of a long chart
    axes[-1][0].set_xlabel("Difference in accuracy (points)")


def _points(rows):
    return [(ctx_short(r["context"]), _pp(r["accuracy_diff"]), _pp(r["accuracy_ci95_low"]),
             _pp(r["accuracy_ci95_high"])) for r in rows]


def _height(n_panels: int) -> int:
    return 72 + PANEL_PX * n_panels


# ---------------------------------------------------------------------------
# Primary family
# ---------------------------------------------------------------------------
def primary_specs(data: Study2Source, contrast: str) -> list:
    tok, prefix = TOKEN[contrast], data.prefix
    cues = any(contrast.startswith(c + " ") for c in CUE_CODES) and data.study == "S2"
    arm_col = data.study == "S2B"

    def draw(fig, d, m=None):
        panels = [(e, _points(d.primary_rows(contrast, e))) for e in d.entries]
        if not any(p for _, p in panels):
            return no_data(fig)
        _forest(fig, panels, d.entry_name)

    def table(d, m=None):
        cols = ["Model"] + (["Arm"] if arm_col else []) + [
            "Context", "Difference", "CI low", "CI high", "Family CI low", "Family CI high", "Permutation p",
            "Bonferroni p", "Scenario pairs"] + (["Cue units", "Cue tokens"] if cues else [])
        dose = D.cue_dose(d.root) if cues else {}
        body = []
        for e in d.entries:
            for r in d.primary_rows(contrast, e):
                line = [e[0]] + ([e[1].capitalize()] if arm_col else []) + [
                    ctx_short(r["context"]), _fl(r["accuracy_diff"]), _fl(r["accuracy_ci95_low"]),
                    _fl(r["accuracy_ci95_high"]), _fl(r.get("accuracy_ci_family_low")),
                    _fl(r.get("accuracy_ci_family_high")), _fl(r.get("p_value")), _fl(r.get("p_bonferroni")),
                    int(Decimal(r["n_pairs"]))]
                if cues:
                    dz = dose.get(ctx_key(r["context"]), {})
                    line += [dz.get("units"), dz.get("tokens")]
                body.append(line)
        kinds = {c: "points_prop" for c in POINT_COLS}
        kinds.update({"Permutation p": "perm_p", "Bonferroni p": "perm_p", "Scenario pairs": "count",
                      "Cue units": "count", "Cue tokens": "count"})
        return Table(f"{prefix}_{tok}", f"{contrast_title(contrast)} ({D.STUDIES[d.study]['name']})", cols, body,
                     kinds=kinds, meta={"unit": "percentage points", "chart": f"{prefix}_{tok}.png",
                                        "registered table": f"{D.STUDIES[d.study]['analysis'].as_posix()}/primary.csv"})

    def display(d, m=None):
        # The screen table (D1): the unit is named once in the subtitle, the n once in the subtitle; the family
        # interval and the bounds as numbers are in the Table download.
        cols = ["Model"] + (["Arm"] if arm_col else []) + [
            "Context", "Difference", "95% interval", "Permutation p", "Bonferroni p"]
        body = []
        for e in d.entries:
            for r in d.primary_rows(contrast, e):
                body.append([e[0]] + ([e[1].capitalize()] if arm_col else []) + [
                    ctx_short(r["context"]), F.points(_pp(r["accuracy_diff"]), unit=False),
                    F.interval(_pp(r["accuracy_ci95_low"]), _pp(r["accuracy_ci95_high"])),
                    F.perm_p_value(_dec(r["p_value"])), F.perm_p_value(_dec(r["p_bonferroni"]))])
        return Table(f"{prefix}_{tok}", "", cols, body, kinds={
            "Difference": "points_shown", "95% interval": "points_shown", "Permutation p": "perm_p",
            "Bonferroni p": "perm_p"})

    scope = "per model and arm" if arm_col else "per confirmatory model"
    sub = (f"Registered primary family, replicate 1, {scope} and cue context: difference in accuracy (points) with "
           f"its 95% cluster-bootstrap interval; one shared scale")
    tsub = (f"Difference and 95% interval in percentage points; permutation p: cluster swap, 19,999 assignments; "
            f"Bonferroni over the four contrasts {scope}. The Table download adds the family interval (Bonferroni "
            f"level) and each bound in its own column")
    if cues:
        tsub += " and the cue dose of each context (prompts/study2/CUE_DOSE.md)"
    return [
        CardSpec(f"{prefix}_{tok}", data.kind, contrast_title(contrast), sub, draw, table, per_model=False,
                 height=_height(len(data.entries)), sources=(data.kind,)),
        CardSpec(f"{prefix}_{tok}_table", data.kind, f"The tests: {contrast_title(contrast)}", tsub, None, table,
                 per_model=False, sources=(data.kind,), extra={"display": display}),
    ]


# ---------------------------------------------------------------------------
# Study 2b: reasoning contrast, arm High minus arm Low (registered secondary estimand; no test)
# ---------------------------------------------------------------------------
def reasoning_marks(r: dict) -> str:
    """The interpretation marks of a registered reasoning row (protocol 3.3), as the CSV states them; "none" if none."""
    marks = [r.get(k, "").strip() for k in ("marking", "uptake_marking", "replicate_agreement_note")]
    if r.get("informative_about_reasoning") == "False" and not any("uninformative" in m for m in marks):
        marks.append("uninformative about reasoning")
    if r.get("low_reasoning_uptake") == "True" and not any("uptake" in m for m in marks):
        marks.append("low reasoning uptake")
    return "; ".join(m for m in marks if m) or "none"


RC_DIFF = "High minus\nLow"                      # the header of the difference in the reasoning values table


def _pair(high: str, low: str) -> str:
    """Arm High and arm Low in one cell: "89.5% / 11.0%"."""
    return F._rec(f"{high} / {low}")


def reasoning_marks_line(d: Study2Source, contrast: str) -> str:
    """The marks of the protocol (Section 3.3) of one reasoning contrast, in one line: none, or the marked rows by
    model and context (W2_005)."""
    marked = [f"{mo}, {ctx_short(r['context'])}: {reasoning_marks(r)}" for mo in d.models
              for r in d.reasoning_rows(contrast, mo) if reasoning_marks(r) != "none"]
    return "Marks (protocol Section 3.3): " + ("; ".join(marked) if marked else "none in this contrast")


def reasoning_specs(data: Study2Source, contrast: str) -> list:
    tok = TOKEN[contrast]
    cid = f"s2b_rc_{tok}"

    def draw(fig, d, m=None):
        panels = [((mo, None), _points(d.reasoning_rows(contrast, mo))) for mo in d.models]
        if not any(p for _, p in panels):
            return no_data(fig)
        _forest(fig, panels, lambda e: e[0])

    def table(d, m=None):
        # Uptake, agreement and marks beside the estimate, as the protocol reports them (Codex review of 1.1.0).
        cols = ["Model", "Context", "High minus Low", "CI low", "CI high", "Mean reasoning tokens, High",
                "Mean reasoning tokens, Low", "Reasoning uptake, High", "Reasoning uptake, Low",
                "Replicate agreement, High", "Replicate agreement, Low", "Marks", "Scenarios"]
        body = [[mo, ctx_short(r["context"]), _fl(r["accuracy_diff"]), _fl(r["accuracy_ci95_low"]),
                 _fl(r["accuracy_ci95_high"]), _fl(r["mean_reasoning_tokens_high"]),
                 _fl(r["mean_reasoning_tokens_low"]), _fl(r["reasoning_share_high"]), _fl(r["reasoning_share_low"]),
                 _fl(r["replicate_agreement_high"]) if r["replicate_agreement_high"] else None,
                 _fl(r["replicate_agreement_low"]) if r["replicate_agreement_low"] else None,
                 reasoning_marks(r), int(Decimal(r["n_items"]))]
                for mo in d.models for r in d.reasoning_rows(contrast, mo)]
        return Table(cid, f"Arm High minus arm Low: {contrast_title(contrast)} (Study 2b)", cols, body,
                     kinds={"High minus Low": "points_prop", "CI low": "points_prop", "CI high": "points_prop",
                            "Mean reasoning tokens, High": "stat", "Mean reasoning tokens, Low": "stat",
                            "Reasoning uptake, High": "share", "Reasoning uptake, Low": "share",
                            "Replicate agreement, High": "share", "Replicate agreement, Low": "share",
                            "Marks": "text", "Scenarios": "count"},
                     meta={"unit": "percentage points", "chart": f"{cid}.png",
                           "registered table": "analysis_study2/S2B-2026/reasoning_contrast_primary.csv"})

    def display(d, m=None):
        # W2_005: one column per pair, so that the table fits its card; the marks stand in one line under the
        # table (reasoning_marks_line). The Table download keeps every column.
        cols = ["Model", "Context", RC_DIFF, "95% interval", "Tokens,\nHigh / Low", "Uptake,\nHigh / Low",
                "Agreement,\nHigh / Low"]                 # two-line headers: the table fits at the narrow window
        body = [[mo, ctx_short(r["context"]), F.points(_pp(r["accuracy_diff"]), unit=False),
                 F.interval(_pp(r["accuracy_ci95_low"]), _pp(r["accuracy_ci95_high"])),
                 _pair(F.number(_dec(r["mean_reasoning_tokens_high"]), 1),
                       F.number(_dec(r["mean_reasoning_tokens_low"]), 1)),
                 _pair(F.share(r["reasoning_share_high"]), F.share(r["reasoning_share_low"])),
                 _pair(F.share(r["replicate_agreement_high"]) if r["replicate_agreement_high"] else "not given",
                       F.share(r["replicate_agreement_low"]) if r["replicate_agreement_low"] else "not given")]
                for mo in d.models for r in d.reasoning_rows(contrast, mo)]
        return Table(cid, "", cols, body, kinds={RC_DIFF: "points_shown", "95% interval": "points_shown"})

    title = f"Arm High minus arm Low: {contrast_title(contrast)}"
    sub = ("Registered secondary estimand, not a test: the contrast in arm High minus the same contrast in arm Low, "
           "per model and cue context, replicate 1; points with 95% cluster-bootstrap intervals; one shared scale")
    return [
        CardSpec(cid, data.kind, title, sub, draw, table, per_model=False, height=_height(len(data.models)),
                 sources=(data.kind,)),
        CardSpec(f"{cid}_table", data.kind, f"The values: {title}",
                 "In percentage points, intervals only, no p-value, as registered; tokens: the mean reasoning tokens "
                 "per answer in each arm; uptake: the share of answers that billed reasoning tokens; agreement: "
                 "replicate 1 against replicate 2 in each arm; each pair reads arm High / arm Low; the marks of the "
                 "protocol (Section 3.3) in the line under the table", None,
                 table, per_model=False, sources=(data.kind,), extra={"display": display}),
    ]


# ---------------------------------------------------------------------------
# Pooled across the five cue contexts (exploratory)
# ---------------------------------------------------------------------------
def pooled_spec(data: Study2Source) -> CardSpec:
    prefix, arm_col = data.prefix, data.study == "S2B"

    def lead(d, r):
        cells = [contrast_title(r["contrast"]), r["model_id"]]
        if arm_col:
            cells.append((arm_of(r["run_id"]) or "").capitalize())
        else:
            cells.append(r.get("role", ""))
        return cells

    third = "Arm" if arm_col else "Role"

    def table(d, m=None):
        cols = ["Contrast", "Model", third, "Difference", "CI low", "CI high", "Scenario pairs"]
        body = [lead(d, r) + [_fl(r["accuracy_diff"]), _fl(r["accuracy_ci95_low"]), _fl(r["accuracy_ci95_high"]),
                              int(Decimal(r["n_pairs"]))] for r in d.pooled_rows()]
        return Table(f"{prefix}_pooled", f"Pooled across the cue contexts, exploratory ({D.STUDIES[d.study]['name']})",
                     cols, body, kinds={"Difference": "points_prop", "CI low": "points_prop", "CI high": "points_prop",
                                        "Scenario pairs": "count"},
                     meta={"unit": "percentage points", "chart": "",
                           "registered table": f"{D.STUDIES[d.study]['analysis'].as_posix()}/pooled_exploratory.csv"})

    def display(d, m=None):
        cols = ["Contrast", "Model", third, "Difference", "95% interval"]
        body = [lead(d, r) + [F.points(_pp(r["accuracy_diff"]), unit=False),
                              F.interval(_pp(r["accuracy_ci95_low"]), _pp(r["accuracy_ci95_high"]))]
                for r in d.pooled_rows()]
        return Table(f"{prefix}_pooled", "", cols, body, kinds={"Difference": "points_shown",
                                                                "95% interval": "points_shown"})

    sub = ("Exploratory, as the registration says of every result pooled across contexts: each contrast over "
           "Germany, UAE, Ethiopia, India and Mexico together, in percentage points with 95% cluster-bootstrap "
           "intervals, no p-value" + ("" if arm_col else "; generalisation and continuity models in their own rows"))
    return CardSpec(f"{prefix}_pooled", data.kind, "Pooled across the cue contexts (exploratory)", sub, None, table,
                    per_model=False, sources=(data.kind,), extra={"display": display})


def specs(data: Study2Source) -> list:
    """Every card of a study's Results view, in reading order."""
    out = []
    for c in PRIMARY:
        if any(r["contrast"] == c for r in data.primary):
            out += primary_specs(data, c)
    if data.study == "S2B":
        for c in PRIMARY:
            if any(r["contrast"] == c for r in data.reasoning):
                out += reasoning_specs(data, c)
    if data.pooled:
        out.append(pooled_spec(data))
    return out


def cards(data: Study2Source) -> list:
    from PySide6.QtWidgets import QTextBrowser
    from ui.widgets.base import Card, card_header
    from ui.widgets.cards import ResultCard, make_table_widget
    from ui import tokens as TK
    from ui.widgets.base import label
    out = []
    for spec in specs(data):
        card = ResultCard(spec, data, None)
        tok = next((t for c, t in TOKEN.items() if spec.id == f"s2b_rc_{t}_table"), None)
        if tok is not None:                    # W2_005: the marks in one line under the values table
            contrast = next(c for c, t in TOKEN.items() if t == tok)
            line = label(reasoning_marks_line(data, contrast), 12.5, colour=TK.MUTED, wrap=True,
                         name=f"{spec.id}_marks")
            card.lay.insertWidget(card.lay.indexOf(card.message), line)
        out.append(card)
    md = D.scenario_table_with_runs(data.adir)
    if md:
        c = Card(padding=(22, 18, 22, 20), spacing=12)
        c.setObjectName(f"{data.prefix}_scenario_table")
        added = md != D.scenario_table(data.adir)
        c.lay.addWidget(card_header("Scenario table", "The registered scenario table, word for word "
                                                      f"({D.STUDIES[data.study]['analysis'].as_posix()}/"
                                                      "SCENARIO_TABLE.md); no verdict is added here" +
                                    ("; the line under each model names its run, from results.json" if added else "")))
        v = QTextBrowser()
        v.setProperty("flat", True)
        v.setMarkdown(md)                     # word for word (W2_003, PI decision of 13 December 2026)
        v.setMinimumHeight(360)
        c.lay.addWidget(v)
        out.append(c)
    dose = D.cue_dose(data.root) if data.study == "S2" else {}
    if dose:
        c = Card(padding=(22, 18, 22, 20), spacing=12)
        c.setObjectName("s2_cue_dose")
        c.lay.addWidget(card_header("Cue dose per context", "Cue units and the token length of the cues slot "
                                                            "(prompts/study2/CUE_DOSE.md)"))
        rows = sorted(dose.items(), key=lambda kv: ctx_rank(kv[0]))
        t = Table("cue_dose", "Cue dose", ["Context", "Cue units", "Unit ids", "Tokens"],
                  [[ctx_short(k), v["units"], v["ids"], v["tokens"]] for k, v in rows],
                  kinds={"Cue units": "count", "Tokens": "count"})
        c.lay.addWidget(make_table_widget(t))
        out.append(c)
    return out
