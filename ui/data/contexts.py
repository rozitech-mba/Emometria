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


# ---------------------------------------------------------------------------
# Order and names, the same everywhere (house standard version 4, Section 4; round 2, B1 to B5)
# ---------------------------------------------------------------------------
CONTEXT_KEYS = [c["key"] for c in CONTEXTS]            # USA, Germany, UAE, Ethiopia, India, Mexico
CONTEXT_SHORT = {c["key"]: c["short"] for c in CONTEXTS}
_ALIASES = {}
for _c in CONTEXTS:
    for _a in (_c["key"], _c["short"], _c["country"], _c["country_in_prompt"], _c["language"]):
        _ALIASES[str(_a).lower()] = _c["key"]


def ctx_key(x) -> str:
    """The context key of a key, a short name, a country name or the country named in the prompt."""
    return _ALIASES.get(str(x).lower(), str(x))


def ctx_short(x) -> str:
    """USA, Germany, UAE, Ethiopia, India, Mexico."""
    return CONTEXT_SHORT.get(ctx_key(x), str(x))


def ctx_rank(x) -> int:
    k = ctx_key(x)
    return CONTEXT_KEYS.index(k) if k in CONTEXT_KEYS else len(CONTEXT_KEYS)


def order_contexts(items):
    """Keys or names of contexts in the order of the house standard."""
    return sorted(items, key=ctx_rank)


STUDY1_MODEL_ORDER = ["anthropic--claude-opus-4.6", "openai--gpt-4o", "google--gemini-3-flash-preview"]
SHEET_MODEL = {"anthropic--claude-opus-4.6": "opus46", "openai--gpt-4o": "gpt4o",
               "google--gemini-3-flash-preview": "gem3flash"}


def model_rank(folder: str) -> int:
    return STUDY1_MODEL_ORDER.index(folder) if folder in STUDY1_MODEL_ORDER else len(STUDY1_MODEL_ORDER)


def order_models(folders):
    """anthropic/claude-opus-4.6, openai/gpt-4o, google/gemini-3-flash-preview; any other model after them."""
    return sorted(folders, key=lambda f: (model_rank(f), f))


def model_id(folder: str) -> str:
    """The provider identifier as sent (the folder name with "--" for "/")."""
    return folder.replace("--", "/", 1)


def sheet_model(folder: str) -> str:
    """A short model token for sheet and file names (designed so that no sheet name passes 31 characters)."""
    import re
    return SHEET_MODEL.get(folder) or re.sub(r"[^a-z0-9]", "", folder.split("--")[-1].lower())[:10]


COND_NAMES = {k: f"{code} {name}" for k, (code, name) in STUDY1_CONDITIONS.items()}
_COND_ALIASES = {
    "no context": 1, "country label": 2, "rich prompt": 3, "rich prompt (uncited)": 3, "rich prompt, cited": 4,
    "rich prompt (cited)": 4, "rich + cited": 4, "rich and cited": 4, "rich prompt and cited": 4,
}


def cond_number(label) -> int | None:
    """The condition number of a 1.0.0 label ("Rich prompt (uncited)", "Rich + cited", "C3", 3, ...)."""
    if isinstance(label, int):
        return label
    s = str(label).strip()
    import re
    m = re.match(r"^C?([1-4])\b", s)
    if m:
        return int(m.group(1))
    m = re.search(r"\(?\bC([1-4])\)?", s)
    if m:
        return int(m.group(1))
    return _COND_ALIASES.get(s.lower())


def cond_name(label) -> str:
    """C1 No context; C2 Country label; C3 Rich prompt; C4 Rich prompt, cited (one name each, everywhere)."""
    k = cond_number(label)
    return COND_NAMES.get(k, str(label))


STEP_NAMES = {(1, 2): "C2 minus C1", (2, 3): "C3 minus C2", (3, 4): "C4 minus C3", (1, 3): "C3 minus C1"}


def step_name(a: int, b: int) -> str:
    return STEP_NAMES.get((a, b), f"C{b} minus C{a}")


def contrast_name(label) -> str:
    """A 1.0.0 contrast label ("No context -> Country label", "C1->C2", ...) as "C2 minus C1"."""
    import re
    s = str(label)
    nums = [int(x) for x in re.findall(r"C([1-4])", s)]
    if len(nums) < 2:
        parts = re.split(r"\s*(?:->|→|to)\s*", s)
        nums = [cond_number(x) for x in parts if cond_number(x)]
    if len(nums) >= 2:
        return step_name(nums[0], nums[1])
    return s
