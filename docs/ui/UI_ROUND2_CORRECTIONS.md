# UI corrections, round 2

Source: the review pack `docs/ui/review/ui_review_round1_20261129_1228.zip` (17 screenshots, 66 charts, 12 reports, `tables/results.xlsx`) and `docs/ui/UI_ROUND1_REPORT.md`. Every item below names the file in which it was seen. The attached `EMOMETRIA_HOUSE_STANDARD.md` is now version 4; it governs wherever the interface and the standard disagree. Read its Sections 1 to 4 again before you start: the rules on series colours, on shares and p-values, on the word "context" and on the order of models are new.

Round 1 is accepted as reported. The items below are what the pack showed after it.

## Rules

Work only in the emometria-ui worktree on branch ui-refresh. Do not touch the main checkout, the branches main, study2 and study2b, or any running process. The main checkout is read only, as before. Tests use temporary settings stores only. No paid call. Every UI test and the screenshot tool run offscreen. Fix every item. Items marked RELEASE are recorded in UI_MERGE_NOTES.md and not built. If an item needs a file outside the package list, record it in UI_MERGE_NOTES.md and continue; do not stop to ask. Where an item gives a wording, use it as written. Where two items seem to conflict, the house standard decides.

No number changes in this round. Every figure shown today stays the same value; only its form, its label and its place change. If a correction would change a value, stop on that item only, report it, and continue with the rest.

## A. One formatting module for every number

A1. One module formats every number for the screens, the charts, the reports and the workbook: shares, differences, p-values, counts, money, test statistics. No screen, chart or report formats a number by itself. A test fails when a table or chart cell holds a number that did not pass through it.

A2. Shares are shown as percent with one decimal, rounded half up from the exact counts. Seen today: the same quantity, 1,218 of 2,400 (Claude Opus 4.6, C4, all contexts), is 50.8 on Overview (`09_results_overview.png`, bar label) and 50.7% on Accuracy (`10_results_accuracy.png`, summary table and trend labels). After the fix it is 50.8% everywhere. Add a test with this case.

A3. No raw proportion is shown anywhere. Seen: 0.4696, 0.505, 0.53 on Statistics, Models and Reports (`12`, `13`, `14`), and 0.47 on the bars of "Accuracy, macro-F1, sentiment accuracy and validity" (`10`).

A4. Differences are percentage points with two decimals, a sign, and the word "points". Seen: "+4.2%" and "+0.0%" in the summary table (`10`), "+3.5%" under "Enrichment (C3 minus C1)" (`13`, `mod_summary.png`), 0.0296 on Statistics (`12`), "+22" on the enrichment chart (`13`), one decimal in both heatmaps (`acc_marginal_*.png`, `mod_marginal.png`), "pp" as the unit on several charts (`stat_forest_*`, `mod_marginal`).

A5. A p-value is never 0 and never in scientific notation. Below 0.0001 it reads "p < 0.0001". Seen: p 0 and Bonferroni p 0 for Germany, "1.44e-04", "2.76e-04", "shapiro_p 0" (`12`, `14`, both report files, the workbook sheets `omnibus_test_*`, `trend_test_*`, `normality_*`, `forest_plot_*`). In the workbook the cell keeps the exact p as computed, not a rounded 0, and shows it through a number format.

A6. The p of the first headline contrast is printed with four decimals, as the same string that `analysis_study2/STUDY1_REPRODUCTION.md` prints for it. Seen: "p = 0.005" on Overview. Report the string.

A7. Test statistics and effect sizes: two decimals, with the name of the test. No raw key is shown as a label. Seen: "shapiro_stat", "shapiro_p", "normal" (`12`, `14`, reports). Use "Shapiro-Wilk W", "p", "Normally distributed".

A8. "-0" is never shown (seen on `stat_contrast_detail_claude_opus_4_6.png`, USA, To cited). Zero has no sign.

A9. The word "significant" always comes with the test and the level, once per chart or table, for example in the subtitle: "Page's trend test, one-sided, 0.05 level". Seen without a level: both trend and omnibus charts, the Summary tables (`12`, reports).

## B. Names and order, the same everywhere

B1. Contexts appear in the order USA, Germany, UAE, Ethiopia, India, Mexico on every screen, chart, report and sheet. Seen in the order Ethiopia, UAE, USA, Germany, India, Mexico: Completeness (`10`), Sentiment accuracy and Validity (`11`), the error severity table and "Cultures loaded" in the analysis report (`14`), and the matching sheets.

B2. Models appear in the order `anthropic/claude-opus-4.6`, `openai/gpt-4o`, `google/gemini-3-flash-preview`. Seen in two orders: Overview has Claude Opus 4.6, GPT-4o, Gemini 3 Flash; Models has Claude Opus 4.6, Gemini 3 Flash, GPT-4o (`13`, `mod_*.png`, sheets `model_summary`, `enrichment_gain`).

B3. The source line of every chart and table that uses a short model name gives the identifier as sent. "Gemini 3 Flash" stands for `google/gemini-3-flash-preview`; the word "preview" is part of the identifier.

B4. The four conditions carry one name each, everywhere: C1 No context; C2 Country label; C3 Rich prompt; C4 Rich prompt, cited. Seen besides them: "Rich prompt (uncited)", "Rich prompt (cited)", "Rich + cited", "To country", "To rich", "To cited", "No context -> Country label", "C1->C2". A contrast is written "C2 minus C1" with the names in the legend or subtitle.

B5. The word is "context", not "culture", in every title, column, legend and sentence of the new views and reports. The file names of the 1.0 figure files stay as they are.

B6. "Best culture" and "Worst culture" (`13`, `mod_summary.png`, sheet `model_summary`) become "Context with the highest accuracy" and "Context with the lowest accuracy". "Best accuracy" becomes "Highest accuracy (condition)". "Best gain" becomes "Largest step"; where no step is above zero the cell reads "none". "Best model per culture and condition" becomes "Model with the highest accuracy per context and condition".

B7. "Enrichment gain" is a gain in name only: half of its bars are negative. It becomes "Change from C1 to C3".

B8. Overview wording (`09`): "The same kind of prompt made it worse." becomes "Accuracy was lower with the same kind of prompt." "The largest gain in the study." becomes "A large gain in one context." The chart title "Same change, opposite directions" covers three rows of which the first is a different contrast; it becomes "Three headline contrasts".

## C. One chart grammar (house standard Sections 1 and 2)

C1. Colour carries three meanings only. The four ordered blues are the conditions C1 to C4. The three model colours are the models, in the fixed order, each with its own marker shape, the lightest with an outline. Orange is a loss, a negative effect or a running state. The six contexts are never told apart by colour.

C2. Charts to redraw under C1, with the same data:
- `acc_trend_*`: seven lines in seven colours, with labels that collide with the axis ("40%All 47.0%") and with each other. New form: one small panel per context and one for all contexts, a single line each, every point labelled, one shared scale.
- `emo_per_emotion_*`: six contexts in six colours. New form: one panel per emotion, the six contexts on the axis, the four conditions as the ordered blues. The subtitle or the table gives n per emotion and context, because some cells are small.
- `mod_enrichment`: six contexts in six colours. New form: one panel per model, the six contexts on the axis, bars coloured by sign and labelled.
- `mod_by_condition`, `mod_slope`, `mod_slope_cultures`: the models take the three model colours; orange is no longer a model.
- `acc_by_condition_*`: four metrics in blue and two oranges. New form: one panel per metric, the four conditions as the ordered blues, all four on a scale from 0 to 100 with one decimal.
- `ov_accuracy`: check against C1; models are groups on the axis there, which is right.

C3. Every chart states its n and its unit and carries the full source line: study, Emometria version, the table (sheet name) it was drawn from, and the model identifiers. Today the source line reads only "Emometria 1.1.0-rc5, Study 1 archive", and most charts give no n.

C4. Panels of one figure share one scale. Seen with three different scales side by side: `stat_forest_*` (8, 20 and 1.5 points) and `stat_contrast_detail_*` (200, 200 and 20 items). Where one shared scale would hide the smallest panel, keep the scales and print under each panel title "scale differs".

C5. `stat_forest_*`: the subtitle promises stars for Bonferroni p, and no star is drawn. Draw them or remove the sentence. Each row carries its estimate and interval as text, as `ov_contrasts.png` does.

C6. Label collisions: `stat_trend_*` (the label of Ethiopia over its bar, "p = .05 (one-sided)" over the label of Mexico), `stat_omnibus_*` ("critical value, df = 3" over the label of Mexico, labels over the dashed line). The colour bar label of `acc_marginal_*` is cut ("Change in accurac"). No label touches another label, a bar, a line or the frame; add a test on overlapping text boxes for every chart.

C7. `mod_slope` starts its axis at about 47 percent. Keep the form and print on the chart: "The axis does not start at zero."

C8. Confusion matrices: shares with one decimal next to the counts.

C9. The summary tables drawn as pictures (`acc_summary_*`, `mod_summary`) use Inter in the exported file and DejaVu Sans on the screen (`10`, `13`). The screen uses the same fonts as the export. Both pictures leave a large empty area inside the card; size the picture to the table.

C10. RELEASE: intervals on bars of plain accuracy. The reference implementation gives intervals for contrasts only, and it is frozen with the studies. Record that the release decides whether to extend it; until then accuracy bars state n and carry no interval.

## D. Tables on screen

D1. No table is cut by its card and none scrolls inside its card. Seen with cut columns or half rows: "The numbers" on Overview (C4 cut, "3,84"), "The tests", "Accuracies" (`12`), "Rankings", "Completeness grid", "Cost and token usage", "Per-model analysis" (`13`), and the report cards on Reports (`14`). A table too wide for its card is reshaped: fewer columns, units in the header, or contexts as rows. Long tables show their first rows with "Show all rows".

D2. The small empty square at the lower right of several tables (the scroll bar corner) is removed.

D3. Completeness (`10`): the header "C4 Rich prompt, cited" stands far to the right of its values. Align headers and values.

D4. Completeness for GPT-4o lists every invalid prediction twice, once by file name and once by context (sheet `completeness_gpt_4o`, 34 warning rows for 17 cells). One line per cell, in one wording: "USA, C1: 3 of 400 replies outside the six labels".

D5. Statistics and Reports show the analysis of version 1.0.0, which differs in method from the reference figures on Overview. State it once at the top of Statistics and of each statistical report: "Analysis of Emometria 1.0.0 (statistical_analysis.py), per model. The reference figures of Study 1 are those of tools/study1_reference.py, shown on Overview."

## E. Reports, PDF and Word

E1. The table "Planned contrasts" breaks words and numbers across lines in the PDF ("Scop e", "0.469 6", "Mexic o"; `statistical_report_*.pdf`, page 2), and the completeness grid of the comparison report does the same on screen ("Clau de Opu s 4.6"). No table breaks a word or a number. Reshape: one block per contrast with the contexts as rows, or a landscape page. The same in Word.

E2. Every report page carries a footer: Emometria version, study, date, "page x of y". The first page carries the author line of house standard Section 7 and the citation. The PDF metadata has the author (today it is empty).

E3. Sections A and B apply to every report in full.

## F. Workbook

F1. A first sheet "Index": one row per sheet with its full title, the chart file drawn from it, n, the unit, and the model identifier. The sheet "About" also gives the author line, the ORCID iD, the citation, the licence note for CuLEmo texts and the three model identifiers.

F2. Sheet names are designed to fit 31 characters; none is cut. Seen cut: `accuracy_by_culture_gemini_3_fl`, `accuracy_per_emotion_claude_opu`, `sentiment_accuracy_claude_opus_`, `planned_contrasts_gemini_3_flas` and others.

F3. One unit convention: percent and percentage points, with the unit in the header. Today `accuracy_by_model_and_condition` is in percent, `headline_contrasts` in points and the other sheets in proportions.

F4. Cells hold the exact value and show it through a number format. Seen as text or as float noise: 0.01749999999999996 (`enrichment_gain`), "Mexico (55%)" (`model_summary`), "400 (complete)".

## G. A figure that does not add up

G1. "Germany: a shift to neutral" (`09`, `ov_germany.png`, sheet `germany_neutral`): +260 new neutral answers that were correct, +38 that were wrong, -21 correct answers lost on other emotions, net +233. A reader computes 260 minus 21 and gets 239. Show the full account so that it adds up on the screen, in the chart and in the sheet: the missing line with its count (the three counts shown leave a difference of 6), named for what it is. State in your report how each of the four counts is defined.

## H. Screens

H1. Setup, folder fields (`02_setup_advanced_open.png`): a long path is cut in the middle of a letter at the left edge (".7c97gepj/main/runs", ":ation/Emometria_releases/..."). Shorten in the middle with an ellipsis and show the full path as a tooltip.
H2. Setup, "Parallel requests": the number has no left padding. Check every input of the app for the same fault, not only this one.
H3. Run, locked practice mode (`15_run_practice_in_progress.png`): the tick of the locked "Dry run" box is white on light grey and cannot be seen. A locked, ticked box shows its tick.
H4. Run, legend: "Done, Running, Queued" does not name the states "Incomplete" and "Failed" that the cells show (`16`, `17`). After a pause the earlier line keeps the running colour and counts 75 while the tile says 76. Only the newest line is highlighted, and the list and the tiles agree after a pause.
H5. Prompts (`03`, `04`): about 1,750 points of empty page below the last sentence. State whether the live window scrolls into it, and remove it.
H6. Study 2 (`06_study2.png`): the model identifiers break across two lines ("google/gemini-4-" / "neon"); an identifier never breaks. The four rows Wrapper, Country, Content, Cues stand at different heights in the cards S2-M and S2-H; align the rows across the seven cards.
H7. About (`08_about.png`):
- "https://" is drawn as a ligature with a gap after "https:". Switch ligatures off in JetBrains Mono everywhere, so that every identifier and link is shown as typed.
- The two DOI lines start at different positions; align them as two columns.
- The AI assistance paragraph begins with "The advisor and the development agent" without saying what they are. Put before it the registration's own description of the three roles (advisor, development agent, Codex), quoted from the registration with file and line, so that the paragraph can be read alone. Keep the present sentences after it.
- The left card runs far below its text. Cards take the height of their content.
H8. Overview: the left card runs far below its chart. The same rule as H7.

## I. Screenshot tool and review pack

I1. The screenshots show temporary folder names: "Save new runs to .7c97gepj/main/runs" (`01`), "Counted from the result files in /var/folders/94/.../emometria_review_7c97gepj/main/runs/claude-sonnet-4-6" (`05`, `15`, `16`, `17`). The tool arranges its folders so that every path on a screenshot reads as in a normal installation (`runs/claude-sonnet-4-6`, `prompts`, `results`).
I2. Review pack, one zip under `docs/ui/review/`, untracked, under 30 MB, no keys, no raw answers: the 17 screenshots again; every chart as PNG; the twelve reports; the workbook; and a file `CHANGES.md` with one line per item of this list: item, what changed, test name, file to look at.
I3. A table of every number that is shown in more than one place (screen, chart, report, sheet), with its value in each place, produced by script. All places agree.

## Report

In the fixed form, followed by one table: item, status, evidence (test name or file). Under "NOT VERIFIED OR ASSUMED" list anything you could not check.
