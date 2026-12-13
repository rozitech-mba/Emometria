"""
Emometria, Study 2b pilot summary: the output-limit rule, the pass rule and the cost table
(docs/STUDY2B_PROTOCOL.md version 1.1, Sections 3.2 and 3.4). Offline: reads study2_runs/S2B-PILOT/<run>/
and the dry-run manifests of the built prompts.

Limit rule (fixed before the pilot): arm High is piloted first from 2048; a pass stops at the first call that
uses more than half of the limit (billed output tokens, reasoning included), the limit is doubled and the pass
repeated (2048, 4096, 8192, 16384). The model's limit is the first value at which every arm High call ends with
a normal finish reason and uses at most half of the limit; arm Low is then piloted at that limit and must meet
the same rule. Pass rule: in both arms at the limit the model is reached, returns the requested model
identifier, meets the limit rule and returns at most 5 percent invalid replies.

Cost per model and arm, from measured usage (as at version 1.0):
  input cost per call of cell (context, c) = measured mean input cost per call of c in the pilot
      x (estimated input tokens of the research cell / estimated input tokens of the pilot cell of c)
  output cost per call of c = measured mean output cost per call of c (reasoning included, as billed)
Expected cost = sum over the cells of the size of 400 x (input + output); proposed ceiling = expected x 1.3.
Sizes: arm Low "full" (23,200 calls); arm High "full" (23,200), "rep1" (15,200), "primary" (10,000).

Runs of the version 1.0 pilot (no arm in the manifest) are reported as arm Low of protocol 1.0.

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
CUE_CONTEXTS = s2cfg.STUDY2B_CUE_CONTEXTS
REP2 = ("s2b", "s2x", "s2l", "s2xl")
LENGTH_STOP = ("max_tokens", "length", "MAX_TOKENS")
PILOT_CALLS = 140  # 20 scenarios x 7 conditions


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


def run_dir(runs_root: Path, run_id: str) -> Path:
    return Path(runs_root) / s2cfg.STUDY2B_PILOT_ID / run_id


def run_records(runs_root: Path, run_id: str) -> list:
    return [r for f in sorted(run_dir(runs_root, run_id).glob("*/*_rep*.json"))
            for r in json.loads(f.read_text(encoding="utf-8"))]


def _stats(values: list) -> dict:
    values = [v for v in values if v is not None]
    if not values:
        return {"n": 0, "min": None, "mean": None, "max": None}
    return {"n": len(values), "min": min(values), "mean": round(statistics.mean(values), 1), "max": max(values)}


def limit_verdict(answered: list, limit: int, complete: bool = True) -> dict:
    """Protocol 3.4 limit rule on the answered calls of one pass at one limit."""
    over_half = [r["index"] for r in answered if (r["usage"].get("output_tokens") or 0) > limit / 2]
    not_normal = [r["index"] for r in answered if r.get("finish_reason") not in s2cfg.STUDY2B_STOP_FINISH_REASONS]
    satisfied = bool(answered) and complete and not over_half and not not_normal
    top = max(s2cfg.STUDY2B_OUTPUT_LIMITS)
    if satisfied:
        action = f"limit rule met at {limit}"
    elif over_half and limit < top:
        action = f"a call used more than half of {limit}: pass stopped; double to {limit * 2}"
    elif over_half:
        action = f"limit rule not met at {top}"
    elif not_normal:
        action = "every call within half of the limit, but not every call ended with a normal finish reason"
    else:
        action = "pass incomplete"
    return {"satisfied": satisfied, "calls_over_half": len(over_half), "calls_not_normal": len(not_normal),
            "action": action}


def pause_reason(runs_root: Path, run_id: str):
    p = run_dir(runs_root, run_id) / "events.jsonl"
    if not p.is_file():
        return None
    reasons = [json.loads(l).get("reason") for l in p.read_text(encoding="utf-8").splitlines()
               if '"pause"' in l]
    return reasons[-1] if reasons else None


def summarise(runs_root: Path, run_id: str) -> dict:
    recs = run_records(runs_root, run_id)
    if not recs:
        raise SystemExit(f"No records under {run_dir(runs_root, run_id)}")
    manifest = json.loads((run_dir(runs_root, run_id) / "run_manifest.json").read_text(encoding="utf-8"))
    model = recs[0]["model_id"]
    arm = manifest.get("arm")
    protocol = "1.1" if arm else "1.0"
    cfg = s2cfg.STUDY2B_ENTRIES[f"{model}@{arm or 'low'}"]
    provider, prices = cfg["provider"], cfg["prices_usd_per_m"]
    limit = recs[0]["decoding"]["max_tokens"]
    answered = [r for r in recs if not r["transport_failure"]]
    complete = len(recs) == PILOT_CALLS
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
    strings = Counter(r["provider_model_string"] for r in answered)
    return {
        "run_id": run_id, "protocol": protocol, "model": model, "arm": arm or "low (protocol 1.0)",
        "provider": provider, "family": cfg["family"], "choice": cfg["choice"],
        "output_limit": limit, "decoding": recs[0]["decoding"],
        "calls": len(recs), "complete_pass": complete, "pause_reason": pause_reason(runs_root, run_id),
        "answered": len(answered), "transport_failures": len(recs) - len(answered),
        "valid": valid, "invalid": len(answered) - valid,
        "invalid_rate": round(invalid_rate, 4) if invalid_rate is not None else None,
        "invalid_above_5_percent": invalid_rate is not None and invalid_rate > INVALID_LIMIT,
        "provider_model_strings": dict(strings), "model_string_matches": set(strings) <= {model},
        "finish_reasons": dict(Counter(r.get("finish_reason") for r in answered)),
        "length_stops": sum(r.get("finish_reason") in LENGTH_STOP for r in answered),
        "output_tokens": _stats([r["usage"].get("output_tokens") for r in answered]),
        "reasoning_tokens": _stats([r["usage"].get("reasoning_tokens") for r in answered]),
        "input_tokens": _stats([r["usage"].get("input_tokens") for r in answered]),
        "max_share_of_limit": round(max((r["usage"].get("output_tokens") or 0) for r in answered) / limit, 4)
        if answered else None,
        "limit_rule": limit_verdict(answered, limit, complete),
        "measured_cost_usd": round(cost, 6),
        "provider_reported_cost_usd": round(sum(c for c in provider_cost if c is not None), 6)
        if any(c is not None for c in provider_cost) else None,
        "mean_cost_per_call_usd": round(cost / len(answered), 6) if answered else None,
        "per_code": {c: {"n": d["n"], "input_cost_per_call": d["input"] / d["n"],
                         "output_cost_per_call": d["output"] / d["n"]} for c, d in sorted(by_code.items())},
    }


def model_verdict(model: str, runs: list) -> dict:
    """Pass rule of protocol 3.4 from the protocol 1.1 runs of one model."""
    highs = sorted((r for r in runs if r["arm"] == "high"), key=lambda r: r["output_limit"])
    limit = next((r["output_limit"] for r in highs if r["limit_rule"]["satisfied"]), None)
    out = {"model": model, "high_passes": [(r["output_limit"], r["limit_rule"]["action"]) for r in highs],
           "limit": limit}

    def arm_ok(r):
        return (r is not None and r["limit_rule"]["satisfied"] and r["model_string_matches"]
                and not r["invalid_above_5_percent"] and r["transport_failures"] == 0)

    high = next((r for r in highs if r["output_limit"] == limit), None)
    low = next((r for r in runs if r["arm"] == "low" and r["output_limit"] == limit), None) if limit else None
    out["high_ok"], out["low_ok"] = arm_ok(high), arm_ok(low)
    out["passes"] = out["high_ok"] and out["low_ok"]
    top = max(s2cfg.STUDY2B_OUTPUT_LIMITS)
    if out["passes"]:
        out["verdict"] = f"passes at {limit}"
    elif limit is None and any(r["output_limit"] == top and r["limit_rule"]["calls_over_half"] for r in highs):
        out["verdict"] = f"does not pass: limit rule not met in arm High at {top}"
    elif limit is None:
        out["verdict"] = "pilot of arm High not finished"
    elif low is None:
        out["verdict"] = f"arm High meets the rule at {limit}; arm Low not yet piloted"
    else:
        out["verdict"] = "does not pass: " + ("arm High" if not out["high_ok"] else "arm Low") + " fails at the limit"
    return out


def est_tokens(manifest_path: Path) -> dict:
    m = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    return {tuple(k.split("|")[:2]): v["estimated_input_tokens_mean"] for k, v in m["token_counts"].items()}


def size_cells(size: str) -> list:
    rep1 = []
    for culture in s2cfg.CONTEXT_ORDER:
        codes = ("s2a", "s2b", "s2x") if culture == "english" else s2cfg.CONDITION_CODES
        rep1 += [(culture, c, 1) for c in codes]
    if size == "rep1":
        return rep1
    if size == "primary":
        return [(c, k, 1) for c in CUE_CONTEXTS for k in s2cfg.STUDY2B_PRIMARY_CODES]
    return rep1 + [(c, k, 2) for c in CUE_CONTEXTS for k in REP2]


def project(summary: dict, est_research: dict, est_pilot: dict, size: str) -> dict:
    cells = size_cells(size)
    total = 0.0
    for culture, code, _rep in cells:
        pc = summary["per_code"][code]
        scale = est_research[(culture, code)] / est_pilot[("german", code)]
        total += ITEMS * (pc["input_cost_per_call"] * scale + pc["output_cost_per_call"])
    calls = ITEMS * len(cells)
    return {"size": size, "calls": calls, "expected_usd": round(total, 2),
            "expected_per_call_usd": round(total / calls, 6),
            "proposed_ceiling_usd": round(total * CEILING_FACTOR, 2),
            "pause_at_usd": round(total * CEILING_FACTOR * s2cfg.PAUSE_COST_FRACTION, 2)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Emometria Study 2b pilot summary (offline)")
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--runs-root", default=str(REPO_ROOT / "study2_runs"))
    ap.add_argument("--dry-research", default=None)
    ap.add_argument("--dry-pilot", default=None)
    args = ap.parse_args(argv)
    runs = [summarise(Path(args.runs_root), r) for r in args.runs]
    out = {"runs": runs, "models": []}
    for model in dict.fromkeys(r["model"] for r in runs if r["protocol"] == "1.1"):
        v = model_verdict(model, [r for r in runs if r["model"] == model and r["protocol"] == "1.1"])
        out["models"].append(v)
    if args.dry_research and args.dry_pilot:
        er, ep = est_tokens(Path(args.dry_research)), est_tokens(Path(args.dry_pilot))
        for s in runs:
            if s["protocol"] != "1.1" or not s["limit_rule"]["satisfied"]:
                continue
            if len(s["per_code"]) == len(s2cfg.CONDITION_CODES):
                sizes = ("full",) if s["arm"] == "low" else tuple(s2cfg.STUDY2B_ARM_HIGH_SIZES)
                s["projections"] = {z: project(s, er, ep, z) for z in sizes}
    out["pilot_spend_usd"] = round(sum(s["measured_cost_usd"] for s in runs), 6)
    out["pilot_spend_protocol_1_1_usd"] = round(sum(s["measured_cost_usd"] for s in runs if s["protocol"] == "1.1"), 6)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
