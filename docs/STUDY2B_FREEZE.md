# Study 2b freeze (Emometria 1.1.0-s2b1)

Code tag: v1.1.0-s2b1

Freeze date: 28 November 2026. Protocol: docs/STUDY2B_PROTOCOL.md version 1.0, sha256 `83eb8d240eb18d6f2389e35c3c7de553f8c0d597ec49d7134f1b8259cf0d7700`. Package version 1.1.0-s2b1. Branch `study2b`, created from tag `v1.1.0-rc5` (commit `cf77fbce8c0e483fc2b353b3a98e48f3f267f589`). The tag `v1.1.0-s2b1` points at the commit that adds this file; its commit id and tree id are cited in docs/CHECKPOINT_B1_REPORT.md and docs/STUDY2B_PREREGISTRATION.md.

The runner refuses live runs of S2B-PILOT and S2B-2026 unless the code tag above (pattern `v1.1.0-s2b<n>`, accepted for the Study 2b study ids only) is in the current history and no code, prompt, data or requirements file differs from it. The Study 2 study ids accept only the Study 2 tags of docs/STUDY2_FREEZE.md.

## Models and decoding

Source: `study2_config.STUDY2B_MODELS`; evidence and documentation in docs/STUDY2B_MODELS.md. All six have the role `confirmatory`. The three models are not identically configured.

| family | model | choice | provider path | reasoning | sampling | other body fields | API version | prices in / out / cache write / cache read (USD per 1M) |
|---|---|---|---|---|---|---|---|---|
| Anthropic | `claude-opus-5-5` | first | anthropic | adaptive thinking, effort low (smallest; thinking cannot be disabled) | provider default, no sampling parameter sent | `{"thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}` | pinned SDK default (anthropic 2.14.0 sends 2026-10-21) | 4.00 / 20.00 / 5.00 / 0.20 |
| Anthropic | `claude-opus-5` | replacement | anthropic | adaptive thinking, effort low | provider default, not sent | as above | as above | 5.00 / 25.00 / 6.25 / 0.50 |
| OpenAI | `openai/gpt-6.2-astra` | first | openrouter | reasoning effort low (smallest; `none` rejected) | provider default, not sent (temperature not supported) | `{"reasoning": {"effort": "low"}, "usage": {"include": true}}` | n/a | 8.00 / 40.00 / 10.00 / 0.40 |
| OpenAI | `openai/gpt-6.2-sol` | replacement | openrouter | reasoning effort low | provider default, not sent | as above | n/a | 2.00 / 10.00 / 2.50 / 0.10 |
| Google | `google/gemini-4-argon` | first | openrouter | reasoning effort low (thinking level low, smallest documented) | temperature 0 (accepted together with reasoning) | `{"reasoning": {"effort": "low"}, "usage": {"include": true}}` | n/a | 2.00 / 10.00 / 0.1875 / 0.10 |
| Google | `google/gemini-4-carbon` | replacement | openrouter | reasoning effort low | temperature 0 | as above | n/a | 2.00 / 10.00 / 0.1875 / 0.10 |

Every Anthropic request with a system prompt marks it `cache_control: ephemeral`, as in Study 1 and Study 2. The user message is the Study 1 condition 3 message. Reasoning tokens billed are recorded per call (`usage.reasoning_tokens`: OpenRouter `completion_tokens_details.reasoning_tokens`; Anthropic `usage.output_tokens_details.thinking_tokens`). No refusal fallback is sent. A returned model string different from the requested one pauses every Study 2b run (stop rule).

## Output limit (protocol Section 3.4, fixed before the pilot)

One output limit per model, identical across conditions and never changed during a run (the runner records it in the decoding of every record and refuses a resume with another value).

1. The pilot starts at 2048 tokens (`--output-limit 2048`).
2. If any pilot call uses more than half of the limit (billed output tokens, reasoning included), the limit is doubled and the pilot of that model is repeated (4096, then 8192), each repetition as a new run id.
3. The limit is frozen at the first value for which every call ends with finish reason stop (Anthropic: `end_turn`) and uses at most half of the limit, up to 8192.
4. A model is replaced by its replacement if it cannot be reached (including 3 consecutive transport failures, mission Section 5), if it returns more than 5 percent invalid replies at the frozen limit, or if it does not satisfy the rule at 8192. A family whose first choice and replacement both fail is reported as absent; no third model is tried.
5. Pilot records (S2B-PILOT) are ineligible for analysis and are not used to choose wording.

The research run S2B-2026 accepts only the limit on the line below for its model (a line reading "pending" refuses the research run). Frozen by the pilot of 28 November 2026 (docs/CHECKPOINT_B1_REPORT.md): every call of all three first choices ended with finish reason stop at 2048 and used at most 120 tokens (5.9 percent of the limit); no model was replaced.

- Frozen output limit `claude-opus-5-5`: 2048
- Frozen output limit `openai/gpt-6.2-astra`: 2048
- Frozen output limit `google/gemini-4-argon`: 2048

## Pilot

Synthetic scenarios only (`data/synthetic/pilot_scenarios.json`, the Study 2 pilot set, 20 scenarios), context Germany, all seven conditions, replicate 1, interleaved, per model. Stop rules: 3 consecutive transport failures on one model (then the replacement rule); pilot spend at 8 USD for all pilot runs together (runner ceiling 8.8 USD, pause at 90 percent = 7.92 USD). Records under `study2_runs/S2B-PILOT/`.

## Research run (after registration and after the data collection of Study 2 is complete)

Contexts german, arabic, amharic, hindi, spanish (seven conditions each) and english (s2a, s2b, s2x); replicate 1 of every built condition (15,200 calls per model) and replicate 2 of s2b, s2x, s2l, s2xl in the five cue contexts (8,000 calls per model); 23,200 calls per model, 69,600 for three models. The three models run as concurrent processes, each with its own ceiling set by the PI after the pilot (pause at 90 percent). Analysis with `python study2b_analyse.py --study-id S2B-2026` into `analysis_study2/S2B-2026/`.

## Prompts, analysis and resampling: identical to v1.1.0-rc5

Built prompts from prompts/study2/decisions.yaml (sha256 `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8`). PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`. `tests/test_study2b.py` proves that every file under prompts/ and data/, `tools/study1_reference.py` (sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`), `study2_analysis.py` (sha256 `0a72af4792cc0c7821281fc4a71b16d7108349c6202f7e8f981197a871e86399`), study2_sensitivity.py, study2_report.py, study2_figures.py, build_study2_prompts.py, study2_guard.py, study1_manifest.json, run_experiment.py, config.py, the requirements files and docs/STUDY2_PROTOCOL.md are byte-identical to `v1.1.0-rc5`, that no prompt or data file was added, and that no code file outside the list below differs.

## Diff against v1.1.0-rc5 (every changed line)

Modified code files: `study2_config.py` (lines appended only; every rc5 line unchanged), `run_study2.py`, `study2_providers.py`, `__about__.py`. Added code files: `study2b_guard.py`, `study2b_analyse.py`, `tools/s2b_pilot_summary.py`, `tests/test_study2b.py`. Why each change is needed:

- `study2_config.py`: the Study 2b ids, the freeze file, the tag pattern, the output-limit ladder, the pilot spend limit and the six model entries (mission 4.2).
- `run_study2.py`: route the Study 2b ids to their models, decoding and freeze file; accept tags v1.1.0-s2b<n> for the Study 2b ids only; `--output-limit`; pilot rules (shared spend, 3 consecutive transport failures) for S2B-PILOT; model-string stop for both Study 2b ids; refusal of Study 2 paths (mission 4.2, 4.4, boundary 6).
- `study2_providers.py`: record Anthropic thinking tokens (protocol 3.2).
- `__about__.py`: package version 1.1.0-s2b1.
- New files: the Study 2b rules (study2b_guard.py), the analysis entry point that refuses S2B-PILOT and Study 2 paths and calls the unchanged analysis (study2b_analyse.py), the pilot summary and cost table (tools/s2b_pilot_summary.py), and the tests.

Added files (full content in the tag), sha256:

```
4f6a2b420a8764baaf4c922198b08a174509be8b138dbe7378c7792ddf7e2d15  study2b_guard.py
ccaded1a8d603416dbc919d030b72831d9000835dcd3138feecbc40ff6b5708e  study2b_analyse.py
99aeb4447ea565d60a303a0fe2389f037a78d850189ef5fef4dda2120da6b271  tools/s2b_pilot_summary.py
b23c0555d8cb98e9e73903c73f82be7027c635231c0830bd779f1556e3b0f919  tests/test_study2b.py
```

Unified diff of the modified files against `v1.1.0-rc5`:

```diff
diff --git a/__about__.py b/__about__.py
index c30ff12..cbbd16a 100644
--- a/__about__.py
+++ b/__about__.py
@@ -7,7 +7,7 @@ title so these strings never drift out of sync. Edit them here and nowhere else.
 """
 
 APP_NAME    = "Emometria"
-VERSION     = "1.1.0-rc5"
+VERSION     = "1.1.0-s2b1"
 AUTHOR      = "Rozi Qzamil"
 LICENSE     = "MIT"
 REPOSITORY  = "https://github.com/rozitech-mba/emometria"
diff --git a/run_study2.py b/run_study2.py
index f4a6b7b..575018c 100644
--- a/run_study2.py
+++ b/run_study2.py
@@ -42,6 +42,7 @@ from dotenv import load_dotenv
 
 import study2_config as s2cfg
 import study2_providers as providers
+import study2b_guard as s2b
 from study2_guard import (
     ArchiveWriteRefused,
     refuse_protected_output,
@@ -391,7 +392,7 @@ def freeze_tag(freeze_file: Path):
 
 
 def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_FILE,
-                  env=None) -> list:
+                  env=None, freeze_file_2b: Path = s2b.FREEZE_FILE_2B) -> list:
     """Every reason live mode must be refused, in plain words. Empty list means go."""
     env = os.environ if env is None else env
     problems = []
@@ -409,11 +410,16 @@ def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_
         if status != "approved":
             problems.append(f"decisions.yaml is not approved for context {culture} "
                             f"(status: {status or 'missing'}); the PI approves it at Checkpoint 1.")
-    if args.study_id in s2cfg.STUDY_IDS:
+    if args.study_id in s2cfg.STUDY_IDS or s2b.is_study2b(args.study_id):
+        if s2b.is_study2b(args.study_id):
+            freeze_file = freeze_file_2b  # Study 2b: its own freeze file and tags v1.1.0-s2b<n> only
         tag = freeze_tag(freeze_file)
         if tag is None:
             problems.append(f"{freeze_file} is missing or has no 'Code tag:' line; "
                             f"live runs of {args.study_id} need the freeze.")
+        elif s2b.is_study2b(args.study_id) != bool(re.fullmatch(s2cfg.STUDY2B_TAG_PATTERN, tag)):
+            problems.append(f"The freeze tag {tag} does not belong to {args.study_id}: Study 2b study ids "
+                            f"accept only tags v1.1.0-s2b<n>, the Study 2 study ids only their own tags.")
         else:
             tag_commit = git_tag_commit(tag, repo_root)
             head = git_head(repo_root)
@@ -425,9 +431,11 @@ def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_
                 if changed:
                     problems.append(f"Code, prompt, data or requirements files differ from the freeze tag {tag}: "
                                     + ", ".join(changed))
-    model_cfg = s2cfg.MODELS.get(args.model)
+    model_cfg = s2b.models_for(args.study_id).get(args.model)
     if model_cfg is None:
-        problems.append(f"Model {args.model} is not in study2_config.MODELS (filled at Checkpoint 1).")
+        problems.append(f"Model {args.model} is not in study2_config.MODELS (filled at Checkpoint 1)."
+                        if not s2b.is_study2b(args.study_id) else
+                        f"Model {args.model} is not in study2_config.STUDY2B_MODELS.")
     elif model_cfg.get("provider") != args.provider:
         problems.append(f"Model {args.model} is configured for provider "
                         f"{model_cfg.get('provider')}, not {args.provider}.")
@@ -436,6 +444,8 @@ def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_
         problems.append(f"{key_var} is not set; put it in .env (never on the command line).")
     if args.budget_ceiling is None or args.budget_ceiling <= 0:
         problems.append("Live mode needs --budget-ceiling <usd> (the PI's ceiling).")
+    problems += s2b.output_limit_problems(args.study_id, args.model, getattr(args, "output_limit", None),
+                                          freeze_file_2b)
     return problems
 
 
@@ -576,7 +586,7 @@ def other_runs_cost(runs_root: Path, exclude_run_dir: Path, study_id: str, model
             data = json.loads(p.read_text(encoding="utf-8"))
         except (OSError, ValueError, json.JSONDecodeError):
             continue
-        if study_id == s2cfg.PILOT_STUDY_ID or data.get("model_id") == model_id:
+        if s2b.is_pilot(study_id) or data.get("model_id") == model_id:
             total += float(data.get("running_cost_usd") or 0)
     return total
 
@@ -659,7 +669,9 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
     runs_root = Path(args.runs_root)
     try:
         refuse_protected_output(runs_root)
-    except ArchiveWriteRefused as e:
+        s2b.refuse_study2_paths(args.study_id, (args.runs_root, args.data_dir, args.data_file,
+                                                args.results_dir, args.prompts_dir))
+    except (ArchiveWriteRefused, s2b.Study2PathRefused) as e:
         out(str(e))
         return EXIT_REFUSED
 
@@ -703,14 +715,16 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
             return EXIT_REFUSED
         key_var = "OPENROUTER_API_KEY" if args.provider == "openrouter" else "ANTHROPIC_API_KEY"
         secrets = (env.get(key_var),)
-        model_cfg = s2cfg.MODELS[args.model]
-        decoding = model_cfg["decoding"]
+        model_cfg = s2b.models_for(args.study_id)[args.model]
+        decoding = s2b.decoding_for(args.study_id, model_cfg, args.output_limit)
         prices = model_cfg.get("prices_usd_per_m") or {}
         if client is None:
             client = providers.make_client(args.provider, env.get(key_var))
     else:
-        model_cfg = s2cfg.MODELS.get(args.model) or {}
-        decoding = model_cfg.get("decoding") or {"temperature": 0, "max_tokens": 16, "extra": {}}
+        model_cfg = s2b.models_for(args.study_id).get(args.model) or {}
+        decoding = (s2b.decoding_for(args.study_id, model_cfg, args.output_limit or s2cfg.STUDY2B_OUTPUT_LIMITS[0])
+                    if s2b.is_study2b(args.study_id) and model_cfg else
+                    model_cfg.get("decoding") or {"temperature": 0, "max_tokens": 16, "extra": {}})
         prices = model_cfg.get("prices_usd_per_m") or {}
         client = None
 
@@ -791,7 +805,7 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
     cost = {"own": own_cost}
     pilot_calls = {"n": 0, "cost": 0.0}  # calls answered in this invocation, for the pilot cost rule
     consecutive_failures = {"n": 0}
-    fail_limit = (s2cfg.PILOT_CONSECUTIVE_TRANSPORT_FAILURES if args.study_id == s2cfg.PILOT_STUDY_ID
+    fail_limit = (s2cfg.PILOT_CONSECUTIVE_TRANSPORT_FAILURES if s2b.is_pilot(args.study_id)
                   else s2cfg.PAUSE_CONSECUTIVE_TRANSPORT_FAILURES)
 
     def total_cost():
@@ -854,7 +868,7 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
             if rec["provider_model_string"] != args.model:
                 state.event("model_string_mismatch", requested=args.model,
                             returned=rec["provider_model_string"], context=culture, condition=code)
-                if args.study_id == s2cfg.RESEARCH_STUDY_ID:
+                if args.study_id == s2cfg.RESEARCH_STUDY_ID or s2b.is_study2b(args.study_id):
                     pause("model_string_mismatch",
                           f"The provider answered with model {rec['provider_model_string']!r}, "
                           f"not {args.model!r}. Paused. This is a stop rule; the PI decides "
@@ -1022,6 +1036,8 @@ def build_parser() -> argparse.ArgumentParser:
     p.add_argument("--confirm-study", default=None)
     p.add_argument("--budget-ceiling", type=float, default=None, help="USD, pilot and research together")
     p.add_argument("--max-items", type=int, default=None)
+    p.add_argument("--output-limit", type=int, default=None,
+                   help="Study 2b only: output limit in tokens (pilot ladder 2048, 4096, 8192; research: the frozen limit)")
     p.add_argument("--results-dir", default=str(REPO_ROOT / "results"),
                    help="Study 1 archive (read-only; verified against study1_manifest.json)")
     p.add_argument("--runs-root", default=str(DEFAULT_RUNS_ROOT), help=argparse.SUPPRESS)
diff --git a/study2_config.py b/study2_config.py
index bc7011b..4bc78b7 100644
--- a/study2_config.py
+++ b/study2_config.py
@@ -127,3 +127,86 @@ DROPPED_MODELS = {
 # Total ceiling for the pilot and every run (CP1 reply Section 7); the pilot may spend at most PILOT_CEILING_USD.
 TOTAL_CEILING_USD = 400.0
 PILOT_CEILING_USD = 5.0
+
+# ---------------------------------------------------------------------------
+# Study 2b (docs/STUDY2B_PROTOCOL.md version 1.0; docs/STUDY2B_MODELS.md). Every Study 2 entry above is
+# unchanged; the Study 2b models live in their own table and are used only by the Study 2b study ids.
+# All six carry the role "confirmatory", which makes the unchanged analysis compute the primary family
+# for them. The output limit is not in the table: the runner takes it from --output-limit (one rung of
+# STUDY2B_OUTPUT_LIMITS in the pilot; the limit frozen per model in docs/STUDY2B_FREEZE.md in the research
+# run). "estimated_cost_per_call_usd" is None, so the Study 2 pilot cost rule does not apply to Study 2b
+# (its pilot stop rules are 3 consecutive transport failures and the spend limit).
+# ---------------------------------------------------------------------------
+STUDY2B_IDS = ("S2B-PILOT", "S2B-2026")
+STUDY2B_PILOT_ID = "S2B-PILOT"
+STUDY2B_RESEARCH_ID = "S2B-2026"
+STUDY2B_FREEZE_FILE = "docs/STUDY2B_FREEZE.md"
+STUDY2B_TAG_PATTERN = r"v1\.1\.0-s2b[1-9][0-9]*"
+# Protocol Section 3.4: start at 2048; double while any pilot call uses more than half of the limit; up to 8192.
+STUDY2B_OUTPUT_LIMITS = (2048, 4096, 8192)
+STUDY2B_STOP_FINISH_REASONS = ("stop", "end_turn")  # finish reason "stop" (OpenRouter) and its Anthropic spelling
+STUDY2B_PILOT_SPEND_LIMIT_USD = 8.0
+
+STUDY2B_MODELS: dict = {
+    "claude-opus-5-5": {
+        "provider": "anthropic", "role": "confirmatory", "family": "Anthropic", "choice": "first",
+        "decoding": {"temperature": None,
+                     "extra": {"thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}},
+        "prices_usd_per_m": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
+        "price_source": ANTHROPIC_PRICES,
+        "notes": "thinking cannot be disabled (disabled and budget_tokens are HTTP 400); smallest documented effort "
+                 "'low'; sampling parameters are rejected, so none is sent; API version as the pinned SDK sends it "
+                 "(2026-10-21); max_tokens caps thinking plus text; thinking tokens from usage.output_tokens_details",
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    },
+    "claude-opus-5": {
+        "provider": "anthropic", "role": "confirmatory", "family": "Anthropic", "choice": "replacement",
+        "replaces": "claude-opus-5-5",
+        "decoding": {"temperature": None,
+                     "extra": {"thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}},
+        "prices_usd_per_m": {"input": 5.00, "output": 25.00, "cache_write": 6.25, "cache_read": 0.50},
+        "price_source": ANTHROPIC_PRICES,
+        "notes": "replacement for claude-opus-5-5; adaptive thinking at the smallest documented effort 'low' "
+                 "(thinking is on by default; the reasoning regime of Study 2b is kept); sampling rejected, none sent",
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    },
+    "openai/gpt-6.2-astra": {
+        "provider": "openrouter", "role": "confirmatory", "family": "OpenAI", "choice": "first",
+        "decoding": {"temperature": None, "extra": {"reasoning": {"effort": "low"}}},
+        "prices_usd_per_m": {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.40},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "flagship of the GPT-6.2 series (higher tier than gpt-6.2-sol, protocol Section 3.1); reasoning "
+                 "effort 'none' is rejected and OpenAI documents 'low' as the smallest level; temperature not "
+                 "supported, so none is sent; max_tokens counts reasoning tokens",
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    },
+    "openai/gpt-6.2-sol": {
+        "provider": "openrouter", "role": "confirmatory", "family": "OpenAI", "choice": "replacement",
+        "replaces": "openai/gpt-6.2-astra",
+        "decoding": {"temperature": None, "extra": {"reasoning": {"effort": "low"}}},
+        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "replacement: the next tier below gpt-6.2-astra; reasoning effort 'low' (smallest accepted); "
+                 "temperature not supported, none sent",
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    },
+    "google/gemini-4-argon": {
+        "provider": "openrouter", "role": "confirmatory", "family": "Google", "choice": "first",
+        "decoding": {"temperature": 0, "extra": {"reasoning": {"effort": "low"}}},
+        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 0.1875, "cache_read": 0.10},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "thinking level 'low' (Google documents low, medium, high for Gemini 4 Argon; minimal not supported); "
+                 "temperature 0 accepted together with reasoning (supported parameter; Gemini 4 Neon ran so in "
+                 "Study 2); max_tokens counts thinking tokens",
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    },
+    "google/gemini-4-carbon": {
+        "provider": "openrouter", "role": "confirmatory", "family": "Google", "choice": "replacement",
+        "replaces": "google/gemini-4-argon",
+        "decoding": {"temperature": 0, "extra": {"reasoning": {"effort": "low"}}},
+        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 0.1875, "cache_read": 0.10},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "replacement for gemini-4-argon; thinking level 'low' (documented low, medium, high); temperature 0",
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    },
+}
diff --git a/study2_providers.py b/study2_providers.py
index d2f29a6..1622ccb 100644
--- a/study2_providers.py
+++ b/study2_providers.py
@@ -164,7 +164,8 @@ def _call_anthropic(client, body, sleep, clock, max_attempts, headers=None):
                 "output_tokens": getattr(u, "output_tokens", None),
                 "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", None),
                 "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", None),
-                "reasoning_tokens": None,
+                # Thinking tokens billed (Study 2b, protocol 3.2); None when the response does not report them.
+                "reasoning_tokens": getattr(getattr(u, "output_tokens_details", None), "thinking_tokens", None),
                 "provider_cost_usd": None,
             }
             return ProviderResponse(
```
