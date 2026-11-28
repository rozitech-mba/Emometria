# Study 2b freeze (Emometria 1.1.0-s2b2)

Code tag: v1.1.0-s2b2

Freeze date: 28 November 2026. Protocol: docs/STUDY2B_PROTOCOL.md version 1.1, sha256 `f308e2ef41b77c34be35f7a12f774cd593e0984cb436937e73a9148b4a870876` (replaces version 1.0, `83eb8d24...0d7700`, which was piloted and not registered). Package version 1.1.0-s2b2. Branch `study2b`, created from tag `v1.1.0-rc5` (commit `cf77fbce8c0e483fc2b353b3a98e48f3f267f589`). The tag `v1.1.0-s2b2` points at the commit that adds this version of the file; its commit id and tree id are cited in docs/CHECKPOINT_B1_REPORT.md and docs/STUDY2B_PREREGISTRATION.md. Tag `v1.1.0-s2b1` (protocol 1.0) stays.

The runner refuses live runs of S2B-PILOT and S2B-2026 unless the code tag above (pattern `v1.1.0-s2b<n>`, accepted for the Study 2b study ids only) is in the current history and no code, prompt, data or requirements file differs from it. The Study 2 study ids accept only the Study 2 tags of docs/STUDY2_FREEZE.md.

## Models, arms and decoding

Source: `study2_config.STUDY2B_ENTRIES` (twelve entries, model x arm, all role `confirmatory`); evidence and documentation in docs/STUDY2B_MODELS.md. The runner selects an entry with `--model <id> --arm low|high`. Within a model the two arms differ in the reasoning level alone. The three models are not identically configured.

| family | model | choice | path | arm Low | arm High | sampling | prices in / out / cache write / cache read (USD per 1M) |
|---|---|---|---|---|---|---|---|
| Anthropic | `claude-fable-5-2` | first | anthropic | `{"thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}` | same, `"effort": "high"` | none sent (rejected) | 8.00 / 40.00 / 10.00 / 0.20 |
| Anthropic | `claude-opus-5-5` | replacement | anthropic | as above, effort low | effort high | none sent (rejected) | 4.00 / 20.00 / 5.00 / 0.20 |
| OpenAI | `openai/gpt-6.2-astra` | first | openrouter | `{"reasoning": {"effort": "low"}, "usage": {"include": true}}` | same, `"effort": "high"` | none sent (not supported) | 8.00 / 40.00 / 10.00 / 0.40 |
| OpenAI | `openai/gpt-6.2-sol` | replacement | openrouter | effort low | effort high | none sent | 2.00 / 10.00 / 2.50 / 0.10 |
| Google | `google/gemini-4-carbon` | first | openrouter | `{"temperature": 0, "reasoning": {"effort": "low"}, "usage": {"include": true}}` | same, `"effort": "high"` | temperature 0 | 2.00 / 10.00 / 0.1875 / 0.10 |
| Google | `google/gemini-4-argon` | replacement | openrouter | effort low | effort high | temperature 0 | 2.00 / 10.00 / 0.1875 / 0.10 |

Anthropic: API version as the pinned SDK sends it (anthropic 2.14.0: 2026-10-21); every request with a system prompt marks it `cache_control: ephemeral`; no refusal fallback is sent. The user message is the Study 1 condition 3 message. Reasoning tokens billed are recorded per call (OpenRouter `completion_tokens_details.reasoning_tokens`; Anthropic `usage.output_tokens_details.thinking_tokens`). OpenRouter requests of the Study 2b ids use a 600-second read timeout (Study 2: 120 seconds, unchanged). A returned model string different from the requested one pauses every Study 2b run (stop rule).

## Size of arm High (protocol 3.2)

Selected at run time by the PI's command, like the ceilings, with `--arm-high-size` (S2B-2026, arm High only) and recorded in the run manifest (`arm_high_size`; arm Low records `full`). A resume with another size is refused.

| size | arm High runs | calls per model |
|---|---|---|
| `full` | replicate 1 of every condition, replicate 2 of s2b, s2x, s2l, s2xl in the five cue contexts | 23,200 |
| `rep1` | replicate 1 of every condition | 15,200 |
| `primary` | replicate 1 of s2b, s2x, s2l, s2xl, s2m in the five cue contexts | 10,000 |

The runner refuses an arm High command whose replicate, contexts or conditions fall outside the size. Arm Low always runs the full design (23,200 calls per model) and refuses `--arm-high-size`.

## Output limit and pilot rules (protocol Section 3.4, fixed before the pilot)

1. Synthetic scenarios only (`data/synthetic/pilot_scenarios.json`, 20 scenarios), context Germany, all seven conditions, replicate 1, interleaved, per model and arm; one run id per model, arm and limit.
2. Arm High is piloted first, from 2048 tokens. The pass stops at the first call that uses more than half of the limit (billed output tokens, reasoning included; the runner pauses with reason `pilot_half_limit`); the limit is doubled and the pass repeated, on the ladder 2048, 4096, 8192, 16384.
3. The model's limit is the first value at which every arm High call ends with a normal finish reason (`stop`; Anthropic `end_turn`) and uses at most half of the limit. Arm Low is then piloted at that limit and must meet the same rule. One limit per model, the same in both arms, never changed during a run.
4. A model passes if, in both arms at its limit, it is reached, returns the requested model identifier, meets the limit rule and returns at most 5 percent invalid replies.
5. Replacement: a first choice that does not pass is replaced by its family's replacement, piloted in both arms under the same rules. If the replacement does not pass either, the family runs arm Low alone, with the first choice if it met the rules in arm Low, otherwise with the replacement if it did; otherwise the family is reported as absent.
6. Stop rules: 3 consecutive transport failures on one model; pilot spend at 40 USD in total, including the 1.34 USD of the version 1.0 pilot (runner ceiling 43.8 USD, pause at 90 percent = 39.42 USD, shared by every S2B-PILOT run).
7. Pilot records (S2B-PILOT) are ineligible for analysis and are not used to choose wording. The records of the version 1.0 pilot stay in place.

The research run S2B-2026 accepts only the limit on the line below for its model, in both arms (a line without a number refuses the research run). Frozen by the pilot of 28 November 2026 under tag v1.1.0-s2b2 (docs/CHECKPOINT_B1_REPORT.md):

- Frozen output limit `claude-fable-5-2`: 2048
- Frozen output limit `openai/gpt-6.2-astra`: 2048
- Frozen output limit `google/gemini-4-argon`: 8192
- Frozen output limit `google/gemini-4-carbon`: none (did not pass: in arm High one call used the whole limit and ended on it at 2048, 4096, 8192 and 16384; replaced by google/gemini-4-argon)
- Frozen output limit `claude-opus-5-5`: none (not piloted under protocol 1.1; the first choice passed)
- Frozen output limit `openai/gpt-6.2-sol`: none (not piloted; the first choice passed)

Models of the research run: claude-fable-5-2 (Anthropic), openai/gpt-6.2-astra (OpenAI), google/gemini-4-argon (Google, replacement), each in arm Low and arm High.

## Research run (after registration and after the data collection of Study 2 is complete)

Arm Low: contexts german, arabic, amharic, hindi, spanish (seven conditions each) and english (s2a, s2b, s2x); replicate 1 of every built condition (15,200 calls per model) and replicate 2 of s2b, s2x, s2l, s2xl in the five cue contexts (8,000); 23,200 calls per model. Arm High: the size above. Each model and arm runs under its own run id and its own ceiling set by the PI after the pilot (pause at 90 percent). Analysis: `python study2b_analyse.py --study-id S2B-2026` (unchanged Study 2 analysis, per run, so per model and arm) and `python study2b_reasoning_contrast.py` (the reasoning contrast of protocol 3.3), both into `analysis_study2/S2B-2026/`.

## Reasoning contrast (protocol 3.3)

`study2b_reasoning_contrast.py`: per model and cue context, replicate 1, (1) each of the four primary contrasts in arm High minus arm Low and (2) each condition present in both arms, High minus Low, for accuracy, balanced accuracy, macro-F1 and neutral share; percentile cluster bootstrap, 10,000 resamples, seed 42, through tools/study1_reference.py, with all cells of a cluster kept together across conditions and arms (items recorded in every cell of the estimand). Next to every row: the mean reasoning tokens billed per call in each arm and the replicate agreement within each arm (none for an arm High limited to replicate 1). A model whose arm High bills no more reasoning tokens per call than its arm Low is marked "uninformative about reasoning". It refuses S2B-PILOT, every other study id, synthetic and dry-run records, and every Study 2 path.

## Prompts, analysis and resampling: identical to v1.1.0-rc5

Built prompts from prompts/study2/decisions.yaml (sha256 `81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8`). PROMPT_MANIFEST.json sha256 `cfdedbe534fd5de0706b80ec3648fb1ad08253002a3dc03ef56ad02caeeafe7e`. `tests/test_study2b.py` proves that every file under prompts/ and data/, `tools/study1_reference.py` (sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`), `study2_analysis.py` (sha256 `0a72af4792cc0c7821281fc4a71b16d7108349c6202f7e8f981197a871e86399`), study2_sensitivity.py, study2_report.py, study2_figures.py, build_study2_prompts.py, study2_guard.py, study1_manifest.json, run_experiment.py, config.py, the requirements files and docs/STUDY2_PROTOCOL.md are byte-identical to `v1.1.0-rc5`, that no prompt or data file was added, and that no code file outside the list below differs.

## Diff against v1.1.0-rc5 (every changed line)

Modified code files: `study2_config.py` (lines appended only; every rc5 line unchanged), `run_study2.py`, `study2_providers.py`, `__about__.py`. Added code files: `study2b_guard.py`, `study2b_analyse.py`, `study2b_reasoning_contrast.py`, `tools/s2b_pilot_summary.py`, `tests/test_study2b.py`. Why each change is needed:

- `study2_config.py`: the Study 2b ids, freeze file, tag pattern, output-limit ladder to 16384, pilot spend limit, request timeout, arms, sizes of arm High and the twelve entries (model x arm).
- `run_study2.py`: route the Study 2b ids to their entries (`--arm`), decoding (`--output-limit`) and freeze file; accept tags v1.1.0-s2b<n> for the Study 2b ids only; `--arm-high-size` with its checks, recorded in the manifest and verified on resume; pilot rules for S2B-PILOT (shared spend, 3 consecutive transport failures, the pass stops at the first call over half the limit); model-string stop for both Study 2b ids; refusal of Study 2 paths; the Study 2b request timeout.
- `study2_providers.py`: record Anthropic thinking tokens (protocol 3.2); pass the request timeout to the OpenRouter call (default 120 seconds, the Study 2 value).
- `__about__.py`: package version 1.1.0-s2b2.
- New files: the Study 2b rules (study2b_guard.py), the analysis entry point that refuses S2B-PILOT and Study 2 paths and calls the unchanged analysis (study2b_analyse.py), the reasoning contrast (study2b_reasoning_contrast.py), the pilot summary and cost table (tools/s2b_pilot_summary.py), and the tests.

Added files (full content in the tag), sha256:

```
6fdfd9c6010c7b1887dd471519578a162401ed331185543a98df68b35448efda  study2b_guard.py
ccaded1a8d603416dbc919d030b72831d9000835dcd3138feecbc40ff6b5708e  study2b_analyse.py
08ec680476501c2aac92b552cb5c39d74f5d25ebd46766b3496152741535aee2  study2b_reasoning_contrast.py
28c0a4e8bd6f7a8e9acffc39c83af24f138ce2a02d99079120ff4e5d22e5f9c7  tools/s2b_pilot_summary.py
0c0747cd0bc2fd309b81d24ef636ecc69c09cd13608033e3a79527fe54c340b4  tests/test_study2b.py
```

Unified diff of the modified files against `v1.1.0-rc5`:

```diff
diff --git a/__about__.py b/__about__.py
index c30ff12..c25043e 100644
--- a/__about__.py
+++ b/__about__.py
@@ -7,7 +7,7 @@ title so these strings never drift out of sync. Edit them here and nowhere else.
 """
 
 APP_NAME    = "Emometria"
-VERSION     = "1.1.0-rc5"
+VERSION     = "1.1.0-s2b2"
 AUTHOR      = "Rozi Qzamil"
 LICENSE     = "MIT"
 REPOSITORY  = "https://github.com/rozitech-mba/emometria"
diff --git a/run_study2.py b/run_study2.py
index f4a6b7b..56cc74b 100644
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
@@ -425,9 +431,12 @@ def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_
                 if changed:
                     problems.append(f"Code, prompt, data or requirements files differ from the freeze tag {tag}: "
                                     + ", ".join(changed))
-    model_cfg = s2cfg.MODELS.get(args.model)
+    model_cfg = s2b.model_config(args.study_id, args.model, getattr(args, "arm", None))
     if model_cfg is None:
-        problems.append(f"Model {args.model} is not in study2_config.MODELS (filled at Checkpoint 1).")
+        problems.append(f"Model {args.model} is not in study2_config.MODELS (filled at Checkpoint 1)."
+                        if not s2b.is_study2b(args.study_id) else
+                        f"Model {args.model} with arm {getattr(args, 'arm', None)} is not in "
+                        f"study2_config.STUDY2B_ENTRIES.")
     elif model_cfg.get("provider") != args.provider:
         problems.append(f"Model {args.model} is configured for provider "
                         f"{model_cfg.get('provider')}, not {args.provider}.")
@@ -436,6 +445,10 @@ def live_problems(args, repo_root: Path = REPO_ROOT, freeze_file: Path = FREEZE_
         problems.append(f"{key_var} is not set; put it in .env (never on the command line).")
     if args.budget_ceiling is None or args.budget_ceiling <= 0:
         problems.append("Live mode needs --budget-ceiling <usd> (the PI's ceiling).")
+    problems += s2b.output_limit_problems(args.study_id, args.model, getattr(args, "output_limit", None),
+                                          freeze_file_2b)
+    problems += s2b.arm_problems(args.study_id, getattr(args, "arm", None), getattr(args, "arm_high_size", None),
+                                 args.replicate, args.contexts, args.conditions)
     return problems
 
 
@@ -576,7 +589,7 @@ def other_runs_cost(runs_root: Path, exclude_run_dir: Path, study_id: str, model
             data = json.loads(p.read_text(encoding="utf-8"))
         except (OSError, ValueError, json.JSONDecodeError):
             continue
-        if study_id == s2cfg.PILOT_STUDY_ID or data.get("model_id") == model_id:
+        if s2b.is_pilot(study_id) or data.get("model_id") == model_id:
             total += float(data.get("running_cost_usd") or 0)
     return total
 
@@ -596,7 +609,10 @@ def verify_resume(state: RunState, args, ctx, data_hashes: dict, prompt_hashes:
                              f"Nothing was changed. Use a new --run-id or restore the manifest.")
         return
     checks = [("study_id", args.study_id), ("model_id", args.model), ("provider", args.provider),
-              ("decoding", ctx["decoding"]), ("dry_run", mode == "offline")]
+              ("decoding", ctx["decoding"]), ("dry_run", mode == "offline"),
+              ("arm", getattr(args, "arm", None)),
+              ("arm_high_size", s2b.size_recorded(args.study_id, getattr(args, "arm", None),
+                                                  getattr(args, "arm_high_size", None)))]
     for field, value in checks:
         if m.get(field) != value:
             raise RunRefused(f"Resume refused: {field} in the manifest is {m.get(field)!r}, this "
@@ -659,7 +675,9 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
     runs_root = Path(args.runs_root)
     try:
         refuse_protected_output(runs_root)
-    except ArchiveWriteRefused as e:
+        s2b.refuse_study2_paths(args.study_id, (args.runs_root, args.data_dir, args.data_file,
+                                                args.results_dir, args.prompts_dir))
+    except (ArchiveWriteRefused, s2b.Study2PathRefused) as e:
         out(str(e))
         return EXIT_REFUSED
 
@@ -703,14 +721,16 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
             return EXIT_REFUSED
         key_var = "OPENROUTER_API_KEY" if args.provider == "openrouter" else "ANTHROPIC_API_KEY"
         secrets = (env.get(key_var),)
-        model_cfg = s2cfg.MODELS[args.model]
-        decoding = model_cfg["decoding"]
+        model_cfg = s2b.model_config(args.study_id, args.model, args.arm)
+        decoding = s2b.decoding_for(args.study_id, model_cfg, args.output_limit)
         prices = model_cfg.get("prices_usd_per_m") or {}
         if client is None:
             client = providers.make_client(args.provider, env.get(key_var))
     else:
-        model_cfg = s2cfg.MODELS.get(args.model) or {}
-        decoding = model_cfg.get("decoding") or {"temperature": 0, "max_tokens": 16, "extra": {}}
+        model_cfg = s2b.model_config(args.study_id, args.model, args.arm) or {}
+        decoding = (s2b.decoding_for(args.study_id, model_cfg, args.output_limit or s2cfg.STUDY2B_OUTPUT_LIMITS[0])
+                    if s2b.is_study2b(args.study_id) and model_cfg else
+                    model_cfg.get("decoding") or {"temperature": 0, "max_tokens": 16, "extra": {}})
         prices = model_cfg.get("prices_usd_per_m") or {}
         client = None
 
@@ -751,6 +771,8 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
             "prices_usd_per_m": prices, "package_version": package_version(),
             "python_version": platform.python_version(),
             "role": model_cfg.get("role"),
+            **({"arm": args.arm, "arm_high_size": s2b.size_recorded(args.study_id, args.arm, args.arm_high_size)}
+               if s2b.is_study2b(args.study_id) else {}),
             "user_message_template": "CLASSIFICATION_INSTRUCTION + blank line + question (Study 1 C3)",
             "classification_instruction_sha256": sha256_text(CLASSIFICATION_INSTRUCTION),
             "parser_version": PARSER_VERSION,
@@ -791,7 +813,7 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
     cost = {"own": own_cost}
     pilot_calls = {"n": 0, "cost": 0.0}  # calls answered in this invocation, for the pilot cost rule
     consecutive_failures = {"n": 0}
-    fail_limit = (s2cfg.PILOT_CONSECUTIVE_TRANSPORT_FAILURES if args.study_id == s2cfg.PILOT_STUDY_ID
+    fail_limit = (s2cfg.PILOT_CONSECUTIVE_TRANSPORT_FAILURES if s2b.is_pilot(args.study_id)
                   else s2cfg.PAUSE_CONSECUTIVE_TRANSPORT_FAILURES)
 
     def total_cost():
@@ -825,7 +847,8 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
         try:
             resp = providers.call(args.provider, client, body, sleep=sleep,
                                   max_attempts=s2cfg.MAX_ATTEMPTS,
-                                  headers=providers.request_headers(args.provider, decoding))
+                                  headers=providers.request_headers(args.provider, decoding),
+                                  timeout=s2b.request_timeout(args.study_id))
         except providers.TransportFailure as f:
             for ev in f.retry_events:
                 state.event("retry", context=culture, condition=code, index=index, **ev)
@@ -854,11 +877,16 @@ def run(args, *, client=None, sleep=time.sleep, env=None, out=print) -> int:
             if rec["provider_model_string"] != args.model:
                 state.event("model_string_mismatch", requested=args.model,
                             returned=rec["provider_model_string"], context=culture, condition=code)
-                if args.study_id == s2cfg.RESEARCH_STUDY_ID:
+                if args.study_id == s2cfg.RESEARCH_STUDY_ID or s2b.is_study2b(args.study_id):
                     pause("model_string_mismatch",
                           f"The provider answered with model {rec['provider_model_string']!r}, "
                           f"not {args.model!r}. Paused. This is a stop rule; the PI decides "
                           f"whether to resume.", culture, records_by_code, paths)
+        if s2b.pilot_half_limit(args.study_id, rec, decoding):
+            pause("pilot_half_limit",
+                  f"Call {culture} {code} item {rec['index']} used {rec['usage'].get('output_tokens')} output tokens, "
+                  f"more than half of the limit {decoding['max_tokens']}. Pass stopped (protocol 3.4): double the "
+                  f"limit and repeat the pass under a new run id.", culture, records_by_code, paths)
         if args.budget_ceiling and total_cost() >= s2cfg.PAUSE_COST_FRACTION * args.budget_ceiling:
             pause("budget",
                   f"Running cost {total_cost():.2f} USD reached 90 percent of the ceiling "
@@ -1022,6 +1050,12 @@ def build_parser() -> argparse.ArgumentParser:
     p.add_argument("--confirm-study", default=None)
     p.add_argument("--budget-ceiling", type=float, default=None, help="USD, pilot and research together")
     p.add_argument("--max-items", type=int, default=None)
+    p.add_argument("--arm", choices=list(s2cfg.STUDY2B_ARMS), default=None,
+                   help="Study 2b only: reasoning arm (protocol 3.2)")
+    p.add_argument("--arm-high-size", choices=list(s2cfg.STUDY2B_ARM_HIGH_SIZES), default=None,
+                   help="Study 2b arm High of S2B-2026 only: the size the PI set (recorded in the manifest)")
+    p.add_argument("--output-limit", type=int, default=None,
+                   help="Study 2b only: output limit in tokens (pilot ladder 2048, 4096, 8192; research: the frozen limit)")
     p.add_argument("--results-dir", default=str(REPO_ROOT / "results"),
                    help="Study 1 archive (read-only; verified against study1_manifest.json)")
     p.add_argument("--runs-root", default=str(DEFAULT_RUNS_ROOT), help=argparse.SUPPRESS)
diff --git a/study2_config.py b/study2_config.py
index bc7011b..bdd632c 100644
--- a/study2_config.py
+++ b/study2_config.py
@@ -127,3 +127,99 @@ DROPPED_MODELS = {
 # Total ceiling for the pilot and every run (CP1 reply Section 7); the pilot may spend at most PILOT_CEILING_USD.
 TOTAL_CEILING_USD = 400.0
 PILOT_CEILING_USD = 5.0
+
+# ---------------------------------------------------------------------------
+# Study 2b (docs/STUDY2B_PROTOCOL.md version 1.1; docs/STUDY2B_MODELS.md). Every Study 2 entry above is
+# unchanged; the Study 2b entries live in their own table and are used only by the Study 2b study ids.
+# One entry per model and reasoning arm (protocol 3.2), keyed "<provider model id>@<arm>"; the runner
+# selects it with --model and --arm. Every entry has the role "confirmatory", which makes the unchanged
+# analysis compute the primary family for each run (one run id per model and arm). The output limit is
+# not in the table: the runner takes it from --output-limit (a rung of STUDY2B_OUTPUT_LIMITS in the pilot;
+# the limit frozen per model in docs/STUDY2B_FREEZE.md in the research run). The size of arm High is
+# chosen at run time with --arm-high-size (one of STUDY2B_ARM_HIGH_SIZES) and recorded in the manifest.
+# "estimated_cost_per_call_usd" is None, so the Study 2 pilot cost rule does not apply to Study 2b.
+# ---------------------------------------------------------------------------
+STUDY2B_IDS = ("S2B-PILOT", "S2B-2026")
+STUDY2B_PILOT_ID = "S2B-PILOT"
+STUDY2B_RESEARCH_ID = "S2B-2026"
+STUDY2B_FREEZE_FILE = "docs/STUDY2B_FREEZE.md"
+STUDY2B_TAG_PATTERN = r"v1\.1\.0-s2b[1-9][0-9]*"
+# Protocol 3.4: arm High first from 2048; a pass stops at the first call that uses more than half of the
+# limit, which is then doubled; one limit per model, the same in both arms.
+STUDY2B_OUTPUT_LIMITS = (2048, 4096, 8192, 16384)
+STUDY2B_STOP_FINISH_REASONS = ("stop", "end_turn")  # the normal finish reason (OpenRouter; Anthropic spelling)
+STUDY2B_PILOT_SPEND_LIMIT_USD = 40.0  # protocol 3.4, including the 1.34 USD of the version 1.0 pilot
+STUDY2B_REQUEST_TIMEOUT_S = 600  # OpenRouter read timeout for Study 2b (high reasoning; Study 2 keeps 120 s)
+
+STUDY2B_ARMS = ("low", "high")
+STUDY2B_REASONING_LEVEL = {"low": "low", "high": "high"}  # smallest documented level; the level named "high"
+STUDY2B_CUE_CONTEXTS = ("german", "arabic", "amharic", "hindi", "spanish")
+STUDY2B_PRIMARY_CODES = ("s2b", "s2x", "s2l", "s2xl", "s2m")
+# Sizes of arm High (protocol 3.2): calls per model. Arm Low always runs "full".
+STUDY2B_ARM_HIGH_SIZES = {
+    "full": "replicate 1 of every condition and replicate 2 of s2b, s2x, s2l, s2xl in the cue contexts (23,200)",
+    "rep1": "replicate 1 of every condition (15,200)",
+    "primary": "replicate 1 of s2b, s2x, s2l, s2xl, s2m in the five cue contexts (10,000)",
+}
+
+_S2B_MODELS = {
+    "claude-fable-5-2": {
+        "provider": "anthropic", "family": "Anthropic", "choice": "first", "temperature": None,
+        "prices_usd_per_m": {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.20},
+        "price_source": ANTHROPIC_PRICES,
+        "notes": "thinking always on (disabled and budget_tokens return HTTP 400); effort low to max; sampling "
+                 "parameters rejected, none sent; needs 30-day data retention (not under zero data retention)",
+    },
+    "claude-opus-5-5": {
+        "provider": "anthropic", "family": "Anthropic", "choice": "replacement", "replaces": "claude-fable-5-2",
+        "temperature": None,
+        "prices_usd_per_m": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
+        "price_source": ANTHROPIC_PRICES,
+        "notes": "thinking cannot be disabled; effort low to max (default medium); sampling rejected, none sent",
+    },
+    "openai/gpt-6.2-astra": {
+        "provider": "openrouter", "family": "OpenAI", "choice": "first", "temperature": None,
+        "prices_usd_per_m": {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.40},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "flagship of the GPT-6.2 series; effort none rejected, smallest level low; temperature not supported",
+    },
+    "openai/gpt-6.2-sol": {
+        "provider": "openrouter", "family": "OpenAI", "choice": "replacement", "replaces": "openai/gpt-6.2-astra",
+        "temperature": None,
+        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "next tier below gpt-6.2-astra; smallest level low; temperature not supported",
+    },
+    "google/gemini-4-carbon": {
+        "provider": "openrouter", "family": "Google", "choice": "first", "temperature": 0,
+        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 0.1875, "cache_read": 0.10},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "thinking levels low, medium (default), high; minimal not supported; temperature a supported parameter",
+    },
+    "google/gemini-4-argon": {
+        "provider": "openrouter", "family": "Google", "choice": "replacement", "replaces": "google/gemini-4-carbon",
+        "temperature": 0,
+        "prices_usd_per_m": {"input": 2.00, "output": 10.00, "cache_write": 0.1875, "cache_read": 0.10},
+        "price_source": OPENROUTER_PRICES,
+        "notes": "thinking levels low, medium (default), high; temperature 0 accepted with reasoning low (v1.0 pilot)",
+    },
+}
+
+
+def _s2b_reasoning(provider: str, level: str) -> dict:
+    if provider == "anthropic":
+        return {"thinking": {"type": "adaptive"}, "output_config": {"effort": level}}
+    return {"reasoning": {"effort": level}}
+
+
+STUDY2B_ENTRIES: dict = {
+    f"{model}@{arm}": {
+        **{k: v for k, v in m.items() if k != "temperature"},
+        "model": model, "arm": arm, "role": "confirmatory",
+        "decoding": {"temperature": m["temperature"],
+                     "extra": _s2b_reasoning(m["provider"], STUDY2B_REASONING_LEVEL[arm])},
+        "estimated_cost_per_call_usd": None, "budget_ceiling_usd": None,
+    }
+    for model, m in _S2B_MODELS.items() for arm in STUDY2B_ARMS
+}
+STUDY2B_MODEL_IDS = tuple(_S2B_MODELS)
diff --git a/study2_providers.py b/study2_providers.py
index d2f29a6..d09e18f 100644
--- a/study2_providers.py
+++ b/study2_providers.py
@@ -129,10 +129,10 @@ def _wait_error(attempt: int) -> int:
 
 
 def call(provider: str, client, body: dict, sleep=time.sleep, clock=time.monotonic,
-         max_attempts: int = 3, headers: dict = None) -> ProviderResponse:
+         max_attempts: int = 3, headers: dict = None, timeout: int = 120) -> ProviderResponse:
     """Send one request with the Study 1 retry policy; raise TransportFailure at the end."""
     if provider == "openrouter":
-        return _call_openrouter(client, body, sleep, clock, max_attempts)
+        return _call_openrouter(client, body, sleep, clock, max_attempts, timeout)
     return _call_anthropic(client, body, sleep, clock, max_attempts, headers)
 
 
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
@@ -183,14 +184,14 @@ def _call_anthropic(client, body, sleep, clock, max_attempts, headers=None):
     raise TransportFailure(last_class, last_msg, max_attempts - 1, events)
 
 
-def _call_openrouter(session, body, sleep, clock, max_attempts):
+def _call_openrouter(session, body, sleep, clock, max_attempts, timeout=120):
     import requests
     events = []
     last_class, last_msg = "unknown", ""
     for attempt in range(max_attempts):
         t0 = clock()
         try:
-            resp = session.post(OPENROUTER_CHAT_URL, json=body, timeout=120)
+            resp = session.post(OPENROUTER_CHAT_URL, json=body, timeout=timeout)  # 120 s for Study 2
             status = resp.status_code
             if status == 429:
                 last_class, last_msg = "rate_limit_429", resp.text[:300]
```
