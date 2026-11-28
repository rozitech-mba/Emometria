# Study 2 prompts: partition and build

How the six Study 1 uncited profiles are partitioned into wrapper, content and cues (protocol 1.1 Section 3.2, Gate A) and how the Study 2 prompts are built from the PI's decisions.

## Files

| file | written by | what it is |
|---|---|---|
| `prompts/study2/SENTENCES.json` | `prompt_audit.py --sentences` | the unit list only (id, context, verbatim text, position); no tag, confidence or reason; the common input for the independent blind codings |
| `prompts/study2/audit/<prefix>_uncited.audit.{md,json}` | `prompt_audit.py --all` | the detector's automatic candidates per profile |
| `prompts/study2/review.yaml` | the agent (by hand) | the agent's review of the candidates: proposed tag, split or resolution, reason, boundary notes |
| `prompts/study2/decisions.yaml` | `prompt_audit.py --propose`, then the PI | one row per unit: the detector's `auto_*` fields and the proposed (later approved) `tag`; `status`, `decided_by`, `date` per context |
| `prompts/study2/CANDIDATES_REPORT.md` | `prompt_audit.py --propose` | the same content as a table for review |
| `prompts/study2/<prefix>_<code>.txt` | `build_study2_prompts.py` (after approval) | the built prompts |
| `prompts/study2/PROMPT_MANIFEST.json`, `build_log.md`, `XL_vs_C3_diff.md` | `build_study2_prompts.py` | hashes, word counts and unit ids per file; which conditions were built and why; s2xl against the original profile |
| `prompts/study2/_synthetic/` | fixture | two fictional profiles, an approved synthetic decisions file and its build, used to prove the template and the tests |

## Units and ids

A unit is a sentence or a bold section heading. Ids are `<CC>-<nn>` with CC in US, DE, AE, ET, IN, MX and nn counting from 01 through the profile. Paragraphs are separated by a blank line; a heading such as `**Display rules.**` is its own unit. Sentences end at `.`, `!` or `?` (optionally followed by a closing quote or bracket) followed by a space and a capital letter, except after `e.g.`, `i.e.` and similar abbreviations. Joining the units of a paragraph with single spaces restores the original paragraph exactly; the tests check this for all six profiles.

## Tags

`wrapper/role`, `wrapper/country_identification`, `wrapper/task_instruction`, `wrapper/format`, `wrapper/bridge`, `content`, `cues/numeric`, `cues/directive`, `cues/benchmark_reference`, `mixed`. A `mixed` row carries a `resolution`: `assign` (the whole sentence goes to one tag), `split` (named parts, each with its exact text and tag) or `remove`.

The detector (`prompt_audit.py`) is a candidate finder for human review. It does not decide what a clean prompt is and finding no candidate does not prove the absence of leakage. Its tags are stored as `auto_tag`, separate from the decision `tag`.

## Rules applied in the proposal

1. Bridge. Sentences that only introduce or refer back to the content and cue slots are `wrapper/bridge`. They are included when at least one slot is present (s2x, s2l, s2xl, s2m) and omitted in s2a and s2b. The opening bridge sits before the content slot and the closing bridge after the cues slot, as in the original profiles.
2. Opening sentence. The first sentence carries role framing and country identification together. s2a keeps "You are an emotion classification system." and omits the country part and the country-identification sentence; every other condition keeps the full opening.
3. Cue classes and `mixed` as in protocol Section 3.2; when in doubt between content and a cue class, `mixed` with a proposed resolution.
4. Wrapper closing. No profile ends with an output-format rule, so the wrapper closing slot is empty everywhere.
5. Where the line is drawn. A sentence is a cue when it gives a label or sentiment proportion, refers to the dataset, benchmark, annotators or model accuracy, or addresses the classification task, the prediction or the text being classified. A sentence that describes how people in the culture express or appraise a kind of situation stays content even when it names the label that follows; such rows carry a `boundary_note`.

## Template

Fixed slot order: wrapper opening, bridge (open), content (original paragraphs kept), cues (one paragraph, original order), bridge (close), wrapper closing. Blocks are separated by a blank line; files have no trailing newline, like the originals.

| code | built from |
|---|---|
| s2a | opening with the role part only, no country identification |
| s2b | full opening |
| s2x | opening, bridge, content |
| s2l | opening, bridge, cues |
| s2xl | opening, bridge, content, cues |
| s2m | opening and bridge of the target context, content slot replaced verbatim by the donor context's approved content |
| s2h | the Study 1 uncited file, byte for byte |

s2m donor rotation (protocol 1.1 Section 3.3, fixed in `study2_config.S2M_DONOR`): german receives the arabic content, arabic the amharic, amharic the hindi, hindi the spanish, spanish the german. s2m is built only for these five contexts and only when both the target and the donor are approved. A context whose approved decisions contain no cue sentence builds s2a, s2b and s2x only.

Built prompts reproduce the original sentences verbatim, including their dashes; only split parts contain new text, and each split's reason lists the edits.

## Commands

```bash
.venv/bin/python prompt_audit.py --sentences          # unit list for blind coding
.venv/bin/python prompt_audit.py --all                # detector candidates
.venv/bin/python prompt_audit.py --propose            # unit list, candidates, decisions.yaml, CANDIDATES_REPORT.md
.venv/bin/python build_study2_prompts.py              # after approval; refuses unapproved contexts
.venv/bin/python prompt_audit.py --check-built prompts/study2   # exit 1 on any cue candidate in s2a, s2b, s2x
```

`--propose` refuses to overwrite a decisions file that already contains an approved context; after CP1 the decisions file is edited by hand, row by row, as the PI instructs. Provisional builds for token counting go outside `prompts/study2/`:

```bash
.venv/bin/python build_study2_prompts.py --provisional --out-dir study2_runs/_dryrun/provisional_prompts
```
