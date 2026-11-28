# Scenario table

Study SYNTHETIC-VALIDATION. For each competing scenario of protocol Section 4.6, the criteria with the observed numbers (accuracy differences in percentage points, 95% cluster-bootstrap intervals) and whether each criterion holds. Grouped by role; no verdict is given.

## synthetic/model (confirmatory)

### german

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +10.00 (+7.25 to +13.00) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | +10.00 (+7.15 to +13.04) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +7.50 (+5.00 to +10.25) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +10.00; +2.50; +5.00 to +10.25 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +5.00 vs +15.00; s2x - s2b +10.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +0.00; s2l - s2b +0.00; s2xl - s2x +0.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +0.00 (-3.00 to +3.01) | no |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

### spanish

| scenario | criterion | observed | holds |
|---|---|---|---|
| matched content helps | s2x - s2b positive, interval excludes zero | +10.00 (+7.25 to +13.00) | yes |
| matched content helps | balanced accuracy s2x - s2b not falling | +10.00 (+7.15 to +13.04) | yes |
| matched content helps | s2x - s2m positive, interval excludes zero | +7.50 (+5.00 to +10.25) | yes |
| added exposition irrespective of match | s2x - s2b and s2m - s2b positive; s2x - s2m interval spans zero | +10.00; +2.50; +5.00 to +10.25 | no |
| cues account for most of the change | s2l - s2b next to s2xl - s2b (condition accuracies); s2x - s2b near zero | +5.00 vs +25.00; s2x - s2b +10.00 | see numbers |
| cues account for most of the change | neutral share change where cues are added vs where content is added | s2x - s2b +0.00; s2l - s2b +0.00; s2xl - s2x +0.00 | see numbers |
| content and cues interact | interaction interval excludes zero | +10.00 (+5.75 to +14.25) | yes |
| nothing detectable | every primary-contrast interval spans zero | 4 contrasts | no |

Model-dependent: compare the blocks above across models of the same role.
