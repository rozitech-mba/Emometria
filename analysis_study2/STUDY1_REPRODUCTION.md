# Study 1 reproduction with the reference method

Status: `tools/audit_recovered.py` was not found (searched the repository, `tools/`, the parent folder and the whole dissertation folder). These numbers come from `tools/study1_reference.py`, which implements the method as the manuscript describes it. It is not the manuscript's script.

- Method: study1-reference-1 (cluster = trimmed question; percentile bootstrap 10,000; cluster swap 19,999, plus one); seed 42.
- `tools/study1_reference.py` sha256 `804abb4bc38b762b589e551ee6b87590f70f0c4b4e109a5393b3abe856fd1308`.
- Inputs: the 72 files under `results`, identity fixed by `study1_manifest.json` (sha256 `35ed66362a54278036060e52f984a02942d0fd8eebe60dd12ff38e1065eb3af5`).

Point estimates and counts are reported as PASS or FAIL (exact match at the published precision). Intervals and p-values depend on the random stream; they are reported as computed value next to published value, with the absolute difference. Accepted by the PI at Checkpoint 1 (CP1 reply Section 2; protocol 1.2 Section 4.3): every later re-run must give the published point estimates and counts and exactly these intervals and p-values (recorded in STUDY1_REPRODUCTION.json); anything else is a stop.

| quantity | published | computed | result |
|---|---|---|---|
| pooled C3 - C2, estimate (pp) | +2.10 | +2.10 | PASS |
| pooled C3 - C2, 95% interval (pp) | 0.69 to 3.54 | 0.69 to 3.54 | computed vs published (differences 0.00 and 0.00) |
| pooled C3 - C2, cluster-swap p | 0.0040 | 0.00505 | computed vs published (difference 0.00105) |
| Germany C4 - C1, estimate (pp) | +21.92 | +21.92 | PASS |
| Germany C4 - C1, 95% interval (pp) | 18.55 to 25.29 | 18.58 to 25.40 | computed vs published (differences 0.03 and 0.11) |
| Mexico C4 - C1, estimate (pp) | -10.25 | -10.25 | PASS |
| Mexico C4 - C1, 95% interval (pp) | -13.42 to -7.18 | -13.35 to -7.15 | computed vs published (differences 0.07 and 0.03) |
| Claude C3 - C2, estimate (pp) | +2.96 | +2.96 | PASS |
| Claude C3 - C2, 95% interval (pp) | 1.37 to 4.57 | 1.37 to 4.57 | computed vs published (differences 0.00 and 0.00) |
| C3 to C4 changes, total | 297 | 297 | PASS |
| C3 to C4 changes, gained | 89 | 89 | PASS |
| C3 to C4 changes, lost | 113 | 113 | PASS |
| C3 to C4 changes, wrong to other wrong | 95 | 95 | PASS |
| German neutral transitions C2 to C3, in | 298 | 298 | PASS |
| German neutral transitions C2 to C3, out | 11 | 11 | PASS |
| German neutral transitions C2 to C3, in correct | 260 | 260 | PASS |
| German neutral transitions C2 to C3, out was correct | 10 | 10 | PASS |
| German neutral transitions C2 to C3, in incorrect | 38 | 38 | PASS |
| German neutral transitions C2 to C3, out was incorrect | 1 | 1 | PASS |

Definitions used for the counts (read from the manuscript's wording, recorded so that a reviewer can check them):

- C3 to C4 changes: items whose prediction differs between C3 and C4, pooled over the three models and six contexts, split into gained (incorrect to correct), lost (correct to incorrect) and wrong to other wrong. The published split '89 + 113 + 95' is read in this order.
- German neutral transitions: Germany, C2 to C3, pooled over the three models. 'In' = predicted neutral in C3 but not in C2, 'correct' = the C3 prediction is correct. 'Out' = predicted neutral in C2 but not in C3, 'correct' = the C2 prediction was correct (so the item was lost).
