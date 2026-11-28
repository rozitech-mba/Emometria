"""
Emometria, pilot summary and cost table from measured usage (Mission Section 7 item 2; CP1 reply Sections 6, 7).
Offline: reads study2_runs/S2-PILOT/ and the dry-run manifest of the built prompts.

Cost recomputed from measured values, per model and condition code c:
  input cost per call  = measured mean input cost per call of c in the Germany pilot (prices of study2_config,
                         cache writes and reads as billed) x (estimated input tokens of the research cell /
                         estimated input tokens of the Germany pilot cell of c)
  output cost per call = measured mean output cost per call of c (reasoning tokens included, as billed)
plus a 5 percent retry margin. Proposed ceiling per model = expected cost x 1.15 (CP1 reply Section 7).

    python tools/pilot_summary.py --runs run-20261128-rc2-claude-sonnet-4-6 ... > docs/pilot_summary.json
"""

from __future__ import annotations

import argparse
import glob
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import study2_config as s2cfg  # noqa: E402

RETRY_MARGIN = 0.05
CEILING_FACTOR = 1.15
DRY_RESEARCH = REPO_ROOT / "study2_runs/_dryrun/S2-2026/run-20261128-built/run_manifest.json"
DRY_PILOT = REPO_ROOT / "study2_runs/_dryrun/S2-PILOT/run-20261128-built/run_manifest.json"
CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
REP2 = ("s2b", "s2x", "s2l", "s2xl")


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


def records(run_id: str) -> list:
    return [r for f in sorted(glob.glob(str(REPO_ROOT / "study2_runs/S2-PILOT" / run_id / "*" / "*.json")))
            for r in json.loads(Path(f).read_text(encoding="utf-8"))]


def est_tokens(manifest_path: Path) -> dict:
    m = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    return {tuple(k.split("|")[:2]): v["estimated_input_tokens_mean"] for k, v in m["token_counts"].items()}


def summarise(run_id: str) -> dict:
    recs = records(run_id)
    model = recs[0]["model_id"]
    cfg = s2cfg.MODELS[model]
    prices = cfg["prices_usd_per_m"]
    by_code = {}
    for r in recs:
        by_code.setdefault(r["condition_code"], []).append(r)
    per_code = {}
    for code, rs in by_code.items():
        costs = [split_cost(r["usage"], cfg["provider"], prices) for r in rs]
        per_code[code] = {
            "calls": len(rs),
            "input_tokens_mean": statistics.mean((r["usage"].get("input_tokens") or 0)
                                                 + ((r["usage"].get("cache_creation_input_tokens") or 0)
                                                    + (r["usage"].get("cache_read_input_tokens") or 0)
                                                    if cfg["provider"] == "anthropic" else 0) for r in rs),
            "input_cost_mean": statistics.mean(c[0] for c in costs),
            "output_cost_mean": statistics.mean(c[1] for c in costs),
        }
    events = [json.loads(l) for l in (REPO_ROOT / "study2_runs/S2-PILOT" / run_id / "events.jsonl")
              .read_text(encoding="utf-8").splitlines()]
    lat = [r["latency_ms"] for r in recs if r["latency_ms"] is not None]
    reasoning = [r["usage"].get("reasoning_tokens") for r in recs]
    total_cost = sum(sum(split_cost(r["usage"], cfg["provider"], prices)) for r in recs)
    return {
        "run_id": run_id, "model": model, "role": cfg["role"], "calls": len(recs),
        "valid": sum(1 for r in recs if r["valid"]), "invalid": sum(1 for r in recs if not r["valid"] and not r["transport_failure"]),
        "transport_failures": sum(1 for r in recs if r["transport_failure"]),
        "retries": sum(r["retry_count"] or 0 for r in recs),
        "examples": [{"condition": r["condition_code"], "raw_response_text": r["raw_response_text"],
                      "parsed": r["predicted_emotion"]} for r in recs[:3]],
        "missing_fields_lists": dict(Counter(", ".join(r["missing_fields"]) or "(none)" for r in recs)),
        "latency_ms": {"median": statistics.median(lat), "mean": round(statistics.mean(lat)), "max": max(lat)} if lat else None,
        "output_tokens": {"min": min(r["usage"]["output_tokens"] for r in recs),
                          "max": max(r["usage"]["output_tokens"] for r in recs),
                          "mean": statistics.mean(r["usage"]["output_tokens"] for r in recs)},
        "reasoning_tokens": {"reported": sum(1 for x in reasoning if x is not None),
                             "sum": sum(x or 0 for x in reasoning), "max": max((x or 0) for x in reasoning)},
        "finish_reasons": dict(Counter(r["finish_reason"] for r in recs)),
        "model_strings": dict(Counter(r["provider_model_string"] for r in recs)),
        "cache": {"write_tokens": sum(r["usage"].get("cache_creation_input_tokens") or 0 for r in recs),
                  "read_tokens": sum(r["usage"].get("cache_read_input_tokens") or 0 for r in recs)},
        "provider_cost_usd": sum(r["usage"].get("provider_cost_usd") or 0 for r in recs)
        if any(r["usage"].get("provider_cost_usd") is not None for r in recs) else None,
        "measured_cost_usd": total_cost, "measured_cost_per_call": total_cost / len(recs),
        "estimated_cost_per_call": cfg.get("estimated_cost_per_call_usd"),
        "per_code": per_code, "pauses": [e for e in events if e["event"] == "pause"],
        "decoding": cfg["decoding"],
    }


def research_cost(summary: dict) -> dict:
    research, pilot = est_tokens(DRY_RESEARCH), est_tokens(DRY_PILOT)
    pc = summary["per_code"]
    def cell_cost(culture, code, calls):
        ratio = research[(culture, code)] / pilot[("german", code)]
        return calls * (pc[code]["input_cost_mean"] * ratio + pc[code]["output_cost_mean"])
    rep1 = sum(cell_cost(c, code, 400) for (c, code) in research)
    rep2 = sum(cell_cost(c, code, 400) for (c, code) in research if c in CUE_CONTEXTS and code in REP2)
    out = {"rep1": rep1 * (1 + RETRY_MARGIN)}
    if summary["role"] != "continuity":
        out["rep2"] = rep2 * (1 + RETRY_MARGIN)
    out["expected"] = sum(out.values())
    out["proposed_ceiling"] = out["expected"] * CEILING_FACTOR
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pilot summary and measured cost table (offline)")
    ap.add_argument("--runs", nargs="+", required=True)
    args = ap.parse_args(argv)
    out = []
    for run in args.runs:
        s = summarise(run)
        s["research_cost"] = research_cost(s)
        out.append(s)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
