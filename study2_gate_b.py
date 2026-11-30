"""
Emometria, Study 2 Gate B material without spending (Mission Section 5, integration item 4).

Writes docs/STUDY2_GATE_B.md: model availability (Study 1 identifiers and the
current candidates), the shortlist with one recommended pair, the decoding table,
token counts per condition for Germany, and the cost table for the pilot,
replicate 1, replicate 2 and the continuity run.

Inputs (all offline once collected):
  docs/gate_b/openrouter_models_<date>.json   trimmed snapshot of the public OpenRouter
                                              model list (GET /api/v1/models, no key)
  study2_runs/_dryrun/S2-2026/<run>/run_manifest.json   offline dry run, token estimates
  study2_runs/_dryrun/S2-PILOT/<run>/run_manifest.json  offline pilot dry run
Token counts are estimates (characters / 4) until Anthropic's free counter and the pilot
replace them; prices are list prices on the retrieval date.

    python study2_gate_b.py
"""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SNAPSHOT = REPO_ROOT / "docs" / "gate_b" / "openrouter_models_2026-11-28.json"
DRY_RESEARCH = REPO_ROOT / "study2_runs/_dryrun/S2-2026/run-20261128-provisional/run_manifest.json"
DRY_PILOT = REPO_ROOT / "study2_runs/_dryrun/S2-PILOT/run-20261128-provisional/run_manifest.json"
OUT = REPO_ROOT / "docs" / "STUDY2_GATE_B.md"

CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
REP2_CODES = ("s2b", "s2x", "s2l", "s2xl")
RETRY_MARGIN = 0.05
EXPECTED_OUTPUT_TOKENS = 2   # one label word; Study 1 records show 1 to 2 output tokens
CODES = ("s2a", "s2b", "s2x", "s2l", "s2xl", "s2m", "s2h")

# Anthropic SDK list prices (USD per 1M tokens) from the Claude API reference (cached
# 2026-11-03); cache write is the 5-minute write (1.25 x input), cache read 0.1 x input
# unless stated. Minimum cacheable prefix in tokens from the same reference.
ANTHROPIC_SDK = {
    "claude-sonnet-4-6": {"input": 3.00, "output": 15.00, "cache_write": 3.75, "cache_read": 0.30, "min_cache": 1024},
    "claude-haiku-4-5": {"input": 1.00, "output": 5.00, "cache_write": 1.25, "cache_read": 0.10, "min_cache": 4096},
    "claude-opus-4-6": {"input": 5.00, "output": 25.00, "cache_write": 6.25, "cache_read": 0.50, "min_cache": 4096},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10, "min_cache": 512},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01, "min_cache": 512},
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20, "min_cache": 512},
}

TEMP_400_V2026 = ("temperature 0 accepted only with anthropic-version 2023-06-01; the installed SDK "
                  "(anthropic 2.14.0) sends 2026-10-21, under which any temperature field returns 400, so "
                  "the model entry sets anthropic_version 2023-06-01")
CANDIDATES = [
    # family, id, path, status, temperature, reasoning control, output-limit semantics, verdict
    ("Anthropic", "claude-sonnet-4-6", "Anthropic SDK", "Active (model reference); account access confirmed only by the pilot",
     TEMP_400_V2026, "thinking is off when the thinking parameter is omitted",
     "max_tokens counts visible text only (no thinking)", "RECOMMENDED"),
    ("Anthropic", "claude-haiku-4-5", "Anthropic SDK", "Active",
     TEMP_400_V2026, "thinking off by default", "visible text only", "alternative (cheaper, older)"),
    ("Anthropic", "claude-sonnet-5-5", "Anthropic SDK", "Active, newest Sonnet",
     "rejects non-default sampling: temperature 0 returns 400", "thinking off only with {type: between_tools}",
     "visible text only when between_tools", "excluded under protocol 3.6 (temperature 0)"),
    ("Anthropic", "claude-opus-5-5", "Anthropic SDK", "Active, newest Opus",
     "rejects sampling parameters (400)", "thinking cannot be disabled (effort low is the minimum)",
     "thinking tokens count toward max_tokens", "excluded (temperature; reasoning not disableable)"),
    ("Anthropic", "claude-haiku-5-5", "Anthropic SDK", "Active, newest Haiku",
     "rejects non-default sampling (400)", "thinking can be disabled at effort high or below",
     "visible text only when disabled", "excluded under protocol 3.6 (temperature 0)"),
    ("OpenAI", "openai/gpt-6.2-sol", "OpenRouter", "listed 2026-11-17, not marked preview",
     "temperature not in supported_parameters", "reasoning effort none (OpenRouter)",
     "reasoning tokens count toward max_tokens", "excluded under protocol 3.6 (temperature 0)"),
    ("OpenAI", "openai/gpt-6.1-terra", "OpenRouter", "listed 2026-10-26, not marked preview",
     "temperature not in supported_parameters", "reasoning effort none (OpenRouter)",
     "reasoning tokens count toward max_tokens", "excluded under protocol 3.6 (temperature 0)"),
    ("Google", "google/gemini-4-neon", "OpenRouter", "listed 2026-11-18, not marked preview in id, name or description",
     "temperature supported", "reasoning {effort: none}; OpenRouter maps an unsupported level to the nearest one, "
     "so the pilot must show reasoning_tokens = 0", "reasoning tokens count toward max_tokens", "RECOMMENDED"),
    ("Google", "google/gemini-4-hydrogen", "OpenRouter", "listed 2026-11-12, not marked preview",
     "temperature supported", "as Gemini 4 Neon", "as Gemini 4 Neon", "alternative (cheaper)"),
    ("Google", "google/gemini-4-carbon", "OpenRouter", "listed 2026-11-10, not marked preview",
     "temperature supported", "as Gemini 4 Neon", "as Gemini 4 Neon", "alternative (frontier tier)"),
    ("Google", "google/gemini-4-argon", "OpenRouter", "listed 2026-10-13, flagship reasoning model",
     "temperature supported", "reasoning model; disabling not documented", "as Gemini 4 Neon",
     "not preferred (reasoning-first)"),
]

STUDY1_IDS = [
    ("claude-opus-4-6", "Anthropic SDK", "Study 1 SDK id (primary_run_data/claude-opus-4-6, not the manuscript's copy)"),
    ("anthropic/claude-opus-4.6", "OpenRouter", "manuscript copy (results/anthropic--claude-opus-4.6); continuity candidate"),
    ("openai/gpt-4o", "OpenRouter", "manuscript copy (results/openai--gpt-4o)"),
    ("google/gemini-3-flash-preview", "OpenRouter", "manuscript copy (results/google--gemini-3-flash-preview)"),
]

# The recommended configuration per model (written into study2_config.MODELS after CP1).
DECODING = {
    "claude-sonnet-4-6": {"provider": "anthropic", "decoding": {"temperature": 0, "max_tokens": 16,
                                                                "anthropic_version": "2023-06-01", "extra": {}},
                          "note": "thinking parameter omitted (off); Study 1 output limit"},
    "google/gemini-4-neon": {"provider": "openrouter", "decoding": {"temperature": 0, "max_tokens": 16,
                                                                    "extra": {"reasoning": {"effort": "none"}}},
                             "note": "if the pilot shows reasoning tokens or truncated answers, the smallest "
                                     "documented level with a larger max_tokens is set in rc2 and recorded"},
    "anthropic/claude-opus-4.6": {"provider": "openrouter", "decoding": {"temperature": 0, "max_tokens": 16, "extra": {}},
                                  "note": "continuity run; identical to the Study 1 request except the system prompts"},
}


def load_snapshot():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    return data, {m["id"]: m for m in data["models"]}


def or_prices(m):
    p = m["pricing"]
    f = lambda k: float(p.get(k) or 0) * 1e6
    return {"input": f("prompt"), "output": f("completion"), "cache_read": f("input_cache_read"),
            "cache_write": f("input_cache_write")}


def prices_for(model_id, snap):
    if model_id in ANTHROPIC_SDK:
        return ANTHROPIC_SDK[model_id], "Claude API reference, cached 2026-11-03"
    return or_prices(snap[model_id]), "OpenRouter listing, 2026-11-28"


def cells(manifest_path):
    m = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    out = {}
    for key, tc in m["token_counts"].items():
        culture, code, _ = key.split("|")
        out[(culture, code)] = {"calls": tc["calls"], "tokens": tc["estimated_input_tokens_total"],
                                "system_tokens": math.ceil(tc["system_chars"] / 4)}
    return out


def scope_cells(research, scope):
    if scope == "rep2":
        return {k: v for k, v in research.items() if k[0] in CUE_CONTEXTS and k[1] in REP2_CODES}
    return research


def cost(cell_map, prices, output_tokens, caching=False, min_cache=None):
    total = 0.0
    for c in cell_map.values():
        n, tok, sys_t = c["calls"], c["tokens"], c["system_tokens"]
        if caching and min_cache and sys_t >= min_cache:
            user_t = tok - n * sys_t
            inp = sys_t * prices["cache_write"] + (n - 1) * sys_t * prices["cache_read"] + user_t * prices["input"]
        else:
            inp = tok * prices["input"]
        total += (inp + n * output_tokens * prices["output"]) / 1e6
    return total * (1 + RETRY_MARGIN)


def build() -> str:
    snap_meta, snap = load_snapshot()
    research, pilot = cells(DRY_RESEARCH), cells(DRY_PILOT)
    L = ["# Study 2 Gate B material (no money spent)", "",
         f"Prepared {date.today().isoformat()} for Checkpoint 1. Model availability comes from the public OpenRouter "
         f"model list ({snap_meta['models_listed']} models, retrieved {snap_meta['retrieved']}, response sha256 "
         f"`{snap_meta['full_response_sha256'][:16]}...`, trimmed copy in `docs/gate_b/`) and from the Claude API "
         "model reference. No API key was used: `.env` does not exist in Phase 1, so Anthropic `models.list()` and the "
         "free token counter were not called; access on the PI's accounts is confirmed by the pilot (protocol 3.5).", "",
         "## 1. The temperature constraint", "",
         "Protocol Section 3.6 fixes temperature 0. On the current provider surfaces this rules out the newest models "
         "of two families:", "",
         "- Anthropic: models from Claude 4.7 on accept only default sampling, and API version 2026-10-21 (sent by the "
         "installed SDK, anthropic 2.14.0) rejects any `temperature` field on every model. Temperature 0 is available "
         "only on Claude Sonnet 4.6, Opus 4.6 and Haiku 4.5, with the request pinned to anthropic-version 2023-06-01 "
         "(implemented as a per-model setting; see `study2_providers.request_headers`).",
         "- OpenAI (via OpenRouter): no current text model lists `temperature` among its supported parameters; the most "
         "recent one that does is GPT-4o (the Study 1 model).",
         "- Google (via OpenRouter): the Gemini 4 models list `temperature`.", "",
         "Mission Section 4 item 11 says to report this before the freeze and not to fall back silently. The "
         "recommendation below keeps temperature 0 as registered; choosing the newest models instead would need "
         "protocol version 1.2 (decoding at the provider default), which is the PI's decision.", "",
         "## 2. Study 1 identifiers", "", "| identifier | path | served | temperature | role |", "|---|---|---|---|---|"]
    for mid, path, role in STUDY1_IDS:
        if path == "OpenRouter":
            m = snap.get(mid)
            served = "yes (listed)" if m else "not listed"
            temp = "supported" if m and "temperature" in m["supported_parameters"] else "n/a"
        else:
            served = ("Active in the Claude API model reference; not checked against the account in Phase 1 (no key in "
                      ".env). A free models.list call on 28 November 2026, made before this mission at the PI's "
                      "request with the key stored in the desktop GUI, listed it.")
            temp = "only with anthropic-version 2023-06-01"
        L.append(f"| `{mid}` | {path} | {served} | {temp} | {role} |")
    L += ["", "Continuity run: the manuscript's Claude copy was produced with `anthropic/claude-opus-4.6` on OpenRouter, "
          "which is still listed, so the continuity run is available with that exact identifier (decision 4: the PI "
          "answers yes or no at CP1).", "",
          "## 3. Shortlist", "",
          "Rule (Mission Section 4 item 10): per provider family, the most recent generally available model not marked "
          "preview, beta or experimental, whose reasoning can be disabled or limited, whose output limit does not count "
          "hidden reasoning (or with the budget documented), on an existing code path, at an affordable price; plus the "
          "registered decoding (temperature 0).", "",
          "| family | identifier | path | release status | temperature | reasoning control | output-limit semantics | "
          "prices in / out / cache read (USD per 1M) | verdict |", "|---|---|---|---|---|---|---|---|---|"]
    for fam, mid, path, status, temp, reas, outsem, verdict in CANDIDATES:
        p, _ = prices_for(mid, snap)
        L.append(f"| {fam} | `{mid}` | {path} | {status} | {temp} | {reas} | {outsem} | "
                 f"{p['input']:.3g} / {p['output']:.3g} / {p['cache_read']:.3g} | **{verdict}** |")
    L += ["", "**Recommended pair:** `claude-sonnet-4-6` (Anthropic SDK) and `google/gemini-4-neon` (OpenRouter): two "
          "provider families, both accept temperature 0, both can run without reasoning, both on existing code paths. "
          "Neither is presented as identically configured: Sonnet 4.6 runs on an older API version with thinking off; "
          "Gemini 4 Neon runs with reasoning effort none, whose effect the pilot must confirm (reasoning tokens 0).", "",
          "Alternatives the PI may name instead: `claude-haiku-4-5` (cheaper, older), `google/gemini-4-hydrogen` "
          "(cheaper). With a protocol change to provider-default sampling: `claude-sonnet-5-5` (between_tools) and "
          "`openai/gpt-6.2-sol` (reasoning none).", "",
          "## 4. Decoding table", "", "| model | path | temperature | max_tokens | reasoning | other | note |",
          "|---|---|---|---|---|---|---|"]
    for mid, cfg in DECODING.items():
        d = cfg["decoding"]
        reas = json.dumps(d["extra"].get("reasoning")) if d["extra"].get("reasoning") else "not sent"
        other = f"anthropic-version {d['anthropic_version']}" if d.get("anthropic_version") else "none"
        L.append(f"| `{mid}` | {cfg['provider']} | {d['temperature']} | {d['max_tokens']} | {reas} | {other} | {cfg['note']} |")
    L += ["", "All three keep Study 1's output limit of 16 tokens. The Anthropic cache mechanism (`cache_control: "
          "ephemeral` on the system block) is sent on every Anthropic SDK request with a system prompt, as in Study 1; "
          "OpenRouter requests carry no cache marker, as in Study 1.", "",
          "## 5. Token counts per condition, Germany (provisional)", "",
          "Offline dry run on prompts built from the **proposed** partition (`--provisional`, outside prompts/study2/); "
          "estimate = characters / 4, not a provider count. Anthropic's free counter replaces it once keys are in "
          "`.env`, the pilot replaces both with measured usage.", "",
          "| condition | calls | system tokens (est.) | mean input tokens per call (est.) | total input tokens (est.) |",
          "|---|---|---|---|---|"]
    for code in CODES:
        c = research.get(("german", code))
        if c:
            L.append(f"| {code} | {c['calls']} | {c['system_tokens']} | {c['tokens'] / c['calls']:.0f} | {c['tokens']:,} |")
    scopes = {"pilot (20 synthetic x 7 conditions, Germany)": pilot,
              "replicate 1 (5 x 7 x 400 + 3 x 400)": research,
              "replicate 2 (5 x 4 x 400)": scope_cells(research, "rep2")}
    calls = {k: sum(c["calls"] for c in v.values()) for k, v in scopes.items()}
    toks = {k: sum(c["tokens"] for c in v.values()) for k, v in scopes.items()}
    L += ["", "## 6. Cost table", "",
          f"Calls: pilot {calls['pilot (20 synthetic x 7 conditions, Germany)']:,}; replicate 1 "
          f"{calls['replicate 1 (5 x 7 x 400 + 3 x 400)']:,}; replicate 2 {calls['replicate 2 (5 x 4 x 400)']:,} per model; "
          f"continuity {calls['replicate 1 (5 x 7 x 400 + 3 x 400)']:,} (same scope as replicate 1). Estimated input "
          f"tokens: pilot {toks['pilot (20 synthetic x 7 conditions, Germany)']:,}, replicate 1 "
          f"{toks['replicate 1 (5 x 7 x 400 + 3 x 400)']:,}, replicate 2 {toks['replicate 2 (5 x 4 x 400)']:,}. "
          f"Every figure includes a {RETRY_MARGIN:.0%} retry margin. 'At limit' bills every call at the full output "
          f"limit (16 tokens, the upper bound without reasoning); 'expected' bills {EXPECTED_OUTPUT_TOKENS} output "
          "tokens. The caching column assumes one 5-minute cache write per cell and reads afterwards (interleaving "
          "reuses each condition's system prompt every few seconds), only where the estimated system prompt reaches the "
          "model's minimum cacheable length; it is a lower bound that holds only without pauses longer than 5 minutes. "
          "Hidden reasoning tokens, if a model bills any, are not included and are measured by the pilot.", "",
          "| model | role | scope | no caching, at limit | no caching, expected | caching, expected | price source |",
          "|---|---|---|---|---|---|---|"]
    plan = [("claude-sonnet-4-6", "primary", True), ("google/gemini-4-neon", "primary", False),
            ("anthropic/claude-opus-4.6", "continuity", False),
            ("claude-haiku-4-5", "alternative", True), ("google/gemini-4-hydrogen", "alternative", False)]
    totals = {}
    for mid, role, sdk in plan:
        p, src = prices_for(mid, snap)
        min_cache = ANTHROPIC_SDK.get(mid, {}).get("min_cache") if sdk else None
        use = {"continuity (15,200 calls)": research} if role == "continuity" else scopes
        for scope, cm in use.items():
            a = cost(cm, p, 16)
            e = cost(cm, p, EXPECTED_OUTPUT_TOKENS)
            cc = cost(cm, p, EXPECTED_OUTPUT_TOKENS, caching=True, min_cache=min_cache) if sdk else None
            totals.setdefault((mid, role), [0, 0, 0])
            t = totals[(mid, role)]
            t[0] += a
            t[1] += e
            t[2] += cc if cc is not None else e
            L.append(f"| `{mid}` | {role} | {scope} | {a:,.2f} | {e:,.2f} | "
                     f"{f'{cc:,.2f}' if cc is not None else 'n/a'} | {src} |")
    L += ["", "Totals (USD, with retry margin):", "", "| model | role | no caching, at limit | no caching, expected | "
          "with caching where possible, expected |", "|---|---|---|---|---|"]
    for (mid, role), t in totals.items():
        L.append(f"| `{mid}` | {role} | {t[0]:,.2f} | {t[1]:,.2f} | {t[2]:,.2f} |")
    rec = [totals[("claude-sonnet-4-6", "primary")], totals[("google/gemini-4-neon", "primary")]]
    cont = totals[("anthropic/claude-opus-4.6", "continuity")]
    L += ["", f"**Recommended pair, pilot + replicate 1 + replicate 2:** {rec[0][0] + rec[1][0]:,.2f} USD at the output "
          f"limit, {rec[0][1] + rec[1][1]:,.2f} USD expected without caching, {rec[0][2] + rec[1][2]:,.2f} USD with "
          f"Anthropic caching. **With the continuity run:** {rec[0][0] + rec[1][0] + cont[0]:,.2f} USD at the limit, "
          f"{rec[0][1] + rec[1][1] + cont[1]:,.2f} USD expected.", "",
          "The ceiling is the PI's decision at CP1; the runner pauses at 90 percent of it, counting the pilot and the "
          "research run together. The table is recomputed from measured pilot usage before CP2."]
    return "\n".join(L) + "\n"


DRY_BUILT = REPO_ROOT / "study2_runs/_dryrun/S2-2026/run-20261128-built/run_manifest.json"
DRY_BUILT_PILOT = REPO_ROOT / "study2_runs/_dryrun/S2-PILOT/run-20261128-built/run_manifest.json"
COUNTS_DIR = REPO_ROOT / "study2_runs/_dryrun/token_counts"
FINAL_OUT = REPO_ROOT / "docs" / "STUDY2_COST_ESTIMATE.md"
MIN_CACHE = {"claude-sonnet-4-6": 1024, "claude-sonnet-5-5": 512}


def final_cells(model_id: str, cfg: dict, scope: str) -> tuple:
    """Per-cell calls, input tokens and system tokens for one model; returns (cells, token source)."""
    built = cells(DRY_BUILT if scope != "pilot" else DRY_BUILT_PILOT)
    counts_path = COUNTS_DIR / f"{model_id.replace('/', '--').replace(':', '-')}.json"
    if cfg["provider"] == "anthropic" and counts_path.is_file():
        counted = json.loads(counts_path.read_text(encoding="utf-8"))["counts"]
        out = {}
        for (culture, code), c in built.items():
            key = f"{'german' if scope == 'pilot' else culture}|{code}"
            mean = counted[key]["input_tokens_mean"]
            ratio = mean / (c["tokens"] / c["calls"])
            out[(culture, code)] = {"calls": c["calls"], "tokens": mean * c["calls"],
                                    "system_tokens": c["system_tokens"] * ratio}
        source = "Anthropic count_tokens on the built prompts (10 items per cell; pilot: German means)"
    else:
        out = built
        source = "characters / 4 on the built prompts (estimate; the pilot measures)"
    if scope == "rep2":
        out = {k: v for k, v in out.items() if k[0] in CUE_CONTEXTS and k[1] in REP2_CODES}
    return out, source


def build_final() -> tuple:
    import study2_config as s2cfg
    lines = ["# Study 2 cost estimate for the final model set (before the pilot)", "",
             "Model set, roles and decoding as decided at CP1 (docs/CP1_REPLY.md Section 5; study2_config.MODELS). "
             "Prompts: the build from the approved decisions file (prompts/study2/). Token counts: Anthropic "
             "count_tokens (free) for the two Anthropic SDK models; characters / 4 for the OpenRouter models. "
             f"Output: {EXPECTED_OUTPUT_TOKENS} tokens per call expected, 16 at the limit; no reasoning tokens assumed "
             f"(the pilot measures them). Every figure includes a {RETRY_MARGIN:.0%} retry margin. Caching: Anthropic "
             "SDK models only, one 5-minute write per cell and reads afterwards where the system prompt reaches the "
             "model's minimum cacheable length (lower bound). The pilot replaces these figures with measured ones; "
             "per-model ceilings are proposed at CP2.", "",
             "| model | role | scope | calls | input tokens | no caching, expected | no caching, at limit | caching, expected | token source |",
             "|---|---|---|---|---|---|---|---|---|"]
    per_call, totals = {}, {}
    for mid, cfg in s2cfg.MODELS.items():
        scopes = ["pilot", "rep1"] + ([] if cfg["role"] == "continuity" else ["rep2"])
        p = cfg["prices_usd_per_m"]
        for scope in scopes:
            cm, source = final_cells(mid, cfg, scope)
            n = sum(c["calls"] for c in cm.values())
            tok = sum(c["tokens"] for c in cm.values())
            e = cost(cm, p, EXPECTED_OUTPUT_TOKENS)
            a = cost(cm, p, 16)
            cc = cost(cm, p, EXPECTED_OUTPUT_TOKENS, caching=True, min_cache=MIN_CACHE.get(mid)) if mid in MIN_CACHE else None
            t = totals.setdefault(mid, {"role": cfg["role"], "expected": 0.0, "limit": 0.0, "caching": 0.0})
            t["expected"] += e
            t["limit"] += a
            t["caching"] += cc if cc is not None else e
            if scope == "pilot":
                per_call[mid] = e / (1 + RETRY_MARGIN) / n
            lines.append(f"| `{mid}` | {cfg['role']} | {scope} | {n:,} | {tok:,.0f} | {e:,.2f} | {a:,.2f} | "
                         f"{f'{cc:,.2f}' if cc is not None else 'n/a'} | {source} |")
    lines += ["", "| model | role | total, expected | total, at limit | total with caching where possible | "
              "estimated cost per pilot call (no caching, expected) |", "|---|---|---|---|---|---|"]
    for mid, t in totals.items():
        lines.append(f"| `{mid}` | {t['role']} | {t['expected']:,.2f} | {t['limit']:,.2f} | {t['caching']:,.2f} | "
                     f"{per_call[mid]:.6f} |")
    by_role = {}
    for mid, t in totals.items():
        if s2cfg.MODELS[mid].get("reserve_for"):
            continue
        by_role[t["role"]] = by_role.get(t["role"], 0.0) + t["expected"]
    reserve = [m for m in totals if s2cfg.MODELS[m].get("reserve_for")]
    orouter = sum(t["expected"] for m, t in totals.items() if s2cfg.MODELS[m]["provider"] == "openrouter"
                  and not s2cfg.MODELS[m].get("reserve_for"))
    lines += ["", "Expected cost by role (no caching; the reserve "
              f"{', '.join(reserve)} counted only for its pilot, which is in its row above): "
              + "; ".join(f"{r} {v:,.2f} USD" for r, v in by_role.items())
              + f"; all roles {sum(by_role.values()):,.2f} USD against the ceiling of {s2cfg.TOTAL_CEILING_USD:.0f} USD.",
              "", f"OpenRouter share (expected, without the reserve): {orouter:,.2f} USD. The OpenRouter key reports a "
              "limit of 250 USD of its own (checked on 28 November 2026 with the free key endpoint).", ""]
    return "\n".join(lines) + "\n", per_call


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if "--final" in argv:
        text, per_call = build_final()
        FINAL_OUT.write_text(text, encoding="utf-8")
        print(f"Wrote {FINAL_OUT}")
        for m, v in per_call.items():
            print(f"  {m}: estimated cost per pilot call {v:.6f} USD")
        return 0
    OUT.write_text(build(), encoding="utf-8")
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
