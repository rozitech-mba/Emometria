"""Study 2 screen, step 5 (specification Section 6.5; Study2 mock-up). Read only: Study 2 runs are
started from the command line, never from the interface."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QPushButton, QWidget

from ui import tokens as T
from ui.data import study2 as D
from ui.pages.base import Page
from ui.widgets.base import (
    Band, Card, Chip, PageHeader, Swatch, button, caps, clear_layout, hbox, label, legend_item, money, serif, vbox,
)

PART = {"on": (T.PRIMARY, T.PRIMARY, T.TEXT), "off": (T.WHITE, T.OFF_LINE, T.MUTED),
        "other": (T.ACCENT, T.ACCENT, T.TEXT)}
ROLE = {"Confirmatory": (T.PRIMARY, T.WHITE, T.PRIMARY), "Continuity": (T.WHITE, T.PRIMARY, T.PRIMARY),
        "Generalisation": (T.ACCENT_SOFT, T.ACCENT_TEXT, T.ACCENT)}


class NumberBox(QWidget):
    def __init__(self, n, state, parent=None):
        super().__init__(parent)
        self.setFixedSize(40, 40)
        if state == "done":
            style = f"background: {T.PRIMARY}; color: {T.WHITE}; border: none;"
        elif state == "next":
            style = f"background: {T.WHITE}; color: {T.PRIMARY}; border: 2px solid {T.PRIMARY};"
        else:
            style = f"background: {T.WHITE}; color: {T.MUTED}; border: 2px solid {T.OFF_LINE};"
        lab = label(str(n), 15, 700, align=Qt.AlignCenter)
        lab.setStyleSheet(style + " border-radius: 11px;")
        lay = vbox(self)
        lay.addWidget(lab)


SUBTITLES = {
    "S2": "One fixed wrapper. Cultural content and label cues are added separately and together.",
    "S2B": "The same seven prompts, three newer models, each at the smallest reasoning level (arm Low) and at the "
           "level named high (arm High).",
}


class Study2Page(Page):
    key = "study2"
    root = None   # application folder; tests point it at a fixture folder

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.study = "S2"
        self.header = PageHeader("STEP 5 OF 6", "Study 2 and Study 2b: taking the prompt apart", SUBTITLES["S2"])
        self.lay.addWidget(self.header)
        # C6: one screen for both closed studies, with a clear switch between them
        switch = QFrame()
        switch.setObjectName("segmented")
        switch.setAttribute(Qt.WA_StyledBackground, True)
        sw = hbox(switch, 0, (3, 3, 3, 3))
        self.switch_buttons = {}
        for key, text in (("S2", "Study 2"), ("S2B", "Study 2b")):
            b = QPushButton(text)
            b.setCheckable(True)
            b.setProperty("kind", "segment")
            b.setObjectName(f"study2_switch_{key.lower()}")
            b.setAccessibleName(f"Show {text}")
            b.clicked.connect(lambda _=False, k=key: self.show_study(k))
            sw.addWidget(b)
            self.switch_buttons[key] = b
        row = hbox(spacing=10)
        row.addWidget(switch, 0)
        row.addStretch(1)
        self.lay.addLayout(row)
        self.tiles_row = hbox(spacing=14)
        self.lay.addLayout(self.tiles_row)
        self.lay.addWidget(self._conditions())
        self.questions = Band(padding=(20, 18, 20, 20), spacing=12, small=True)
        self.questions.setObjectName("study2_questions")
        self.lay.addWidget(self.questions)
        self.models_card = Card(padding=(20, 18, 20, 20), spacing=12)
        self.models_card.setObjectName("study2_models")
        self.lay.addWidget(self.models_card)
        self.footer = label("", 12.5, colour=T.MUTED, wrap=True, name="study2_footer")
        self.lay.addWidget(self.footer)
        self.lay.addStretch(1)
        self.refresh()

    def _conditions(self):
        card = Card(padding=(20, 18, 20, 20), spacing=14)
        head = hbox(spacing=16)
        head.addWidget(serif("Seven versions of the same prompt", 21), 1)
        head.addWidget(legend_item("Included", T.PRIMARY, size=12))
        head.addWidget(legend_item("From another country", T.ACCENT, size=12))
        head.addWidget(legend_item("Left out", T.WHITE, T.OFF_LINE, size=12))
        card.lay.addLayout(head)
        grid = QGridLayout()
        grid.setSpacing(10)
        for i, (code, short, name, badge, parts) in enumerate(D.CONDITION_CARDS):
            core = badge.startswith("CORE")
            f = QFrame()
            f.setObjectName(f"study2_cond_{code}")
            f.setAttribute(Qt.WA_StyledBackground, True)
            f.setStyleSheet(f"QFrame#study2_cond_{code} {{ border: 1.5px solid {T.PRIMARY if core else T.SOFT_LINE}; "
                            f"border-radius: 12px; background: {T.SELECTED_BG if core else T.CARD}; }}")
            fl = vbox(f, 10, (12, 12, 12, 14))
            top_box = QWidget()
            top_box.setFixedHeight(112)            # H6: the same height in every card, so the rows below align
            top = vbox(top_box, 3)
            top.addWidget(Chip(badge, T.PRIMARY if core else T.PRIMARY_TINT, T.WHITE if core else T.PRIMARY, 10.5),
                          0, Qt.AlignLeft)
            top.addWidget(label(short, 17, 500, T.INK, kind="mono"))
            nm = label(name, 12.5, 600, wrap=True, name=f"study2_cond_{code}_name")
            top.addWidget(nm)
            sub = label(D.SUB_LINES.get(code, ""), 11.5, colour=T.MUTED, wrap=True, name=f"study2_cond_{code}_sub")
            top.addWidget(sub)
            top.addStretch(1)
            fl.addWidget(top_box)
            for part, state in parts:
                fill, line, fg = PART[state]
                row_box = QWidget()
                row_box.setFixedHeight(74 if part == "Content" else 24)   # H6, E3, D1: four lines fit at the narrow
                #                                                           window, and the rows align
                r = hbox(row_box, 8)
                r.addWidget(Swatch(fill, line, 16, 4))
                words = {"on": "included", "off": "left out", "other": "from another country"}[state]
                # C4: "from another country" is a word on the card, never colour alone
                lab = label(f"{part}: {words}" if state == "other" else part, 12, 600 if state == "other" else 400,
                            colour=fg, wrap=True, name=f"study2_cond_{code}_{part.lower().replace(' ', '_')}")
                lab.setToolTip(f"{part}: {words}")
                lab.setAccessibleName(f"{part}: {words}")
                r.addWidget(lab, 1)
                fl.addWidget(row_box)
            fl.addStretch(1)
            f.setAccessibleName(f"{short} {name}")
            grid.addWidget(f, 0, i)
            grid.setColumnStretch(i, 1)
        card.lay.addLayout(grid)
        return card

    def show_study(self, study: str):
        self.study = study
        self.refresh()

    def refresh(self):
        from ui.data import APP_DIR
        root = self.root or APP_DIR
        study = self.study
        for k, b in self.switch_buttons.items():
            b.setChecked(k == study)
        self.header.subtitle.setText(SUBTITLES[study])
        st = D.status(root, study)
        self.state.study2_state = D.rail_state(root)  # the same reading as the rail's (E4), both studies
        clear_layout(self.tiles_row)
        tiles = (("CODE FROZEN", st["freeze"], "mono"), ("REGISTERED BEFORE THE RUN", st["registration"], "sans"),
                 ("RESEARCH RUN", st["run"], "sans"))
        first_open = next((i for i, (_, v, _) in enumerate(tiles) if not v["ok"]), None)
        for i, (cap, value, kind) in enumerate(tiles, start=1):
            c = Card(padding=(18, 14, 18, 14), spacing=0)
            c.setObjectName(f"study2_tile_{i}")
            row = hbox(spacing=14)
            state = "done" if value["ok"] else ("next" if first_open == i - 1 else "todo")
            row.addWidget(NumberBox(i, state), 0, Qt.AlignTop)
            col = vbox(spacing=2)
            col.addWidget(caps(cap))
            v = label(value["value"], 14, kind=kind if value["ok"] else "sans", wrap=True,
                      name=f"study2_tile_{i}_value")
            col.addWidget(v)
            col.addStretch(1)                         # D1: the three values start on one line when one wraps
            row.addLayout(col, 1)
            c.lay.addLayout(row)
            self.tiles_row.addWidget(c, 1)
        self._questions(D.analysis_exists(root, study))
        self._models(st, root)
        self.footer.setText(D.footer(st))

    def _questions(self, answered):
        clear_layout(self.questions.lay)
        self.questions.lay.addWidget(serif(D.FAMILY_TITLE, 21, T.WHITE))
        self.questions.lay.addWidget(label(D.FAMILY_SCOPE if self.study == "S2" else D.FAMILY_SCOPE_S2B, 12.5,
                                           colour=T.ON_INK_TEXT, wrap=True, name="study2_family_scope"))
        for contrast, short, text in D.QUESTIONS:
            f = QFrame()
            f.setObjectName("bandRow")
            f.setAttribute(Qt.WA_StyledBackground, True)
            r = hbox(f, 12, (12, 10, 12, 10))
            s = label(short, 12.5, colour=T.ACCENT_ON_DARK, kind="mono", wrap=True,
                      name=f"study2_contrast_{contrast.replace(' - ', '_vs_')}")
            s.setFixedWidth(136)
            r.addWidget(s, 0, Qt.AlignTop)
            r.addWidget(label(text[0].upper() + text[1:], 13.5, colour=T.WHITE, wrap=True), 1)
            if answered:
                b = button("See the answer", "onInk", name=f"study2_answer_{contrast.replace(' - ', '_vs_')}")
                b.clicked.connect(self.open_results)
                r.addWidget(b)
            self.questions.lay.addWidget(f)
        name = D.STUDIES[self.study]["name"]
        note = (f"The answers are on the Results screen, {name}, each with its interval for every context and "
                + ("model." if self.study == "S2" else "model and arm.")
                if answered else "Answers appear here after the run, each with its interval, for every context and "
                                 "model.") + f" {D.FAMILY_SOURCE if self.study == 'S2' else D.FAMILY_SOURCE_S2B}."
        self.questions.lay.addWidget(label(note, 12.5, colour=T.ON_INK_FAINT, wrap=True))

    def open_results(self):
        self.state.navigate.emit("results")
        win = self.window()
        page = getattr(win, "pages", {}).get("results")
        if page is not None:
            page.pick_source("study2" if self.study == "S2" else "study2b")

    def _models(self, st, root):
        """C6: one row per model (Study 2) or per model and arm (Study 2b): decoding and reasoning, output limit,
        calls, and the spent of the ceiling in force; the provider's billed cost where it is recorded and differs."""
        study = self.study
        lay = self.models_card.lay
        clear_layout(lay)
        rows = D.models(root, study)
        head = hbox(spacing=8)
        head.addWidget(serif("Four models, three roles" if study == "S2" else "Three models, two arms each", 21), 1)
        total_reg = D.total_ceiling(root, study)
        total_in = D.total_ceiling(root, study, in_force=True)
        if total_reg:
            text = f"Spending ceilings in total: {money(total_in)}"
            if total_in != total_reg:
                text += f" in force ({money(total_reg)} registered)"
        else:
            text = f"Ceilings not set yet ({D.STUDIES[study]['freeze'].as_posix()})"
        head.addWidget(label(text, 12.5, colour=T.MUTED, name="study2_total_ceiling"))
        lay.addLayout(head)
        done = st["run"]["state"] != "not started"
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(8)
        first = "role" if study == "S2" else "arm"
        heads = [(first, Qt.AlignLeft), ("model", Qt.AlignLeft), ("decoding and reasoning", Qt.AlignLeft),
                 ("output limit", Qt.AlignRight), ("calls, done of planned" if done else "planned calls",
                                                   Qt.AlignRight),
                 ("spent of ceiling" if done else "ceiling", Qt.AlignRight)]
        for j, (text, align) in enumerate(heads):
            h = label(text, 11.5, 600, T.MUTED, align=align | Qt.AlignVCenter,
                      name=f"study2_col_{['first', 'model', 'decoding', 'limit', 'calls', 'ceiling'][j]}")
            grid.addWidget(h, 0, j, align | Qt.AlignVCenter)
        for i, m in enumerate(rows, start=1):
            if study == "S2":
                bg, fg, line = ROLE.get(m["role"], (T.WHITE, T.TEXT, T.LINE))
                chip = Chip(m["role"], bg, fg, 11.5, outline=line)
            else:
                chip = Chip(f"Arm {m['arm'].capitalize()}", T.PRIMARY if m["arm"] == "high" else T.WHITE,
                            T.WHITE if m["arm"] == "high" else T.PRIMARY, 11.5, outline=T.PRIMARY)
            grid.addWidget(chip, i, 0, Qt.AlignLeft | Qt.AlignVCenter)
            ident = label(m["id"], 12.5, kind="mono",
                          name=f"study2_model_{m['id'].replace('/', '_')}" + (f"_{m['arm']}" if m["arm"] else ""))
            ident.setMinimumWidth(ident.sizeHint().width())     # H6: an identifier never breaks
            grid.addWidget(ident, i, 1, Qt.AlignLeft | Qt.AlignVCenter)
            grid.addWidget(label(m["decoding"], 12.5, colour=T.MUTED, wrap=True), i, 2, Qt.AlignVCenter)
            grid.addWidget(label(f"{m['limit']:,} tokens" if m["limit"] else "n/a", 12.5, kind="mono",
                                 align=Qt.AlignRight | Qt.AlignVCenter), i, 3, Qt.AlignRight | Qt.AlignVCenter)
            calls = (f"{m['done']:,} of {m['calls']:,}" if m.get("done") is not None and m["calls"] else
                     (f"{m['calls']:,}" if m["calls"] else "n/a"))
            grid.addWidget(label(calls, 12.5, kind="mono", align=Qt.AlignRight | Qt.AlignVCenter), i, 4,
                           Qt.AlignRight | Qt.AlignVCenter)
            ceiling = money(m["ceiling"]) if m["ceiling"] is not None else "not set"
            text = ceiling if not done else f"{money(m['spent'] or 0.0)} of {ceiling}"
            if m.get("deviation"):
                text += " *"
            cell = vbox(spacing=0)
            cell.addWidget(label(text, 12.5, 500, T.INK, kind="mono", align=Qt.AlignRight | Qt.AlignVCenter,
                                 name=f"study2_spent_{i}"))
            if m.get("billed") is not None:
                cell.addWidget(label(f"billed {money(m['billed'])}", 11.5, colour=T.MUTED, kind="mono",
                                     align=Qt.AlignRight | Qt.AlignVCenter, name=f"study2_billed_{i}"))
            holder = QWidget()
            holder.setLayout(cell)
            grid.addWidget(holder, i, 5, Qt.AlignRight | Qt.AlignVCenter)
        grid.setColumnStretch(2, 1)
        lay.addLayout(grid)
        note = D.ceiling_note(root, study)
        if note:
            lay.addWidget(label("* " + note, 12, colour=T.MUTED, wrap=True, name="study2_ceiling_note"))
        if any(m.get("billed") is not None for m in rows):
            lay.addWidget(label("Spent is the cost the runner counted against the ceiling, from the usage each "
                                "response returned and the prices of study2_config.py; billed is the provider's "
                                "charge where it is recorded and differs by one cent or more, as the run report gives it.", 12,
                                colour=T.MUTED, wrap=True, name="study2_billed_note"))
        notes = hbox(spacing=18)
        for role, text in (D.ROLE_NOTES if study == "S2" else D.ROLE_NOTES_S2B):
            notes.addWidget(label(f"<b style='color:{T.TEXT}'>{role}:</b> {text}", 12.5, colour=T.MUTED, wrap=True), 1)
        lay.addLayout(notes)

    def on_show(self):
        self.refresh()
