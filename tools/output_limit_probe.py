"""
Emometria, output-limit probe for a model whose reasoning cannot be switched off (CP1 reply Section 5, rule 1,
last branch; protocol 1.2 Section 3.5). Live and paid: run only within the pilot budget.

For a fixed ladder of output limits (64, 128, ..., 4096) it sends the frozen request (Study 1 C3 user message,
built Germany system prompts, the given reasoning setting, temperature 0) for a few pilot scenarios in the
shortest and the longest Germany conditions, and stops at the first limit at which every call returns one of
the six labels without a length stop. Every call is recorded (redacted) in the output file.

    python tools/output_limit_probe.py --model google/gemini-4-neon --effort low --max-spend 1.5
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from dotenv import load_dotenv  # noqa: E402

import study2_config as s2cfg  # noqa: E402
import study2_providers as providers  # noqa: E402
from run_experiment import VALID_EMOTIONS  # noqa: E402
from run_study2 import load_prompt, parse_prediction, record_cost, redact, user_message_for  # noqa: E402

LADDER = (64, 128, 256, 512, 1024, 2048, 4096)
CONDITIONS = ("s2a", "s2xl")  # shortest and longest Germany system prompts
LENGTH_STOPS = {"length", "max_tokens", "MAX_TOKENS"}


def probe(session, model: str, effort: str, n_items: int, max_spend: float, sleep=None) -> dict:
    cfg = s2cfg.MODELS[model]
    prices = cfg["prices_usd_per_m"]
    items = json.loads((REPO_ROOT / "data/synthetic/pilot_scenarios.json").read_text(encoding="utf-8"))[:n_items]
    systems = {c: load_prompt(REPO_ROOT / "prompts/study2", "german", c)[0] for c in CONDITIONS}
    out = {"model": model, "reasoning": {"effort": effort}, "ladder": list(LADDER), "conditions": list(CONDITIONS),
           "items": n_items, "started_utc": datetime.now(timezone.utc).isoformat(), "rungs": [], "chosen": None,
           "spend_usd": 0.0}
    for limit in LADDER:
        decoding = {"temperature": 0, "max_tokens": limit, "extra": {"reasoning": {"effort": effort}}}
        calls = []
        for item in items:
            for code in CONDITIONS:
                body = providers.build_request_body("openrouter", model, systems[code],
                                                    user_message_for(item["text_eng"]), decoding)
                try:
                    r = providers.call("openrouter", session, body, **({"sleep": sleep} if sleep else {}))
                except providers.TransportFailure as e:
                    calls.append({"condition": code, "error_class": e.error_class})
                    continue
                pred = parse_prediction(r.raw_response_text)
                cost = record_cost(r.usage, "openrouter", prices)
                out["spend_usd"] += cost
                calls.append({"condition": code, "raw_response_text": r.raw_response_text, "parsed": pred,
                              "valid": pred in VALID_EMOTIONS, "finish_reason": r.finish_reason,
                              "usage": r.usage, "cost_usd": cost, "provider_model_string": r.provider_model_string})
                if out["spend_usd"] > max_spend:
                    out["rungs"].append({"max_tokens": limit, "calls": calls, "all_ok": False})
                    out["aborted"] = f"spend above {max_spend} USD"
                    return out
        ok = bool(calls) and all(c.get("valid") and c.get("finish_reason") not in LENGTH_STOPS for c in calls)
        out["rungs"].append({"max_tokens": limit, "calls": calls, "all_ok": ok})
        if ok:
            out["chosen"] = limit
            break
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Output-limit probe (live, paid)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--effort", required=True)
    ap.add_argument("--items", type=int, default=4)
    ap.add_argument("--max-spend", type=float, default=1.5)
    args = ap.parse_args(argv)
    load_dotenv(REPO_ROOT / ".env")
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        print("OPENROUTER_API_KEY is not set in .env.")
        return 2
    session = providers.make_client("openrouter", key)
    res = probe(session, args.model, args.effort, args.items, args.max_spend)
    dest = REPO_ROOT / "study2_runs" / "S2-PILOT" / f"output_limit_probe_{args.model.replace('/', '--')}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(redact(res, (key,)), indent=2) + "\n", encoding="utf-8")
    for rung in res["rungs"]:
        ok = sum(1 for c in rung["calls"] if c.get("valid") and c.get("finish_reason") not in LENGTH_STOPS)
        rt = [((c.get("usage") or {}).get("reasoning_tokens")) for c in rung["calls"]]
        print(f"max_tokens {rung['max_tokens']}: {ok}/{len(rung['calls'])} labels within the limit; reasoning tokens {rt}")
    print(f"chosen: {res['chosen']}; spend {res['spend_usd']:.4f} USD; written to {dest}")
    return 0 if res["chosen"] else 1


if __name__ == "__main__":
    sys.exit(main())
