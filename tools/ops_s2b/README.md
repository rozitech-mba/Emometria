# Study 2b operations scripts

The scripts that supervised and launched the Study 2b research runs, entered at the release merge (Study 2b merge notes 6 and 7). They are records of how the runs were operated (docs/STUDY2B_DEVIATIONS.md names each by sha256); nothing in the runner, the providers, the configuration or the analysis imports them. The runner's freeze check and the freeze guard test allow this folder (`run_study2.FREEZE_ALLOWED_PREFIXES`).

The originals stay unchanged in `study2_runs/S2B-2026/logs/ops/` (raw records, not in git).

| file | sha256 here | sha256 of the original | change |
|---|---|---|---|
| `supervise_run.py` | `c865618b5d7235a5f503d9bb7082deae623a029b5314ecc5146c5d2e9f05c701` | `c865618b5d7235a5f503d9bb7082deae623a029b5314ecc5146c5d2e9f05c701` | none |
| `supervise_run_v2.py` | `09dacce3dc020bed123013cb6c65ddf53f04674943e50ebcc052073d37e51d5e` | `09dacce3dc020bed123013cb6c65ddf53f04674943e50ebcc052073d37e51d5e` | none |
| `supervise_run_v3.py` | `e47e73296718139a62b005dc8e2c48c29e392dad1cc79fe79ed3b98f1a2d0297` | `e47e73296718139a62b005dc8e2c48c29e392dad1cc79fe79ed3b98f1a2d0297` | none |
| `supervise_run_v4.py` | `1482341b821e2c488c455da4e52f32db1175769ebbe9757c125d48022f808994` | `1482341b821e2c488c455da4e52f32db1175769ebbe9757c125d48022f808994` | none |
| `supervise_run_v5.py` | `04e35f3896ab959b3928a56634715d3c28a849ffce8ae87a7c321d89e5b817c7` | `04e35f3896ab959b3928a56634715d3c28a849ffce8ae87a7c321d89e5b817c7` | none |
| `launch_after_study2.py` | `1092bf7845cff1608b7144718c50dfe9ba297f251891e2e0a8b6de132d936769` | `34d77c7fcda1c2badec4a1b3f38a9871101e71ce434cde3442275e0a5b6eac08` | the absolute home-folder path of the collecting machine (two lines, 12 and 13) written as `~` (merge note 7); `Path("~/...")` would need `expanduser()` to run, and the script is kept as a record, not to be run |
