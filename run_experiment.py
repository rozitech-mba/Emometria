"""
Emometria — Experiment Runner
=============================

Runs four conditions across six cultures using Claude Opus 4.6:
  1. No context        — bare classification, no country
  2. Country label     — CuLEmo-style "You live in {country}"
  3. Rich prompt       — culturally enriched system prompt, no citations
  4. Rich prompt cited — same with inline academic citations

Usage:
  python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs --api-key sk-...
  python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs --api-key sk-... --culture german --condition 3
  python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs --api-key sk-... --max-items 50
  python run_experiment.py --data-dir ./data --prompts-dir ./prompts --output-dir ./runs --api-key sk-... --dry-run
"""

import argparse
import json
import os
import time
import sys
from pathlib import Path
from datetime import datetime

import requests

import anthropic
from dotenv import load_dotenv

import config

load_dotenv()


def read_json(filepath: Path):
    """Read a JSON file, falling back to cp1252 if UTF-8 fails."""
    raw = filepath.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    return json.loads(text)


# ---------------------------------------------------------------------------
# Culture mapping
# ---------------------------------------------------------------------------

CULTURES = {
    "amharic":  {"country": "Ethiopia",                    "file": "amharic_eng.json"},
    "arabic":   {"country": "United Arab Emirates",        "file": "arabic_eng.json"},
    "english":  {"country": "United States of America",    "file": "english_eng.json"},
    "german":   {"country": "Germany",                     "file": "german_eng.json"},
    "hindi":    {"country": "India",                       "file": "hindi_eng.json"},
    "spanish":  {"country": "Mexico",                      "file": "spanish_eng.json"},
}

CONDITIONS = [1, 2, 3, 4]

VALID_EMOTIONS = {"anger", "fear", "sadness", "joy", "guilt", "neutral"}


def model_subdir(model: str) -> str:
    """Sanitize a model ID for use as a filesystem directory name."""
    return model.replace("/", "--").replace("\\", "--").replace(":", "-")


# ---------------------------------------------------------------------------
# Classification instruction (shared across conditions)
# ---------------------------------------------------------------------------

CLASSIFICATION_INSTRUCTION = (
    "Choose the best emotion you feel for the given question. "
    "Pick a response only from the following words: anger, fear, sadness, joy, guilt, or neutral."
    "Return ONLY a single emotion word without further explanation."
    "Do NOT return multiple emotions or a list."
    "If you are unsure, choose the most likely emotion out of: anger, fear, sadness, joy, guilt, or neutral."
)

# ---------------------------------------------------------------------------
# System prompts — loaded from files
# ---------------------------------------------------------------------------

def load_system_prompts(prompts_dir: Path) -> dict:
    """
    Load cultural system prompts from text files.

    Expected files in prompts_dir:
      usa_uncited.txt, usa_cited.txt,
      germany_uncited.txt, germany_cited.txt,
      uae_uncited.txt, uae_cited.txt,
      ethiopia_uncited.txt, ethiopia_cited.txt,
      india_uncited.txt, india_cited.txt,
      mexico_uncited.txt, mexico_cited.txt

    Returns dict keyed by (culture_key, "cited"/"uncited") -> prompt text.
    """
    prompt_keys = {
        "english":  "usa",
        "german":   "germany",
        "arabic":   "uae",
        "amharic":  "ethiopia",
        "hindi":    "india",
        "spanish":  "mexico",
    }
    prompts = {}
    for culture_key, prefix in prompt_keys.items():
        for variant in ("cited", "uncited"):
            filepath = prompts_dir / f"{prefix}_{variant}.txt"
            if filepath.exists():
                prompts[(culture_key, variant)] = filepath.read_text(encoding="utf-8").strip()
            else:
                print(f"  WARNING: Missing prompt file {filepath}", file=sys.stderr)
    return prompts


# ---------------------------------------------------------------------------
# Build messages for each condition
# ---------------------------------------------------------------------------

def build_request(
    condition: int,
    culture_key: str,
    question: str,
    country: str,
    system_prompts: dict,
) -> dict:
    """
    Build the messages/system payload for a single API call.

    Returns dict with keys: "system", "messages"
    """
    if condition == 1:
        # No context at all
        system = None
        user_msg = f"{CLASSIFICATION_INSTRUCTION}\n\n{question}"

    elif condition == 2:
        # CuLEmo-style country label
        system = None
        user_msg = (
            f"You live in {country}, {CLASSIFICATION_INSTRUCTION.lower()}\n\n"
            f"{question}"
        )

    elif condition == 3:
        # Rich cultural prompt, uncited
        system = system_prompts.get((culture_key, "uncited"))
        if system is None:
            raise ValueError(f"Missing uncited prompt for {culture_key}")
        user_msg = f"{CLASSIFICATION_INSTRUCTION}\n\n{question}"

    elif condition == 4:
        # Rich cultural prompt, cited
        system = system_prompts.get((culture_key, "cited"))
        if system is None:
            raise ValueError(f"Missing cited prompt for {culture_key}")
        user_msg = f"{CLASSIFICATION_INSTRUCTION}\n\n{question}"

    else:
        raise ValueError(f"Unknown condition: {condition}")

    return {
        "system": system,
        "messages": [{"role": "user", "content": user_msg}],
    }


# ---------------------------------------------------------------------------
# API call with retry
# ---------------------------------------------------------------------------

def call_api(
    client,
    system,
    messages,
    max_retries: int = 3,
    provider: str = "anthropic",
    model: str = config.DEFAULT_MODEL,
):
    """Call an LLM and return the raw text response and usage stats."""
    if provider == "openrouter":
        return _call_openrouter(client, system, messages, max_retries, model)
    return _call_anthropic(client, system, messages, max_retries, model)


def anthropic_request_body(system, messages, model):
    """The JSON body of a Study 1 Anthropic request (unchanged since 1.0.0)."""
    body = {
        "model": model,
        "max_tokens": config.MAX_TOKENS,
        "temperature": config.TEMPERATURE,
        "messages": messages,
    }
    if system:
        body["system"] = [
            {
                "type": "text",
                "text": system,
                "cache_control": {"type": "ephemeral"},
            }
        ]
    return body


def anthropic_request_kwargs(system, messages, model):
    """SDK keyword arguments for the same body, in the form the pinned SDK accepts.

    The pinned anthropic SDK takes no temperature keyword; study2_providers sends the
    sampling fields through extra_body (merged into the same JSON body) and adds the
    API version recorded for the model in study2_config.py, when one is recorded.
    """
    from study2_config import MODELS, STUDY1_ANTHROPIC_VERSIONS
    from study2_providers import anthropic_sdk_kwargs, request_headers
    decoding = (MODELS.get(model) or {}).get("decoding", {}) if (MODELS.get(model) or {}).get("provider") == "anthropic" else {}
    if not decoding.get("anthropic_version") and model in STUDY1_ANTHROPIC_VERSIONS:   # the Study 1 default model
        decoding = {**decoding, "anthropic_version": STUDY1_ANTHROPIC_VERSIONS[model]}
    return anthropic_sdk_kwargs(anthropic_request_body(system, messages, model), request_headers("anthropic", decoding))


def _call_anthropic(client, system, messages, max_retries, model):
    """Call Anthropic Messages API."""
    kwargs = anthropic_request_kwargs(system, messages, model)

    for attempt in range(max_retries):
        try:
            response = client.messages.create(**kwargs)
            text = response.content[0].text.strip().lower()

            usage = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "cache_creation_input_tokens": getattr(response.usage, "cache_creation_input_tokens", 0),
                "cache_read_input_tokens": getattr(response.usage, "cache_read_input_tokens", 0),
            }
            return text, usage

        except anthropic.RateLimitError:
            wait = 2 ** attempt * 10
            print(f"    Rate limited, waiting {wait}s...", file=sys.stderr)
            time.sleep(wait)
        except anthropic.APIError as e:
            if attempt < max_retries - 1:
                wait = 2 ** attempt * 5
                print(f"    API error: {e}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
            else:
                raise

    raise RuntimeError("Max retries exceeded")


def _call_openrouter(client, system, messages, max_retries, model):
    """Call OpenRouter via requests."""
    session = client  # client is a requests.Session for openrouter

    oai_messages = []
    if system:
        oai_messages.append({"role": "system", "content": system})
    oai_messages.extend(messages)

    payload = {
        "model": model,
        "messages": oai_messages,
        "max_tokens": config.MAX_TOKENS,
        "temperature": config.TEMPERATURE,
    }

    for attempt in range(max_retries):
        try:
            resp = session.post(
                config.OPENROUTER_CHAT_URL,
                json=payload,
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()

            raw = data["choices"][0]["message"]["content"] or ""
            text = raw.strip().lower()
            usage_data = data.get("usage", {})
            usage = {
                "input_tokens": usage_data.get("prompt_tokens", 0) or 0,
                "output_tokens": usage_data.get("completion_tokens", 0) or 0,
                "cache_creation_input_tokens": 0,
                "cache_read_input_tokens": 0,
            }
            return text, usage

        except requests.exceptions.HTTPError as e:
            code = e.response.status_code
            body = e.response.text
            if code == 429:
                wait = 2 ** attempt * 10
                print(f"    Rate limited, waiting {wait}s...", file=sys.stderr)
                time.sleep(wait)
            elif attempt < max_retries - 1:
                wait = 2 ** attempt * 5
                print(f"    API error ({code}): {body}, retrying in {wait}s...",
                      file=sys.stderr)
                time.sleep(wait)
            else:
                raise RuntimeError(f"OpenRouter API error ({code}): {body}")

    raise RuntimeError("Max retries exceeded")


# ---------------------------------------------------------------------------
# Main experiment loop
# ---------------------------------------------------------------------------

def mixed_mode_problem(results: list, dry_run: bool, result_file) -> str:
    """A practice (dry-run) file is never continued by a paid run, nor a paid file by a dry run
    (Codex review of 1.1.0, section 5). Empty string: no problem."""
    dry = sum(1 for r in results if r.get("predicted_emotion") == "DRYRUN")
    if not dry_run and dry:
        return (f"Refused: {result_file} holds {dry} practice (dry-run) predictions; a paid run does not continue "
                f"it. Use another --output-dir for the paid run, or --overwrite to start the file again.")
    if dry_run and dry < len(results):
        return (f"Refused: {result_file} holds paid predictions; a dry run does not add to it or change it. "
                f"Use another --output-dir for the dry run.")
    return ""


def run_experiment(args):
    from study2_guard import refuse_protected_output
    refuse_protected_output(args.output_dir)  # never write into the Study 1 archive or prompts/
    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir) / model_subdir(args.model)
    refuse_protected_output(output_dir)  # the model folder itself, which may be a link (Codex review of 1.1.0)
    prompts_dir = Path(args.prompts_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load system prompts
    print("Loading system prompts...")
    system_prompts = load_system_prompts(prompts_dir)
    print(f"  Loaded {len(system_prompts)} prompt files.")

    # Init API client
    client = None
    if not args.dry_run:
        if args.provider == "openrouter":
            session = requests.Session()
            session.headers.update({
                "Authorization": f"Bearer {args.api_key}",
                "HTTP-Referer": "https://github.com/rozitech-mba/emometria",
                "X-Title": "Emometria",
                "Content-Type": "application/json",
            })
            client = session
        else:
            client = anthropic.Anthropic(api_key=args.api_key)

    # Filter cultures and conditions
    culture_keys = [args.culture] if args.culture else list(CULTURES.keys())
    conditions = [args.condition] if args.condition else CONDITIONS

    # Track totals
    total_calls = 0
    total_input_tokens = 0
    total_output_tokens = 0
    total_cache_write = 0
    total_cache_read = 0

    for culture_key in culture_keys:
        culture_info = CULTURES[culture_key]
        data_file = data_dir / culture_info["file"]

        if not data_file.exists():
            print(f"SKIPPING {culture_key}: {data_file} not found")
            continue

        data = read_json(data_file)
        print(f"\n{'='*60}")
        print(f"Culture: {culture_key} ({culture_info['country']}) — {len(data)} items")
        print(f"{'='*60}")

        for condition in conditions:
            # Check for existing results (resume support)
            result_file = output_dir / f"{culture_key}_condition{condition}.json"
            existing_results = []
            start_idx = 0

            # --rerun-invalid mode: patch invalid entries in existing results
            if args.rerun_invalid:
                if not result_file.exists():
                    print(f"  Condition {condition}: no results file, skipping.")
                    continue
                results = read_json(result_file)
                problem = mixed_mode_problem(results, args.dry_run, result_file)
                if problem:
                    raise SystemExit(problem)
                invalid_indices = [j for j, r in enumerate(results) if not r["valid"]]
                if not invalid_indices:
                    print(f"  Condition {condition}: no invalid predictions, skipping.")
                    continue
                print(f"  Condition {condition}: rerunning {len(invalid_indices)} invalid predictions")

                for count, j in enumerate(invalid_indices):
                    r = results[j]
                    question = r["question"]
                    gold_emotion = r["gold_emotion"]

                    req = build_request(
                        condition=condition,
                        culture_key=culture_key,
                        question=question,
                        country=culture_info["country"],
                        system_prompts=system_prompts,
                    )

                    if count == 0:
                        print(f"    --- SYSTEM PROMPT ---")
                        print(f"    {req['system'][:300] + '...' if req['system'] and len(req['system']) > 300 else req['system']}")
                        print(f"    --- USER MESSAGE ---")
                        print(f"    {req['messages'][0]['content'][:300]}")
                        print(f"    ---------------------")

                    if args.dry_run:
                        predicted = "DRYRUN"
                        usage = {"input_tokens": 0, "output_tokens": 0,
                                 "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
                    else:
                        predicted, usage = call_api(
                            client=client,
                            system=req["system"],
                            messages=req["messages"],
                            provider=args.provider,
                            model=args.model,
                        )
                        total_calls += 1
                        total_input_tokens += usage["input_tokens"]
                        total_output_tokens += usage["output_tokens"]
                        total_cache_write += usage["cache_creation_input_tokens"]
                        total_cache_read += usage["cache_read_input_tokens"]

                    predicted = predicted.strip(".,!?;:'\"").split()[0] if predicted.split() else predicted
                    valid = predicted in VALID_EMOTIONS
                    correct = valid and predicted == gold_emotion

                    old_pred = r["predicted_emotion"]
                    r["predicted_emotion"] = predicted
                    r["valid"] = valid
                    r["correct"] = correct
                    r["usage"] = usage

                    mark = "+" if correct else ("~" if valid else "!")
                    print(f"    [{count+1}/{len(invalid_indices)}] {mark} was={old_pred} now={predicted} gold={gold_emotion}")

                result_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
                valid_count = sum(1 for r in results if r["valid"])
                print(f"    DONE: {valid_count}/{len(results)} now valid")
                continue

            if result_file.exists() and not args.overwrite:
                existing_results = read_json(result_file)
                problem = mixed_mode_problem(existing_results, args.dry_run, result_file)
                if problem:
                    raise SystemExit(problem)
                start_idx = len(existing_results)
                if start_idx >= len(data):
                    print(f"  Condition {condition}: already complete ({start_idx}/{len(data)}), skipping.")
                    continue
                print(f"  Condition {condition}: resuming from item {start_idx}/{len(data)}")
            else:
                print(f"  Condition {condition}: starting fresh")

            results = existing_results

            end_idx = len(data)
            if args.max_items is not None:
                end_idx = min(end_idx, start_idx + args.max_items)

            for i, item in enumerate(data[start_idx:end_idx], start=start_idx):
                question = item["text_eng"]
                gold_emotion = item["emotion_eng"].strip().lower()

                req = build_request(
                    condition=condition,
                    culture_key=culture_key,
                    question=question,
                    country=culture_info["country"],
                    system_prompts=system_prompts,
                )

                if args.dry_run:
                    # Print first item per condition for verification
                    if i == start_idx:
                        print(f"    [DRY RUN] System: {req['system'][:120] + '...' if req['system'] else 'None'}")
                        print(f"    [DRY RUN] User: {req['messages'][0]['content'][:120]}...")
                    predicted = "DRYRUN"
                    usage = {"input_tokens": 0, "output_tokens": 0,
                             "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
                else:
                    predicted, usage = call_api(
                        client=client,
                        system=req["system"],
                        messages=req["messages"],
                        provider=args.provider,
                        model=args.model,
                    )

                    total_calls += 1
                    total_input_tokens += usage["input_tokens"]
                    total_output_tokens += usage["output_tokens"]
                    total_cache_write += usage["cache_creation_input_tokens"]
                    total_cache_read += usage["cache_read_input_tokens"]

                # Normalize: strip punctuation, take first word
                predicted = predicted.strip(".,!?;:'\"").split()[0] if predicted.split() else predicted

                # Validate the prediction
                valid = predicted in VALID_EMOTIONS
                correct = valid and predicted == gold_emotion

                result = {
                    "index": i,
                    "question": question,
                    "gold_emotion": gold_emotion,
                    "gold_sentiment": item["sentiment_eng"].strip().lower(),
                    "predicted_emotion": predicted,
                    "valid": valid,
                    "correct": correct,
                    "usage": usage,
                }
                results.append(result)

                # Log prompt on first item of each condition
                if i == start_idx:
                    print(f"    --- SYSTEM PROMPT ---")
                    print(f"    {req['system'][:300] + '...' if req['system'] and len(req['system']) > 300 else req['system']}")
                    print(f"    --- USER MESSAGE ---")
                    print(f"    {req['messages'][0]['content'][:300]}")
                    print(f"    ---------------------")

                # Per-item logging
                mark = "+" if correct else "-"
                print(f"    [{i+1}/{end_idx}] {mark} predicted={predicted} gold={gold_emotion} q={question[:60]}")

                # Save incrementally every CHECKPOINT_EVERY items
                if (i + 1) % config.CHECKPOINT_EVERY == 0 or i == len(data) - 1:
                    result_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

            # Final save
            result_file.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

            # Condition summary
            total = len(results)
            correct_count = sum(1 for r in results if r["correct"])
            valid_count = sum(1 for r in results if r["valid"])
            print(f"    DONE: {correct_count}/{total} correct ({correct_count/total:.1%}), "
                  f"{valid_count}/{total} valid predictions")

    # Cost summary
    if not args.dry_run and total_calls > 0:
        print(f"\n{'='*60}")
        print(f"COST SUMMARY")
        print(f"{'='*60}")
        print(f"  Provider:               {args.provider}")
        print(f"  Model:                  {args.model}")
        print(f"  Total API calls:        {total_calls:,}")
        print(f"  Input tokens:           {total_input_tokens:,}")
        print(f"  Output tokens:          {total_output_tokens:,}")
        if args.provider == "anthropic":
            input_cost = (total_input_tokens / 1_000_000) * config.PRICE_INPUT_PER_M
            output_cost = (total_output_tokens / 1_000_000) * config.PRICE_OUTPUT_PER_M
            cache_write_cost = (total_cache_write / 1_000_000) * config.PRICE_CACHE_WRITE_PER_M
            cache_read_cost = (total_cache_read / 1_000_000) * config.PRICE_CACHE_READ_PER_M
            total_cost = input_cost + output_cost + cache_write_cost + cache_read_cost
            print(f"  Cache write tokens:     {total_cache_write:,} (${cache_write_cost:.2f})")
            print(f"  Cache read tokens:      {total_cache_read:,} (${cache_read_cost:.2f})")
            print(f"  ESTIMATED TOTAL COST:   ${total_cost:.2f}")
        else:
            print(f"  (Check your OpenRouter dashboard for cost details)")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    from __about__ import BANNER
    print(BANNER)

    parser = argparse.ArgumentParser(description="Emometria — run the cultural-context emotion-inference experiment")
    parser.add_argument("--data-dir", required=True, help="Directory containing the 6 JSON data files")
    parser.add_argument("--prompts-dir", required=True, help="Directory containing system prompt .txt files")
    parser.add_argument("--output-dir", required=True, help="Directory for result JSON files")
    parser.add_argument("--api-key", default=None, help="API key (or set ANTHROPIC_API_KEY / OPENROUTER_API_KEY env var)")
    parser.add_argument("--provider", choices=["anthropic", "openrouter"], default="anthropic",
                        help="API provider (default: anthropic)")
    parser.add_argument("--model", default=config.DEFAULT_MODEL,
                        help=f"Model to use (default: {config.DEFAULT_MODEL})")
    parser.add_argument("--culture", choices=list(CULTURES.keys()), default=None,
                        help="Run only one culture (default: all)")
    parser.add_argument("--condition", type=int, choices=CONDITIONS, default=None,
                        help="Run only one condition (default: all)")
    parser.add_argument("--max-items", type=int, default=None,
                        help="Max number of items to process per culture/condition (default: all)")
    parser.add_argument("--rerun-invalid", action="store_true",
                        help="Rerun only invalid predictions in existing results")
    parser.add_argument("--dry-run", action="store_true", help="Print prompts without calling API")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing results")

    args = parser.parse_args()

    if not args.dry_run:
        if args.api_key is None:
            env_var = "OPENROUTER_API_KEY" if args.provider == "openrouter" else "ANTHROPIC_API_KEY"
            args.api_key = os.environ.get(env_var)
        if not args.api_key:
            parser.error("--api-key or appropriate env var required (unless --dry-run)")

    run_experiment(args)


if __name__ == "__main__":
    main()
