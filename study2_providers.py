"""
Emometria, Study 2 provider calls.

Same retry policy as Study 1 (run_experiment.py): three attempts, exponential
back-off, HTTP 429 handled separately (waits 10, 20, 40 s; other errors wait
5, 10 s). Unlike Study 1, a call that still fails after the last attempt does
not stop the run: it raises TransportFailure, which the runner records as a
transport failure and continues.

Every call returns a ProviderResponse holding what the provider returned,
so that the runner can store provenance. Fields the provider did not supply
are None; they are never inferred here.

The module constructs a provider client only through make_client(); offline
mode never calls it.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Optional

import config as study1_config

OPENROUTER_CHAT_URL = study1_config.OPENROUTER_CHAT_URL
ANTHROPIC_ENDPOINT = "https://api.anthropic.com/v1/messages"


@dataclass
class ProviderResponse:
    raw_response_text: Optional[str]
    provider_model_string: Optional[str]
    provider_response_id: Optional[str]
    finish_reason: Optional[str]
    usage: dict
    latency_ms: int
    retry_count: int
    retry_events: list = field(default_factory=list)


class TransportFailure(Exception):
    """The call failed after every attempt. Carries the error class and the retry count."""

    def __init__(self, error_class: str, message: str, retry_count: int, retry_events: list):
        super().__init__(message)
        self.error_class = error_class
        self.retry_count = retry_count
        self.retry_events = retry_events


def endpoint_for(provider: str) -> str:
    return OPENROUTER_CHAT_URL if provider == "openrouter" else ANTHROPIC_ENDPOINT


def make_client(provider: str, api_key: str):
    """Construct the provider client. Called only in live mode."""
    if provider == "openrouter":
        import requests
        session = requests.Session()
        session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/rozitech-mba/emometria",
            "X-Title": "Emometria",
            "Content-Type": "application/json",
        })
        return session
    import anthropic
    return anthropic.Anthropic(api_key=api_key, max_retries=0)


def build_request_body(provider: str, model: str, system: Optional[str], user_message: str,
                       decoding: dict) -> dict:
    """The exact JSON body sent to the provider (no credentials; those travel in headers)."""
    extra = dict(decoding.get("extra") or {})
    messages = [{"role": "user", "content": user_message}]
    sampling = {} if decoding.get("temperature") is None else {"temperature": decoding["temperature"]}
    if provider == "openrouter":
        oai_messages = []
        if system:
            oai_messages.append({"role": "system", "content": system})
        oai_messages.extend(messages)
        body = {"model": model, "messages": oai_messages, "max_tokens": decoding["max_tokens"], **sampling,
                "usage": {"include": True}}  # usage accounting: reasoning tokens and cost on every response
        body.update(extra)
        return body
    body = {"model": model, "max_tokens": decoding["max_tokens"], **sampling, "messages": messages}
    if system:
        # Same cache mechanism as Study 1 for every condition with a system prompt.
        body["system"] = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
    body.update(extra)
    return body


SAMPLING_FIELDS = ("temperature", "top_p", "top_k")


def request_headers(provider: str, decoding: dict) -> dict:
    """Per-model API-version override (Anthropic only), e.g. {"anthropic-version": "2023-06-01"}.

    The installed SDK (anthropic 2.x) sends anthropic-version 2026-10-21, under which any
    temperature field is rejected; a model frozen with temperature 0 needs the older version.
    """
    version = decoding.get("anthropic_version")
    return {"anthropic-version": version} if provider == "anthropic" and version else {}


def anthropic_sdk_kwargs(body: dict, headers: dict = None) -> dict:
    """Map the JSON body to SDK keyword arguments without changing what is sent.

    anthropic 1.x and later take no temperature, top_p or top_k keyword; they travel in
    extra_body, which the SDK merges into the same JSON body.
    """
    kwargs = {k: v for k, v in body.items() if k not in SAMPLING_FIELDS}
    extra = {k: body[k] for k in SAMPLING_FIELDS if k in body}
    if extra:
        kwargs["extra_body"] = extra
    if headers:
        kwargs["extra_headers"] = dict(headers)
    return kwargs


def _wait_rate_limit(attempt: int) -> int:
    return 2 ** attempt * 10


def _wait_error(attempt: int) -> int:
    return 2 ** attempt * 5


def call(provider: str, client, body: dict, sleep=time.sleep, clock=time.monotonic,
         max_attempts: int = 3, headers: dict = None, timeout: int = 120) -> ProviderResponse:
    """Send one request with the Study 1 retry policy; raise TransportFailure at the end."""
    if provider == "openrouter":
        return _call_openrouter(client, body, sleep, clock, max_attempts, timeout)
    return _call_anthropic(client, body, sleep, clock, max_attempts, headers)


def _call_anthropic(client, body, sleep, clock, max_attempts, headers=None):
    import anthropic
    events = []
    last_class, last_msg = "unknown", ""
    for attempt in range(max_attempts):
        t0 = clock()
        try:
            resp = client.messages.create(**anthropic_sdk_kwargs(body, headers))
        except anthropic.RateLimitError as e:
            last_class, last_msg = "rate_limit_429", str(e)[:300]
            wait = _wait_rate_limit(attempt)
        except anthropic.APIStatusError as e:
            last_class, last_msg = f"http_{getattr(e, 'status_code', 'error')}", str(e)[:300]
            wait = _wait_error(attempt)
        except anthropic.APIError as e:
            last_class, last_msg = type(e).__name__, str(e)[:300]
            wait = _wait_error(attempt)
        else:
            latency_ms = int(round((clock() - t0) * 1000))
            texts = [getattr(b, "text", None) for b in (resp.content or [])
                     if getattr(b, "type", None) == "text"]
            raw = texts[0] if texts else None
            u = resp.usage
            usage = {
                "input_tokens": getattr(u, "input_tokens", None),
                "output_tokens": getattr(u, "output_tokens", None),
                "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", None),
                "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", None),
                # Thinking tokens billed (Study 2b, protocol 3.2); None when the response does not report them.
                "reasoning_tokens": getattr(getattr(u, "output_tokens_details", None), "thinking_tokens", None),
                "provider_cost_usd": None,
            }
            return ProviderResponse(
                raw_response_text=raw,
                provider_model_string=getattr(resp, "model", None),
                provider_response_id=getattr(resp, "id", None),
                finish_reason=getattr(resp, "stop_reason", None),
                usage=usage,
                latency_ms=latency_ms,
                retry_count=attempt,
                retry_events=events,
            )
        events.append({"attempt": attempt + 1, "error_class": last_class, "message": last_msg})
        if attempt < max_attempts - 1:
            sleep(wait)
    raise TransportFailure(last_class, last_msg, max_attempts - 1, events)


def _call_openrouter(session, body, sleep, clock, max_attempts, timeout=120):
    import requests
    events = []
    last_class, last_msg = "unknown", ""
    for attempt in range(max_attempts):
        t0 = clock()
        try:
            resp = session.post(OPENROUTER_CHAT_URL, json=body, timeout=timeout)  # 120 s for Study 2
            status = resp.status_code
            if status == 429:
                last_class, last_msg = "rate_limit_429", resp.text[:300]
                wait = _wait_rate_limit(attempt)
            elif status >= 400:
                last_class, last_msg = f"http_{status}", resp.text[:300]
                wait = _wait_error(attempt)
            else:
                data = resp.json()
                if "error" in data and not data.get("choices"):
                    err = data["error"]
                    code = err.get("code") if isinstance(err, dict) else None
                    last_class = f"provider_error_{code}" if code else "provider_error"
                    last_msg = str(err)[:300]
                    wait = _wait_error(attempt)
                else:
                    latency_ms = int(round((clock() - t0) * 1000))
                    choice = (data.get("choices") or [{}])[0]
                    message = choice.get("message") or {}
                    u = data.get("usage") or {}
                    details = u.get("completion_tokens_details") or {}
                    prompt_details = u.get("prompt_tokens_details") or {}
                    usage = {
                        "input_tokens": u.get("prompt_tokens"),
                        "output_tokens": u.get("completion_tokens"),
                        "cache_creation_input_tokens": prompt_details.get("cache_write_tokens"),
                        "cache_read_input_tokens": prompt_details.get("cached_tokens"),
                        "reasoning_tokens": details.get("reasoning_tokens"),
                        "provider_cost_usd": u.get("cost"),
                    }
                    return ProviderResponse(
                        raw_response_text=message.get("content"),
                        provider_model_string=data.get("model"),
                        provider_response_id=data.get("id"),
                        finish_reason=choice.get("finish_reason"),
                        usage=usage,
                        latency_ms=latency_ms,
                        retry_count=attempt,
                        retry_events=events,
                    )
        except requests.exceptions.RequestException as e:
            last_class, last_msg = type(e).__name__, str(e)[:300]
            wait = _wait_error(attempt)
        except ValueError as e:  # response body was not JSON
            last_class, last_msg = "invalid_json", str(e)[:300]
            wait = _wait_error(attempt)
        events.append({"attempt": attempt + 1, "error_class": last_class, "message": last_msg})
        if attempt < max_attempts - 1:
            sleep(wait)
    raise TransportFailure(last_class, last_msg, max_attempts - 1, events)
