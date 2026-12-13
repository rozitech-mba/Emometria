# Documents of Emometria 1.1.0

A map of the documents in this folder and of the analysis folders, in two groups. The working record of the process is published unchanged for transparency; it was written for the development agents and the principal investigator while the work was done, and the registered texts and reports cite its paths.

## The scientific record

Study 1 (Emometria 1.0.0, the MBA dissertation)

- [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md): the design of Study 1 (four conditions, six cultures, three models).
- [RESULTS_OVERVIEW.md](RESULTS_OVERVIEW.md): the Study 1 results as reported in version 1.0.0.
- [ARCHITECTURE.md](ARCHITECTURE.md): the modules of the platform, the storage model and the design rationale (updated for 1.1.0).
- [../dissertation_ch4_export/](../dissertation_ch4_export/): the consolidated numbers, tables and figures of Chapter 4.
- [../analysis_study2/STUDY1_REPRODUCTION.md](../analysis_study2/STUDY1_REPRODUCTION.md) and its `.json`: the published Study 1 estimates reproduced with the reference resampling method.
- [../analysis_study2/SENSITIVITY.md](../analysis_study2/SENSITIVITY.md): minimum detectable effects computed from the Study 1 inputs, used to plan Study 2.

Study 2 (registered on OSF, DOI 10.17605/OSF.IO/HETK3)

- [STUDY2_PROTOCOL.md](STUDY2_PROTOCOL.md): the protocol, version 1.2.
- [STUDY2_PREREGISTRATION.md](STUDY2_PREREGISTRATION.md): the registered text; Section 11 records the registration.
- [osf_packet/](osf_packet/): the field texts prepared for the OSF form (the registered text is the file above).
- [STUDY2_FREEZE.md](STUDY2_FREEZE.md): models, decoding, code tag, prompt and data hashes, ceilings, frozen before the research run.
- [STUDY2_PROMPTS.md](STUDY2_PROMPTS.md): how the seven conditions were built from the approved partition.
- [STUDY2_ANALYSIS.md](STUDY2_ANALYSIS.md): the analysis plan as implemented, with the commands.
- [DEVIATIONS.md](DEVIATIONS.md): every deviation after the freeze, with reason and the results it could affect.
- [STUDY2_RUN_REPORT.md](STUDY2_RUN_REPORT.md): the research run S2-2026: cells, counts, cost, pauses and resumes.
- [STUDY2_INVALID_REPLIES.md](STUDY2_INVALID_REPLIES.md): invalid replies per model, context and condition, with the share that ended on the output limit.
- [STUDY2_INDEPENDENT_CHECK.md](STUDY2_INDEPENDENT_CHECK.md): the independent recomputation of the results from the raw records (scripts in `../tools/independent_check/`).
- [../analysis_study2/S2-2026/](../analysis_study2/S2-2026/): the registered tables, `summary.md`, `SCENARIO_TABLE.md`, `DEVIATIONS_AND_VALIDITY.md`, reports, figures, and the exploratory valid-pairs table (marked "Exploratory, not registered").
- [STUDY2_RUNBOOK.md](STUDY2_RUNBOOK.md): every command, from the build to the analysis.

Study 2b (registered on OSF, DOI 10.17605/OSF.IO/NXRA9)

- [STUDY2B_PROTOCOL.md](STUDY2B_PROTOCOL.md): the protocol, version 1.3.
- [STUDY2B_PREREGISTRATION.md](STUDY2B_PREREGISTRATION.md): the registered text; Section 11 records the registration.
- [osf_packet_s2b/](osf_packet_s2b/): the field texts prepared for the OSF form.
- [STUDY2B_MODELS.md](STUDY2B_MODELS.md): the models and the two reasoning arms.
- [STUDY2B_FREEZE.md](STUDY2B_FREEZE.md): the frozen settings and output limits, code tag v1.1.0-s2b3.
- [STUDY2B_INVALID_REPLIES.md](STUDY2B_INVALID_REPLIES.md): invalid replies per run (model and arm), context and condition, with the share that ended on the output limit and the stop reason of the others.
- [STUDY2B_DEVIATIONS.md](STUDY2B_DEVIATIONS.md): deviations D1 to D6, with reason and the results they could affect.
- [STUDY2B_INDEPENDENT_CHECK.md](STUDY2B_INDEPENDENT_CHECK.md): the independent recomputation of the results from the raw records (scripts in `../tools/independent_check_s2b/`).
- [../analysis_study2/S2B-2026/](../analysis_study2/S2B-2026/): the registered tables, `summary.md`, `SCENARIO_TABLE.md` and the reasoning contrast.
- [s2b_pilot_summary.json](s2b_pilot_summary.json): the summary of the Study 2b pilots.
- [STUDY2B_RUN_REPORT.md](STUDY2B_RUN_REPORT.md): the research run S2B-2026: the six runs, counts, cost counted by the runner and billed by the providers, tokens, pauses and resumes. A byte-for-byte copy of `RUN_REPORT.md` of the Study 2b record package (sha256 `a2aff7beb75623bf53a1c98d8dddcb5e2159e603a6490b84c777d84a6309941c`).

The release

- [RELEASE_1.1.0_CODE_CHANGES.md](RELEASE_1.1.0_CODE_CHANGES.md): every code file changed since the Study 2 freeze, with reason and effect on any result.
- [EXTERNAL_REPRO_TEST.md](EXTERNAL_REPRO_TEST.md): the one-page reproduction test for a person new to the project.
- [CLEAN_MACHINE_REPRODUCTION.md](CLEAN_MACHINE_REPRODUCTION.md): the reproduction of the fourth release candidate on a clean Linux machine by the AI advisor of the investigator (13 December 2026): every compared table byte for byte, the whole suite from the source archive.
- [CODEX_REVIEW_1.1.0.md](CODEX_REVIEW_1.1.0.md): the read-only review of the release candidate by Codex CLI (13 December 2026), unchanged.
- [CODEX_REVIEW_1.1.0_RESPONSE.md](CODEX_REVIEW_1.1.0_RESPONSE.md): each finding of that review with its assessment, the action taken and the commit; what was not fixed and why.
- [STUDY2B_MERGE_NOTES.md](STUDY2B_MERGE_NOTES.md) and [ui/UI_MERGE_NOTES.md](ui/UI_MERGE_NOTES.md): what the release merge had to settle for Study 2b and for the interface.
- [../release_artifacts/](../release_artifacts/): the release notes and the records of the release packages.

## The working record of the process

Study 2 work package

- [EMOMETRIA_STUDY2_MISSION.md](EMOMETRIA_STUDY2_MISSION.md): the work package of Study 2 given to the development agent.
- [EMOMETRIA_STUDY2_LAUNCH.md](EMOMETRIA_STUDY2_LAUNCH.md): the advisor's launch notes for the investigator, Study 2 (translated from the Hebrew original for release 1.1.0).
- [CHECKPOINT_1_REPORT.md](CHECKPOINT_1_REPORT.md), [CHECKPOINT_2_REPORT.md](CHECKPOINT_2_REPORT.md), [CHECKPOINT_3_REPORT.md](CHECKPOINT_3_REPORT.md): the reports at the three checkpoints of Study 2.
- [CP1_REPLY.md](CP1_REPLY.md): the investigator's reply at Checkpoint 1.
- [DECISIONS_LOG.md](DECISIONS_LOG.md): implementation decisions of Study 2, in order.
- [MISSION_STATE.md](MISSION_STATE.md): the state file of the Study 2 work package.
- [GIT_RECONCILIATION.md](GIT_RECONCILIATION.md): the comparison of the local history with the public repository before the freeze.
- [STUDY2_GATE_B.md](STUDY2_GATE_B.md) and [gate_b/](gate_b/): model availability and prices gathered before any money was spent.
- [STUDY2_COST_ESTIMATE.md](STUDY2_COST_ESTIMATE.md) and [pilot_summary.json](pilot_summary.json): cost estimate and pilot summary before the research run.
- [review/](review/): the Codex review at Checkpoint 1 and the blind codings of the partition with their agreement report (cited by both registrations).
- [OPEN_SOURCE_RELEASE_CHECKLIST.md](OPEN_SOURCE_RELEASE_CHECKLIST.md): the release checklist of version 1.0.0.

Study 2b work package

- [STUDY2B_MISSION.md](STUDY2B_MISSION.md): the work package of Study 2b.
- [CHECKPOINT_B1_REPORT.md](CHECKPOINT_B1_REPORT.md), [CHECKPOINT_B2_REPORT.md](CHECKPOINT_B2_REPORT.md): the reports at the two checkpoints of Study 2b.
- [STUDY2B_DECISIONS_LOG.md](STUDY2B_DECISIONS_LOG.md): implementation decisions of Study 2b.
- [STUDY2B_STATE.md](STUDY2B_STATE.md): the state file of the Study 2b work package.

Interface work package ([ui/](ui/))

- [ui/UI_REDESIGN_SPEC.md](ui/UI_REDESIGN_SPEC.md): the work package of the interface redesign.
- [ui/EMOMETRIA_HOUSE_STANDARD.md](ui/EMOMETRIA_HOUSE_STANDARD.md): the house standard for wording, numbers, colours and charts.
- [ui/FEATURE_MAP.md](ui/FEATURE_MAP.md) and [ui/OUTPUT_INVENTORY.md](ui/OUTPUT_INVENTORY.md): every function, report, chart and table of 1.0.0 and its place in 1.1.
- [ui/UI_REPORT.md](ui/UI_REPORT.md), the round reports and corrections (`ui/UI_ROUND*`), [ui/DECISIONS_LOG.md](ui/DECISIONS_LOG.md) and [ui/UI_STATE.md](ui/UI_STATE.md): the record of the interface work.
- `ui/mockups/`, `ui/screenshots/`, `ui/assets/`: mock-ups, screenshots and the logo.
