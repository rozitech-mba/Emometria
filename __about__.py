"""
Emometria: platform identity metadata.

Single source of truth for the platform's name, version, authorship, academic
context, AI disclosure, registrations, licences and credits. Imported by the
About screen, the reports, the exported bundle, the CLI banners and the main
window title, so these strings never drift out of sync. Edit them here and
nowhere else. The software DOI, once it exists, is set in one place: the doi
field of CITATION.cff, which the citation of the interface reads.
"""

APP_NAME    = "Emometria"
VERSION     = "1.1.0"
AUTHOR      = "Rozi Qzamil"
LICENSE     = "MIT"
REPOSITORY  = "https://github.com/rozitech-mba/emometria"

DESCRIPTION = (
    "A multi-model research platform for evaluating cultural-context effects "
    "on LLM emotion inference, built on the CuLEmo benchmark (Belay et al., 2025)."
)

NAME_MEANING = (
    "Emometria, from 'emotion' and the Greek -metria ('measurement'), "
    "reflecting the platform's purpose: the systematic measurement of emotion "
    "inference across cultural contexts."
)

AUTHORSHIP = (
    "Conceived, designed, architected, implemented, and operated by Rozi Qzamil."
)

ACADEMIC_CONTEXT = (
    "Developed in support of the MBA dissertation 'Does Richer Cultural Context "
    "Improve AI Emotion Inference? A Multi-Model, Four-Level Comparison of "
    "Cultural Contextualisation Depth' (University of Cumbria / Robert Kennedy "
    "College, 2026)."
)

BENCHMARK_CREDIT = "Built on the CuLEmo benchmark (Belay et al., 2025)."

AI_NOTE = (
    "Built using contemporary AI-assisted software-engineering tools, consistent "
    "with current professional engineering practice. All research design, "
    "methodological decisions, statistical analysis, and interpretation are the "
    "author's own."
)

# ---------------------------------------------------------------------------
# Identity and citation (house standard, Section 7; UI corrections B1 to B6; release item C1)
# ---------------------------------------------------------------------------
AFFILIATION = "Independent Researcher, Cascais, Portugal"
ORCID = "0009-0008-0747-8660"
ORCID_URL = f"https://orcid.org/{ORCID}"
AFFILIATION_LINE = f"{AFFILIATION}. ORCID {ORCID}"
# In the words of the degree certificate.
CREDENTIAL = ("MBA in Artificial Intelligence, awarded with Distinction (University of Cumbria, delivered with "
              "Robert Kennedy College, 2026)")
DIRECTED = f"Research conceived, designed and directed by {AUTHOR}."

# The distinction belongs to the degree and its dissertation, which is Study 1.
STUDY1_LEAD = "Study 1 is the experiment of the author's MBA dissertation (degree awarded with Distinction)"
INSTITUTION = "University of Cumbria, delivered with Robert Kennedy College, 2026"
NEW_STUDIES = "Study 2 and Study 2b are new preregistered studies."

# AI assistance, in the wording of the two registrations, unchanged (Markdown code marks removed).
AI_ROLES_STUDY2 = (
    "The sentence partition was proposed by an automatic detector and the development agent and decided by the "
    "investigator at Checkpoint 1. Two blind codings were made, each without knowledge of the automatic proposal "
    "and of the other coding: one by a model-assisted advisor, on its own segmentation of 221 units, before any "
    "proposal existed; one by Codex, from the unit list, under the definitions of protocol version 1.1."
)
AI_DISCLOSURE_STUDY2 = (
    "The advisor and the development agent are AI systems (Anthropic Claude models); Codex is an OpenAI system. "
    "Three of the four models under test (claude-sonnet-4-6, anthropic/claude-opus-4.6, claude-sonnet-5-5) belong to "
    "the same provider family as the advisor and the development agent. Every decision recorded as the "
    "investigator's was taken by the investigator."
)
AI_DISCLOSURE_STUDY2B = (
    "The code changes, the pilots and this text were prepared by the development agent of Study 2b, Claude Opus 5.5 "
    "(model identifier claude-opus-5-5) in Claude Code, under the instructions of the investigator, who decides and "
    "registers; claude-opus-5-5 is the Anthropic replacement model of this study (not run, because the first choice "
    "passed). The design, including the choice to test claude-fable-5-2, was prepared with a model-assisted advisor "
    "whose session is configured for the identifier claude-fable-5-2, the Anthropic model under test; the serving "
    "model of such a session can differ from the configured identifier. The model was selected by the rule of "
    "protocol Section 3.1, and outcomes are scored automatically against fixed gold labels. For Study 2 the "
    "partition was also blind-coded by Codex (OpenAI). No AI system saw a CuLEmo response of a Study 2b model "
    "before registration; pilot responses are to synthetic scenarios only."
)
# (study, registration text, Section 3 (Disclosures) line of each paragraph above)
AI_SOURCES = (
    ("Study 2", "docs/STUDY2_PREREGISTRATION.md", (21, 27)),
    ("Study 2b", "docs/STUDY2B_PREREGISTRATION.md", (28,)),
)

REGISTRATIONS = (
    ("Study 2", "https://doi.org/10.17605/OSF.IO/HETK3"),
    ("Study 2b", "https://doi.org/10.17605/OSF.IO/NXRA9"),
)

# Confirmed by the PI on 29 November 2026 (house standard Section 7), plus the bundled fonts.
LICENCES = (
    ("Code", "MIT"),
    ("Registration texts and presentations", "CC BY 4.0"),
    ("Bundled fonts (Inter, Source Serif 4, JetBrains Mono)", "SIL Open Font License 1.1"),
    ("CuLEmo scenario texts", "under their original terms, credited to Belay et al. (2025)"),
)

# Convenience alias for packaging conventions
__version__ = VERSION

# One-line banner used by the CLI modules on startup.
BANNER = f"{APP_NAME} v{VERSION}"
