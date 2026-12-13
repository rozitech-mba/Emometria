"""The n of every chart and table, computed from the data each one draws (house standard version 5, Section 2,
rule 2; round 3, B).

n_parts(card id, data, model) returns [(n, what)], for example [(400, "scenarios per point in a context panel"),
(2400, "in All contexts")]. The subtitle, the source line and the Index sheet take the n from here; no n is typed.
ui/data/ncheck.py counts the same quantities again from the record files, independently, for N_CHECK.md and the
test.
"""

from __future__ import annotations

from ui import format as F


def _one(values, what):
    vals = sorted({int(v) for v in values if v})
    if not vals:
        return []
    if len(vals) == 1:
        return [(vals[0], what)]
    return [((vals[0], vals[-1]), what)]


def _res(d, m):
    return d.visual(m)["results"]


def _cells(res):
    return [len(res[c][k]) for c in res for k in res[c] if res[c][k]]


def _pooled_per_condition(res):
    conds = sorted({k for c in res for k in res[c]})
    return [sum(len(res[c].get(k, [])) for c in res) for k in conds]


def _rep(d, m):
    s = d.stats(m)
    return None if s.get("empty") else s["report"]


def _cmp(d):
    c = d.comparison()
    return None if c.get("empty") else c


def _all_cells(c):
    return [len(v) for res in c["all_results"].values() for cd in res.values() for v in cd.values() if v]


def _cmp_pooled_condition(c):
    return [v.get("n_items") for pm in c["per_model"].values() for v in pm["per_condition"].values()]


def n_parts(card: str, d, m=None) -> list:
    """[(n, what)] for a card, from the data it draws; [] when the card has no data."""
    if hasattr(d, "n_parts_of"):                 # Study 2 and Study 2b: the n of the registered rows drawn
        return d.n_parts_of(card)
    try:
        return _N[card](d, m) if card in _N else []
    except Exception:  # noqa: BLE001 (no data: no n)
        return []


def text(parts) -> str:
    """n = 400 scenarios per bar; n = 400 to 1,200 ...; two parts joined by a semicolon."""
    out = []
    for i, (n, what) in enumerate(parts):
        num = F.count(n) if not isinstance(n, tuple) else f"{F.count(n[0])} to {F.count(n[1])}"
        out.append(F._rec(f"{'n = ' if i == 0 else ''}{num} {what}"))
    return "; ".join(out)


def _acc_by_condition(d, m):
    a = d.analysis(m)
    return _one([v["n_items"] for v in a["report"]["per_condition"].values()], "scenarios per bar")


def _metric(d, m):
    a = d.analysis(m)
    return _one([v["n_items"] for cr in a["report"]["per_culture"].values() for v in cr.values()],
                "scenarios per bar")


def _stats_two(d, m):
    rep = _rep(d, m)
    return _one([v["n_items"] for v in rep["per_culture"].values()], "scenarios per context") + \
        _one([rep["aggregate"]["n_items"]], "in All contexts")


def _contrasts(d):
    from ui.data.study1 import HEADLINES
    v = d.headlines()["values"]
    return [(v[key]["n_rows"], f"scenario pairs ({short.replace(' vs ', ' minus ')})" if i == 0 else
             f"({short.replace(' vs ', ' minus ')})") for i, (key, _, _, short) in enumerate(HEADLINES)]


def _per_emotion(d, m):
    res = _res(d, m)
    sizes = [sum(1 for r in res[c][k] if r["gold_emotion"] == e) for c in res for k in res[c] for e in
             {r["gold_emotion"] for r in res[c][k]}]
    return _one(sizes, "scenarios per bar, given for each panel in its title and in the table")


def _confusion(k):
    def f(d, m):
        res = _res(d, m)
        return _one([sum(len(res[c].get(k, [])) for c in res)], "scenarios per matrix")
    return f


_N = {
    # Overview
    "ov_contrasts": lambda d, m: _contrasts(d),
    "ov_germany": lambda d, m: _one([d.germany()["n"]], "scenario pairs"),
    "ov_accuracy": lambda d, m: _one([r["cells"][k][1] for r in d.accuracy_table()["rows"] for k in (1, 2, 3, 4)],
                                     "scenarios per bar"),
    "ov_numbers": lambda d, m: _one([r["cells"][k][1] for r in d.accuracy_table()["rows"] for k in (1, 2, 3, 4)],
                                    "scenarios per model and condition"),
    # Accuracy
    "acc_grouped": lambda d, m: _one(_cells(_res(d, m)), "scenarios per bar"),
    "acc_marginal": lambda d, m: _one(_cells(_res(d, m)), "scenarios per condition in each cell"),
    "acc_trend": lambda d, m: _one(_cells(_res(d, m)), "scenarios per point in a context panel") +
    _one(_pooled_per_condition(_res(d, m)), "per point in All contexts"),
    "acc_summary": lambda d, m: _one(_cells(_res(d, m)), "scenarios per context row") +
    _one(_pooled_per_condition(_res(d, m)), "in the row All contexts"),
    "acc_by_condition": _acc_by_condition,
    "acc_completeness": lambda d, m: _one(_cells(_res(d, m)), "scenarios per cell"),
    # Emotions
    "emo_per_emotion": _per_emotion,
    "emo_severity": lambda d, m: _one(_pooled_per_condition(_res(d, m)), "scenarios per bar"),
    "emo_sentiment": _metric,
    "emo_validity": _metric,
    **{f"emo_confusion_{k}": _confusion(k) for k in (1, 2, 3, 4)},
    # Statistics
    "stat_forest": _stats_two, "stat_trend": _stats_two, "stat_omnibus": _stats_two,
    "stat_contrast_detail": _stats_two, "stat_tests": _stats_two, "stat_accuracies": _stats_two,
    "stat_effect": lambda d, m: _one([v["n_items"] for v in _rep(d, m)["per_culture"].values()], "scenarios per bar"),
    "stat_summary": _stats_two,
    # Models
    "mod_accuracy_grid": lambda d, m: _one(_all_cells(_cmp(d)), "scenarios per bar"),
    "mod_by_condition": lambda d, m: _one(_all_cells(_cmp(d)), "scenarios per bar"),
    "mod_slope_cultures": lambda d, m: _one(_all_cells(_cmp(d)), "scenarios per point"),
    "mod_enrichment": lambda d, m: _one(_all_cells(_cmp(d)), "scenarios per condition in each bar"),
    "mod_slope": lambda d, m: _one(_cmp_pooled_condition(_cmp(d)), "scenarios per point"),
    "mod_marginal": lambda d, m: _one(_cmp_pooled_condition(_cmp(d)), "scenarios per condition in each cell"),
    "mod_agreement": lambda d, m: _one([v["n_compared"] for v in _cmp(d)["agree"].values()],
                                       "scenarios compared per pair"),
    "mod_difficulty": lambda d, m: _one([dd["n_items"] for dd in _cmp(d)["difficulty"].values() if dd],
                                        "scenarios per panel"),
    "mod_summary": lambda d, m: _one([sum(len(v) for cd in res.values() for v in cd.values())
                                      for res in _cmp(d)["all_results"].values()], "scenarios overall") +
    _one(_cmp_pooled_condition(_cmp(d)), "per condition") +
    _one([sum(len(v) for v in cd.values()) for res in _cmp(d)["all_results"].values() for cd in res.values()],
         "per context"),
    "mod_per_model": lambda d, m: _one([sum(len(v) for cd in res.values() for v in cd.values())
                                        for res in _cmp(d)["all_results"].values()], "scenarios per model"),
    "mod_completeness": lambda d, m: _one(_all_cells(_cmp(d)), "scenarios per cell"),
    "mod_best_slot": lambda d, m: _one(_all_cells(_cmp(d)), "scenarios per cell"),
    "mod_interaction": lambda d, m: _one(_cmp_pooled_condition(_cmp(d)), "scenarios per condition"),
    "mod_rankings": lambda d, m: _one([sum(len(v) for cd in res.values() for v in cd.values())
                                       for res in _cmp(d)["all_results"].values()], "scenarios per model"),
}
