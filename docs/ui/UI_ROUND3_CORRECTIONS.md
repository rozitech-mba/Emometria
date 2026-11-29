# UI corrections, round 3

Source: the review pack `docs/ui/review/ui_review_round2_20261129_1357.zip` and the round 2 report. The pack was opened in full: the 17 screenshots, the charts, the reports as PDF, the Word reports and the workbook through LibreOffice. Every item names the file in which it was seen. The attached `EMOMETRIA_HOUSE_STANDARD.md` is version 5; three rules are new: the n of a chart (Section 2, rule 2), the form of a permutation p-value and the rounding of every number (Section 3).

Round 2 is accepted. The screens, the chart grammar, the PDF reports and the Germany account are right. The items below are what the pack showed after it. This round is small; no screen is redesigned.

## Rules

As in round 2: work only in the emometria-ui worktree on branch ui-refresh; the main checkout is read only; temporary settings stores; no paid call; everything offscreen. Fix every item. If an item needs a file outside the package list, record it in UI_MERGE_NOTES.md and continue. No value changes; only its form, its label and its place.

## A. The headline p-value shows two different values

A1. Seen: Overview prints "p = 0.0050" (`09_results_overview.png`). The workbook cell `headline_contrasts`, Cluster-swap p, holds 0.00505 with the format 0.0000; opened in a spreadsheet it reads 0.0051. The exact value lies on the rounding boundary, and the screen and the spreadsheet round it in opposite directions.

A2. Fix at the root, in two parts.
- A permutation p-value is printed exactly as its fraction gives it, with five decimals: "p = 0.00505" on Overview, on the chart, in the reports and in the workbook (number format with five decimals). Report the number of permutations and the count behind it, read from tools/study1_reference.py, so that the fraction is on record.
- Every other number is rounded half up on its decimal value, as a spreadsheet does. The formatting module no longer formats the binary value. Add a test with the boundary cases 0.00505, 2.625 and 1,218 of 2,400.

A3. RELEASE: `analysis_study2/STUDY1_REPRODUCTION.md` prints this p as 0.0050. Record in UI_MERGE_NOTES.md that the release prints it as 0.00505 there as well.

A4. `NUMBERS.md` has no row for the headline p-value; that is why it reported 92 of 92 while the two places differ. The cross-check covers every p-value that is shown in more than one place. It reads the workbook as a spreadsheet shows it: through a LibreOffice rendering when LibreOffice is installed, otherwise through decimal half-up rounding of the cell value under its number format.

## B. The n on the charts is a fixed phrase, and often wrong

B1. Seen, with the true value from the workbook:

| chart or table | states | true n |
|---|---|---|
| `mod_slope`, all contexts together | 400 per point | 2,400 per point |
| `mod_marginal`, all contexts together | 400 per condition | 2,400 per condition |
| `mod_agreement` | 400 per cell | 9,600 compared per pair (sheet `model_agreement`) |
| `mod_difficulty` | 400 per cell | 2,400 per panel |
| `mod_summary` | 400 per cell | 9,600 overall, 2,400 per condition, 1,600 per context |
| `emo_severity_*` | 400 per context and condition | 2,400 per bar |
| `emo_confusion_*` | 400 per context and condition | 2,400 per matrix |
| metrics by condition (`acc_by_condition_*`) | 400 per context | 2,400 per bar |
| `acc_trend_*`, panel "All contexts" | 400 per point | 2,400 per point |
| `acc_summary_*` | 400 per bar | a table; 400 per context row, 2,400 in the row "All contexts" |

B2. Fix at the root: each chart and table computes its n from the data it draws, and the subtitle, the source line and the Index sheet take it from there. No n is typed as text. Add a test that compares the stated n of every chart with the number of scenarios in the data behind it. Check every chart, not only the ten above.

B3. Per-model analysis (`13_results_models.png`): the row "All contexts, All conditions" has an empty Scenarios cell; it is 9,600.

## C. Items of round 2 that the pack does not show

C1. D5: the sentence "Analysis of Emometria 1.0.0 (statistical_analysis.py), per model. The reference figures of Study 1 are those of tools/study1_reference.py, shown on Overview." is in the statistical reports and not on the Statistics screen (`12_results_statistics.png`: the first card follows the tabs directly). Put it at the top of the Statistics screen.

C2. Charts are exported at 150 dpi (all 66 files, 1,406 pixels wide). House standard Section 2, rule 7: PNG at 300 dpi. If the pack would pass 30 MB, the pack may hold 150 dpi copies and say so; the download from the application is 300 dpi.

C3. Run the full suite once at the final commit of this round and report one complete passing run: commit, number of tests, passed, failed, manifest check before and after.

## D. Word reports

D1. The Word reports use Calibri and the built-in table style "LightGrid-Accent1": blue grid, banded rows, bold first column (`statistical_report_*.docx`). The PDF of the same report is in the house design. Give the Word reports the same design: titles in Source Serif 4, text in Inter, the table header in ink with white text, hairline row rules, no banding, no bold first column, numbers right-aligned. The font names are set in the document; a reader without the fonts gets the fallback of Word.

D2. Open one Word report and the workbook through LibreOffice headless in a test when LibreOffice is installed, and check that the conversion succeeds and that the text of the first table matches the PDF. Skip the test with a clear message when LibreOffice is absent.

## E. Small faults

E1. `mod_slope`: the axis ticks read 45%, 48%, 50%, 53%, 55%, 58%, 60%, 63%. The ticks stand at 47.5, 52.5 and so on and are rounded. Put the ticks on whole values (45, 50, 55, 60, 65). Check every chart for ticks that are rounded labels of other values. The sentence "The axis does not start at zero." appears twice on this chart; keep it once.

E2. Normality check on the Statistics screen (`12`): the first cell is cut with ellipses over six lines ("Sha... Wilk, resid... of the per-item scores"). No cell text is cut. Reshape the card as two lines of text or give the first column its width.

E3. Study 2 (`06_study2.png`):
- card S2-M: "Content: from another country" is clipped at the bottom ("countrv").
- the column "calls" holds the planned calls; name it "planned calls".
- the footer reads "was registered before the research run (Registered 28 November 2026, DOI ...)". Use: "Study 2 was registered on 28 November 2026 before the research run (DOI 10.17605/OSF.IO/HETK3)."

E4. Rail: the badge next to Study 2 reads "Frozen" on `01`, `02`, `04`, `05` and "44%" on `06` to `16`. One rule for the badge on every screen; state the rule in your report. If the difference comes from the order in which the screenshot tool visits the screens, the badge depends on navigation, and that is the fault to fix.

E5. Run, after a pause (`16_run_paused_at_ceiling.png`): the newest, highlighted line is tagged RUNNING and stands above the PAUSED line. After a pause the newest line is the pause. The last progress line is written before it.

E6. A cell under a header that names the unit does not repeat it. Seen: "+0.58 points" under "Difference (points)" on Statistics, Models and in every report. In running text and on chart labels the word stays.

E7. A count is a whole number. Seen: "Page's L 60,344.00" in the statistical reports.

E8. Tables on Models (`13`): the first column takes most of the width and the number columns stand pressed to the right (Completeness grid, Token usage, Per-model analysis). In "Model with the highest accuracy per context and condition" the condition and the model touch ("C4 Rich prompt, cited GPT-4o" without a gap). Size the columns to their content with a clear gap; a table is as wide as its content needs.

E9. Workbook:
- differences are computed from the counts, so that the cell holds 1.75 and not 1.749999999999996 (`change_c1_to_c3`, `model_summary` and the other sheets of differences).
- Index: the row of `accuracy_by_model_and_condition` has no chart file; it is `ov_accuracy.png`. Check the 22 rows without a chart file and fill those that have one.
- Index: freeze the header row.

## F. Review pack

One zip under `docs/ui/review/`, as in round 2, with `CHANGES.md` for this list and the new `NUMBERS.md`. Add `N_CHECK.md`: one row per chart with the stated n and the n computed from the data.

## Report

In the fixed form, followed by one table: item, status, evidence. Under "NOT VERIFIED OR ASSUMED" list anything you could not check.
