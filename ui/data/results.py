"""
Sources and computed data of the Results screen (specification Sections 5A and 6.4). No Qt.

A source is the Study 1 archive (the archive folder of the settings), Study 2
(analysis_study2/S2-2026/, when it exists) or one run folder under the runs
folder. Everything is computed on first use and kept for the session.
"""

from __future__ import annotations

import threading
from pathlib import Path

from __about__ import VERSION
from ui.data import legacy, study1, study2
from ui.data.contexts import model_display_name
from ui.data.runs import PRACTICE_LABEL, is_practice_folder, run_folders


def sources(archive_dir, runs_dir, app_dir=None) -> list:
    out = [{"kind": "archive", "key": "archive", "label": "Study 1 archive", "root": Path(archive_dir),
            "models": study1.model_folders(archive_dir), "available": bool(study1.model_folders(archive_dir))}]
    for study, kind in (("S2", "study2"), ("S2B", "study2b")):          # C6: both closed studies
        adir = study2.analysis_dir(app_dir, study) if app_dir else study2.analysis_dir(study=study)
        out.append({"kind": kind, "key": kind, "label": study2.STUDIES[study]["name"], "root": adir,
                    "study": study, "app": Path(app_dir) if app_dir else study2.APP_DIR, "models": [],
                    "available": (adir / "primary.csv").is_file()})
    for folder in run_folders(runs_dir):
        practice = is_practice_folder(folder)   # E3: numbers of a practice run always carry the label
        out.append({"kind": "run", "key": f"run:{folder.name}",
                    "label": f"Run: {folder.name}" + (f". {PRACTICE_LABEL}" if practice else ""),
                    "root": folder.parent, "models": [folder.name], "available": True, "practice": practice})
    return out


class ResultsData:
    """Lazily computed outputs of one source."""

    def __init__(self, source: dict, cache_dir=None):
        self.source = source
        self.cache_dir = cache_dir
        self._lock = threading.RLock()
        self._cache = {}

    @property
    def kind(self):
        return self.source["kind"]

    @property
    def models(self):
        from ui.data.contexts import order_models
        return order_models(self.source["models"])     # anthropic, openai, google (round 2, B2)

    def model_dir(self, model):
        return Path(self.source["root"]) / model

    def source_line(self) -> str:
        return f"Emometria {VERSION}, {self.source['label']}"

    def name(self, model) -> str:
        return model_display_name(model)

    def _get(self, key, fn):
        with self._lock:
            if key not in self._cache:
                self._cache[key] = fn()
            return self._cache[key]

    def analysis(self, model):
        return self._get(("analysis", model), lambda: legacy.analysis(self.model_dir(model)))

    def visual(self, model):
        return self._get(("visual", model), lambda: legacy.visual(self.model_dir(model)))

    def stats(self, model):
        return self._get(("stats", model), lambda: legacy.statistics(self.model_dir(model)))

    def comparison(self):
        return self._get(("comparison",), lambda: legacy.comparison(self.source["root"], self.models))

    def is_study1(self) -> bool:
        return self.kind == "archive" and study1.is_archive(self.source["root"])

    def headlines(self, progress=None):
        return self._get(("headlines",), lambda: study1.headlines(self.source["root"], self.cache_dir, progress))

    def germany(self):
        return self._get(("germany",), lambda: study1.germany_neutral(self.source["root"]))

    def accuracy_table(self):
        return self._get(("accuracy",), lambda: study1.accuracy_table(self.source["root"], self.models))

    def size(self):
        return self._get(("size",), lambda: study1.archive_size(self.source["root"]) if self.models else
                         {"predictions": 0, "models": 0, "contexts": 0})

    def warm(self, tab: str, model=None, progress=None):
        """Compute what a tab needs (called in a background task, with steps in words)."""
        steps = []
        if tab == "overview":
            if self.is_study1():
                steps.append(("Calculating the headline findings", lambda: self.headlines(progress)))
                steps.append(("Counting the German neutral answers", self.germany))
            steps.append(("Counting correct answers per model and condition", self.accuracy_table))
        elif tab in ("accuracy", "emotions"):
            steps.append(("Reading the result files", lambda: self.visual(model)))
            steps.append(("Running Analyse Results", lambda: self.analysis(model)))
        elif tab == "statistics":
            steps.append(("Running the statistical tests (10,000 bootstrap resamples per contrast)",
                          lambda: self.stats(model)))
        elif tab == "models":
            steps.append(("Comparing the models", self.comparison))
        elif tab == "reports":
            steps.append(("Running Analyse Results", lambda: self.analysis(model)))
            steps.append(("Running the statistical tests", lambda: self.stats(model)))
            steps.append(("Comparing the models", self.comparison))
        for i, (text, fn) in enumerate(steps):
            if progress:
                progress(text, i, len(steps))
            fn()
        if progress:
            progress("Drawing the charts", len(steps), len(steps))
        return True
