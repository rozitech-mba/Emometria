"""
Emometria — platform identity metadata.

Single source of truth for the platform's name, version, authorship, and
credits. Imported by the GUI About panel, the CLI banners, and the main window
title so these strings never drift out of sync. Edit them here and nowhere else.
"""

APP_NAME    = "Emometria"
VERSION     = "1.1.0-s2b1"
AUTHOR      = "Rozi Qzamil"
LICENSE     = "MIT"
REPOSITORY  = "https://github.com/rozitech-mba/emometria"

DESCRIPTION = (
    "A multi-model research platform for evaluating cultural-context effects "
    "on LLM emotion inference, built on the CuLEmo benchmark (Belay et al., 2025)."
)

NAME_MEANING = (
    "Emometria — from 'emotion' and the Greek -metria ('measurement') — "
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

# Convenience alias for packaging conventions
__version__ = VERSION

# One-line banner used by the CLI modules on startup.
BANNER = f"{APP_NAME} v{VERSION}"
