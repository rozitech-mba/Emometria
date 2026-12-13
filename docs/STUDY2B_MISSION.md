# Study 2b: work package

Version 1, 28 November 2026. Owner: Rozi Qzamil (PI). Read this file and `docs/STUDY2B_PROTOCOL.md` completely before the first action. Where a choice is not fixed here, decide, apply, and record one line in `docs/STUDY2B_DECISIONS_LOG.md`.

## 1. What this is

Study 2 (registered, DOI 10.17605/OSF.IO/HETK3) is running now from the main checkout, branch `study2`, tag `v1.1.0-rc5`, under another agent. Study 2b repeats the same design on the flagship reasoning model of three provider families, as its own registered study. You prepare it, pilot it, hand the PI a registration text, and after the PI registers it you run and analyse it.

## 2. Boundaries (absolute)

1. Never edit, stage, commit, check out, reset or clean anything in the main checkout. Never touch branches `main`, `study2` or `ui-refresh`, the worktree `../emometria-ui`, or any running process. Never signal, pause or restart the Study 2 run. You may read files of the main checkout.
2. Work only in the worktree of Section 3. Never merge, rebase, push or rewrite history. Tags you create: `v1.1.0-s2b1` (and `v1.1.0-s2b2` and so on if a defect fix is needed).
3. Never compute, open or summarise any outcome of Study 2 (accuracy, contrasts, tables, the content of its record files). You may read its `PROGRESS.md` only to learn whether its data collection is complete (Section 7).
4. Never change a prompt file, `tools/study1_reference.py`, the analysis logic, the data, or the Study 1 archive. The archive guard stays in force.
5. Keys: copy the `.env` file of the main checkout into the worktree with a file copy, without opening it; never print a key. Paid calls only in the stages this file names, within the limits it names.
6. A need to break any of these, a secret found anywhere, or a provider returning a model string different from the one requested: stop and report.

## 3. Setup

From the main repository folder, without changing its working tree:

```
git worktree add ../emometria-s2b -b study2b v1.1.0-rc5
```

Work only inside `../emometria-s2b`. Create `.venv` there from `requirements.lock`. Copy `.env` (boundary 5). The package archive `emometria_s2b_package*.zip` is in the root of the main repository folder; extract it into the worktree so that this file is `docs/STUDY2B_MISSION.md`. Verify `docs/STUDY2B_PROTOCOL.md` against the sha256 the PI gave in the launch prompt; a mismatch is a stop. Do not commit the zip. Record the worktree path, the base commit and the main checkout path in `docs/STUDY2B_STATE.md`.

Commits: branch `study2b` only, explicit file lists, never `git add .` or `-A`.

## 4. Build (no paid call)

1. Model selection (protocol Section 3.1). From the stored snapshot under `docs/gate_b/` and the providers' model references, name the first choice and the replacement for each family, with the evidence for "most capable generally available". For each: provider path, reasoning levels documented and the smallest one, whether temperature is accepted together with reasoning, whether the output limit counts reasoning tokens, prices. Write `docs/STUDY2B_MODELS.md`.
2. Configuration. Add the three first choices and the three replacements to the Study 2 configuration for the study ids `S2B-PILOT` and `S2B-2026`, with the decoding of protocol Section 3.2. Within Study 2b the three models carry the role that makes the existing analysis compute the primary family for them. Keep every Study 2 entry untouched. Make the runner's freeze check accept the Study 2b tags for the Study 2b study ids only. Smallest change; every changed line listed in the freeze file.
3. Identity check. A test proves that every prompt file, `tools/study1_reference.py` and the analysis and resampling code are byte-identical to tag `v1.1.0-rc5` (or lists each differing line and why it was needed for item 2).
4. Tests: the existing suite passes; new tests cover the Study 2b model entries, the output-limit rule of protocol Section 3.4, the refusal to analyse `S2B-PILOT`, and that an `S2-2026` path can never be read or written by a Study 2b command.
5. Freeze: `docs/STUDY2B_FREEZE.md` (models, decoding, the rules of protocol Section 3.4, prompt manifest hash, the diff against `v1.1.0-rc5`, package version `1.1.0-s2b1`); commit; tag `v1.1.0-s2b1`.

## 5. Pilot (paid, at most 8 USD in total)

Run the pilot of protocol Section 3.4 for the three first choices, applying its limit rule and its replacement rule exactly. Stop rules: 3 consecutive transport failures on one model (then apply the replacement rule); pilot spend at 8 USD. Record everything under `study2_runs/S2B-PILOT/`.

## 6. Registration packet and Checkpoint B1 (stop)

1. `docs/STUDY2B_PREREGISTRATION.md`: the full registration text, written from the protocol and the freeze file, with the same disclosures as Study 2 where they apply (Study 1 results known; operational pilot; the sentence partition and its blind codings are those of Study 2, cited by its DOI; the resampling implementation; the AI systems involved, noting that the Anthropic model under test belongs to the provider family of the advisor and of the development agent), plus the timing statement of protocol Section 3.5.
2. `docs/osf_packet_s2b/`: one text file per field of the current OSF Preregistration form, named by number and field, ready to paste. The form's fields, in order: Title; Description; Tags; Research questions or hypotheses; Explanation of foreknowledge and managing unintended influences; Additional blinding during research or analysis; Study design; Randomization; Data collection procedures; Sample size; Sample size rationale; Starting and stopping rules; Manipulated variables; Measured variables; Indices; Statistical models; Transformations; Inference criteria; Data inclusion and exclusion; Missing data; Other planned analysis; Context and additional information. Plain text, no markdown tables, no em dashes or en dashes. Add `CHOICES.md` with the selections for the choice fields, identical to Study 2: License CC-By Attribution 4.0 International; Subjects Artificial Intelligence and Robotics, Computational Linguistics; Foreknowledge "Authors have observed the data, but have not performed the proposed analyses"; Study type Randomized Experiment; Causal interpretation Direct inference; Blinding "Subjects will not be aware of the assigned treatment". Add `FILES_TO_UPLOAD.md`: `docs/STUDY2B_PROTOCOL.md`, `docs/STUDY2B_PREREGISTRATION.md`, `docs/STUDY2B_FREEZE.md`, `docs/STUDY2B_MODELS.md`, `prompts/study2/PROMPT_MANIFEST.json`.
3. `docs/CHECKPOINT_B1_REPORT.md`: the three models kept and any replacement with its reason; the decoding table; per model the pilot counts, valid and invalid, output tokens minimum, mean and maximum, reasoning tokens, finish reasons, the frozen output limit, measured cost per call; the cost table for 23,200 calls per model with a proposed ceiling per model (expected cost times 1.3) and the sum; the OpenRouter and Anthropic totals the PI's accounts must cover; the identity check result; tests; the tag and its commit id and tree id.

Stop here with the fixed-form report. No research call before the PI returns the OSF URL and DOI of Study 2b and the ceilings.

## 7. Run (after the PI's reply)

1. Record the registration in the Study 2b files; commit "Record OSF registration of Study 2b".
2. Wait until the data collection of Study 2 is complete: read `study2_runs/S2-2026/PROGRESS.md` in the main checkout (read only, at most once every 15 minutes) until every cell of every model is complete or reported incomplete and no Study 2 run process is active. Do not start earlier.
3. Run `S2B-2026` for the three models as concurrent processes, detached, with the pause rules and the per-model ceilings, exactly as Study 2 runs. Write `study2_runs/S2B-2026/RUN_REPORT.md`.

## 8. Analysis and Checkpoint B2 (stop)

Verify every record file; run the analysis for `S2B-2026` into `analysis_study2/S2B-2026/` with the unchanged analysis code; write the scenario table per model. Do not compare with Study 2 outcomes yourself; the comparison is written later from the two sets of tables. Build the independent-check package (redacted records and tables, with its sha256) under `release_artifacts/`. Write `docs/CHECKPOINT_B2_REPORT.md` and stop. Do not merge and do not push; the PI decides how Study 2b enters the release.

## 9. Fixed-form report at every stop

```
COMPLETED: <what is done>
BLOCKS: <or none>
NEXT: <what the PI must do, or what you do next>
SCHEDULE: <any material effect, or none>
```
