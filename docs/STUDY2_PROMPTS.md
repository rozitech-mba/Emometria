# Study 2 prompts: partition and build

How the six Study 1 uncited profiles are partitioned into wrapper, content and cues (protocol version 1.2, Section 3.2, Gate A) and how the Study 2 prompts are built from the PI's decisions (Section 3.1).

## Files

| file | written by | what it is |
|---|---|---|
| `prompts/study2/SENTENCES.json` | `prompt_audit.py --sentences` | the unit list only (id, context, verbatim text, position); the common input for the independent blind codings |
| `prompts/study2/audit/<prefix>_uncited.audit.{md,json}` | `prompt_audit.py --all` | the detector's automatic candidates per profile |
| `prompts/study2/review.yaml` | the agent (by hand) | the agent's proposal for every flagged unit |
| `prompts/study2/approval_cp1.yaml` | the PI's CP1 decisions, recorded | the two changed units (ET-43 and MX-14 to content) and the reason category of every boundary sentence |
| `prompts/study2/decisions.yaml` | `prompt_audit.py --approve prompts/study2/approval_cp1.yaml` | one row per unit: the detector's `auto_*` fields and the approved `tag`; status approved, decided_by PI, 2026-11-28 |
| `prompts/study2/CANDIDATES_REPORT.md` | same | the approved partition as a table, with the PI's changes |
| `prompts/study2/BOUNDARY_SENTENCES.md` | `prompt_audit.py --boundary` | every unit approved as content that the detector flagged, that was proposed as mixed, that carries a boundary note, or that a blind coder coded as cue, with the reason it is content under Section 3.2 |
| `prompts/study2/CUE_DOSE.md` | `build_study2_prompts.py --cue-dose` | per context, cue units per class and the length of the cues slot |
| `prompts/study2/<prefix>_<code>.txt` | `build_study2_prompts.py` | the built prompts (38 files) |
| `prompts/study2/PROMPT_MANIFEST.json`, `build_log.md`, `XL_vs_C3_diff.md` | `build_study2_prompts.py` | hashes, word counts and unit ids per file, the s2m donor, the rules, the post-build audit and the references to BOUNDARY_SENTENCES.md and CUE_DOSE.md; which conditions were built and why; s2xl against the original profile |
| `docs/review/PARTITION_AGREEMENT.md` | `tools/partition_agreement.py` | agreement of the blind codings with the approved partition |
| `prompts/study2/_synthetic/` | fixture | two fictional profiles, an approved synthetic decisions file and its build |

## Units and ids

A unit is a sentence or a bold section heading. Ids are `<CC>-<nn>` with CC in US, DE, AE, ET, IN, MX and nn counting from 01. Joining the units of a paragraph with single spaces restores the original paragraph exactly. The 30 heading units carry no statement of their own and travel with the content of their section; agreement figures are computed on the 221 sentence units.

## Rules (protocol 1.2)

1. Template (Section 3.1): wrapper opening, opening bridge, content slot, cues slot, closing bridge. No wrapper closing: no profile contains a separate closing rule about the output format.
2. Bridges: present where at least one slot is filled (s2x, s2l, s2xl, s2m), absent where both are empty (s2a, s2b). The builder decides from the slot contents, not from the condition code.
3. Opening split: s2a keeps "You are an emotion classification system." and omits the country part and the country-identification sentence; the s2a opening is the same in all six contexts.
4. Cue classes and the line (Section 3.2): a sentence, or part of one, is a cue when it (a) states or compares how often a label or sentiment occurs overall or for an unspecified or all-embracing class of situations, (b) refers to the dataset, the benchmark, its figures, annotators, respondents or model accuracy, or (c) instructs a preference between labels or directs attention to the frequency of a label or a tendency toward one label. A sentence that links a specified kind of situation to an emotion with a cultural reason is content; so is reading guidance that follows from the described communication style and does none of (a) to (c). Such sentences, when flagged, are listed in BOUNDARY_SENTENCES.md.
5. Mixed sentences are resolved by assigning the whole sentence to one side, by a split with every changed word recorded, or by removal.
6. s2m: the target's wrapper and bridges around the donor context's approved content, verbatim, under the fixed rotation (german from arabic, arabic from amharic, amharic from hindi, hindi from spanish, spanish from german); five cue contexts only; built only when target and donor are approved.
7. s2h: the Study 1 uncited file, byte for byte. A context without a cue package builds s2a, s2b and s2x only (the USA).

## Post-build audit

After the build, the detector runs on every unit of every s2a, s2b, s2x and s2m file. A hit is acceptable only inside a unit approved as content and is listed in `build_log.md`; any other hit stops the build (exit code 3). In the approved build the only hits are ET-43 and MX-14, both approved as content by the PI.

## Commands

```bash
.venv/bin/python prompt_audit.py --sentences
.venv/bin/python prompt_audit.py --approve prompts/study2/approval_cp1.yaml
.venv/bin/python tools/partition_agreement.py
.venv/bin/python prompt_audit.py --boundary
.venv/bin/python build_study2_prompts.py --cue-dose
.venv/bin/python build_study2_prompts.py
```

Provisional builds (token counting before approval) are refused anywhere under `prompts/study2/`; the Phase 1 provisional build lives in `study2_runs/_dryrun/provisional_prompts/` and is superseded by the approved build.
