# REVIEW-CLONEA-CANDIDATE: Clone A re-run candidate (contract section 7)

Independent, read-only review required by `D:\jarvis-work\council\COUNCIL-b6r1-a7-pycache-r1-RULING.md`
("Clone A may be rerun as soon as the test and kit changes are applied and the exact resulting candidate is
independently reviewed and recorded under section 7").
Reviewer: Claude (Opus 5.5) subagent, 2026-12-11. Nothing was changed: git was used read-only, no VM was touched,
and nothing was pushed. The only file written is this one. A scratch `git archive` simulation went to the session scratchpad.

## VERDICT: PASS

Clone A may re-run on commit `9025f8702aa7cf1590f536c656a9194af8593ab7` with the kit identified below, under contract revision 2.8.
BLOCKING: none.

## Reviewed identifiers (record these)

| Item | Identifier |
|---|---|
| Code commit (b6r1/integration-final tip; worktree D:\jarvis-work\b6r1\final HEAD, clean) | `9025f8702aa7cf1590f536c656a9194af8593ab7` |
| Enroll script git blob (LF) `01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` | `1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1` (matches the expected value) |
| Helper git blob `01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance` | `c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552` (matches; it is also the driver default `-ReviewedHelperSha256`) |
| Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` | revision 2.8, sha256 `e0c2c66085c759661d32b6968c58eda200ac37e981587fa4161837ef1762bf79` |
| Kit `vmproof\guest\g02-install.sh` | `de408b0facc0acd766c90791ec318419ab500f91972fa97afd6b58ada55a117f` |
| Kit `vmproof\guest\g07-lr-suites.sh` | `e87016a1ffb079d2da01f4c9d2ada25a7cc451b91175131507ac2218e4d11cd2` |
| Kit `vmproof\lib\B6R1-Common.ps1` | `7481c56335232ce967f23872bf3a52e1c80d028f0b7f1d0dd1f7b38ecd6f9224` |
| Kit `vmproof\Invoke-B6R1-CloneA.ps1` (unchanged since run 3) | `c41d6ea0d7b3812626054a62bb0a00a24b37e3f777926dc738cc9239777f14d0` |
| Kit `vmproof\Invoke-B6R1-CloneB-V9.ps1` | `bea58720ef1970aed893188bd40940e99e584d9ff98dad15be82548db23c4933` |
| Kit `vmproof\guest\lib.sh` | `98d7586c4bed8ab2e3cbf861879b2c9aa23b71d433c070842bae9967e936282b` |
| Kit `vmproof\guest\g29-collect.sh` | `ce85b3672f1691c765c6d4dd18843584d0d3f5a07fb2eb11231cea517e1ff221` |
| Other Clone A kit files | g00 `a6c3199a...8d78`, g01 `892a657e...ff97`, g03 `d2acfaf9...3a92`, g04 `226dad3a...71d5`, g08 `7ebdb0b5...dc83`, g11 `25d3e8ad...4b5c`, g14 `766fc981...6dc3`, g17 `0c4835c9...62be`, g18 `b123217a...d5b8`, g19 `bc296060...45f1`, g20 `19bce578...f529`, g20bc `6ef44cc6...8296`, g22 `d75f332a...045e`, g23 `c6fd4e6b...72dd`, g24 `ff584c5a...5b15`, g25 `8bee7086...67ba`, g28 `1d503441...5bae`, hbstate.py `d1c1f58c...b078`, helpers.py `d0b693d2...8d44`, proofclient.py `67b32bd7...ecc0` |
| Backups compared against | g02 `.bak-r2` `3ed9ba19...a6b`; Common `.bak-r2` `294acf6e...3048`; g07 `.bak-r3` `fb2d4df9...c6e` |

Every hash was computed with Get-FileHash SHA256 on 2026-12-11. If any kit file changes after this review, this record no longer covers it.

## 1. Code: 6fbec6f..9025f87 (test-only)

- `git diff --stat 6fbec6f 9025f87` shows 4 files, all under `01-CORE-ENGINE/tests/` (14 insertions, 5 deletions). There are no changes to production code, deploy files or configs. `git diff --stat c5799d9 6fbec6f` shows only `CLAUDE.md`, so the code reviewed in REVIEW-INTEGRATED is unchanged.
- Commits: 35b4241, d9d8215, 9025f87. 9025f87 carries the Council trailer.

Each change, checked for weakening:

- **35b4241** `test_state_writer.py::test_f3_supervisor_refuses_with_open_sqlite_descriptor` now pins `sw.threading.active_count` to 1.
  - At `core/state_writer.py:478-481` the thread check comes before the SQLite check. Pinning the thread count lets this test reach the SQLite refusal. Without the pin, a full-suite run refuses first on threads, which is correct fail-closed behaviour but does not test the SQLite path.
  - The thread refusal is still proven for real by `test_state_writer_linux.py::test_b_t26` (asserts `REFUSED-WITH-THREADS`). The `os.fork` -> `pytest.fail` guard is still in place. No weakening.
- **d9d8215 (a)** `test_cp0708_enroll_linux.py:306-309` now compares `listing[...][:4]`. `listing()` (line 184) returns a 7-tuple (uid, gid, mode, nlink, inode, size, sha256), so the old 4-tuple equality could never pass; this caused the run 3 failure (`AssertionError ... (0, 987, '0o6...3, 16384, ...) == (0, 987, '0o660', 1)`).
  - The ownership/mode/nlink contract is compared in full, and the set-of-entries assertion is kept. No weakening.
- **d9d8215 (b)** `test_cp0708_maintenance.py::_fresh_process` puts the caller's `PYTHONPATH` after `ENGINE`. Engine code still takes precedence, and the CQ-11 command-scoped prooftools path reaches the worker. This fixes the run 3 `ModuleNotFoundError: No module named 'pytest'`.
  - The worker's assertions are unchanged. No weakening.
- **9025f87** adds `-B` to the B-T26 probe (`-I -B -c`, `-I` kept) and to the maintenance worker. That matches the ruling's named launch sites.
  - `sys.flags.isolated` is still 1, and the probe's assertions are unchanged.
  - Other launch sites in the A7 files were checked: lines 489/492/496 already pass `-B`. The probe at 532 (stdlib only, `-I`) and the codex shim (tmp script) do not import the app tree.

Run 3 had 3 failures: `test_real_enrollment_verify_and_access` and `test_a_t10_maintenance_boundaries_protocol_2[P1]`/`[C1]`. All three trace to the two d9d8215 fixes.

## 2. Kit changes since round 2/3

- **g02-install.sh** (vs .bak-r2; already in use, and PASS, in run 3):
  - *Venv-owner check.* `find /srv/jarvis/venv \( ! -user root -o \( ! -type l -perm /022 \) \)`. `find` defaults to `-P`, so `-user` tests symlinks themselves (lstat). Non-root ownership of anything, symlinks included, is still caught, and g/o-writable non-links are still caught.
    - Only symlink mode bits (always 0777 and meaningless) are excluded. Not weakened.
  - *Env-compat check.* The old regex `^[[:space:]]*[^#;[:space:]].*(JARVIS_DATA|JARVIS_STATE)` consumed the first character, so `JARVIS_DATA=...` at column 0 never matched (false FAIL). The new pipeline lists every line containing either token and drops only lines whose first non-blank character is `#` or `;`.
    - The unchanged check still requires exactly 2 such lines, each exactly `JARVIS_DATA=/srv/jarvis/data` / `JARVIS_STATE=/srv/jarvis/state`. `export` forms, trailing comments that mention a token, and CR endings all fail closed. Not weakened.
    - Run 3 recorded `14:JARVIS_DATA=/srv/jarvis/data;16:JARVIS_STATE=/srv/jarvis/state;`.
- **B6R1-Common.ps1** (vs .bak-r2): `git -c core.autocrlf=false -c core.eol=lf archive` for app.tar and units.tar.
  - The repo has no `.gitattributes`, and the system gitconfig sets `core.autocrlf=true`. A local simulation at 9025f87 confirmed the change is needed:
    - The default archive yields CRLF scripts: enroll `2327370344bf...6b6d`, helper `90a47be6...9b42`. These would fail A3.
    - The fixed command yields exactly `1e9bc3c1...97b1` / `c44a39ce...4552`.
  - Run 3 used this version (A3 PASS). The file also gained a UTF-8 BOM (its only non-ASCII bytes). It is host-only, never sent to the guest, and harmless in PS 5.1.
- **g07-lr-suites.sh** (vs .bak-r3), the only kit change after run 3:
  - *Scans.* `a7_scan pre` runs immediately before the unchanged A7 pytest command (`-B -m pytest -s -p no:cacheprovider`, CQ-11 command-scoped PYTHONPATH), and `a7_scan post` runs immediately after it.
    - Each scan is a complete `find "$APP" -printf '%y %u:%g %#m %p\n'` with no `head`.
    - A scan counts as OK only if rc is 0, stderr is empty and the output is non-empty.
    - A finding is any entry whose final component is exactly `.pytest_cache` or `__pycache__`.
  - *Evidence.* The scans and their stderr are copied into `$OUT`, and their sha256 is streamed to the controller in the `A7-scan-*` RECORDED verdicts.
  - *Verdict.* `A7-no-cache` PASSes only if both scans are OK and both finding files are empty. Otherwise it is FAIL.
  - *STOP before A8.* FAIL sets `FAILED=1`, `finish` exits 1, `Invoke-Step` returns false, and the driver throws STOP, marking A8 onward NOT-RUN.
  - *Off-host copy.* `Complete-Teardown` still runs g29-collect, which tars all of `$OUT` with sha256 verified on the host.
  - *Restored values.* `REC_O` is a unique file per `rec` call, so the saved and restored pytest `REC_*` values still point at the pytest output, and the later A7 analysis is unaffected.
  - This matches the ruling's conditions.
- **HALT:**
  - The static lint (the same regex as `Test-HaltLint`) was re-run over the 24 Clone A kit files: 0 hits.
  - In g02 and g07 the only HALT references are `halt_matches_h0`, `halt_guard` and the env template line.
  - V9 release files are still refused in a Clone A kit (`New-Kit`).
  - Per-step `halt_guard` and the H0 identity checks are unchanged.
- **Driver safety properties** (forbidden VM names, clone-name regex, 40-hex commit, required reviewed enroll sha, custody sheet, authorization, H1 poweroff checks, refusing to reuse a VM, STOP on the first failing group, teardown/delete, gateb2/cleanbase comparison): unchanged. Invoke-B6R1-CloneA.ps1 has not been modified since run 3.

## 3. Contract revision 2.8

The ruling's CONDITIONS blockquote (589 characters, including the curly apostrophe) was compared programmatically against the contract. It appears exactly once, verbatim, in the section 7.2 A7 row (line 1441), introduced as "Council COUNCIL-b6r1-a7-pycache-r1 exact text (r2.8)". The header (line 3), the r2.8 change log (line 162) and the footer (line 2078) all read revision 2.8.

## Non-blocking notes

1. `Invoke-B6R1-CloneB-V9.ps1:24`: the default `-HpAuthorizationRecord` uses `$PSScriptRoot`, which is empty in a param default under `powershell -File` (pre-existing). Pass `-HpAuthorizationRecord D:\jarvis-work\b6r1\vmproof\hp-records\HP-AUTH-B6R1-V9-261212.txt` explicitly.
2. RESULT-a7-pycache.md says the maintenance worker is not in the A7 command. That is inaccurate: `test_safety_layout_v2.py::test_a_t10_maintenance_boundaries_protocol_2` (in A7) calls it, which is where 2 of run 3's failures came from. The `-B` and PYTHONPATH fixes therefore do take effect in A7.
3. Before A7, g04:18/31 run the enroll script with `-I` and no `-B`. The ruling's analysis says the helper execs the app modules from source, so no cache is expected. If a cache does appear, the new pre-scan records it and A7-no-cache FAILs (fail-closed; the cost is one run, not a safety gap).
4. The following are pre-existing and unchanged:
   - The venv-owner check does not test the group, and its `find | head` stderr is not gated.
   - The HALT lint is pattern-based; the runtime `halt_guard` backs it.
5. A failed pre-scan does not skip pytest. This is by design (it shows whether caches appear before or during A7), and A7-no-cache still FAILs and stops the run.

Path: D:\jarvis-work\b6r1\REVIEW-CLONEA-CANDIDATE.md
VERDICT: PASS
BLOCKING: none
