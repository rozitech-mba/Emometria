"""
"Test both keys, free" (specification Section 6.1).

Only free calls are made: Anthropic's model listing (GET /v1/models) and
OpenRouter's key information (GET /api/v1/auth/key). No message is sent, so
nothing is billed. The key is passed to the client and never logged, shown or
returned.
"""

from __future__ import annotations

OPENROUTER_KEY_URL = "https://openrouter.ai/api/v1/auth/key"

# Why the last check of each provider did not work: an HTTP code or an error type, never the key or raw text.
LAST_DETAIL = {}


def _detail(e) -> str:
    code = getattr(e, "status_code", None) or getattr(getattr(e, "response", None), "status_code", None)
    return f"HTTP {code}" if code else type(e).__name__


def check_anthropic(key: str, client_factory=None) -> str:
    """'works', 'rejected', 'not set' or 'unreachable'."""
    if not key:
        return "not set"
    if client_factory is None:
        import anthropic
        client_factory = lambda k: anthropic.Anthropic(api_key=k, max_retries=0, timeout=15)  # noqa: E731
    LAST_DETAIL.pop("anthropic", None)
    try:
        client = client_factory(key)
        client.models.list(limit=1)
        return "works"
    except Exception as e:  # noqa: BLE001
        LAST_DETAIL["anthropic"] = _detail(e)
        code = getattr(e, "status_code", None)
        if code in (401, 403):
            return "rejected"
        return "unreachable"


def check_openrouter(key: str, get=None) -> str:
    if not key:
        return "not set"
    if get is None:
        import requests
        get = requests.get
    LAST_DETAIL.pop("openrouter", None)
    try:
        resp = get(OPENROUTER_KEY_URL, headers={"Authorization": f"Bearer {key}"}, timeout=15)
    except Exception as e:  # noqa: BLE001
        LAST_DETAIL["openrouter"] = _detail(e)
        return "unreachable"
    code = getattr(resp, "status_code", 0)
    if code == 200:
        return "works"
    LAST_DETAIL["openrouter"] = f"HTTP {code}"
    if code in (401, 403):
        return "rejected"
    return "unreachable"


WORDS = {
    "works": "Works",
    "rejected": "Rejected",
    "not set": "Not set",
    "unreachable": "Could not reach the provider",
    "untested": "Not tested",
}
