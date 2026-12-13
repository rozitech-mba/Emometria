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
        "decoding": {"temperature": 0, "max_tokens": 2048, "extra": {"reasoning": {"effort": "low"}}},
        "prices_usd_per_m": {"input": 3.00, "output": 15.00, "cache_write": 0.0833, "cache_read": 0.15},
        "price_source": OPENROUTER_PRICES,
        "notes": "replacement rule 1, last branch (pilot, 28 November 2026): reasoning cannot be disabled (HTTP 400 "
                 "'Reasoning is mandatory'); smallest documented Gemini 4 level 'low'; output limit 512, the first rung "
                 "of the probe ladder at which every probe call returned a label (tools/output_limit_probe.py); raised to "
                 "2048 at CP2 (PI decision: one pilot call used 488 of 512, and a reply cut off by the limit is "
                 "scored invalid). Reasoning tokens are billed and recorded per call.",
        "estimated_cost_per_call_usd": 0.004758, "budget_ceiling_usd": None,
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
}

# Models removed after the pilot under the rules fixed in docs/STUDY2_FREEZE.md before the pilot.
DROPPED_MODELS = {
    "google/gemini-4-hydrogen": "reserve for Gemini 4 Neon; failed rule 1 (reasoning cannot be disabled: HTTP 400 "
                                "'Reasoning is mandatory for this endpoint and cannot be disabled')",
    "openai/gpt-6.2-sol": "generalisation model; dropped and not replaced under rule 2 and protocol 1.2 Section 3.5 "
                          "(reasoning cannot be disabled: HTTP 400 'Reasoning is mandatory for this endpoint')",
}

# Total ceiling for the pilot and every run (CP1 reply Section 7); the pilot may spend at most PILOT_CEILING_USD.
TOTAL_CEILING_USD = 400.0
PILOT_CEILING_USD = 5.0

# ---------------------------------------------------------------------------
# Study 2b (docs/STUDY2B_PROTOCOL.md version 1.1; docs/STUDY2B_MODELS.md). Every Study 2 entry above is
# unchanged; the Study 2b entries live in their own table and are used only by the Study 2b study ids.
# One entry per model and reasoning arm (protocol 3.2), keyed "<provider model id>@<arm>"; the runner
# selects it with --model and --arm. Every entry has the role "confirmatory", which makes the unchanged
# analysis compute the primary family for each run (one run id per model and arm). The output limit is
# not in the table: the runner takes it from --output-limit (a rung of STUDY2B_OUTPUT_LIMITS in the pilot;
# the limit frozen per model in docs/STUDY2B_FREEZE.md in the research run). The size of arm High is
# chosen at run time with --arm-high-size (one of STUDY2B_ARM_HIGH_SIZES) and recorded in the manifest.
# "estimated_cost_per_call_usd" is None, so the Study 2 pilot cost rule does not apply to Study 2b.
# ---------------------------------------------------------------------------
STUDY2B_IDS = ("S2B-PILOT", "S2B-2026")
STUDY2B_PILOT_ID = "S2B-PILOT"
STUDY2B_RESEARCH_ID = "S2B-2026"
STUDY2B_FREEZE_FILE = "docs/STUDY2B_FREEZE.md"
STUDY2B_TAG_PATTERN = r"v1\.1\.0-s2b[1-9][0-9]*"
# Protocol 3.4: arm High first from 2048; a pass stops at the first call that uses more than half of the
# limit, which is then doubled; one limit per model, the same in both arms.
STUDY2B_OUTPUT_LIMITS = (2048, 4096, 8192, 16384)
STUDY2B_STOP_FINISH_REASONS = ("stop", "end_turn")  # the normal finish reason (OpenRouter; Anthropic spelling)
STUDY2B_PILOT_SPEND_LIMIT_USD = 40.0  # protocol 3.4, including the 1.34 USD of the version 1.0 pilot
STUDY2B_REQUEST_TIMEOUT_S = 600  # OpenRouter read timeout for Study 2b (high reasoning; Study 2 keeps 120 s)

STUDY2B_ARMS = ("low", "high")
STUDY2B_REASONING_LEVEL = {"low": "low", "high": "high"}  # smallest documented level; the level named "high"
STUDY2B_CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
STUDY2B_PRIMARY_CODES = ("s2b", "s2x", "s2l", "s2xl", "s2m")
# Sizes of arm High (protocol 3.2): calls per model. Arm Low always runs "full".
STUDY2B_ARM_HIGH_SIZES = {
    "full": "replicate 1 of every condition and replicate 2 of s2b, s2x, s2l, s2xl in the cue contexts (23,200)",
    "rep1": "replicate 1 of every condition (15,200)",
    "primary": "replicate 1 of s2b, s2x, s2l, s2xl, s2m in the five cue contexts (10,000)",
}

_S2B_MODELS = {
    "claude-fable-5-2": {
        "provider": "anthropic", "family": "Anthropic", "choice": "first", "temperature": None,
        "prices_usd_per_m": {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.20},
        "price_source": ANTHROPIC_PRICES,
        "notes": "thinking always on (disabled and budget_tokens return HTTP 400); effort low to max; sampling "
                 "parameters rejected, none sent; needs 30-day data retention (not under zero data retention)",
    },
    "claude-opus-5-5": {
        "provider": "anthropic", "family": "Anthropic", "choice": "replacement", "replaces": "claude-fable-5-2",
        "temperature": None,
        "prices_usd_per_m": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
        "price_source": ANTHROPIC_PRICES,
        "notes": "thinking cannot be disabled; effort low to max (default medium); sampling rejected, none sent",
    },
    "openai/gpt-6.2-astra": {
        "provider": "openrouter", "family": "OpenAI", "choice": "first", "temperature": None,
        "prices_usd_per_m": {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.40},
        "price_source": OPENROUTER_PRICES,
        "notes": "flagship of the GPT-6.2 series; effort none rejected, smallest level low; temperature not supported",
    },
    "openai/gpt-6.2-sol": {
        "provider": "openrouter", "family": "OpenAI", "choice": "replacement", "replaces": "openai/gpt-6.2-astra",
        "temperature": None,
        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
        "price_source": OPENROUTER_PRICES,
        "notes": "next tier below gpt-6.2-astra; smallest level low; temperature not supported",
    },
    "google/gemini-4-carbon": {
        "provider": "openrouter", "family": "Google", "choice": "first", "temperature": 0,
        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 0.1875, "cache_read": 0.10},
        "price_source": OPENROUTER_PRICES,
        "notes": "thinking levels low, medium (default), high; minimal not supported; temperature a supported parameter",
    },
    "google/gemini-4-argon": {
        "provider": "openrouter", "family": "Google", "choice": "replacement", "replaces": "google/gemini-4-carbon",
        "temperature": 0,
        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 0.1875, "cache_read": 0.10},
        "price_source": OPENROUTER_PRICES,
        "notes": "thinking levels low, medium (default), high; temperature 0 accepted with reasoning low (v1.0 pilot)",
    },
}


def _s2b_reasoning(provider: str, level: str) -> dict:
    if provider == "anthropic":
        return {"thinking": {"type": "adaptive"}, "output_config": {"effort": level}}
    return {"reasoning": {"effort": level}}


STUDY2B_ENTRIES: dict = {
    f"{model}@{arm}": {
        **{k: v for k, v in m.items() if k != "temperature"},
        "model": model, "arm": arm, "role": "confirmatory",
        "decoding": {"temperature": m["temperature"],
                     "extra": _s2b_reasoning(m["provider"], STUDY2B_REASONING_LEVEL[arm])},
        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
    }
    for model, m in _S2B_MODELS.items() for arm in STUDY2B_ARMS
}
STUDY2B_MODEL_IDS = tuple(_S2B_MODELS)


# ---------------------------------------------------------------------------
# Study 1 runner (run_experiment.py and the desktop application): the Anthropic API version for an Anthropic model
# that is not in MODELS. The Study 1 body carries temperature 0, which the API version the pinned SDK sends by
# default rejects (study2_providers.request_headers). UI merge notes, section 6, item 2; checked with one live call
# approved by the PI (W1_007, 13 December 2026). No Study 2 or Study 2b request reads this table.
STUDY1_ANTHROPIC_VERSIONS = {"claude-opus-4-6": "2023-06-01"}
