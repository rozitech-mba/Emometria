# Decisions log

One line per implementation decision taken under Mission Section 4. Date, package, decision, reason.

- 2026-11-28, 1.0: initialised git locally because the folder had no repository; branch main holds the 1.0.0 tree as found plus the mission files; reason: Task 1.0 requires a commit and branch study2.
- 2026-11-28, 1.0: the "Pre-Study 2 state" commit used the explicit list of untracked, non-ignored files (git add --pathspec-from-file); reason: Section 4 item 21 forbids git add . and git add -A.
- 2026-11-28, 1.0: study1_manifest.json covers the twelve top-level prompts/*.txt files, not prompts/study2/; reason: Study 2 prompt files are covered by prompts/study2/PROMPT_MANIFEST.json and would otherwise break the Study 1 identity check.
- 2026-11-28, 1.0: the manifest is verified through study2_guard.verify_study1_manifest with an optional results_dir, so a checkout elsewhere can verify the same archive; reason: Section 4 item 22 (MAIN_CHECKOUT).
