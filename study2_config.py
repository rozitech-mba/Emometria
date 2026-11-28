"""
Emometria, Study 2 configuration.

Fixed design constants of Study 2 (docs/STUDY2_PROTOCOL.md, Mission Section 4)
and the per-model decoding and price table. MODELS is empty until Checkpoint 1:
the PI names the two models (and the continuity model, if any), and the table
is frozen in docs/STUDY2_FREEZE.md at tag v1.1.0-rc1. It is never changed
during a run.
"""

STUDY_IDS = ("S2-PILOT", "S2-2026")
PILOT_STUDY_ID = "S2-PILOT"
RESEARCH_STUDY_ID = "S2-2026"

# Condition codes (protocol Section 3.3). Order is the presentation order in
# reports; the call order within an item is shuffled (interleaving).
CONDITION_CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")
REPLICATE_2_CODES = ("s2b", "s2x", "s2l", "s2xl")
REPLICATE_1_ONLY_CODES = ("s2a", "s2m", "s2h")

# S2-M donor rotation (protocol 1.1 Section 3.3), fixed before any result is seen:
# each cue context receives the approved cue-free content of the next one in the
# order Germany, UAE, Ethiopia, India, Mexico, and Mexico receives the German content.
S2M_DONOR = {
    "german": "arabic",
    "arabic": "amharic",
    "amharic": "hindi",
    "hindi": "spanish",
    "spanish": "german",
}

# Culture keys in the manuscript's context order, with prompt prefixes and
# sentence-id country codes.
CONTEXT_ORDER = ("english", "german", "arabic", "amharic", "hindi", "spanish")
PROMPT_PREFIX = {
    "english": "usa",
    "german": "germany",
    "arabic": "uae",
    "amharic": "ethiopia",
    "hindi": "india",
    "spanish": "mexico",
}
COUNTRY_CODE = {
    "english": "US",
    "german": "DE",
    "arabic": "AE",
    "amharic": "ET",
    "hindi": "IN",
    "spanish": "MX",
}

# Runner behaviour (Mission Section 4 items 13, 14, 19).
CHECKPOINT_EVERY = 25
MAX_ATTEMPTS = 3
PAUSE_CONSECUTIVE_TRANSPORT_FAILURES = 5
PAUSE_INVALID_WINDOW = 50
PAUSE_INVALID_RATE = 0.10
PAUSE_COST_FRACTION = 0.90
# Pilot stop rules (Mission Section 7 item 1).
PILOT_CONSECUTIVE_TRANSPORT_FAILURES = 3
PILOT_COST_PER_CALL_RATIO = 1.5

# Offline token estimate for providers without a free counter: characters / 4.
CHARS_PER_TOKEN_ESTIMATE = 4

# Per-model table, keyed by the provider model id. Filled at Checkpoint 1.
# Schema of one entry:
#   "provider": "anthropic" | "openrouter",
#   "decoding": {"temperature": 0, "max_tokens": <int>, "extra": {<provider body fields>},
#                "anthropic_version": "2023-06-01"},   # optional, Anthropic only; temperature None omits it
#   "prices_usd_per_m": {"input": f, "output": f, "cache_write": f, "cache_read": f},
#   "estimated_cost_per_call_usd": f or None,   # from the CP1 cost table, for the pilot stop rule
#   "role": "primary" | "continuity",
#   "notes": "<reasoning control, output-limit semantics>",
MODELS: dict = {}
