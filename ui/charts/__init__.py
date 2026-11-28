"""Renderers of every chart and table of the Results screen (specification Section 5A). No Qt."""

from ui.charts import accuracy, emotions, models, overview, statistics

TABS = (
    ("overview", "Overview"),
    ("accuracy", "Accuracy"),
    ("emotions", "Emotions and errors"),
    ("statistics", "Statistics"),
    ("models", "Models"),
    ("reports", "Reports"),
)

CARDS = overview.CARDS + accuracy.CARDS + emotions.CARDS + statistics.CARDS + models.CARDS
BY_ID = {c.id: c for c in CARDS}


def cards_for(tab: str, data=None) -> list:
    out = []
    for c in CARDS:
        if c.tab != tab:
            continue
        if data is not None:
            if data.kind not in c.sources:
                continue
            if c.needs_study1 and not data.is_study1():
                continue
        out.append(c)
    return out
