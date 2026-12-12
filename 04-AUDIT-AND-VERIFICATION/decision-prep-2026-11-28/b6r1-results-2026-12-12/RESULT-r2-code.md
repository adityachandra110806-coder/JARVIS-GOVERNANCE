# RESULT r2-code: repository parts of COUNCIL-b6r1-a14-apparmor-r2

Worktree D:\jarvis-work\b6r1\final, branch b6r1/integration-final. Base 9025f87. DONE.
Not pushed, not merged. Contract (CONTRACT-B6-R1.md) and kit (vmproof\) NOT touched.

## Commits
- c177439 state writer: resolve jarvis-stateread from /etc/group, no NSS at startup (cond. 2)
- e11e088 apparmor/state unit: attach_disconnected, -S, four path reads; runbook F-A18/F-A22 (cond. 1, 3, runbook parts of 2 and 4)
Both carry: "Ruled by: Council (delegated by Aditya, 2026-12-12, G-3): COUNCIL-b6r1-a14-apparmor-r2. Second-person check: pending (Javed)." + Co-Authored-By/Claude-Session.

## Changes
- 01-CORE-ENGINE/deploy/apparmor/jarvis-state: line 3 header `profile jarvis-state flags=(enforce, attach_disconnected) {`; line 10 `/usr/lib/python3.12/ r,` (carried uncommitted edit) before `/** r,`; lines 16-18 zoneinfo Etc/UTC, locale-archive, gconv-modules.cache after `/etc/localtime r,`.
- 01-CORE-ENGINE/tests/test_apparmor_profile_static.py: SECTION_8_4_RULES header + 4 rules; new test_b_t22_header_must_be_enforce_attach_disconnected (5 bad headers incl. plain enforce, complain, extra flag); extra negatives `unix (connect, send, receive) type=stream,` and `deny unix type=stream,`. All original invariants/negative controls kept (none hard-coded the header outside the list).
- 01-CORE-ENGINE/core/state_writer.py (~1206-1262): GROUP_FILE="/etc/group", GROUP_FILE_MAX=1 MiB; `_stateread_gid(group_file=None)` reads the file (O_RDONLY|O_CLOEXEC|O_NOCTTY, regular-file check), requires exactly one entry with name exactly `jarvis-stateread`, 4 fields, ASCII decimal GID without sign/leading zero, 0 < gid < 0xFFFFFFFF; lines whose name is the group name after stripping blanks/+/- refuse as malformed; all failures raise StartupRefused -> main() exit 78 before StatusSupervisor/SQLite. grp import removed. startup_checks docstring updated; stateread_gid seam unchanged; GID still checked against state dir st_gid. Enrollment (deploy/cp0708) untouched.
  NSS grep of writer + startup import closure (core.state_writer, safety, safety_binding, state_protocol, audit_log, autonomy, campaign_state, idempotency, infrastructure.guards, infrastructure.persistent_guards): no pwd/grp/getpw*/getgr*. Only remaining grp use in core is core/state_client.py:144 (client side, not imported by the writer; test asserts this).
- 01-CORE-ENGINE/tests/test_state_writer.py: test_r2_stateread_gid_good_entry; ..._missing_duplicate_malformed_refused (19 cases: missing, empty, prefix-only names, duplicate same/other GID, 3/5 fields, leading blank, +compat, non-numeric, empty, zero, negative, signed, leading zero, blank, non-ASCII digits, 4294967295, overflow); ..._unreadable_refused (absent, directory on POSIX, PermissionError); ..._oversize_refused; test_r2_startup_uses_group_file_and_checks_state_dir_gid (grp/pwd patched to raise; GID mismatch refuses; seam honoured); test_r2_main_exits_78_before_sqlite_on_bad_group_file (4 cases; sqlite3.connect and supervisor patched to fail; state dir stays empty); test_r2_writer_startup_import_closure_has_no_nss_lookup (fresh -I -B -S subprocess, AST scan).
- 01-CORE-ENGINE/deploy/state/jarvis-state-writer.service:15, tests/fixtures/state_units/jarvis-state-writer.service:15, HARDWARE_RUNBOOK.md Stage 5c DEPLOY-SYNC block, tests/test_deploy_runbook_sync.py:476: ExecStart `/usr/bin/python3 -I -B -S -c "import sys; sys.path.insert(0, '/srv/jarvis/app'); from core.state_writer import main; raise SystemExit(main())"`.
- 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:
  - Stage 5c (after "first start, at autonomy OBSERVE."): cond. 1 attach_disconnected paragraph (exact), -S note, cond. 2 writer startup paragraph (exact). Refusal list: "group resolves" -> exactly one well-formed /etc/group entry matching the state dir group, never via NSS.
  - Stage 5c verifier paragraph: exact invocation `sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg"` after stopping socket and service (direct call returns 126; Stage 12 capture/idle-cgroup handling referenced, Stage 12 unchanged).
  - Stage 9 (after Night Shift clone root section): F-A18 exact text + checking bash block (HALT asserted, create interlock dir only if absent, real non-symlink root:root 0700, /srv/jarvis-repos jarvis:jarvis 750).
  - Stage 13 R1-6: F-A22 wording (PING + live cgroup before stop; both controls as root via /usr/bin/python3 -I -B with unit and cgroup; exit 0 / exit 1 naming survivor; H0 both).

## Follow-up (Director request)
- 7e2181a runbook: Stage 13 R1-1..R1-3 follow the amended A19(a)-(c). HARDWARE_RUNBOOK.md Stage 13 "R1 validation tests" paragraph (~line 2226): R1-1/R1-2/R1-3 now carry the ruling's exact A19(a), A19(b) (`state writer unavailable: SOCKET_PATH`) and A19(c) texts (ASCII apostrophe in "ScopeGuard's"). Runbook only. Same trailer.
  Tests: test_deploy_runbook_sync.py + test_dev_requirements_parity.py (the only tests reading the runbook): 34 passed. No test pins the old R1 wording (tests/test_safety_reader.py:258 `CONNECT` is a reader unit test for a connect failure, unrelated).
- Tip after follow-up was 7e2181a (now 58009cb, see below). Hashes below are unchanged (runbook-only commit).

## Review fixes (REVIEW-r2-code PASS-WITH-FIXES) - commit 58009cb
- B1 (blocking): core/state_writer.py `_stateread_gid` GID check now `len(gid_text) > 10` refuses before int(); int() wrapped, ValueError -> StartupRefused (exit 78). Tests: `b"1"*5000` and 11-digit cases in test_r2_stateread_gid_missing_duplicate_malformed_refused; test_r2_stateread_gid_int_valueerror_maps_to_refusal; test_r2_stateread_gid_largest_valid_gid (4294967294 accepted).
- N2: open flags add O_NONBLOCK (getattr, absent on Windows); fstat regular-file + 1 MiB checks kept. test_r2_stateread_gid_fifo_refused_without_hanging (mkfifo; skips on Windows).
- Condition A: tests/test_state_writer_linux.py (after B-T20, @linux_only so A7 runs them as root): test_scm_rights_fd_never_installed_by_recv_message (real socketpair, SO_PASSCRED; SCM_RIGHTS fd -> ERR_PEER twice, ancbufsize == CMSG_SPACE(UCRED.size), /proc/self/fd targets unchanged; positive control with room installs the fd) and test_scm_rights_fd_refused_by_serving_loop_and_fd_table_unchanged (serve_state thread on a real listener in /tmp; client subprocess, setresuid to uid 4245 when root; reply ok=false error=ERR_PEER; serve_request never called; fd table back to baseline). NOT RUN on Linux here (Windows only, no VM/WSL use); first run will be A7 / the Linux suite.
- N3: runbook Stage 9 interlock block (~1192-1215) rewritten errexit-safe with explicit `STOP:` messages and an OK line.
- Tests (Windows, --basetemp D:\jarvis-work\tmp\r2code-h): same targeted set + test_state_writer_linux + test_dev_requirements_parity: 766 passed, 79 skipped, 0 failed.
- Trailer includes "Review: REVIEW-r2-code B1". Profile/unit/enroll/helper hashes unchanged by this commit.

## Re-check gap (REVIEW-r2-code "Re-check 58009cb" PASS, non-blocking) - commit 3dd8b5b (branch tip)
- tests/test_state_writer_linux.py only: in test_scm_rights_fd_refused_by_serving_loop_and_fd_table_unchanged the same client (same uid setup, same connection) first sends a plain PING (id a*32, no ancillary data) and the test asserts ok=true, matching id, and the handler ran exactly once; then the SCM_RIGHTS PING (id b*32) must be refused ERR_PEER with the handler still at one call and the fd table back to baseline. The stub handler now returns a real ok reply.
- Windows: test_state_writer.py + test_state_writer_linux.py 144 passed, 28 skipped (Linux tests skip). Still NOT RUN on Linux.

## Not changed
- Runbook Stage 5c note "profile not mirrored here ... UNVERIFIED until census" left as is.

## Tests (Windows, --basetemp D:\jarvis-work\tmp\r2code-e)
test_apparmor_profile_static, test_deploy_runbook_sync, test_state_writer, test_state_client, test_safety_layout_v2, test_tripwire, test_sandbox_no_state_mounts, test_r1_constructor_allowlist, test_r1_linux, test_r1_runtime, test_cp0708_enroll, test_cp0708_enroll_linux, test_cp0708_interlock, test_cp0708_maintenance:
757 passed, 52 skipped (Linux-only), 0 failed (141 s).

## Hashes (git blob at e11e088, LF, sha256)
- deploy/cp0708/jarvis-safety-enroll: 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1 (UNCHANGED)
- deploy/cp0708/jarvis-safety-maintenance: c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552 (UNCHANGED)
- deploy/apparmor/jarvis-state: b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e (NEW)
- deploy/state/jarvis-state-writer.service: abcaaf83d3d3be448579b2905817ba430e1e98c4c1d9422b4c2133d8ab839614 (NEW; fixture identical)
- deploy/state/jarvis-state-writer.socket: c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d (unchanged)
- deploy/state/jarvis-verify-stopped: 469ae8eabfd966f8f8d035907c3ee5431fd2adc76f9fd07903cff8148b05f307 (unchanged)
- deploy/state/jarvis-state-tripwire: 649db993766c8f87bd188a6d68fe3dcebf5b59458ab862681975d3ecdfd660d7 (unchanged)
