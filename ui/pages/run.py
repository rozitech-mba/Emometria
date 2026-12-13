"""Run screen, step 3 (specification Sections 6.3 and 4.3; Main mock-up, version 3)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QRegularExpression, Qt, QTimer
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout, QMenu, QMessageBox, QPlainTextEdit, QWidget,
)

import config as cfg
from run_experiment import CLASSIFICATION_INSTRUCTION, CONDITIONS, model_subdir
from ui import settings as S, theme, tokens as T
from ui.data import runs as R
from ui.data.contexts import CONTEXTS, STUDY1_CONDITIONS
from ui.data.messages import money
from ui.data.money import price_for
from ui.data.paths import scrub, show as show_path
from ui.pages.base import Page
from ui.widgets.base import (
    Card, Chip, FlagLabel, PageHeader, StatTile, ThinBar, button, caps, clear_layout, hbox, label, legend_item,
    serif, vbox,
)


class Pill(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setObjectName("pill")
        row = hbox(self, 8, (14, 0, 14, 0))
        self.setFixedHeight(36)
        self.dot = QWidget()
        self.dot.setFixedSize(9, 9)
        self.icon = label("")
        self.text = label("", 13, 600)
        row.addWidget(self.dot)
        row.addWidget(self.icon)
        row.addWidget(self.text)

    def set(self, text, bg, fg, dot=None, icon=None, outline=None):
        border = f"border: 1px solid {outline};" if outline else "border: none;"
        self.setStyleSheet(f"QFrame#pill {{ background: {bg}; {border} border-radius: 18px; }}")
        self.text.setText(text)
        self.text.setStyleSheet(f"color: {fg}; background: transparent;")
        self.dot.setVisible(bool(dot))
        if dot:
            self.dot.setStyleSheet(f"background: {dot}; border-radius: 4px;")
        self.icon.setVisible(bool(icon))
        if icon:
            self.icon.setPixmap(theme.icon_pixmap(icon, fg, 16))
        self.setAccessibleName(text)


class Cell(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("cell")
        self.setAttribute(Qt.WA_StyledBackground, True)
        lay = vbox(self, 7, (11, 9, 11, 9))
        top = hbox(spacing=6)
        self.state = label("", 12.5, 600)
        self.count = label("", 12, kind="mono")
        top.addWidget(self.state)
        top.addStretch(1)
        top.addWidget(self.count)
        lay.addLayout(top)
        self.bar = ThinBar(5)
        lay.addWidget(self.bar)

    def set(self, cell: dict):
        bg, fg, bar, track = T.CELL_STATES[cell["state"]]
        border = f"border: 1.5px solid {T.LINE};" if cell["state"] == "Incomplete" else "border: none;"
        self.setStyleSheet(f"QFrame#cell {{ background: {bg}; {border} border-radius: 10px; }}")
        self.state.setText(cell["state"])
        self.state.setStyleSheet(f"color: {fg}; background: transparent;")
        self.count.setText(f"{cell['count']}/{cell['total']}")
        self.count.setStyleSheet(f"color: {fg}; background: transparent;")
        self.bar.set_value(cell["fraction"], bar, track)
        self.setAccessibleName(f"{cell['state']}, {cell['count']} of {cell['total']}")


class RunPage(Page):
    key = "run"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.run = app_state.run
        # Confirmation hook (tests replace it); returns True to go ahead.
        self.confirm = lambda title, text: QMessageBox.question(self, title, text) == QMessageBox.Yes
        self.mode_pill, self.key_pill = Pill(), Pill()
        self.mode_pill.setObjectName("pill")
        self.key_pill.setObjectName("pill")
        self.header = PageHeader("STEP 3 OF 6", "Run the experiment", "", actions=(self.mode_pill, self.key_pill))
        self.lay.addWidget(self.header)
        self._build_tiles()
        mid = hbox(spacing=18)
        mid.addWidget(self._build_cells(), 7, Qt.AlignTop)
        mid.addWidget(self._build_settings(), 3, Qt.AlignTop)
        self.lay.addLayout(mid)
        self.lay.addWidget(self._build_activity())
        self.lay.addStretch(1)
        if self.run is not None:
            self.run.updated.connect(self.refresh_live)
            self.run.bridge.message.connect(self._log_line)
        app_state.settings_changed.connect(self.refresh_all)
        self.refresh_all()

    # ----- tiles -----
    def _build_tiles(self):
        row = hbox(spacing=14)
        self.t_model = StatTile("MODEL", dark=True)
        self.t_model.figure.setFont(theme.font("mono", 16, 500))
        self.t_model.unit.setVisible(False)
        self.t_model_line = label("", 12.5, colour=T.ON_INK_FAINT, wrap=True)
        self.t_model.extra.addWidget(self.t_model_line)
        self.t_prog = StatTile("PROGRESS")
        self.t_prog.setObjectName("card")
        self.t_prog.figure.setObjectName("run_progress_tile")
        self.prog_bar = ThinBar(8)
        self.prog_line = label("", 12, colour=T.MUTED, wrap=True, name="run_progress_line")
        self.t_prog.extra.addWidget(self.prog_bar)
        self.t_prog.extra.addWidget(self.prog_line)
        self.t_spend = StatTile("SPEND")
        self.t_spend.figure.setObjectName("run_spend_tile")
        self.spend_bar = ThinBar(8, T.ACCENT, T.PRIMARY_TINT, marker=0.9)
        self.spend_line = label("", 12, colour=T.MUTED, wrap=True, name="run_spend_line")
        self.t_spend.extra.addWidget(self.spend_bar)
        self.t_spend.extra.addWidget(self.spend_line)
        self.t_quality = StatTile("QUALITY")
        self.quality_line = label("", 12.5, colour=T.MUTED, wrap=True, name="run_quality_line")
        self.t_quality.extra.addWidget(self.quality_line)
        for t in (self.t_model, self.t_prog, self.t_spend, self.t_quality):
            row.addWidget(t, 1)
        self.lay.addLayout(row)

    # ----- cells -----
    def _build_cells(self):
        card = Card(padding=(20, 18, 20, 20), spacing=14)
        head = hbox(spacing=10)
        head.addWidget(serif("Where the run stands", 21), 1)
        # H4: every state a cell can show is named in the legend, with the colour of its bar
        legend = QWidget()
        legend.setObjectName("run_cells_legend")
        lg = hbox(legend, 10)
        for word in ("Done", "Running", "Incomplete", "Queued", "Failed"):
            bg, _fg, bar, _track = T.CELL_STATES[word]
            lg.addWidget(legend_item(word, bar))
        head.addWidget(legend)
        card.lay.addLayout(head)
        self.matrix_box = QWidget()
        self.matrix_box.setObjectName("run_cells")
        self.matrix = QGridLayout(self.matrix_box)
        self.matrix.setContentsMargins(0, 0, 0, 0)
        self.matrix.setHorizontalSpacing(8)
        self.matrix.setVerticalSpacing(8)
        card.lay.addWidget(self.matrix_box)
        card.lay.addWidget(label("All scenarios are in English. The six contexts are the country sets of CuLEmo.",
                                 12.5, colour=T.MUTED, wrap=True, name="run_contexts_note"))
        self.cells_note = label("", 12.5, colour=T.MUTED, wrap=True, name="run_counted_from")
        card.lay.addWidget(self.cells_note)
        self.cell_widgets = {}
        return card

    def _rebuild_matrix(self, conditions):
        clear_layout(self.matrix)
        self.cell_widgets = {}
        hdr = label("Context", 12, 600, T.MUTED)
        self.matrix.addWidget(hdr, 0, 0)
        for j, k in enumerate(conditions, start=1):
            code, name = STUDY1_CONDITIONS[k]
            self.matrix.addWidget(label(f'<span style="color:{T.INK}; font-size:13px">{code}</span> {name}', 12, 600,
                                        T.MUTED, wrap=True), 0, j)
        for i, c in enumerate(CONTEXTS, start=1):
            w = QWidget()
            r = hbox(w, 11)
            r.addWidget(FlagLabel(c["flag"], 32, 22))
            col = vbox(spacing=1)
            col.addWidget(label(c["country"], 14, 600, wrap=True))
            col.addWidget(label(c["key"], 12, colour=T.MUTED, kind="mono"))   # D7: the context key, not a language
            r.addLayout(col, 1)
            self.matrix.addWidget(w, i, 0)
            for j, k in enumerate(conditions, start=1):
                cell = Cell()
                cell.setObjectName("cell")
                self.cell_widgets[(c["key"], k)] = cell
                self.matrix.addWidget(cell, i, j)
        self.matrix.setColumnStretch(0, 13)
        for j in range(1, len(conditions) + 1):
            self.matrix.setColumnStretch(j, 10)
        self._matrix_conditions = list(conditions)

    # ----- settings -----
    def _build_settings(self):
        card = Card(padding=(20, 18, 20, 20), spacing=12)
        card.lay.addWidget(serif("Run settings", 21))

        def field(title, w, name):
            w.setObjectName(name)
            w.setAccessibleName(title)
            box = vbox(spacing=6)
            box.addWidget(label(title, T.SIZE_SMALL, 600, T.MUTED))
            box.addWidget(w)
            card.lay.addLayout(box)

        self.context = QComboBox()
        self.context.addItem("All six contexts", None)
        for c in CONTEXTS:
            self.context.addItem(c["country"], c["key"])
        field("Context", self.context, "run_context")
        self.condition = QComboBox()
        self.condition.addItem("All four conditions", None)
        for k in CONDITIONS:
            code, name = STUDY1_CONDITIONS[k]
            self.condition.addItem(f"{code} {name}", k)
        field("Condition", self.condition, "run_condition")
        # D9 and D3: a dropdown aligned with the fields above it; "All" or a number (editable).
        self.max_items = QComboBox()
        self.max_items.setEditable(True)
        for v in ("All", "5", "10", "20", "50", "100", "200"):
            self.max_items.addItem(v)
        self.max_items.lineEdit().setValidator(QRegularExpressionValidator(QRegularExpression("All|[0-9]{0,5}"),
                                                                            self.max_items))
        field("Scenarios per cell", self.max_items, "run_max_items")
        self.dry = QCheckBox("Dry run, no API calls")
        self.dry.setObjectName("run_dry_run")
        self.rerun = QCheckBox("Repeat invalid replies only")
        self.rerun.setObjectName("run_rerun_invalid")
        self.overwrite = QCheckBox("Overwrite existing results")
        self.overwrite.setObjectName("run_overwrite")
        for cb in (self.dry, self.rerun, self.overwrite):
            cb.toggled.connect(self.refresh_all)
            card.lay.addWidget(cb)
        self.lock_note = label("", 12.5, colour=T.ACCENT_TEXT_ON_WHITE, wrap=True, name="run_lock_note")
        card.lay.addWidget(self.lock_note)
        self.adv = button("Advanced", "quiet", icon="chevron-down", name="run_advanced",
                          tip="Show the classification instruction")
        self.adv.setCheckable(True)
        card.lay.addWidget(self.adv)
        self.instruction = QPlainTextEdit(CLASSIFICATION_INSTRUCTION)
        self.instruction.setObjectName("run_instruction")
        self.instruction.setAccessibleName("Classification instruction")
        self.instruction.setProperty("mono", True)
        self.instruction.setReadOnly(True)
        self.instruction.setMaximumHeight(130)
        self.instruction_note = label("The instruction placed before every scenario (run_experiment.py). As in "
                                      "1.0.0, it is shown here and cannot change what is sent.", 12, colour=T.MUTED,
                                      wrap=True)
        self.instruction.setVisible(False)
        self.instruction_note.setVisible(False)
        self.adv.toggled.connect(lambda on: (self.instruction.setVisible(on), self.instruction_note.setVisible(on)))
        card.lay.addWidget(self.instruction)
        card.lay.addWidget(self.instruction_note)
        self.context.currentIndexChanged.connect(self.refresh_all)
        self.condition.currentIndexChanged.connect(self.refresh_all)
        self.max_items.currentTextChanged.connect(lambda _t: self.refresh_all())
        btns = hbox(spacing=10)
        # The one main action: Run, then Pause run while running, then Resume (Main mock-up).
        self.start_btn = button("Run", "accent", icon="play", name="run_start")
        self.start_btn.clicked.connect(self.main_action)
        self.pause_btn = self.start_btn
        self.stop_btn = button("Stop", "outline", icon="stop", name="run_stop")
        self.stop_btn.clicked.connect(self.stop)
        btns.addWidget(self.start_btn, 2)
        btns.addWidget(self.stop_btn, 1)
        card.lay.addLayout(btns)
        self.why = label("", 12.5, colour=T.ACCENT_TEXT_ON_WHITE, wrap=True, name="run_blocked_reason")
        card.lay.addWidget(self.why)
        card.lay.addWidget(label("A paused run continues from the last saved scenario. Nothing is repeated and "
                                 "nothing is lost.", 12.5, colour=T.MUTED, wrap=True))
        return card

    # ----- activity -----
    def _build_activity(self):
        card = Card(padding=(20, 16, 20, 18), spacing=10)
        head = hbox(spacing=10)
        head.addWidget(serif("What is happening now", 21), 1)
        self.log_btn = button("Show technical log", "quiet", name="run_show_log")
        self.log_btn.setCheckable(True)
        self.log_btn.toggled.connect(self._toggle_log)
        head.addWidget(self.log_btn)
        self.save_log = button("Save the log", "quiet", icon="download", name="run_save_log")
        self.save_log.clicked.connect(self.save_log_file)
        self.save_log.setVisible(False)
        head.addWidget(self.save_log)
        self.cost_btn = button("Cost summary", "quiet", icon="table", name="run_cost_summary",
                               tip="Download the cost summary of the run as Excel or CSV")
        menu = QMenu(self.cost_btn)
        menu.addAction("Excel", lambda: self.save_cost_summary("xlsx"))
        menu.addAction("CSV", lambda: self.save_cost_summary("csv"))
        self.cost_btn.setMenu(menu)
        head.addWidget(self.cost_btn)
        card.lay.addLayout(head)
        self.activity_box = QWidget()
        self.activity_box.setObjectName("run_activity")
        self.activity = vbox(self.activity_box, 6)
        card.lay.addWidget(self.activity_box)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setProperty("mono", True)
        self.log_view.setObjectName("run_technical_log")
        self.log_view.setAccessibleName("Technical log")
        self.log_view.setMinimumHeight(260)
        self.log_view.setVisible(False)
        card.lay.addWidget(self.log_view)
        self._shown_events = None
        return card

    def _toggle_log(self, on):
        self.log_view.setVisible(on)
        self.save_log.setVisible(on)
        self.log_btn.setText("Hide technical log" if on else "Show technical log")
        if on and self.run is not None:
            self.log_view.setPlainText("\n".join(self.run.log_lines))

    def _log_line(self, text):
        if self.log_view.isVisible():
            self.log_view.appendPlainText(text)

    def cost_table(self):
        """E2: the cost summary of the run (1.0.0 printed it to the log) as a table."""
        from ui.data.tables import Table
        st = self.run.status() if self.run is not None else {}
        tok = getattr(self.run, "tokens", None) or {}
        practice = bool(st.get("dry_run"))
        rows = [["Provider", st.get("provider") or ""], ["Model", st.get("model") or ""],
                ["Run state", st.get("state") or "idle"],
                ["Practice run", R.PRACTICE_LABEL if practice else "no"],
                ["Calls answered in this run", st.get("done", 0)], ["Calls planned", st.get("planned", 0)],
                ["Input tokens", tok.get("in", 0)], ["Output tokens", tok.get("out", 0)],
                ["Cache write tokens", tok.get("cw", 0)], ["Cache read tokens", tok.get("cr", 0)],
                ["Cost (USD)", None if practice or not st.get("priced") else round(st.get("spent", 0.0), 6)],
                ["Ceiling (USD)", st.get("ceiling")], ["Invalid replies", st.get("invalid", 0)],
                ["Retries", st.get("retries", 0)], ["Failed calls", st.get("failed_calls", 0)],
                ["Elapsed", st.get("elapsed", "")]]
        return Table("cost_summary", "Cost summary of the run", ["Quantity", "Value"], rows)

    def save_cost_summary(self, fmt: str, path=None):
        from ui.data import tables as TB
        from ui.widgets.cards import Downloads, guarded_path
        t = self.cost_table()
        path = path or Downloads.ask_save(self, "Save the cost summary", f"cost_summary.{fmt}",
                                          "Excel (*.xlsx)" if fmt == "xlsx" else "CSV (*.csv)")
        if not path:
            return None
        guarded_path(path)
        if fmt == "csv":
            return TB.write_csv(t, path)
        return TB.write_xlsx([t], path, about={"Source": "Emometria Run screen", "Model": self.run.status().get("model")})

    def save_log_file(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save the technical log", "run_log.txt", "Text (*.txt)")
        if path:
            Path(path).write_text("\n".join(self.run.log_lines) + "\n", encoding="utf-8")

    def _render_activity(self):
        events = self.run.events[:8] if self.run else []
        sig = tuple((e["time"], e["word"], e["text"]) for e in events)
        if sig == self._shown_events:
            return
        self._shown_events = sig
        clear_layout(self.activity)
        if not events:
            self.activity.addWidget(label("Nothing is running. Choose the settings and press Run; every step will "
                                          "be listed here in plain words.", 14, colour=T.MUTED, wrap=True))
            return
        for i, e in enumerate(events):
            row_bg, chip_bg, chip_fg = T.ACTIVITY_CHIPS.get(e["word"], (T.GROUND, T.NEUTRAL_CHIP, T.TEXT))
            if i > 0:                                  # H4: only the newest line is highlighted
                row_bg, chip_bg, chip_fg = T.GROUND, T.NEUTRAL_CHIP, T.TEXT
            f = QFrame()
            f.setObjectName("act")
            f.setProperty("newest", i == 0)
            f.setAttribute(Qt.WA_StyledBackground, True)
            f.setStyleSheet(f"QFrame#act {{ background: {row_bg}; border-radius: 9px; }}")
            r = hbox(f, 12, (12, 9, 12, 9))
            r.addWidget(label(e["time"], 12.5, colour=T.MUTED, kind="mono"), 0, Qt.AlignTop)
            r.addWidget(Chip(e["word"], chip_bg, chip_fg, 12), 0, Qt.AlignTop)
            r.addWidget(label(e["text"], 14, wrap=True, selectable=True), 1)
            self.activity.addWidget(f)

    # ----- state -----
    def mode(self) -> str:
        return str(S.get(S.START_MODE) or "archive")

    def max_value(self):
        text = self.max_items.currentText().strip()
        return int(text) if text.isdigit() and int(text) > 0 else None

    def selection(self):
        cultures = [self.context.currentData()] if self.context.currentData() else [c["key"] for c in CONTEXTS]
        conditions = [self.condition.currentData()] if self.condition.currentData() else list(CONDITIONS)
        return cultures, conditions

    def blocked_reason(self) -> str:
        """Why Run cannot start now, in plain words (empty when it can)."""
        m = S.current_model()
        if self.run is not None and self.run.state in ("running", "paused"):
            return ""
        if not self.dry.isChecked():
            if self.mode() != "live":
                return "This start mode allows dry runs only. Choose \"Run a new experiment\" in Setup for paid calls."
            if m["provider"] == "openrouter" and m["model"] in ("", "No model selected"):
                return "Choose an OpenRouter model in Setup first."
            if not S.api_key(m["provider"]):
                name = "OpenRouter" if m["provider"] == "openrouter" else "Anthropic"
                return f"Enter your {name} API key in Setup first."
            if price_for(m["provider"], m["model"], S.get_json(S.OPENROUTER_PRICING)) is None:
                return "Cost not available for this model, so no spending ceiling can be enforced. Choose a model " \
                       "with a known price in Setup, or tick Dry run."
            if S.ceiling() is None:
                return "Live mode needs a spending ceiling. Set it in Setup, then come back."
        from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
        try:
            refuse_protected_output(S.output_dir())
        except ArchiveWriteRefused as e:
            return scrub(str(e))
        return ""

    def refresh_all(self, *_):
        mode = self.mode()
        if mode in ("archive", "practice"):
            self.dry.blockSignals(True)
            self.dry.setChecked(True)
            self.dry.blockSignals(False)
            self.dry.setEnabled(False)
            self.lock_note.setText("Locked to dry run by the start mode chosen in Setup.")
        else:
            if getattr(self, "_last_mode", "live") != "live":
                self.dry.blockSignals(True)
                self.dry.setChecked(False)   # the free modes had locked it on; live mode starts unticked
                self.dry.blockSignals(False)
            self.dry.setEnabled(True)
            self.lock_note.setText("")
        self._last_mode = mode
        self.lock_note.setVisible(bool(self.lock_note.text()))
        if mode == "live":
            self.mode_pill.set("Live mode: paid calls" if not self.dry.isChecked() else "Live mode, dry run: no cost",
                               T.ACCENT_SOFT, T.ACCENT_TEXT, dot=T.ACCENT)
        elif mode == "practice":
            self.mode_pill.set("Practice: dry run, no cost", T.PRIMARY_TINT, T.PRIMARY, dot=T.PRIMARY)
        else:
            self.mode_pill.set("Offline: no calls", T.PRIMARY_TINT, T.PRIMARY, dot=T.PRIMARY)
        m = S.current_model()
        key_ok = bool(S.api_key(m["provider"]))
        if self.dry.isChecked():
            self.key_pill.set("No key needed for a dry run", T.CARD, T.TEXT, icon="key", outline=T.SOFT_LINE)
        else:
            self.key_pill.set("API key ready" if key_ok else "API key missing", T.CARD, T.TEXT if key_ok else T.ACCENT_TEXT,
                              icon="check" if key_ok else "alert", outline=T.SOFT_LINE)
        counts = sorted(set(R.data_counts(S.get(S.DATA_DIR)).values()))
        n = f"{counts[0]:,}" if len(counts) == 1 else "the"
        self.header.subtitle.setText(f"{len(CONTEXTS)} cultural contexts, {len(CONDITIONS)} conditions, {n} "
                                     "scenarios in every cell")
        self.header.subtitle.setVisible(True)
        _, conditions = self.selection()
        if getattr(self, "_matrix_conditions", None) != conditions:
            self._rebuild_matrix(conditions)
        self.refresh_live()

    def refresh_live(self):
        m = S.current_model()
        run = self.run
        st = run.status() if run is not None else {"state": "idle"}
        active = st["state"] in ("running", "paused")
        model = st.get("model") if active else m["model"]
        provider = st.get("provider") if active else m["provider"]
        self.t_model.figure.setText(model if (model and (active or S.model_chosen())) else "No model selected yet")
        self.t_model_line.setText(f"{'Anthropic' if provider == 'anthropic' else 'OpenRouter'}, temperature "
                                  f"{cfg.TEMPERATURE}, {cfg.MAX_TOKENS} output tokens")
        cultures, conditions = self.selection()
        p = R.plan(S.output_dir(), m["model"], S.get(S.DATA_DIR), cultures, conditions,
                   self.max_value(), self.overwrite.isChecked(), self.rerun.isChecked())
        if run is not None and st["state"] != "idle":
            planned, done = st["planned"], st["done_total"]
        else:
            planned, done = p["planned"], p["already"]
        self.t_prog.figure.setText(f"{done:,}")
        self.t_prog.unit.setText(f"of {planned:,} calls")
        frac = done / planned if planned else 0
        self.prog_bar.set_value(frac)
        pct = int(100 * frac)
        if st["state"] == "running":
            self.prog_line.setText(f"{pct}% done. Cell {st['cell_index']} of {st['cells']}. {st['time_left']}. "
                                   f"Elapsed {st['elapsed']}.")
        elif st["state"] == "paused":
            self.prog_line.setText(f"{pct}% done. Paused at cell {st['cell_index']} of {st['cells']}. "
                                   f"Elapsed {st['elapsed']}.")
        elif st["state"] in ("finished", "stopped", "error"):
            self.prog_line.setText(f"{pct}% done. {st['end_text']}")
        else:
            self.prog_line.setText(f"{pct}% of the selected cells already saved. {p['remaining']:,} scenarios to go.")
        # Spend
        prices = price_for(provider, model, S.get_json(S.OPENROUTER_PRICING)) if model else None
        ceiling = st.get("ceiling") if active else S.ceiling()
        spent = st.get("spent", 0.0) if st["state"] != "idle" else 0.0
        dry = st.get("dry_run") if st["state"] != "idle" else self.dry.isChecked()
        self.t_spend.figure.setText(money(spent))
        if dry:
            self.t_spend.unit.setText("practice run")
            self.spend_bar.setVisible(False)
            self.spend_line.setText(R.PRACTICE_LABEL + ".")
        elif prices is None:
            self.t_spend.unit.setText("")
            self.t_spend.figure.setText("n/a")
            self.spend_bar.setVisible(False)
            self.spend_line.setText("Cost not available for this model")
        elif ceiling is None:
            self.t_spend.unit.setText("no ceiling set")
            self.spend_bar.setVisible(False)
            self.spend_line.setText("Set a spending ceiling in Setup before a paid run.")
        else:
            self.t_spend.unit.setText(f"of {money(ceiling)} ceiling")
            self.spend_bar.setVisible(True)
            self.spend_bar.set_value(spent / ceiling if ceiling else 0)
            self.spend_line.setText(f"Pauses by itself at {money(ceiling * 0.9)}")
        # Quality (E3: a practice run has placeholder answers, never "invalid replies" of a model)
        r_, f_ = st.get("retries", 0), st.get("failed_calls", 0)
        if dry:
            self.t_quality.figure.setText("n/a")
            self.t_quality.unit.setText("practice run")
            self.quality_line.setText(R.PRACTICE_LABEL + ".")
        else:
            self.t_quality.figure.setText(f"{st.get('invalid', 0):,}")
            self.t_quality.unit.setText("invalid replies")
            self.quality_line.setText(f"{r_} {'retry' if r_ == 1 else 'retries'}, {f_} failed "
                                      f"{'call' if f_ == 1 else 'calls'}")
        # Cells
        running = st.get("current") if st["state"] == "running" else None
        rows = R.cell_matrix(S.output_dir(), model or m["model"], S.get(S.DATA_DIR), conditions=self._matrix_conditions,
                             running=running, failed=st.get("failed_cells", set()))
        for row in rows:
            for cell in row["cells"]:
                w = self.cell_widgets.get((row["key"], cell["condition"]))
                if w is not None:
                    w.set(cell)
        folder = R.model_folder(S.output_dir(), model or m["model"])
        if not S.model_chosen() and not active:
            self.cells_note.setText("No model selected yet.")
        else:
            practice = R.is_practice_folder(folder)
            self.cells_note.setText(f"Counted from the result files in {show_path(folder)}."
                                    + (f" {R.PRACTICE_LABEL}." if practice else ""))
        # Buttons
        why = self.blocked_reason()
        self.why.setText(why)
        self.why.setVisible(bool(why))
        if st["state"] == "running":
            self.start_btn.setText("Pause run")
            self.start_btn.setIcon(theme.icon("pause", T.INK, 17))
            self.start_btn.setEnabled(True)
        elif st["state"] == "paused":
            self.start_btn.setText("Resume")
            self.start_btn.setIcon(theme.icon("play", T.INK, 17))
            self.start_btn.setEnabled(True)
        else:
            self.start_btn.setText("Run")
            self.start_btn.setIcon(theme.icon("play", T.INK, 17))
            self.start_btn.setEnabled(not why)
        self.start_btn.setAccessibleName(self.start_btn.text())
        self.stop_btn.setEnabled(active)
        for w in (self.context, self.condition, self.max_items, self.rerun, self.overwrite):
            w.setEnabled(not active)
        if active:
            self.dry.setEnabled(False)
        self._render_activity()


    # ----- actions -----
    def build_config(self) -> dict:
        m = S.current_model()
        cultures, conditions = self.selection()
        return {
            "provider": m["provider"], "api_key": S.api_key(m["provider"]), "model": m["model"],
            "data_dir": str(S.get(S.DATA_DIR)), "prompts_dir": str(S.get(S.PROMPTS_DIR)),
            "output_dir": S.output_dir(), "culture": self.context.currentData(),
            "condition": self.condition.currentData(), "max_items": self.max_value(),
            "dry_run": self.dry.isChecked(), "overwrite": self.overwrite.isChecked(),
            "rerun_invalid": self.rerun.isChecked(), "classification_instruction": self.instruction.toPlainText(),
            "parallel_requests": int(S.get(S.PARALLEL) or 1), "ceiling": S.ceiling(),
            "prices": price_for(m["provider"], m["model"], S.get_json(S.OPENROUTER_PRICING)),
        }

    def start(self, extra: dict = None):
        why = self.blocked_reason()
        if why:
            self.why.setText(why)
            self.why.setVisible(True)
            return False
        cfg_ = self.build_config()
        cfg_.update(extra or {})
        cultures, conditions = self.selection()
        p = R.plan(cfg_["output_dir"], cfg_["model"], cfg_["data_dir"], cultures, conditions, cfg_["max_items"],
                   cfg_["overwrite"], cfg_["rerun_invalid"])
        if cfg_["overwrite"] and p["files"]:
            names = "\n".join(str(f) for f in p["files"])
            if not self.confirm("Overwrite existing results",
                                f"These {len(p['files'])} result files will be replaced by new answers:\n{names}\n\n"
                                "Their current answers are lost. Go ahead?"):
                return False
        if not cfg_["dry_run"]:
            ceiling = cfg_["ceiling"]
            if not self.confirm("Start a paid run",
                                f"This sends up to {p['remaining']:,} calls to {cfg_['model']}. The run pauses by itself "
                                f"when spending reaches {money(ceiling * 0.9)} (90 percent of the {money(ceiling)} "
                                "ceiling). Go ahead?"):
                return False
        save = getattr(self.state, "save_prompts", None)
        if save and self.state.prompts_unsaved:
            save()   # 1.0.0 saved unsaved prompt edits before every run
        self.run.start(cfg_)
        self.refresh_all()
        return True

    def main_action(self):
        if self.run is not None and self.run.state in ("running", "paused"):
            self.toggle_pause()
        else:
            self.start()

    def toggle_pause(self):
        if self.run.state == "paused":
            m = S.current_model()
            self.run.resume(ceiling=S.ceiling(), prices=price_for(m["provider"], m["model"],
                                                                  S.get_json(S.OPENROUTER_PRICING)))
        else:
            self.run.pause("user")
        self.refresh_live()

    def stop(self):
        self.run.stop()
        self.refresh_live()

    def on_show(self):
        self.refresh_all()
