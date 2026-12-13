"""About screen (specification Section 6.7; About mock-up).

Text from __about__.py and CITATION.cff (house standard Section 7, UI corrections B1 to B7, release item C1).
"""

from __future__ import annotations

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QGridLayout, QWidget

import __about__ as A
from ui import settings as S, tokens as T
from ui.data import about as D, identity as I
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
        top.addWidget(label(f"Version {A.VERSION}", 14, 400, T.ACCENT_ON_DARK, kind="mono", name="about_version"), 0,
                      Qt.AlignBaseline)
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
        for i in range(4):
            c = Card(padding=(18, 14, 18, 14), spacing=2)
            fig = serif("", 30)
            fig.setObjectName(f"about_glance_{i}")
            cap = label("", 13, colour=T.MUTED)
            link = label(f'<a href="#" style="color:{T.PRIMARY};">Choose the folder</a>', 13,
                         name=f"about_glance_link_{i}")
            link.setTextInteractionFlags(Qt.TextBrowserInteraction)
            link.linkActivated.connect(lambda _h, k=i: self.choose_folder(k))
            link.setVisible(False)
            c.lay.addWidget(fig)
            c.lay.addWidget(cap)
            c.lay.addWidget(link)
            self.glance.append((fig, cap, link))
            self.glance_row.addWidget(c, 1)
        # Two columns
        cols = hbox(spacing=18)
        left = Card(padding=(24, 20, 24, 22), spacing=16)
        a = vbox(spacing=6)
        a.addWidget(caps_accent("AUTHORSHIP"))
        a.addWidget(serif(I.AUTHOR, 24))
        orcid = label(f'{I.AFFILIATION}. ORCID <a href="{I.ORCID_URL}" style="color:{T.PRIMARY};">{I.ORCID}</a>',
                      14, colour=T.MUTED, wrap=True, name="about_affiliation")
        orcid.setOpenExternalLinks(True)
        orcid.setTextInteractionFlags(Qt.TextBrowserInteraction)
        a.addWidget(orcid)
        a.addWidget(label(I.CREDENTIAL, 14, wrap=True, name="about_credential"))
        a.addWidget(label(I.DIRECTED, 14.5, wrap=True, name="about_authorship"))
        left.lay.addLayout(a)
        left.lay.addWidget(hairline())
        ac = D.academic_context()
        b = vbox(spacing=6)
        b.addWidget(caps_accent("ACADEMIC CONTEXT"))
        b.addWidget(label(I.STUDY1_LEAD + ":", 14.5, wrap=True, name="about_study1_lead"))
        b.addWidget(serif(f'"{ac["title"]}"', 16, wrap=True))
        b.addWidget(label(I.INSTITUTION, 14, colour=T.MUTED, wrap=True, name="about_academic"))
        b.addWidget(label(I.NEW_STUDIES, 14.5, wrap=True, name="about_new_studies"))
        left.lay.addLayout(b)
        left.lay.addWidget(hairline())
        c = vbox(spacing=6)
        c.addWidget(caps_accent("AI ASSISTANCE"))
        c.addWidget(label("Study 2", 13, 600, T.INK))
        c.addWidget(label(I.ROLES, 14, wrap=True, name="about_ai_roles"))
        c.addWidget(label(I.AI_DISCLOSURE_STUDY2, 14, wrap=True, name="about_ai_note"))
        c.addWidget(label("Study 2b", 13, 600, T.INK))
        c.addWidget(label(I.AI_DISCLOSURE_STUDY2B, 14, wrap=True, name="about_ai_note_2b"))
        src = "; ".join(f"{study}: {path}, Section 3 (Disclosures), line{'s' if len(lines) > 1 else ''} "
                        f"{' and '.join(str(n) for n in lines)}" for study, path, lines in I.AI_SOURCES)
        c.addWidget(label(f"In the words of the registrations ({src}); the first Study 2 paragraph is the opening of "
                          "its line.", 12.5, colour=T.MUTED, wrap=True, name="about_ai_source"))
        left.lay.addLayout(c)
        cols.addWidget(left, 6, Qt.AlignTop)        # H7: cards take the height of their content
        right = vbox(spacing=14)
        bench = Card(padding=(22, 18, 22, 18), spacing=6)
        bench.lay.addWidget(caps_accent("BENCHMARK CREDIT"))
        bench.lay.addWidget(label(f"{A.BENCHMARK_CREDIT} Scenario texts keep their original terms (DATA_NOTICE.md).",
                                  14.5, wrap=True, name="about_benchmark"))
        right.addWidget(bench)
        reg = Card(padding=(22, 18, 22, 18), spacing=8)
        reg.setObjectName("about_registrations")
        reg.lay.addWidget(caps_accent("REGISTRATIONS"))
        rg = QGridLayout()                       # H7: two columns, so the two DOI lines start at one position
        rg.setHorizontalSpacing(14)
        rg.setVerticalSpacing(6)
        for i, (study, url) in enumerate(I.REGISTRATIONS):
            rg.addWidget(label(study, 14.5, 600, T.INK), i, 0)
            link = label(f'<a href="{url}" style="color:{T.PRIMARY};">{url}</a>', 13.5, kind="mono",
                         name=f"about_registration_{study.replace(' ', '_').lower()}")
            link.setOpenExternalLinks(True)
            link.setTextInteractionFlags(Qt.TextBrowserInteraction)
            rg.addWidget(link, i, 1)
        rg.setColumnStretch(1, 1)
        reg.lay.addLayout(rg)
        right.addWidget(reg)
        lic = Card(padding=(22, 18, 22, 18), spacing=12)
        lic.lay.addWidget(caps_accent("LICENCE"))
        lg = vbox(spacing=6)
        for what, terms in I.LICENCES:
            r = hbox(spacing=12)
            r.addWidget(label(what, 14, colour=T.MUTED, wrap=True), 3, Qt.AlignTop)
            r.addWidget(label(terms, 14, 600, T.INK, wrap=True), 2, Qt.AlignTop)
            lg.addLayout(r)
        holder = QWidget()
        holder.setObjectName("about_licence")
        holder.setLayout(lg)
        lic.lay.addWidget(holder)
        lic.lay.addWidget(hairline())
        lr = hbox(spacing=28)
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
        cols.setAlignment(right, Qt.AlignTop)
        self.lay.addLayout(cols)
        self.lay.addStretch(1)
        self.refresh()

    def copy_citation(self):
        QGuiApplication.clipboard().setText(D.citation())
        self.copied.setText("The citation is on the clipboard.")

    def refresh(self):
        for (fig, cap, link), (value, text, missing) in zip(self.glance,
                                                             D.glance(S.get(S.RESULTS_DIR), S.get(S.DATA_DIR))):
            fig.setText(value)
            cap.setText(text)
            link.setVisible(missing)

    def choose_folder(self, index: int):
        """B7: the link under a missing tile chooses the folder (the archive, or the scenario data)."""
        from PySide6.QtWidgets import QFileDialog
        key, title = ((S.DATA_DIR, "Choose the folder of the scenario files") if index == 1 else
                      (S.RESULTS_DIR, "Choose the folder of the Study 1 archive"))
        d = QFileDialog.getExistingDirectory(self, title, str(S.get(key)))
        if d:
            S.set(key, d)
            self.state.settings_changed.emit()
            self.refresh()

    def on_show(self):
        self.refresh()
