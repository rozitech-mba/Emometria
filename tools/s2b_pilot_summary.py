"""
Emometria, Study 2b pilot summary: the output-limit rule of protocol Section 3.4 and the cost table.
Offline: reads study2_runs/S2B-PILOT/<run>/ and the dry-run manifests of the built prompts.

Limit rule (fixed before the pilot): a pilot run at limit L satisfies the rule when every call ends with
finish reason stop (Anthropic: end_turn) and uses at most L / 2 output tokens (reasoning included; the
output limit counts reasoning on every provider path used). If any call uses more than L / 2, the limit is
doubled and the pilot repeated, up to 8192. Replacement: unreachable, more than 5 percent invalid replies at
the frozen limit, or the rule not satisfied at 8192.

Cost per model for 23,200 calls (15,200 replicate 1, 8,000 replicate 2), from measured usage:
  input cost per call of cell (context, c) = measured mean input cost per call of c in the pilot
      x (estimated input tokens of the research cell / estimated input tokens of the pilot cell of c)
  output cost per call of c = measured mean output cost per call of c (reasoning included, as billed)
Expected cost = sum over cells of 400 x (input + output); proposed ceiling = expected x 1.3 (mission 6.3).

    python tools/s2b_pilot_summary.py --runs <run id> ... --dry-research <manifest> --dry-pilot <manifest>
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import study2_config as s2cfg  # noqa: E402

CEILING_FACTOR = 1.3
INVALID_LIMIT = 0.05
ITEMS = 400
CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
REP2 = ("s2b", "s2x", "s2l", "s2xl")
LENGTH_STOP = ("max_tokens", "length", "MAX_TOKENS")


def split_cost(usage: dict, provider: str, prices: dict) -> tuple:
    out = usage.get("output_tokens") or 0
    cw = usage.get("cache_creation_input_tokens") or 0
    cr = usage.get("cache_read_input_tokens") or 0
    inp = usage.get("input_tokens") or 0
    if provider == "openrouter":
        inp = max(inp - cr - cw, 0)
    input_cost = (inp * prices["input"] + cw * prices.get("cache_write", prices["input"])
                  + cr * prices.get("cache_read", prices["input"])) / 1e6
    return input_cost, out * prices["output"] / 1e6


def run_records(runs_root: Path, run_id: str) -> list:
    base = Path(runs_root) / s2cfg.STUDY2B_PILOT_ID / run_id
    return [r for f in sorted(base.glob("*/*_rep*.json")) for r in json.loads(f.read_text(encoding="utf-8"))]


def _stats(values: list) -> dict:
    values = [v for v in values if v is not None]
    if not values:
        return {"n": 0, "min": None, "mean": None, "max": None}
    return {"n": len(values), "min": min(values), "mean": round(statistics.mean(values), 1), "max": max(values)}


def limit_verdict(answered: list, limit: int) -> dict:
    """Apply the protocol 3.4 rule to the answered calls of one pilot run at one limit."""
    over_half = [r["index"] for r in answered if (r["usage"].get("output_tokens") or 0) > limit / 2]
    not_stop = [r["index"] for r in answered if r.get("finish_reason") not in s2cfg.STUDY2B_STOP_FINISH_REASONS]
    satisfied = bool(answered) and not over_half and not not_stop
    if satisfied:
        action = f"rule satisfied: freeze the output limit at {limit}"
    elif over_half and limit < max(s2cfg.STUDY2B_OUTPUT_LIMITS):
        action = f"a call used more than half of {limit}: double to {limit * 2} and repeat the pilot"
    elif over_half:
        action = "rule not satisfied at 8192: replace the model (protocol 3.1, 3.4)"
    else:
        action = "every call within half of the limit, but not every call ended with finish reason stop: PI decides"
    return {"satisfied": satisfied, "calls_over_half": len(over_half), "calls_not_stop": len(not_stop),
            "action": action}


def summarise(runs_root: Path, run_id: str) -> dict:
    recs = run_records(runs_root, run_id)
    if not recs:
        raise SystemExit(f"No records under {runs_root}/{s2cfg.STUDY2B_PILOT_ID}/{run_id}")
    model = recs[0]["model_id"]
    cfg = s2cfg.STUDY2B_MODELS[model]
    provider, prices = cfg["provider"], cfg["prices_usd_per_m"]
    limit = recs[0]["decoding"]["max_tokens"]
    answered = [r for r in recs if not r["transport_failure"]]
    valid = sum(r["valid"] for r in answered)
    by_code = {}
    for r in answered:
        ic, oc = split_cost(r["usage"], provider, prices)
        d = by_code.setdefault(r["condition_code"], {"n": 0, "input": 0.0, "output": 0.0})
        d["n"] += 1
        d["input"] += ic
        d["output"] += oc
    cost = sum(d["input"] + d["output"] for d in by_code.values())
    provider_cost = [r["usage"].get("provider_cost_usd") for r in answered]
    invalid_rate = (len(answered) - valid) / len(answered) if answered else None
    return {
        "run_id": run_id, "model": model, "provider": provider, "family": cfg["family"], "choice": cfg["choice"],
        "output_limit": limit, "decoding": recs[0]["decoding"],
        "calls": len(recs), "answered": len(answered), "transport_failures": len(recs) - len(answered),
        "valid": valid, "invalid": len(answered) - valid,
        "invalid_rate": round(invalid_rate, 4) if invalid_rate is not None else None,
        "invalid_above_5_percent": invalid_rate is not None and invalid_rate > INVALID_LIMIT,
        "provider_model_strings": dict(Counter(r["provider_model_string"] for r in answered)),
        "finish_reasons": dict(Counter(r.get("finish_reason") for r in answered)),
        "length_stops": sum(r.get("finish_reason") in LENGTH_STOP for r in answered),
        "output_tokens": _stats([r["usage"].get("output_tokens") for r in answered]),
        "reasoning_tokens": _stats([r["usage"].get("reasoning_tokens") for r in answered]),
        "input_tokens": _stats([r["usage"].get("input_tokens") for r in answered]),
        "max_share_of_limit": round(max((r["usage"].get("output_tokens") or 0) for r in answered) / limit, 4)
        if answered else None,
        "limit_rule": limit_verdict(answered, limit),
        "measured_cost_usd": round(cost, 6),
        "provider_reported_cost_usd": round(sum(c for c in provider_cost if c is not None), 6)
        if any(c is not None for c in provider_cost) else None,
        "mean_cost_per_call_usd": round(cost / len(answered), 6) if answered else None,
        "per_code": {c: {"n": d["n"], "input_cost_per_call": d["input"] / d["n"],
                         "output_cost_per_call": d["output"] / d["n"]} for c, d in sorted(by_code.items())},
    }


def est_tokens(manifest_path: Path) -> dict:
    m = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    return {tuple(k.split("|")[:2]): v["estimated_input_tokens_mean"] for k, v in m["token_counts"].items()}


def research_cells() -> list:
    cells = []
    for culture in s2cfg.CONTEXT_ORDER:
        codes = ("s2a", "s2b", "s2x") if culture == "english" else s2cfg.CONDITION_CODES
        cells += [(culture, c, 1) for c in codes]
    cells += [(culture, c, 2) for culture in CUE_CONTEXTS for c in REP2]
    return cells


def project(summary: dict, est_research: dict, est_pilot: dict) -> dict:
    cells = research_cells()
    total, per_rep = 0.0, {1: 0.0, 2: 0.0}
    for culture, code, rep in cells:
        pc = summary["per_code"][code]
        scale = est_research[(culture, code)] / est_pilot[("german", code)]
        cell = ITEMS * (pc["input_cost_per_call"] * scale + pc["output_cost_per_call"])
        total += cell
        per_rep[rep] += cell
    calls = ITEMS * len(cells)
    return {"calls": calls, "rep1_usd": round(per_rep[1], 2), "rep2_usd": round(per_rep[2], 2),
            "expected_usd": round(total, 2), "expected_per_call_usd": round(total / calls, 6),
            "proposed_ceiling_usd": round(total * CEILING_FACTOR, 2),
            "pause_at_usd": round(total * CEILING_FACTOR * s2cfg.PAUSE_COST_FRACTION, 2)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    ap.add_argument("--dry-research", default=None)
    ap.add_argument("--dry-pilot", default=None)
    args = ap.parse_args(argv)
    out = {"runs": [summarise(Path(args.runs_root), r) for r in args.runs]}
    if args.dry_research and args.dry_pilot:
        er, ep = est_tokens(Path(args.dry_research)), est_tokens(Path(args.dry_pilot))
        for s in out["runs"]:
            if len(s["per_code"]) == len(s2cfg.CONDITION_CODES):
                s["projection_23200"] = project(s, er, ep)
    out["pilot_spend_usd"] = round(sum(s["measured_cost_usd"] for s in out["runs"]), 6)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
