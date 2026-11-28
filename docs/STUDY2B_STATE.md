# Study 2b state

Work package: docs/STUDY2B_MISSION.md (version 1, 28 November 2026). Protocol: docs/STUDY2B_PROTOCOL.md version 1.1, sha256 `f308e2ef41b77c34be35f7a12f774cd593e0984cb436937e73a9148b4a870876` (PI decision at Checkpoint B1; replaces version 1.0, `83eb8d24...0d7700`, verified at launch, piloted, not registered).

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
| 4 again (protocol 1.1) | done; tag v1.1.0-s2b2 = commit 9a9638af81853aef81cf112571e2cf1e3ca54867, tree 59383ab5a496aaff6babaceb2ed619670bc8a572 |
| 5 again (protocol 1.1) | done: claude-fable-5-2 2048, openai/gpt-6.2-astra 2048, google/gemini-4-argon 8192 (Carbon replaced); 5.7487 USD in total |
| 6 again | done; stopped at Checkpoint B1, second issue |
| 7, 8 | not started; need the PI's reply (size of arm High, ceilings, OSF URL and DOI) |
