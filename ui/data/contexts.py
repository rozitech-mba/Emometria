"""The six cultural contexts in the manuscript's order, with display names and flags."""

from run_experiment import CULTURES
from study2_config import CONTEXT_ORDER, COUNTRY_CODE, PROMPT_PREFIX

_DISPLAY = {
    "english": ("United States", "English", "USA", "usa"),
    "german": ("Germany", "German", "Germany", "germany"),
    "arabic": ("United Arab Emirates", "Arabic", "UAE", "uae"),
    "amharic": ("Ethiopia", "Amharic", "Ethiopia", "ethiopia"),
    "hindi": ("India", "Hindi", "India", "india"),
    "spanish": ("Mexico", "Spanish", "Mexico", "mexico"),
}

CONTEXTS = [
    {"key": k, "country": _DISPLAY[k][0], "language": _DISPLAY[k][1], "short": _DISPLAY[k][2],
     "flag": _DISPLAY[k][3], "prefix": PROMPT_PREFIX[k], "cc": COUNTRY_CODE[k],
     "country_in_prompt": CULTURES[k]["country"], "data_file": CULTURES[k]["file"]}
    for k in CONTEXT_ORDER
]
BY_KEY = {c["key"]: c for c in CONTEXTS}

STUDY1_CONDITIONS = {
    1: ("C1", "No context"),
    2: ("C2", "Country label"),
    3: ("C3", "Rich prompt"),
    4: ("C4", "Rich prompt, cited"),
}

STUDY2_CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
STUDY2_LABELS = {
    "s2a": ("S2-A", "Anchor"),
    "s2b": ("S2-B", "Matched base"),
    "s2x": ("S2-X", "Content only"),
    "s2l": ("S2-L", "Cues only"),
    "s2xl": ("S2-XL", "Content and cues"),
    "s2m": ("S2-M", "Mismatched content"),
    "s2h": ("S2-H", "Historical bridge"),
}

# Model folders of the Study 1 archive and their display names.
STUDY1_MODEL_NAMES = {
    "anthropic--claude-opus-4.6": "Claude Opus 4.6",
    "openai--gpt-4o": "GPT-4o",
    "google--gemini-3-flash-preview": "Gemini 3 Flash",
}


def model_display_name(folder: str) -> str:
    return STUDY1_MODEL_NAMES.get(folder, folder.replace("--", "/"))
