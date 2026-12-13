"""Results screen, step 4 (specification Sections 5A and 6.4; Results mock-up)."""

from __future__ import annotations

import tempfile
from pathlib import Path

from PySide6.QtCore import QStandardPaths, Qt, QTimer
from PySide6.QtWidgets import (
    QSizePolicy,
    QButtonGroup, QComboBox, QFileDialog, QFrame, QGridLayout, QMenu, QPushButton, QStackedWidget, QTextBrowser,
    QWidget,
)

from ui import format as F, settings as S, theme, tokens as T
from ui.charts import TABS, cards_for
from ui.data import results as R, study1
from ui.data.paths import show as show_path
from ui.pages.base import Page
from ui.tasks import run_task
from ui.widgets.base import (
    Band, Card, EmptyState, FlagLabel, Note, PageHeader, TaskProgress, button, caps, card_header, clear_layout, hairline,
    hbox, label, serif, vbox,
)
from ui.widgets.cards import Downloads, ResultCard, guarded_path, make_table_widget

PER_MODEL_TABS = ("accuracy", "emotions", "statistics", "reports")


def cache_dir() -> Path:
    base = QStandardPaths.writableLocation(QStandardPaths.CacheLocation) or tempfile.gettempdir()
    return Path(base) / "emometria"


class Segmented(QFrame):
    """A row of joined toggle buttons (the source selector and the tabs)."""

    def __init__(self, items, name_prefix, on_pick, parent=None):
        super().__init__(parent)
        self.setObjectName("segmented")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QFrame#segmented {{ border: 1.5px solid {T.PRIMARY}; border-radius: 12px; "
                           f"background: {T.CARD}; }}")
        self.row = hbox(self, 0, (0, 0, 0, 0))
        self.group = QButtonGroup(self)
        self.buttons = {}
        self.name_prefix, self.on_pick = name_prefix, on_pick
        self.set_items(items)

    def set_items(self, items):
        for b in list(self.buttons.values()):
            self.group.removeButton(b)
            b.setParent(None)
        self.buttons = {}
        for i, (key, text, enabled) in enumerate(items):
            b = QPushButton(text)
            b.setProperty("kind", "segment")
            b.setCheckable(True)
            b.setEnabled(enabled)
            b.setCursor(Qt.PointingHandCursor)
            b.setObjectName(f"{self.name_prefix}{key.replace(':', '_')}")
            b.setAccessibleName(text)
            r = 10 if i == 0 else 0
            r2 = 10 if i == len(items) - 1 else 0
            b.setStyleSheet(f"border-top-left-radius: {r}px; border-bottom-left-radius: {r}px; "
                            f"border-top-right-radius: {r2}px; border-bottom-right-radius: {r2}px;")
            b.clicked.connect(lambda _=False, k=key: self.on_pick(k))
            self.group.addButton(b)
            self.buttons[key] = b
            self.row.addWidget(b)

    def select(self, key):
        for k, b in self.buttons.items():
            b.setChecked(k == key)


class ResultsPage(Page):
    key = "results"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.data_by_source = {}
        self.source_key = "archive"
        self.tab = "overview"
        self.model = None
        self.built = {}                      # (source, tab, model) -> container widget
        self._pending = []
        self._jobs = []
        self.src = Segmented([], "results_source_", self.pick_source)
        self.dl_all = button("Download all results", "accent", icon="download", name="results_download_all")
        self.dl_all.clicked.connect(self.download_all)
        self.lay.addWidget(PageHeader("STEP 4 OF 6", "Results", "", actions=(self.src, self.dl_all)))
        bar = hbox(spacing=14)
        self.tabs = Segmented([(k, t, True) for k, t in TABS], "results_tab_", self.pick_tab)
        bar.addWidget(self.tabs)
        bar.addStretch(1)
        self.model_label = label("Model", T.SIZE_SMALL, 600, T.MUTED)
        self.model_combo = QComboBox()
        self.model_combo.setObjectName("results_model")
        self.model_combo.setAccessibleName("Model shown in this tab")
        self.model_combo.setMinimumWidth(220)
        self.model_combo.activated.connect(lambda _: self.pick_model(self.model_combo.currentData()))
        bar.addWidget(self.model_label)
        bar.addWidget(self.model_combo)
        self.lay.addLayout(bar)
        self.task = TaskProgress()
        self.task.setObjectName("results_task")
        self.lay.addWidget(self.task)
        self.dl_note = label("", 12.5, colour=T.MUTED, wrap=True, name="results_download_note")
        self.dl_note.setVisible(False)
        self.lay.addWidget(self.dl_note)
        self.stack = QStackedWidget()
        self.lay.addWidget(self.stack)
        self.lay.addStretch(1)
        app_state.settings_changed.connect(self._settings_changed)
        self.refresh_sources()

    # ----- sources -----
    def refresh_sources(self):
        self.sources = R.sources(S.get(S.RESULTS_DIR), S.output_dir())
        items = [(s["key"], s["label"], s["available"] or s["kind"] == "archive") for s in self.sources]
        self.src.set_items(items)
        if self.source_key not in [s["key"] for s in self.sources]:
            self.source_key = "archive"
        self.src.select(self.source_key)

    def source(self):
        return next(s for s in self.sources if s["key"] == self.source_key)

    def data(self):
        s = self.source()
        key = (s["key"], str(s["root"]), tuple(s["models"]))
        if key not in self.data_by_source:
            self.data_by_source[key] = R.ResultsData(s, cache_dir())
        return self.data_by_source[key]

    def _settings_changed(self):
        old = [(s["key"], str(s["root"])) for s in getattr(self, "sources", [])]
        self.refresh_sources()
        if old != [(s["key"], str(s["root"])) for s in self.sources]:
            self.built.clear()
            while self.stack.count():
                w = self.stack.widget(0)
                self.stack.removeWidget(w)
                w.deleteLater()
            if self.isVisible():
                self.show_current()

    def pick_source(self, key):
        self.source_key = key
        self.src.select(key)
        self.model = None
        self.show_current()

    def pick_tab(self, key):
        self.tab = key
        self.show_current()

    def pick_model(self, model):
        self.model = model
        self.show_current()

    # ----- showing -----
    def on_show(self):
        self.refresh_sources()
        self.show_current()

    def show_current(self):
        self.tabs.select(self.tab)
        s = self.source()
        d = self.data()
        study_view = s["kind"] in ("study2", "study2b")
        per_model = self.tab in PER_MODEL_TABS and not study_view
        self.model_label.setVisible(per_model and bool(d.models))
        self.model_combo.setVisible(per_model and bool(d.models))
        self.tabs.setVisible(not study_view)
        if d.models and self.model not in d.models:
            self.model = d.models[0]
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        for m in d.models:
            self.model_combo.addItem(d.name(m), m)
        if self.model in d.models:
            self.model_combo.setCurrentIndex(d.models.index(self.model))
        self.model_combo.blockSignals(False)
        tab = s["kind"] if study_view else self.tab
        key = (s["key"], str(s["root"]), tab, self.model if tab in PER_MODEL_TABS else None)
        if key in self.built:
            self.stack.setCurrentWidget(self.built[key])
            self._mark_shown()
            return
        container = QWidget()
        container.setObjectName(f"results_view_{tab}")
        lay = vbox(container, 18)
        self.built[key] = container
        self.stack.addWidget(container)
        self.stack.setCurrentWidget(container)
        if study_view:
            self._build_study2(lay, s)
            return
        if not d.models:
            self._empty(lay, s)
            return
        model = self.model
        self.task.step("Calculating")
        job = run_task(d.warm, tab, model, on_step=self.task.step,
                       on_done=lambda _r, c=container, l=lay, t=tab, m=model: self._build_tab(c, l, t, m),
                       on_failed=lambda msg, _det, l=lay: self._failed(l, msg))
        self._jobs.append(job)

    def _empty(self, lay, s):
        if s["kind"] == "archive":
            text = (f"No Study 1 results were found. The archive is expected in {show_path(s['root'])} (three model folders "
                    "with 24 result files each). Choose its folder below or in Setup, Advanced. No numbers are shown "
                    "without data.")
        else:
            text = f"No result files were found in {show_path(s['root'])}."
        lay.addWidget(EmptyState(text))
        if s["kind"] == "archive":
            b = button("Choose the archive folder", "outline", icon="folder", name="results_choose_archive")
            b.clicked.connect(self.choose_archive)
            lay.addWidget(b, 0, Qt.AlignLeft)
        self.task.finish()

    def choose_archive(self):
        d = QFileDialog.getExistingDirectory(self, "Choose the folder of the Study 1 archive", str(S.get(S.RESULTS_DIR)))
        if d:
            S.set(S.RESULTS_DIR, d)
            self.state.settings_changed.emit()

    def _failed(self, lay, msg):
        lay.addWidget(EmptyState(msg))
        self.task.finish(msg)

    def _mark_shown(self):
        self.state.mark_results_shown(self.source())
        self.state.results_source = self.source_key
        self.state.changed.emit()

    def _build_tab(self, container, lay, tab, model):
        d = self.data()
        if tab == "statistics":                       # round 3, C1: the note at the top of the Statistics screen
            from ui.charts.statistics import NOTE_1_0
            holder = QWidget()
            holder.setObjectName("statistics_note")
            hl = vbox(holder, 0)
            note = Note(NOTE_1_0, icon="info")
            note.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
            hl.addWidget(note)
            holder.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
            lay.addWidget(holder)
        if d.source.get("practice"):
            from ui.data.runs import PRACTICE_LABEL
            n = Note(f"{PRACTICE_LABEL}. Every record of this source comes from a practice run: the answers are "
                     "placeholders and no number here describes a model.")
            n.setAccessibleName("results_practice_label")
            lay.addWidget(n)
        if tab == "overview":
            if d.is_study1():
                lay.addWidget(self._headline_band(d))
            else:
                lay.addWidget(label("The headline findings and the Germany card are defined on the Study 1 archive "
                                    "(three models, six contexts); this source shows its own accuracy.", 13,
                                    colour=T.MUTED, wrap=True))
        if tab == "reports":
            self._build_reports(lay, d, model)
            self.task.finish()
            self._mark_shown()
            return
        specs = cards_for(tab, d)
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(18)
        lay.addLayout(grid)
        hist = ("Historical figures of the dissertation: Emometria 1.0.0 drew them in its own style, kept unchanged "
                "(the charts above are those of 1.1.0).")
        legacy = {"accuracy": ("legacy_visualize", "Save the historical 1.0 figure files",
                               f"The seven Visualize Results files under their 1.0 names, in png, pdf or svg. {hist}"),
                  "statistics": ("legacy_stat_plots", "Save the historical 1.0 figure files",
                                 f"The five Statistical Plots files and stats_report.json, as 1.0 wrote them. {hist}"),
                  "models": ("legacy_compare_models", "Save the historical 1.0 figure files",
                             f"The nine Compare Models files and comparison_report.json, as 1.0 wrote them. {hist}")}
        if tab in legacy:
            name, text, note = legacy[tab]
            row = hbox(spacing=12)
            b = button(text, "outline", icon="folder", name=name, tip=note)
            b.clicked.connect(lambda _=False, t=tab: self.legacy_files(t))
            row.addWidget(b)
            row.addWidget(label(note, 12.5, colour=T.MUTED, wrap=True), 1)
            lay.addLayout(row)
        queue = list(specs)
        pos = {"row": 0, "col": 0}

        def step():
            if not queue:
                self.task.finish()
                self._mark_shown()
                return
            spec = queue.pop(0)
            self.task.step("Drawing the charts", len(specs) - len(queue), len(specs))
            try:
                card = ResultCard(spec, d, model if spec.per_model else None)
                if tab == "overview" and spec.id == "ov_germany":
                    self._germany_boxes(card, d)
            except Exception as e:  # noqa: BLE001
                from ui.data.messages import describe_exception
                card = Card()
                card.setObjectName(spec.id)
                card.lay.addWidget(card_header(spec.title, spec.subtitle if isinstance(spec.subtitle, str) else ""))
                card.lay.addWidget(EmptyState(f"This view could not be drawn: {describe_exception(e)}."))
            span = 2 if spec.span == 2 else 1
            if span == 2 and pos["col"] == 1:
                pos["row"] += 1
                pos["col"] = 0
            grid.addWidget(card, pos["row"], pos["col"], 1, span, Qt.AlignTop)   # cards take their content height
            if span == 2:
                pos["row"] += 1
            else:
                pos["col"] += 1
                if pos["col"] == 2:
                    pos["row"] += 1
                    pos["col"] = 0
            QTimer.singleShot(0, step)

        grid.setColumnStretch(0, 13 if tab == "overview" else 1)   # the mock-up's 1.3 to 1
        grid.setColumnStretch(1, 10 if tab == "overview" else 1)
        step()

    # ----- overview pieces -----
    def _headline_band(self, d):
        band = Band(padding=(30, 24, 30, 26), spacing=20)
        band.setObjectName("results_headlines")
        size = d.size()
        top = hbox(spacing=10)
        top.addWidget(label(f"STUDY 1  /  {F.count(size['predictions'])} PREDICTIONS  /  {size['models']} MODELS  /  "
                            f"{size['contexts']} CULTURAL CONTEXTS", 12, 600, T.ON_INK_SUBTLE, letter_spacing=1.2), 1)
        ic = label("")
        ic.setPixmap(theme.icon_pixmap("check", T.ACCENT_ON_DARK, 14))
        top.addWidget(ic)
        top.addWidget(label("REBUILT FROM THE ARCHIVE", 12, 600, T.ACCENT_ON_DARK, letter_spacing=1.2))
        band.lay.addLayout(top)
        h = d.headlines()
        notes = {"pooled C3 - C2": "A small overall gain." if h["values"]["pooled C3 - C2"]["estimate"] > 0 else "",
                 "Germany C4 - C1": "A large gain in one context." if h["values"]["Germany C4 - C1"]["estimate"] > 0
                 else "",
                 "Mexico C4 - C1": "Accuracy was lower with the same kind of prompt."
                 if h["values"]["Mexico C4 - C1"]["estimate"] < 0 else ""}   # round 2, B8
        texts = study1.headline_texts(h["values"])
        self.headline_labels = []
        # Closing point 1: one grid, so the captions, the large figures, the interval lines and the sentences of
        # the three tiles stand on common lines, whatever the length of a caption.
        grid = QGridLayout()
        grid.setHorizontalSpacing(26)
        grid.setVerticalSpacing(6)
        for i, t in enumerate(texts):
            col = 2 * i
            cap_w = QWidget()
            cap = hbox(cap_w, 9)
            if t["flag"]:
                cap.addWidget(FlagLabel(t["flag"], 26, 18, border=T.WHITE), 0, Qt.AlignTop)
            cap.addWidget(label(t["caption"], 13.5, colour=T.ON_INK_MUTED, wrap=True), 1, Qt.AlignTop)
            grid.addWidget(cap_w, 0, col, Qt.AlignTop)
            fig_w = QWidget()
            fig = hbox(fig_w, 10)
            big = label(t["figure"], 52, 600, T.ACCENT_ON_DARK if t["estimate"] < 0 else T.WHITE, kind="serif",
                        name=f"headline_{i}")
            self.headline_labels.append(big)
            fig.addWidget(big, 0, Qt.AlignBaseline)
            fig.addWidget(label("points", 13.5, colour=T.ON_INK_MUTED), 0, Qt.AlignBaseline)
            fig.addStretch(1)
            grid.addWidget(fig_w, 1, col, Qt.AlignBottom)
            grid.addWidget(label(t["interval"], 12.5, colour=T.ON_INK_TEXT, kind="mono", name=f"headline_interval_{i}"),
                           2, col, Qt.AlignTop)
            grid.addWidget(label(notes.get(t["key"], ""), 13.5, colour=T.WHITE, wrap=True,
                                 name=f"headline_note_{i}"), 3, col, Qt.AlignTop)
            grid.setColumnStretch(col, 1)
            if i < 2:
                grid.addWidget(_vline(), 0, col + 1, 4, 1)
        band.lay.addLayout(grid)
        cached = "from the cache of this data" if h["cached"] else "just now"
        band.lay.addWidget(label(f"Computed {cached} with tools/study1_reference.py (seed 42), as "
                                 "analysis_study2/STUDY1_REPRODUCTION.md does.", 11.5, colour=T.ON_INK_SUBTLE))
        return band

    def _germany_boxes(self, card, d):
        """G1: the chart above draws the whole account; the card adds the net result in one sentence."""
        acc = study1.germany_accounts(d.germany())
        net = label(f"Net result: <b>{F.signed_count(acc['net'])} correct answers</b> in C3 against C2 (Germany, three "
                    "models together); the four lines of the account add up to it.", 13, wrap=True,
                    name="ov_germany_net")
        card.lay.insertWidget(card.lay.count() - 1, net)

    # ----- reports -----
    def _build_reports(self, lay, d, model):
        from ui import reports as RP
        for kind, title, made_by, per_model in RP.REPORTS:
            card = Card(padding=(22, 18, 22, 20), spacing=12)
            card.setObjectName(f"report_{kind}")
            btn = button("Download", "quiet", icon="download", name=f"report_{kind}_download",
                         tip=f"Download the {title.lower()} as PDF, Word, text" +
                             (" or JSON" if kind != "analysis" else ""))
            menu = QMenu(btn)
            for fmt, text in (("pdf", "PDF"), ("docx", "Word"), ("txt", "Plain text (as 1.0)")) + \
                             ((("json", "JSON (as 1.0)"),) if kind != "analysis" else ()):
                menu.addAction(text, lambda f=fmt, k=kind, m=model: self.download_report(k, f, m))
            btn.setMenu(menu)
            sub = made_by + (f", {d.name(model)}" if per_model else ", all models")
            card.lay.addWidget(card_header(title, sub, actions=[btn]))
            view = QTextBrowser()
            view.setProperty("flat", True)
            view.setObjectName(f"report_{kind}_view")
            view.setHtml(RP.to_html(RP.document(kind, d, model if per_model else None)))
            view.setMinimumHeight(420)
            card.lay.addWidget(view)
            msg = label("", 12.5, colour=T.MUTED, wrap=True, name=f"report_{kind}_message")
            card.lay.addWidget(msg)
            lay.addWidget(card)

    def download_report(self, kind, fmt, model, path=None):
        from ui import reports as RP
        from ui.pdf import html_to_pdf
        d = self.data()
        per_model = kind != "comparison"
        m = model if per_model else None
        names = {"analysis": "analysis_report", "statistical": "statistical_report", "comparison": "comparison_report"}
        stem = names[kind] + (f"_{d.name(m).replace(' ', '_')}" if m else "")
        if fmt == "json":
            stem = {"statistical": "stats_report", "comparison": "comparison_report"}[kind] + \
                (f"_{d.name(m).replace(' ', '_')}" if m else "")
        path = path or Downloads.ask_save(self, "Save the report", f"{stem}.{fmt}", f"{fmt.upper()} (*.{fmt})")
        msg = self.findChild(QWidget, f"report_{kind}_message")
        if not path:
            return None
        try:
            guarded_path(path)
            if fmt == "pdf":
                html_to_pdf(RP.to_html(RP.document(kind, d, m)), path, title=f"Emometria {kind} report",
                            footer=RP.footer_text(d))
            elif fmt == "docx":
                RP.to_docx(RP.document(kind, d, m), path, footer=RP.footer_text(d))
            elif fmt == "txt":
                Path(path).write_text(RP.legacy_text(kind, d, m), encoding="utf-8")
            else:
                Path(path).write_text(RP.legacy_json(kind, d, m) or "{}", encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            from ui.data.messages import describe_exception
            if msg:
                msg.setText(str(e) if type(e).__name__ == "ArchiveWriteRefused" else
                            f"The report was not saved: {describe_exception(e)}.")
            return None
        if msg:
            msg.setText(f"Saved {Path(path).name} in {show_path(Path(path).parent)}.")
        return Path(path)

    # ----- legacy figure files -----
    def legacy_files(self, tab, out_dir=None, fmt=None, export_report=True):
        from ui.data import legacy as L
        from ui.dialogs import CompareModelsDialog, VisualizeDialog
        from ui.data.runs import model_subdir  # noqa: F401
        d = self.data()
        viz = Path(str(S.get(S.VIZ_DIR)))
        if out_dir is None:
            if tab == "models":
                dlg = CompareModelsDialog(viz / "model_comparison", self)
                if not dlg.exec():
                    return None
                out_dir, fmt, export_report = Path(dlg.output_dir_edit.text()), dlg.format_combo.currentText(), \
                    dlg.export_report_check.isChecked()
            else:
                dlg = VisualizeDialog(viz / self.model, self, "Visualize Results" if tab == "accuracy" else
                                      "Statistical Plots")
                if not dlg.exec():
                    return None
                out_dir, fmt = Path(dlg.output_dir_edit.text()), dlg.format_combo.currentText()
        try:
            from ui.data.guard import refuse_protected_output
            refuse_protected_output(out_dir)
        except Exception as e:  # noqa: BLE001
            self.dl_note.setText(str(e))
            self.dl_note.setVisible(True)
            return None
        model = self.model

        def work(progress):
            if tab == "accuracy":
                return L.legacy_figures_visualize(d.model_dir(model), out_dir, fmt, log=lambda t: progress(t))
            if tab == "statistics":
                return L.legacy_figures_statistics(d.stats(model)["report"], Path(out_dir) / "stats_report.json",
                                                   out_dir, fmt, log=lambda t: progress(t))
            return L.legacy_figures_compare(d.comparison(), out_dir, fmt, export_report, log=lambda t: progress(t))

        def done(files):
            self.task.finish(f"Saved {len(files)} figure files in {show_path(out_dir)}.")

        job = run_task(work, on_step=self.task.step, on_done=done,
                       on_failed=lambda m, _d: self.task.finish(m))
        self._jobs.append(job)
        return job

    # ----- download all -----
    def download_all(self, path=None):
        from datetime import datetime
        from ui.charts.export import download_all, download_all_closed_study
        d = self.data()
        closed = self.source().get("kind") in ("study2", "study2b")   # their models are not in the source list
        if closed and not self.source().get("available"):
            self.dl_note.setText("The registered tables of this study are not in this copy of the repository.")
            self.dl_note.setVisible(True)
            return None
        if not closed and not d.models:
            self.dl_note.setText("There are no results to download for this source.")
            self.dl_note.setVisible(True)
            return None
        name = f"emometria_results_{self.source_key.replace(':', '_')}_{datetime.now():%Y%m%d-%H%M}.zip"
        path = path or Downloads.ask_save(self, "Download all results", name, "Zip (*.zip)")
        if not path:
            return None
        try:
            guarded_path(path)
        except Exception as e:  # noqa: BLE001
            self.dl_note.setText(str(e))
            self.dl_note.setVisible(True)
            return None
        work = Path(tempfile.mkdtemp(prefix="emometria_all_"))
        self.dl_all.setEnabled(False)

        def done(res):
            self.dl_all.setEnabled(True)
            self.task.finish(f"Saved {Path(path).name} in {show_path(Path(path).parent)}: {len(res[1]['tables'])} tables and "
                             f"{len(res[1]['figures'])} chart files.")
            self.state.mark_exported()

        def failed(msg, _det):
            self.dl_all.setEnabled(True)
            self.task.finish(msg)

        src = self.source()
        job = run_task((lambda progress: download_all_closed_study(src, path, work, progress)) if closed else
                       (lambda progress: download_all(d, path, work, progress)), on_step=self.task.step, on_done=done,
                       on_failed=failed)
        self._jobs.append(job)
        return job

    # ----- Study 2 -----
    def _build_study2(self, lay, s):
        """Study 2 and Study 2b (C6): the registered tables of analysis_study2/<study id>/, in the house standard."""
        from ui.charts import study2 as C2
        adir = Path(s["root"])
        name = s["label"]
        if not (adir / "primary.csv").is_file():
            where = show_path(adir)
            text = (f"The {name} analysis is not there. Its registered tables are expected in {where} "
                    f"(primary.csv, written by study2_analysis.py after the research run); no numbers are shown "
                    f"without them.")
            lay.addWidget(EmptyState(text))
            self.task.finish()
            return
        data = C2.Study2Source(adir, s.get("study"), s.get("app"))
        for card in C2.cards(data):
            lay.addWidget(card)
        self.task.finish()
        self._mark_shown()


def _vline():
    f = QFrame()
    f.setFixedWidth(1)
    f.setStyleSheet(f"background: {T.INK_LINE};")
    return f
