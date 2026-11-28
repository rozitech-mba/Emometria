# Study 2b state

Work package: docs/STUDY2B_MISSION.md (version 1, 28 November 2026). Protocol: docs/STUDY2B_PROTOCOL.md version 1.0, sha256 `83eb8d240eb18d6f2389e35c3c7de553f8c0d597ec49d7134f1b8259cf0d7700` (verified against the launch prompt on 2026-11-28T16:47Z; match).

## Paths

| item | value |
|---|---|
| Study 2b worktree | `/Users/eryndai/Documents/07_MBA_Dissertation/Emometria_releases/emometria-s2b` |
| branch | `study2b` (created with `git worktree add ../emometria-s2b -b study2b v1.1.0-rc5`) |
| base commit | `cf77fbce8c0e483fc2b353b3a98e48f3f267f589` (tag `v1.1.0-rc5`), tree `0c42aa3a558f11b92dd5b9dee14b93ed994b282a` |
| main checkout (read only) | `/Users/eryndai/Documents/07_MBA_Dissertation/Emometria_releases/emometria-release` (branch `study2`, Study 2 running there) |
| other worktree (never touched) | `/Users/eryndai/Documents/07_MBA_Dissertation/Emometria_releases/emometria-ui` (branch `ui-refresh`) |
| package archive | `emometria-release/emometria_s2b_package.zip`, extracted into this worktree's `docs/`; left in place, never committed |

## Local, uncommitted setup

- `.venv` from `requirements.lock` with Python 3.12.13 (`pip freeze` equals the lock file).
- `.env` copied by file copy from the main checkout, not opened (gitignored).
- `results/`: copy of the Study 1 archive from the main checkout (gitignored); `python study2_guard.py verify` passes against `study1_manifest.json`.

## Progress

| step | state |
|---|---|
| 3 Setup | done 2026-11-28 |
| 4 Build (models, configuration, identity check, tests, freeze) | done; tag v1.1.0-s2b1 = commit faa249ccfc51a386559872e6c840f0adfee46896, tree fe5c48d285f118fa29932a65abe05938f3e15005 |
| 5 Pilot | done 2026-11-28: three first choices kept, output limit 2048 frozen for each, 1.3355 USD |
| 6 Registration packet, Checkpoint B1 | done; stopped at Checkpoint B1 (docs/CHECKPOINT_B1_REPORT.md) |
| 7, 8 | not started; need the PI's reply (OSF URL, DOI, ceilings) |
