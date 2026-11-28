"""Export screen (placeholder of the shell; built in a later step of Section 12)."""

from ui.pages.base import Page
from ui.widgets.base import PageHeader


class ExportPage(Page):
    key = "export"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.lay.addWidget(PageHeader("STEP 6 OF 6", "Export"))
        self.lay.addStretch(1)
