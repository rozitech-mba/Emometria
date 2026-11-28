"""
Emometria, Study 2 input-token counts from Anthropic's free token-count endpoint.

For each requested context and condition, counts the input tokens of the exact
request the runner would send (system prompt with cache_control, Study 1 C3
user message) for the first --sample items, and writes the counts to
study2_runs/_dryrun/token_counts/<model_subdir>.json. The endpoint is free;
it needs ANTHROPIC_API_KEY in .env. OpenRouter models have no free counter:
use the offline dry run of run_study2.py (characters / 4, labelled estimate).

    python study2_token_count.py --model <anthropic model id> --contexts german --sample 20
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from pathlib import Path

from dotenv import load_dotenv

import study2_config as s2cfg
import study2_providers as providers
from run_experiment import CULTURES, model_subdir, read_json
from run_study2 import (DEFAULT_PROMPTS_DIR, DEFAULT_RUNS_ROOT, REPO_ROOT, built_conditions, load_prompt,
                        user_message_for, utc_now)


def count(client, model: str, contexts, codes, prompts_dir: Path, data_dir: Path, sample: int) -> dict:
    out = {"model": model, "method": "anthropic messages.count_tokens", "sample_items": sample,
           "created_utc": utc_now(), "counts": {}}
    for culture in contexts:
        items = read_json(Path(data_dir) / CULTURES[culture]["file"])[:sample]
        built = built_conditions(prompts_dir, culture)
        for code in [c for c in codes if built is None or c in built]:
            system, prompt_sha = load_prompt(prompts_dir, culture, code)
            values = []
            for item in items:
                body = providers.build_request_body("anthropic", model, system,
                                                    user_message_for(item["text_eng"]),
                                                    {"temperature": 0, "max_tokens": 16})
                r = client.messages.count_tokens(model=model, system=body["system"],
                                                 messages=body["messages"])
                values.append(r.input_tokens)
            out["counts"][f"{culture}|{code}"] = {
                "prompt_sha256": prompt_sha, "n": len(values),
                "input_tokens_mean": round(statistics.mean(values), 1) if values else None,
                "input_tokens_min": min(values) if values else None,
                "input_tokens_max": max(values) if values else None,
            }
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Count Study 2 input tokens (Anthropic, free endpoint)")
    p.add_argument("--model", required=True)
    p.add_argument("--contexts", nargs="+", choices=list(s2cfg.CONTEXT_ORDER), default=list(s2cfg.CONTEXT_ORDER))
    p.add_argument("--conditions", nargs="+", choices=list(s2cfg.CONDITION_CODES),
                   default=list(s2cfg.CONDITION_CODES))
    p.add_argument("--prompts-dir", default=str(DEFAULT_PROMPTS_DIR))
    p.add_argument("--data-dir", default=str(REPO_ROOT / "data"))
    p.add_argument("--sample", type=int, default=20)
    args = p.parse_args(argv)
    load_dotenv(REPO_ROOT / ".env")
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        print("ANTHROPIC_API_KEY is not set; put it in .env (never on the command line).")
        return 2
    client = providers.make_client("anthropic", key)
    result = count(client, args.model, args.contexts, args.conditions, Path(args.prompts_dir),
                   Path(args.data_dir), args.sample)
    dest = DEFAULT_RUNS_ROOT / "_dryrun" / "token_counts" / f"{model_subdir(args.model)}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
