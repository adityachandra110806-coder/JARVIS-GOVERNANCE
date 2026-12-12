# RESULT-D: WP-D `b6r1/d-enroll`

## UPDATE 2026-12-11 (round 4): tip `c9d8d24` (contract r2.4; verify scope in README)

- **Commit:** `c9d8d2493695a8e501f634f74cd605d14e8fda14` on top of `0ecc137`. Nothing pushed or merged.
- **Current LF SHA-256 of `jarvis-safety-enroll` at `c9d8d24`:** `1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1`. This supersedes the round-3 value `557b2b17...` and every earlier one. The reviewed value goes in the review record.
- **Unchanged:** the helper (LF `c44a39ce...`) and `jarvis-death-check`.
- **Labels:** every contract label (evidence `"contract"` field, script docstring, README, test docstrings) now says **CONTRACT-B6-R1 r2.4**. One older citation stays on purpose: the `_open_wal` docstring still says "(r2.2, Council D-1)", which names where the step-10/12 text came from.
- **README `verify` paragraph:** describes `verify` per r2.4 section 4.8, followed by the Council sentence verbatim (COUNCIL-b6r1-verify-a27-r1 N-2): "Run `verify` before Stage 5c, with verified HALT asserted and all C8 (B0) conditions satisfied. After writer activation, use this check only in the authorized offline Stage 12 restore procedure."
- **Code:** unchanged apart from the labels; it already matches r2.4 section 4.8.
  - Missing or unverifiable HALT: C4 refusal, exit 1.
  - Missing manifest, or state S0 to S4: `NOT ENROLLED`, exit 1.
  - Unrecognized or unsafe state: exit 4.
  - S5: both step-13 probes plus all of step 14, including the full C8 inventory. HALT must be the sole halt source. A failure in step 13 or 14 exits 4; success prints `VERIFIED` and exits 0.
- **N-1 (A27 exit code):** no code change.
- **Tests (Windows):**
  - The round-4 change set passed: **411 passed, 32 skipped**. Log: `D:\jarvis-work\b6r1\pt\d\after5.txt`. Command: the same six files as round 3, run from `01-CORE-ENGINE` with `--basetemp ...\bt-after5`.
  - After the README edit, `tests/test_cp0708_enroll.py tests/platform/test_b6_test_binding_scope.py` gave **211 passed, 1 skipped**.
- **NOT RUN:** all Linux and Linux-root tests. They are the A7 Clone A gate.

---

## UPDATE 2026-12-11 (round 3): tip `0ecc137` (REVIEW-D2 N-3..N-7)

- **Commit:** `0ecc13794b524a50151af4b111564441fdf0ee4c` on top of `15cabe0`, with the Decision 47 / Council trailer. Nothing pushed or merged.
- **New LF SHA-256 of `jarvis-safety-enroll` at `0ecc137`:** `557b2b17332ea74bdb8ffa4da2f7f9e5980f4fe1947c264ac4ac6092c732303f`. This supersedes the `15cabe0` value (`0f669288...`) and the `e62e78f` value. The reviewed value still goes in the review record.
- **Helper and `jarvis-death-check`:** unchanged since `f2a1896`.
- **N-3:** the evidence `"contract"` field, the script docstring, the README and both test docstrings now cite CONTRACT-B6-R1 r2.3 section 4. This is the only change to the enroll script in this round.
- **N-4:** the Linux root rollback-journal fixture now compares store entries by uid, gid, mode, nlink, inode, size and SHA-256. `-shm` is compared by identity only (F12). The anchor files are compared by SHA-256 before and after.
- **N-5:** the Linux root D-T23 resume check is now case-specific.
  - At S5 the last line must be `ALREADY ENROLLED (verified)`, preceded by the `ENROLLED installation_id=... protocol=2 epoch=1` line.
  - At S2 and S3 the last line must be the `ENROLLED ...` line.
  - The `verify` evidence must show `children["13 verify daemon"]["sources"] == ["halt_file"]`.
- **N-6:** the Linux root fixture removes `/b6r1-enroll-*` if setup fails after `mkdtemp`.
- **N-7:** hermetic D-T12 asserts the exact last line `INTERRUPTED at step <step>; state <Sx>` for all 14 crash points.
- **N-1/N-2** (the A27 exit code; `verify` after Stage 5c) are with the Council (COUNCIL-b6r1-verify-a27-r1). No code change has been made for them.
- **Tests (Windows):**
  - Command, from `01-CORE-ENGINE`: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\d\bt-after4 tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_safety_layout_v2.py tests/platform/test_b6_test_binding_scope.py tests/test_cp0708_enroll.py tests/test_cp0708_enroll_linux.py`
  - Result: **411 passed, 32 skipped**, 0 failures. Log: `D:\jarvis-work\b6r1\pt\d\after4.txt`.
- **NOT RUN:** the Linux and Linux-root tests, including the hardened D-T23 and journal fixture. They remain the A7 Clone A gate.

---

## UPDATE 2026-12-11 (round 2): tip `15cabe0` (contract r2.2, review F-1/F-2 fixed)

- **Commits:** `e62e78f` (initial build) and `15cabe0` (this round). Full SHA `15cabe08b009dfc602fb63ca77c4e52503e49b4e`, branch `b6r1/d-enroll`. Nothing pushed or merged.
- **LF SHA-256 of `jarvis-safety-enroll` at `15cabe0`:** `0f6692882e1772e2fb2a679681969889df6c82c1f97ca46f042cae05b84a0883`. This supersedes the `e62e78f` value below. The reviewed value still belongs in the review record.
- **Helper and `jarvis-death-check`:** unchanged (`git diff f2a1896 15cabe0` on both is empty).
- **D-1 is resolved by contract.** Council APPROVED it (`COUNCIL-b6r1-d1-sidecar-r1-RULING.md`), and the contract is now r2.2.
  - Steps 10 and 12 now match the r2.2 exact text. The WAL pragma must return `("wal",)`. Then `SELECT count(*) FROM sqlite_master` runs once and its result is fetched: zero is required for P1, and step 12 imposes no predicate. Then come the pre-transaction `_trip_sidecars` and `_verify_open` checks, the transition, the post-COMMIT checks before close, the HALT and RESTART_BLOCK re-check (step 12 only), close in `finally`, and the read-back.
  - New no-op interruption points sit between the pragma and the read: `p1_after_wal_pragma` and `active_after_wal_pragma`.
- **F-1 (BLOCKING), fixed.** Any exception inside step 13 (either verify child, the KillSwitch, identity or binding) is now STOP, exit 4 (`post-commit live verification failed at step 13`). Only a crash *before* the verify children start (the `before_verify` point, D-T12) remains exit 3 at S5, because no verification has run yet. Test: `test_f1_step13_child_exception_is_stop[reader|daemon]` expects exit 4.
- **F-2 (BLOCKING), fixed.** In steps 10 and 12, these are now STOP, exit 4:
  - a read-back mismatch reported by the child after COMMIT (stage `post_commit_read_back`);
  - a mismatch in the `_transition` return value (stage `post_commit_check`).
  A child that is killed, or whose result is lost, reports no stage and is still mapped by a fresh state read (exit 3, contract 4.7 child-interruption rule). This is consistent with D-T23: a SIGKILL after COMMIT gives exit 3 at S3/S5. Test: `test_f2_post_commit_read_back_mismatch_is_stop[10 p1|12 active]` expects exit 4.
- **D-T23 (LR) extended per r2.2 / Council D-1 proof conditions.** Each case records the state and store inventory. Each then requires the same commit to give exit 0, `verify` to give `VERIFIED`, and HALT and RESTART_BLOCK to be verified flags. The rollback-journal fixture still gives exit 4 with the inventory unchanged.

  | Case | SIGKILL point | Expected |
  |---|---|---|
  | (a0) | `p1_after_wal_pragma`: after the successful WAL pragma, before the schema read | exit 3 at S2 |
  | (a) | `p1_after_wal`: after the schema read | exit 3 at S2 |
  | (b) | `p1_after_commit`: after the P1 COMMIT | exit 3 at S3 |
  | (c) | `active_after_commit`: after the ACTIVE COMMIT | exit 3 at S5 |

  **NOT RUN** (no Linux here). This is A7 on Clone A, with `-s`, per r2.2.
- **Hermetic D-T12** adds `p1_after_wal_pragma_before_read` (exit 3 at S2) and `active_after_wal_pragma_before_read` (exit 3 at S4), each resuming to the D-T11 end state.
- **Tests (Windows, Python 3.12).** From `D:\jarvis-work\b6r1\d\01-CORE-ENGINE`, with TMP and TEMP set to `D:\jarvis-work\b6r1\pt\d`.
  - Command: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\d\bt-after3 tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_safety_layout_v2.py tests/platform/test_b6_test_binding_scope.py tests/test_cp0708_enroll.py tests/test_cp0708_enroll_linux.py`
  - Result: **411 passed, 32 skipped**, 0 failures. Log: `D:\jarvis-work\b6r1\pt\d\after3.txt`.
  - Breakdown: the existing four files are unchanged at 211 passed and 30 skipped. `test_cp0708_enroll.py` gives 200 passed and 1 skipped (the symlink case). The Linux file skips as a module.
- **F-3, documentation for WP-E (not changed in code).**
  - `verify` re-runs the B0 inventory in step 14, so it exits 4 on a correctly enrolled host once any jarvis-state or jarvis process or JARVIS unit is active. That includes enabling or starting `jarvis-state-writer.socket` in Stage 5c.
  - Verify child #1 also requires `sources == [halt_file]`, so `verify` exits 4 after any HALT release, including on Clone B in V9.
  - `verify` is therefore a **pre-Stage-5c, HALT-asserted check only**. Stage 5b Step 4 must run it before Stage 5c, as A13 does. WP-E's runbook and README text should say this.
  - If the owner wants `verify` usable after 5c, the contract must drop B0 from 4.8 and say how HALT-absent should be treated. That is a contract change, not a builder choice.
- **Still open:**
  - an independent re-review of the r2.2 delta and the tests (REVIEW-D was partial: tests, README and deviations D-2..D-14 were not reached);
  - the integrated-commit review before the Clone A proof;
  - all L and LR tests (NOT RUN).

---

## Round 1 report (commit `e62e78f`; kept for the record; D-1 below is now settled by r2.2)

- **Commit:** `e62e78f` on branch `b6r1/d-enroll` (one commit). Base: `b6r1/a-layout-v2` at `f2a1896` (WP-A, on `m1/host-pins` `45430f1`).
- **Worktree:** `D:\jarvis-work\b6r1\d`. Nothing pushed, nothing merged, master untouched.
- **LF SHA-256 of `deploy/cp0708/jarvis-safety-enroll` at `e62e78f`** (from `git show`): `8896f58ab1deb2bf9509a02c45b467237907d71212cc5bb4d74e948fc96ebd26`. This value is for review only. The reviewed value goes into the review record after the independent review (Stage 5b Step 0).
- **Helper** `deploy/cp0708/jarvis-safety-maintenance` at `e62e78f`: LF SHA-256 `c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552` (unchanged).
- **`jarvis-death-check`:** unchanged. LF SHA-256 `538425ce...0994883`, the same as at `45430f1`.
- `git diff --stat f2a1896 e62e78f` lists 4 files: README.md (+41 −5), `jarvis-safety-enroll` (new, 1723 lines), `tests/test_cp0708_enroll.py` (new), `tests/test_cp0708_enroll_linux.py` (new).
- No `core/`, `security/` or `infrastructure/` file changed.

## STOP-worthy item first: deviation D-1 (contract 4.7 resolution rule)

**Fact.** On a new store, SQLite does not create `-wal`/`-shm` at `PRAGMA journal_mode=WAL`. It creates them at the first read after the switch.

**Evidence.** A probe on Windows (SQLite 3.49.1, scripts `D:\jarvis-work\b6r1\pt\d\probe.py` and `probe2.py`) gave this sequence:
1. On a 0-byte DB: `connect` → `trusted_schema` → `journal_mode=WAL` returns `('wal',)`, and the directory holds only `x.db`.
2. A `PRAGMA journal_mode` query still leaves only `x.db`.
3. `SELECT count(*) FROM sqlite_master` creates both `x.db-wal` and `x.db-shm`.
4. On reopen of a DB that is already WAL, `journal_mode=WAL` creates both sidecars.

**Consequence if built literally.** Step 10's pre-transaction live check, `safety._trip_sidecars(current, directory, {})`, stats both sidecars. It would raise `FileNotFoundError` on every fresh enrollment. The happy path could never pass. This logic is in SQLite's pager and is VFS-independent, so the same is expected on Linux.

**What I built.** `_open_wal()` runs `PRAGMA journal_mode=WAL`, which must return `wal`. It then runs one read, `SELECT count(*) FROM sqlite_master`, which must be 0 for P1. Only then do `_trip_sidecars` and `_verify_open` run, exactly as specified. Step 12 uses the same function. No check is weakened, skipped or relaxed: the specified live checks now run against real, newly opened sidecar descriptors. There is no post-close-only fallback.

**Contract position.** 4.7 says that if a live check "as specified cannot pass ... the build STOPS and the contract is revised and re-reviewed". The extra statement is a change to the specified step sequence, so **the contract text for 4.6 steps 10/12 needs that revision and re-review before stacking and the VM proof.**

**Clone evidence.** The LR test `test_sidecar_facts_after_wal_switch` records the clone's behaviour for A7: sidecars after the switch, and their owner and mode, which must be jarvis-state:jarvis-state 0660 nlink 1.

## Built vs contract

| Contract item | Status |
|---|---|
| 4.1 file, shebang `#!/usr/bin/python3 -I`, LF; commands prepare/commit/verify only; no env var read; `--db` removed | done. Git mode is 100644, like the other cp0708 files (see D-14). |
| 4.1 loading order before any core import: root → realpath(sys.executable) and `/usr/bin/systemctl` ancestors/files → script, sibling helper and app ancestors (root, not g/o-w, regular, nlink 1) → helper read through one `O_NOFOLLOW` fd, SHA-256 == `HELPER_SHA256` → `exec(compile(raw, path), {"__name__":"_cp0708_installed","__file__":path})` → `refuse_posix_acl` on the 8 fds | done (`_check_load_paths`, `_read_helper`, `_exec_helper`, `_require_app_acl_free`). Additions: the script must sit at `/srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll`, and `sys.flags.isolated` must be 1. |
| 4.2 resuid/resgid (0,0,0); Linux only; non-blocking flock on a dup of the pinned `/etc/jarvis` fd, held for the whole run; `fcntl` imported lazily | done. The lock is taken right after the helper load (D-2). |
| 4.3 exits 0-4 and the "nothing written" definition (F12) | done. Unexpected errors: exit 1 during checks, 3/4 by fresh state read during steps, 4 anywhere else. |
| 4.4 C1-C10: accounts from `/etc/passwd` + `/etc/group` cross-checked with pwd/grp; HALT verified (never created); `/srv/jarvis/state` `<daemon>:jarvis-stateread 0710` with root ancestors; strict env file; C7 lstat of 10 default names; C8 B0 (processes with uid of all 4 kinds or store gid in Gid/Groups, own children excluded; the 12 units' ActiveState/UnitFileState with `static` only for units without an Install section; halt-alert instances; crontabs, linger, at jobs; the interlock libexec/record files and `10-cp0708-interlock.conf` drop-ins in the 3 unit dirs); C9 `suid_dumpable != 1`, `ptrace_scope >= 1` (missing → 1); C10 machine-id | done |
| 4.5 prepare: P0/Pa/Pb/other; store pin `writable_group=G, SELF_BIND, store_mode=binding.STORE_MODE_V2`; steps 1-5 (`assert_flag` RESTART_BLOCK; `binding.manifest_bytes(protocol=2, ...)`; print manifest bytes, sha, id, host_key, utc, canonical INTENT and its sha **before** publishing; `Directory.publish` with an absence `before_replace`; `load_binding` re-check) | done. A leftover manifest temp file gives exit 4. A failed step gives exit 3 (P0/Pa/Pb) or 4. |
| 4.6 commit attestation checks; INTENT rebuild and `--intent-sha256`; S0-S5 exact (INSTALLED == INTENT in S1-S5; S2 includes the optional daemon sidecars and `_probe_empty`); the S0 `classify` == N gate; steps 8-15; B0 re-run before steps 10, 11, 12 and 13, and at 14 | done |
| step 10/12 live checks before BEGIN and after COMMIT (before close); a post-commit check failure gives 4; step 12 re-checks HALT and RESTART_BLOCK before connecting and after the commit ("HALT changed during enrollment" gives 4) | done, plus D-1 |
| step 13 child #1 (fresh `KillSwitch(_defer_status=True)`: sources `[halt_file]`, binding verified, `restart_block PRESENT`, `os_enforced`; store, DB, witness and live sidecars writable) and child #2 (reader: `load_binding`, `require_reader`, stat succeeds and opens are EACCES for store/DB/witness/sidecars, nothing writable, HALT present, anchor not writable) | done. A failed assertion gives 4. A child crash gives 3 (state S5, resumable). |
| step 14 final inventory (exact store set, `helper.inventory`, HALT identity and SHA unchanged, INSTALLED == INTENT, RESTART_BLOCK and manifest unchanged, B0) | done. Any failure gives 4. |
| step 15 evidence: one JSON line on stdout (inputs incl. the custody and custodian-confirmation hashes and the authorization; `"acknowledgement":"operator-attested"`, `"custody":"attested-not-verified"`; hashes; inventory; HALT; every B0 run; step UTC times; Python and sqlite versions; SHA-256 of script, helper, `core/safety.py`, `core/safety_binding.py`; `suid_dumpable`; `ptrace_scope`; child results), then the exact `ENROLLED ...` line | done. No on-host file is written. |
| 4.7 `_as_daemon` (pipe, fork, `closerange` around the write fd, `setgroups` `[G]` or `[reader_gid, stateread_gid]`, setresgid, setresuid, `chdir("/")`, CapInh == 0, require_daemon/require_reader, JSON, `os._exit`; the parent maps failures by a fresh state read), `_connect_verified` (`{}` at the open boundary, close on error), `_probe_empty` (ro / ro&immutable, `query_only`, inventory identity re-check); connections closed in `finally` | done |
| 4.8 verify (read-only; S5 → 13 + 14 → `VERIFIED`; S0-S4 → exit 1 `NOT ENROLLED (state Sx)`; other → 4) | done (D-6, D-7) |
| W21 / R-17 / D-T27: interlock refusal in C8(d); death-check unchanged; README "Layout v2 incompatibility" paragraph | done |
| README "Ceremony gates" paragraph | done. The LF hash note points to the review record. |

## Deviations and why (all fail closed; reviewer please confirm)

- **D-1.** The WAL-open read. See the section above. **Needs the contract revision and re-review.**
- **D-2.** The order is: root → usage → helper load → ACL → anchor lock → C3...
  - Why: the lock needs the kernel `pin_directory`, which exists only after the helper load (C1 and C2 cannot both come first).
  - Nothing is written before the lock.
- **D-3.** The root check runs before argument parsing. A non-root caller always gets exit 1 `must run as root`, including for bad usage.
- **D-4.** Strengthening checks:
  - The script must sit at the fixed app path and run under `-I`.
  - Accounts: duplicate passwd or group names refuse, as do NIS `+`/`-` lines and other accounts sharing the daemon or reader uid. The store gid must name exactly one group, and `jarvis-stateread` must not be the store group.
  - Env file: any non-comment line that mentions `JARVIS_DATA`/`JARVIS_STATE` and is not exactly the default line refuses. This includes `JARVIS_DATA_X=...`, quotes, `export` and trailing space. A backslash line continuation also refuses.
  - `suid_dumpable` that is unreadable or not an integer refuses.
  - A duplicated `--option` is a usage error.
- **D-5.** Argparse requirements:
  - Required by argparse (exit 2 if missing or malformed): `--manifest-sha256`, `--intent-utc`, `--intent-sha256`.
  - Optional in argparse but required by the 4.6 checks (exit 1, as D-T8 requires): `--custody-sha256`, `--continuous-custody-confirmed`, `--no-prior-install`, `--custodian-confirmation-sha256`, `--authorization`.
  - Hex values must be 64 **lowercase** hex characters.
- **D-6.** `verify` has no `--intent-utc`, so it cannot rebuild INTENT. Instead it accepts INSTALLED only if INSTALLED is canonical with the exact INTENT fields: `event` INTENT, `operation` P1, this `installation_id`, this machine-id, this manifest digest, and a well-formed utc. Anything else gives state X (exit 4).
- **D-7.** `verify` runs C3, C4, C6, C7 and C10, plus manifest checks. Its step 14 includes the B0 re-run, because the contract says "14 (read-only parts)" and all of 14 is read-only. **As a result, `verify` exits 4 while any jarvis-state or jarvis process or JARVIS unit is active, for example after Stage 5c starts the writer.** See the WP-E notes.
- **D-8.** If S5 held at entry, the output is the evidence line, then the `ENROLLED ...` line, then the final line `ALREADY ENROLLED (verified)`.
- **D-9.** The child error JSON carries a truncated `detail` string next to `error` and `stage`, for diagnostics.
- **D-10.** At S0, a `classify` result other than N gives exit 1 (the R13 precondition; nothing written). An unrecognized state gives 4. After a step, a state other than the expected next one gives 4.
- **D-11.** Seams added beyond the contract list:
  - `_check_load_paths`, `_require_protected`, `_read_helper`, `_exec_helper`, `_check_state_dir`.
  - `_interruption_point(point)`, a no-op in production. It names the D-T12/D-T23 crash points: `p1_before_wal`, `p1_after_wal`, `p1_before_commit`, `p1_after_commit`, `witness_after_stage`, `active_before_commit`, `active_after_commit`, `after_intent`, `after_db_create`, `after_active`, `before_verify`, `prepare_after_restart_block`.
  - Path constants that the tests patch.
  - `_writer_inventory(proc_root, systemctl, spool_root, *, accounts, exclude, lstat)`.
- **D-12.** In the PASS criterion "`canonical(` only for RESTART_BLOCK and INTENT", the evidence line and the child results use a local `json.dumps` (compact, ASCII), not `binding.canonical`.
- **D-13 (tests only).** On Windows the emulation makes `os.fsync` of an `O_RDONLY` fd succeed, as it does on Linux. The helper's `assert_flag` does this, and Windows returns EBADF.
- **D-14.** Git mode is 100644 for consistency with the cp0708 drafts. The command always runs as `python3 -I <path>`. Stage 3 or WP-E may set 0755 on install.
- **D-T12 emulation notes.**
  - "sidecars left": the crash hook leaks one extra SQLite connection, so the child's close leaves `-wal`/`-shm` on disk, as a kill would.
  - `witness_before_replace`: `replace` is patched to raise once for the witness.
  - Real SIGKILL cases are D-T23 (LR).
- **Partial/owner states on Windows.** Partial or wrong-owner states (RESTART_BLOCK or INSTALLED 0600, DB root:root 0600, HALT 0666) are tested on Windows through a policy-emulating test directory. The real owner and mode refusals are proven only by LR and on the VM (F10).

## Files
- `01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` (new; root-executed, safety-critical, not on the ScopeGuard list per Council Q6)
- `01-CORE-ENGINE/deploy/cp0708/README.md`
- `01-CORE-ENGINE/tests/test_cp0708_enroll.py` (new, hermetic)
- `01-CORE-ENGINE/tests/test_cp0708_enroll_linux.py` (new, L/LR)

## Tests

All runs used Windows 11 and Python 3.12. They ran from `D:\jarvis-work\b6r1\d\01-CORE-ENGINE` with `TMP`/`TEMP` set to `D:\jarvis-work\b6r1\pt\d`.

**Before** (at `f2a1896`, the WP-A commit):
- Command: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\d\bt-before tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_safety_layout_v2.py tests/platform/test_b6_test_binding_scope.py`
- Result: **211 passed, 30 skipped**. Log: `D:\jarvis-work\b6r1\pt\d\before.txt`.

**After** (committed state `e62e78f`, clean tree):
- Command: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\d\bt-after2 tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_safety_layout_v2.py tests/platform/test_b6_test_binding_scope.py tests/test_cp0708_enroll.py tests/test_cp0708_enroll_linux.py tests/platform/deploy/test_wsl_deploy_w8_w9.py tests/test_deploy_runbook_sync.py`
- Result: **454 passed, 33 skipped**, no failures. Log: `D:\jarvis-work\b6r1\pt\d\after2.txt`.
- The 4 "before" files are unchanged at 211 passed and 30 skipped. The added deploy/runbook files gave 49 passed and 1 skipped; they were not in the before run.

**Final new file** (`e62e78f`):
- Command: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\d\bt-7 tests/test_cp0708_enroll.py`
- Result: **194 passed, 1 skipped**. The skip is D-T3 `state_default_symlink`: no symlink privilege on this Windows account.
- `tests/test_cp0708_enroll_linux.py` skips as a whole module off Linux.

Coverage map (hermetic, W):
- D-T1/T2: 5 uid/gid cases plus a missing `getresuid`.
- D-T3: 13 cases.
- D-T4: HALT absent, plus HALT with a wrong policy.
- D-T5: own, other, 0600 partial, empty partial.
- D-T6 and D-T7, plus a prepare crash resuming from Pa.
- D-T8: 13 cases, plus a 200-character authorization accepted.
- D-T9: 34 findings × prepare/commit = 68, plus a clean pass, an unlistable `/proc`, a systemctl failure and own-child exclusion.
- D-T10: 9 cases.
- D-T11: happy path and re-run.
- D-T12: all 12 crash points, each giving exit 3 with the named state, HALT present, fresh worker 78, then resume to the D-T11 end state.
- D-T13: 14 cases. The manifest cases give exit 1; the rest give exit 4 with no file changed.
- D-T14: grep.
- D-T15: write spies, fd-count spy and AST.
- D-T18: 13 usage cases.
- D-T19: signatures plus kernel LF hashes.
- D-T20: pinned hash; a modified helper gives exit 1 and is never executed; the exec name is `_cp0708_installed`.
- D-T21: verify.
- D-T24: 8 cases.
- D-T25: 10 cases plus the owner check.
- D-T26: evidence content.
- D-T27: death-check on layout v2 refuses (`consume_marker` raises BindingError, `main()` goes to `block_and_alert` and returns 1, `write_clean_marker` raises). A protocol-1 control passes. File is byte-identical. README present.
- D-T28 emulated: a reader able to read gives exit 4; a lost daemon store write gives exit 4; live sidecars are checked by both children.
- Additional cases:
  - a post-commit sidecar check failure gives exit 4;
  - a pre-transaction check failure gives exit 3 (S2);
  - a HALT re-check failing after the ACTIVE commit gives exit 4;
  - a B0 finding before a child step gives exit 3;
  - a HALT that is removed or rewritten after the verify children gives exit 4.

**NOT RUN (Linux; must run on clone A per 7.2 A7, or on clean Linux):**
- **L (non-root):**
  - `test_cp0708_enroll_linux.py::test_d_t16_real_as_daemon_without_privilege`
  - `::test_d_t22_anchor_lock_held_refuses` (also runs as root)
  - the hermetic file on Linux non-root, which includes the `_env_file` owner refusal in `test_d_t25_env_file_owner_checked` and D-T3 `state_default_symlink`
- **LR (root, disposable clone only):**
  - `::test_d_t17_real_child_identity`
  - `::test_sidecar_facts_after_wal_switch` (the 4.7 UNVERIFIED items and the D-1 evidence)
  - `::test_real_enrollment_verify_and_access` (D-T28 LR, A11 listing)
  - `::test_d_t23_real_sigkill_resume[p1_after_wal|p1_after_commit|active_after_commit]`
  - `::test_d_t23_hot_journal_stops`
- **LR requirements.** These tests build `/b6r1-enroll-<rand>/` (root 0755, removed afterwards). They patch `binding.ANCHOR` to its `etc-jarvis` and never touch `/etc/jarvis`. They need the Stage 2 accounts (`jarvis-state`, `jarvis`, `jarvis-stateread`), `ptrace_scope >= 1`, and a host with no JARVIS processes or units (they use the real B0, `/proc/sys` and machine-id).
- **Suggested A7 command:** `PYTHONPATH=/srv/jarvis/prooftools/site /srv/jarvis/venv/bin/python -B -m pytest -p no:cacheprovider -q -s tests/test_cp0708_enroll_linux.py`. Use `-s` so the printed A7 facts are recorded.
- **Full suite:** not run on Windows or Linux (memory limit; affected tests only).
- **Why nothing ran here:** there is no Linux on this host. WSL2 cannot start: virtualization is off (see RESULT-A).

## Notes for WP-E (runbook Stage 5b is WP-E's text, section 8.3)
1. Stage 5b Step 0 compares `sha256sum` of `jarvis-safety-enroll` with the reviewed LF value. At `e62e78f` it is `8896f58a...96ebd26`, but it will change if D-1 is revised. Use the value in the review record, not this one.
2. Output format, for runbook wording:
   - `prepare` prints `manifest_bytes=...`, `manifest_sha256=`, `installation_id=`, `host_key=`, `utc=`, `intent=`, `intent_sha256=`, then `PREPARED` and a `next:` block with the full commit argument template.
   - `commit` prints one evidence JSON line, then `ENROLLED installation_id=... protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT`. On a re-run it adds a final `ALREADY ENROLLED (verified)`.
   - `verify` prints an evidence JSON line, then `VERIFIED`.
   - Refusals are `REFUSED: ...`, `NOT ENROLLED (...)` (exit 1), `INTERRUPTED at step N <name>; state Sx` (exit 3; detail on stderr) and `STOP: ...` (exit 4). Everything goes to stdout except the Interrupted detail.
3. **`verify` refuses (exit 4) once any jarvis-state or jarvis process or JARVIS unit is active (D-7).** Run Stage 5b Step 4 (`verify`) before Stage 5c starts the writer, as A13 does. Do not use `verify` as a post-5c health check unless the contract is amended to drop B0 from verify.
4. The command refuses if `/etc/jarvis/jarvis.env` exists with anything but exact default lines mentioning `JARVIS_DATA`/`JARVIS_STATE` (D-4). Stage 5's template must use exactly `JARVIS_DATA=/srv/jarvis/data` and `JARVIS_STATE=/srv/jarvis/state` (no quotes, no `export`, no trailing space), and the file must be root:root 0644.
5. Lines that are commented out with `#`/`;` are ignored, but any active line containing `JARVIS_DATA` or `JARVIS_STATE`, such as `JARVIS_DATA_FOO`, refuses.
6. Stage 1 and Stage 2 are expected to give: `/srv/jarvis/state` `jarvis-state:jarvis-stateread 0710` with root-owned, non-g/o-writable ancestors; the store `root:jarvis-state 1771`; HALT `root:root 0644` nlink 1; `ptrace_scope >= 1`; `suid_dumpable != 1`; and `/etc/machine-id` as 32 lowercase hex.
7. Do not install any cp0708 interlock file or drop-in before enrollment: the command refuses (README "Layout v2 incompatibility").
8. The command must be run as `sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll ...`. It refuses from any other path or without `-I`.
