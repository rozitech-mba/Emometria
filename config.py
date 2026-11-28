"""
Emometria — central operational configuration.

Single source of truth for release-/environment-sensitive operational settings:
the default model, API endpoints, decoding parameters, provider pricing, and the
checkpoint cadence.

NOTE: the domain constants that define the experiment itself — the cultures,
the four conditions, the six-emotion label vocabulary, the sentiment mapping,
and the expected item counts — are deliberately NOT centralised here. They remain
defined within the analysis modules that reproduce the dissertation's reported
numbers; consolidating them would introduce change into a scientific-reproduction
path for purely cosmetic gain. Edit operational settings here; leave the domain
constants where they are.
"""

# Default model (Anthropic native SDK).
DEFAULT_MODEL = "claude-opus-4-6"

# API endpoints.
OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"

# Decoding parameters (applied identically across providers).
MAX_TOKENS = 16
TEMPERATURE = 0

# Checkpoint cadence: write intermediate results to disk every N items.
CHECKPOINT_EVERY = 25

# Anthropic pricing (USD per 1M tokens) for the post-hoc cost summary.
PRICE_INPUT_PER_M = 5.0
PRICE_OUTPUT_PER_M = 25.0
PRICE_CACHE_WRITE_PER_M = 6.25
PRICE_CACHE_READ_PER_M = 0.50
