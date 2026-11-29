"""Identity, academic context, AI assistance, registrations and licences (UI corrections B1 to B6).

The texts follow the house standard, version 3, Section 7 (Identity and citation),
and the Study 2 registration. They live here because __about__.py is outside the
files this package may change; UI_MERGE_NOTES.md records that they move into
__about__.py at the merge.
"""

from __future__ import annotations

AUTHOR = "Rozi Qzamil"
AFFILIATION = "Independent Researcher, Cascais, Portugal"
ORCID = "0009-0008-0747-8660"
ORCID_URL = f"https://orcid.org/{ORCID}"
AFFILIATION_LINE = f"{AFFILIATION}. ORCID {ORCID}"
# House standard Section 7, in the words of the degree certificate.
CREDENTIAL = ("MBA in Artificial Intelligence, awarded with Distinction (University of Cumbria, delivered with "
              "Robert Kennedy College, 2026)")
DIRECTED = f"Research conceived, designed and directed by {AUTHOR}."

# B2: the distinction belongs to the degree and its dissertation, which is Study 1 (house standard Section 7).
STUDY1_LEAD = "Study 1 is the experiment of the author's MBA dissertation (degree awarded with Distinction)"
INSTITUTION = "University of Cumbria, delivered with Robert Kennedy College, 2026"
NEW_STUDIES = "Study 2 and Study 2b are new preregistered studies."

# B3: the AI assistance in the wording of the registration, unchanged.
AI_SOURCE = "docs/STUDY2_PREREGISTRATION.md (branch study2), Section 3 (Disclosures), line 27"
AI_DISCLOSURE = (
    "The advisor and the development agent are AI systems (Anthropic Claude models); Codex is an OpenAI system. "
    "Three of the four models under test (claude-sonnet-4-6, anthropic/claude-opus-4.6, claude-sonnet-5-5) belong to "
    "the same provider family as the advisor and the development agent. Every decision recorded as the "
    "investigator's was taken by the investigator."
)

# H7: the registration's own description of the three roles, so that the paragraph can be read alone.
ROLES_SOURCE = "docs/STUDY2_PREREGISTRATION.md (branch study2), Section 3 (Disclosures), line 21"
ROLES = (
    "The sentence partition was proposed by an automatic detector and the development agent and decided by the "
    "investigator at Checkpoint 1. Two blind codings were made, each without knowledge of the automatic proposal "
    "and of the other coding: one by a model-assisted advisor, on its own segmentation of 221 units, before any "
    "proposal existed; one by Codex, from the unit list, under the definitions of protocol version 1.1."
)

# B4
REGISTRATIONS = (
    ("Study 2", "https://doi.org/10.17605/OSF.IO/HETK3"),
    ("Study 2b", "https://doi.org/10.17605/OSF.IO/NXRA9"),
)

# B6: confirmed by the PI on 29 November 2026 (house standard Section 7), plus the bundled fonts.
LICENCES = (
    ("Code", "MIT"),
    ("Registration texts and presentations", "CC BY 4.0"),
    ("Bundled fonts (Inter, Source Serif 4, JetBrains Mono)", "SIL Open Font License 1.1"),
    ("CuLEmo scenario texts", "under their original terms, credited to Belay et al. (2025)"),
)
