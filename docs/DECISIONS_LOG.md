# Decisions log

One line per implementation decision taken under Mission Section 4. Date, package, decision, reason.

- 2026-11-28, 1.0: initialised git locally because the folder had no repository; branch main holds the 1.0.0 tree as found plus the mission files; reason: Task 1.0 requires a commit and branch study2.
- 2026-11-28, 1.0: the "Pre-Study 2 state" commit used the explicit list of untracked, non-ignored files (git add --pathspec-from-file); reason: Section 4 item 21 forbids git add . and git add -A.
- 2026-11-28, 1.0: study1_manifest.json covers the twelve top-level prompts/*.txt files, not prompts/study2/; reason: Study 2 prompt files are covered by prompts/study2/PROMPT_MANIFEST.json and would otherwise break the Study 1 identity check.
- 2026-11-28, 1.0: the manifest is verified through study2_guard.verify_study1_manifest with an optional results_dir, so a checkout elsewhere can verify the same archive; reason: Section 4 item 22 (MAIN_CHECKOUT).
- 2026-11-28, W1: the Anthropic client is built with max_retries=0 so the three attempts of the Study 1 policy are the only retries and retry_count is exact; Study 1 also had the SDK's two internal retries, which were not recorded.
- 2026-11-28, W1: the parser reproduces the Study 1 expression exactly (lower case and strip, strip punctuation from both ends of the whole string, first word); "anger, mostly" stays "anger," and invalid as in Study 1; an empty result is "" instead of the Study 1 IndexError.
- 2026-11-28, W1: each run writes <run_id>/progress.json and PROGRESS.md is rebuilt from all of them with an atomic replace, so two concurrent model processes do not overwrite each other.
- 2026-11-28, W1: the budget check adds this run's cost to the costs recorded by every other live run under S2-PILOT and S2-2026, because the PI's ceiling covers the pilot, both replicates and the continuity run together.
- 2026-11-28, W1: live S2-PILOT and S2-2026 runs also refuse when tracked code, prompt, data or requirements files differ from the frozen commit; reason: the freeze tag would otherwise not describe the code that ran.
- 2026-11-28, W1: live mode reads prompts only from prompts/study2/; provisional prompts can be used in offline mode only.
- 2026-11-28, W1: the runner takes each context's conditions from prompts/study2/PROMPT_MANIFEST.json (built_conditions), so one command covers the USA content check; skipped codes are printed.
- 2026-11-28, W1: dry-run records carry predicted_emotion null and valid false (Study 1 wrote DRYRUN), plus token_estimate; the analysis refuses them in any case.
- 2026-11-28, W1: the model-string pause applies to S2-2026; in the pilot a mismatch is recorded as an event and reported at CP2.
- 2026-11-28, W1: the GUI default output folder is results/, which the guard now refuses; GUI users must choose another output folder (the dialog says so).
- 2026-11-28, W1: Anthropic token counts use a separate tool, study2_token_count.py, because offline mode must not construct a client.
- 2026-11-28, amendment: PI design amendment applied before the freeze and the registration, so it is not a deviation. docs/STUDY2_PROTOCOL.md replaced by version 1.1 (sha256 83d9b674...8360957, verified), docs/EMOMETRIA_STUDY2_MISSION.md by version 2, docs/EMOMETRIA_STUDY2_LAUNCH.md by version 2. Changes: condition s2m (mismatched content, fixed donor rotation, five cue contexts, replicate 1), primary family of four contrasts with Bonferroni over 4 (adds s2x - s2m), secondary s2m - s2b, blind-coding unit list prompts/study2/SENTENCES.json, external reproduction test in Phase 4. study1_manifest.json: only the protocol entry was updated (old and new hash recorded under "amendments"); the archive, prompt and data entries are unchanged.
- 2026-11-28, W2: the agent's review of the detector's candidates lives in prompts/study2/review.yaml and is overlaid by prompt_audit.py --propose; decisions.yaml keeps auto_tag next to tag and a source field (detector or review).
- 2026-11-28, W2: bridge sentences carry bridge_position open or close; the builder places the opening bridge before the content slot and the closing bridge after the cues slot, so s2xl ends like the original profile.
- 2026-11-28, W2: --check-built counts a detector candidate as a cue candidate at confidence 0.6 or more; label-tendency and reading-guidance notes (0.5) are reported in the audit but are not cue candidates, because they belong to none of the three cue classes.
- 2026-11-28, W2: the builder writes nothing when no context is approved, and never writes provisional prompts into prompts/study2/ or anything among the Study 1 prompt files.
- 2026-11-28, W2: SENTENCES.json carries only id, context, verbatim text and position (paragraph and unit number from 1); the unit kind is left out because it is not needed for coding.
- 2026-11-28, W2: built prompts, SENTENCES.json, decisions.yaml and CANDIDATES_REPORT.md quote the Study 1 sentences verbatim, including their em dashes; the no-dash rule is applied to all text the agent writes itself (split parts, reasons, documents).
- 2026-11-28, W2: the synthetic fixture uses two fictional contexts (Freedonia ZF, Ruritania ZR) with a two-context s2m rotation read from the synthetic decisions file; real builds always use study2_config.S2M_DONOR.
