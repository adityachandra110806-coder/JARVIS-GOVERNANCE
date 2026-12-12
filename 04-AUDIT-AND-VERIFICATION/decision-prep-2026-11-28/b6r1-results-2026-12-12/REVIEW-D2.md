# REVIEW-D2 - WP-D `jarvis-safety-enroll` at 15cabe0 (follow-up to the PARTIAL REVIEW-D)

Reviewer: independent read-only reviewer (Claude Opus 5.5). I did not write this code. Date: 2026-12-11.
Target: branch `b6r1/d-enroll` at `15cabe08b009dfc602fb63ca77c4e52503e49b4e`. Full diff `f2a18966..15cabe0`
(2 commits: e62e78f, 15cabe0). I also read the round-2 delta `e62e78f..15cabe0` line by line.
Spec: CONTRACT-B6-R1 revision 2.3: sections 1.1-1.2, 2 W19/W21, 4.1-4.9, 6 WP-D (D-T1..D-T28), 7.2 A3-A13 (plus A27), 8.3.
Council: COUNCIL-b6r1-d1-sidecar-r1-RULING, COUNCIL-b6-enroll-design-r1-RULING (Q1-Q7), COUNCIL-b6r1-contract-r1 CQ-10.
Design review: REVIEW-DESIGN-B6-ENROLLMENT F1-F13.

Facts I checked myself (no file changed; worktree `D:\jarvis-work\b6r1\d` is at 15cabe0 and was clean before and after):
- LF SHA-256 of `jarvis-safety-enroll` at 15cabe0 (bytes from `git show`, 0 CRLF, 69931 B):
  `0f6692882e1772e2fb2a679681969889df6c82c1f97ca46f042cae05b84a0883`. This matches RESULT-D round 2.
- `git diff f2a1896 15cabe0` on `jarvis-safety-maintenance`, `jarvis-death-check` and `core/` is empty. Only the 4 WP-D files changed.
- I re-ran `python -m pytest -q -p no:cacheprovider tests/test_cp0708_enroll.py tests/test_cp0708_enroll_linux.py`
  on Windows / Python 3.12 (basetemp `D:\jarvis-work\b6r1\pt\rd2`, `PYTHONDONTWRITEBYTECODE=1`): **200 passed, 2 skipped**
  (the D-T3 symlink case, plus the Linux module). Linux L/LR tests: NOT RUN (no Linux here).

Line numbers: `E:` = `01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll`, `T:` = `tests/test_cp0708_enroll.py`,
`TL:` = `tests/test_cp0708_enroll_linux.py`, all at 15cabe0.

## VERDICT: PASS-WITH-FIXES (no BLOCKING item in WP-D code)

- REVIEW-D F-1 and F-2 are fixed correctly.
- Steps 10 and 12 match the Council D-1 text exactly.
- Every post-COMMIT failure reported by a child now exits 4. The only post-COMMIT exit-3 paths left are the ones the
  contract allows: a child killed or losing its result (mapped by a fresh state read), a B0 finding before an `_as_daemon`
  step, and the test-only interruption seams.
- Both test files are real, not tautological: reverting either fix makes `test_f1_*` / `test_f2_*` fail.
- The Linux/root tests stay off `/etc/jarvis`.
- No weakening found.
- Two MEDIUM items are contract/proof-plan inconsistencies (A27, and Stage 12 `verify`). They are not code defects and
  need a contract or Council decision before those steps run. The rest are LOW/INFO.

## (1) F-1 / F-2 verification and post-COMMIT exit mapping

**F-1: VERIFIED fixed.**
- `cmd_commit` `E:1576-1585`: `_b0_gate` comes first. Then `_run_step(..., lambda: _interruption_point("before_verify"))`
  (a no-op in production; the D-T12 seam stays exit 3 at S5). Then `_verify_children(ctx)` in
  `try/except Outcome: raise / except Exception: raise Stop("post-commit live verification failed at step 13 ...")`.
- `_verify_children` raises `Stop` itself for assertion problems (`E:1438-1439`).
- `cmd_verify` maps `ChildFailed` → Stop (`E:1634-1637`). Any other exception reaches `main` → exit 4 (`E:1722-1724`).
- Test: `T:1410-1422` (reader and daemon child, stage `identity`). It expects exit 4. On e62e78f it would have given 3.

**F-2: VERIFIED fixed.**
- `FATAL_CHILD_STAGES = {"post_commit_check","post_commit_read_back","halt_recheck"}` (`E:104`).
- Steps 10 and 12 set `post_commit_check` both on a `_transition` return mismatch (`E:969-971`, `E:1023-1025`) and around the
  post-COMMIT `_trip_sidecars`/`_verify_open` (`E:974-976`, `E:1028-1030`).
- After close, the read-back runs under stage `post_commit_read_back` (`E:979`, `E:1036`).
- `_interrupted` maps those stages to Stop, and `halt_recheck` to "HALT changed during enrollment" (`E:1335-1339`).
- Test: `T:1425-1446` returns a lying `_read_db` only on the read-back after the COMMIT point, and expects exit 4.

**Enumeration of every post-COMMIT path in `commit`:**

| Path | Result | Allowed? |
|---|---|---|
| step 10/12 `_transition` return ≠ expected | 4 | yes |
| step 10/12 post-COMMIT `_trip_sidecars`/`_verify_open`, or `conn.close()` raising in that stage | 4 | yes |
| step 12 HALT/RESTART_BLOCK re-check | 4, "HALT changed during enrollment" | yes |
| step 10/12 read-back after close | 4 | yes |
| child SIGKILL / no JSON (stage `unknown`) | fresh state read: 3 at S3/S5, else 4 | yes (4.7 child-interruption rule, D-T23) |
| `_transition` raising at `COMMIT` itself (stage `transaction`) | state read | yes; see N-8 |
| stage `after_commit` | state read | only reachable through the test seam: `_interruption_point` is a no-op and nothing between it and the next stage assignment can raise |
| parent `after_active` seam (`E:1395-1396`) | 3 at S5 | test seam only |
| B0 finding before step 11/12/13 (`_b0_gate` `E:1356-1364`) | 3 if S0-S5 | yes (4.6 last paragraph, F8) |
| `_detect` after a step ≠ expected (`E:1573-1575`) | 4 | yes |
| step 13 any exception or assertion | 4 | yes |
| step 14 `_final_inventory` (`E:1442-1478`) | 4 | yes |
| step 15 / unexpected | `main` → 4 | yes |

The helper's `_transition` returns immediately after `conn.execute("COMMIT")` (`jarvis-safety-maintenance:316-323`). So no
in-child post-COMMIT failure escapes the fatal set.

## (2) Steps 10/12 against the Council D-1 exact text

The contract lines `CONTRACT:704` and `:708` are character-identical to `COUNCIL-b6r1-d1-sidecar-r1-RULING.md:15` and `:19`.
§4.7 `CONTRACT:759-761` equals the ruling `:23-25`. A7 `CONTRACT:1370` quotes the ruling `:29-31`.

The code matches each clause:

| Clause | Code |
|---|---|
| `require_daemon()` | `_child_main` stage `identity` `E:863-865` |
| pin store | `current.store()` `E:956`, `E:1012` |
| `_connect_verified` with `{}` at the boundary, then `trusted_schema=OFF` | `E:771-784` |
| `PRAGMA journal_mode=WAL` must return `("wal",)` | `E:819-820` |
| `SELECT count(*) FROM sqlite_master` executed once and fetched | `E:823` |
| count zero required for P1 only | `E:824-825`, `expect_empty=True` at `E:962`, `False` at `E:1017` |
| pre-transaction `_trip_sidecars(...,{})` + `_verify_open(..., sc, before)` | `E:965-966`, `E:1019-1020` |
| `_transition(conn, current, "P1"/"ACTIVE", epoch=1)` with the exact tuple | `E:969`, `E:1023` |
| post-COMMIT `_trip_sidecars(..., sc)` + `_verify_open(..., sc2, before)` before close | `E:975-976`, `E:1029-1030` |
| step 12: HALT + RESTART_BLOCK required before connecting | `E:1009-1011` |
| step 12: HALT + RESTART_BLOCK re-checked after COMMIT, before close | `E:1031-1033` |
| close in `finally` | `E:977-978`, `E:1034-1035` |
| `_read_db` equal to the exact tuple | `E:979-981`, `E:1036-1038` |
| pre-transaction failure → state read; post-COMMIT failure → 4 | yes (section 1) |

The new seams `p1_after_wal_pragma` / `active_after_wal_pragma` (`E:821-822`) sit between the pragma and the read, as the
Council D-T23 (a0) case requires. They are no-ops in production.

## (3) Parts REVIEW-D did not reach

### 3.1 D-T mapping (are the tests real?)

| D-T | Test(s) | Assessment |
|---|---|---|
| T1/T2 | `T:364-389` (5 id tuples plus a missing `getresuid`) | Real: the real `_require_root` runs, and the test asserts the helper was never loaded and the snapshot is unchanged. |
| T3 | `T:423-438` (13 cases) | Matches the contract list and outcomes. The symlink case skips on Windows. |
| T4 | `T:444-460` | Hermetic HALT-absent fixture (Council Q3). HALT is never created. |
| T5 | `T:466-482` | own → PREPARED. other / 0600 / empty → 4. |
| T6/T7 | `T:488-524` | Checks printed hashes against the file, INTENT bytes, store-pin policy and output order. |
| T8 | `T:540-584` | The 10 contract cases plus 3 extra; 200 characters accepted. |
| T9 | `T:598-729` | Drives the real `_writer_inventory` against a fake `/proc`, systemctl and fs root. All listed findings × {prepare, commit}. |
| T10 | `T:735-762` | 5 contract cases plus 4 extra. |
| T11 | `T:768-799` | Exact ENROLLED line, read-backs, HALT unchanged, fresh worker exit 78 with `{halt_file}`, step list, re-run. |
| T12 | `T:804-851` | All 12 contract points plus the 2 r2.2 pragma points. Asserts state, HALT, worker 78 and resume to the T11 end state. Asserts the state but not the step name (N-7). |
| T13 | `T:866-921` | The 13 contract cases plus `shm_without_wal`. |
| T14 | `T:927-943` | All 6 roots exist under 01-CORE-ENGINE. |
| T15 | `T:949-1011` | Write spies, flags order, publish targets, no HALT. The pin-depth spy stands in for the fd-count spy; acceptable, because the lock is a seam on Windows. AST check plus the CREATE/INSERT/UPDATE/`canonical(` checks. |
| T16 (L) | `TL:49-66` | Real `_as_daemon` fails at `privilege_drop`. A re-run exits 4 with nothing changed. |
| T17 (LR) | `TL:214-235` | resuid/resgid/groups, caps 0 including CapInh. `require_daemon`/`require_reader` run in `_child_main`. Reader gets store EACCES. |
| T18 | `T:1017-1040` | 13 cases, including `--db` and abbreviations. |
| T19 | `T:1046-1060` | Signatures plus the kernel LF hashes as the re-review trigger. |
| T20 | `T:1066-1099` | A modified helper exits 1 and `_exec_helper` is never called. The exec namespace name is checked. |
| T21 | `T:1105-1132` | S3 → 1, S5 → VERIFIED, foreign entry → 4, nothing written. |
| T22 (L) | `TL:72-96` | Real flock on the tmp anchor. |
| T23 (LR) | `TL:305-347` | (a0)/(a)/(b)/(c) with exact states, resume exit 0, VERIFIED, HALT and RESTART_BLOCK verified flags. The journal fixture exits 4. Weak spots: N-4 and N-5. |
| T24 | `T:1138-1154` | Matches. |
| T25 | `T:1160-1191` | Matches. The owner check runs only on Linux non-root. |
| T26 | `T:1197-1223` | Matches, plus the B0 labels and no on-host file. |
| T27 | `T:1235-1295` | Matches the contract, plus a protocol-1 control. |
| T28 | `T:1301-1326`, `TL:279-302` | Emulated and LR. |
| Extra | `T:1332-1446` | Post-commit sidecar → 4, pre-transaction → 3/S2, HALT re-check → 4, B0 → 3, HALT changed before step 14 → 4, F-1, F-2. |

**Do the Linux/root tests stay off `/etc/jarvis` and clean up?**
- `RootTree` (`TL:111-182`) patches `binding.ANCHOR` (looked up at call time by `load_binding`, `pin_directory`
  callers, `KillSwitch.status`), plus `E.DB_PATH`, `DATA_DIR`, `STATE_DIR` and `ENV_FILE`.
- The only real host files read are `/etc/machine-id`, passwd/group, `/proc` and systemctl. All are read-only.
- `KillSwitch` uses the bound halt path (`core/safety.py:349-351`) and `binding.ANCHOR`.
- The tree is `/b6r1-enroll-*`, root 0755. It is removed by the fixture teardown (`TL:185-191`), and the sidecar probe
  removes its scratch files in `finally` (`TL:271-273`).
- Gap: init-time leak (N-6).
- The hermetic `Host` (used by T16/T22) works only under `tmp_path` and patches `_env_file`.

### 3.2 README diff

- "Ceremony gates" text: P1 at protocol 2, operator-attested INTENT, custody/quiescence attested, B0 refuse-only, M1/C1/release/backup/adapter
  unimplemented, LF hash recorded after review. Complete per the WP-D file list.
- "Layout v2 incompatibility" paragraph: matches the WP-D text and W21 (4 files, `:16,:58-59,:77-78`, `jarvis:jarvis 0750`,
  BindingError fail closed, do not install, enroll refuses, separate authorization).
- Minor issues: N-3 (cites r2.1) and N-10 (wording).

### 3.3 Deviations D-2..D-14

| Dev. | Decision | Reason |
|---|---|---|
| D-2 | ACCEPT | The lock needs the kernel `pin_directory`, which exists only after the hashed helper load. Nothing is written before the lock. |
| D-3 | ACCEPT | Fail-closed. A non-root caller always gets exit 1. |
| D-4 | ACCEPT | All strengthening. WP-E must ship the exact env-file lines (RESULT-D WP-E note 4/5). Comment lines in passwd are also refused (`E:329`). |
| D-5 | ACCEPT | Lowercase-only hex is stricter. Missing value → 2 and malformed value → 1 match D-T8/D-T18. |
| D-6 | ACCEPT with residual | `read_record` enforces canonical bytes in INTENT field order, plus installation_id, host_key, digest and the utc pattern. `verify` cannot bind INSTALLED to the attested `--intent-sha256`. `commit` does. |
| D-7 | ACCEPT as contract-compliant | §4.8 "14 (read-only parts)" includes the C8 re-run. Consequence: N-2. |
| D-8 | ACCEPT | Final line `ALREADY ENROLLED (verified)` as specified. |
| D-9 | ACCEPT | The truncated detail goes only to the off-host captured output. |
| D-10 | ACCEPT | Fail-closed. Nothing is written before step 8. |
| D-11 | ACCEPT | The seams are no-ops in production. `_interruption_point` is never reached with a side effect. |
| D-12 | ACCEPT | `_json_line` (`E:166-168`) is byte-identical to `binding.canonical` decoded (`safety_binding.py:61-62`), so the evidence record is canonical JSON. |
| D-13 | ACCEPT | Test-only emulation of Linux fsync on an O_RDONLY fd. |
| D-14 | ACCEPT | Invoked as `python3 -I <path>`, and `_require_protected` needs no exec bit. WP-E/Stage 3 should state the installed mode (the contract says 0755). |

### 3.4 Council and design-review cross-check

**Council design ruling:**
- Q1 (operator-attested label): satisfied. INTENT hash re-entered (`E:1547-1549`, `E:1367-1372`); label in the evidence (`E:1508-1509`).
- Q2 (no on-host evidence file): satisfied. There is no write of any evidence file. T26 checks this.
- Q3 (no HALT removal; T4 hermetic; read-backs plus fresh status): satisfied.
- Q4/Q5: process only. Code untouched. The Stage 5b STOP/VM guard is WP-E's job.
- Q6 (not ScopeGuard-listed): satisfied. No change to protected records.
- Q7:
  - live checks at the write boundaries with no post-close substitute: satisfied;
  - S0-S5 exact, with INSTALLED == INTENT in S1-S5 (`E:1145-1146`): satisfied;
  - exit 3/4 rule: satisfied;
  - custody/quiescence flags (`E:1320-1332`): satisfied;
  - executable-path checks before the helper load (`E:219-263`): satisfied.

**CQ-10:**
- verify child #1 asserts `jarvis-state` store writes (`E:1055-1060`, `E:1425-1426`): satisfied.
- The custodian-confirmation hash is required and bound into the evidence: satisfied.
- No weaker fallback: satisfied.
- Off-host streaming is an operator/runbook matter: no on-host write exists.

**Design review F1-F13:**
- F1: `{}` at the boundary, `finally` close, S2 widened, sidecar-left cases, LR SIGKILL (T23).
- F2: no HALT removal.
- F3: `_probe_empty` (`E:787-810`).
- F4: partial-flag and DB-policy states → 4 (T5/T13).
- F5: fresh state read (`E:1335-1343`).
- F6: hashed exec plus the kernel hash trigger.
- F7: step 12 pre- and post-checks.
- F8: B0 before 10-13 and at 14.
- F9: closerange, CapInh, suid_dumpable/ptrace.
- F10: seams.
- F12: snapshot uses `-shm` identity only (`T:308-309`).
- F11 and F13 are runbook items for WP-E. The script's tmp-file STOP policy matches F11.

### 3.5 Kernel functions relied on

- **`Directory.regular`** (`safety_binding.py:336-341`) → `checked_open`.
  - Checks: S_ISREG, nlink == 1, exact (uid, gid, mode), no POSIX ACL, and stat/fstat identity equality.
  - Uses: `_detect` (root, `E:1162-1166`), step 9 (`E:1386`), `db_inventory`.
  - Root opening the DB/sidecars O_RDONLY in the parent is harmless. The parent holds no SQLite connection, so there is
    no POSIX-lock release problem.
- **`_trip_sidecars`** (`core/safety.py:299-312`).
  - Requires both `-wal` and `-shm`, each `(daemon uid, store gid, 0660)` nlink 1. Keeps identity continuity against
    `previous`. Refuses `-journal`.
  - With `{}` it accepts pre-existing sidecars on an S2/S4 resume. That is safe because `_verify_open` then requires, for
    each sidecar, a descriptor newly observed after `before` with that identity on the pinned mount (`safety.py:190-227`),
    so SQLite must actually have opened those files.
- **`writable`** (`safety_binding.py:270-273`) is `os.access(W_OK, effective_ids=True)`. That is DAC plus ACL plus
  read-only mount, run in the dropped child. Appropriate for both children.
- **`_read_db`** and `KillSwitch.status/binding_report/enforcement_report`: these are used unchanged. D-T19 pins
  `core/safety.py` and `safety_binding.py` by LF hash as the re-review trigger. Any WP-B/C change to these files forces
  a re-review of this command.

## (4) Weakening

None found.
- The round-2 delta adds only fatal stages, two no-op interruption points and the step-13 Stop.
- No check was removed or relaxed. There is no post-close substitute and no relaxed file policy.
- HALT is never written: the AST and spies in T15, and no create/unlink/rename call exists in `E:`.

## Findings

**N-1 MEDIUM (contract/proof-plan; non-blocking for WP-D code). A27 expects `enroll commit` re-run → exit 4; the code gives exit 1.**
- Where: `CONTRACT:1392` (A27) vs §4.4 C8 ordering, implemented at `E:751-762` (B0 runs in `_common_checks` before
  `_detect`, `E:1541-1555`).
- At A27 the writer socket has been started (A14/A19b/A22) and a `jarvis-state` writer process exists. `commit` therefore
  refuses with exit 1 `REFUSED: B0 ...` before state detection. Nothing is written, which is safe. `enroll verify` → 4 holds:
  it skips B0 at entry, and `_detect` sees the TRIPPED witness → X.
- Fix: amend A27 (Council/contract owner) to read "`enroll commit` re-run → exit 1 `REFUSED: B0 writer/activation-route
  inventory` naming the writer, nothing written". Or stop the writer units first and keep exit 4. Do not reorder C8 in the code.

**N-2 MEDIUM (contract; carries REVIEW-D F-3, D-7). `verify` is a pre-Stage-5c, HALT-asserted check only, but Stage 12 relies on it.**
- Where: `E:1442-1478` (B0 at step 14), `E:1419-1420` (sources must be exactly `[halt_file]`), and `CONTRACT:1851`
  (8.8 Stage 12 restore "then re-runs Stage 5b Step 4 (`verify`)").
- On a production host after Stage 5c, `verify` exits 4 even with the writer stopped: an enabled `jarvis-state-writer.socket`
  (UnitFileState `enabled`) is itself a B0 finding. It also exits 4 if HALT has been released.
- Fix: a contract or Council decision. Either Stage 12 says verify runs only with HALT asserted and every JARVIS unit
  stopped and disabled/masked, or §4.8 drops the C8 re-run from `verify` and states how HALT-absent is treated. The WP-E
  README/runbook must state the limit. Not a WP-D code change unless the contract changes.

**N-3 LOW. Stale contract revision in an archived evidence record.**
- Where: `E:4` (docstring "revision 2.1"), `E:1503` (`"contract": "CONTRACT-B6-R1 r2.1 section 4"`), README "(CONTRACT-B6-R1
  r2.1 section 4", and the test docstrings.
- The code implements the r2.2 step 10/12 text, and the contract is now r2.3 (WP-D text unchanged since r2.2).
- Fix: change `E:1503` to `"CONTRACT-B6-R1 r2.3 section 4"` (and the docstring/README to match) **before** the LF hash is
  recorded in the review record. This changes the hash, so record the new value.

**N-4 LOW. The rollback-journal fixture does not prove "inventory unchanged".**
- Where: `TL:176-179` (`listing()` = uid, gid, mode, nlink per name) used at `TL:344-347`.
- Fix: in `listing()` add `st_ino`, `st_size` and the SHA-256 of every non-`-shm` entry (F12 rule). Also compare the
  anchor entries (RESTART_BLOCK, INSTALLED, manifest) by hash before and after.

**N-5 LOW. The D-T23 resume assertion is permissive.**
- Where: `TL:322-324` accepts either `ENROLLED ...` or `ALREADY ENROLLED (verified)` for every case.
- Fix: for `state == "S5"` require the last line `ALREADY ENROLLED (verified)` with the preceding line starting
  `ENROLLED installation_id=`. For S2/S3 require the last line `ENROLLED ...`. Optionally assert from the `verify` evidence
  that `children["13 verify daemon"]["sources"] == ["halt_file"]`, as the D-T11 end-state proof.

**N-6 LOW. The LR fixture can leak a root-owned `/b6r1-enroll-*` directory.**
- Where: `TL:119-148`. An exception after `mkdtemp(dir="/")` and before the `tree` fixture's `yield` (`TL:185-191`) skips
  `remove()`.
- Fix: wrap everything after `mkdtemp` in `try: ... except BaseException: shutil.rmtree(self.base, ignore_errors=True); raise`.

**N-7 LOW. Hermetic D-T12 does not check the named step.**
- Where: `T:840`. The contract says "exit 3 naming step and state".
- Fix: add the expected step label to `CRASHES` (for example `"8 intent"`, `"9 create db"`, `"10 p1"`, `"11 witness"`,
  `"12 active"`, `"13 verify"`) and assert `f"INTERRUPTED at step {step}"`.

**N-8 INFO. An ambiguous COMMIT error is mapped by a fresh state read.**
- If `COMMIT` raises but the commit is durable, the stage is `transaction` → S3 → exit 3. The resume then runs step 11
  without the step-10 post-COMMIT live check.
- This is the same exposure as the Council-accepted D-T23(b) kill. Disclose it; no change.

**N-9 INFO. Step 11 witness read-back mismatch.**
- Stage `read_back` (`E:991`) is mapped by state read (3 if S4). It is not a SQLite post-COMMIT live check, and the
  contract is silent, so it is acceptable.

**N-10 INFO. README wording.**
- "Until then `RESTART_BLOCK` has no service effect": the contract wording is "service enforcement stays UNVERIFIED"
  (W21, A17). Consider aligning.
- The beyond-P1 list dropped "B0 writer inventory" but keeps "stop adapter". Acceptable.

**N-11 INFO. The LR suite does not exercise the 4.1 loading checks.**
- `RootTree` patches `_load_helper` and `_require_app_acl_free` (`TL:145-146`).
- Those checks are proven only by the real A5/A8/A10 runs from `/srv/jarvis/app` and the A3 hash check. The A7 evidence
  should say this.

**N-12 INFO. Hermetic file not run on Linux.**
- The hermetic file has not run on Linux non-root (A28 optional). The L tests import `Host` from it.

## Summary

- Path: `D:\jarvis-work\b6r1\REVIEW-D2.md`
- Verdict: **PASS-WITH-FIXES**
- REVIEW-D F-1: FIXED (verified). REVIEW-D F-2: FIXED (verified). Steps 10/12: exact match to the Council D-1 text.
- BLOCKING: **none** in WP-D code.
- Must be settled by the contract/Council before the affected proof or runbook steps: N-1 (A27 expected exit), N-2
  (`verify` after Stage 5c and in Stage 12).
- Recommended before the LF hash is recorded: N-3. Test hardening: N-4..N-7.
- Still NOT RUN: all L/LR tests (D-T16/17/22/23/28-LR, sidecar facts). A7 on Clone A remains the proof gate.
