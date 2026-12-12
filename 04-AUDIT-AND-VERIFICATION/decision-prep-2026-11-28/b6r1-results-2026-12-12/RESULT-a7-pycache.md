# RESULT: A7 pycache fix (Council COUNCIL-b6r1-a7-pycache-r1, AMEND option (d))

Fixer: Claude Opus 5.5, 2026-12-11. No VM was started or changed. Nothing was pushed or merged, and master was not touched.
Ruling: `D:\jarvis-work\council\COUNCIL-b6r1-a7-pycache-r1-RULING.md`.

## 1. Tests (worktree `D:\jarvis-work\b6r1\final`, branch `b6r1/integration-final`)

Commit **`9025f87`** (parent `d9d8215`). Tests only; no production code changed.
Trailer: `Ruled by: Council (delegated by Aditya, 2026-12-11, G-3): COUNCIL-b6r1-a7-pycache-r1. Second-person check: pending (Javed).` + `Co-Authored-By: Claude Opus 5.5`.

Launch sites changed:

| File:line | Before | After |
|---|---|---|
| `01-CORE-ENGINE/tests/test_state_writer_linux.py:287` (B-T26 state-writer probe; imports `core.state_writer`) | `[sys.executable, "-I", "-c", script]` | `[sys.executable, "-I", "-B", "-c", script]` |
| `01-CORE-ENGINE/tests/test_cp0708_maintenance.py:37` (`_fresh_process`, maintenance worker; imports `core`) | `[sys.executable, worker, ...]` | `[sys.executable, "-B", worker, ...]`. The CQ-11 command-scoped `PYTHONPATH` passthrough from d9d8215 is unchanged. |

Every launch site in the named files was checked. These were left unchanged:
- `test_state_writer_linux.py:489-492` (B-T12b, systemd-run venv python) and `:496` (shell negative) already pass `-B`.
- `test_state_writer_linux.py:532` (B-T28 probe, `sudo -u jarvis /usr/bin/python3 -I -c`) imports only stdlib (`ctypes, errno, json, os`) and nothing from the app tree, so it is outside the ruling's scope. It runs under `-I`, so cwd is not on the path.
- `test_codex_disabled.py:505/508` (fake-systemctl shim) runs a tmp script that imports only `sys`, outside the ruling's scope.
- `test_safety_layout_v2.py:536` runs `git show`, which is not Python.
- `test_cp0708_enroll_linux.py:162`: `run()` calls `main()` in-process (no subprocess), as the ruling says.
- `test_r1_linux.py` has no subprocess launches.
- `tests/_cp0708_service_worker.py` spawns nothing (`run_path` runs in-process).

Windows run of the 6 files (`python -B -m pytest -q -p no:cacheprovider --basetemp=D:\jarvis-work\pytest-tmp\...`):
**177 passed, 69 skipped** (the Linux-only tests skip). The default Windows temp dir `C:\Users\DELL\AppData\Local\Temp\pytest-of-DELL` gave `PermissionError` in this environment, so `--basetemp` on D: was used. A follow-up run of test_cp0708_maintenance.py and test_safety_layout_v2.py (127 passed, 27 skipped) wrote **no new .pyc** anywhere under 01-CORE-ENGINE, including from the worker subprocess. The existing ignored `__pycache__` dirs predate it (21:52 / 22:07).

## 2. Kit (`D:\jarvis-work\b6r1\vmproof\guest\g07-lr-suites.sh`; backup `g07-lr-suites.sh.bak-r3`)

New sha256 `E87016A1FFB079D2DA01F4C9D2ADA25A7CC451B91175131507AC2218E4D11CD2`. The file is LF with no BOM, and `bash -n` passes.

Diff summary:
- New function `a7_scan pre|post`. It runs `rec find "$APP" -printf '%y %u:%g %#m %p\n'`, a complete recursive inventory with type, owner:group, mode and path. There is no `head` and no truncation.
- Each scan is copied to `$OUT/A7-app-inventory-{pre,post}.txt`, with stderr in `.err`. Cache matches go to `$OUT/A7-app-cache-{pre,post}.txt`.
- A scan counts as OK only if rc is 0, stderr is empty and the output is non-empty. A finding is any entry whose final path component is exactly `.pytest_cache` or `__pycache__`.
- A `VERDICT|A7-scan-<pre|post>|RECORDED|...` line streams the rc, entry count, stderr bytes, cache-entry count and inventory sha256 to the controller.
- The full files are in `$OUT`, which the A29 `g29-collect.sh` tar collects (sha256-verified on the host, and collected even after a failed step). This is the same route as the other A7 outputs, such as `A7-pytest.txt`.
- `a7_scan pre` runs immediately before the A7 pytest command. `a7_scan post` runs immediately after it, before any other step. The pytest `REC_*` values are saved and restored so the existing A7 analysis is unchanged.
- The pytest command is unchanged and keeps `-B -m pytest -s -p no:cacheprovider`.
- The old truncated check is removed (`find ... | head` + `check A7-no-cache ... test ! -s`). It is replaced by:
  - `A7-no-cache PASS` only if both scans are OK and both cache files are empty.
  - Otherwise `A7-no-cache FAIL`, with the scan status and the cache entries listed, and the evidence files kept. FAIL sets `FAILED=1`, so g07 exits non-zero, the driver stops at A7 and A8 onward are NOT-RUN.
- Design choice: a failed pre-scan does not skip pytest. The suite still runs and is recorded, because the ruling's dissent wants to know whether caches appear before or during A7. A7-no-cache is FAIL in that case.
- The scan logic was simulated locally in Git Bash on a temp tree. A tree with `core/__pycache__` gave 1 finding. A clean tree gave 0 findings with OK=1. A missing path gave rc 1, stderr present and OK=0.

Dry runs (no VM touched):
- `Invoke-B6R1-CloneA.ps1 -DryRun`: exit 0. HALT lint PASS on 24 kit files, kit.sha256 `5b572550...ae8`, **FAIL count 0**. Output: `runs\jarvis-b6r1-a-261211-20261211T164531Z-dryrun`, log `D:\jarvis-work\b6r1\dryrun-a7pyc-A.txt`.
- `Invoke-B6R1-CloneB-V9.ps1 -CloneName jarvis-b6r1-v9-261212 -DryRun`: exit 0. Kit 17 files, HALT lint PASS, **FAIL count 0**. Output: `runs\jarvis-b6r1-v9-261212-20261211T164544Z-dryrun`, log `D:\jarvis-work\b6r1\dryrun-a7pyc-B.txt`.
  - Note: launching this driver with `powershell -File` (Windows PowerShell 5.1) fails in the param default, because `$PSScriptRoot` is empty in `-HpAuthorizationRecord`'s default. I passed `-HpAuthorizationRecord D:\jarvis-work\b6r1\vmproof\hp-records\HP-AUTH-B6R1-V9-261212.txt` explicitly, which is the same path as the default. This is a pre-existing launcher quirk, not changed here.

## 3. Contract (`D:\jarvis-work\blockers\CONTRACT-B6-R1.md`), now revision 2.8

- §7.2 A7 row, expected/recorded column: appended `**Council COUNCIL-b6r1-a7-pycache-r1 exact text (r2.8):** "<ruling CONDITIONS quote>"`. The quote is verbatim (589 chars, curly apostrophe in "CQ-11’s" kept); a programmatic byte-compare against the ruling file matches.
- Added an **r2.8 change log** after the r2.7 log, with an A7 pycache row and a label row.
- The header status line now reads `revision 2.8` / `r2.1-r2.8`, and the footer reads `END OF CONTRACT revision 2.8`.
- §4, §8.3, the Stage 5b runbook and the enrollment README are unchanged, as the ruling directs.
- New file sha256 `E0C2C66085C759661D32B6968C58EDA200AC37E981587FA4161837EF1762BF79`.

## Still required by the ruling (not done here)

The exact candidate (`9025f87` + this kit + contract r2.8) must be independently reviewed and recorded under §7 before Clone A is rerun. The A7 pytest command in the kit does not include `test_cp0708_maintenance.py`, so the maintenance worker fix only takes effect where that file runs.
