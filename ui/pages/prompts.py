"""Prompts screen, step 2 (specification Section 6.2; Prompts mock-up)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPoint, QSize, Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QFrame, QInputDialog, QMessageBox, QPlainTextEdit, QPushButton, QWidget,
)

from ui import settings as S, theme, tokens as T
from ui.data import APP_DIR, prompts as D
from ui.data.contexts import BY_KEY, CONTEXTS, STUDY1_CONDITIONS, STUDY2_CODES, STUDY2_LABELS
from ui.data.paths import show as show_path
from ui.pages.base import Page
from ui.widgets.base import (
    Band, Card, Chip, EmptyState, PageHeader, Swatch, button, caps, clear_layout, hairline, hbox, label, mono, serif,
    vbox,
)

PART_STYLE = {
    "Included": (T.PRIMARY, T.PRIMARY, T.PRIMARY),
    "Another country": (T.ACCENT, T.ACCENT, T.TEXT),
    "Left out": (T.WHITE, T.OFF_LINE, T.MUTED),
    "No system prompt": (T.WHITE, T.OFF_LINE, T.MUTED),
}


class UnitRow(QFrame):
    """One sentence: tag chip, id, and the text, tinted by kind."""

    def __init__(self, seg: dict, parent=None):
        super().__init__(parent)
        bg, line, chip_bg, chip_fg = T.PROMPT_KINDS.get(seg["kind"], T.PROMPT_KINDS["text"])
        self.setObjectName("unitRow")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QFrame#unitRow {{ background: {bg}; border: 1px solid {line}; border-radius: 10px; }}")
        row = hbox(self, 12, (12, 10, 12, 10))
        left = QWidget()
        left.setFixedWidth(240)   # the longest registered tag, "WRAPPER: country identification", in full
        lv = vbox(left, 4)
        lv.addWidget(Chip(seg["label"] or "Sentence", chip_bg, chip_fg), 0, Qt.AlignLeft)
        if seg.get("boundary"):
            # D12c: a boundary sentence (house standard Section 4) carries a visible mark, in words
            b = Chip(D.BOUNDARY_WORD, T.CARD, T.INK, outline=T.INK)
            b.setObjectName("prompts_boundary_mark")
            b.setToolTip("Listed in prompts/study2/BOUNDARY_SENTENCES.md: kept as content, listed so that a reader "
                         "can judge the line")
            lv.addWidget(b, 0, Qt.AlignLeft)
        if seg["id"]:
            lv.addWidget(label(seg["id"], 11.5, colour=T.MUTED, kind="mono"))
        lv.addStretch(1)
        row.addWidget(left, 0, Qt.AlignTop)
        text = label(seg["text"], 14, wrap=True, selectable=True)
        text.setTextFormat(Qt.PlainText)
        row.addWidget(text, 1)
        mark = f" {D.BOUNDARY_WORD}" if seg.get("boundary") else ""
        self.setAccessibleName(f"{seg['label']}{mark} {seg['id']}: {seg['text']}")


class PromptsPage(Page):
    key = "prompts"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.ctx = "german"
        self.code = "c3"
        self.dirty = {}        # (culture, variant) -> edited text not yet saved
        app_state.save_prompts = self.save_all
        self.editing = False
        self.lay.addWidget(PageHeader("STEP 2 OF 6", "What the model is told",
                                      "Pick a country and a condition. Every sentence shows the part it plays."))
        # Context buttons
        ctx_row = hbox(spacing=8)
        self.ctx_group = QButtonGroup(self)
        self.ctx_buttons = {}
        for c in CONTEXTS:
            b = QPushButton(c["country"])
            b.setProperty("kind", "context")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setIcon(QIcon(theme.flag_pixmap(c["flag"], 30, 20)))
            b.setIconSize(QSize(30, 20))
            b.setObjectName(f"prompts_ctx_{c['key']}")
            b.setAccessibleName(f"Context {c['country']}")
            b.clicked.connect(lambda _=False, k=c["key"]: self.select(ctx=k))
            self.ctx_group.addButton(b)
            self.ctx_buttons[c["key"]] = b
            ctx_row.addWidget(b)
        ctx_row.addStretch(1)
        self.lay.addLayout(ctx_row)
        # Condition bar
        bar = Card(padding=(18, 14, 18, 14), spacing=10)
        br = hbox(spacing=24)
        self.cond_group = QButtonGroup(self)
        self.cond_buttons = {}
        g1 = hbox(spacing=8)
        g1.addWidget(caps("STUDY 1"))
        for k, (code, name) in STUDY1_CONDITIONS.items():
            g1.addWidget(self._chip(f"c{k}", code, f"Condition {code}, {name}"))
        br.addLayout(g1)
        self.s2_group = QWidget()
        g2 = hbox(self.s2_group, 8)
        g2.addWidget(caps("STUDY 2"))
        for code in STUDY2_CODES:
            short, name = STUDY2_LABELS[code]
            g2.addWidget(self._chip(code, short, f"Condition {short}, {name}"))
        br.addWidget(self.s2_group)
        br.addStretch(1)
        bar.lay.addLayout(br)
        self.lay.addWidget(bar)
        # Main and side panels
        cols = hbox(spacing=18)
        self.main = Card(padding=(20, 18, 20, 20), spacing=14)
        self.main.setObjectName("card")
        head = vbox(spacing=5)
        self.title = serif("", 23)
        self.title.setObjectName("prompts_title")
        self.purpose = label("", 14, colour=T.MUTED, wrap=True)
        head.addWidget(self.title)
        head.addWidget(label("Text is shown exactly as sent, including Markdown marks.", 12.5, colour=T.MUTED,
                             wrap=True, name="prompts_exact_note"))   # D11
        head.addWidget(self.purpose)
        tools = hbox(spacing=8)
        self.view_toggle = button("Show the exact text", "quiet", name="prompts_exact_toggle")
        self.view_toggle.setCheckable(True)
        self.view_toggle.toggled.connect(lambda _: self.render())
        self.edit_btn = button("Edit this prompt", "quiet", icon="edit", name="prompts_edit")
        self.edit_btn.setCheckable(True)
        self.edit_btn.toggled.connect(self._toggle_edit)
        tools.addWidget(self.view_toggle)
        tools.addWidget(self.edit_btn)
        tools.addStretch(1)
        head.addLayout(tools)
        self.main.lay.addLayout(head)
        self.units_box = QWidget()
        self.units_box.setObjectName("prompts_text")
        self.units = vbox(self.units_box, 7)
        self.main.lay.addWidget(self.units_box)
        self.editor = QPlainTextEdit()
        self.editor.setProperty("mono", True)
        self.editor.setObjectName("prompts_editor")
        self.editor.setAccessibleName("Prompt text")
        self.editor.setMinimumHeight(420)
        self.editor.textChanged.connect(self._text_changed)
        self.editor.setVisible(False)
        self.main.lay.addWidget(self.editor)
        self.main.lay.addStretch(1)
        cols.addWidget(self.main, 7)
        # D10: the right column stays in view while the sentences scroll (a sticky column).
        self.side_box = QWidget()
        self.side_box.setObjectName("prompts_side")
        self.side = vbox(self.side_box, 14)
        self.side.addWidget(self._build_inside())
        self.side.addWidget(self._build_agreement())
        self.side.addWidget(self._build_legend())
        self.side.addWidget(self._build_editing())
        self._side_offset = 0
        cols.addWidget(self.side_box, 3, Qt.AlignTop)
        self.lay.addLayout(cols)
        self.lay.addStretch(1)
        self.verticalScrollBar().valueChanged.connect(lambda _v: self._stick())
        self.refresh_sets()
        self.select()

    def _stick(self):
        """Keep the side column inside the viewport, never below the end of the sentence card."""
        top = self.side_box.mapTo(self.body, QPoint(0, 0)).y()
        own = self.side_box.sizeHint().height() - self._side_offset
        main_bottom = self.main.mapTo(self.body, QPoint(0, 0)).y() + self.main.height()
        offset = max(0, min(self.verticalScrollBar().value() + 16 - top, main_bottom - top - own))
        if offset != self._side_offset:
            self._side_offset = offset
            self.side.setContentsMargins(0, offset, 0, 0)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._stick()

    def _chip(self, code, text, accessible):
        b = QPushButton(text)
        b.setProperty("kind", "chip")
        b.setCheckable(True)
        b.setCursor(Qt.PointingHandCursor)
        b.setObjectName(f"prompts_cond_{code}")
        b.setAccessibleName(accessible)
        b.clicked.connect(lambda _=False, c=code: self.select(code=c))
        self.cond_group.addButton(b)
        self.cond_buttons[code] = b
        return b

    # ----- side panels -----
    def _build_inside(self):
        card = Card(padding=(18, 16, 18, 18), spacing=12)
        card.lay.addWidget(serif("What is inside", 19))
        self.parts = []
        for _ in range(4):
            row = hbox(spacing=10)
            sw = Swatch(T.WHITE, T.OFF_LINE, 22, 6)
            name = label("", 14, 600)
            value = label("", 13, colour=T.MUTED)
            row.addWidget(sw)
            row.addWidget(name, 1)
            row.addWidget(value)
            card.lay.addLayout(row)
            self.parts.append((sw, name, value))
        card.lay.addWidget(hairline())
        card.lay.addWidget(caps("LENGTH"))
        self.length = label("", 14, wrap=True, name="prompts_length")
        card.lay.addWidget(self.length)
        return card

    def _build_agreement(self):
        band = Band(padding=(18, 16, 18, 18), spacing=8, small=True)
        band.lay.addWidget(label("HOW THE SENTENCES WERE SORTED", T.SIZE_CAPS, 600, T.ON_INK_LABEL, letter_spacing=0.8))
        rec = D.coding_record()
        n_border = D.boundary_count()
        if rec:
            band.lay.addWidget(label(f"{rec['agreed']} of {rec['units']}", 34, 600, T.ACCENT_ON_DARK, kind="serif",
                                     name="prompts_agreement"))
            text = D.coding_sentences(rec, n_border)   # D12: in the words of the registration
        else:
            band.lay.addWidget(label("Not available", 20, 600, T.ACCENT_ON_DARK, kind="serif", name="prompts_agreement"))
            text = "docs/review/PARTITION_AGREEMENT.md is missing, so the agreement figure cannot be shown."
        band.lay.addWidget(label(text, 13.5, colour=T.ON_INK_TEXT, wrap=True, name="prompts_coding_text"))
        return band

    def _build_legend(self):
        """D12b: each tag with a one-line definition taken from the coding rules."""
        card = Card(padding=(18, 16, 18, 18), spacing=8)
        card.setObjectName("prompts_legend")
        card.lay.addWidget(serif("Tags", 19))
        card.lay.addWidget(label(f"Definitions from {D.RULES_SOURCE}.", 12, colour=T.MUTED, wrap=True))
        for kind, name, text in D.LEGEND:
            if kind == "boundary":
                chip = Chip(name, T.CARD, T.INK, outline=T.INK)
            else:
                _, _, chip_bg, chip_fg = T.PROMPT_KINDS[kind]
                chip = Chip(name, chip_bg, chip_fg)
            card.lay.addWidget(chip, 0, Qt.AlignLeft)
            card.lay.addWidget(label(text, 12.5, colour=T.MUTED, wrap=True))
        return card

    def _build_editing(self):
        card = Card(padding=(18, 16, 18, 18), spacing=10)
        card.lay.addWidget(label("Prompt set in use", T.SIZE_SMALL, 600, T.MUTED))
        self.set_combo = QComboBox()
        self.set_combo.setObjectName("prompts_set")
        self.set_combo.setAccessibleName("Prompt set in use")
        self.set_combo.activated.connect(self._set_chosen)
        card.lay.addWidget(self.set_combo)
        lock = hbox(spacing=8)
        self.lock_icon = label("")
        self.lock_text = label("", 14, 600, name="prompts_lock_line")
        lock.addWidget(self.lock_icon)
        lock.addWidget(self.lock_text, 1)
        card.lay.addLayout(lock)
        self.lock_help = label("", 13, colour=T.MUTED, wrap=True)
        card.lay.addWidget(self.lock_help)
        self.unsaved = label("", 12.5, 600, T.ACCENT_TEXT_ON_WHITE, wrap=True, name="prompts_unsaved")
        card.lay.addWidget(self.unsaved)
        self.save_changes = button("Save changes", "accent", name="prompts_save_changes")
        self.save_changes.clicked.connect(self.save_all)
        card.lay.addWidget(self.save_changes)
        self.new_set = button("Save as a new prompt set", "outline", name="prompts_save_new_set")
        self.new_set.clicked.connect(self.create_set)
        card.lay.addWidget(self.new_set)
        return card

    # ----- prompt sets -----
    def prompts_dir(self) -> Path:
        return Path(str(S.get(S.PROMPTS_DIR)))

    def editable(self) -> bool:
        return not D.is_archived(self.prompts_dir())

    def refresh_sets(self):
        self.set_combo.blockSignals(True)
        self.set_combo.clear()
        self.set_combo.addItem("Archived prompts (Study 1)", str(APP_DIR / "prompts"))
        for name in D.list_prompt_sets():
            self.set_combo.addItem(f"Prompt set: {name}", str(D.PROMPT_SETS_DIR / name))
        current = self.prompts_dir()
        idx = next((i for i in range(self.set_combo.count())
                    if Path(self.set_combo.itemData(i)).resolve() == current.resolve()), -1)
        if idx < 0:
            self.set_combo.addItem(f"Folder: {show_path(current)}", str(current))
            idx = self.set_combo.count() - 1
        self.set_combo.setCurrentIndex(idx)
        self.set_combo.blockSignals(False)
        self._update_lock()

    def _update_lock(self):
        ed = self.editable()
        self.lock_icon.setPixmap(theme.icon_pixmap("edit" if ed else "lock", T.PRIMARY if ed else T.TEXT, 16))
        self.lock_text.setText("This prompt set can be edited" if ed else "Archived prompts are read only")
        self.lock_help.setText("C3 and C4 of this set can be edited here. Study 2 prompts stay read only."
                               if ed else "To try your own wording, work on a copy. The originals stay exactly "
                                          "as published.")
        missing = D.missing_files(self.prompts_dir())
        self.state.prompts_complete = not missing
        self.state.prompts_missing = missing
        self._update_dirty()

    def _set_chosen(self, idx):
        if self.dirty and not self._confirm_discard():
            self.refresh_sets()
            return
        self.dirty.clear()
        path = self.set_combo.itemData(idx)
        S.set(S.PROMPTS_DIR, path)
        name = Path(path).name if Path(path).parent.resolve() == D.PROMPT_SETS_DIR.resolve() else ""
        S.set(S.PROMPT_SET, name)
        self.edit_btn.setChecked(False)
        self._update_lock()
        self.state.prompts_changed.emit()
        self.select()

    def _confirm_discard(self) -> bool:
        names = ", ".join(f"{BY_KEY[c]['prefix']}_{v}.txt" for c, v in sorted(self.dirty))
        r = QMessageBox.question(self, "Unsaved prompt changes",
                                 f"These prompts have unsaved changes: {names}. Switching discards them. Switch anyway?")
        return r == QMessageBox.Yes

    def create_set(self, name: str = None):
        if name is None:
            name, ok = QInputDialog.getText(self, "Save as a new prompt set",
                                            "Name of the new prompt set (the archived prompts are copied into "
                                            "prompt_sets/<name>/):")
            if not ok:
                return None
        try:
            dest = D.create_prompt_set(name, source_dir=self.prompts_dir() if not self.editable() else self.prompts_dir())
        except D.PromptSetError as e:
            QMessageBox.warning(self, "No prompt set was made", str(e))
            return None
        S.set(S.PROMPTS_DIR, str(dest))
        S.set(S.PROMPT_SET, dest.name)
        self.dirty.clear()
        self.refresh_sets()
        self.state.prompts_changed.emit()
        self.select()
        return dest

    # ----- selection and rendering -----
    def select(self, ctx: str = None, code: str = None):
        if self.editing:
            self._capture_editor()
        if ctx:
            self.ctx = ctx
        if code:
            self.code = code
        study2 = D.study2_available(APP_DIR / "prompts")
        self.s2_group.setVisible(study2)
        built = set(D.built_conditions(self.ctx)) if study2 else set()
        for c, b in self.cond_buttons.items():
            if c in STUDY2_CODES:
                b.setEnabled(c in built)
                b.setToolTip("" if c in built else f"Not built for {BY_KEY[self.ctx]['country']} (see "
                             "prompts/study2/build_log.md)")
        if self.code in STUDY2_CODES and self.code not in built:
            self.code = "c3"
        for k, b in self.ctx_buttons.items():
            b.setChecked(k == self.ctx)
        for c, b in self.cond_buttons.items():
            b.setChecked(c == self.code)
        self.render()

    def current(self):
        """(segments, file text, file path, missing message) for the selection."""
        if self.code in STUDY2_CODES:
            r = D.study2_prompt(self.ctx, self.code)
            if r is None:
                return [], None, None, "This condition was not built for this context."
            return r["segments"], r["text"], r["file"], ""
        k = int(self.code[1])
        if k in (1, 2):
            return [], None, None, ""
        path = D.study1_file(self.ctx, k, self.prompts_dir())
        key = (self.ctx, D.STUDY1_VARIANTS[k])
        if key in self.dirty:
            text = self.dirty[key]
            return D.tag_study1_text(text, self.ctx), text, path, ""
        r = D.study1_prompt(self.ctx, k, self.prompts_dir())
        if r["missing"]:
            return [], None, path, f"The file {path.name} was not found in {show_path(path.parent)}. Restore it or choose " \
                                   "another prompt set."
        return r["segments"], r["text"], r["file"], ""

    def render(self):
        country = BY_KEY[self.ctx]["country"]
        name, purpose = D.CONDITION_INFO[self.code]
        self.title.setText(f"{name} · {country}")
        self.purpose.setText(purpose)
        segs, text, path, missing = self.current()
        clear_layout(self.units)
        is_study1_rich = self.code in ("c3", "c4")
        self.edit_btn.setVisible(is_study1_rich and self.editable() and not missing)
        self.view_toggle.setVisible(bool(text))
        if self.editing:
            return
        if missing:
            self.units.addWidget(EmptyState(missing))
        elif self.code in ("c1", "c2"):
            k = int(self.code[1])
            msg = "This condition has no system prompt. " + purpose
            msg += f"\n\nWhat the model receives before each scenario:\n{D.study1_user_message(self.ctx, k)}"
            self.units.addWidget(EmptyState(msg))
        elif self.view_toggle.isChecked():
            exact = label(text, 13, kind="mono", wrap=True, selectable=True, name="prompts_exact_text")
            exact.setTextFormat(Qt.PlainText)
            self.units.addWidget(exact)
        else:
            for s in D.units_only(segs):
                self.units.addWidget(UnitRow(s))
        self._render_side(text, path)
        QTimer.singleShot(0, self._stick)

    def displayed_text(self) -> str:
        """The text the screen shows, joined exactly as the segments are laid out (tests compare it to the file)."""
        segs, text, _, _ = self.current()
        return D.joined(segs) if segs else (text or "")

    def _render_side(self, text, path):
        for (sw, name, value), (part, state) in zip(self.parts, D.composition(self.code)):
            fill, line, fg = PART_STYLE[state]
            sw.set_colours(fill, line)
            name.setText(part)
            value.setText(state)
            value.setStyleSheet(f"color: {fg}; background: transparent;")
        if not text:
            self.length.setText("No system prompt" if self.code in ("c1", "c2") else "Not available")
            return
        line = f"{len(text):,} characters"
        tok = D.measured_tokens(self.ctx, self.code) if self.code in STUDY2_CODES else None
        if tok:
            line += f". About {tok[0]:,.0f} input tokens per call ({BY_KEY[self.ctx]['country']}, measured in the " \
                    f"pilot with {tok[1]})"
        elif self.code in STUDY2_CODES:
            line += ". Input tokens were measured in the pilot for Germany only"
        self.length.setText(line)

    # ----- editing (prompt sets only) -----
    def _toggle_edit(self, on):
        if on and not self.editable():
            self.edit_btn.setChecked(False)
            return
        if on:
            _, text, _, _ = self.current()
            self.editing = True
            self.editor.blockSignals(True)
            self.editor.setPlainText(text or "")
            self.editor.blockSignals(False)
            self.editor.setVisible(True)
            self.units_box.setVisible(False)
            self.edit_btn.setText("Done editing")
        else:
            self._capture_editor()
            self.editing = False
            self.editor.setVisible(False)
            self.units_box.setVisible(True)
            self.edit_btn.setText("Edit this prompt")
            self.render()

    def _capture_editor(self):
        if not self.editing or self.code not in ("c3", "c4"):
            return
        self._text_changed()

    def _text_changed(self):
        if not self.editing or self.code not in ("c3", "c4"):
            return
        k = int(self.code[1])
        key = (self.ctx, D.STUDY1_VARIANTS[k])
        path = D.study1_file(self.ctx, k, self.prompts_dir())
        saved = path.read_text(encoding="utf-8") if path.is_file() else ""
        text = self.editor.toPlainText()
        if text != saved:
            self.dirty[key] = text
        else:
            self.dirty.pop(key, None)
        self._update_dirty()

    def _update_dirty(self):
        names = ", ".join(f"{BY_KEY[c]['prefix']}_{v}.txt" for c, v in sorted(self.dirty))
        self.unsaved.setText(f"Unsaved: {names}" if names else "")
        self.unsaved.setVisible(bool(names))
        self.save_changes.setVisible(self.editable())
        self.save_changes.setEnabled(bool(names))
        self.state.prompts_unsaved = bool(self.dirty)
        for k, b in self.ctx_buttons.items():
            star = any(c == k for c, _ in self.dirty)
            b.setText(BY_KEY[k]["country"] + (" *" if star else ""))
        self.state.changed.emit()

    def save_all(self) -> list:
        """Write every unsaved prompt of the active set (also called before a run, as in 1.0.0)."""
        if self.editing:
            self._capture_editor()
        written = []
        for (c, v), text in sorted(self.dirty.items()):
            written.append(D.save_prompt(self.prompts_dir(), f"{BY_KEY[c]['prefix']}_{v}.txt", text))
        self.dirty.clear()
        self._update_dirty()
        self.state.prompts_changed.emit()
        if not self.editing:
            self.render()
        return written

    def on_show(self):
        self.refresh_sets()
        self.select()
