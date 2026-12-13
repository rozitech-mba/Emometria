"""
Emometria, Study 2 runner (component separation, docs/STUDY2_PROTOCOL.md).

Two modes:

  offline (default)  constructs no provider client and makes no network call.
                     Writes dry-run records (dry_run: true) only under
                     study2_runs/_dryrun/ and counts tokens per condition
                     (characters / 4, labelled as an estimate).
  live               paid. Requires --confirm-live, --confirm-study equal to
                     --study-id, an approved prompts/study2/decisions.yaml for
                     every requested context, docs/STUDY2_FREEZE.md whose code
                     tag points at the current commit (S2-PILOT, S2-2026), the
                     provider key in .env or the environment, a model listed in
                     study2_config.MODELS and --budget-ceiling.

Output: study2_runs/<study_id>/<run_id>/<model_subdir>/<culture_key>_<code>_rep<r>.json,
run_manifest.json and events.jsonl in <run_id>/, PROGRESS.md in <study_id>/.

Resume is the same command: the runner verifies the manifest and every existing
record (study, model, data hashes, prompt hashes, decoding) before continuing.

Exit codes: 0 finished, 2 refused or verification failed, 3 paused.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

import study2_config as s2cfg
import study2_providers as providers
import study2b_guard as s2b
from study2_guard import (
    ArchiveWriteRefused,
    refuse_protected_output,
    sha256_file,
    verify_study1_manifest,
)
from run_experiment import CLASSIFICATION_INSTRUCTION, CULTURES, VALID_EMOTIONS, model_subdir, read_json

REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_RUNS_ROOT = REPO_ROOT / "study2_runs"
DEFAULT_PROMPTS_DIR = REPO_ROOT / "prompts" / "study2"
FREEZE_FILE = REPO_ROOT / "docs" / "STUDY2_FREEZE.md"
DEFAULT_DATA_DIR = REPO_ROOT / "data"
PARSER_VERSION = "study1-normalisation-v1"
MANIFEST_SCHEMA = "emometria-study2-run-manifest/1"

EXIT_OK, EXIT_REFUSED, EXIT_PAUSED = 0, 2, 3

RECORD_FIELDS = (
    "index", "question", "gold_emotion", "gold_sentiment", "predicted_emotion", "valid", "correct",
    "usage", "study_id", "run_id", "replicate", "condition_code", "culture_key", "model_id",
    "provider", "provider_model_string", "provider_response_id", "raw_response_text",
    "finish_reason", "request_sha256", "request_body_redacted", "prompt_sha256",
    "user_message_sha256", "decoding", "timestamp_utc", "latency_ms", "retry_count",
    "transport_failure", "error_class", "parser_version", "code_revision", "dry_run",
    "synthetic", "missing_fields",
)
PROVIDER_FIELDS = ("provider_model_string", "provider_response_id", "raw_response_text", "finish_reason")
USAGE_FIELDS = ("input_tokens", "output_tokens", "cache_creation_input_tokens",
                "cache_read_input_tokens", "reasoning_tokens", "provider_cost_usd")


class RunRefused(RuntimeError):
    """A precondition or a verification failed; the message says what to do."""


class RunPaused(RuntimeError):
    """A pause rule fired; the message says what happened and how to resume."""


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


_KEY_PATTERNS = [
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"sk-or-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"sk-proj-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{12,}"),
]
_SECRET_KEYS = {"api_key", "api-key", "x-api-key", "authorization", "openrouter_api_key",
                "anthropic_api_key", "key", "token"}


def redact(obj, known_secrets=()):
    """Return a copy with any value that looks like a key replaced by [REDACTED]."""
    secrets = [s for s in known_secrets if s]
    if isinstance(obj, dict):
        return {k: ("[REDACTED]" if str(k).lower() in _SECRET_KEYS and v else redact(v, secrets))
                for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [redact(v, secrets) for v in obj]
    if isinstance(obj, str):
        out = obj
        for s in secrets:
            out = out.replace(s, "[REDACTED]")
        for pat in _KEY_PATTERNS:
            out = pat.sub("[REDACTED]", out)
        return out
    return obj


def parse_prediction(raw):
    """Study 1 normalisation: lower case, strip, strip punctuation, first word.

    Returns None when there is no response text. Invalid stays invalid: the result
    is only compared with the six labels, never mapped or corrected.
    """
    if raw is None:
        return None
    text = raw.strip().lower()
    stripped = text.strip(".,!?;:'\"")
    words = stripped.split()
    return words[0] if words else stripped


def code_revision(repo_root: Path = REPO_ROOT) -> str:
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_root, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"
    return head + ("-dirty" if code_files_modified(repo_root) else "")


def code_files_modified(repo_root: Path = REPO_ROOT) -> list:
    """Tracked files that affect a run (code, prompts, data, requirements) with local changes."""
    try:
        out = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=repo_root,
                             capture_output=True, text=True, check=True).stdout.split()
    except Exception:
        return []
    return [p for p in out if p.endswith(".py") or p.startswith(("prompts/", "data/"))
            or p == "requirements.txt"]


def _is_code_path(p: str) -> bool:
    return (p.endswith(".py") or p.startswith(("prompts/", "data/"))
            or p in ("requirements.txt", "requirements.lock"))


# Folders that may differ from a freeze tag without counting as a code change: the scripts of the Study 2b
# independent check and the Study 2b operations scripts, which enter at the release merge (Study 2b merge note 6).
# Nothing in them is imported by the runner, the providers, the configuration or the analysis.
FREEZE_ALLOWED_PREFIXES = ("tools/independent_check_s2b/", "tools/ops_s2b/")


def code_files_changed_since(commit: str, repo_root: Path = REPO_ROOT) -> list:
    """Code, prompt, data and requirements files that differ between a commit and the working tree
    (committed or not). Documentation commits after the freeze tag are allowed; code changes are not.
    Files under FREEZE_ALLOWED_PREFIXES are allowed as well."""
    try:
        out = subprocess.run(["git", "diff", "--name-only", commit], cwd=repo_root,
                             capture_output=True, text=True, check=True).stdout.split()
        # Files git does not track yet count as well (Codex review of 1.1.0, section 4); ignored files do not.
        out += subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=repo_root,
                              capture_output=True, text=True, check=True).stdout.split()
    except Exception:
        return ["(git diff failed)"]
    return sorted({p for p in out if _is_code_path(p) and not p.startswith(FREEZE_ALLOWED_PREFIXES)})


def git_is_ancestor(ancestor: str, descendant: str, repo_root: Path = REPO_ROOT) -> bool:
    if not ancestor or not descendant:
        return False
    r = subprocess.run(["git", "merge-base", "--is-ancestor", ancestor, descendant], cwd=repo_root,
                       capture_output=True, text=True)
    return r.returncode == 0


def git_tag_commit(tag: str, repo_root: Path = REPO_ROOT):
    """The commit of a tag; None for anything that is not a tag name (a branch, HEAD~1, a commit id)."""
    if not re.fullmatch(r"v[0-9][A-Za-z0-9._-]*", tag or ""):
        return None
    try:
        return subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"], cwd=repo_root,
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def git_head(repo_root: Path = REPO_ROOT):
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_root, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return None


def package_version() -> str:
    from __about__ import VERSION
    return VERSION


def atomic_write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def interleave_seed(study_id: str, model_id: str, culture_key: str, replicate: int):
    material = f"{study_id}|{model_id}|{culture_key}|{replicate}"
    digest = hashlib.sha256(material.encode("utf-8")).hexdigest()
    return material, int(digest[:16], 16)


def interleave_orders(seed: int, codes, n_items: int) -> list:
    """Per item, the call order of the requested codes. Depends only on seed, codes and n."""
    canonical = [c for c in s2cfg.CONDITION_CODES if c in set(codes)]
    rng = random.Random(seed)
    orders = []
    for _ in range(n_items):
        order = list(canonical)
        rng.shuffle(order)
        orders.append(order)
    return orders


def result_filename(culture_key: str, code: str, replicate: int) -> str:
    return f"{culture_key}_{code}_rep{replicate}.json"


def record_cost(usage: dict, provider: str, prices: dict) -> float:
    """Cost of one call from returned usage and the prices in study2_config (USD per 1M)."""
    if not usage or not prices:
        return 0.0
    out = usage.get("output_tokens") or 0
    cw = usage.get("cache_creation_input_tokens") or 0
    cr = usage.get("cache_read_input_tokens") or 0
    inp = usage.get("input_tokens") or 0
    if provider == "openrouter":
        # prompt_tokens include cached and cache-write tokens.
        inp = max(inp - cr - cw, 0)
    return (inp * prices.get("input", 0) + out * prices.get("output", 0)
            + cw * prices.get("cache_write", prices.get("input", 0))
            + cr * prices.get("cache_read", prices.get("input", 0))) / 1_000_000


# ---------------------------------------------------------------------------
# Requests
# ---------------------------------------------------------------------------

def prompt_path(prompts_dir: Path, culture_key: str, code: str) -> Path:
    return Path(prompts_dir) / f"{s2cfg.PROMPT_PREFIX[culture_key]}_{code}.txt"


def built_conditions(prompts_dir: Path, culture_key: str):
    """Conditions built for a context according to PROMPT_MANIFEST.json, or None if no manifest.

    The USA builds s2a, s2b and s2x only when its approved decisions contain no cue
    sentence (protocol Section 3.4); the runner then skips s2l and s2xl for it.
    """
    p = Path(prompts_dir) / "PROMPT_MANIFEST.json"
    if not p.is_file():
        return None
    entry = (json.loads(p.read_text(encoding="utf-8")).get("contexts") or {}).get(culture_key)
    return list(entry["built_conditions"]) if entry and "built_conditions" in entry else None


def load_prompt(prompts_dir: Path, culture_key: str, code: str):
    """Return (system text as sent, sha256 of the file bytes).

    The text is stripped exactly as Study 1's load_system_prompts() does, so s2h sends
    the same system prompt as Study 1 condition 3.
    """
    p = prompt_path(prompts_dir, culture_key, code)
    return p.read_text(encoding="utf-8").strip(), sha256_file(p)


def user_message_for(question: str) -> str:
    """Identical to the Study 1 condition 3 user message."""
    return f"{CLASSIFICATION_INSTRUCTION}\n\n{question}"


def build_request(code: str, culture_key: str, question: str, prompts_dir: Path) -> dict:
    if code not in s2cfg.CONDITION_CODES:
        raise ValueError(f"Unknown condition code: {code}")
    system, prompt_sha = load_prompt(prompts_dir, culture_key, code)
    return {
        "system": system,
        "messages": [{"role": "user", "content": user_message_for(question)}],
        "prompt_sha256": prompt_sha,
    }


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------

def make_record(*, item, index, ctx, code, culture_key, prompt_sha, user_message, body,
                response=None, failure=None, dry_run=False, token_estimate=None):
    usage = {k: None for k in USAGE_FIELDS}
    rec = {
        "index": index,
        "question": item["text_eng"],
        "gold_emotion": item["emotion_eng"].strip().lower(),
        "gold_sentiment": item["sentiment_eng"].strip().lower(),
        "predicted_emotion": None,
        "valid": False,
        "correct": False,
        "usage": usage,
        "study_id": ctx["study_id"],
        "run_id": ctx["run_id"],
        "replicate": ctx["replicate"],
        "condition_code": code,
        "culture_key": culture_key,
        "model_id": ctx["model_id"],
        "provider": ctx["provider"],
        "provider_model_string": None,
        "provider_response_id": None,
        "raw_response_text": None,
        "finish_reason": None,
        "request_sha256": sha256_text(canonical_json(body)),
        "request_body_redacted": redact(body, ctx.get("secrets", ())),
        "prompt_sha256": prompt_sha,
        "user_message_sha256": sha256_text(user_message),
        "decoding": ctx["decoding"],
        "timestamp_utc": utc_now(),
        "latency_ms": None,
        "retry_count": 0,
        "transport_failure": False,
        "error_class": None,
        "parser_version": PARSER_VERSION,
        "code_revision": ctx["code_revision"],
        "dry_run": bool(dry_run),
        "synthetic": bool(item.get("synthetic", False)),
        "missing_fields": [],
    }
    if dry_run:
        rec["token_estimate"] = token_estimate
        rec["missing_fields"] = list(PROVIDER_FIELDS) + ["latency_ms"] + [f"usage.{k}" for k in USAGE_FIELDS]
        return rec
    if failure is not None:
        rec["transport_failure"] = True
        rec["error_class"] = failure.error_class
        rec["retry_count"] = failure.retry_count
        rec["missing_fields"] = list(PROVIDER_FIELDS) + ["latency_ms"] + [f"usage.{k}" for k in USAGE_FIELDS]
        return rec
    rec["provider_model_string"] = response.provider_model_string
    rec["provider_response_id"] = response.provider_response_id
    rec["raw_response_text"] = response.raw_response_text
    rec["finish_reason"] = response.finish_reason
    rec["latency_ms"] = response.latency_ms
    rec["retry_count"] = response.retry_count
    rec["usage"] = {k: response.usage.get(k) for k in USAGE_FIELDS}
    predicted = parse_prediction(response.raw_response_text)
    rec["predicted_emotion"] = predicted
    rec["valid"] = predicted in VALID_EMOTIONS
    rec["correct"] = rec["valid"] and predicted == rec["gold_emotion"]
    missing = [f for f in PROVIDER_FIELDS if rec[f] is None]
    missing += [f"usage.{k}" for k in USAGE_FIELDS if rec["usage"].get(k) is None]
    rec["missing_fields"] = missing
    return rec


# ---------------------------------------------------------------------------
# Live-mode preconditions
# ---------------------------------------------------------------------------

def load_decisions(prompts_dir: Path):
    import yaml
    p = Path(prompts_dir) / "decisions.yaml"
    if not p.is_file():
        return None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def freeze_tag(freeze_file: Path):
    if not freeze_file.is_file():
        return None
    for line in freeze_file.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*[-*]?\s*Code tag:\s*`?([^`\s]+)`?", line)
        if m:
            return m.group(1)
    return None


# Study and run ids are single path components; a different spelling of a closed study id never reaches its folder.
ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")


def id_problems(args) -> list:
    """Refusals for study and run ids that are not one plain path component (Codex review of 1.1.0, section 4)."""
    problems = []
    for flag, value in (("--study-id", args.study_id), ("--run-id", args.run_id)):
        if not ID_PATTERN.fullmatch(str(value)) or ".." in str(value):
            problems.append(f"{flag} {value!r} is not allowed: use letters, digits, '.', '_' and '-' only, starting "
                            f"with a letter or digit (one folder name, no path).")
    return problems


def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_FILE,
                  env=None, freeze_file_2b: Path = s2b.FREEZE_FILE_2B) -> list:
    """Every reason live mode must be refused, in plain words. Empty list means go."""
    env = os.environ if env is None else env
    problems = []
    if not args.confirm_live:
        problems.append("Live mode needs --confirm-live (it makes paid calls).")
    if args.confirm_study != args.study_id:
        problems.append(f"Live mode needs --confirm-study {args.study_id} (repeat the study id).")
    if Path(args.prompts_dir).resolve() != DEFAULT_PROMPTS_DIR.resolve():
        problems.append(f"Live mode reads prompts only from {DEFAULT_PROMPTS_DIR}.")
    # The data files the freeze check compares with the tag are those of data/; nothing else is read live.
    data_dir = Path(args.data_file).resolve().parent if args.data_file else Path(args.data_dir).resolve()
    if data_dir != DEFAULT_DATA_DIR.resolve():
        problems.append(f"Live mode reads data only from {DEFAULT_DATA_DIR}, whose files the freeze check compares "
                        f"with the freeze tag.")
    decisions = load_decisions(args.prompts_dir)
    for culture in args.contexts:
        status = None
        if decisions:
            status = ((decisions.get("contexts") or {}).get(culture) or {}).get("status")
        if status != "approved":
            problems.append(f"decisions.yaml is not approved for context {culture} "
                            f"(status: {status or 'missing'}); the PI approves it at Checkpoint 1.")
    frozen_ids = tuple(s2cfg.STUDY_IDS) + tuple(s2cfg.STUDY2B_IDS)
    if args.study_id not in frozen_ids:
        same = [i for i in frozen_ids if i.casefold() == str(args.study_id).casefold()]
        if same:
            problems.append(f"The study id {args.study_id!r} is another spelling of the study {same[0]}; live runs "
                            f"use the exact id, and its freeze applies.")
        else:
            problems.append(f"Live runs need a registered freeze: the study id {args.study_id!r} has no freeze file "
                            f"(study ids with one: {', '.join(frozen_ids)}). A new study needs its own study id, "
                            f"freeze file and tag in the code before its first paid call.")
    if args.study_id in s2cfg.STUDY_IDS or s2b.is_study2b(args.study_id):
        if s2b.is_study2b(args.study_id):
            freeze_file = freeze_file_2b  # Study 2b: its own freeze file and tags v1.1.0-s2b<n> only
        tag = freeze_tag(freeze_file)
        if tag is None:
            problems.append(f"{freeze_file} is missing or has no 'Code tag:' line; "
                            f"live runs of {args.study_id} need the freeze.")
        elif s2b.is_study2b(args.study_id) != bool(re.fullmatch(s2cfg.STUDY2B_TAG_PATTERN, tag)):
            problems.append(f"The freeze tag {tag} does not belong to {args.study_id}: Study 2b study ids "
                            f"accept only tags v1.1.0-s2b<n>, the Study 2 study ids only their own tags.")
        else:
            tag_commit = git_tag_commit(tag, repo_root)
            head = git_head(repo_root)
            if tag_commit is None or not git_is_ancestor(tag_commit, head, repo_root):
                problems.append(f"The freeze tag {tag} is not part of the current history "
                                f"({(head or 'unknown')[:12]}); check out the frozen code.")
            else:
                changed = code_files_changed_since(tag_commit, repo_root)
                if changed:
                    problems.append(f"Code, prompt, data or requirements files differ from the freeze tag {tag}: "
                                    + ", ".join(changed))
    model_cfg = s2b.model_config(args.study_id, args.model, getattr(args, "arm", None))
    if model_cfg is None:
        problems.append(f"Model {args.model} is not in study2_config.MODELS (filled at Checkpoint 1)."
                        if not s2b.is_study2b(args.study_id) else
                        f"Model {args.model} with arm {getattr(args, 'arm', None)} is not in "
                        f"study2_config.STUDY2B_ENTRIES.")
    elif model_cfg.get("provider") != args.provider:
        problems.append(f"Model {args.model} is configured for provider "
                        f"{model_cfg.get('provider')}, not {args.provider}.")
    key_var = "OPENROUTER_API_KEY" if args.provider == "openrouter" else "ANTHROPIC_API_KEY"
    if not env.get(key_var):
        problems.append(f"{key_var} is not set; put it in .env (never on the command line).")
    if args.budget_ceiling is None or not math.isfinite(args.budget_ceiling) or args.budget_ceiling <= 0:
        problems.append("Live mode needs --budget-ceiling <usd>, a finite positive number (the PI's ceiling).")
    problems += s2b.output_limit_problems(args.study_id, args.model, getattr(args, "output_limit", None),
                                          freeze_file_2b)
    problems += s2b.arm_problems(args.study_id, getattr(args, "arm", None), getattr(args, "arm_high_size", None),
                                 args.replicate, args.contexts, args.conditions)
    return problems


# ---------------------------------------------------------------------------
# Manifest, events, progress
# ---------------------------------------------------------------------------

class RunState:
    """Paths, manifest and counters for one run (one model, one run id)."""

    def __init__(self, runs_root: Path, args, mode: str):
        self.mode = mode
        base = Path(runs_root) / "_dryrun" if mode == "offline" else Path(runs_root)
        self.study_dir = base / args.study_id
        self.run_dir = self.study_dir / args.run_id
        self.records_dir = self.run_dir / model_subdir(args.model)
        self.manifest_path = self.run_dir / "run_manifest.json"
        self.events_path = self.run_dir / "events.jsonl"
        self.progress_json = self.run_dir / "progress.json"
        self.progress_md = self.study_dir / "PROGRESS.md"
        self.manifest = None
        self.cells = {}
        self.missing_items = {}
        self.pid = os.getpid()
        self.state = "running"

    def event(self, kind: str, **fields):
        self.events_path.parent.mkdir(parents=True, exist_ok=True)
        line = {"timestamp_utc": utc_now(), "event": kind}
        line.update(fields)
        with open(self.events_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(redact(line), ensure_ascii=False) + "\n")

    def save_manifest(self):
        atomic_write(self.manifest_path, json.dumps(redact(self.manifest), indent=2,
                                                    ensure_ascii=False) + "\n")


def cell_key(culture_key, code, replicate):
    return f"{culture_key}|{code}|rep{replicate}"


def empty_cell():
    return {"items_done": 0, "valid": 0, "invalid": 0, "retries": 0, "transport_failures": 0,
            "missing": 0, "length_stops": 0, "cost_usd": 0.0, "state": "pending"}


# Finish reasons that mean the reply ended on the output limit (Anthropic, OpenRouter, Google spellings).
LENGTH_STOP_REASONS = ("max_tokens", "length", "MAX_TOKENS")


def cell_counts(records: list, provider: str, prices: dict) -> dict:
    c = empty_cell()
    c["items_done"] = len(records)
    for r in records:
        if r.get("transport_failure"):
            c["transport_failures"] += 1
            c["missing"] += 1
        elif r.get("dry_run"):
            pass
        elif r.get("valid"):
            c["valid"] += 1
        else:
            c["invalid"] += 1
        c["retries"] += r.get("retry_count") or 0
        if r.get("finish_reason") in LENGTH_STOP_REASONS:
            # Counted for the operator and the run report (CP2 reply); such a reply stays as parsed,
            # usually invalid, as the protocol says.
            c["length_stops"] += 1
        c["cost_usd"] += record_cost(r.get("usage") or {}, provider, prices)
    return c


def write_progress(state: RunState, args, running_cost: float):
    payload = {
        "run_id": args.run_id,
        "model_id": args.model,
        "pid": state.pid,
        "state": state.state,
        "mode": state.mode,
        "budget_ceiling_usd": args.budget_ceiling,
        "running_cost_usd": round(running_cost, 6),
        "cells": state.cells,
        "missing_items": state.missing_items,
        "updated_utc": utc_now(),
    }
    atomic_write(state.progress_json, json.dumps(payload, indent=2) + "\n")
    render_progress_md(state.study_dir)


def render_progress_md(study_dir: Path):
    """Rebuild <study_id>/PROGRESS.md from every run's progress.json (safe for two processes)."""
    runs = []
    for p in sorted(Path(study_dir).glob("*/progress.json")):
        try:
            runs.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            continue
    lines = [f"# Progress: {Path(study_dir).name}", "",
             f"Updated {utc_now()}. Costs are computed from returned usage and the prices in "
             f"study2_config.py; the ceiling covers the pilot and the research run together.", ""]
    for run in runs:
        lines.append(f"- run `{run.get('run_id')}`, model `{run.get('model_id')}`, PID {run.get('pid')}, "
                     f"state **{run.get('state')}**, mode {run.get('mode')}, cost so far "
                     f"{float(run.get('running_cost_usd') or 0):.4f} USD, ceiling {run.get('budget_ceiling_usd')}")
    lines += ["", "| model | context | condition | replicate | items done | valid | invalid | "
              "retries | transport failures | missing | ended on output limit | cost so far (USD) | ceiling (USD) | "
              "state |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for run in runs:
        for key, c in (run.get("cells") or {}).items():
            culture, code, rep = key.split("|")
            lines.append(f"| {run['model_id']} | {culture} | {code} | {rep[3:]} | {c['items_done']} | "
                         f"{c['valid']} | {c['invalid']} | {c['retries']} | {c['transport_failures']} | "
                         f"{c['missing']} | {c.get('length_stops', 0)} | {c['cost_usd']:.4f} | "
                         f"{run.get('budget_ceiling_usd')} | "
                         f"{c['state']} |")
    missing_lines = []
    for run in runs:
        for key, idx in (run.get("missing_items") or {}).items():
            if idx:
                missing_lines.append(f"- {run['model_id']} {key}: items {', '.join(map(str, idx))}")
    if missing_lines:
        lines += ["", "Items still missing after the end-of-cell pass:", ""] + missing_lines
    atomic_write(Path(study_dir) / "PROGRESS.md", "\n".join(lines) + "\n")


def pilot_half_limit_message(culture: str, code: str, index, output_tokens, limit: int) -> str:
    """Pause text of the Study 2b pilot half-limit rule (protocol 3.4). At the last rung of the ladder there is
    no larger limit, so the limit rule is not met and the replacement rule applies (Study 2b merge note 1)."""
    head = (f"Call {culture} {code} item {index} used {output_tokens} output tokens, more than half of the limit "
            f"{limit}. Pass stopped (protocol 3.4): ")
    if limit >= max(s2cfg.STUDY2B_OUTPUT_LIMITS):
        return head + (f"{limit} is the last rung of the ladder, so the limit rule is not met; the replacement rule "
                       f"of protocol 3.4 applies.")
    return head + "double the limit and repeat the pass under a new run id."


def _run_arm(run_dir: Path):
    """The Study 2b reasoning arm recorded in a run's manifest, or None."""
    try:
        return json.loads((Path(run_dir) / "run_manifest.json").read_text(encoding="utf-8")).get("arm")
    except (OSError, ValueError, json.JSONDecodeError):
        return None


def other_runs_cost(runs_root: Path, exclude_run_dir: Path, study_id: str, model_id: str, arm=None) -> float:
    """Cost recorded by the other live runs that share this run's budget (CP1 reply Section 7).

    Pilot (S2-PILOT, S2B-PILOT): the ceiling covers every pilot run together, so all other pilot runs count.
    Research run: each model has its own ceiling, so only other runs of the same model count. Study 2b research:
    each model and arm has its own ceiling, so only other runs of the same model and the same arm (from each run's
    manifest) count (Study 2b merge note 4)."""
    total = 0.0
    for p in (Path(runs_root) / study_id).glob("*/progress.json"):
        if p.parent.resolve() == Path(exclude_run_dir).resolve():
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if s2b.is_pilot(study_id):
            total += float(data.get("running_cost_usd") or 0)
        elif data.get("model_id") == model_id and (not s2b.is_study2b(study_id) or _run_arm(p.parent) == arm):
            total += float(data.get("running_cost_usd") or 0)
    return total


# ---------------------------------------------------------------------------
# Verification (resume)
# ---------------------------------------------------------------------------

def verify_resume(state: RunState, args, ctx, data_hashes: dict, prompt_hashes: dict,
                  codes_for: dict, mode: str):
    """Raise RunRefused on any mismatch between this invocation, the manifest and the records."""
    m = state.manifest
    existing_files = sorted(state.records_dir.glob("*.json")) if state.records_dir.exists() else []
    if m is None:
        if existing_files:
            raise RunRefused(f"Records exist in {state.records_dir} but run_manifest.json is missing. "
                             f"Nothing was changed. Use a new --run-id or restore the manifest.")
        return
    checks = [("study_id", args.study_id), ("model_id", args.model), ("provider", args.provider),
              ("decoding", ctx["decoding"]), ("dry_run", mode == "offline"),
              ("arm", getattr(args, "arm", None)),
              ("arm_high_size", s2b.size_recorded(args.study_id, getattr(args, "arm", None),
                                                  getattr(args, "arm_high_size", None)))]
    for field, value in checks:
        if m.get(field) != value:
            raise RunRefused(f"Resume refused: {field} in the manifest is {m.get(field)!r}, this "
                             f"command has {value!r}. Nothing was changed. Use the original command.")
    for culture, h in data_hashes.items():
        old = (m.get("data_files") or {}).get(culture)
        if old and old["sha256"] != h["sha256"]:
            raise RunRefused(f"Resume refused: the data file for {culture} changed since the run "
                             f"started (sha256 {old['sha256'][:12]} then, {h['sha256'][:12]} now).")
    for key, h in prompt_hashes.items():
        old = (m.get("prompt_files") or {}).get(key)
        if old and old["sha256"] != h["sha256"]:
            raise RunRefused(f"Resume refused: the prompt file for {key} changed since the run "
                             f"started (sha256 {old['sha256'][:12]} then, {h['sha256'][:12]} now).")
    for culture in args.contexts:
        ikey = f"{culture}|rep{args.replicate}"
        old = (m.get("interleave") or {}).get(ikey)
        if old and old["codes"] != codes_for[culture]:
            raise RunRefused(f"Resume refused: {ikey} was started with conditions {old['codes']}, "
                             f"this command asks for {codes_for[culture]}. Use the original --conditions.")


def verify_records(records: list, path: Path, args, ctx, culture, code, prompt_sha, mode):
    expected = {"study_id": args.study_id, "run_id": args.run_id, "model_id": args.model,
                "replicate": args.replicate, "condition_code": code, "culture_key": culture,
                "prompt_sha256": prompt_sha, "decoding": ctx["decoding"],
                "dry_run": mode == "offline"}
    for pos, r in enumerate(records):
        if r.get("index") != pos:
            raise RunRefused(f"Resume refused: {path.name} record {pos} has index {r.get('index')}.")
        for field, value in expected.items():
            if r.get(field) != value:
                raise RunRefused(f"Resume refused: {path.name} record {pos} has {field} "
                                 f"{r.get(field)!r}, expected {value!r}. Nothing was changed.")


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def load_items(args, culture_key: str):
    if args.data_file:
        p = Path(args.data_file)
    else:
        p = Path(args.data_dir) / CULTURES[culture_key]["file"]
    return read_json(p), p


def estimate_tokens(text: str) -> int:
    return -(-len(text) // s2cfg.CHARS_PER_TOKEN_ESTIMATE)


def checkpoint(records_by_code: dict, paths: dict):
    for code, recs in records_by_code.items():
        atomic_write(paths[code], json.dumps(recs, indent=2, ensure_ascii=False))


def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
    mode = args.mode
    runs_root = Path(args.runs_root)
    bad_ids = id_problems(args)
    if bad_ids:
        for line in bad_ids:
            out("Refused: " + line)
        return EXIT_REFUSED
    try:
        refuse_protected_output(runs_root)
        s2b.refuse_study2_paths(args.study_id, (args.runs_root, args.data_dir, args.data_file,
                                                args.results_dir, args.prompts_dir))
    except (ArchiveWriteRefused, s2b.Study2PathRefused) as e:
        out(str(e))
        return EXIT_REFUSED

    codes = [c for c in s2cfg.CONDITION_CODES if c in set(args.conditions)]
    if args.replicate != 1:
        bad = [c for c in codes if c in s2cfg.REPLICATE_1_ONLY_CODES]
        if bad:
            out(f"Refused: replicate {args.replicate} is not run for {', '.join(bad)} "
                f"(protocol Section 3.7: s2a, s2m and s2h have replicate 1 only).")
            return EXIT_REFUSED

    codes_for = {}
    for culture in args.contexts:
        built = built_conditions(args.prompts_dir, culture)
        codes_for[culture] = [c for c in codes if built is None or c in built]
        skipped = [c for c in codes if c not in codes_for[culture]]
        if skipped:
            out(f"{culture}: {', '.join(skipped)} not built (see prompts/study2/build_log.md); skipped.")
    missing_prompts = [str(prompt_path(args.prompts_dir, c, code)) for c in args.contexts
                       for code in codes_for[c] if not prompt_path(args.prompts_dir, c, code).is_file()]
    if missing_prompts:
        out("Refused: these prompt files do not exist (build them with build_study2_prompts.py "
            "after the decisions file is approved): " + ", ".join(missing_prompts))
        return EXIT_REFUSED

    archive_problems = verify_study1_manifest(REPO_ROOT, Path(args.results_dir))
    if archive_problems:
        out("Refused: the Study 1 archive does not match study1_manifest.json: "
            + "; ".join(archive_problems[:5]))
        return EXIT_REFUSED

    secrets = ()
    if mode == "live":
        load_dotenv(REPO_ROOT / ".env")
        env = os.environ if env is None else env
        problems = live_problems(args, env=env)
        if problems:
            out("Live mode refused. Nothing was sent. Fix the following and run the same command again:")
            for p in problems:
                out(f"  - {p}")
            return EXIT_REFUSED
        key_var = "OPENROUTER_API_KEY" if args.provider == "openrouter" else "ANTHROPIC_API_KEY"
        secrets = (env.get(key_var),)
        model_cfg = s2b.model_config(args.study_id, args.model, args.arm)
        decoding = s2b.decoding_for(args.study_id, model_cfg, args.output_limit)
        prices = model_cfg.get("prices_usd_per_m") or {}
        if client is None:
            client = providers.make_client(args.provider, env.get(key_var))
    else:
        model_cfg = s2b.model_config(args.study_id, args.model, args.arm) or {}
        decoding = (s2b.decoding_for(args.study_id, model_cfg, args.output_limit or s2cfg.STUDY2B_OUTPUT_LIMITS[0])
                    if s2b.is_study2b(args.study_id) and model_cfg else
                    model_cfg.get("decoding") or {"temperature": 0, "max_tokens": 16, "extra": {}})
        prices = model_cfg.get("prices_usd_per_m") or {}
        client = None

    state = RunState(runs_root, args, mode)
    try:
        # The resolved destinations themselves, not only the runs root: a run folder that is a link into an archive
        # folder is refused (Codex review of 1.1.0, section 4).
        for dest in (state.study_dir, state.run_dir, state.records_dir):
            refuse_protected_output(dest)
    except ArchiveWriteRefused as e:
        out(str(e))
        return EXIT_REFUSED
    ctx = {"study_id": args.study_id, "run_id": args.run_id, "replicate": args.replicate,
           "model_id": args.model, "provider": args.provider, "decoding": decoding,
           "code_revision": code_revision(), "secrets": secrets}

    # Hashes for this invocation.
    data_hashes, items_by_culture = {}, {}
    for culture in args.contexts:
        items, p = load_items(args, culture)
        items_by_culture[culture] = items
        data_hashes[culture] = {"path": str(p), "sha256": sha256_file(p), "rows": len(items)}
    prompt_hashes, prompts = {}, {}
    for culture in args.contexts:
        for code in codes_for[culture]:
            text, h = load_prompt(args.prompts_dir, culture, code)
            prompts[(culture, code)] = (text, h)
            prompt_hashes[f"{culture}_{code}"] = {"path": str(prompt_path(args.prompts_dir, culture, code)),
                                                  "sha256": h}

    if state.manifest_path.is_file():
        state.manifest = json.loads(state.manifest_path.read_text(encoding="utf-8"))
    try:
        verify_resume(state, args, ctx, data_hashes, prompt_hashes, codes_for, mode)
    except RunRefused as e:
        out(str(e))
        return EXIT_REFUSED

    resumed = state.manifest is not None
    if not resumed:
        state.manifest = {
            "schema": MANIFEST_SCHEMA,
            "study_id": args.study_id, "run_id": args.run_id, "model_id": args.model,
            "provider": args.provider, "endpoint": providers.endpoint_for(args.provider),
            "mode": mode, "dry_run": mode == "offline", "decoding": decoding,
            "prices_usd_per_m": prices, "package_version": package_version(),
            "python_version": platform.python_version(),
            "role": model_cfg.get("role"),
            **({"arm": args.arm, "arm_high_size": s2b.size_recorded(args.study_id, args.arm, args.arm_high_size)}
               if s2b.is_study2b(args.study_id) else {}),
            "user_message_template": "CLASSIFICATION_INSTRUCTION + blank line + question (Study 1 C3)",
            "classification_instruction_sha256": sha256_text(CLASSIFICATION_INSTRUCTION),
            "parser_version": PARSER_VERSION,
            "data_files": {}, "prompt_files": {}, "interleave": {}, "cells": {},
            "token_counts": {}, "invocations": [], "started_utc": utc_now(), "ended_utc": None,
        }
    m = state.manifest
    m["data_files"].update(data_hashes)
    m["prompt_files"].update(prompt_hashes)
    m["cells"] = m.get("cells") or {}
    state.cells = {k: dict(v) for k, v in m["cells"].items()}
    invocation = {"started_utc": utc_now(), "ended_utc": None, "code_revision": ctx["code_revision"],
                  "args_redacted": redact(vars(args), secrets), "state": "running"}
    m["invocations"].append(invocation)
    m["budget_ceiling_usd"] = args.budget_ceiling
    state.event("resume" if resumed else "start", args=redact(vars(args), secrets),
                code_revision=ctx["code_revision"])

    # Load existing records and verify them before anything else is written.
    loaded = {}
    for culture in args.contexts:
        for code in codes_for[culture]:
            path = state.records_dir / result_filename(culture, code, args.replicate)
            recs = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
            try:
                verify_records(recs, path, args, ctx, culture, code, prompts[(culture, code)][1], mode)
            except RunRefused as e:
                out(str(e))
                return EXIT_REFUSED
            loaded[(culture, code)] = (path, recs)

    # Running cost of this run so far, from every record file of the run (all replicates).
    own_cost = 0.0
    if state.records_dir.exists():
        for f in state.records_dir.glob("*.json"):
            recs = json.loads(f.read_text(encoding="utf-8"))
            own_cost += cell_counts(recs, args.provider, prices)["cost_usd"]
    cost = {"own": own_cost}
    pilot_calls = {"n": 0, "cost": 0.0}  # calls answered in this invocation, for the pilot cost rule
    consecutive_failures = {"n": 0}
    fail_limit = (s2cfg.PILOT_CONSECUTIVE_TRANSPORT_FAILURES if s2b.is_pilot(args.study_id)
                  else s2cfg.PAUSE_CONSECUTIVE_TRANSPORT_FAILURES)

    def total_cost():
        return cost["own"] + (other_runs_cost(runs_root, state.run_dir, args.study_id, args.model,
                                              getattr(args, "arm", None))
                              if mode == "live" else 0.0)

    def pause(reason: str, message: str, culture=None, records_by_code=None, paths=None):
        if records_by_code is not None:
            checkpoint(records_by_code, paths)
        state.state = "paused"
        invocation["state"] = "paused"
        invocation["ended_utc"] = utc_now()
        m["running_cost_usd"] = round(cost["own"], 6)
        m["cells"] = state.cells
        state.save_manifest()
        write_progress(state, args, cost["own"])
        state.event("pause", reason=reason, message=message, context=culture)
        raise RunPaused(message)

    def one_call(item, index, culture, code):
        system, prompt_sha = prompts[(culture, code)]
        user_message = user_message_for(item["text_eng"])
        body = providers.build_request_body(args.provider, args.model, system, user_message, decoding)
        if mode == "offline":
            est = {"method": "characters / 4 (estimate)", "system_chars": len(system),
                   "user_chars": len(user_message),
                   "estimated_input_tokens": estimate_tokens(system) + estimate_tokens(user_message)}
            return make_record(item=item, index=index, ctx=ctx, code=code, culture_key=culture,
                               prompt_sha=prompt_sha, user_message=user_message, body=body,
                               dry_run=True, token_estimate=est)
        try:
            resp = providers.call(args.provider, client, body, sleep=sleep,
                                  max_attempts=s2cfg.MAX_ATTEMPTS,
                                  headers=providers.request_headers(args.provider, decoding),
                                  timeout=s2b.request_timeout(args.study_id))
        except providers.TransportFailure as f:
            for ev in f.retry_events:
                state.event("retry", context=culture, condition=code, index=index, **ev)
            state.event("transport_failure", context=culture, condition=code, index=index,
                        error_class=f.error_class)
            return make_record(item=item, index=index, ctx=ctx, code=code, culture_key=culture,
                               prompt_sha=prompt_sha, user_message=user_message, body=body, failure=f)
        for ev in resp.retry_events:
            state.event("retry", context=culture, condition=code, index=index, **ev)
        return make_record(item=item, index=index, ctx=ctx, code=code, culture_key=culture,
                           prompt_sha=prompt_sha, user_message=user_message, body=body, response=resp)

    def budget_check(culture, records_by_code, paths):
        """The spending rule of after_record, for the paid retries of the end-of-cell pass (Codex review of 1.1.0)."""
        if args.budget_ceiling and total_cost() >= s2cfg.PAUSE_COST_FRACTION * args.budget_ceiling:
            pause("budget",
                  f"Running cost {total_cost():.2f} USD reached 90 percent of the ceiling "
                  f"{args.budget_ceiling:.2f} USD. Paused. Resume only after the PI raises the "
                  f"ceiling (same command with the new --budget-ceiling).",
                  culture, records_by_code, paths)

    def after_record(rec, culture, code, records_by_code, paths):
        cost["own"] += record_cost(rec["usage"], args.provider, prices)
        if mode == "offline":
            return
        if rec["transport_failure"]:
            consecutive_failures["n"] += 1
            if consecutive_failures["n"] >= fail_limit:
                pause("consecutive_transport_failures",
                      f"The provider failed {consecutive_failures['n']} calls in a row "
                      f"(last error: {rec['error_class']}). Paused. Check the provider status, "
                      f"then resume with the same command.", culture, records_by_code, paths)
        else:
            consecutive_failures["n"] = 0
            if rec["provider_model_string"] != args.model:
                state.event("model_string_mismatch", requested=args.model,
                            returned=rec["provider_model_string"], context=culture, condition=code)
                if args.study_id == s2cfg.RESEARCH_STUDY_ID or s2b.is_study2b(args.study_id):
                    pause("model_string_mismatch",
                          f"The provider answered with model {rec['provider_model_string']!r}, "
                          f"not {args.model!r}. Paused. This is a stop rule; the PI decides "
                          f"whether to resume.", culture, records_by_code, paths)
        if s2b.pilot_half_limit(args.study_id, rec, decoding):
            pause("pilot_half_limit",
                  pilot_half_limit_message(culture, code, rec["index"], rec["usage"].get("output_tokens"),
                                           decoding["max_tokens"]), culture, records_by_code, paths)
        if args.budget_ceiling and total_cost() >= s2cfg.PAUSE_COST_FRACTION * args.budget_ceiling:
            pause("budget",
                  f"Running cost {total_cost():.2f} USD reached 90 percent of the ceiling "
                  f"{args.budget_ceiling:.2f} USD. Paused. Resume only after the PI raises the "
                  f"ceiling (same command with the new --budget-ceiling).",
                  culture, records_by_code, paths)
        est = (model_cfg or {}).get("estimated_cost_per_call_usd")
        if args.study_id == s2cfg.PILOT_STUDY_ID and est and not rec["transport_failure"]:
            # Mission Section 7 item 1: the measured cost per call is the mean over the calls answered
            # so far, checked once a full interleaved item has been issued (a single call that writes
            # the prompt cache costs 1.25 x its input once and is not the cost per call). Fixed in rc2.
            pilot_calls["n"] += 1
            pilot_calls["cost"] += record_cost(rec["usage"], args.provider, prices)
            mean = pilot_calls["cost"] / pilot_calls["n"]
            if (pilot_calls["n"] >= len(codes_for[culture])
                    and mean > s2cfg.PILOT_COST_PER_CALL_RATIO * est):
                pause("pilot_cost_per_call",
                      f"The mean cost per pilot call ({mean:.6f} USD over {pilot_calls['n']} calls) is more "
                      f"than 1.5 times the estimate of {est:.6f} USD. Paused. The cost table must be reviewed "
                      f"before the pilot continues.", culture, records_by_code, paths)

    def progress_line(culture, code, recs, n_items):
        c = cell_counts(recs, args.provider, prices)
        out(f"{args.model} {culture} {code} rep{args.replicate}: {c['items_done']}/{n_items} items, "
            f"valid {c['valid']}, invalid {c['invalid']}, transport failures "
            f"{c['transport_failures']}, retries {c['retries']}, cost {c['cost_usd']:.4f} USD")

    exit_code = EXIT_OK
    try:
        for culture in args.contexts:
            items = items_by_culture[culture]
            ccodes = codes_for[culture]
            material, seed = interleave_seed(args.study_id, args.model, culture, args.replicate)
            orders = interleave_orders(seed, ccodes, len(items))
            m["interleave"][f"{culture}|rep{args.replicate}"] = {
                "seed_material": material, "seed": seed, "codes": ccodes, "orders": orders}
            records_by_code = {code: loaded[(culture, code)][1] for code in ccodes}
            paths = {code: loaded[(culture, code)][0] for code in ccodes}
            for code in ccodes:
                key = cell_key(culture, code, args.replicate)
                state.cells[key] = cell_counts(records_by_code[code], args.provider, prices)
                state.cells[key]["state"] = "running"
            start = min(len(r) for r in records_by_code.values())
            end = len(items) if args.max_items is None else min(len(items), start + args.max_items)
            for i in range(start, end):
                for code in orders[i]:
                    recs = records_by_code[code]
                    if len(recs) > i:
                        continue
                    if mode == "live":
                        budget_check(culture, records_by_code, paths)   # also before the first call of a resume
                    rec = one_call(items[i], i, culture, code)
                    recs.append(rec)
                    key = cell_key(culture, code, args.replicate)
                    state.cells[key] = cell_counts(recs, args.provider, prices)
                    state.cells[key]["state"] = "running"
                    after_record(rec, culture, code, records_by_code, paths)
                    if mode == "live" and len(recs) == s2cfg.PAUSE_INVALID_WINDOW:
                        invalid = sum(1 for r in recs if not r["valid"] and not r["transport_failure"])
                        if invalid > s2cfg.PAUSE_INVALID_RATE * s2cfg.PAUSE_INVALID_WINDOW:
                            pause("invalid_rate",
                                  f"{invalid} of the first 50 responses in {culture} {code} are "
                                  f"invalid (above 10 percent). Paused. Check the parser and the "
                                  f"decoding settings before resuming with the same command.",
                                  culture, records_by_code, paths)
                if (i + 1) % s2cfg.CHECKPOINT_EVERY == 0:
                    checkpoint(records_by_code, paths)
                    for code in ccodes:
                        progress_line(culture, code, records_by_code[code], len(items))
                    m["running_cost_usd"] = round(cost["own"], 6)
                    m["cells"] = state.cells
                    state.save_manifest()
                    write_progress(state, args, cost["own"])
            checkpoint(records_by_code, paths)

            complete = all(len(records_by_code[c]) >= len(items) for c in ccodes)
            if complete and mode == "live":
                # End-of-cell pass over transport failures: same settings, a resume, not a change.
                for code in ccodes:
                    recs = records_by_code[code]
                    failed = [j for j, r in enumerate(recs) if r["transport_failure"]]
                    for j in failed:
                        budget_check(culture, records_by_code, paths)   # a retry is a paid call too
                        rec = one_call(items[j], j, culture, code)
                        state.event("end_of_cell_retry", context=culture, condition=code, index=j,
                                    recovered=not rec["transport_failure"])
                        recs[j] = rec
                        cost["own"] += record_cost(rec["usage"], args.provider, prices)
                        budget_check(culture, records_by_code, paths)
                    checkpoint(records_by_code, paths)
            for code in ccodes:
                key = cell_key(culture, code, args.replicate)
                recs = records_by_code[code]
                state.cells[key] = cell_counts(recs, args.provider, prices)
                state.cells[key]["state"] = "complete" if len(recs) >= len(items) else "incomplete"
                still = [r["index"] for r in recs if r["transport_failure"]]
                state.missing_items[key] = still
                if complete and mode == "live":
                    # The end-of-cell pass over transport failures ran (the resume pass the analysis
                    # requires before it accepts a cell with more than 4 missing items).
                    state.cells[key]["resume_pass"] = {"done": True, "utc": utc_now(), "missing_after": len(still)}
                if mode == "offline":
                    est = [r["token_estimate"]["estimated_input_tokens"] for r in recs]
                    m["token_counts"][key] = {
                        "method": "characters / 4 (estimate, not a provider count)",
                        "calls": len(est), "estimated_input_tokens_total": sum(est),
                        "estimated_input_tokens_mean": round(sum(est) / len(est), 1) if est else 0,
                        "system_chars": len(prompts[(culture, code)][0]),
                    }
                c = state.cells[key]
                out(f"CELL {state.cells[key]['state'].upper()}: {args.model} {culture} {code} "
                    f"rep{args.replicate}, {c['items_done']}/{len(items)} items, valid {c['valid']}, "
                    f"invalid {c['invalid']}, transport failures {c['transport_failures']}, "
                    f"still missing {len(still)}, ended on output limit {c['length_stops']}, "
                    f"cost {c['cost_usd']:.4f} USD")
                state.event("cell_complete" if c["state"] == "complete" else "cell_incomplete",
                            cell=key, counts=c)
            m["cells"] = state.cells
            m["running_cost_usd"] = round(cost["own"], 6)
            state.save_manifest()
            write_progress(state, args, cost["own"])
    except RunPaused as e:
        out(str(e))
        exit_code = EXIT_PAUSED
    if exit_code == EXIT_OK:
        state.state = "finished"
        invocation["state"] = "finished"
        invocation["ended_utc"] = utc_now()
        m["ended_utc"] = invocation["ended_utc"]
    totals = {"items": 0, "valid": 0, "invalid": 0, "retries": 0, "transport_failures": 0, "missing": 0}
    for c in state.cells.values():
        totals["items"] += c["items_done"]
        for k in ("valid", "invalid", "retries", "transport_failures", "missing"):
            totals[k] += c[k]
    m["counts"] = totals
    m["cells"] = state.cells
    m["running_cost_usd"] = round(cost["own"], 6)
    state.save_manifest()
    write_progress(state, args, cost["own"])
    if exit_code == EXIT_OK:
        state.event("finish", counts=totals)
    return exit_code


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Emometria Study 2 runner (offline by default)")
    p.add_argument("--study-id", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--model", required=True, help="provider model id")
    p.add_argument("--provider", choices=["anthropic", "openrouter"], required=True)
    p.add_argument("--contexts", nargs="+", choices=list(s2cfg.CONTEXT_ORDER),
                   default=list(s2cfg.CONTEXT_ORDER))
    p.add_argument("--conditions", nargs="+", choices=list(s2cfg.CONDITION_CODES),
                   default=list(s2cfg.CONDITION_CODES))
    p.add_argument("--replicate", type=int, choices=[1, 2], default=1)
    p.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    p.add_argument("--data-file", default=None, help="overrides --data-dir (pilot set)")
    p.add_argument("--prompts-dir", default=str(DEFAULT_PROMPTS_DIR))
    p.add_argument("--mode", choices=["offline", "live"], default="offline")
    p.add_argument("--confirm-live", action="store_true")
    p.add_argument("--confirm-study", default=None)
    p.add_argument("--budget-ceiling", type=float, default=None, help="USD, pilot and research together")
    p.add_argument("--max-items", type=int, default=None)
    p.add_argument("--arm", choices=list(s2cfg.STUDY2B_ARMS), default=None,
                   help="Study 2b only: reasoning arm (protocol 3.2)")
    p.add_argument("--arm-high-size", choices=list(s2cfg.STUDY2B_ARM_HIGH_SIZES), default=None,
                   help="Study 2b arm High of S2B-2026 only: the size the PI set (recorded in the manifest)")
    p.add_argument("--output-limit", type=int, default=None,
                   help=("Study 2b only: output limit in tokens (pilot ladder "
                         + ", ".join(str(n) for n in s2cfg.STUDY2B_OUTPUT_LIMITS) + "; research: the frozen limit)"))
    p.add_argument("--results-dir", default=str(REPO_ROOT / "results"),
                   help="Study 1 archive (read-only; verified against study1_manifest.json)")
    p.add_argument("--runs-root", default=str(DEFAULT_RUNS_ROOT), help=argparse.SUPPRESS)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    # Keep the manuscript's context order whatever order the flags were given in.
    args.contexts = [c for c in s2cfg.CONTEXT_ORDER if c in set(args.contexts)]
    try:
        return run(args)
    except RunRefused as e:
        print(str(e))
        return EXIT_REFUSED


if __name__ == "__main__":
    sys.exit(main())
