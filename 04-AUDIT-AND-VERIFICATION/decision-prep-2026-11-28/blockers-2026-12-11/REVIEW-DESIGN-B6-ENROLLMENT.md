# REVIEW: DESIGN-B6-ENROLLMENT.md (`jarvis-safety-enroll`, P1 fresh host)

Reviewer: independent read-only Opus design reviewer (did not write the design). 2026-12-11.
Scope: `D:\jarvis-work\blockers\DESIGN-B6-ENROLLMENT.md` checked against worktree `D:\jarvis-work\m1\nproc`
(branch `m1/nproc-linux-fix`; HEAD is now `2be407b`, two commits past the design's `5eeaab0`; `git diff 5eeaab0 HEAD`
touches only `jarvis_platform/tools/containment.py` and two containment tests, so no file under review changed),
the runbook Stage 5b, and Owner Decisions 18, 20, 21, 22, 47.
Nothing was run except read-only `git`, `Get-FileHash` and a Python hash check. No repo, git, or VM writes were made.
Paths below are relative to `01-CORE-ENGINE/` unless they start with `02-DOCUMENTATION/`.

## VERDICT: PASS-WITH-FIXES

The design is sound in shape. It is root-only, keeps HALT, adds no protected-file change, writes only through the
helper and kernel primitives, uses a jarvis-uid child with `require_daemon()`, and refuses on any existing state. Its
code citations are almost all correct. **Two BLOCKING defects must be fixed in the design before building**:
- the crash/resume model around step 10 and the new `_connect_verified` does not match how SQLite and the kernel
  actually behave (finding 1);
- the VM proof's PASS criteria require moving HALT aside, which Decision 47 does not authorize (finding 2).

There are also several SHOULD-FIX items. None of them weakens a check. The verdict is PASS only once findings 1 and 2
are folded in.

---

## 1. Factual-claim spot check (48 claims checked)

**Correct (cited line ranges confirmed):**
- `safety_binding.py`: :18-26, :35-37, :49-59, :74-98, :257-369, :270-271, :309-312, :350-369, :372-409, :374-375,
  :385-395, :390-392, :412-419, :422-490, :437-439, :441-455, :461-463, :475-490, :493-501, :504-523, :509-520.
- `safety.py`: :30-49, :112-141, :144-167, :158-159, :163, :170-182, :185-192, :195-207, :210-235, :238-276, :251-252,
  :279-292, :281-284, :295-316, :319-536, :347-354, :375-391, :392-401, :463-476.
- `bootstrap.py`: :214-218, :221-224, :228-231, :261-267, :283-394, :285-286, :357-358, :365-369, :433, :434.
- `scope_guard.py`: :67-103, :72, :73, :76, :84. `deploy/cp0708/*` is indeed absent.
- `protected_state_registry.py:243-251`.
- Helper: :16-39, :48-53, :56-77, :84-104, :107-137, :140-159, :162-201 / :162-177, :189, :204-215, :208-210, :218-226,
  :218-243, :220, :251-323, :257-258, :260, :264-266, :286, :299-309, :326-335.
- `jarvis-death-check`: :24-40, :28-33, :71-109, :74-76, :112-124, :147-163. `jarvis-restart-block-check`: :11-27.
- Worker: `_cp0708_service_worker.py` :18-58, :37-40, :61-70, :73-79, :82-105, :108-137, :152-157, :165-181.
- Users of `enroll_runtime`: all six cited line pairs are correct.
- `test_b6_test_binding_scope.py:86-111`; `test_deploy_runbook_sync.py:44-49`; `test_cp0708_interlock.py`
  Linux-only tests in :370-489.
- Runbook: :83-99, :86, :143-149, :153-157, :184-191, :540-709, :542-548, :635-638, :643, :677-680, :687-704, :742-746.
- README: :3-5, :90-116, :104-116, :111-115, :127-130.
- T19 signatures match the code exactly.
- 0.4: `binding_report` (safety.py:463-476) does not read the DB or the witness.
- VM step 14's doubled blocker string matches: the latch from `status()` at bootstrap.py:262, plus HALT again at
  safety.py:366-367 and :396-397.
- F1 (marked UNVERIFIED) agrees with SQLite `os_unix.c`. `robustFchown` gives new WAL/SHM files the DB owner only when
  euid==0, so root-opened sidecars would be root-owned and refused by `db_inventory` (safety_binding.py:480).

**Wrong or misleading:**
1. "HEAD `5eeaab0`" is stale. HEAD is now `2be407b`, with no relevant diff (NIT, see N1).
2. Helper SHA-256 `90A47BE6...FF479B42` is the hash of the **CRLF Windows checkout** (`git ls-files --eol` shows
   `i/lf w/crlf`). The LF bytes as stored in git, which is what `git archive` deploys, hash to
   **`c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552`**. T20 says "LF-normalized as stored in git"
   but pins the CRLF value (finding 6).
3. "`_connect_verified` ... in the same order as `safety._open_db` :145-163". It is not the same: `_open_db` passes `{}`
   as the sidecar map at the open boundary (safety.py:155), while the design passes the `db_inventory` sidecars
   (finding 1).
4. "`_connect_verified` is the only new SQLite-open code". It is not: the S2 detection read ("`sqlite_master` empty
   and `user_version` 0, read in the child, `mode=ro`", 2.6) is a second, unverified open path (finding 3).
5. "`test_maintenance_boundaries_keep_fresh_process_halted[P1]` already proves this for each boundary [S0-S4]"
   (2.6). It proves the post-P1, post-witness and ACTIVE boundaries (test_cp0708_maintenance.py:258-279). It does not
   cover S1 (store empty) or S2 (empty DB). Those also halt (no DB means `FAIL_CLOSED`, plus HALT), but they are not
   "already proved" (NIT).
6. "`tests/test_cp0708_maintenance.py` | 14 tests". The file has 12 test functions (:55, 104, 128, 163, 183, 205,
   215, 231, 287, 297, 309, 318) before parametrization (NIT).
7. 7.1 risk 3, "kernel marks the post-setuid child non-dumpable (`suid_dumpable` = 0)", is incomplete. On an euid
   change, `commit_creds` sets dumpable to the value of `fs.suid_dumpable`. Values 0 and 2 (2 is the Ubuntu default
   with apport) both deny an unprivileged ptrace. Only 1 is unsafe (finding 9).
8. "loads the helper ... the same way `jarvis-death-check:24-40` does" is approximate. The death-check verifies
   `/usr/local/libexec/...` only when it runs as `__main__`. When it is not `__main__` it loads the sibling helper with
   no check at all (:25-26). The enroll design is stricter than this, which is fine, but it is not "the same way" (NIT).

---

## 2. Findings

### F1 - BLOCKING - Step-10 crash/resume and `_connect_verified` do not match real SQLite/kernel behaviour

**Evidence.**
- (a) The child error path is "write `{"error":...}`, `os._exit(1)`" (2.6), with no `conn.close()`. After
  `PRAGMA journal_mode=WAL` and any read or write, SQLite keeps `-wal` and `-shm` on disk until the last connection
  closes cleanly. A SIGKILL leaves them too. `_transition` rolls back but does not close (helper :319-322).
- (b) On a zero-byte DB, switching to WAL writes page 1 (file-format bytes 18/19) before P1. So a crash "inside 10
  before COMMIT" leaves a non-empty, WAL-mode DB with an empty schema, plus jarvis-owned `-wal`/`-shm`.
- (c) The S2 row requires "S1 + DB only". `-wal`/`-shm` are not named in S2, and "a store entry not named in the
  table" falls to exit 4 STOP. So the T11 case `inside_p1_before_commit` ("re-run gives exit 0") cannot pass on real
  Linux.
- (d) Even when resume is attempted (S2 widened, or S4 with sidecars left by a killed P1/ACTIVE child),
  `_connect_verified` calls `_verify_open(current, directory, info, sidecars, before)` immediately after
  `sqlite3.connect`. For each sidecar, `_verify_open` requires a newly opened fd with the sidecar's identity
  (safety.py:177-181, :195-207). SQLite has not opened the WAL yet at that point, so this raises `BindingError` on
  every resume where sidecars exist. The kernel avoids this by passing `{}` at the open boundary (safety.py:155) and
  checking sidecars only after the first statement (safety.py:255-256).
- (e) The hermetic tests cannot catch either problem: `emulate()` replaces `verify_sqlite_descriptor` with a no-op
  and `_sqlite_descriptor_identities` with `dict` (`_cp0708_service_worker.py:78-79`), and T11 injects in-process
  exceptions rather than kills.

**Fix to the design.**
1. `_connect_verified`: pass `{}` at the open boundary, exactly as safety.py:155 does. After the
   `PRAGMA journal_mode=WAL` and the transaction, validate with
   `sc = safety._trip_sidecars(current, directory, sidecars)` and `safety._verify_open(current, directory, info, sc, before)`,
   as the design already does after `_transition`. Also correct the "same order as `_open_db`" sentence.
2. The child closes its connection in a `finally` before `os._exit`. This is not relied on for safety; it only reduces
   leftover sidecars.
3. Redefine S2 as follows. INSTALLED == INTENT. The DB is root:gid 0660 nlink 1. Optional `-wal` and `-shm` are
   jarvis:gid 0660, and `-shm` without `-wal` is not allowed. No `-journal`, no witness, no other entry. Read through
   the identity-verified open of finding 3: `sqlite_master` is empty and `user_version` is 0. The journal mode may be
   `delete` or `wal`; the file size may be 0 or a page. Any `-journal` (a hot rollback journal from a crash during the
   WAL-header write) means STOP.
4. Add T11 cases `inside_p1_after_wal_switch_sidecars_left` and `active_crash_sidecars_left`. Add a Linux-root test
   T23 (VM/CI-root, like T17): a real `_as_daemon` whose `fn` sends itself SIGKILL (a) after the WAL switch, (b) after
   the P1 COMMIT before close, and (c) after the ACTIVE COMMIT before close. Each must then resume to exit 0 with the
   T10 end state. Add the same three kills to the VM proof (run as T23 on the clone).
5. State in 2.6 that the S-table is evaluated from real Linux behaviour, and that in-process exception injection is
   only a necessary test.

### F2 - BLOCKING - The VM proof (step 7) moves HALT aside, and B5 makes every step mandatory

**Evidence.** In 4.2 step 7, `sudo mv /etc/jarvis/HALT /root/HALT.held`. B5 requires "every listed exit code and
line". Decision 47 says: "NOT authorized: ... removing HALT". The design itself calls skipping it "the conservative
reading" (Q3), but the PASS criteria still require the step.

**Fix.** Delete step 7. Prove the real-Linux HALT-absent refusal without removing anything: split the Stage 2 block
on the clone so that `/etc/jarvis` and the store exist but `touch /etc/jarvis/HALT` has not yet run. Run `prepare`
there and expect exit 1 `HALT absent or unverifiable`. Check that nothing was created (`ls -la /etc/jarvis
/srv/jarvis/safety`, and no RESTART_BLOCK). Then finish Stage 2. Update B5/V8 to match. Remove Q3, or reword it as
"resolved: no HALT removal in any proof".

### F3 - SHOULD-FIX - The S2 detection read is an unspecified, unverified SQLite open

**Evidence.** 2.6 S2 says "read in the child, `mode=ro`". `_read_db` cannot be used, because `_snapshot` refuses an
empty schema (safety.py:120-124). V2 itself says "any new open ... path not built from binding/helper primitives is a
FAIL".

**Fix.** Specify `_probe_empty(current, directory)` in the child:
- `info, sidecars = current.db_inventory(directory)`;
- `before = safety._sqlite_descriptor_identities()`;
- connect with `mode=ro` when `sidecars` is non-empty, or `mode=ro&immutable=1` when there are none (the kernel rule
  at safety.py:150);
- `safety._verify_open(current, directory, info, {}, before)`, then `PRAGMA trusted_schema=OFF` and
  `PRAGMA query_only=ON`;
- require `SELECT count(*) FROM sqlite_master` to be 0 and `PRAGMA user_version` to be 0;
- re-run `db_inventory` and require identities unchanged.

List it next to `_connect_verified` as the second new open.

### F4 - SHOULD-FIX - Partial-flag and partial-create crash windows are not in the state tables

**Evidence.**
- `assert_flag` creates with `O_EXCL` and mode 0600, writes, then `set_policy(0,0,0o644)` and fsyncs (helper
  :61-69). A crash between create and chmod/write leaves `RESTART_BLOCK` or `INSTALLED` as root:root 0600 (or 0644
  and short after a power loss).
- Step 9 does the same for the DB: created root:root 0600, then `set_policy` to root:gid 0660.
- The tables map these to "foreign RESTART_BLOCK" (prepare, exit 1) or to "any other / DB owner/mode wrong" (exit 4).
  Meanwhile the crash column claims that "crash inside step 8 before `assert_flag` creates INSTALLED" gives S0 and
  "after step 8" gives S1. The in-between window is not named.

**Fix.** Add explicit rows:
- *Pa' / S0'*: a flag exists and is not a verified 0644 flag with the exact bytes. Result: STOP, "partial flag from
  an interrupted create; HP recovery decision".
- *S1'*: DB exists as root:root 0600, or with size 0 and the wrong policy. Result: STOP.

Add these to T11/T13 as injected on-disk states. Fail-safe STOP is acceptable; leaving the window unnamed is not.

### F5 - SHOULD-FIX - The parent's exit 3 vs exit 4 mapping is undefined

**Evidence.** 2.6: "a non-zero exit, a signal, or bad JSON maps to exit 3 or 4 per the table". No rule decides which.

**Fix.** After any failed step, the parent forks a fresh `_child_state` and re-reads the root-side state. If the
result is one of S0-S5 (or P0/Pa/Pb), exit 3 naming the state. Otherwise exit 4. If the state read itself fails,
exit 4. Test this in T11, T12 and T13.

### F6 - SHOULD-FIX - Helper hash pinning: wrong value, and no runtime pin

**Evidence.**
- The value is wrong; see the factual-claim list above, item 2. T20 as written either fails on Linux/the VM or pins
  the bytes of one checkout style.
- At runtime, `jarvis-safety-enroll` executes whatever root-owned sibling helper is present. `runpy.run_path`
  re-opens the file by path after the protection check.
- Reusing the helper's `_transition`, `stage_armed_witness`, `record_intent`, `assert_flag`, `classify` and
  `inventory` is otherwise safe. They are the reviewed primitives, unchanged, and the existing tests and runbook
  reference already drive them in this order (test_cp0708_maintenance.py:258-279; runbook :656-668).

**Fix.**
1. Pin `c44a39ce...784552`, the LF git blob bytes. In T20, compute it with `git show <base>:<path>`, or by hashing the
   file with CRLF converted to LF.
2. In the enroll script, embed that constant. Read the helper through one `O_NOFOLLOW` fd after the ancestor check,
   hash it, refuse on mismatch, and then
   `exec(compile(raw, path, "exec"), {"__name__": "_cp0708_installed", "__file__": path})` on those same bytes instead
   of `run_path`.
3. In T19, also record the SHA-256 of `core/safety.py` and `core/safety_binding.py` as a "re-review trigger". It
   fails loudly on any kernel change, because `_verify_open` and `_trip_sidecars` semantics, not only their
   signatures, are relied on.
4. Note in 3.1 that the helper's `_load_installed_core` already pins the kernel source by owner, mode and nlink
   (helper :29-34), but not by hash.

### F7 - SHOULD-FIX - HALT and RESTART_BLOCK are not re-checked immediately before activation

**Evidence.** `stage_armed_witness` re-checks HALT and RESTART_BLOCK (helper :222-226), but `_transition(...,
"ACTIVE")` does not (helper :299-309). If HALT disappeared between steps 11 and 12 (a root operator error), step 12
would still commit ACTIVE/ARMED. Step 14 would only notice afterwards.

**Fix.** In `_child_active`, before `_connect_verified`, require `current.halt_present()` and
`verified_flag(anchor, "RESTART_BLOCK")`. Re-check both after `_transition` returns and before `close()`. If either
fails after the commit, report exit 4 "HALT changed during enrollment". Add a T11/T13 case.

### F8 - SHOULD-FIX - The B0 writer inventory is point-in-time only

**Evidence.** B0 runs once, at check 1 (2.5). A jarvis-uid or gid process started afterwards (by a root cron or
timer) could race the children, or write to the 1770 store. The children themselves are jarvis-uid, so B0 cannot run
while they are alive. That is useful: a re-run after a dead parent with a surviving child refuses.

**Fix.** Re-run `_writer_inventory` (with the command's own child PIDs excluded) immediately before each
`_as_daemon` step and again in step 14. Any foreign finding means exit 3 if the state is still in S0-S5. Record all
inventories in the evidence. Note in 7.1 that a surviving child after parent death makes the re-run refuse until it
exits; this is intended.

### F9 - SHOULD-FIX - Privilege-drop hygiene: fds, dumpable, inheritable caps

**Evidence.** `fork` copies every parent fd into the jarvis child: the flocked `/etc/jarvis` dir fd, the pipe read
end, and any pinned store or anchor fds if `_as_daemon` is called inside a `with pin_directory`. These are read-only
directory fds, so they grant no write capability. Still, the child should hold only what it needs.

`require_daemon` checks CapEff, CapPrm and CapAmb (safety_binding.py:446). It does not check CapInh, which survives
`setresuid`; this is harmless without `exec`. Ptrace protection depends on `fs.suid_dumpable` not being 1 (see the
factual-claim list, item 7). The supplementary groups are set to `[gid]` (fine). Nothing found leaves a capability or
a writable fd that matters.

**Fix.**
- In the child, before `setgroups`, `os.closerange(3, write_fd)` and `os.closerange(write_fd + 1, MAX)`.
- Require that `_as_daemon` is never called while the parent holds a pinned directory other than the lock fd, and
  assert this in T15 via an fd-count spy.
- Refuse (exit 1) if `/proc/sys/fs/suid_dumpable` reads `1`. Record it and `kernel.yama.ptrace_scope` in the
  evidence.
- In the child, also require `CapInh == 0`, read from `/proc/self/status` (enroll-local, no kernel change).

### F10 - SHOULD-FIX - Hermetic tests cannot run on Windows as specified

**Evidence.** B3 says T1-T22 pass on Windows, with only T16 and T17 skippable. But:
- `fcntl.flock` does not exist on Windows, and `TestDirectory.fd` is `None` (`_cp0708_service_worker.py:24`);
- `os.listdir(<pinned fd>)` does not work with the emulation;
- `binding.refuse_posix_acl` always raises off Linux (safety_binding.py:81-84);
- `os.getresuid`, `/proc` and `/etc/machine-id` are absent.

**Fix.** Name these seams explicitly: `_lock_anchor`, `_list_store`, `_require_app_acl_free`, `_require_root`,
`_machine_id`. Import `fcntl` lazily inside `_lock_anchor`. Let T22 be `skipif not linux`. State that the
owner/mode/ACL refusals (T3/T13 owner cases) are proved only by T17/T23 and the VM.

### F11 - SHOULD-FIX - The runbook text in section 6 is inconsistent with the resume rules

**Evidence.**
- "Step 1 preconditions (unchanged block)" STOPs if `RESTART_BLOCK` or the manifest exist (runbook :575-581). The new
  Step 2 text says "re-run prepare" after Pa and "go to Step 3" after Pb. An operator who re-runs Step 1 first hits
  STOP.
- 2.6 promises that removing a killed-publish temp file in `/etc/jarvis` is "a logged manual operator step (runbook
  text, section 6)", but section 6 has no such text. Step 3 also says "Do not delete or edit anything in
  `/etc/jarvis`".

**Fix.**
- Say that Step 1 runs once, before the first `prepare` only, and is never re-run on resume. Alternatively, drop its
  RESTART_BLOCK and manifest lines and let `prepare` own those checks.
- For a leftover `.safety-manifest.json.*.tmp`: STOP plus an HP recovery decision (consistent with the exit-4
  policy), not an operator deletion.
- Add a pre-run step: `sha256sum` of `jarvis-safety-enroll` and of the helper on the host must equal the reviewed LF
  hashes in the review record. The script's own self-check (2.1) runs only after its bytes have already been
  executed.

### F12 - SHOULD-FIX - "Nothing written" is too strict for reads that touch `-shm`

**Evidence.** An S3/S4/S5 state read with sidecars present uses `mode=ro` (safety.py:150). SQLite read-only
connections still open `-shm` read-write and may update the wal-index. T-tests define "nothing written" as identical
size, mtime and SHA-256 of every file.

**Fix.** Define "nothing written" as: no entry created, removed or renamed in the anchor, store or data dir; byte
identity of the manifest, flags, DB, `-wal` and witness; and `-shm` identity (dev, ino, owner, mode) only.

### F13 - SHOULD-FIX - The inventory misses dependents of the Stage 5b STOP text

**Evidence.**
- `capabilities/demo_harness.py:55,97` imports `enroll_disposable`. It is unaffected because the worker is
  unchanged, but it is not listed.
- `tests/platform/deploy/test_wsl_deploy_w8_w9.py:204-205` and
  `tests/deploy_nightshift/test_nightshift_host_scripts.py:180` assert "Stage 5b"/"Decision 20"/"reviewed enrollment
  command" in the WSL bootstrap script and the nightshift OWNER-CHECKLIST. Those documents will become stale when
  Stage 5b is lifted.

**Fix.** List them in 0.1. State that they stay unchanged in this build, because the STOP stays in force until the
lift decision, and that the lift PR must update them.

### Lower-severity (NIT)

- N1. Update "HEAD `5eeaab0`" to the actual base. Record that `5eeaab0..2be407b` does not touch the reviewed files.
- N2. VM step 14: the real output format is `  [ok  ] kill_switch_os_enforced = True` (bootstrap.py:437-438, the mark
  is `"ok  "`). Match on `kill_switch_os_enforced = True`.
- N3. T14: name the exact roots (`core/ security/ infrastructure/ capabilities/ jarvis_platform/ tools/`) and exclude
  `deploy/cp0708/`. The death-check and restart-block-check reference the helper legitimately.
- N4. T15: the spy must allow `Directory.publish`'s own `unlink(temporary)` (safety_binding.py:366-369).
- N5. Drop `--db` (only the runbook path is valid, and any other value is refused by the store pin anyway), or keep it
  but say so.
- N6. The legacy-path check hard-codes `/srv/jarvis/data`. The data dir comes from `JARVIS_DATA`, which the command
  deliberately does not read. Either read it from root-owned `/etc/jarvis/jarvis.env` with a strict parse, or refuse
  unless the env file's `JARVIS_DATA` is the default.
- N7. R1 says "on the `/` mount". Under `SELF_BIND` the store may sit on an identity self-bind
  (safety_binding.py:209-248). Only the anchor is strictly `SAME_AS_ROOT`.
- N8. The 0.1 test-count and "already proves each boundary" wording: see the factual-claim list, items 5 and 6.
- N9. `pwd.getpwall()` under NSS may enumerate non-local sources. Say "local `/etc/passwd`/`/etc/group` parsed
  directly", or accept NSS and record that.

---

## 3. Answers to the six questions (summary)

1. **Facts:** 48 claims checked. Wrong or misleading: the HEAD hash; the helper SHA-256 basis (CRLF, not LF);
   "same order as `_open_db`"; "only new SQLite-open code"; "already proves each boundary"; "14 tests"; the
   `suid_dumpable` characterization; "the same way as death-check". Everything else is correct.
2. **Safety:** I found no path by which uid `jarvis` or its group can start enrollment, re-enroll, or alter the
   manifest, flags or HALT through this command.
   - It is root-gated before any side effect. The children run only parent-chosen functions after `require_daemon()`.
   - A jarvis-created DB or witness is refused by ownership checks (`db_inventory` uid 0, safety_binding.py:476),
     `O_EXCL` + `O_NOFOLLOW`, and the witness epoch check (helper :228-236).
   - The daemon's existing ability to write the DB and witness (F6 residual, README :127-130) is unchanged.
   - No code path writes, renames or removes HALT; the flag names are fixed (helper :56, :212).
   - The residual TOCTOUs are: point-in-time B0 (finding 8), no HALT re-check before ACTIVE (finding 7), and running
     the helper by path after the check (finding 6). The privilege drop leaves only read-only inherited directory fds
     and CapInh (finding 9). None of these matters with B0 holding, but they should be tightened.
3. **Completeness:** the end state does satisfy startup and a real trip:
   - manifest SELF_BIND;
   - `binding_report` verified as jarvis (safety.py:463-476);
   - `status()` sources = [HALT_FILE] (safety.py:366-405);
   - `_trip_database` needs WAL mode (persisted by P1) and phase ACTIVE (safety.py:158-159, :251-252);
   - `_trip_sidecars` needs jarvis-owned `-wal`/`-shm` (created by the jarvis child);
   - `_trip_witness` needs a jarvis-owned witness.

   Inventory gaps: finding 13.
4. **Crash/resume:** the states are not exhaustive and not consistent with real behaviour. Step-10 crashes leave
   sidecars and a WAL header, so they map to STOP. Resume with sidecars always fails at `_verify_open` (finding 1).
   The partial-flag and partial-DB windows are unnamed (finding 4), and the 3-vs-4 rule is undefined (finding 5).
   Once those are fixed, I found no row overlap: S3 and S4 are disjoint on witness presence, and S5 requires ACTIVE.
5. **Tests and VM proof:** they prove the happy path and the refusals well, but:
   - the emulation masks descriptor and ownership behaviour, so crash/resume needs real-kill Linux tests (T23, finding 1);
   - the Windows claims need seams (finding 10);
   - the VM step 7 HALT move must go (finding 2);
   - the "nothing written" definition needs relaxing for `-shm` (finding 12);
   - add: a jarvis attempt at `commit` and `verify` (not only `prepare`) in VM step 6, and a `suid_dumpable` record.
6. **Reusing private functions:** this is acceptable. The helper primitives are the reviewed ones, and the kernel
   privates (`_verify_open`, `_trip_sidecars`, `_read_db`, `_snapshot`, `_sqlite_descriptor_identities`) are already
   used this way by the helper (:189, :220, :286) and by the kernel itself. However, the pinned hash is wrong, the
   pinning covers signatures only, and nothing is pinned at runtime. Fix per finding 6.

## BLOCKING list

- **F1**: the step-10 crash/resume model is wrong. A crash leaves `-wal`/`-shm` and a WAL header, so S2 "DB only"
  gives STOP. `_connect_verified` passes non-empty sidecars to `_verify_open` at the open boundary (the kernel passes
  `{}`, safety.py:155), so every resume with sidecars fails. The emulation masks both. Fix: pass `{}` at the boundary
  and validate afterwards, widen S2, and add real-SIGKILL Linux resume tests (T23).
- **F2**: VM step 7 moves `/etc/jarvis/HALT` aside, and B5 makes it mandatory, which conflicts with Decision 47 ("NOT
  authorized: removing HALT"). Fix: delete step 7 and prove the refusal by running `prepare` before Stage 2 creates
  HALT.

END OF REVIEW (complete; not PARTIAL).
