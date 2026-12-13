"""Identity, academic context, AI assistance, registrations and licences (UI corrections B1 to B6).

The texts live in __about__.py (release item C1); this module only re-exports them under the names the renderers
use, so that every screen, report and exported file reads the one source.
"""

from __future__ import annotations

from __about__ import (AFFILIATION, AFFILIATION_LINE, AI_DISCLOSURE_STUDY2, AI_DISCLOSURE_STUDY2B,  # noqa: F401
                       AI_ROLES_STUDY2, AI_SOURCES, AUTHOR, CREDENTIAL, DIRECTED, INSTITUTION, LICENCES, NEW_STUDIES,
                       ORCID, ORCID_URL, REGISTRATIONS, STUDY1_LEAD)

ROLES = AI_ROLES_STUDY2
AI_DISCLOSURE = AI_DISCLOSURE_STUDY2
