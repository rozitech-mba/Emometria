"""Setup screen, step 1 (specification Section 6.1; Setup mock-up)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QFrame, QGridLayout, QLineEdit, QSpinBox, QWidget,
)

import config as cfg
from study2_config import MODELS
from ui import settings as S, theme, tokens as T
from ui.data.contexts import CONTEXTS
from ui.data.money import price_for
from ui.keycheck import WORDS, check_anthropic, check_openrouter
from ui.data.paths import expand as expand_path, show as show_path
from ui.pages.base import Page
from ui.tasks import run_task
from ui.widgets.base import (
    PathEdit,
    Band, Card, Chip, FlagLabel, Note, RoundedPixmap, Swatch, TaskProgress, button, caps, clear_layout, hbox, label,
    serif, vbox,
)

MODES = (
    ("archive", "FREE, OFFLINE", "Explore the published results", False),
    ("practice", "FREE, PRACTICE", "Try a run without spending", False),
    ("live", "PAID, LIVE", "Run a new experiment", True),
)


RELEASE_URL = "https://github.com/rozitech-mba/Emometria/releases/tag/v1.1.0"
ARCHIVE_MISSING = (
    "The Study 1 archive is not on this computer. To explore the published results, download results.zip from the "
    f'release page of version 1.1.0 (<a href="{RELEASE_URL}" style="color:{T.PRIMARY};">{RELEASE_URL}</a>) and unzip '
    "it into the folder results/ of Emometria, or choose its folder under Show advanced settings."
)


def mode_text(mode: str, predictions) -> str:
    if mode == "archive":
        n = f"the {predictions:,} archived predictions" if predictions else "the archived predictions"
        return f"Open {n}. Rebuild every table and figure. No key needed."
    if mode == "practice":
        return "A practice run that sends nothing (dry run). See every screen work before you pay for anything."
    return "Send real scenarios to a model. You set a spending ceiling first, and the run stops at it."


class ModeCard(QFrame):
    """One of the three start cards; exactly one is selected (shown by outline, tint and the filled dot)."""

    clicked = Signal()

    def __init__(self, mode, tag, title, paid, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.checked = False
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)   # D13: keyboard focus only
        self.setObjectName(f"setup_mode_{mode}")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setAccessibleName(f"{title}, {tag.lower()}")
        self.setAccessibleDescription("Start mode")
        lay = vbox(self, 8, (18, 16, 18, 18))
        top = hbox(spacing=8)
        self.tag = Chip(tag, T.ACCENT_SOFT if paid else T.PRIMARY_TINT, T.ACCENT_TEXT if paid else T.PRIMARY)
        top.addWidget(self.tag)
        top.addStretch(1)
        self.dot = Swatch(T.WHITE, T.OFF_LINE, 20, 10)
        top.addWidget(self.dot)
        lay.addLayout(top)
        lay.addWidget(serif(title, 21))
        self.text = label("", 13.5, colour=T.MUTED, wrap=True)
        lay.addWidget(self.text)
        lay.addStretch(1)
        self.setChecked(False)

    def isChecked(self):
        return self.checked

    def setChecked(self, on: bool):
        self.checked = bool(on)
        self._restyle()

    def _restyle(self):
        on = self.checked
        line = T.ACCENT if self.hasFocus() else (T.PRIMARY if on else T.SOFT_LINE)
        self.setStyleSheet(f"QFrame#{self.objectName()} {{ border-radius: 14px; border: 2px solid {line}; "
                           f"background: {T.SELECTED_BG if on else T.CARD}; }}")
        self.dot.set_colours(T.PRIMARY if on else T.WHITE, T.PRIMARY if on else T.OFF_LINE)
        self.setAccessibleDescription("Start mode, selected" if on else "Start mode")

    def focusInEvent(self, e):
        super().focusInEvent(e)
        self._restyle()

    def focusOutEvent(self, e):
        super().focusOutEvent(e)
        self._restyle()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter):
            self.clicked.emit()
        else:
            super().keyPressEvent(e)


def field(title: str, widget, name: str = "") -> QWidget:
    w = QWidget()
    lay = vbox(w, 6)
    lab = label(title, T.SIZE_SMALL, 600, T.MUTED)
    if isinstance(widget, QWidget):
        lab.setBuddy(widget)
    lay.addWidget(lab)
    if isinstance(widget, QWidget):
        lay.addWidget(widget)
    else:
        lay.addLayout(widget)
    if name:
        widget.setObjectName(name)
    if isinstance(widget, QWidget) and not widget.accessibleName():
        widget.setAccessibleName(title)
    return w


class SetupPage(Page):
    key = "setup"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self._loading = True
        self._build_band()
        self._build_modes()
        row = hbox(spacing=18)
        row.addWidget(self._build_keys(), 1, Qt.AlignTop)
        row.addWidget(self._build_model(), 1, Qt.AlignTop)
        self.lay.addLayout(row)
        self._build_advanced()
        nxt = hbox()
        nxt.addStretch(1)
        go = button("Next: look at the prompts", "accent", icon="arrow-right", name="setup_next")
        go.setLayoutDirection(Qt.RightToLeft)
        go.clicked.connect(lambda: self.state.navigate.emit("prompts"))
        nxt.addWidget(go)
        self.lay.addLayout(nxt)
        self.lay.addStretch(1)
        self.load()
        self._loading = False

    # ----- welcome band -----
    def _build_band(self):
        band = Band(padding=(30, 28, 30, 28), spacing=26)
        band.setObjectName("bandSmall")
        band.setStyleSheet(f"QFrame#bandSmall {{ background: {T.INK}; border-radius: 18px; }}")
        row = hbox(spacing=26)
        band.lay.addLayout(row)
        row.addWidget(RoundedPixmap(104, 24, 88), 0, Qt.AlignVCenter)
        col = vbox(spacing=10)
        col.addWidget(label("STEP 1 OF 6", T.SIZE_CAPS, 600, T.ACCENT_ON_DARK, letter_spacing=1.2))
        col.addWidget(serif("Does cultural context change the emotion a model reads?", 36, T.WHITE, wrap=True))
        self.band_text = label("", 15, colour=T.ON_INK_TEXT, wrap=True)
        col.addWidget(self.band_text)
        row.addLayout(col, 1)
        flags = vbox(spacing=8)
        flags.addWidget(label("SIX CULTURAL CONTEXTS", T.SIZE_CAPS, 600, T.ON_INK_LABEL, letter_spacing=0.8))
        grid = QGridLayout()
        grid.setSpacing(8)
        for i, c in enumerate(CONTEXTS):
            f = FlagLabel(c["flag"], 44, 30, border=T.WHITE)
            f.setToolTip(c["country"])
            f.setAccessibleName(c["country"])
            grid.addWidget(f, i // 3, i % 3)
        flags.addLayout(grid)
        row.addLayout(flags)
        self.lay.addWidget(band)

    # ----- start modes -----
    def _build_modes(self):
        sec = vbox(spacing=10)
        sec.addWidget(serif("How do you want to start?", 21))
        row = hbox(spacing=14)
        self.mode_cards = {}
        for mode, tag, title, paid in MODES:
            card = ModeCard(mode, tag, title, paid)
            card.clicked.connect(lambda m=mode: self.set_mode(m))
            self.mode_cards[mode] = card
            row.addWidget(card, 1)
        sec.addLayout(row)
        # Release item C3: where the Study 1 archive is absent, say how to get it (shown by load()).
        note = Note(ARCHIVE_MISSING)                 # the Note keeps its own object name, which carries its style
        note.text.setTextFormat(Qt.RichText)
        note.text.setOpenExternalLinks(True)
        note.text.setTextInteractionFlags(Qt.TextBrowserInteraction)
        note.text.setObjectName("setup_archive_missing_text")
        self.archive_missing = QWidget()
        self.archive_missing.setObjectName("setup_archive_missing")
        vbox(self.archive_missing).addWidget(note)
        self.archive_missing.setVisible(False)
        sec.addWidget(self.archive_missing)
        self.lay.addLayout(sec)

    # ----- API keys -----
    def _build_keys(self):
        card = Card(padding=(20, 18, 20, 20), spacing=14)
        head = vbox(spacing=4)
        head.addWidget(serif("API keys", 21))
        head.addWidget(label("Needed only for a new paid run. Keys stay on this computer.", 13, colour=T.MUTED, wrap=True))
        card.lay.addLayout(head)
        self.key_edits, self.key_status, self.key_tests = {}, {}, {}
        self._key_jobs = {}
        for provider, title, name in (("anthropic", "Anthropic", "setup_key_anthropic"),
                                      ("openrouter", "OpenRouter", "setup_key_openrouter")):
            edit = QLineEdit()
            edit.setEchoMode(QLineEdit.Password)
            edit.setProperty("mono", True)
            edit.setPlaceholderText("Not set")
            edit.setAccessibleName(f"{title} API key, hidden")
            edit.textEdited.connect(lambda _t, p=provider: self._key_edited(p))
            status = QWidget()
            sl = hbox(status, 6)
            status.icon = label("")
            status.text = label("", 13, 600, T.PRIMARY)
            sl.addWidget(status.icon)
            sl.addWidget(status.text)
            sl.addStretch(1)
            test = button("Test", "outline", name=f"setup_test_{provider}",
                          tip=f"Saves the {title} key and checks it with a free call; nothing is billed")
            test.setAccessibleName(f"Test the {title} key, free")
            test.clicked.connect(lambda _=False, p=provider: self.test_key(p))
            row = hbox(spacing=8)
            row.addWidget(edit, 1)
            row.addWidget(test)
            col = vbox(spacing=6)
            col.addLayout(row)
            col.addWidget(status)
            card.lay.addWidget(field(title, col))
            edit.setObjectName(name)
            self.key_edits[provider] = edit
            self.key_status[provider] = status
            self.key_tests[provider] = test
        card.lay.addWidget(label("Each key is saved as you type it and tested on its own with a free call "
                                 "(Anthropic: model list; OpenRouter: key information).", 12.5, colour=T.MUTED,
                                 wrap=True))
        return card

    # ----- model and limits -----
    def _build_model(self):
        card = Card(padding=(20, 18, 20, 20), spacing=14)
        head = vbox(spacing=4)
        head.addWidget(serif("Model and limits", 21))
        head.addWidget(label("The settings are saved with every result, so a run can be repeated.", 13,
                             colour=T.MUTED, wrap=True))
        card.lay.addLayout(head)
        prov_row = hbox(spacing=12)
        self.provider_combo = QComboBox()
        self.provider_combo.addItem("Anthropic", "anthropic")
        self.provider_combo.addItem("OpenRouter", "openrouter")
        self.provider_combo.currentIndexChanged.connect(self._provider_changed)
        prov_row.addWidget(field("Provider", self.provider_combo, "setup_provider"), 2)
        self.model_combo = QComboBox()
        self.model_combo.setProperty("mono", True)
        self.model_combo.currentIndexChanged.connect(self._model_changed)
        prov_row.addWidget(field("Model", self.model_combo, "setup_model"), 5)
        card.lay.addLayout(prov_row)
        self.choose_or = button("Choose an OpenRouter model", "quiet", name="setup_choose_openrouter_model",
                                tip="Opens the OpenRouter model list (a free call)")
        self.choose_or.clicked.connect(self.choose_openrouter_model)
        card.lay.addWidget(self.choose_or, 0, Qt.AlignLeft)
        self.price_line = label("", 12.5, colour=T.MUTED, wrap=True, name="setup_price_line")
        card.lay.addWidget(self.price_line)
        row = hbox(spacing=12)
        self.ceiling = QLineEdit()
        self.ceiling.setPlaceholderText("For example 42.00")
        self.ceiling.editingFinished.connect(self._ceiling_changed)
        row.addWidget(field("Spending ceiling, USD", self.ceiling, "setup_ceiling"), 1)
        self.output_dir = PathEdit()
        self.output_dir.setProperty("mono", True)
        self.output_dir.editingFinished.connect(self._output_changed)
        out_row = hbox(spacing=6)
        out_row.addWidget(self.output_dir, 1)
        b = button("", "icon", icon="folder", name="setup_output_browse", tip="Choose the folder for new runs")
        b.setFixedSize(44, 44)
        b.clicked.connect(lambda: self._browse(self.output_dir))
        out_row.addWidget(b)
        w = field("Save new runs to", out_row)
        self.output_dir.setObjectName("setup_output_dir")
        self.output_dir.setAccessibleName("Save new runs to")
        row.addWidget(w, 1)
        card.lay.addLayout(row)
        self.output_note = label("", 12.5, colour=T.MUTED, wrap=True, name="setup_output_note")
        self.output_note.setVisible(False)
        card.lay.addWidget(self.output_note)
        self.ceiling_note = Note("The run pauses by itself at 90 percent of the ceiling and waits for you.")
        card.lay.addWidget(self.ceiling_note)
        return card

    # ----- advanced (all other 1.0.0 settings) -----
    def _build_advanced(self):
        self.adv_toggle = button("Show advanced settings", "quiet", icon="chevron-down", name="setup_advanced_toggle")
        self.adv_toggle.setCheckable(True)
        self.adv_toggle.toggled.connect(self._toggle_advanced)
        self.lay.addWidget(self.adv_toggle, 0, Qt.AlignLeft)
        self.adv = Card(padding=(20, 18, 20, 20), spacing=14)
        self.adv.setObjectName("card")
        head = vbox(spacing=4)
        head.addWidget(serif("Advanced", 19))
        head.addWidget(label("The other settings of 1.0.0. The Study 1 archive folder is read only.", 13,
                             colour=T.MUTED, wrap=True))
        self.adv.lay.addLayout(head)
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)
        self.parallel = QSpinBox()
        self.parallel.setRange(1, 10)
        self.parallel.valueChanged.connect(lambda v: (not self._loading) and S.set(S.PARALLEL, v))
        grid.addWidget(field("Parallel requests", self.parallel, "setup_parallel"), 0, 0)
        self.dir_edits = {}
        for i, (key, title, name) in enumerate(((S.DATA_DIR, "Data folder (scenario files)", "setup_data_dir"),
                                                (S.PROMPTS_DIR, "Prompts folder", "setup_prompts_dir"),
                                                (S.VIZ_DIR, "Folder for the historical 1.0 figure files", "setup_viz_dir"),
                                                (S.RESULTS_DIR, "Study 1 archive folder (read only)",
                                                 "setup_archive_dir")), start=1):
            e = PathEdit()
            e.setProperty("mono", True)
            e.editingFinished.connect(lambda k=key, ed=e: self._dir_changed(k, ed))
            r = hbox(spacing=6)
            r.addWidget(e, 1)
            b = button("", "icon", icon="folder", name=f"{name}_browse", tip=f"Choose the {title.lower()}")
            b.setFixedSize(44, 44)
            b.clicked.connect(lambda _=False, ed=e: self._browse(ed))
            r.addWidget(b)
            w = field(title, r)
            e.setObjectName(name)
            e.setAccessibleName(title)
            self.dir_edits[key] = e
            grid.addWidget(w, i // 2, i % 2)
        self.adv.lay.addLayout(grid)
        self.adv.setVisible(False)
        self.lay.addWidget(self.adv)

    def _toggle_advanced(self, on):
        self.adv.setVisible(on)
        self.adv_toggle.setText("Hide advanced settings" if on else "Show advanced settings")

    # ----- loading and saving -----
    def load(self):
        from ui.data.runs import data_counts
        from ui.data.study1 import archive_size, model_folders
        counts = sorted(set(data_counts(S.get(S.DATA_DIR)).values()))
        per = f", {counts[0]:,} per cultural context," if len(counts) == 1 else ""
        self.band_text.setText(f"Emometria gives the same scenarios{per} to a language model under different "
                               "cultural prompts, and measures what changes.")
        archive = S.get(S.RESULTS_DIR)
        preds = archive_size(archive)["predictions"] if model_folders(archive) else None
        for mode, card in self.mode_cards.items():
            card.text.setText(mode_text(mode, preds))
        self.archive_missing.setVisible(preds is None)
        mode = str(S.get(S.START_MODE) or "archive")
        for m, card in self.mode_cards.items():
            card.setChecked(m == mode)
        for provider, edit in self.key_edits.items():
            key = S.OPENROUTER_KEY if provider == "openrouter" else S.API_KEY
            edit.setText(str(S.get(key, "") or ""))
        self._refresh_key_status()
        self._fill_models()
        self.ceiling.setText(str(S.get(S.CEILING) or ""))
        self._check_stored_output()
        self.parallel.setValue(int(S.get(S.PARALLEL) or 1))
        for key, e in self.dir_edits.items():
            e.setText(show_path(S.get(key)))
        self._refresh_price()

    def _check_stored_output(self):
        """Section 10 item 1: a stored output folder that the guard refuses falls back to runs/."""
        from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
        stored = str(S.get(S.OUTPUT_DIR))
        try:
            refuse_protected_output(stored)
            self.output_dir.setText(show_path(stored))
            self.output_note.setVisible(False)
        except ArchiveWriteRefused:
            # A3: one short muted line; the stored value is not rewritten.
            self.output_dir.setText(show_path(S.output_dir()))
            self.output_note.setText(f"The saved folder is inside the Study 1 archive and is not used. New runs go to "
                                     f"{show_path(S.output_dir())}.")
            self.output_note.setVisible(True)

    def set_mode(self, mode: str):
        for m, card in self.mode_cards.items():
            card.setChecked(m == mode)
        S.set(S.START_MODE, mode)
        self.state.settings_changed.emit()

    def _key_edited(self, provider: str):
        key = S.OPENROUTER_KEY if provider == "openrouter" else S.API_KEY
        S.set(key, S.clean_key(self.key_edits[provider].text()))
        status = S.get_json(S.KEY_STATUS, {}) or {}
        status.pop(provider, None)
        S.set_json(S.KEY_STATUS, status)
        self._refresh_key_status()
        self.state.settings_changed.emit()

    def _refresh_key_status(self):
        status = S.get_json(S.KEY_STATUS, {}) or {}
        for provider, w in self.key_status.items():
            word = status.get(provider) if S.api_key(provider) else "not set"
            word = word or "untested"
            colour = {"works": T.PRIMARY, "rejected": T.ACCENT_TEXT_ON_WHITE, "unreachable": T.ACCENT_TEXT_ON_WHITE}.get(
                word, T.MUTED)
            icon = {"works": "check", "rejected": "alert", "unreachable": "alert"}.get(word, "info")
            w.icon.setPixmap(theme.icon_pixmap(icon, colour, 16))
            from ui.keycheck import LAST_DETAIL
            detail = LAST_DETAIL.get(provider) if word in ("rejected", "unreachable") else None
            w.text.setText(WORDS.get(word, word) + (f" ({detail})" if detail else ""))
            w.text.setStyleSheet(f"color: {colour}; background: transparent;")
            w.setAccessibleName(f"{provider} key: {WORDS.get(word, word)}")

    def test_key(self, provider: str, check=None):
        """Save this key, then test it alone with its free call (PI request: one Test per key)."""
        if check is None:
            check = check_openrouter if provider == "openrouter" else check_anthropic
        self._key_edited(provider)            # the key is kept even if the test fails
        from ui.keycheck import LAST_DETAIL
        LAST_DETAIL.pop(provider, None)
        key = S.api_key(provider)
        button_ = self.key_tests[provider]
        status = self.key_status[provider]
        button_.setEnabled(False)
        status.icon.setPixmap(theme.icon_pixmap("clock", T.MUTED, 16))
        status.text.setText("Testing with a free call")
        status.text.setStyleSheet(f"color: {T.MUTED}; background: transparent;")

        def work(progress):
            progress("Testing the key with a free call")
            return check(key)

        def done(result):
            st = S.get_json(S.KEY_STATUS, {}) or {}
            st[provider] = result
            S.set_json(S.KEY_STATUS, st)
            button_.setEnabled(True)
            self._refresh_key_status()
            self.state.settings_changed.emit()

        def failed(msg, _detail):
            button_.setEnabled(True)
            status.text.setText(msg)

        self._key_jobs[provider] = run_task(work, on_done=done, on_failed=failed)
        return self._key_jobs[provider]

    def _models_for(self, provider: str) -> list:
        entries = [("anthropic", cfg.DEFAULT_MODEL, f"{cfg.DEFAULT_MODEL} (Study 1 default)")] \
            if provider == "anthropic" else []
        entries += [(e["provider"], mid, mid) for mid, e in MODELS.items() if e["provider"] == provider]
        return entries

    def _fill_models(self):
        """D3: the provider and the model are a visible choice; the model list holds that provider's models."""
        self._loading_models = True
        current = S.current_model()
        provider = current["provider"]
        self.provider_combo.blockSignals(True)
        self.provider_combo.setCurrentIndex(self.provider_combo.findData(provider))
        self.provider_combo.blockSignals(False)
        self.model_combo.clear()
        entries = self._models_for(provider)
        chosen = current["model"] not in ("", "No model selected", None)
        if chosen and not any(m == current["model"] for _, m, _ in entries):
            entries.append((provider, current["model"], current["model"]))
        if not chosen:
            entries.insert(0, (provider, None, "No model chosen yet"))
        idx = 0
        for i, (p, m, text) in enumerate(entries):
            self.model_combo.addItem(text, (p, m))
            if m == current["model"] or (m is None and not chosen):
                idx = i
        self.model_combo.setCurrentIndex(idx)
        self.choose_or.setVisible(provider == "openrouter")
        self.choose_or.setText("Choose another OpenRouter model" if chosen else "Choose an OpenRouter model")
        self._loading_models = False

    def _provider_changed(self, _i):
        if getattr(self, "_loading_models", False) or self._loading:
            return
        provider = self.provider_combo.currentData()
        S.set(S.PROVIDER, provider)
        self._fill_models()
        self._refresh_price()
        self._refresh_key_status()
        self.state.settings_changed.emit()

    def _model_changed(self, _i):
        if getattr(self, "_loading_models", False) or self._loading:
            return
        data = self.model_combo.currentData()
        if not data or data[1] is None:
            return
        provider, model = data
        S.set(S.PROVIDER, provider)
        S.set(S.OPENROUTER_MODEL if provider == "openrouter" else S.ANTHROPIC_MODEL, model)
        self._refresh_price()
        self._refresh_key_status()
        self.state.settings_changed.emit()

    def choose_openrouter_model(self):
        from ui.dialogs import ModelSelectorDialog
        dlg = ModelSelectorDialog(self)
        if dlg.exec() and dlg.selected_model_id:
            S.set(S.PROVIDER, "openrouter")
            S.set(S.OPENROUTER_MODEL, dlg.selected_model_id)
            if dlg.selected_pricing:
                S.set_json(S.OPENROUTER_PRICING, dlg.selected_pricing)
            self._fill_models()
            self._refresh_price()
            self.state.settings_changed.emit()

    def _refresh_price(self):
        m = S.current_model()
        p = price_for(m["provider"], m["model"], S.get_json(S.OPENROUTER_PRICING))
        if not S.model_chosen():
            self.price_line.setText("Choose a model to set a spending ceiling.")
            self.ceiling.setEnabled(False)
            self.ceiling_note.setVisible(False)
        elif p is None:
            self.price_line.setText("Cost not available for this model, so a spending ceiling cannot be set. "
                                    "Live runs need a model with a known price; practice runs work with any model.")
            self.ceiling.setEnabled(False)
            self.ceiling_note.setVisible(False)
        else:
            self.price_line.setText(f"Price ${p['input']:.2f} per million input tokens and ${p['output']:.2f} per "
                                    f"million output tokens ({p['source']}).")
            self.ceiling.setEnabled(True)
            self.ceiling_note.setVisible(True)

    def _ceiling_changed(self):
        text = self.ceiling.text().strip()
        S.set(S.CEILING, text)
        value = S.ceiling()
        if text and value is None:
            self.ceiling_note.set_text("Enter the ceiling as a number of dollars, for example 42.00. "
                                       "Until then live runs cannot start.")
        elif value is not None:
            self.ceiling.setText(f"{value:.2f}")
            S.set(S.CEILING, f"{value:.2f}")
            self.ceiling_note.set_text(f"The run pauses by itself at 90 percent of the ceiling (${value * 0.9:,.2f}) "
                                       "and waits for you.")
        self.state.settings_changed.emit()

    def _output_changed(self):
        from ui.data.guard import ArchiveWriteRefused, refuse_protected_output
        path = expand_path(self.output_dir.text())
        try:
            refuse_protected_output(path)
        except ArchiveWriteRefused:
            self.output_note.setText(f"That folder is inside the Study 1 archive or a prompts folder and is not used. "
                                     f"New runs go to {show_path(S.output_dir())}.")
            self.output_note.setVisible(True)
            self.output_dir.setText(show_path(S.output_dir()))
            return
        self.output_note.setVisible(False)
        S.set(S.OUTPUT_DIR, str(path))
        self.output_dir.setText(show_path(path))
        self.state.settings_changed.emit()

    def _dir_changed(self, key, edit):
        path = expand_path(edit.text())
        S.set(key, str(path))
        edit.setText(show_path(path))
        if key == S.PROMPTS_DIR:
            self.state.prompts_changed.emit()
        self.state.settings_changed.emit()

    def _browse(self, edit):
        from ui.dialogs import browse_folder
        browse_folder(self, edit)

    def on_show(self):
        self._loading = True
        self.load()
        self._loading = False
