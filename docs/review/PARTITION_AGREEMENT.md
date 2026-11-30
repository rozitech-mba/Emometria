# Partition agreement

Written by `tools/partition_agreement.py` (protocol 1.2 Section 3.2; CP1 reply Section 4). Levels: wrapper (any wrapper tag), content, cue (any cues/ tag or mixed; for the approved partition a unit is cue when any part of it goes to the cues slot).

Inputs: `prompts/study2/SENTENCES.json`, `prompts/study2/decisions.yaml` (approved at CP1), `docs/review/blind_coding_advisor.json` with `docs/review/advisor_units.json` (coded before any proposal existed, on the coder's own segmentation of 221 units), `docs/review/blind_coding_codex.json` (coded from SENTENCES.json under the definitions of protocol version 1.1; the line of Section 3.2 was fixed afterwards, at Checkpoint 1). The automatic proposal is the detector's tag (`auto_tag`).

Units: 221 sentence units are compared; the 30 heading units of SENTENCES.json carry no statement of their own, travel with the content of their section and are left out of every figure.

- Advisor: 30 heading units not coded separately (0 advisor units are headings); every one of the 221 sentence units maps to an advisor unit (221 mapped, 221 distinct advisor units).
- Codex: 30 heading units, tagged wrapper/format. The units Codex tagged wrapper/format are exactly the heading units: yes.

## Overall

| pair | units compared | percent agreement | Cohen's kappa |
|---|---|---|---|
| advisor vs approved | 221 | 100.0 | 1.000 |
| Codex vs approved | 221 | 100.0 | 1.000 |
| advisor vs Codex | 221 | 100.0 | 1.000 |
| automatic proposal vs approved | 221 | 99.1 | 0.973 |

## Per context

| pair | context | units | percent agreement | Cohen's kappa |
|---|---|---|---|---|
| advisor vs approved | english | 36 | 100.0 | 1.000 |
| advisor vs approved | german | 38 | 100.0 | 1.000 |
| advisor vs approved | arabic | 36 | 100.0 | 1.000 |
| advisor vs approved | amharic | 38 | 100.0 | 1.000 |
| advisor vs approved | hindi | 36 | 100.0 | 1.000 |
| advisor vs approved | spanish | 37 | 100.0 | 1.000 |
| Codex vs approved | english | 36 | 100.0 | 1.000 |
| Codex vs approved | german | 38 | 100.0 | 1.000 |
| Codex vs approved | arabic | 36 | 100.0 | 1.000 |
| Codex vs approved | amharic | 38 | 100.0 | 1.000 |
| Codex vs approved | hindi | 36 | 100.0 | 1.000 |
| Codex vs approved | spanish | 37 | 100.0 | 1.000 |
| advisor vs Codex | english | 36 | 100.0 | 1.000 |
| advisor vs Codex | german | 38 | 100.0 | 1.000 |
| advisor vs Codex | arabic | 36 | 100.0 | 1.000 |
| advisor vs Codex | amharic | 38 | 100.0 | 1.000 |
| advisor vs Codex | hindi | 36 | 100.0 | 1.000 |
| advisor vs Codex | spanish | 37 | 100.0 | 1.000 |
| automatic proposal vs approved | english | 36 | 100.0 | 1.000 |
| automatic proposal vs approved | german | 38 | 100.0 | 1.000 |
| automatic proposal vs approved | arabic | 36 | 100.0 | 1.000 |
| automatic proposal vs approved | amharic | 38 | 97.4 | 0.929 |
| automatic proposal vs approved | hindi | 36 | 100.0 | 1.000 |
| automatic proposal vs approved | spanish | 37 | 97.3 | 0.910 |

Cohen's kappa is undefined (n/a) where both sides use a single level (for example the USA, which has no cue unit), because chance agreement is then 1.

## 3 x 3 tables (rows: first in the pair; columns: second)

advisor vs approved, overall:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 30 | 0 | 0 |
| content | 0 | 179 | 0 |
| cue | 0 | 0 | 12 |

advisor vs approved, english:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 0 |

advisor vs approved, german:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 4 |

advisor vs approved, arabic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

advisor vs approved, amharic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 30 | 0 |
| cue | 0 | 0 | 3 |

advisor vs approved, hindi:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

advisor vs approved, spanish:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 1 |

Codex vs approved, overall:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 30 | 0 | 0 |
| content | 0 | 179 | 0 |
| cue | 0 | 0 | 12 |

Codex vs approved, english:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 0 |

Codex vs approved, german:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 4 |

Codex vs approved, arabic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

Codex vs approved, amharic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 30 | 0 |
| cue | 0 | 0 | 3 |

Codex vs approved, hindi:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

Codex vs approved, spanish:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 1 |

advisor vs Codex, overall:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 30 | 0 | 0 |
| content | 0 | 179 | 0 |
| cue | 0 | 0 | 12 |

advisor vs Codex, english:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 0 |

advisor vs Codex, german:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 4 |

advisor vs Codex, arabic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

advisor vs Codex, amharic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 30 | 0 |
| cue | 0 | 0 | 3 |

advisor vs Codex, hindi:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

advisor vs Codex, spanish:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 1 |

automatic proposal vs approved, overall:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 30 | 0 | 0 |
| content | 0 | 177 | 0 |
| cue | 0 | 2 | 12 |

automatic proposal vs approved, english:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 31 | 0 |
| cue | 0 | 0 | 0 |

automatic proposal vs approved, german:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 4 |

automatic proposal vs approved, arabic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

automatic proposal vs approved, amharic:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 1 | 3 |

automatic proposal vs approved, hindi:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 29 | 0 |
| cue | 0 | 0 | 2 |

automatic proposal vs approved, spanish:

| | wrapper | content | cue |
|---|---|---|---|
| wrapper | 5 | 0 | 0 |
| content | 0 | 30 | 0 |
| cue | 0 | 1 | 1 |

## Disagreements

No disagreement between either coder and the approved partition at the three levels. The resolution rule of the CP1 reply (Section 4) therefore has no unit to act on: no unit coded as cue by Codex is held as content, and no unit coded as content by Codex is held as cue.

| id | text | source | its level | cue part quoted | approved | resolution |
|---|---|---|---|---|---|---|
| ET-43 | Text from Ethiopian cultural contexts may require reading between the lines to detect emotional content that is present but not explicitly stated. | auto | cue |  | content | automatic candidate, not a coding; the PI decided at CP1 |
| MX-14 | This has important implications for classification: the absence of positive expression is itself a significant emotional signal. | auto | cue |  | content | automatic candidate, not a coding; the PI decided at CP1 |
