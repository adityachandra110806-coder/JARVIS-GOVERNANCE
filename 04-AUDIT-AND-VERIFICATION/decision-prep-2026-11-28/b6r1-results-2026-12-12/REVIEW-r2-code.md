# REVIEW r2-code: commits c177439, e11e088, 7e2181a (b6r1/integration-final, parent 9025f87)

Reviewer: independent, read-only (Claude Opus agent). Date: 2026-12-12.
Worktree: D:\jarvis-work\b6r1\final, HEAD 7e2181ae194bb0129f47c59c99e1a2e67d6ae5ff, clean.
Rulings: COUNCIL-b6r1-a14-apparmor-r2 (conditions 1-4, repo parts) and -r1.
Inputs read: both rulings, RESULT-r2-code.md, the full diff 9025f87..7e2181a (8 files, +326/-19).
Tests run (targeted only, --basetemp D:\jarvis-work\b6r1\pt\rev-r2, Windows):
`tests/test_apparmor_profile_static.py tests/test_deploy_runbook_sync.py tests/test_state_writer.py -k "r2 or b_t22 or e_t1 or runbook or apparmor"`: 79 passed, 0 failed.
I also ran edge-case probes of `_stateread_gid` and an import-closure probe under `python -I -B -S` (results below).

**VERDICT: PASS-WITH-FIXES** (1 blocking item, small; see the end).
**Aliasing assessment (Council condition 1): ACCEPT-WITH-CONDITIONS** (the conditions do not block these commits; one applies before formal Clone A).

---

## 1. Profile `01-CORE-ENGINE/deploy/apparmor/jarvis-state` (blob b8a27fcd...047e)

- Line 3 is exactly `profile jarvis-state flags=(enforce, attach_disconnected) {`, as condition 1 requires.
- Line 10 has `/usr/lib/python3.12/ r,` immediately before line 11 `/usr/lib/python3.12/** r,`.
- Lines 16-18 come immediately after line 15 `/etc/localtime r,`, in the ruled order: `/usr/share/zoneinfo/Etc/UTC r,`, `/usr/lib/locale/locale-archive r,`, `/usr/lib/x86_64-linux-gnu/gconv/gconv-modules.cache r,`. This matches condition 3.
- `git diff 9025f87 7e2181a` of the profile shows only the header change and the 4 inserted rules. Nothing else changed. There is no UNIX-stream allow, quiet deny or tripwire exception, as condition 2 requires.
- B-T22 (`tests/test_apparmor_profile_static.py`):
  - The SECTION_8_4_RULES list (lines 20-65) matches the profile line for line (header at :23, new rules at :30, :35-37).
  - `problems()` (:145-172) is unchanged, so every original invariant is still enforced: audit deny x, signal receive, deny inet/inet6, no abstractions, no capability, no unix create, no exec-capable allow rule, and an exact-list match.
  - The NTI negative control (:189-195), the exec-rule parametrization (:198-204) and the ptrace/mount/network test (:181-186) are intact.
  - New: `test_b_t22_header_must_be_enforce_attach_disconnected` (:207-219). It rejects plain enforce, complain, an extra `unconfined` flag, attach_disconnected without enforce, and no flags.
  - New extra-rule negatives (:222-225): `unix (connect, send, receive) type=stream,` and `deny unix type=stream,`. Both are caught through the exact-list check.
  - Strong. PASS.

## 2. attach_disconnected aliasing risk (Council: assessment required before formal proof)

**Mechanism.** Without `attach_disconnected`, AppArmor refuses to name an object whose path cannot be reached from the task's root in its mount namespace ("Failed name lookup - disconnected path", EACCES). That is the c1/X1 `getsockname` failure on the PID-1-bound listeners, which the writer sees from its own systemd mount namespace. With the flag, AppArmor names such an object by its path relative to the disconnected mount's root, with "/" prepended, and mediates that name against the profile. The aliasing hazard is that a *different* object can receive a name that matches a grant.

**What can be disconnected for this writer, and which name it gets:**

1. **The two inherited listeners (fds 3/4) and their accepted connections.**
   - The name is either `/jarvis-state/{control,state}.sock` (relative to the host `/run` tmpfs root) or the full host path. Neither matches any file grant. The grants are `/usr/...`, `/etc/...`, `/srv/jarvis/...`, `/dev/null`, `/dev/urandom` and `@{PROC}`. `/ r` matches only the root directory itself.
   - The socket operations are allowed by `unix (...) type=seqpacket,` at profile line 8. That rule has no `addr=` qualifier, so the computed name does not decide anything.
   - The writer still validates the bind address independently with `getsockname` against `sp.SOCKET_PATHS` (state_writer.py:1192-1198). That check uses the kernel's stored `sun_path`, not an AppArmor name.
   - Result: no alias onto a broader grant. The object is the intended listener.
2. **Other inherited fds.**
   - stdin is `/dev/null`, opened by systemd. It may be on the host devtmpfs, which is disconnected under PrivateDevices. Its disconnected name would be `/null`, which matches nothing. It would be denied, not aliased, and the writer never reads stdin.
   - stdout/stderr is the journald stream socket. It is connected and unbound on the client side, so no path is involved.
   - Result: no grant is reached.
3. **PrivateTmp** (`/tmp`, `/var/tmp` bind mounts).
   - These are mounted inside the writer's namespace, so they are connected and named `/tmp/...`. If they were ever disconnected, the name would be `/systemd-private-.../tmp/...`.
   - No grant matches either form. The writer does not use /tmp; NoExecPaths covers it.
4. **The writer's own open state/safety DB fds, if the host detaches a mount** (slave propagation from host umount).
   - The names become mount-root-relative: `/jarvis/state/...`, `/state/...` or `/jarvis_audit.db`, depending on which filesystem is detached. None matches a grant, so the result is a denial (fail-closed).
   - The only matching case is a detached root fs. There the name equals the original path, so it is the same file, not an alias.
5. **Ways the writer could acquire a *foreign* disconnected object.** This is the only real route to aliasing, and each way is closed:
   - **Mount / namespace creation.** `CapabilityBoundingSet=` is empty, `NoNewPrivileges=yes` and `RestrictNamespaces=yes` are set, and the profile has no mount, pivot_root or capability rule (B-T22 :181-186). `open_tree`/`fsopen`/`move_mount` need CAP_SYS_ADMIN. Closed.
   - **SCM_RIGHTS fd passing from a client.**
     - `sp.recv_message` (state_protocol.py:587-593) calls `recvmsg(cap+1, CMSG_SPACE(sizeof ucred))`, which is 32 bytes on x86_64. SO_PASSCRED is set (state_writer.py:1054), so the kernel always delivers the SCM_CREDENTIALS cmsg first and fills the buffer.
     - `scm_detach_fds` then has room for 0 fds. It installs none (security_file_receive is never reached) and sets MSG_CTRUNC.
     - The writer refuses MSG_CTRUNC with ERR_PEER.
     - Closed. This is load-bearing; see condition A below.
   - **`/proc/<pid>/root/...` or `/proc/<pid>/fd/N` of another process** (another namespace's objects would come out disconnected).
     - These need a ptrace read-mode check. The profile has no `ptrace` rule, so AppArmor denies it, and DAC also blocks it because the other process has a different UID.
     - The profile grants only `owner @{PROC}/@{pid}/fd/ r` (directory listing) and `fdinfo/*`. It does not grant `fd/*` or `root`.
     - Closed.
   - **The supervisor child.** It is forked in the same namespace with the same profile. It uses pipes and pidfds, which are pipefs/anon-inode objects that AppArmor does not name by path.
6. **Granted-name collisions in principle.**
   - A foreign disconnected object could be named `/srv/jarvis/state/**` or `/srv/jarvis/safety/**` (rwk), `/etc/**`, `/usr/lib/...`, `/srv/jarvis/app/**` or `/dev/null` (rw). This would need a mount whose root contains such a subtree, for example a container rootfs, another root filesystem, or a detached `/var` holding `srv/jarvis/state/...`.
   - The writer would also need an fd for that object. Item 5 shows no acquisition route.
   - `/dev/null rw` could alias only a disconnected mount containing `dev/null`. That needs the same unavailable acquisition route.

**`attach_disconnected.path=`.**
- AppArmor 4.0 (parser 4.0.x on Ubuntu 24.04) accepts `attach_disconnected.path=<prefix>`. The kernel has carried the per-profile "disconnected" prefix for a long time.
- With a prefix such as `/disconnected-jarvis/`, every disconnected name falls under a prefix that no grant matches. That removes the aliasing class by construction, and the listeners keep working because the unix rule has no `addr=`.
- It is therefore tighter.
- However, condition 1 fixes the header text exactly, and B-T22 pins it. Changing it needs a new Council ruling and a live check: `apparmor_parser -QT` on the proof image, then an enforce PING on both sockets. I did not verify parser acceptance on the image from here; it is stated as believed and is UNVERIFIED.

**Decision: ACCEPT-WITH-CONDITIONS.** No disconnected object reachable by this writer maps onto a granted rule as a different object. The conditions:
- **A (before formal Clone A; not blocking these commits).** Pin the SCM_RIGHTS closure with a Linux test, because the aliasing acceptance depends on it. A real AF_UNIX SEQPACKET pair sends a request with an SCM_RIGHTS fd. Assert that `recv_message` raises ERR_PEER (MSG_CTRUNC) and that the receiver's `/proc/self/fd` count is unchanged. Also assert that the ancillary buffer size stays `CMSG_SPACE(UCRED.size)`. No current test covers this: `test_state_protocol.py:235` uses only a fake MSG_CTRUNC flag.
- **B (record only).** The condition-6 diagnostic enforce pass must show zero `jarvis-state` DENIED records apart from the single A23 exec denial, which the ruling already requires. Any DENIED record that names a `/`-rooted disconnected path is a stop-and-assess event.
- **C (optional, Council).** Consider `attach_disconnected.path=` as a later tightening.

## 3. `core/state_writer.py` NSS removal (c177439)

- `_stateread_gid` (state_writer.py:1210-1258):
  - Reads `/etc/group` through one fd: `os.open` with O_RDONLY|O_CLOEXEC|O_NOCTTY, `fstat` S_ISREG check, `read(GROUP_FILE_MAX+1)` from a dup, size bound of 1 MiB.
  - Requires exactly one entry whose name is exactly `jarvis-stateread`, 4 fields, ASCII decimal with no sign and no leading zero, and 0 < gid < 0xFFFFFFFF.
  - Refuses names that equal `jarvis-stateread` once blanks, `+`, `-` and CR are stripped.
  - Missing, duplicate, unreadable, non-regular and oversize all raise StartupRefused.
  - `main()` (:1325-1332) runs `startup_checks` before `StatusSupervisor.start()` and before any SQLite open, and maps StartupRefused to `EXIT_CONFIG=78`.
  - Seam: `startup_checks(..., stateread_gid=_stateread_gid, ...)` (:1272) is unchanged and is still called with no arguments (:1293). The GID is still compared with the state directory `st_gid` (:1299).
- **NSS closure, verified independently.**
  - Under `python -I -B -S`, `import core.state_writer` loads the project modules core, core.audit_log, core.autonomy, core.campaign_state, core.idempotency, core.safety, core.safety_binding, core.state_protocol, core.state_writer, infrastructure, infrastructure.guards and infrastructure.persistent_guards.
  - `pwd`, `grp` and `getpass` are not loaded. No third-party module is loaded: every non-project module is under `sys.base_prefix`.
  - An AST scan of those modules finds no import of pwd/grp/getpass and no `expanduser`/`home`/`getuser`/`getlogin` attribute.
  - A repository grep for `getpw|getgr|import grp|import pwd|expanduser|Path.home|getpass|getlogin|initgroups|getgrouplist` in core/ and infrastructure/ finds only `core/state_client.py:144-145` (client side, not in the writer closure) and `os.getgroups()` at safety_binding.py:498, which is a syscall, not NSS.
  - Caveat: the closure was measured on Windows. On Linux the stdlib differs only in platform modules such as `_posixsubprocess`; none of them import pwd/grp at import time. The new test `test_r2_writer_startup_import_closure_has_no_nss_lookup` runs the same probe on Linux in the full suite.
- Enrollment is untouched: `git diff 9025f87 7e2181a -- deploy/cp0708 core/state_client.py` is empty.
- **Tests** (test_state_writer.py, r2 block) are meaningful, not tautological:
  - They run the real parser against real files.
  - They patch `grp` and `pwd` in `sys.modules` to raise AssertionError on attribute access, so any lazy NSS use would fail.
  - `main()` is exercised with `sqlite3.connect` and supervisor start patched to fail. The test asserts 78, the stderr marker and an empty state dir.
  - The closure test uses a fresh `-I -B -S` subprocess with an AST scan.
- **Edge cases, probed directly.**
  - **FAIL (B1, blocking).** A GID field of more than 4300 digits passes `isdigit()` and reaches `int(gid_text)`. That raises `ValueError: Exceeds the limit (4300 digits) for integer string conversion` (Python 3.12 int-string limit). ValueError is not StartupRefused, so `main()` lets it escape: traceback, exit 1, not 78. With `Restart=on-failure`, systemd restarts in a loop until StartLimit stops it. It is still fail-closed (no SQLite, no listener served), but it breaks the ruled "malformed -> exit 78". The trigger needs root to write /etc/group, so severity is low; the fix is trivial.
  - Comments and blank lines: `#...` lines are not the name, so they are ignored. That matches glibc, which treats them as names. Empty lines are ignored.
  - NIS/compat: `+`, `+:::` and `+@netgroup` are ignored. `+jarvis-stateread`, `-jarvis-stateread`, a leading blank and a tab before `:` are refused as malformed. Fine. The enrollment-time NSS consistency check still covers a compat or NSS-only definition.
  - Trailing newline present or absent: fine (the test covers both).
  - CRLF: `jarvis-stateread:x:123:\r\n` is accepted with GID 123 and members `\r`. `...:123\r\n` (3 fields) is refused. Acceptable: the GID cannot carry the CR, and glibc behaves the same.
  - Member list containing `:`: more than 4 fields, refused. NUL in members is accepted; that is harmless because members are unused.
  - Very large GID: `99999999999` and `4294967295` are refused by range. `4294967294` is accepted, which is a valid gid_t. More than 4300 digits is B1 above.
  - Symlinked /etc/group: `os.open` follows the link and fstat checks the target is a regular file. AppArmor names the resolved target, so a target other than `/etc/group` is denied, giving OSError, then exit 78 plus a tripwire alert. Only root can create the link. Fine.
  - TOCTOU: one open file description for fstat and read, so the snapshot is consistent. Shadow tools replace the file by atomic rename. Fine.
  - FIFO at /etc/group (root-only): `os.open(O_RDONLY)` blocks before the fstat check, so the writer hangs instead of exiting 78. Non-blocking hardening: add `O_NONBLOCK`, which is harmless for regular files.
- PASS apart from B1.

## 4. ExecStart `-S`

- The same string is used in all four required places:
  - `deploy/state/jarvis-state-writer.service:15`
  - `tests/fixtures/state_units/jarvis-state-writer.service:15` (blob identical: abcaaf83...9614)
  - the runbook Stage 5c DEPLOY-SYNC block (HARDWARE_RUNBOOK.md:847)
  - `tests/test_deploy_runbook_sync.py:476`
- It reads exactly: `ExecStart=/usr/bin/python3 -I -B -S -c "import sys; sys.path.insert(0, '/srv/jarvis/app'); from core.state_writer import main; raise SystemExit(main())"`.
- e_t1 whole-file equality passes.
- `-S` breaks nothing:
  - The closure is stdlib plus project only. sqlite3 comes from `_sqlite3` in lib-dynload, which is granted `mr`. No site-packages or dist-packages are needed.
  - No closure module calls the site-provided builtins `exit`, `quit`, `help`, `copyright`, `credits` or `license` (AST-checked).
  - `-I` already dropped user site and PYTHON* variables. PASS.

## 5. Runbook texts (HARDWARE_RUNBOOK.md at 7e2181a)

- **Stage 5c, condition 1 text** (:741-745): verbatim except the ASCII apostrophe in "writer's". Acceptable, since the meaning is identical. Line 741 also states the header.
- **Condition 2 text** (:750-754): verbatim, introduced with "Writer startup (condition 2): the ...". The refusal list at :759-760 is updated: "exactly one well-formed ... entry ... (read directly; never through NSS)".
- **The `-S` note** (:747-748): fine.
- **Verifier** (:791-796): `sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg"` runs after the socket and service are stopped, with the cgroup captured before the stop. Stage 12 handling is referenced. This matches the condition 4 F-A22 invocation. The §8.8 contract part is out of repo scope.
- **Stage 9 F-A18** (:1177-1203):
  - The text is verbatim, including "Retain the required `ReadWritePaths` entries".
  - Placement is correct: after `/srv/jarvis-repos` is provisioned (:1165) and before any unit start. Stage 9 does not start units (:1209).
  - The bash block is correct in effect:
    - HALT test; create the interlock directory only if it is absent and not a symlink; check `root:root 700`; check `/srv/jarvis-repos` is `jarvis:jarvis 750`.
    - Minor (non-blocking): line :1200 `test ! -L X && test -d X` does not trip `set -e` when the *first* test fails, because errexit ignores non-final AND-list members. A symlink is still caught by the next line, since `stat -c '%a'` on a link prints 777 and fails the 700 test. A dangling or symlinked path is therefore still stopped, but by line :1201, not :1200.
    - Suggested rewrite: `[ -d /var/lib/jarvis-interlock ] && [ ! -L /var/lib/jarvis-interlock ] || { echo 'STOP: interlock dir not a real directory' >&2; exit 1; }`, plus explicit STOP messages on the stat lines. The block is otherwise silent about why it stopped.
  - The ExecStartPre status-3, inactive and disabled/static requirements are text only. That is acceptable, since Stage 9 does not start units.
- **Stage 13 R1-1..R1-3** (:2226-2238): R1-1, R1-2 (`state writer unavailable: SOCKET_PATH`) and R1-3 carry the A19(a)/(b)/(c) replacement texts verbatim. The only difference is the ASCII apostrophe in "ScopeGuard's", which is acceptable.
- **R1-6** (:2240-2243): carries the A22 wording and the exact invocation.
- No test pins the old R1 wording.
- PASS.

## 6. Blob hashes (git blobs, LF, sha256)

| path (01-CORE-ENGINE/) | 9025f87 | 7e2181a |
|---|---|---|
| deploy/cp0708/jarvis-safety-enroll | 1e9bc3c1...c2e197b1 | 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1 (UNCHANGED) |
| deploy/cp0708/jarvis-safety-maintenance | c44a39ce...1f784552 | c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552 (UNCHANGED) |
| deploy/apparmor/jarvis-state | ae06751b...4907c9e9 | b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e |
| deploy/state/jarvis-state-writer.service | 4c5698a4...1f7979f | abcaaf83d3d3be448579b2905817ba430e1e98c4c1d9422b4c2133d8ab839614 |
| tests/fixtures/state_units/jarvis-state-writer.service | (same as unit) | abcaaf83...9614 (identical to unit) |
| deploy/state/jarvis-state-writer.socket | c5cdfb56...7791d | c5cdfb56...7791d (UNCHANGED) |

The hashes in RESULT-r2-code.md are confirmed.

---

## VERDICT: PASS-WITH-FIXES

**BLOCKING**
- **B1.** `core/state_writer.py:1246-1250`: a GID field of more than 4300 digits raises an uncaught ValueError. The process exits 1 and systemd restart-loops, instead of the ruled exit 78.
  - Fix: in `_stateread_gid`, extend the check to `if (not gid_text or len(gid_text) > 10 or not gid_text.isdigit() or ...)`. 10 digits covers 4294967294. Add `b"jarvis-stateread:x:" + b"1" * 5000 + b":\n"` to the parametrize list of `test_r2_stateread_gid_missing_duplicate_malformed_refused` in `tests/test_state_writer.py`.
  - Optional, as a belt: also catch `ValueError` around `int()` and raise StartupRefused.

**NON-BLOCKING (recommended)**
- N1. Before formal Clone A, add the Linux SCM_RIGHTS regression test described in section 2, condition A, because the aliasing acceptance depends on it.
- N2. Add `os.O_NONBLOCK` to the `_stateread_gid` open flags (FIFO hang).
- N3. Runbook :1200: use the errexit-safe form and explicit STOP messages (section 5).
- N4. Council could later consider `attach_disconnected.path=`, which needs a new ruling and a parser check on the image. `/etc/passwd r` and `/etc/nsswitch.conf r` may now be unnecessary for the writer and could be dropped in a later census-backed ruling.

**Aliasing (condition 1): ACCEPT-WITH-CONDITIONS** (section 2).

File: D:\jarvis-work\b6r1\REVIEW-r2-code.md

---

## Re-check 58009cb (fix commit on b6r1/integration-final; parent 7e2181a)

Read-only. I reviewed `git show 58009cb` only (4 files: core/state_writer.py, tests/test_state_writer.py, tests/test_state_writer_linux.py, HARDWARE_RUNBOOK.md). Worktree HEAD is 58009cb8b2ae00ae517b6c903b2f4b4896e5806c and it is clean.

Tests on Windows (`--basetemp D:\jarvis-work\b6r1\pt\rev-r2b`): test_state_writer.py, test_state_writer_linux.py, test_deploy_runbook_sync.py and test_apparmor_profile_static.py gave **195 passed, 28 skipped, 0 failed**. Every skip carries its own explicit reason: Linux-only, Linux root only, Linux non-root only, VM clone A only, or POSIX mkfifo.
**I could not run the Linux tests myself.** WSL2 is unavailable on this host (HCS_E_HYPERV_NOT_INSTALLED). The Linux verdict below comes from static review, and the new tests must pass in the Linux full suite on the final tip.

- **B1: RESOLVED.**
  - `_stateread_gid` now refuses `len(gid_text) > 10` before `int()`, so the 4300-digit limit can no longer be reached.
  - Any `ValueError` from `int()` is mapped to StartupRefused, which gives exit 78.
  - New test cases cover a 5000-digit GID, an 11-digit GID, and the `int()` ValueError belt. The belt test patches `sw.int`, which is effective because module globals shadow builtins.
  - `4294967294` is still accepted.
  - The behaviour for every other input is unchanged.
- **O_NONBLOCK: CORRECT.**
  - Adding `getattr(os, "O_NONBLOCK", 0)` to the open flags has no effect on a regular file and is 0 on Windows.
  - On a FIFO, the `O_RDONLY|O_NONBLOCK` open returns at once. The `fstat` check then refuses with "not a regular file" (exit 78).
  - The mkfifo test runs the call in a thread with a 5-second join. If the open hangs (regression: O_NONBLOCK removed), the test unblocks it by opening for write and then fails explicitly. It skips on Windows.
- **SCM_RIGHTS tests: MEANINGFUL, with one non-blocking gap.**
  - **`test_scm_rights_fd_never_installed_by_recv_message`.**
    - It uses a real SEQPACKET socket pair with SO_PASSCRED on the receiver.
    - It asserts ERR_PEER from MSG_CTRUNC.
    - It asserts that `ancbufsize == CMSG_SPACE(UCRED.size)`, which catches any buffer enlargement directly.
    - It asserts that the multiset of fd targets is unchanged.
    - A positive control receives the fd with room for it and asserts the marker count went up by one, which proves the fd check is sensitive. The control closes the received fd and re-checks the fd table.
    - It would catch a regression and fails loudly. It is Linux-only and skips cleanly elsewhere.
  - **`test_scm_rights_fd_refused_by_serving_loop_and_fd_table_unchanged`.**
    - It runs the real `serve_state` with a stub writer. A client subprocess (setresuid to 4245 when root, as in A7; same uid otherwise) sends PING with an fd.
    - It asserts the reply (ok, error, result) is (False, ERR_PEER, None), that `serve_request` was never reached, and that the fd table returns to baseline.
    - If the ancillary buffer were enlarged, the fd would leak into the table and `serve_request` would be called, so the test would fail loudly.
    - **Gap (non-blocking):** the test has no positive control showing that a plain PING without an fd from the same client reaches `serve_request`. `_connection_peer` (state_writer.py:1045-1052) also answers ERR_PEER, so if the setresuid or reader_uid setup were wrong, the test would pass without exercising the MSG_CTRUNC path. The unit test above still covers the mechanism with its own control.
    - Suggested fix: first send a plain PING on a separate connection and assert `len(served) == 1`, then reset `served`.
    - Minor flake risk: the process-wide fd-table comparison can be disturbed by daemon threads left over from earlier tests. The 3-second wait loop reduces this.
- **Stage 9 bash block: CORRECT.**
  - It has explicit STOP messages for: HALT not asserted; the interlock directory being a symlink, missing or another type; the interlock directory not being `root:root 700` (the message prints the actual value); and `/srv/jarvis-repos` being a symlink, missing, or the wrong owner or mode.
  - All checks use errexit-safe `if`/`||` forms, so no non-final AND-list member is left unchecked.
  - Every `stat` is reached only once its target is known to be a real directory.
  - The block never touches the contents of an existing invocation record.
  - The runbook sync tests pass.
- **Nothing new broken.** The diff touches nothing else. The profile, units, enroll/maintenance blobs and ExecStart are unchanged in this commit.

### Final VERDICT: PASS

BLOCKING: none.
Non-blocking:
- (i) Add a plain-PING positive control to the end-to-end SCM_RIGHTS test.
- (ii) The Linux tests (the 2 SCM_RIGHTS tests and the FIFO test) are unexecuted by this reviewer. They must pass in the Linux full suite on the final tip, both non-root and root (A7), before formal Clone A.

The aliasing acceptance from section 2 stands. Its condition A is now met in code, pending that Linux run.
