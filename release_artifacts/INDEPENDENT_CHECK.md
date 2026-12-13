# Independent-check package: S2-2026

`emometria_S2-2026_independent_check.zip` (not in git): the private record of identity, kept by the PI. The asset of the GitHub Release `v1.1.0` is the public copy `emometria_S2-2026_independent_check_public.zip` (sha256 `535b1b77297a0fc37c0a117087a727f1257b1caddb4004f77f61b13de53e3904`, 20,544,844 bytes, 436 files), built with `python tools/build_public_package.py --private <private zip> --out <public zip>`: the home-folder prefix is written as `~` in `run_manifest.json` and `events.jsonl` only (8 files), every other file is byte-identical to the private package, and the copy carries both SHA256 lists (`SHA256SUMS.txt` of the public files, `SHA256SUMS_private.txt` of the private package) (`DATA_NOTICE.md`).

- sha256 `e9028b47f56109ad3176bf5dcbd8ebd12153613ba47bb5599131dec254338d8e`, 20,524,926 bytes, 434 files plus `SHA256SUMS.txt` (sha256 of every file inside).
- Contents: `study2_runs/S2-2026/` (four run folders with every record, manifest, event log and progress file; `PROGRESS.md`; `RUN_REPORT.md`; the run logs) and `analysis_study2/S2-2026/` (tables, `results.json`, `summary.md`, `SCENARIO_TABLE.md`, `DEVIATIONS_AND_VALIDITY.md`, 172 reports, 16 figures).
- Requests are stored redacted only (`request_body_redacted`; no headers). Redaction test before packaging: every file scanned for the runner's key patterns, bearer tokens, authorisation headers and the exact key values of `.env`; 0 hits.
- Rebuilt with `python tools/build_independent_check.py --study-id S2-2026`: entries sorted, fixed timestamps, so the same files give the same sha256.
- The records contain CuLEmo-derived items and gold labels; they remain under their original authors' terms (`DATA_NOTICE.md`).

Check without an API call: in a checkout of tag `v1.1.0-s2`, take only the records (`unzip <package> 'study2_runs/*'`, so the tracked tables stay as they are), then

```bash
python study2_analysis.py analyse --study-id S2-2026 --out-dir /tmp/s2check
diff analysis_study2/S2-2026/summary.md /tmp/s2check/summary.md
```
