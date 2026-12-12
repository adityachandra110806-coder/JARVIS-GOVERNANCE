# B6 enrollment + F-093/F-094 R1 remedy, P1 sweep preflight, Codex-disabled mode (DRAFT, stacked on #93)

**Draft. Do not merge.** Base `m1/review-fixes` at `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575` (head of draft PR #93). Head `b6r1/integration-final`, tip `<FINAL-TIP-SHA>` (today `9025f8702aa7cf1590f536c656a9194af8593ab7` plus the AppArmor fix commit `<APPARMOR-FIX-SHA>`). At `9025f87`: 33 linear commits, 0 merge commits (`git rev-list --merges --count 5d5a40d..9025f87` = 0); `5d5a40d` is an ancestor of the head (Council `pr89-conflict-r1` condition 4). Diff size at `9025f87`: `git diff --shortstat 5d5a40d 9025f87` = 83 files changed, +18345/-447. Every path in the diff is b6r1 work (see the read-only checks file `PR-b6r1-CHECKS.md`).

> **Custody disclosure: custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53).** This applies to the diagnostic clone (`jarvis-b6r1-diag-261212`), the formal Clone A run and the Clone B V9 run (`jarvis-b6r1-v9-261212`). For those runs Claude (AI) copied `prepare.out` to the owner's USB drive, verified the copy's SHA-256 and wrote `custodian-confirmation.txt`. No independent human custodian attested. Reviewers may treat this evidence as weaker and may require a re-run with a human custodian. **Exception: Clone A run 5's custody WAS owner-confirmed** (human, 2026-12-11T21:19:03Z; `prepare.out` sha256 `5e26fa21a713c0ade206e1af3cad9cd3a9e429104e03efca6ce22d889ed471cc` archived to the owner's USB). Run 4's `prepare.out` (sha256 `8d5a3a80...8e0e`) was also archived by the owner, after that run had timed out.

How the head relates to the reviewed code:
- `6fbec6f` has the same tree as `e0be1c6` (tree `3e922f4e1f72145378f10da66fe6a6caf046b7e6`): the independently reviewed `c5799d9` plus one CLAUDE.md-only commit. The stack was moved with `git rebase --onto 5d5a40d 451ae27`. The duplicate of `c5799d9` (Linux test fixes) was dropped because `5d5a40d` already contains it. REVIEW-INTEGRATED and the Windows full suite therefore apply to `6fbec6f`.
- `35b4241`, `d9d8215` and `9025f87` change tests only (4 test files, +14/-5 against `6fbec6f`). REVIEW-CLONEA-CANDIDATE: **PASS** at `9025f87` (contract r2.8; kit hashes recorded there).
- `<APPARMOR-FIX-SHA>` adds one read rule to `deploy/apparmor/jarvis-state` plus the matching B-T22 expected-list line, and any further path-specific `r` rules the census proves are needed (COUNCIL-b6r1-a14-apparmor-r1). Independent review of the exact candidate: `<APPARMOR-REVIEW>`.

Contract: `CONTRACT-B6-R1.md` **revision 2.8** (A7 text from COUNCIL-b6r1-a7-pycache-r1). **Revision 2.9 is pending**: it adds the §8.4 AppArmor text and final rule listing required by COUNCIL-b6r1-a14-apparmor-r1. Final revision: `<CONTRACT-REV-FINAL>`.

## Summary

This PR holds the reviewed code for two blockers, plus two smaller changes that the owner approved alongside them.

1. **B6 enrollment (`jarvis-safety-enroll`).** Runbook Stage 5b is a STOP box today because there is no reviewed way to enroll the B6 safety store on a real host. This PR adds the root-only enrollment command (`prepare`, `commit`, `verify`). It enrolls the store once, on a fresh host, in a new layout ("protocol 2"). It checks every precondition before it writes anything. It keeps HALT asserted the whole time. It refuses any state it does not recognize (exit 4), and it resumes cleanly after a crash at any step (exit 3, then a re-run).
2. **F-093/F-094 remedy, revision R1.**
   - **F-093:** today the `jarvis` daemon account owns its own protected state (audit log, autonomy, ledger, recovery stores). A compromised daemon could therefore rewrite its own audit trail. R1 moves that state to a separate account, `jarvis-state`, and to a separate service, the **state writer**. `jarvis` processes can no longer open those files. They reach them only through a small, fixed set of typed requests over a local socket ("verbs": append an audit row, lower autonomy, trip the kill switch, ledger lookup/claim/complete/fail, sweep pass, safety status). No verb arms the system, raises autonomy, resets, deletes, rewrites or clears anything. Every writer reply is authenticated by kernel-attached credentials.
   - **F-094:** the reconciliation sweep could not pass preflight because its unit has a read-only workspace. **P1** adds a role-scoped preflight. Only the literal `reconciliation_sweep` role may run with a read-only workspace. The full profile stays the default, unknown roles are refused, and every other check is unchanged. In R1, the writer accepts a sweep heartbeat (`SWEEP_PASS`) only from the real sweep unit's process (checked by pidfd and cgroup), with YAMA `ptrace_scope` >= 1. A `jarvis` shell calling the socket directly is refused.
3. **Codex-disabled mode (Decision 49).** With `JARVIS_CODEX_BIN=disabled` (exact literal), every Codex dispatch path refuses. `JARVIS_SYSTEMCTL_BIN` keeps its full binding checks. Caller-supplied binary overrides still fail (F-105).

Nothing here is deployed or activated. The Stage 5b, 6, 9b and 15 STOP boxes stay. F-093 and F-094 stay **OPEN** until this is reviewed, merged and verified on the target host.

## Work packages

Linear stack order A -> P1 -> X -> D -> B -> C -> E (Council CQ-8), then CLAUDE.md, then the proof-driven fixes. **[P-LIST]** = file in `FORBIDDEN_RELATIVE` / `SOURCE_ARTIFACTS` (protected kernel file). **[P-DIR]** = other file under `core/`, `security/`, `infrastructure/`. **[NEW P-LIST]** = new file that this PR adds to the protected list.

Kernel files that are **byte-identical** to the base (REVIEW-INTEGRATED section 3): `core/audit_log.py`, `core/autonomy.py`, `core/idempotency.py`, `infrastructure/` (incl. `guards.py`, `persistent_guards.py`), `core/plan_safety.py`, `core/recovery_authorization.py`.

### WP-A: versioned B6 layout (protocol 2, reader role)
- Commits: `fcf3656` (layout), `f6fb9ce` (REVIEW-A finding 2: exact refusal text).
- Files: `core/safety_binding.py` **[P-LIST]** (`MANIFEST_FIELDS_V2`, `STORE_MODE_V2 = 0o1771`, `store_mode_for`, `pin_directory(store_mode=)`, `require_reader`, `manifest_bytes`; protocol 1 is unchanged), `core/safety.py` **[P-LIST]** (`process_latch` / `process_latch_reason`; `KillSwitch._latch` delegates, same lock), `tests/_cp0708_service_worker.py`, `tests/test_safety_layout_v2.py` (new).
- Review: REVIEW-A PASS-WITH-FIXES (reviewed `f2a1896`).

### WP-P1: role-scoped preflight for the sweep (F-094, Decision 48)
- Commits: `326e4d5`, `a892fda` (REVIEW-P1 findings 1-2: census).
- Files: `core/bootstrap.py` **[P-LIST]** (`Runtime.preflight(*, role="full")`), `core/reconciliation_sweep.py` **[P-DIR]** (sole caller of the literal role), `tests/test_bootstrap.py`, `tests/test_preflight_roles.py` (new), `tests/test_reconciliation_scheduler.py`, `tests/test_route_entrypoint.py`.
- Review: REVIEW-P1 PASS, no blocking findings (reviewed `e88029b`).

### WP-X: Codex-disabled mode (Decision 49)
- Commits: `8f382ab`, `d29fc21` (REVIEW-X F-2, F-3, F-6, F-7, F-8).
- Files: `security/exec_verify.py` **[NEW P-LIST]** (`DisabledExecutable`; protected from WP-X on, CQ-5), `core/bootstrap.py` **[P-LIST]**, `core/route_entrypoint.py` **[P-DIR]**, `core/f108_supervision.py` **[P-DIR]**, `tests/test_codex_disabled.py` (new, X-T1..X-T18), `tests/test_cp13_proposal.py` (X-T16).
- Review: REVIEW-X PASS-WITH-FIXES (reviewed `5a5d7d2`; fixes in the second commit).

### WP-D: B6 enrollment command `jarvis-safety-enroll`
- Commits: `fd757ae` (build), `dfe2308` (steps 10/12 per Council D-1; REVIEW-D F-1/F-2 exit-4 fixes), `f4d5994` (REVIEW-D2 N-3..N-7), `1adb5c5` (contract r2.4 labels; README `verify` scope, Council verify-a27 N-2).
- Files: `deploy/cp0708/jarvis-safety-enroll` (new), `deploy/cp0708/README.md`, `tests/test_cp0708_enroll.py` (new), `tests/test_cp0708_enroll_linux.py` (new). The helper `jarvis-safety-maintenance` and `jarvis-death-check` are unchanged.
- Reviewed LF git-blob SHA-256 of `jarvis-safety-enroll`: `1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1` (RESULT-D round 4; recomputed by REVIEW-INTEGRATED at `c5799d9` and by REVIEW-CLONEA-CANDIDATE at `9025f87`; Clone A runs 4 and 5 A3 matched it on the guest). Helper `jarvis-safety-maintenance` LF SHA-256: `c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552`.
- Review: REVIEW-D (PARTIAL) PASS-WITH-FIXES, then REVIEW-D2 PASS-WITH-FIXES with no blocking item (reviewed `15cabe0`). REVIEW-INTEGRATED read the later label-only delta.

### WP-B: state-writer protocol v1 and writer (F-093 R1)
- Commits: `9a7d398` (protocol, writer, units, AppArmor profile), `a4e2841` (AppArmor static checks, Linux/root/clone tests, supervisor seam), `e18297d` (REVIEW-B F1-F7; TRIP normalization per Council trip-sweeprole Q1), `f2e0f85` (REVIEW-B2 N1, N2, L3), `9c25df4` (journal lines `STATE-WRITER-TRIP` / `STATE-WRITER-SWEEP`, F-ALIGN-3).
- Files: `core/state_protocol.py` **[NEW P-LIST]**, `core/state_writer.py` **[NEW P-LIST]**, `deploy/state/jarvis-state-writer.{socket,service}`, `deploy/apparmor/jarvis-state`, three one-line `.gitattributes` (D10), `tests/fixtures/state_units/*`, `tests/test_state_protocol.py`, `tests/test_state_writer.py`, `tests/test_state_writer_linux.py`, `tests/test_apparmor_profile_static.py` (all new).
- Review: REVIEW-B (PARTIAL) PASS-WITH-FIXES, then REVIEW-B2 PASS-WITH-FIXES.

### WP-C: R1 runtime wiring, state client, K-2 SafetyReader
- Commits: `65f7a33` (protection lists in lockstep, CQ-5/CQ-9), `0e26c2b` (state client + SafetyReader), `5b55fbd` (`normalize_trip_args` for TRIP; `rows_truncated`), `1c236ab` (core R1 wiring; P1-T11 per Council Q2), `30ddfca` (REVIEW-C1 F-1..F-8), `d0fd826` (C-T24 constructor allowlist, L/LR tests), `6abeeb7` (sweep sends via `rt.state_client`; xfails flipped), `eb7bc8e` (platform and capability harnesses through the R1 client), `3d4e10b` (allowlist after stacking), `c62d974` (integration: allowlist follows WP-B's `_sweep_pass_admitted` split; morning-report "no row" line only when truly no rows), `7286f0d` (REVIEW-C2 M-1, L-1, L-2, L-3, L-4, L-6).
- Files: `security/scope_guard.py` **[P-LIST]** and `security/protected_state_registry.py` **[P-LIST]** (exactly five new entries each: `core/state_protocol.py`, `core/state_writer.py`, `core/state_client.py`, `core/safety_reader.py`, `security/exec_verify.py`), `core/state_client.py` **[NEW P-LIST]**, `core/safety_reader.py` **[NEW P-LIST]**, `core/bootstrap.py` **[P-LIST]**, `core/mission_runner.py` **[P-LIST]**, `core/route_entrypoint.py` **[P-DIR]**, `core/reconciliation_sweep.py` **[P-DIR]**, `core/f108_supervision.py` **[P-DIR]**, `01-CORE-ENGINE/conftest.py` (F-5 test seam, moved from `tests/conftest.py`), `jarvis_platform/{__main__.py, api/server.py, daemon/intake.py, r1_audit.py (new), report/morning.py, sim/harness.py, tools/computer.py, workspace/approved_repos.py}`, `capabilities/{demo_harness.py, memory_documents_integration_harness.py}`, `capabilities/tests/test_r1_seam_capabilities.py`, tests `_r1_support.py`, `test_state_client.py`, `test_safety_reader.py`, `test_r1_runtime.py`, `test_r1_constructor_allowlist.py`, `test_r1_linux.py`, `tests/platform/test_r1_platform_wiring.py`, `tests/platform/report/test_report_evidence_rows_integ.py`.
- Review: REVIEW-C1 PASS-WITH-FIXES, REVIEW-C2 PASS-WITH-FIXES (fixes in `7286f0d`, recorded in RESULT-fix-C2: 878 passed, 9 skipped, 22 deselected on Windows).

### WP-E: R1 ops and runbook
- Commits: `5f63b22` (Stages 2/5/5b/5c/6/9/9b/12/13/15, writer-stop verifier, tripwire, sync tests), `57b5dcb` (REVIEW-E M-1, M-2, M-3, L-1, L-2, L-5, I-1, I-2, I-3, I-5, I-7).
- Files: `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`, `deploy/env/jarvis.env.template` (`JARVIS_STATE`, `JARVIS_CODEX_BIN=disabled`, `JARVIS_SYSTEMCTL_BIN=/usr/bin/systemctl`), `deploy/state/jarvis-state-tripwire{,.service,.timer}`, `deploy/state/jarvis-verify-stopped`, `deploy/systemd/jarvis-reconciliation-sweep.service`, root `deploy/systemd/jarvis-platform.service`, root `deploy/nightshift/*` (5 files), root `deploy/wsl/bootstrap-in-wsl.sh`, `deploy/wsl/provision-jarvis-kernel.sh`; tests `test_deploy_runbook_sync.py`, `test_sandbox_no_state_mounts.py`, `test_tripwire.py`, `test_verify_stopped.py`, `deploy_nightshift/test_nightshift_host_scripts.py`, `platform/deploy/test_wsl_deploy_w8_w9.py`, `platform/ambient/test_ambient_p3.py`, `platform/deploy/test_enforcement_check_fix.py`.
- Review: REVIEW-E PASS-WITH-FIXES.

### CLAUDE.md (instruction file, Council-ruled text only)
- `04a58f5`: COUNCIL-claudemd-b6r1-r1 line rulings, applied verbatim by script (9 insertions / 9 deletions).
- `6fbec6f`: COUNCIL-claudemd-b6r1-r2 AMEND text (the three `JARVIS_STATE` runtime-semantics bullets), verbatim (3 insertions).

### Fixes found by the Linux run and the VM proofs (after `6fbec6f`)
- `35b4241` (tests only): `tests/test_state_writer.py::test_f3_supervisor_refuses_with_open_sqlite_descriptor` pins `threading.active_count`. On the Linux full run, threads left by earlier tests made the supervisor refuse correctly, fail-closed, with "not single-threaded" before the SQLite check that the test targets.
- `d9d8215` (tests only, Clone A run 3): `test_real_enrollment_verify_and_access` compares the 4-tuple prefix of the 7-field listing (introduced by REVIEW-D2 N-4). The maintenance worker keeps the caller's command-scoped `PYTHONPATH` (CQ-11).
- `9025f87` (tests only, COUNCIL-b6r1-a7-pycache-r1 AMEND (d)): `-B` on the A7 test subprocesses that import from the app tree (state-writer probe, maintenance worker). The enrollment invocation is unchanged.
- `<APPARMOR-FIX-SHA>` (product, COUNCIL-b6r1-a14-apparmor-r1): `/usr/lib/python3.12/ r,` immediately before `/usr/lib/python3.12/** r,` in `deploy/apparmor/jarvis-state` and in B-T22's expected list. Further path-specific `r` rules (locale, zoneinfo) only if the complain-mode census and the enforce retest prove they are needed: `<APPARMOR-FINAL-RULES>`. No abstractions. Any need beyond path-specific `r` requires a separate Council ruling.

### Integrated review
REVIEW-INTEGRATED (independent Opus, read-only) of `c5799d9`: **PASS-WITH-FIXES. The code needs no change.** No blocking defect, no weakened check, no contract boundary crossed. Only WP-A changed the protected kernel files. CQ-5 lockstep holds. The CLAUDE.md text is verbatim. Its blocking items were kit and evidence items: K-1, K-2, K-4 (proof kit), E-1 (Windows full suite), and K-3 before Clone B (contract r2.7 expects `F108_NOT_AVAILABLE_IN_R1` at V9-7). K-1..K-4 and X-T1-linux are applied in the proof kit. E-1 is met (below). REVIEW-CLONEA-CANDIDATE (independent, read-only): **PASS** at `9025f87`, no blocking item.

## VM proof history (disposable linked clones of `jarvis-cleanbase`, HALT asserted throughout)

All runs under HP-AUTH-B6R1-A-261212 (Decision 51). Run folders: `D:\jarvis-work\b6r1\vmproof\runs\`. Each clone was deleted after its run; the protected VMs (`jarvis-gateb2`, `jarvis-cleanbase`) were not modified. Nothing from runs 1-5 is claimed as the formal Clone A proof.

| Run | Folder | Commit | Stopped at | What it found | Fix |
|---|---|---|---|---|---|
| 1 | `jarvis-b6r1-a-261211-20261211T162647Z` | `35b4241` | A2 | **Kit defects.** (a) `A2-env-enroll-compat`: the kit regex `[^#;[:space:]].*(JARVIS_DATA\|...)` consumed the first character, so lines starting with `JARVIS_DATA` never matched (the env exact-line check itself passed). (b) `A2-venv-owner`: `-perm /022` flagged venv symlinks (`lib64`, `bin/python*`), which are always 0777. | Kit `guest/g02-install.sh`: `grep -nE '(JARVIS_DATA\|JARVIS_STATE)' \| grep -vE '^[0-9]+:[[:space:]]*[#;]'`; `find ... ! -type l -perm /022`. |
| 2 | `jarvis-b6r1-a-261211-20261211T162958Z` | `35b4241` | A3 (correct refusal) | **Kit defect (CRLF archive).** The A3 hash check correctly refused: the enrollment script and helper on the clone had CRLF hashes (enroll `23273703...6b6d`, helper `90a47be6...9b42`). The kit used plain `git archive`; the repository has `core.autocrlf=true`, and `deploy/cp0708/` has no LF `.gitattributes` rule. | Kit `lib/B6R1-Common.ps1`: `git -c core.autocrlf=false -c core.eol=lf archive`. The exported enroll script then hashed `1e9bc3c1...97b1` (reviewed). **Finding recorded below** (no LF attribute for `deploy/cp0708/`). |
| 3 | `jarvis-b6r1-a-261211-20261211T163240Z` | `35b4241` | A7 | A7 as real root: 3 failed / 204 passed. The real root enrollment inside `test_real_enrollment_verify_and_access` **succeeded** (exit 0, `ENROLLED`); the test then failed on a 4-tuple vs 7-field listing comparison. 2x `test_a_t10_maintenance_boundaries_protocol_2`: the worker lost its command-scoped `PYTHONPATH`. Both were test bugs. `A7-no-cache` FAIL: `core/` and `infrastructure/__pycache__` were written by test child processes. | Tests `d9d8215`. A7 bytecode: **COUNCIL-b6r1-a7-pycache-r1 AMEND (d)**: `-B` on every A7 test child importing the app (`9025f87`), complete before/after app-tree scans with a zero-cache gate (kit `g07`), contract §7.2 A7 text (r2.8). Then REVIEW-CLONEA-CANDIDATE PASS at `9025f87`. |
| 4 | `jarvis-b6r1-a-261211-20261211T165142Z` | `9025f87` | A8 | A0-A7 PASS (A7: 207 passed, 10 skipped as root; no-cache gate clean). The A8 custodian wait timed out at 180 min (the owner's confirmation arrived later). Nothing was committed; the clone was deleted. | None needed. The custodian wait for later runs was raised to 600 min (COUNCIL-b6r1-diag-custody-r1, Decision 52). |
| 5 | `jarvis-b6r1-a-261212-20261211T211231Z` | `9025f87` | A14-A16 | A0-A13 PASS: A7 207 passed as root; `prepare` exit 0; **owner-confirmed human custody** before commit; `commit` exit 0 (`ENROLLED ... protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT`); A13 `verify` exit 0; CQ-1 `jarvis` reads of the store refused; HALT identity unchanged at every check. **A14: real product defect.** The writer service crash-looped (NRestarts 5) with `Fatal Python error ... No module named 'encodings'`. The AppArmor profile `jarvis-state` granted `/usr/lib/python3.12/** r` but not the directory entry `/usr/lib/python3.12/` itself. Further denials were seen for `/usr/lib/locale/locale-archive`, `/usr/lib/locale/C.utf8/LC_CTYPE`, `/etc/locale.alias` and `/usr/share/zoneinfo/Etc/UTC`. The static test B-T22 could not catch this, because its expected list matched the defective profile exactly. | **COUNCIL-b6r1-a14-apparmor-r1: APPROVE with conditions.** Complain-mode census on a disposable diagnostic clone; only path-specific `r` rules (first `/usr/lib/python3.12/ r,`); no abstractions; enforce retest A14-A16 with zero `jarvis-state` DENIED and no audit-loss notices; A17-A27 rehearsal on the diagnostic clone (A23 dry-run flags fixed; A20/A20c also reject `STATE-WRITER-SWEEP`); contract §8.4 text (r2.9); independent review; formal Clone A restarts at A0 on a fresh clone. Fix commit: `<APPARMOR-FIX-SHA>`. |
| diag | `jarvis-b6r1-diag-261212` | `<APPARMOR-FIX-SHA>` | | Complain-mode census, enforce retest A14-A16, A17-A27 rehearsal. **Diagnostic only, not proof evidence. custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53).** | `<DIAG-REHEARSAL>` |
| formal A | `jarvis-b6r1-a-<date>` | `<FINAL-TIP-SHA>` | | Formal Clone A from A0. **custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53).** | `<CLONE-A-RESULT>` |
| B V9 | `jarvis-b6r1-v9-261212` | `<FINAL-TIP-SHA>` | | Clone B V9 (Decision 50 HALT release on this one clone only; HP-AUTH-B6R1-V9-261212). **custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53).** | `<CLONE-B-V9-RESULT>` |

Kit changes for the A14 ruling (backups `.bak-r4` in `vmproof\guest\`): `g23-tripwire.sh` dry run is now `--dry-run --assume-halt-absent --since-boot` (contract §7.2), with new `A23-alert-exec` and `A23-alert-reasons` checks and an `A23-allowlist` evidence source; `g20bc-sweep-peers.sh` `A20c-no-sweep` also rejects `STATE-WRITER-SWEEP`, and A20c(5) checks the `sys.path` of a real `python -c` invocation (`A20c-5-covers`); `g20-f094.sh` `A20-no-sweep-pass` also rejects `STATE-WRITER-SWEEP`.

**Finding (new, for the register): `deploy/cp0708/` has no LF `.gitattributes` rule.** The repository uses `core.autocrlf=true`, so a plain `git archive` or checkout on Windows produces CRLF copies of `jarvis-safety-enroll` and `jarvis-safety-maintenance`, whose hashes do not match the reviewed LF blobs. The real deploy script already exports with `core.autocrlf=false`, and the enrollment A3 hash check refuses a CRLF copy (fail-closed, run 2). `deploy/state/`, `deploy/apparmor/` and `tests/fixtures/state_units/` do have `eol=lf` rules (D10). Adding a rule for `deploy/cp0708/` is not part of this PR; it is recorded as an open item.

## Council rulings applied

- **COUNCIL-b6-enroll-design-r1 (Q1-Q7).** Approved the enrollment design with amendments. Q3 rejected the VM step that removed HALT; HALT-absent refusal is proven only hermetically (D-T4). Q4: the amended proof may run on a disposable linked clone of `jarvis-cleanbase` after independent review and a recorded HP authorization. Q7: exit 4 for unknown or unsafe states; HP confirms custody and writer quiescence; Decision 47 is carried in the draft PR.
- **COUNCIL-f093-remedy-design-r1 (O-1..O-8).** O-1 AMEND: use K-2 (authenticated `SAFETY_STATUS` from the writer) and reject K-1's world-readable DB, witness and sidecars. O-2a APPROVE: relocate the default safety path in R1. O-2b REJECT releasing the P1 hold under Decision 47 alone (released later by Decision 48). O-3 REJECT V9 under Decision 47 (later narrowed by Decision 50). O-4 AMEND: bind the real `systemctl`; keep the Codex blocker unless a separately approved disabled mode exists (Decision 49). O-5 AMEND: on WSL2, accept verified AppArmor absence for HALT-asserted DAC evidence; require verified enforcement before arming. O-6 APPROVE narrowing the `/srv/jarvis/safety` write paths, with the R1 amendment of Decision 24 recorded in this PR. O-7 APPROVE drafting register candidates. O-8 AMEND: proceed with the branch-only build after one reconciled contract.
- **COUNCIL-b6r1-contract-r1 (CQ-1..CQ-10).** CQ-1 APPROVE store mode `root:jarvis-state 01771`. CQ-2 AMEND writer authentication (per-reply `SCM_CREDENTIALS`). CQ-3 AMEND: refuse `SWEEP_PASS` fail-closed without `SO_PEERPIDFD`; bind by cgroup, not by signal probe. CQ-4 APPROVE the V9 release scope. CQ-5 AMEND: exact `disabled` sentinel; protect `security/exec_verify.py`. CQ-6 APPROVE `jarvis-peer:` actor attribution. CQ-7 APPROVE the five NTI deviations (listed below). CQ-8 AMEND: local linear stack A -> P1 -> X -> D -> B -> C -> E, no `--no-ff` merges. CQ-9 AMEND: the objection log stays outside the R1 writer. CQ-10 AMEND: build only after the amended contract passes independent review; human custodian confirmation before commit (**overruled by the owner for three VM runs, Decision 53**).
- **COUNCIL-b6r1-contract-r2 (CQ-11, CQ-12).** CQ-11 APPROVE fetching exactly five hash-locked pure-Python wheels on the Windows host for Clone A. CQ-12 AMEND: a bounded R1 audit summary for oversize post-dispatch results; the ledger keeps the original fingerprint.
- **COUNCIL-b6r1-d1-sidecar-r1.** APPROVE D-1 as a contract revision: steps 10 and 12 run one `SELECT count(*) FROM sqlite_master` after the WAL pragma, before the live sidecar checks. Exact Clone A proof conditions (A7 with `-s`, SIGKILL interruption cases). Post-close read-back or relaxed file policy is prohibited as a substitute.
- **COUNCIL-b6r1-trip-sweeprole-r1.** Q1 AMEND: TRIP text is normalized to at most 500/100 characters, never refused. Q2 APPROVE option (a): the only production `.preflight` call with an argument is `rt.preflight(role="reconciliation_sweep")` in `run_one_sweep`, plus one exempt protocol declaration.
- **COUNCIL-b6r1-verify-a27-r1.** N-1 AMEND: A27 expects exit 1 from the `enroll commit` re-run. N-2 AMEND: run `verify` before Stage 5c, and after activation only in the authorized offline Stage 12 restore procedure (README sentence verbatim).
- **COUNCIL-b6r1-a7-pycache-r1.** AMEND (d): keep the enrollment invocation `sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll`; `-B` on every A7 test subprocess that imports from the app tree; complete before/after app-tree inventories with a zero-cache gate; contract §7.2 A7 text; independent review of the exact candidate before re-running Clone A (REVIEW-CLONEA-CANDIDATE PASS).
- **COUNCIL-b6r1-a14-apparmor-r1.** APPROVE with conditions (see run 5 above). Run 5 remains evidence for `9025f87`; the formal Clone A proof restarts at A0 on a fresh clone bound to one independently reviewed candidate. Dissent recorded: run 5's five paths are a starting list only, a generic tripwire alert can also come from audit suppression, and the live enforce retest and later proof outcomes remain unverified until run.
- **COUNCIL-b6r1-diag-custody-r1.** DENIED AI-only custodian confirmation, even for the diagnostic clone; allowed Claude to copy `prepare.out` to the owner's USB and verify the hash for the owner to confirm; APPROVED `-CustodianWaitMinutes 600` for formal A and B. **The owner then overruled the denial for three runs (Decision 53).**
- **COUNCIL-claudemd-b6r1-r1.** P1 APPROVE; WP-X AMEND; WP-E Environment AMEND; WP-E deployment status AMEND; WP-E runbook count AMEND; `JARVIS_STATE` runtime semantics DEFER. Applied verbatim in `04a58f5`.
- **COUNCIL-claudemd-b6r1-r2.** AMEND: the three deferred `JARVIS_STATE` runtime bullets, inserted after the R1 Stage 5 template bullet. Applied verbatim in `6fbec6f`.
- **COUNCIL-pr89-conflict-r1.** Option (b) for #89. Condition 4: base this blocker PR on `m1/review-fixes` at the verified #93 head, with that commit an ancestor of the blocker head and only b6r1 work in the diff. Met by `b6r1/integration-final` (re-checked at `9025f87`; re-check at `<FINAL-TIP-SHA>` before push).
- **COUNCIL-open-items-pr-decisions-r1, section 8f.** Scope, authority, evidence and conditions follow that template (section "Scope, authority and conditions" below). The Decision line itself is the owner-approved text (Decision 54(b)).

## Evidence

| Item | Result | Source |
|---|---|---|
| Windows full hermetic suite, integration tree (`c5799d9`; same tree as `6fbec6f`) | **5595 passed, 0 failed** over 21 chunks (kernel 3584 passed; capabilities 318; 19 platform chunks). Every chunk rc=0. Ended 2026-12-11T17:42:21. Satisfies REVIEW-INTEGRATED E-1. Not re-run on the later test-only commits or the AppArmor fix. | `logs\integ-c5799d9\SUMMARY.txt` |
| Windows targeted, AppArmor fix (worktree, before commit) | `tests/test_apparmor_profile_static.py` + `tests/test_deploy_runbook_sync.py`: 44 passed | RESULT-a14-apparmor section 0b |
| Integrated independent review | PASS-WITH-FIXES, no code change needed | REVIEW-INTEGRATED |
| Clone A candidate review (`9025f87`, contract r2.8, kit hashes) | PASS, no blocking item | REVIEW-CLONEA-CANDIDATE |
| AppArmor fix review (exact integrated candidate) | `<APPARMOR-REVIEW>` | |
| Per-WP independent reviews | A, X, D/D2, B/B2, C1/C2, E: PASS-WITH-FIXES (fixes in this stack). P1: PASS | REVIEW-*.md |
| Windows targeted runs at integration (17 targets) | all green after the C-T24 allowlist and `_s_evidence` fixes | RESULT-integration, REVIEW-INTEGRATED section 1 |
| M1 base `5d5a40d` Linux full | 4573 passed, 0 failed | LOGBOOK-M1 2026-12-11 17:26 |
| Linux full hermetic suite on `6fbec6f` | **5516 passed, 1 failed, 230 skipped.** The only failure was `tests/test_state_writer.py::test_f3_supervisor_refuses_with_open_sqlite_descriptor` (test isolation; the supervisor refused correctly, fail-closed). Fixed test-only in `35b4241`. | `D:\jarvis-work\linux-runs\b6r1-final-6fbec6f\` |
| Linux targeted on `35b4241` | `test_state_writer.py` + `test_state_writer_linux.py` + `test_state_protocol.py`: **163 passed, 0 failed** | `D:\jarvis-work\linux-runs\b6r1-final-35b4241-t\` |
| Linux full hermetic suite on the final tip `<FINAL-TIP-SHA>` | `<LINUX-FULL-FINAL>` | |
| Clone A runs 1-5 | Not proof; see "VM proof history". Run 5 reached A13 (real enrollment `prepare`/`commit`/`verify` as root, human owner custody) and found the A14 AppArmor defect. | `vmproof\runs\` |
| Diagnostic clone `jarvis-b6r1-diag-261212` (census, enforce retest, A17-A27 rehearsal) **custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)**; diagnostic, not proof | `<DIAG-REHEARSAL>` | |
| Formal Clone A (enrollment + R1 proof from A0, HALT asserted throughout; HP-AUTH-B6R1-A-261212) **custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)** | `<CLONE-A-RESULT>` | |
| Clone B V9 (`jarvis-b6r1-v9-261212`, Decision 50 HALT release only; HP-AUTH-B6R1-V9-261212) **custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)** | `<CLONE-B-V9-RESULT>` | |
| WSL2 `jarvis-kernel` proofs | NOT RUN (contract 7.4) | |

Linux-only (L) and Linux-root (LR) tests: the L tests ran in the Linux full run on `6fbec6f`. The LR suites ran as real root in Clone A A7 (runs 4 and 5: 207 passed, 10 skipped, no failure). The remaining L tests run as `jarvisadmin` at A28 in the formal Clone A proof.

## Deviations accepted

Each deviation fails closed; none weakens a check.

**CQ-7 NTI deviations (Council-approved within Decision 47):** (1) a typed writer instead of NTI non-owner reads and the journal-mode switch; (2) the B6 store stays at `/srv/jarvis/safety`; (3) `SWEEP_PASS` instead of observe/publish; (4) R2/R3 deferred; (5) recovery and F-108 refused in R1. Also carried, as contract section 6 requires: the R1 amendment of Decision 24's reason (O-6, N-12) and the order "#83 before #84".

**WP-A (RESULT-A; accepted by the lead):**
- D-A1: the protocol-1 `store()` keeps its exact `pin_directory` call (adopted as A-T14).
- D-A2: A-T10 lives in the new test file; WP-A did not edit `test_cp0708_maintenance.py`. (That file was later edited only by the test-only proof fixes `d9d8215` and `9025f87`, listed above.)
- D-A3: any `protocol_version` other than exactly int 1 or int 2 selects the protocol-1 field list, which then refuses it.
- D-A4: extra helpers (`store_mode_for`, `_proc_self_status` seam, shared `_manifest_fields` / `_manifest_binding`).
- D-A5: `pin_directory` validates `store_mode` before the platform check.
- D-A6: `process_latch` with a missing, empty or non-str reason still latches, with a fixed reason (stricter).
- D-A7: `manifest_bytes` accepts an os.PathLike `db`.
- D-A8: `require_reader` also refuses `reader_uid <= 0` or a non-int.

**WP-P1 (RESULT-p1):** runbook not edited (WP-E owns it); `tests/test_bootstrap.py` shared preflight double updated for the role keyword; HALT wording-parity tested with a status double; CLAUDE.md wording later ruled by COUNCIL-claudemd-b6r1-r1.

**WP-X (RESULT-codex-disabled section 4):** no audit row for the `CODEX_DISABLED` refusal (X-T8); F-108 supervision refuses only non-service steps; `core/continuous_cycle.py` (frozen) labels the refusal "preflight refused" (disclosed, not fixed; X-T12 pins the wording); `service_step=True` is passed only in disabled mode for a service step, so the enabled-mode call is byte-identical.

**WP-D (RESULT-D):**
- D-1: one schema read after the WAL pragma (SQLite creates `-wal`/`-shm` at the first read, not at the pragma). Approved as a contract revision by COUNCIL-b6r1-d1-sidecar-r1; Clone A A7 must prove it.
- D-2: order root -> usage -> helper load -> ACL -> anchor lock -> C3; nothing is written before the lock.
- D-3: the root check runs before argument parsing.
- D-4: strengthening checks (fixed app path and `-I`; account uniqueness; exact env lines; `suid_dumpable`; duplicate options).
- D-5: argparse requirements; 64 lowercase hex characters.
- D-6: `verify` accepts INSTALLED only with the exact canonical INTENT fields.
- D-7: `verify` includes the B0 re-run, so it exits 4 while any `jarvis-state` / `jarvis` process or JARVIS unit is active (matches Council verify-a27 N-2).
- D-8 to D-14: output order when already enrolled; child error `detail`; S0 classify handling; test seams; local `json.dumps` for evidence lines; Windows fsync emulation (tests only); git mode 100644 (always run as `python3 -I <path>`).

**WP-B (RESULT-B):** D1 (state socket on the main thread, because `IdempotencyLedger` is thread-bound); D2 superseded by Council trip-sweeprole Q1; D3 (wrong hex length = `ERR_MALFORMED`); D4 (reply id echoed only if it is 32-hex); D5 (read-side truncation shape); D6 (`AUDIT_READ_RECENT` columns; over-cap reply = `ERR_REPLY_TOO_LARGE`); D7 (supervisor keeps stdio fds); D8 (server deadline = 10 s reply-send timeout); D9 (extra store-file checks at startup); D10 (three `.gitattributes`, `eol=lf`); D11 (status-child test seam); D12 (B-T11 LR points to clone step A27).

**WP-C (RESULT-C):**
- D-C1: the F-5 seam also removes `JARVIS_STATE` from the test environment; it moved to `01-CORE-ENGINE/conftest.py` (REVIEW-C2 M-1).
- D-C2: CONNECT/SOCKET_PATH failures raise `StateWriterUnavailable` even for writes; TRIP reports FAILED.
- D-C3: TRIPPED without status confirmation gives `UNCERTAIN` / `NO_DURABLE_HALT_CONFIRMED`.
- D-C4: audit reads return an `AuditRows` list with `.rows_truncated`.
- D-C5: no manifest writer identity = every reply unauthenticated.
- D-C6: `tools.interpreter_trace` reports a HIGH filesystem-sink finding at `core/state_client.py` `_OsOps.open_dir`. The path is the constant `/run/jarvis-state`. Disclosed, not suppressed.
- D-C7: new `jarvis_platform/r1_audit.py` outside the WP-C list (reviewer: ACCEPT on substance; L-5 open).
- D-C8: `approved_repos.py` also treats `JARVIS_STATE` as protected (adds a refusal only).

**WP-E (RESULT-E):**
- D-E1: the runbook Stage 2 group predicate is written as valid bash. After REVIEW-E L-1 it uses the contract r2.5 8.1(a) text verbatim.
- D-E2: Stage 2 table rows and the "must be exactly" sentence updated to layout v2.
- D-E3: Stage 6 text changed to "UNVERIFIED until the clone A proof (step A17)".
- D-E4: `jarvis-backup` is left unchanged. It STOPs on an R1 host because the audit pair is missing. A separate root block backs up state and safety. **Open item, below.**
- D-E5: tripwire details (exit 1 on alert; fail closed on an unreadable journal; allowlist; `--since-boot`, `--journal-input`). After REVIEW-E M-1 it reads the kernel and audit transports.
- D-E6: `jarvis-verify-stopped` treats a malformed ControlGroup as unverifiable -> HALT + exit 1.
- D-E7: `deploy/state` units are whole-file mirrors; exact-file-set sync test.
- D-E8: the E-T3 sweep unit diff is pinned by directive list.
- D-E9: two files outside the WP-E list edited because they pinned the old text (`test_ambient_p3.py`, `test_enforcement_check_fix.py`).

**Integration:** one mechanical conflict in `jarvis_platform/report/morning.py` `main()`. Both intents were kept: #93's trusted `sources` parameter, plus WP-C's `_main_records` split. REVIEW-INTEGRATED section 2, item 7 confirms it.

**Proof custody (owner overrule):** contract CQ-10 and COUNCIL-b6r1-diag-custody-r1 require a human custodian's dated confirmation of `prepare.out` before `commit`. For the diagnostic clone, formal Clone A and Clone B V9, the owner overruled that requirement (Decision 53): Claude copied `prepare.out` to the owner's USB drive (E:), verified the SHA-256 and wrote `custodian-confirmation.txt`, which states that it is AI-attested. Claude had declined to self-approve custody before the owner's explicit overrule (Decision 52). Nothing else was waived: HALT stayed asserted except V9-3 under Decision 50.

## Disclosures

- **custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)** for the diagnostic, formal Clone A and Clone B V9 runs. Run 5's custody was owner-confirmed. Reviewers may require a re-run with a human custodian.
- **F-093 and F-094 stay OPEN** until reviewed, merged and verified on the target host. Stage 5b, 6, 9b and 15 STOP boxes stay. The writer units are marked "NOT AUTHORIZED for deployment ... Do not enable."
- **`/route` refuses every step in R1 (W17).** `python -m core.route_entrypoint` always goes through `f108_supervision.supervise()`, which returns `F108_NOT_AVAILABLE_IN_R1` first. The `/route` skill therefore does not work on an R1 host. Recovery is also refused in R1 (`RECOVERY_NOT_AVAILABLE_IN_R1`) until writer recovery verbs are designed and reviewed (contract 9.2 item 11).
- **AppArmor profile defect found by the VM proof (run 5, A14).** The reviewed profile was missing a directory-entry read rule, so the writer could not start under enforce. Static review and B-T22 did not catch it. The fix is limited to path-specific `r` rules (COUNCIL-b6r1-a14-apparmor-r1). The rule set is kernel- and distro-specific (Ubuntu 24.04, Python 3.12) and is proven only on the VM clone.
- **WSL2 items are UNVERIFIED (contract 7.4):** AppArmor presence and enforcement, `SO_PEERPIDFD`, cgroup v2 `cgroup.events`, the `/dev/kmsg` transport, writer authentication and pidfd liveness on the Microsoft kernel, YAMA `ptrace_scope`, SAME_AS_ROOT and store self-bind, `AppArmorProfile=` when AppArmor is absent, and SQLite sidecar mode and owner. On WSL2, ENFORCED means "against the `jarvis` uid inside the distro" only. V9 never runs there.
- **Writer authentication (CQ-2) is UNVERIFIED** on each target until proven there (A16 on Clone A).
- **Windows full suite not re-run on the final tip.** The commits after `6fbec6f` are test-only, plus the AppArmor profile line(s) and the B-T22 expected list; targeted Windows tests pass.
- **`deploy/cp0708/` has no LF `.gitattributes` rule** (finding from run 2; open item, not fixed here).
- **D-E4 open item:** an R1 data-only `jarvis-backup` variant is not written. The current script STOPs on an R1 host.
- **REVIEW-C2 L-5 is open (non-blocking):** `jarvis_platform/r1_audit.py` duplicates the client's reply validation instead of using `RemoteAuditLog.read_recent` / `read_by_correlation`.
- **Enforcement claims.** Nothing here is claimed ENFORCED until proven on the target. The AppArmor, sweep-binding and tripwire evidence will be kernel-specific (the Ubuntu 6.8 VM clone). The sweep binding rests on the root-owned entry point, its unit cgroup and process isolation; the writer cannot verify the sweep's preflight itself (9.2 item 7). The HALT check and the heartbeat commit are not atomic (Council dissent). K-2 makes the writer a common dependency: writer loss halts everything, and writer compromise can misreport both DB and witness evidence (9.2 item 1). The `01771` store lets any local user stat known names (9.2 item 4). The R1 `ptrace_scope` blocker can keep WSL2 at no-GO until YAMA is available (9.2 item 16). The cp0708 interlock is incompatible with layout v2 and stays uninstalled, so `RESTART_BLOCK` has no service effect (9.2 item 13). The objection log stays outside the writer (CQ-9, under F-002).
- **REVIEW-X F-4:** in disabled mode, `executable_identity_bound=True` and `mode=FD_BOUND` describe the systemctl binding only.
- **Other review notes (non-blocking):** the C-T36 writability check is weak (REVIEW-INTEGRATED section 4). `01-CORE-ENGINE/conftest.py` now ships in `JARVIS_APP` and is not in `FORBIDDEN_RELATIVE` (unchanged status; it could be protected later). Never list `tests/platform/test_r1_platform_wiring.py` before `tests/platform/brain` in one pytest invocation: that gives 18 `b6_binding` fixture errors, which predate B6. Full default-order runs are not affected.

## Stack / merge order

This PR is the last in Javed's order: #82 -> #86 -> #81 -> #87 -> #85 -> #80 -> #83 -> #84 -> #89 -> #90 -> #91 -> #92 -> #93 -> **this PR** (COUNCIL-pr89-conflict-r1 condition 3; contract section 6 "#83 before #84"). Base: `m1/review-fixes` (#93). Stays draft. No merge, no master, no force push.

## Owner decision records (carried as Decision 47 requires)

> **Decision 47 (2026-12-11): build the B6 enrollment command and the F-093/F-094 remedy now.** APPROVE (chat answer to the blockers question, 2026-12-11): build both blockers' real fixes now, on branches only: (1) a reviewed B6 enrollment command (B0-B3 ceremony) so runbook Stage 5b can be lifted after review; (2) the F-093/F-094 remedy following the NTI design (Council r1 + r2 addendum, NTI runs 1-3). Opus design, build and independent review; proof on a disposable VM clone, then the WSL2 jarvis-kernel host; draft PRs only. Reverses Decision 20 (STOP) and Decision 32 / Council r2 rec 13 (DEFER) for implementation only. NOT authorized: weakening checks, exempting protected state, removing HALT, merging, master. Protected-file changes; each PR carries this record. F-093/F-094 stay OPEN until reviewed, merged and verified.
> Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

> **Decision 48 (2026-12-11): release the P1 hold.** APPROVE releasing P1's implementation hold behind the F-090 review/Council/commit sequence and the F-092 review (COUNCIL-f093-remedy-design-r1 O-2b asked for an explicit owner decision). P1 (role-scoped preflight for the F-094 sweep) may be built now on a branch with independent Opus review: literal sweep role only may proceed with a read-only workspace; full-profile default, unknown-role refusal, every other gate and Stage 9b confinement preserved. F-090/F-092 records stay open; no merge.
> Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

> **Decision 49 (2026-12-11): reviewed Codex 'disabled' binding mode.** APPROVE building a reviewed, explicit Codex-disabled mode (COUNCIL-f093-remedy-design-r1 O-4) instead of binding a real Codex binary (Decision 42 freeze stays): protected-code change; every Codex dispatch path refuses when disabled; JARVIS_SYSTEMCTL_BIN keeps the full binding checks (real /usr/bin/systemctl); caller-supplied binary overrides still fail (F-105); tests prove each. Branch only, Opus review.
> Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

> **Decision 50 (2026-12-11): one-time HALT exception for one disposable VM clone (V9).** APPROVE, as a narrow exception to Decision 47's HALT rule: on ONE named, disposable linked clone of jarvis-cleanbase (never jarvis-gateb2, cleanbase itself, or the jarvis-kernel host), HALT may be removed by the proof script to run V9 (real preflight GO + sweep heartbeat), following the release procedure incl. any restart interlock; the clone is then deleted. Everywhere else HALT stays asserted; on the real host the owner removes HALT himself.
> Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

> **Decision 51 (2026-12-11): HP authorizations for the B6/R1 VM proofs.** APPROVE as worded: HP-AUTH-B6R1-V9-261212 (Decision 50 HALT removal only on clone jarvis-b6r1-v9-261212, V9 proof only, HALT re-asserted, clone deleted) and HP-AUTH-B6R1-A-261212 (Decision 47 enrollment + proof steps on disposable jarvis-b6r1-a-<date> clones, HALT asserted throughout). Records: D:\jarvis-work\b6r1\vmproof\hp-records\. If the V9 run happens on another date, a new authorization is required.
> Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

> **Decision 52 (2026-12-12): custody handling for tonight's VM proofs.** Aditya (owner) approved in chat: (1) for the DIAGNOSTIC clone jarvis-b6r1-diag-261212 only (rehearsal, not proof), Claude may copy prepare.out to the owner's USB drive and SHA-256-verify it, labelled 'diagnostic only, NOT a custodian confirmation' - subject to COUNCIL-b6r1-diag-custody-r1; formal Clone A and Clone B keep the human custodian confirmation. (2) formal runs may wait up to 600 minutes for the custodian (-CustodianWaitMinutes 600). Claude declined the owner's offer to self-approve the formal custodian step (contract CQ-10; human custodian rule).
> Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

> **Decision 53 (2026-12-12): OWNER OVERRULE: AI-attested custody for tonight's B6/R1 VM proofs.** Aditya (owner), in chat, after being told the consequences ('I don't care. I trust in you... Let's do this.'), overrules contract CQ-10 (human custodian confirmation before commit) and COUNCIL-b6r1-diag-custody-r1 for three runs only: the diagnostic clone jarvis-b6r1-diag-261212, formal Clone A, and Clone B V9 (jarvis-b6r1-v9-261212). For these, Claude copies prepare.out to the owner's USB drive (E:), verifies the copy's SHA-256, and writes custodian-confirmation.txt stating plainly that Claude (AI) did so under this decision and that no independent human custodian attested. Every affected result and the blocker PR are labelled 'custody: AI-attested, not independent (owner overrule, Decision 53)'. Reviewers may treat this evidence as weaker and may require a re-run with a human custodian. Nothing else changes: HALT stays asserted except V9-3 under Decision 50; no other rule is waived.
> Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

> **Decision 54 (2026-12-12): overnight operation.** (a) Laptop kept awake on AC (standby/hibernate AC = never; prior settings saved in D:\jarvis-work\scripts\powercfg-before-1212.txt, restore when done) and Windows Update paused 1 day. (b) Blocker draft PR Decision section APPROVED as written: 'Decided by: Aditya (owner) 2026-12-11/12: build and propose under Decisions 47-53 (incl. Decision 53 AI-attested custody for the VM proofs). Second-person check: pending (Javed).' (c) Further real defects found overnight: fixer + independent review + Council ruling per fix, then continue (product code included).
> Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Scope, authority and conditions (COUNCIL-open-items-pr-decisions-r1 §8f template)

Scope for this draft: protected kernel files `core/safety_binding.py` and `core/safety.py` (WP-A: protocol-2 layout and the shared process latch), `core/bootstrap.py` (P1 role-scoped preflight, Codex-disabled selection, R1 runtime selection and blockers), `core/mission_runner.py` (R1 ledger factory and `R1_LEDGER_FACTORY_MISSING` refusal), `security/scope_guard.py` and `security/protected_state_registry.py` (five new protected entries in lockstep); new protected files `core/state_protocol.py`, `core/state_writer.py`, `core/state_client.py`, `core/safety_reader.py`, `security/exec_verify.py`; protected-directory files `core/route_entrypoint.py`, `core/f108_supervision.py`, `core/reconciliation_sweep.py`; plus the enrollment command `deploy/cp0708/jarvis-safety-enroll` (reviewed LF SHA-256 `1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1`), the state-writer units and AppArmor profile (including the A14 read-rule fix `<APPARMOR-FIX-SHA>`), platform wiring, runbook and ops scripts. Authority: Aditya, Decisions 47, 48, 49 and 50 (Decision 51 records the HP authorizations for the VM proofs; Decision 53 records the AI-attested custody overrule; Decision 54(b) approves the Decision line below). Reason: runbook Stage 5b is a STOP because there is no reviewed B6 enrollment command, and F-093 (the daemon owns its own protected state) and F-094 (the sweep cannot pass preflight with a read-only workspace) are open; evidence is CONTRACT-B6-R1 `<CONTRACT-REV-FINAL>` and the reviews listed above.
Apply the reviewed B6 enrollment and `jarvis-state` writer contract where in scope. Preserve HALT and ScopeGuard. P1 permits a read-only workspace for the literal sweep role only, with the full profile as default and unknown roles refused.
Where Codex-disabled mode is in scope, every Codex dispatch path refuses, caller binary overrides fail, and real `/usr/bin/systemctl` retains full binding checks.
Evidence and conditions: independent Opus reviews REVIEW-A, REVIEW-P1, REVIEW-X, REVIEW-D/REVIEW-D2, REVIEW-B/REVIEW-B2, REVIEW-C1/REVIEW-C2, REVIEW-E, REVIEW-INTEGRATED (PASS-WITH-FIXES at `c5799d9`, no code change needed), REVIEW-CLONEA-CANDIDATE (PASS at `9025f87`) and the AppArmor fix review `<APPARMOR-REVIEW>`; Windows full suite 5595 passed / 0 failed over 21 chunks; Linux full on `6fbec6f` 5516 passed / 1 failed (test isolation, fixed in `35b4241`; targeted 163 passed / 0 failed); Linux full on the final tip `<LINUX-FULL-FINAL>`; diagnostic rehearsal `<DIAG-REHEARSAL>`; disposable-clone proofs Clone A `<CLONE-A-RESULT>` and Clone B V9 `<CLONE-B-V9-RESULT>`, with custody AI-attested, not independent (Decision 53); WSL2 proofs NOT RUN (contract 7.4 items UNVERIFIED); controls: HALT asserted throughout except the Decision 50 clone, no merge, no master; remaining gaps: writer authentication CQ-2 UNVERIFIED until A16, D-E4 R1 data-only `jarvis-backup` not written, REVIEW-C2 L-5 open, `deploy/cp0708/` LF attribute missing, `/route` refuses every step in R1 (W17), recovery and F-108 refused in R1. Lift Stage 5b only after enrollment review. V9 may use only the Decision 50 named disposable clone under the release procedure. Aditya controls real-host HALT release.
Keep draft. F-093/F-094 stay OPEN until reviewed, merged, and verified.

## Decision

Decided by: Aditya (owner) 2026-12-11/12: build and propose under Decisions 47-53 (incl. Decision 53 AI-attested custody for the VM proofs). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_019qUH42WPkuJduC1azDgBY6
