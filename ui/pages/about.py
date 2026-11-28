"""About Emometria screen (placeholder of the shell; built in a later step of Section 12)."""

from ui.pages.base import Page
from ui.widgets.base import PageHeader


class AboutPage(Page):
    key = "about"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.lay.addWidget(PageHeader("", "About Emometria"))
        self.lay.addStretch(1)
