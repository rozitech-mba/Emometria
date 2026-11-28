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

# Per-model table, keyed by the provider model id (CP1 reply Section 5; protocol 1.2 Sections 3.5, 3.6).
# Frozen in docs/STUDY2_FREEZE.md at tag v1.1.0-rc1 and never changed during a run.
#   "provider": "anthropic" | "openrouter"
#   "role": "confirmatory" | "generalisation" | "continuity"
#   "decoding": {"temperature": 0 or None (None = provider default, no sampling parameter sent),
#                "max_tokens": <int>, "extra": {<provider body fields>}, "anthropic_version": <header> (optional)}
#   "prices_usd_per_m": {"input", "output", "cache_write", "cache_read"}, list prices, source in "price_source"
#   "estimated_cost_per_call_usd": from the CP1 cost table (pilot stop rule: 1.5 x)
#   "budget_ceiling_usd": set at CP2 (measured expected cost x 1.15), None before
#   "reserve_for": the model a reserve replaces under the rule in STUDY2_FREEZE.md
OPENROUTER_PRICES = "OpenRouter public model list, 28 November 2026 (docs/gate_b/openrouter_models_2026-11-28.json)"
ANTHROPIC_PRICES = "Claude API model reference (cached 3 November 2026); cache write = 1.25 x input (5-minute TTL)"

MODELS: dict = {
    "claude-sonnet-4-6": {
        "provider": "anthropic", "role": "confirmatory",
        "decoding": {"temperature": 0, "max_tokens": 16, "extra": {}, "anthropic_version": "2023-06-01"},
        "prices_usd_per_m": {"input": 3.00, "output": 15.00, "cache_write": 3.75, "cache_read": 0.30},
        "price_source": ANTHROPIC_PRICES,
        "notes": "thinking parameter omitted (thinking off); temperature 0 needs anthropic-version 2023-06-01",
        "estimated_cost_per_call_usd": 0.002262, "budget_ceiling_usd": None,
    },
    "google/gemini-4-neon": {
        "provider": "openrouter", "role": "confirmatory",
        "decoding": {"temperature": 0, "max_tokens": 16, "extra": {"reasoning": {"effort": "none"}}},
        "prices_usd_per_m": {"input": 3.00, "output": 15.00, "cache_write": 0.0833, "cache_read": 0.15},
        "price_source": OPENROUTER_PRICES,
        "notes": "reasoning effort none; kept only if every pilot call bills zero reasoning tokens and returns a label",
        "estimated_cost_per_call_usd": 0.002824, "budget_ceiling_usd": None,
    },
    "google/gemini-4-hydrogen": {
        "provider": "openrouter", "role": "confirmatory", "reserve_for": "google/gemini-4-neon",
        "decoding": {"temperature": 0, "max_tokens": 16, "extra": {"reasoning": {"effort": "none"}}},
        "prices_usd_per_m": {"input": 1.50, "output": 7.50, "cache_write": 0.0833, "cache_read": 0.075},
        "price_source": OPENROUTER_PRICES,
        "notes": "reserve for Gemini 4 Neon (replacement rule 1 in STUDY2_FREEZE.md); same settings",
        "estimated_cost_per_call_usd": 0.001412, "budget_ceiling_usd": None,
    },
    "anthropic/claude-opus-4.6": {
        "provider": "openrouter", "role": "continuity",
        "decoding": {"temperature": 0, "max_tokens": 16, "extra": {}},
        "prices_usd_per_m": {"input": 5.00, "output": 25.00, "cache_write": 6.25, "cache_read": 0.50},
        "price_source": OPENROUTER_PRICES,
        "notes": "Study 1 identifier of the manuscript's Claude copy; Study 1 decoding; reasoning not sent; replicate 1 only",
        "estimated_cost_per_call_usd": 0.004706, "budget_ceiling_usd": None,
    },
    "claude-sonnet-5-5": {
        "provider": "anthropic", "role": "generalisation",
        "decoding": {"temperature": None, "max_tokens": 16, "extra": {"thinking": {"type": "between_tools"}}},
        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
        "price_source": ANTHROPIC_PRICES,
        "notes": "provider default sampling (no sampling parameter); thinking off by {type: between_tools}; API version "
                 "as the pinned SDK sends it (2026-10-21)",
        "estimated_cost_per_call_usd": 0.002277, "budget_ceiling_usd": None,
    },
    "openai/gpt-6.2-sol": {
        "provider": "openrouter", "role": "generalisation",
        "decoding": {"temperature": None, "max_tokens": 16, "extra": {"reasoning": {"effort": "none"}}},
        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
        "price_source": OPENROUTER_PRICES,
        "notes": "provider default sampling (no sampling parameter); reasoning effort none",
        "estimated_cost_per_call_usd": 0.001882, "budget_ceiling_usd": None,
    },
}

# Total ceiling for the pilot and every run (CP1 reply Section 7); the pilot may spend at most PILOT_CEILING_USD.
TOTAL_CEILING_USD = 400.0
PILOT_CEILING_USD = 5.0
