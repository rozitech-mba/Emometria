"""Study 2: taking the prompt apart screen (placeholder of the shell; built in a later step of Section 12)."""

from ui.pages.base import Page
from ui.widgets.base import PageHeader


class Study2Page(Page):
    key = "study2"

    def __init__(self, app_state, parent=None):
        super().__init__(app_state, parent)
        self.lay.addWidget(PageHeader("STEP 5 OF 6", "Study 2: taking the prompt apart"))
        self.lay.addStretch(1)
