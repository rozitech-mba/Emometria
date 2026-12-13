"""
Money: prices of the selected model and the running cost of a run (specification Section 6.3).

Prices come from study2_config.py when the model is listed there, otherwise from
the pricing fields of the OpenRouter model listing that the model selector
already reads. When neither is known, price_for() returns None and the
interface says so; it never estimates silently. Dry runs never count cost.
"""

from __future__ import annotations

from study2_config import MODELS


def price_for(provider: str, model: str, openrouter_pricing: dict = None):
    """USD per million tokens {"input", "output", "cache_write", "cache_read", "source"} or None."""
    entry = MODELS.get(model)
    if entry and entry.get("provider") == provider:
        p = dict(entry["prices_usd_per_m"])
        p["source"] = "study2_config.py"
        return p
    if provider == "openrouter" and openrouter_pricing and openrouter_pricing.get("model") == model:
        try:
            prompt = float(openrouter_pricing.get("prompt"))
            completion = float(openrouter_pricing.get("completion"))
        except (TypeError, ValueError):
            return None
        def per_m(key, fallback):
            try:
                return float(openrouter_pricing.get(key)) * 1_000_000
            except (TypeError, ValueError):
                return fallback
        return {"input": prompt * 1_000_000, "output": completion * 1_000_000,
                "cache_write": per_m("input_cache_write", prompt * 1_000_000),
                "cache_read": per_m("input_cache_read", prompt * 1_000_000),
                "source": "OpenRouter model listing"}
    return None


def cost_of(usage: dict, prices: dict) -> float:
    """Cost of one response from the usage it returned. Input tokens exclude cached tokens (Anthropic usage)."""
    if not prices or not usage:
        return 0.0
    def n(key):
        try:
            return float(usage.get(key) or 0)
        except (TypeError, ValueError):
            return 0.0
    return (n("input_tokens") * prices["input"] + n("output_tokens") * prices["output"]
            + n("cache_creation_input_tokens") * prices["cache_write"]
            + n("cache_read_input_tokens") * prices["cache_read"]) / 1_000_000


class CeilingMeter:
    """Running cost against a ceiling; pause at PAUSE_FRACTION (90 percent)."""

    PAUSE_FRACTION = 0.90

    def __init__(self, ceiling, prices, dry_run: bool):
        self.ceiling = ceiling
        self.prices = prices
        self.dry_run = dry_run
        self.spent = 0.0

    @property
    def pause_at(self):
        return None if self.ceiling is None else round(self.ceiling * self.PAUSE_FRACTION, 2)

    def add(self, usage: dict) -> bool:
        """Add one response; return True when the run must pause now."""
        if self.dry_run or not self.prices:
            return False
        self.spent += cost_of(usage, self.prices)
        return self.must_pause()

    def must_pause(self) -> bool:
        return (not self.dry_run and self.ceiling is not None
                and self.spent >= self.ceiling * self.PAUSE_FRACTION)

    def fraction(self) -> float:
        return 0.0 if not self.ceiling else min(1.0, self.spent / self.ceiling)
