"""About screen (specification Section 6.7; About mock-up). All text from __about__.py and CITATION.cff."""

from __future__ import annotations

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QDesktopServices, QGuiApplication

import __about__ as A
from ui import settings as S, tokens as T
from ui.data import about as D
from ui.pages.base import Page
from ui.widgets.base import Band, Card, RoundedPixmap, button, caps, hairline, hbox, label, serif, vbox


def caps_accent(text):
    return label(text, T.SIZE_CAPS, 600, T.ACCENT_TEXT_ON_WHITE, letter_spacing=1.2)


def quote_box(text: str, name: str):
    """Grey box with selectable text (the citation)."""
    from PySide6.QtWidgets import QFrame
    box = QFrame()
    box.setObjectName("quote")
    box.setAttribute(Qt.WA_StyledBackground, True)
    lay = vbox(box, 0, (14, 12, 14, 12))
    lay.addWidget(label(text, 14, wrap=True, selectable=True, name=name))
    return box


class AboutPage(Page):
    key = "about"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        # Band
        band = Band(padding=(34, 32, 34, 32), spacing=30)
        row = hbox(spacing=30)
        band.lay.addLayout(row)
        row.addWidget(RoundedPixmap(132, 30, 112), 0, Qt.AlignVCenter)
        col = vbox(spacing=10)
        top = hbox(spacing=14)
        top.addWidget(serif(A.APP_NAME, 48, T.WHITE), 0, Qt.AlignBaseline)
        top.addWidget(label(f"Version {A.VERSION}", 14, 400, T.ACCENT_ON_DARK, kind="mono"), 0, Qt.AlignBaseline)
        top.addStretch(1)
        col.addLayout(top)
        desc = label(D.no_dashes(A.DESCRIPTION), 16, colour=T.ON_INK_TEXT, wrap=True, name="about_description")
        col.addWidget(desc)
        nm = D.name_meaning()
        meaning = hbox(spacing=10)
        meaning.addWidget(serif(nm["first"], 18, T.WHITE))
        meaning.addWidget(label("+", 14, colour=T.ON_INK_MUTED))
        meaning.addWidget(serif(nm["second"], 18, T.WHITE))
        meaning.addWidget(label(f'Greek for "{nm["meaning"]}": {nm["purpose"]}', 14, colour=T.ON_INK_MUTED, wrap=True,
                                name="about_name_meaning"), 1)
        col.addLayout(meaning)
        row.addLayout(col, 1)
        self.lay.addWidget(band)
        # At a glance
        self.glance_row = hbox(spacing=14)
        self.lay.addLayout(self.glance_row)
        self.glance = []
        for _ in range(4):
            c = Card(padding=(18, 14, 18, 14), spacing=2)
            fig = serif("", 30)
            cap = label("", 13, colour=T.MUTED)
            c.lay.addWidget(fig)
            c.lay.addWidget(cap)
            self.glance.append((fig, cap))
            self.glance_row.addWidget(c, 1)
        # Two columns
        cols = hbox(spacing=18)
        left = Card(padding=(24, 20, 24, 22), spacing=16)
        a = vbox(spacing=6)
        a.addWidget(caps_accent("AUTHORSHIP"))
        a.addWidget(serif(A.AUTHOR, 24))
        a.addWidget(label(A.AUTHORSHIP, 14.5, wrap=True, name="about_authorship"))
        left.lay.addLayout(a)
        left.lay.addWidget(hairline())
        ac = D.academic_context()
        b = vbox(spacing=6)
        b.addWidget(caps_accent("ACADEMIC CONTEXT"))
        b.addWidget(label(ac["lead"], 14.5, wrap=True))
        b.addWidget(serif(f'"{ac["title"]}"', 16, wrap=True))
        b.addWidget(label(ac["institution"], 14, colour=T.MUTED, wrap=True, name="about_academic"))
        left.lay.addLayout(b)
        left.lay.addWidget(hairline())
        c = vbox(spacing=6)
        c.addWidget(caps_accent("AI-ASSISTED DEVELOPMENT"))
        c.addWidget(label(A.AI_NOTE, 14, wrap=True, name="about_ai_note"))
        left.lay.addLayout(c)
        left.lay.addStretch(1)
        cols.addWidget(left, 6)
        right = vbox(spacing=14)
        bench = Card(padding=(22, 18, 22, 18), spacing=6)
        bench.lay.addWidget(caps_accent("BENCHMARK CREDIT"))
        bench.lay.addWidget(label(f"{A.BENCHMARK_CREDIT} Scenario texts keep their original terms (DATA_NOTICE.md).",
                                  14.5, wrap=True, name="about_benchmark"))
        right.addWidget(bench)
        lic = Card(padding=(22, 18, 22, 18), spacing=12)
        lr = hbox(spacing=28)
        l1 = vbox(spacing=3)
        l1.addWidget(caps_accent("LICENCE"))
        l1.addWidget(label(A.LICENSE, 15, 600, T.INK, name="about_licence"))
        lr.addLayout(l1)
        l2 = vbox(spacing=3)
        l2.addWidget(caps_accent("REPOSITORY"))
        repo = label(f'<a href="{A.REPOSITORY}" style="color:{T.PRIMARY};">{A.REPOSITORY.replace("https://", "")}</a>',
                     13.5, kind="mono", name="about_repository")
        repo.setOpenExternalLinks(True)
        repo.setTextInteractionFlags(Qt.TextBrowserInteraction)
        l2.addWidget(repo)
        lr.addLayout(l2, 1)
        lic.lay.addLayout(lr)
        right.addWidget(lic)
        cite = Card(padding=(22, 18, 22, 20), spacing=10)
        cite.lay.addWidget(caps_accent("HOW TO CITE"))
        cite.lay.addWidget(quote_box(D.citation(), "about_citation"))
        br = hbox(spacing=10)
        copy = button("Copy citation", "solid", name="about_copy_citation")
        copy.clicked.connect(self.copy_citation)
        br.addWidget(copy)
        openr = button("Open repository", "outline", icon="external", name="about_open_repository")
        openr.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(A.REPOSITORY)))
        br.addWidget(openr)
        br.addStretch(1)
        cite.lay.addLayout(br)
        self.copied = label("", 12.5, colour=T.MUTED)
        cite.lay.addWidget(self.copied)
        right.addWidget(cite)
        right.addStretch(1)
        cols.addLayout(right, 5)
        self.lay.addLayout(cols)
        self.lay.addStretch(1)
        self.refresh()

    def copy_citation(self):
        QGuiApplication.clipboard().setText(D.citation())
        self.copied.setText("The citation is on the clipboard.")

    def refresh(self):
        for (fig, cap), (value, text) in zip(self.glance, D.glance(S.get(S.RESULTS_DIR), S.get(S.DATA_DIR))):
            fig.setText(value)
            cap.setText(text)

    def on_show(self):
        self.refresh()
