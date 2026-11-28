# Emometria Study 2: מפת ההרצה והפרומפטים

גרסה 2, 28 בנובמבר 2026 (פרוטוקול 1.1). קובץ זה מלווה את `EMOMETRIA_STUDY2_MISSION.md` (המשימה המלאה לסוכן) ואת `STUDY2_PROTOCOL.md` (הפרוטוקול). כאן: מה אתה עושה לפני ההתחלה, איזה פרומפט נכנס לאיזה חלון, ותבניות התשובה שלך בשלוש נקודות העצירה.

הכלל: הסוכן עובד לבד מתחילת הבנייה ועד השחרור ועוצר שלוש פעמים בלבד (CP1 אחרי הבנייה, CP2 אחרי הפיילוט, CP3 לפני השחרור הציבורי). כל השאר מוכרע מראש בקובץ המשימה.

---

## 0. הכנה (אתה, פעם אחת, כ-10 דקות)

In the Emometria working folder (the git repository with `app.py`, `run_experiment.py`, `prompts/`, `data/`):

1. Create `docs/` if it does not exist. Copy `STUDY2_PROTOCOL.md`, `EMOMETRIA_STUDY2_MISSION.md` and `EMOMETRIA_STUDY2_LAUNCH.md` into `docs/`. Do not edit the protocol file (its sha256 is checked).
2. Make sure `results/` exists in the repository root with the three folders `anthropic--claude-opus-4.6`, `openai--gpt-4o`, `google--gemini-3-flash-preview` (24 files each; the content of `results.zip`). It may stay untracked by git.
3. Copy `audit_recovered.py` (the manuscript's analysis script) and any file it imports into `tools/` in the repository.
4. `.env` is not needed yet. API keys enter only after CP1 (step 6 below).
5. Open three VS Code windows: Window 1 on the repository folder; Windows 2 and 3 will open the worktree folders that Window 1 creates (`../emometria-s2prompts`, `../emometria-s2analysis`, next to the repository). Open a Claude Code panel in each.

---

## 1. מפת החלונות

| חלון | תיקייה | תפקיד | פרומפט | מתי |
|---|---|---|---|---|
| 1 | המאגר הראשי (branch `study2`) | Task 1.0, W1 (runner), אינטגרציה, ואז כל שאר השלבים עד השחרור | L1, אחר כך L4, אחר כך תשובות CP1 / CP2 / CP3 | עכשיו |
| 2 | `../emometria-s2prompts` | W2: audit, חלוקת משפטים, בניית פרומפטים, סט סינתטי | L2 | כשחלון 1 מדווח "worktrees ready" |
| 3 | `../emometria-s2analysis` | W3: שחזור Study 1, מודול הניתוח, רגישות, איורים | L3 | כשחלון 1 מדווח "worktrees ready" |
| 4 (Codex) | המאגר הראשי | קידוד עיוור ואז סקירה ב-CP1; סקירה ב-CP3 | R1a, R1b, R3 | כשדוח CP1 / CP3 מוכן |

חלופה בחלון אחד: במקום L1, L2, L3, L4 הדבק את L-ALL בחלון 1 בלבד. אותה משימה, ללא worktrees, סדר W1, W2, W3, אינטגרציה.

---

## 2. פרומפטים לחלון 1

### L1 (Window 1, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. You are the Window 1 agent (main checkout). Execute Mission Task 1.0 now (reconciliation, branch study2, worktrees, data identity gate). Report "worktrees ready" in the fixed form as soon as step 3 of Task 1.0 is done, then continue with package W1 (core runner) without waiting. When W1 is complete (tests green, committed on study2), update docs/MISSION_STATE.md and report in the fixed form. Do not start the integration until I say that Windows 2 and 3 are done. No live mode, no paid calls.
~~~~

### L4 (Window 1, same conversation, after Windows 2 and 3 report done)

~~~~
Windows 2 and 3 are done (branches study2-prompts and study2-analysis are committed). Run the Phase 1 integration of docs/EMOMETRIA_STUDY2_MISSION.md Section 5: merge, requirements, version 1.1.0-dev, pre-registration draft, Gate B material without spending, full test suite, README and REPRODUCIBILITY sections, commit, docs/CHECKPOINT_1_REPORT.md. Stop at CP1 with the fixed-form report. No live mode, no paid calls.
~~~~

### L-RESUME (Window 1, any new conversation, if the previous one was lost)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md and docs/STUDY2_PROTOCOL.md completely, then docs/MISSION_STATE.md. Continue the mission from "Next step". Report in the fixed form when the current phase ends or at the next checkpoint.
~~~~

---

## 3. פרומפטים לחלונות 2 ו-3

### L2 (Window 2, folder `../emometria-s2prompts`, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. You are the Window 2 agent, package W2 (prompts and partition) in worktree branch study2-prompts. Follow Mission Section 5, W2, and the ownership rules of Section 4 item 22: edit only the files W2 owns; never write into the main checkout. Create your own .venv from requirements.txt plus pytest and PyYAML. Run prompt_audit.py on the six uncited profiles, write CANDIDATES_REPORT.md and decisions.yaml (status: proposed), build once from a synthetic decisions file to prove the template, write the pilot set and docs/STUDY2_PROMPTS.md, run your tests, commit on study2-prompts with explicit file lists. Report in the fixed form. No live mode, no paid calls.
~~~~

### L3 (Window 3, folder `../emometria-s2analysis`, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. You are the Window 3 agent, package W3 (analysis) in worktree branch study2-analysis. Follow Mission Section 5, W3, and the ownership rules of Section 4 item 22: edit only the files W3 owns; read Study 1 data from MAIN_CHECKOUT/results/ (path in docs/MISSION_STATE.md) read-only; never write into the main checkout. Create your own .venv from requirements.txt plus pytest. Locate audit_recovered.py, run it unchanged and write analysis_study2/STUDY1_REPRODUCTION.md; implement study2_analysis.py, study2_report.py, study2_sensitivity.py, the synthetic validation, the figure script, docs/STUDY2_ANALYSIS.md and the tests; commit on study2-analysis with explicit file lists. Report in the fixed form. No live mode, no paid calls.
~~~~

---

## 4. חלופה בחלון אחד

### L-ALL (Window 1, new conversation)

~~~~
Read docs/EMOMETRIA_STUDY2_MISSION.md completely, then docs/STUDY2_PROTOCOL.md completely. Run the whole mission in this single window and checkout: Task 1.0 (without creating worktrees), then packages W1, W2 and W3 in that order on branch study2, then the integration. Stop at CP1 with docs/CHECKPOINT_1_REPORT.md and the fixed-form report. No live mode, no paid calls.
~~~~

---

## 5. סקירה עצמאית ב-Codex (חלון 4, קריאה בלבד)

### R1a (at CP1, Codex, new conversation): blind coding. Run this BEFORE R1b.

~~~~
You are an independent coder. Do not open or search these files at any point: prompts/study2/CANDIDATES_REPORT.md, prompts/study2/decisions.yaml, docs/CHECKPOINT_1_REPORT.md, prompt_audit.py and any other file under prompts/study2/ except SENTENCES.json. Read only: prompts/study2/SENTENCES.json (the unit list) and docs/STUDY2_PROTOCOL.md Section 3.2 (the definitions). Assign exactly one tag to every unit: wrapper/role, wrapper/country_identification, wrapper/task_instruction, wrapper/format, wrapper/bridge (a sentence that only introduces or refers back to the cultural knowledge), content, cues/numeric, cues/directive, cues/benchmark_reference, or mixed (cultural exposition and a label cue in one unit; then name the cue class and quote the cue part). A label cue is anything that conveys which answers are expected or steers the choice of label: proportions or counts of labels or sentiment, instructions favouring or disfavouring a label, references to the dataset, benchmark, annotators or respondents. Write one new file, docs/review/blind_coding_codex.json: a list of {id, tag, cue_part (or null), note (at most 12 words)}. Create no other file and edit nothing. Finish with the count of units per tag and nothing else.
~~~~

### R1b (at CP1, Codex, a NEW conversation after R1a is finished): review

~~~~
You are an independent reviewer. Do not edit any file. Read docs/STUDY2_PROTOCOL.md, docs/EMOMETRIA_STUDY2_MISSION.md, prompts/study2/CANDIDATES_REPORT.md, prompts/study2/decisions.yaml, build_study2_prompts.py, study2_analysis.py, tests/test_study2_analysis.py and docs/CHECKPOINT_1_REPORT.md. Report only discrepancies, each with file, line or sentence id, what the protocol or mission requires, and what the artefact does. Check in particular: (1) the bridge rule and the opening-sentence split, (2) that the s2m builder uses the fixed donor rotation of protocol Section 3.3, verbatim donor content, the target context's wrapper, and only the five cue contexts, (3) that study2_analysis.py clusters by exact question string, keeps all four factorial conditions together per cluster for the interaction, treats invalid as incorrect, handles missing items as the mission states, applies Bonferroni over four for the primary family only (s2x - s2b, s2l - s2b, s2xl - s2x, s2x - s2m), and refuses dry-run, synthetic and S2-PILOT files, (4) that the cost table arithmetic matches 15,200 + 8,000 calls per model and 15,200 for the continuity run. No praise, no summary of what is fine.
~~~~

### R3 (at CP3, before you approve the push)

~~~~
You are an independent reviewer. Do not edit any file. On branch main at tag v1.1.0: search the tree and the git history for API keys or key-like strings, confirm .env and raw study2_runs data are not tracked, read README.md, REPRODUCIBILITY.md, DATA_NOTICE.md, CITATION.cff and CHANGELOG.md for claims that the repository cannot support (reproducibility, licensing, versions, DOIs), and run the documented offline reproduction commands for one Study 1 table and one Study 2 table without network access. Report only problems, each with file and line.
~~~~

---

## 6. תבניות התשובה שלך בנקודות העצירה (חלון 1)

לפני שאתה עונה ב-CP1 וב-CP3, שלח לי את `docs/CHECKPOINT_n_REPORT.md`. ב-CP1 גם: `prompts/study2/SENTENCES.json`, `prompts/study2/decisions.yaml`, `docs/review/blind_coding_codex.json` ופלט R1b. אני משווה את ההצעה של הסוכן, הקידוד העיוור של Codex והקידוד העיוור שלי (שנעשה לפני שראיתי את ההצעה), מחשב הסכמה, ומחזיר לך את קובצי `docs/review/` יחד עם התשובה. אני מחזיר לך את התשובה המלאה, כולל ההמלצה לכל משפט.

### CP1 reply

~~~~
Checkpoint 1 decisions.
Partition: approved as proposed, except the following sentence ids (format "id: new tag" or "id: split | <tag>: <sentence 1> | <tag>: <sentence 2>" or "id: remove"):
<LIST OR "none">
Bridge rule: <as proposed | include in all conditions | omit in all conditions>
Opening-sentence split: <as proposed | keep the full sentence in s2a>
Review files: docs/review/ contains the blind codings and PARTITION_AGREEMENT.md (placed by me).
Models: <MODEL_1_ID via anthropic>, <MODEL_2_ID via openrouter>   (or: as recommended)
Continuity run: <yes | no>
Budget ceiling: <AMOUNT> USD for the pilot, replicate 1, replicate 2 and the continuity run together
Keys: placed in .env (ANTHROPIC_API_KEY, OPENROUTER_API_KEY). Never print them.
Apply the decisions, freeze v1.1.0-rc1, run the pilot, and stop at CP2.
~~~~

### CP2 reply

~~~~
Checkpoint 2. Pilot accepted. OSF registration: URL <URL>, DOI <DOI>, timestamp <TIMESTAMP UTC>.
Record it, start the research run S2-2026 as in the mission, run the analysis when the run is complete, and stop at CP3.
~~~~

### CP3 reply

~~~~
Checkpoint 3. External reproduction test findings: <PASTE THE TESTER'S NOTES, or "none">. Fix them first. The Zenodo switch for rozitech-mba/emometria is on. Push approved. Create the GitHub Release v1.1.0 and tell me when to read the Zenodo DOI.
~~~~

אחרי ה-DOI: `Zenodo DOI: <DOI>. Add the badge and the citation line, commit and push. Then the final report.`

---

## 7. צעדים ידניים שלך (הסוכן לא יכול לבצע)

- **אחרי CP1, לפני הפיילוט**: create `.env` in the repository root with `ANTHROPIC_API_KEY=...` and `OPENROUTER_API_KEY=...` (the file is gitignored). Paste keys only into that file, never into a chat.
- **אחרי הפיילוט (CP2)**: on osf.io create a project (for example "Emometria Study 2: component separation"), upload the five files listed in `docs/osf_packet/`, create a registration, paste the field texts from `docs/osf_packet/`, submit, and copy the registration URL, the DOI and the timestamp into the CP2 reply.
- **לפני CP3**: give `docs/EXTERNAL_REPRO_TEST.md` to one person who has never seen the project and collect their notes (they go into the CP3 reply). Then, on zenodo.org, sign in with GitHub and turn the switch on for `rozitech-mba/emometria` in the GitHub repositories list. It must be on before the Release is created, otherwise no DOI is minted.
- **בזמן הריצה (2b)**: nothing. You can read `study2_runs/S2-2026/PROGRESS.md` at any time. If the run pauses (budget, failures, model string), the agent reports in the fixed form and waits for one word: `resume` or `stop`.

---

## 8. מה נחשב סיום

ראה Mission Section 12 (Definition of done). הדוח האחרון של הסוכן מסמן כל שורה. אחריו נעבור למאמר (Manuscript v3.0), שאינו חלק מהמשימה הזאת.
