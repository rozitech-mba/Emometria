# Emometria house standard

Version 5, 29 November 2026. One standard for everything that carries the name Emometria or the name of its author: the application, the charts, the two presentations, the repository documents, the registrations and the paper. Where an item and this file disagree, the item is corrected.

## 1. Visual identity

| element | value |
|---|---|
| Ink (dark surfaces, headings) | `#041E42` |
| Primary (links, outlines, positive effects, "done") | `#08376F` |
| Accent (the one main action or the one emphasis per view, negative effects, "running") | `#F07833` |
| Accent text | `#B84E15` on white, `#7A3208` on accent tint, `#F4A16D` on ink |
| Tints | primary `#EAF0F8`, accent `#FDE7D8`, neutral `#F1F3F7` |
| Ground and cards | ground `#F3F5F8`; white cards, border `#E1E6EE`, radius 16, soft shadow |
| Text | `#14233B`; muted `#51607A` |
| Ordered series (C1 to C4 and similar) | `#AFC3E0`, `#7C9CCB`, `#3F6AA8`, `#08376F` |
| Model series (up to three models in one chart) | `#041E42`, `#3F6AA8`, `#AFC3E0`, in the fixed model order; each with its own marker shape; the lightest carries a `#7C9CCB` outline |

No other colour is introduced. The accent colour is never a series colour: in a chart it means a negative effect, a loss or a running state, and nothing else. The six contexts are never told apart by colour: they are categories on an axis or separate panels. Text on the accent colour is ink, never white. Type: Source Serif 4 semibold for titles and large figures; Inter for running text; JetBrains Mono for identifiers, file names and numbers in tables, with ligatures switched off so that every character is shown as typed. The logo is used unaltered, on white or on a white tile over ink. No emoji. Flags are accurate drawings at 3:2 with a hairline border.

## 2. Charts and tables

1. Bars start at zero. Never two vertical axes. A line chart whose axis does not start at zero says so on the chart. Panels of one figure share one scale; where they cannot, the figure states it.
2. Every contrast is shown with its interval; every chart states its unit and its n. The n is the true number of scenarios behind each bar, point, cell or row, computed from the data; it is never a fixed phrase.
3. Values are labelled directly; a legend is present whenever there are two or more series; text is ink or muted, never in a series colour.
4. Nothing is shown by colour alone: sign, position, a word or a mark always carries the same information.
5. Every chart and table carries a source line: study, Emometria version, the table it was drawn from, and the model identifier as sent wherever a short model name is used.
6. Charts are produced by script from the analysis tables. No number is typed into a chart, a slide or a document by hand.
7. Exports: PNG at 300 dpi, SVG and PDF for charts; Excel and CSV for tables.
8. No table breaks a word or a number across lines, and no table is cut by its frame. A table too wide for its place is reshaped.

## 3. Numbers

| quantity | form | example |
|---|---|---|
| Accuracy and shares | percent, one decimal, never as a raw proportion | 50.5%, not 0.505 |
| Differences | percentage points, two decimals, signed, with the 95% interval | +2.10 points [0.69, 3.54] |
| p-values | four decimals; a permutation p-value is printed exactly as its fraction gives it, with five decimals; never 0 and never in scientific notation; adjusted and unadjusted both given for registered tests | p = 0.0085; permutation p = 0.00505; p < 0.0001 |
| Test statistics and effect sizes | two decimals, with the name of the test | Cochran's Q = 41.30; z = 2.43; h = 0.06 |
| Counts | thousands separator, with the denominator at first mention | 1,212 of 2,400 |
| Money | USD, two decimals, "of" the ceiling where one exists | $5.10 of $42.00 |
| Hashes, commits, identifiers | monospace, never abbreviated in a document of record | `cf77fbce...` only in slides, full form in documents |

The same quantity has the same value and the same number of decimals wherever it appears. Shares are rounded half up from the exact counts (1,218 of 2,400 is 50.8%), by one function used everywhere. Every other number is rounded half up on its decimal value, as a spreadsheet does, so that a screen, a report and a workbook cell always show the same digits. A count is shown as a whole number. Study 1 quantities are quoted from the reference implementation (`tools/study1_reference.py`, seed 42).

## 4. Names and terms

- Studies: Study 1, Study 2, Study 2b. Never "the first experiment" in one place and "Study 1" in another.
- Conditions: C1 to C4 for Study 1; S2-A, S2-B, S2-X, S2-L, S2-XL, S2-M, S2-H for Study 2 and Study 2b (file codes in lower case without the hyphen). Their names: anchor, matched base, content only, cues only, content and cues, mismatched content, historical bridge.
- Contexts, always in this order: USA, Germany, UAE, Ethiopia, India, Mexico. The word is "context", not "culture", for the six country sets. Study 1 conditions carry one name each: C1 No context; C2 Country label; C3 Rich prompt; C4 Rich prompt, cited.
- Study 1 models, always in this order: `anthropic/claude-opus-4.6`, `openai/gpt-4o`, `google/gemini-3-flash-preview`. The short names Claude Opus 4.6, GPT-4o and Gemini 3 Flash may be used in a chart whose source line gives the identifiers.
- Models: the provider identifier exactly as sent, in monospace, with its role (confirmatory, continuity, generalisation; or the Study 2b family).
- Parts of a prompt: wrapper, bridge, cultural content, label cues. A sentence kept as content although it was flagged is a boundary sentence.
- Terms not used: "cultural understanding", "the model knows", "proves", "significant" without the test and the level, "best" or "worst" for a context or a culture (write "the context with the highest accuracy"), and causal verbs for Study 1 contrasts ("made it worse"; write "accuracy was lower").

## 5. Claims

1. Every figure in a public item can be traced to a table file, and the table to the raw records.
2. Results are reported as they are, including contrasts whose interval spans zero. A non-significant contrast is never described as no effect.
3. Registered analyses and exploratory analyses are labelled as such wherever they appear.
4. Each presentation and the paper carry the list of what the studies do not claim.
5. Two decoding regimes and the differences between model configurations are stated wherever results of different models stand side by side.
6. No superlatives about the work itself. The method and the numbers carry the weight.

## 6. Language

English only, for every public item: the application, the repository, both presentations, the registrations and the paper. No translated versions. British spelling throughout (randomised, generalisation, licence as a noun), as in the protocol and the registrations. No em dashes and no en dashes. Short declarative sentences. A term defined once is used the same way everywhere.

## 7. Identity and citation

- Author name: Rozi Qzamil, written the same way in every place. Affiliation line: "Independent Researcher, Cascais, Portugal", followed by the ORCID iD 0009-0008-0747-8660. No employer and no company is named in any public item.
- Credential line, in the words of the degree certificate: "MBA in Artificial Intelligence, awarded with Distinction (University of Cumbria, delivered with Robert Kennedy College, 2026)". The exact degree title is checked against the certificate before publication. A numeric mark is given only together with its band ("75, in the Distinction band, 70 and above"). No classification is used that the certificate does not state.
- The distinction belongs to the degree and its dissertation, which is Study 1. It is never placed next to the results of Study 2 or Study 2b, which are new work: "Study 1 is the experiment of the author's MBA dissertation (degree awarded with Distinction)".
- The credential line appears in the About screen, in the author line of both presentations, in the README and in the author note of the paper.
- Study 2 registration: https://doi.org/10.17605/OSF.IO/HETK3. Study 2b registration: https://doi.org/10.17605/OSF.IO/NXRA9. Software: https://doi.org/10.5281/zenodo.25173346 (version 1.1.0); https://doi.org/10.5281/zenodo.25173345 (all versions).
- Licences, confirmed by the PI on 29 November 2026 (the work has no commercial purpose): code MIT; registration texts and presentations CC BY 4.0; CuLEmo scenario texts under their original terms, credited to Belay et al. (2025).
- AI assistance is disclosed in every public item in the wording of the registration.

## 8. Before anything is published

| item | independent check |
|---|---|
| Study results | recomputed from the raw records separately from the agent that produced them |
| Repository | review for secrets and unsupported claims; offline reproduction of one Study 1 table and one Study 2 table by an outside person |
| Application | every screen compared with the approved design; every 1.0.0 output accounted for |
| Presentations and paper | every number checked against the tables; this standard applied line by line |
| Registrations | full text read before submission |

## 9. Files

Presentations and documents: `docs/presentations/` and `docs/`, names in the form `Emometria_<what>_<version or date>`. Sealed result packages: one per study under `release_artifacts/`, each with a list of sha256 hashes, identical in every place it is stored.
