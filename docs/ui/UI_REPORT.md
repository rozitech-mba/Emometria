# Interface redesign: final report

```
COMPLETED: All ten steps of Section 12, on branch ui-refresh from v1.1.0-rc5, one commit per step (plus a test
fix, the PI's per-key Test request, and the thin entry point). Specification version 3 applied, including
Section 4.3 (step states, workflow bar and sentence, run card on every screen, time left, a visible step for
every long task, run percentage in the window title) and Section 5A (docs/ui/OUTPUT_INVENTORY.md written from
the code; six Results tabs; a renderer under ui/charts/ for every plot_* and fig_* function; the three reports
as formatted sections with PDF, Word, text and JSON downloads). Seven screens, tokens, bundled OFL fonts, line
icons, six flags, export_bundle.py (command line too), tools/ui_screenshots.py, the two fixes of Section 10.
Tests: 222 passed, 0 failed (63 new in tests/test_ui_data.py 19, test_ui_pages.py 23, test_ui_export.py 11,
test_ui_shell.py 10; the 159 existing tests unchanged and passing with the Study 1 archive present).
python study2_guard.py verify: passed. Offline rebuild of the Study 1 tables (REPRODUCIBILITY.md): the nine
table files byte-identical, run_metadata.csv differs only in sub-second times, as documented. Every headline
value equals analysis_study2/STUDY1_REPRODUCTION.json. No paid call and no live call was made.

SCREENSHOTS: docs/ui/screenshots/01_setup.png, 02_prompts.png, 03_run.png, 04_results.png, 05_study2.png,
06_export.png, 07_about.png, 08_results_accuracy.png, 09_results_emotions.png, 10_results_statistics.png,
11_results_models.png, 12_results_reports.png, 13_chart_export.png (2720 x 1800, scale 2, Study 1 archive
loaded, a simulated run in progress so the rail shows step states and the run card). Full-length images of
every screen for review: docs/ui/screenshots/full/ (not committed).

DIFFERENCES FROM THE MOCK-UPS:
1. Setup: one "Test" button beside each API key instead of "Test both keys, free" (PI request, relayed by the
   Study 2 agent; each key is saved as typed and tested alone with its free call).
2. Setup: the practice card says "A practice run that sends nothing (dry run)" instead of "on invented
   scenarios": a dry run goes through the real scenarios without sending them, so the mock-up wording would
   be wrong. The Model card adds the price line, "Choose another OpenRouter model" and the Advanced section
   (Section 6.1).
3. Prompts: every sentence is shown (the mock-up abbreviates with "34 more"), because the shown text must
   equal the built file; added "Show the exact text", "Edit this prompt" (prompt sets only) and the prompt-set
   selector. Measured input tokens exist for Germany only (the pilot ran the German context); other contexts
   say so.
4. Run: one main action (Run, Pause run, Resume) next to Stop, as in the mock-up; Section 6.3 lists three
   buttons. Cells also show "Incomplete" and "Failed" (Section 6.3). The classification instruction is read
   only, because 1.0.0 never sent an edited instruction. Retry messages are in the present tense ("Waiting 8
   seconds, then continuing") because they appear while the wait happens.
5. Results: six tabs replace the five "Go deeper" buttons (Section 5A); a model selector on the tabs that run
   one 1.0.0 module per model folder; chart buttons read "Chart" and "Table" with the formats in the menu and
   tooltip (the full labels squeezed the titles at 1360 px). The Germany card shows the computed counts (+260,
   +38, -21, net +233; the mock-up's +250, +37, -17 are samples); "correct answers lost on other emotions" is
   defined as correct in C2 on a non-neutral gold label and not correct in C3 (DECISIONS_LOG).
6. Results: charts are matplotlib in the shared style; the interval plot and bars follow the mock-up but are
   not pixel copies of its CSS.
7. Study 2: "See the answer" buttons appear only once analysis_study2/S2-2026/ exists.
8. Export: the file name preview carries the date and time (Section 6.6 naming); scope entries name what was
   found or "not found"; the progress dialog and the final "Show in folder" message are added (Section 6.6).
9. About: the citation uses the title of CITATION.cff ("Emometria: Measuring Cultural Context Effects on LLM
   Emotion Inference") and the version of __about__.py (1.1.0-rc5) with the placeholder [DOI AFTER RELEASE];
   the benchmark sentence names DATA_NOTICE.md as its source.
10. Visual: one card shadow instead of two; the window ground #F3F5F8 everywhere (the mock-ups also use
    #F3F6FA); 14.5 px text drawn at 15 px; the Mexican coat of arms is simplified.

NOT VERIFIED OR ASSUMED:
1. No live call was made: the key tests, the OpenRouter model list, real provider replies, real HTTP 429 and
   error retries (the plain-language messages were tested with the runner's own printed lines), and the
   pause at the ceiling with real usage (tested with a simulated provider) are unverified against providers.
2. Section 10 item 2: the request body is unchanged field by field and the pinned SDK accepts it (mock
   transport). For the Study 1 default model claude-opus-4-6 through Anthropic no API version is recorded in
   study2_config.py, so the SDK's default version is sent; per study2_providers.py that version rejects a
   temperature field, so a live Study 1 call with that model would likely be refused by the API. Fixing it
   needs a change to study2_config.py, outside this package (UI_MERGE_NOTES item 6.2).
3. Bundle determinism: raw answers, tables and prompts are byte-identical across builds, and SVG charts are
   equal to the sixth decimal of their numbers (on a Linux machine two of 46 SVG charts came in two forms one
   coordinate apart by 0.000001; decision 14); PNG and PDF charts carry the same drawing but are not byte-stable
   when several bundles are built in one process (matplotlib); README.pdf and report.pdf carry Qt's creation
   date; all are listed in checksums.txt.
4. The offline rebuild of dissertation_ch4_export/ figures (PNG) differs from the committed figures; only the
   tables are claimed byte-identical (as REPRODUCIBILITY.md says); no legacy module was changed.
5. The Study 2 Results view was tested on the format of analysis_study2/_synthetic_validation/tables only;
   analysis_study2/S2-2026/ does not exist yet.
6. Rendering was checked offscreen on macOS at scale 2; a real display, Windows and Linux were not checked.
   Tab reach was tested (every control takes focus); the visual Tab order was not reviewed.
7. Fonts were downloaded from their official releases and packages from PyPI (network use for setup only, no
   API call); if the font files are removed, the fallbacks (Georgia, system sans, system mono) apply.
8. Keys are stored as in 1.0.0 (QSettings, not encrypted); they are never shown, logged or exported.
9. The 1.0.0 window wrote result files only at the end of a cell; the new engine also checkpoints every 25
   answers and at every pause, and a failed call pauses the run (DECISIONS_LOG 21). Behaviour with more than
   one parallel request was tested with the simulated provider only.

BLOCKS: none

NEXT: PI reviews the screenshots; merge into the release happens in Phase 4 from the main checkout
```

See also docs/ui/UI_MERGE_NOTES.md, docs/ui/DECISIONS_LOG.md, docs/ui/FEATURE_MAP.md and docs/ui/OUTPUT_INVENTORY.md.
