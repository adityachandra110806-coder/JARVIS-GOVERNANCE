# RESULT: interlock v2 proof kit (A27i on Clone A, V9-3-interlock on Clone B, Diag rehearsal) - r12

Status: KIT WRITTEN, aligned to the committed code (b6r1/integration-final tip 07282b1). All dry runs have FAIL count 0
and the HALT lint passes. No VM was started. Governs: D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r1-RULING.md.

## BLOCKER B-1 (needs a Council/director decision; the kit cannot resolve it)
`jarvis-death-check admit()` refuses when HALT or RESTART_BLOCK is present (status 3/4). It runs that check before it
reads the record, and again at the final boundary (Condition 3). Clone A must hold HALT throughout (Condition 6: "Keep
H0 and R0"). The diag clone also holds HALT. So on either clone there can be no admission and no start-gate incident.
The rows that need one are A27i-3a/3b, A27i-4 (clean cycles), A27i-5..8 (abnormal outcomes, tampering, reboot/reset,
writer controls, alert faults) and D-IL-ARMED. All of them are fully implemented. While a flag is present, each one
reports `FAIL BLOCKED-UNDER-HALT` instead of running (`il_admission_possible` in g27i-interlock.sh). Clone A therefore
stops at A27i-3, as the kit convention requires. Possible resolutions, none taken here:
(a) a reviewed proof-only admission variant that reads a proof flag anchor, used only by the probe's ExecStartPre.
Post-stop, the handler and replay would stay production bytes.
(b) a ruling that these rows run on a separately authorized clone with HALT absent.
(c) a ruling amendment.

## Director facts (12:00 message) -> kit
1 TERMINAL line: ilj.py judges `JARVIS-INTERLOCK-TERMINAL mode=... invocation=... class=... rc=...` per mode. The
  handler terminal record is mode=alert naming the failed invocation, exactly one, and its class is checked.
2 unit binding: **deviation, by design.** The kit does not generate a line-48 death-check variant. The inert probe is a
  proof-only drop-in `jarvis-platform.service.d/20-b6r1-probe.conf` on the guarded unit itself. It resets
  ExecStartPre (dropping only the unit's HALT line), re-adds the reviewed drop-in's ExecStartPre lines verbatim (the
  `norb` variant also drops the restart-block line, and its hash is recorded), and swaps ExecStart for the probe.
  Every helper run (admission, post-stop, alert, replay) is then the unmodified reviewed bytes, in the real cgroup with
  the real invocation xattr and the bound alert instance. That is stronger evidence than a variant. Switching to the
  variant approach is a small change to `il_probe_on` if the director prefers it. B-1 applies either way.
3 RELEASED record: ilfix.py encodes with the installed `core.safety_binding.canonical` over the code's RECORD_FIELDS:
  version 2, unit, null invocation and boot.
4 record dir: proof fixtures (`il_fix_release`) move every entry except last-invocation/.lock/.handler.lock to
  /var/lib/jarvis-interlock-archive/b6r1-fixture-<ts>. Both the `--status` census and the move are recorded.
5 restart-block-check 4/0/1: judged (pre-exit 4 plus the exact line from the `jarvis-restart-block-check` stream).
6 `--status` / `--replay ID`: used by il_fix_release (census), A27i-8a (durable pending state) and A27i-8a/8b
  (replay run as a transient root unit, judged twice: the second run must not repeat TRIP).
7 After=jarvis-state-writer.service: left as is (the kit checks drop-ins by exact path and command order, not this line).
8 hashes: the kit takes them only from `-ReviewedInterlockSums <review record>`, never from a builder RESULT. The
  driver compares that record with the commit's blobs before any clone exists, and the guest fills the runbook's four
  `SHA_*` placeholders from it. A review record still has to be produced.

## Ruling condition -> kit step map
| Ruling | Kit |
|---|---|
| C5 Stage 9i "install only the exact reviewed bytes ..." | `il_install`: runs the commit runbook's Stage 9i block VERBATIM (extracted from the H3-hashed runbook). The only edit is the 4 SHA placeholders, filled from the review record. A runtime HALT lint checks the block. Then the kit's own checks: installed custody and hashes incl. the maintenance helper, `systemctl cat` command order (`il_order_ok`), OnFailure, single drop-in, Restart == drop-in (Q-12 = Decision 59), env files (reserved/injection names), alert instance no Wants/Requires on the writer, NoNewPrivileges/AF_UNIX/strict, H0/R0. Used by A27i-0, V9-1i and D-IL-S12-clean |
| C5 Stage 12 uninstall -> verify -> reinstall; residual detection; untripped quiescent fixture | Diag: D-IL-S12-stop (inhibit file, writer stopped + verify-stopped, runbook uninstall block VERBATIM with IN_STAGE12=yes, C8 no-follow absence) -> host `verify` exit 0 VERIFIED -> D-IL-S12-residual -> `verify` exit 1 naming the file -> D-IL-S12-clean (reinstall, no release record) |
| C6 A27i-0-2 | A27i-0 install; A27i-1 real platform: status 3, HALT line from the unit's `sh` pre-command, no rb-check, no admission, no main, post-stop REFUSED_START + handler CALLBACK/TERMINAL REFUSED_START (journal only), no legs, no TRIP, record/marker inventory unchanged; A27i-2 probe (identical): status 4 + exact line from rb-check, same negatives |
| C6 A27i-3-4 | A27i-3h (runs under HALT): norb probe -> death-check's own HALT refusal (status 3, REFUSED_HALT), journal only. This proves the final-boundary recheck. A27i-3a/3b (missing record / PENDING fixture -> ordered incident, one correlated TRIP, authenticated DB/witness read-back, refused again) and A27i-4 (two clean cycles: invocation-bound PENDING, CLEAN after marker claim, zero TRIPs): B-1 |
| C6 A27i-5-6 | 5a nonzero exit, 5b SIGKILL, 5c stop timeout, 5d exit 0 without marker, 5e marker + exit 1, 5f matching marker + SIGKILL, 5g stale marker + exit 1; 6a marker replaced by uid jarvis, 6b in-place byte change, 6c post-stop killed while blocked at the code's `.lock`, 6d orderly reboot (previous-boot CLEAN is admissible), 6e VM reset (previous-boot PENDING -> incident). Each: ordered legs (incident, HALT, RB, TRIP, alert, HANDLED), TRIP correlated by correlation_id + peer_pid + peer_uid, read-back, next start refused: B-1 |
| C6 "first persisted transition from ARMED" | Diag D-IL-ARMED (ARMED/ARMED/false before, TRIPPED after): B-1 |
| C6 A27i-7-8 | 7 writer stopped / masked (runtime) / startup-refusing (runtime drop-in) -> TRIP UNCONFIRMED, flags held, restore + authenticated status; 8a handler fails before its entry point -> sync legs only, visible failure, `--status` pending, replay once, replay again without TRIP; 8b handler killed mid-run (writer frozen) after live /proc read of the TRIP child's creds (Uid/Gid, Groups empty, Cap* 0, NNP 1) -> visible failure, replay; 8c transport badmode/fail/timeout/ok -> UNDELIVERED/DELIVERED: B-1 |
| C6 A27i-9 | probe/transport/fault artifacts removed, drained, runbook uninstall block (IN_STAGE12=no, see F-2), C8 absent incl. maintenance helper, no drop-in left, H0/R0; host `verify` exit 4 |
| C6 V9-3-interlock exact text | v9-03-release.sh, inside the trap after V9-3-RESTART_BLOCK: `il_refusal_case V9-3-interlock 4 rb`. It records boot id + cursor (start marker read back), makes ONE start, waits within a bounded deadline for the job result + a unique handler TERMINAL + handler deactivation, records live manager state before reset-failed, captures with `--cursor` and requires start and end markers + journalctl rc 0. Judged: failed job, exactly one ExecStartPre exited/4, exact line from rb-check, no admission, no main (no main-process line, no ExecStart exit, no Started; the same check FAILS on the diag positive control), no HALT line, post-stop + handler REFUSED_START, no legs, no TRIP, inventory unchanged. Then HALT absent, R0, the same fresh writer pid authenticated with writer_latched=false. Any FAIL -> stop_now inside the trap. V9-8: `il_refusal_case V9-8-interlock 3 halt` |
| C6 positive control in rehearsal | D-IL-V9: the V9 judge on the probe (status 4) and the platform (status 3), plus transient `b6r1-exec-control.service`: `--main=yes` PASS and `--main=no` must FAIL |
| No post-exit systemd values | nothing reads ExecMainPID/InvocationID. Invocation IDs come only from manager journal entries (_PID 1, _UID 0) and _SYSTEMD_INVOCATION_ID |

## Files (sha256; backups .bak-r12 made before any change)
New guest (LF, no BOM): il-lib.sh e5e81924...adfb9, ilj.py dbfe0145...034f, ilfix.py 8ece2a1c...0e0d, probe_daemon.py fa72547a...a1a6, g27i-interlock.sh df8cc889...b5ef, v9-01i-interlock.sh 964e4f60...3bdc
Changed: guest\v9-03-release.sh 093eea98...704c (bak-r12 a30db3b1...57bf); Invoke-B6R1-CloneA.ps1 240b8627...525d (bak 89a56813...e023); Invoke-B6R1-CloneB-V9.ps1 3a435c2b...01d0 (bak e416aaa6...cd38); Invoke-B6R1-Diag.ps1 68c5b83a...fe33 (bak 503e0c8a...ade5); lib\B6R1-Common.ps1 3cc2b363...b546 (bak c5dd0d97...60e9; adds Get-InterlockReview, Send-InterlockReview, Restart-ProofClone); README.md 8ff21e1e...a2d6 (bak 1dc09b02...364d)
Harness: D:\jarvis-work\scripts\Test-InterlockKit-1212.ps1 587b139e...a2d6; inputs D:\jarvis-work\scripts\interlockkit-1212\ t-static.sh 2325f35d...f381, t-live.sh d4d99057...9c20, t_ilj_cases.py 9c628808...e9

## Dry runs (tip 07282b1b7ab5540624a485b89cbb79fd6e033891; logs D:\jarvis-work\b6r1\r12-dry-*.txt)
- Clone A `-DryRun -Commit <tip> -Repo ...final`: HALT lint PASS on 30 files, FAIL count 0
- Clone B `-DryRun -CloneName jarvis-b6r1-v9-261212 -HpAuthorizationRecord ...V9C...`: lint PASS (release script excluded), HP record names clone, FAIL count 0
- Diag `-Pass2 -DryRun -VmMemoryMB 1536`: lint PASS on 27 files (r11 kit unchanged), FAIL count 0
- Diag `-InterlockRehearsal -DryRun -VmMemoryMB 1536`: lint PASS on 32 files, FAIL count 0
- Local: bash -n on all changed shell; ilj pure-parsing suite 32/32 (it caught and fixed a journal-order bug).

## Needs the live test (Test-InterlockKit-1212.ps1, throwaway clone, director runs)
- Real systemd 255 facts the judge depends on: process-exit MESSAGE_ID with COMMAND/EXIT_CODE/EXIT_STATUS for a failing ExecStartPre; INVOCATION_ID on job/result messages; SYSLOG_IDENTIFIER of `+` commands; OnFailure MONITOR_* and ExecStopPost SERVICE_RESULT/EXIT_* values for a pre-command failure (printed by the fake helpers); `ExecStartPreEx` `flags=privileged` form the runbook Stage 9i reads.
- The exact packaged il-lib functions end to end (status-4, probe variants, death-check HALT refusal, status-3) and the failure paths: bogus-cursor capture, expired bounded wait, two invocations in a window, main execution detected.
- mawk extraction of the runbook blocks; il_order_ok on real `systemctl cat`.
- Not coverable there: il_status/writer, real helpers (need enrollment), so V9-3 end to end needs the diag rehearsal.

## Findings for the director
- F-1 B-1 above.
- F-2 The runbook's Stage 12 uninstall names IN_STAGE12=no only for partial installs. A27i-9 retires on the proof clone without the maintenance inhibit and uses that path.
- F-3 The code journals the INCIDENT line and persists the incident before the HALT leg. Condition 3 reads "Attempt durable HALT first ... RESTART_BLOCK second ... preserve a root-owned incident before optional work". The kit accepts incident-line-then-HALT; worth a reviewer look.
- F-4 "Interrupted claim or receipt publication" is exercised at the serialization point (lock held, post-stop killed). Interruption between claim and publication is not deterministic without a code seam; it rests on the hermetic I2-T22.

---

## r2 / kit r13 (COUNCIL-b6r1-interlock-v2-r2; 2026-12-12) - KIT SIDE APPLIED
Branch tip for every dry run: 1573d9c. That is code r2, on top of 3aef123 (runbook and contract r3.1). Backups are `.bak-r13`, taken before any change, for every pre-existing file changed. Blocker B-1 is resolved by Condition 4. No VM was started.

### Condition -> kit
| r2 | Kit |
|---|---|
| C1 alert sandbox | `il_alert_props` (il-lib) checks the effective properties on every Stage 9i install and on the harness stand-in: ProtectSystem=no; ReadWritePaths, ReadOnlyPaths and InaccessiblePaths empty; every ruled hardening line present; no Wants, Requires, Requisite, BindsTo, PartOf or Upholds on the writer. The Linux-root integration test on the enrolled diag clone has two parts. **D-IL-ALERTCTX** (`gd-alertctx.sh` + `il_alertctx.py`) runs systemd-run with the EXACT [Service] properties read from the installed literal instance. It judges `--status` against the record directory's census and expected exit. It records the protected `/etc/jarvis` pin (both flags), the record pin, sandbox mount IDs and NoNewPrivs. It runs the real TRIP child: resuid/resgid, groups [], caps zero, no DESCRIPTORS, the candidate's own parse CONFIRMED, writer journal peer_pid/uid + correlation_id, and authenticated read-back. **D-IL-INTEGRATION** (`g07i ti`) runs the code's `tests/test_cp0708_interlock_v2_integration.py`, with the TRIP and START opt-ins and the census computed on the guest. The literal OnFailure instance is covered by D-IL-V9 (correlated journal-only refusals) and by D-IL-ARMED (an incident whose TRIP reaches the real writer). |
| C2 inventory | `ilj.py inv-scan` / `inv-compare`, used by `il_inventory` / `il_inv_compare` in every unchanged-inventory proof: A27i-1, A27i-2, A27i-3h, V9-3-interlock and V9-8 (through `il_refusal_case`). The rules: the two lock names are recorded separately; an absent lock may appear only as root:root 0600, one link, regular, no ACL, on the record mount; a pre-existing lock keeps its identity and custody; every other entry is compared exactly (identity, custody, sha256); parents are compared by identity and custody, excluding size and times; any scan, stat, xattr or hash error invalidates the observation. Each comparison is cross-checked with the runbook's own `/root/jarvis-il/inventory.py` (written by the first Stage 9i block). Pure cases are in t_ilj_cases.py; real files are tested in t-live T9. |
| C3 stop order | `gd-stoporder.sh` implements the ruled stimulus. Stand-ins `sdprobe-wr` and `sdprobe-pl` (After= edge, delayed ExecStopPost) and `sdprobe-stop.target` (Conflicts + After). Each trial starts both stand-ins and confirms them live, starts the target once from inactive, captures the transaction's jobs and CLOCK_MONOTONIC events, and requires PL-POST-END < WR-TERM. The negative control removes only the edge and requires WR-TERM < PL-POST-END. It runs as diag step D-IL-STOPORDER (3 trials each) and in harness T11 (2 each). A27i-6d keeps the real orderly reboot with the previous-boot CLEAN receipt. Kit operator stops are a blocking stop of the platform alone (`act_stop`). |
| C4 B-1 | **Admission-only fixture** `jarvis-death-check-admit-fixture`. It is installed in /opt/b6r1proof (outside the production set) as root:root 0755 and is hash-pinned: the review record must carry `kit/jarvis-death-check-admit-fixture` (`Get-InterlockReview -WithFixture`, required on Clone A and in the rehearsal). The fixture loads the INSTALLED candidate after verifying its bytes against the reviewed hash pinned in the root-private anchor `/var/lib/b6r1-proof-anchor`. It replaces only the candidate's `flag_states()` (the two admission observations, initial and final) with anchor files. Before each observation it verifies both REAL flags are present. It fails closed on custody, clone name (`jarvis-b6r1-(a\|diag)-...`, never with the V9 marker), the candidate hash, or the effective command (ExecStartPre must be the fixture and ExecStart the inert probe). The probe variant `fixture` is used for -3a/-3b, -3d (the deterministic late flag via `HALT.final`), -4..-8 and D-IL-ARMED. A27i-0/-1/-2/-3h/-3c use the production helpers. Post-stop, alert, status, replay and writer are always production bytes. The inert ExecStart is revalidated by `il_probe_on` and by the fixture before each use, and after each boot (6d/6e-post). A27i-9 removes the anchor, the probe drop-in, the mode file, the transport and the fault drop-ins, makes the fixture non-executable, confirms the base production command, then runs the runbook uninstall with `IN_STAGE12=no` (now permitted by the ruling text). Diag order: D-IL-ARMED is the first incident; then A27i-3hc (3h + 3c) and A27i-3d. No fixture, synthetic record or injection exists on Clone B. |
| C5 F-3 | The judge accepts the incident header before the flag legs, and requires HALT first, RESTART_BLOCK second, then TRIP and alert, each leg once. Durable state is verified separately from journal order by `il_incident_durable`, which reads the `--status` census line for that incident (halt and restart_block CONFIRMED; trip, alert and handler as expected) in every incident row. |
| C6 A27i-6c | **6c1** kills the IDENTIFIED post-stop (live ControlPID with cmdline `jarvis-death-check --post-stop`) while it waits at the kit-held record lock. It records the live PID and manager state, then requires PENDING, no CLEAN and the next start refused. **6c2** is the Linux-root fault harness (`il_fault_attach`). strace on the identified post-stop lets the 1st rename(2)-family call run (marker → `claim-<inv>-*`, rc 0) and suppresses the 2nd (publication to last-invocation) with EIO + SIGKILL. It requires the claim preserved, PENDING, no CLEAN and the next start refused. 6c-points records all three interruption points (I2-T22 stays the publication-exception regression). The harness is live-tested in t-live T10. **Needs `strace` on the clone** (FAIL if absent). |
| C7 follow-ups (kit parts) | The judge requires the death-check's own refusal to use `JARVIS-INTERLOCK-ADMISSION-FLAG phase=initial\|final ... flag=` from the admission precommand, and requires the HALT/RESTART_BLOCK lines to stay exclusive. REFUSED-START and CALLBACK must name `precommand=` (restart-block-check / unit-halt-line / admission). A27i-3c is the check-error control while a flag is present (proof-only `Environment=LD_B6R1_PROOF=1`), and it must never yield REFUSED_START. A27i-8d is the overlap case: the first callback is held (writer frozen) and a second failure is refused at the gate. It checks distinct durable incidents, bounded `--status` discovery of the unhandled one, replay of it with one TRIP, and no TRIP on replay of the confirmed one. The TRIP leg pattern accepts INDETERMINATE. |
| C8 Linux gates | `g07i-interlock-linux.sh`. `lr` is the ruled command as root with `JARVIS_INTERLOCK_LR=1`, the command-scoped PYTHONPATH and app-tree scans; it requires exactly 3 named `test_lr_` PASS and no skip, fail or error. It runs as Clone A step **A7i**, right after A7 and before A8, and as diag D-IL-LIN-LR. `l` runs the non-root named cases as jarvisadmin on a private tree, with a unified cgroup v2 check; it requires 12 named `test_l_` functions all PASS (`IL_L_CASES=12`; the file at 1573d9c must be confirmed to hold 12). That is diag D-IL-LIN-L. The diag rehearsal now verifies and ships the CQ-11 wheels (A2 `--wheels yes`). The Windows and non-root Linux full suites on the final reviewed tip stay director gates outside the kit. |

### Files (sha256)
New: jarvis-death-check-admit-fixture a19d9204...d9d9, gd-stoporder.sh 8589aa09...d981, gd-alertctx.sh 0ce83cdf...c0a1, il_alertctx.py 3ea9d2fd...addb, g07i-interlock-linux.sh 94275b67...998d.
Changed (after these hashes, g07i was edited once more to count named cases from the source): il-lib.sh ab0cb9f4...e136, ilj.py c282c925...98c7, g27i-interlock.sh 50ab7ae5...324e, Invoke-B6R1-CloneA.ps1 e4cac606...99a7, Invoke-B6R1-Diag.ps1 8899c2ee...ae8d, lib\B6R1-Common.ps1 0497e18d...4f8e.
Harness: Test-InterlockKit-1212.ps1 c4344810...ca80, t-static.sh d6c77bf8...f028, t-live.sh e31fcf45...8cb2, t_ilj_cases.py c2f062bf...ceb (48/48 locally).
Backups: *.bak-r13 next to each.

### Dry runs (1573d9c; D:\jarvis-work\b6r1\r13-dry-*.txt)
- Clone A: 32 files, lint PASS, FAIL 0.
- Clone B: 20 files, lint PASS, FAIL 0.
- Diag -Pass2: 27 files (r11 kit unchanged), FAIL 0.
- Diag -InterlockRehearsal: 37 files, lint PASS, FAIL 0.

### For the director
- The review record must now pin 5 lines: the 4 interlock files plus `kit/jarvis-death-check-admit-fixture` (a19d9204...). It is required for real Clone A and rehearsal runs.
- Live harness: run Test-InterlockKit-1212.ps1 again AFTER 1573d9c. It takes the r2 drop-in and alert template from the commit. It covers stop order, the fixture paths, the inventory rule and the strace harness on real systemd. Earlier run (r12): static 20/20 and live LIVE-DONE failed=0. The earlier T1 evidence confirmed SERVICE_RESULT=exit-code and EXIT_CODE/EXIT_STATUS unset for a precommand failure, matching sdprobe check 1.
- To confirm on the VM (code RESULT r2 item 2): the ExecStartPreEx format, `pid=0 ; code=(null)` for a command that never ran, and that InvocationID is still readable at callback. If any fails, V9-3-interlock and A27i-0..2 FAIL (fail closed).
- 6c2 requires strace on the base image.
- **Discrepancy:** the ruling says 12 named Linux interlock cases, but tests/test_cp0708_interlock_v2_linux.py at 1573d9c has 10 `test_l_` functions (+3 `test_lr_`). g07i `l` now requires every `test_l_` function in the candidate file (counted on the guest) to PASS and records the count against the ruling's 12. Please confirm which 12 cases the ruling means.