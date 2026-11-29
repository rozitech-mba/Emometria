"""Study 2 screen, step 5 (specification Section 6.5; Study2 mock-up). Read only: Study 2 runs are
started from the command line, never from the interface."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QWidget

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


class Study2Page(Page):
    key = "study2"
    root = None   # application folder; tests point it at a fixture folder

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.lay.addWidget(PageHeader("STEP 5 OF 6", "Study 2: taking the prompt apart",
                                      "One fixed wrapper. Cultural content and label cues are added separately and "
                                      "together."))
        self.tiles_row = hbox(spacing=14)
        self.lay.addLayout(self.tiles_row)
        self.lay.addWidget(self._conditions())
        bottom = hbox(spacing=18)
        self.questions = Band(padding=(20, 18, 20, 20), spacing=12, small=True)
        self.questions.setObjectName("study2_questions")
        bottom.addWidget(self.questions, 4, Qt.AlignTop)
        self.models_card = Card(padding=(20, 18, 20, 20), spacing=12)
        self.models_card.setObjectName("study2_models")
        bottom.addWidget(self.models_card, 6, Qt.AlignTop)
        self.lay.addLayout(bottom)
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
                row_box.setFixedHeight(56 if part == "Content" else 24)   # H6, E3: three lines fit, rows align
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

    def refresh(self):
        from ui.data import APP_DIR
        root = self.root or APP_DIR
        st = D.status(root)
        self.state.study2_state = st["rail"]          # the same reading as the rail's (E4)
        clear_layout(self.tiles_row)
        tiles = (("CODE FROZEN", st["freeze"], "mono"), ("REGISTERED BEFORE THE RUN", st["registration"], "sans"),
                 ("RESEARCH RUN", st["run"], "sans"))
        first_open = next((i for i, (_, v, _) in enumerate(tiles) if not v["ok"]), None)
        for i, (cap, value, kind) in enumerate(tiles, start=1):
            c = Card(padding=(18, 14, 18, 14), spacing=0)
            c.setObjectName(f"study2_tile_{i}")
            row = hbox(spacing=14)
            state = "done" if value["ok"] else ("next" if first_open == i - 1 else "todo")
            row.addWidget(NumberBox(i, state))
            col = vbox(spacing=2)
            col.addWidget(caps(cap))
            v = label(value["value"], 14, kind=kind if value["ok"] else "sans", wrap=True, name=f"study2_tile_{i}_value")
            col.addWidget(v)
            row.addLayout(col, 1)
            c.lay.addLayout(row)
            self.tiles_row.addWidget(c, 1)
        self._questions(D.analysis_exists(root))
        self._models(st, root)
        self.footer.setText(D.footer(st))

    def _questions(self, answered):
        clear_layout(self.questions.lay)
        self.questions.lay.addWidget(serif(D.FAMILY_TITLE, 21, T.WHITE))
        self.questions.lay.addWidget(label(D.FAMILY_SCOPE, 12.5, colour=T.ON_INK_TEXT, wrap=True,
                                           name="study2_family_scope"))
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
        note = ("The answers are on the Results screen, Study 2, each with its interval for every country and model."
                if answered else "Answers appear here after the run, each with its interval, for every country and "
                                 "model.") + f" {D.FAMILY_SOURCE}."
        self.questions.lay.addWidget(label(note, 12.5, colour=T.ON_INK_FAINT, wrap=True))

    def open_results(self):
        self.state.navigate.emit("results")
        win = self.window()
        page = getattr(win, "pages", {}).get("results")
        if page is not None:
            page.pick_source("study2")

    def _models(self, st, root):
        lay = self.models_card.lay
        clear_layout(lay)
        head = hbox(spacing=8)
        head.addWidget(serif("Four models, three roles", 21), 1)
        total = D.total_ceiling(root)
        head.addWidget(label(f"Spending ceiling in total: {money(total)}" if total else
                             "Ceilings not set yet (docs/STUDY2_FREEZE.md)", 12.5, colour=T.MUTED,
                             name="study2_total_ceiling"))
        lay.addLayout(head)
        rows = D.models(root)
        started = st["progress"]["started"]
        # C2: column headers
        hdr = hbox(spacing=12, margins=(12, 0, 12, 0))
        for text, stretch, width, align in (("role", 0, 118, Qt.AlignLeft), ("model", 3, 0, Qt.AlignLeft),
                                            ("decoding", 2, 0, Qt.AlignLeft), ("planned calls", 1, 0, Qt.AlignRight),
                                            ("spent of ceiling" if started else "ceiling", 1, 0, Qt.AlignRight)):
            h = label(text, 11.5, 600, T.MUTED, align=align | Qt.AlignVCenter,
                      name=f"study2_col_{text.split()[-1]}")
            if width:
                h.setFixedWidth(width)
            hdr.addWidget(h, stretch)
        lay.addLayout(hdr)
        for m in rows:
            f = QFrame()
            f.setObjectName("rowTint")
            f.setAttribute(Qt.WA_StyledBackground, True)
            r = hbox(f, 12, (12, 10, 12, 10))
            bg, fg, line = ROLE.get(m["role"], (T.WHITE, T.TEXT, T.LINE))
            chip = Chip(m["role"], bg, fg, 11.5, outline=line)
            chip.setFixedWidth(118)
            r.addWidget(chip)
            ident = label(m["id"], 12.5, kind="mono", name=f"study2_model_{m['id'].replace('/', '_')}")
            ident.setMinimumWidth(ident.sizeHint().width())     # H6: an identifier never breaks
            r.addWidget(ident, 3)
            r.addWidget(label(m["decoding"], 12.5, colour=T.MUTED, wrap=True), 2)
            r.addWidget(label(f"{m['calls']:,}" if m["calls"] else "n/a", 12.5, kind="mono",
                              align=Qt.AlignRight | Qt.AlignVCenter), 1)
            ceiling = money(m["ceiling"]) if m["ceiling"] is not None else "not set"
            text = ceiling if not started else f"{money(m['spent'] or 0.0)} of {ceiling}"
            r.addWidget(label(text, 12.5, 500, T.INK, kind="mono", align=Qt.AlignRight | Qt.AlignVCenter), 1)
            f.setAccessibleName(f"{m['role']}, {m['id']}, {m['decoding']}, {m['calls']} calls, ceiling {ceiling}")
            lay.addWidget(f)
        notes = hbox(spacing=18)
        for role, text in D.ROLE_NOTES:
            notes.addWidget(label(f"<b style='color:{T.TEXT}'>{role}:</b> {text}", 12.5, colour=T.MUTED, wrap=True), 1)
        lay.addLayout(notes)

    def on_show(self):
        self.refresh()
