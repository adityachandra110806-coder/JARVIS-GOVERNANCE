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

---

## r14 (COUNCIL r3) - COUNCIL-b6r1-interlock-v2-r3 option (a) applied (2026-12-14)
Governs: `D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r3-RULING.md`. History above is unchanged; this section
corrects it. Backups are `*.bak-r14`, taken before any change. No VM was started. The repo worktree
`D:\jarvis-work\b6r1\final` was only read (`git show` / `git archive` of `1573d9c`); protected files, CLAUDE.md and the
4 runbook hash placeholders were not touched.

### Correction of the r13 C8 row
| r2 | Kit (r14) |
|---|---|
| C8 Linux gates | `lr` unchanged (exactly 3 named `test_lr_` PASS as root, Clone A A7i and diag D-IL-LIN-LR). `l` (diag D-IL-LIN-L) no longer uses `IL_L_CASES=12` or a source-derived function count. It requires the ruled inventory: 10 named `test_l_` functions and 19 expected pytest node IDs at `1573d9c`. The new guest judge `il_lnodes.py` holds them. The gate runs `pytest -q --collect-only` and then the `-s -p no:cacheprovider -q -rA` run, both as jarvisadmin on the private tree with `-k 'not test_lr_'`. FAIL on: a missing, unexpected or duplicate collected node ID; an expected node without exactly one `PASSED` line; a `PASSED` line outside the inventory; any SKIPPED/XFAIL/XPASS/FAILED/ERROR line; a summary naming failed/error/skipped/xfailed/xpassed/no tests ran; a source whose `def test_l_` names differ from the 10; a pytest or collect exit status other than 0; or any failed evidence copy (`cp` + `cmp` of collect/run stdout+stderr, the inventory and the judge output). The exit status is the one the run returned (`PRC=$REC_RC` right after the run). The r13 reconstruction from the summary line is removed. The unified cgroup v2 check is kept. |

### Discrepancy bullet (r13 "For the director", last bullet): RESOLVED
The Council ruled option (a). The ruled count is 10 named functions and 19 nodes at `1573d9c`; the review's 12 was an
unsupported count, and no additional cases are required. The kit now enforces exactly that inventory (above). Linux
pass evidence is still required (the D-IL-LIN-L run on the diag clone).

### Inventory (exact node IDs, as `pytest -q --collect-only` prints them)
`tests/test_cp0708_interlock_v2_linux.py::` + `test_l_marker_written_atomically_and_privately`,
`test_l_marker_never_replaces_an_entry`, `test_l_marker_refusals[mode-0750|symlinked-dir|leftover-tmp|bad-boot|bad-invocation]`,
`test_l_valid_marker_is_claimed_and_accepted`,
`test_l_hostile_marker_entries_are_refused_never_followed[symlink|fifo|hardlink|mode-0640|directory|oversized]`,
`test_l_run_bounded_kills_the_whole_group_on_timeout`, `test_l_run_bounded_output_limit`,
`test_l_trip_child_emits_one_bounded_json_line`, `test_l_read_cgroup_is_unified`, `test_l_i2_t19_units_parse` (19).
Cross-checked against the real source: `git archive 1573d9c 01-CORE-ENGINE` was extracted to `D:\jarvis-work\b6r1\r14-collect`.
Running `python -B -m pytest -p no:cacheprovider -q --collect-only tests/test_cp0708_interlock_v2_linux.py -k "not test_lr_"`
there (Windows, pytest 9.1.1) printed exactly these 19 IDs and `19/22 tests collected (3 deselected)`, with rc 0. The judge
on that real collect output plus the real Windows run (`19 skipped`, rc 0) gives FAIL, as required: skips are a FAIL even
with exit 0. (Windows writes CRLF; the outputs were LF-normalized for that check. On the guest the output is LF, and a
CR would make the node lines fail to parse, which fails closed.)

### Contract r3.2
`D:\jarvis-work\blockers\CONTRACT-B6-R1.md` L1651: only the count sentence "Require all 12 named Linux interlock cases
and their collected parameter variants to pass." was replaced. The replacement is ruling line 9 with the "> " stripped.
It is byte-identical (ASCII, 337 chars) and appears exactly once. Also recorded: header revision 3.2; an r3.2 authority
line; an r3.2 change log after the r3.1 log; the Linux-gates heading notes r3.2; a §9.1 r3.2 paragraph; footer 3.2.
sha256 old 5991e6d8ee1529cf5d512954720c307ec5569c57bd9b7df659b0a6e09a449b1b (= .bak-r14), new
c94c41e4456dd79f1214f77340630bbd7eb183d35ba74f2328ce0ead4cd269ae.

### Files (sha256; new / .bak-r14)
- New guest `vmproof\guest\il_lnodes.py` 6061c727cd8e08830222f4cae1d5b2d38d42d5a7151bf2fae506b4d86195fec1
- New harness `scripts\interlockkit-1212\t_il_lnodes_cases.py` 90a66418427a49f26c8d0ce17ced69443f3ef66e9be7aa0c84204cb8dbada794
- `vmproof\guest\g07i-interlock-linux.sh` fea6595dca35f7368bd46dfe102b9eaf2642814b7f0718d842a9eb5541da32bb / aa7b714c4b55e0959d0d72aee8ffc4420be71d4894de2e83219f31bf2403cb46
- `vmproof\Invoke-B6R1-Diag.ps1` (ships il_lnodes.py with -InterlockRehearsal; D-IL-LIN-L text) 28a68b0c883e8f9940852293e23758d3ce5a0ea285a232480022b0f9e408832c / 8899c2ee672679da9ceffae6fe2fb9b67abe44b9db2ce0243b87781ad5c1ae8d
- `vmproof\README.md` (r14 section) 63928888616b23cba068327a98925c9ed28d5cb7e13a48a57c197c442b47b969 / 09e80163694c1e8a895b44c70ef7034207276ab707ceaf45e2c65620fbc7452c
- `scripts\interlockkit-1212\t-static.sh` 8193f5f252caad2ca00b8a527ac515bfda1a2e78824b92550f781f868a3b78e2 / d6c77bf862c69ad0c8225417ba84608913fc8e418576907151a679a90d42f028
- `scripts\Test-InterlockKit-1212.ps1` (ships il_lnodes.py + t_il_lnodes_cases.py) 846444c442edbfc07c558fe7ba4654dc7509fbcdbf2d77a14d55bf5d155cc4cd / c4344810ab54e59623b29ba8b5c01ae2484d0b1ceeb39aba5e88999049faca80
- `blockers\CONTRACT-B6-R1.md` c94c41e4456dd79f1214f77340630bbd7eb183d35ba74f2328ce0ead4cd269ae / 5991e6d8ee1529cf5d512954720c307ec5569c57bd9b7df659b0a6e09a449b1b
- this file: .bak-r14 1af89adf92250449ec8dc8cd9deb79eabf13ec3054a23c59037fc88eb60e7ecd. Its new hash is in the hand-off report, because a file cannot contain its own hash.
All LF, no BOM.

### Results
- Local judge test `python -I -B t_il_lnodes_cases.py <guest dir> <1573d9c source>`: 23 cases, 0 mismatches. (a) full
  19 PASSED -> PASS, also against the real 1573d9c source. These cases FAIL: (b) one node missing, (b2) collected but not PASSED,
  (c) one extra node, (c2) extra parameter variant, (d) one SKIPPED, (e) exit 1 with all PASSED and (e2) exit 5 with all PASSED,
  a duplicate collected node, PASSED twice, XFAIL, XPASS, FAILED, ERROR, a summary-only failure, a failed capture,
  collect rc 2, empty output, a source missing a function, a source with an extra function, a junk collect line, and a PASSED outside the inventory.
- Dry runs (1573d9c; logs `D:\jarvis-work\b6r1\r14-dry-*.txt`), same forms as r12/r13:
  Clone A `-DryRun -Commit <tip> -Repo ...final`: HALT lint PASS on 32 files, FAIL count 0.
  Clone B `-DryRun -CloneName jarvis-b6r1-v9-261212 -HpAuthorizationRecord ...V9C-261212.txt`: 20 files, lint PASS, FAIL count 0.
  Diag `-Pass2 -DryRun -VmMemoryMB 1536`: 27 files, kit.sha256 3bb51a66... (unchanged from r13), FAIL count 0.
  Diag `-InterlockRehearsal -DryRun -VmMemoryMB 1536`: HALT lint PASS on 38 files (37 + il_lnodes.py), FAIL count 0.
- PowerShell parse of the changed .ps1 files: 0 errors.
- `bash -n`: NOT run locally. WSL2 cannot start on this host (HCS_E_HYPERV_NOT_INSTALLED), and the brief forbids Git Bash.
  The kit's own `bash -n` lint is t-static.sh section 1 on the throwaway clone; it covers g07i-interlock-linux.sh. The
  r14 g07i edit was reviewed by hand. It runs at the first Test-InterlockKit-1212.ps1 / diag rehearsal.
- Finding: the r13 t-static.sh (d6c77bf8...) had a syntax error. `done` and the next line were merged into
  `donec=$(grep ...)`, which leaves the section 5 `for` loop unterminated, so `bash t/t-static.sh` could not have run.
  Fixed in r14 (restored `done` + `c=$(...)`). t-static.sh now also py_compiles il_lnodes.py and runs t_il_lnodes_cases.py.

---

## r15a (kit review fixes: il-lib.sh, g27i-interlock.sh, v9-03-release.sh) - 2026-12-14

**Ownership note (coordinator split r15 by file after this work was done).** This agent owns il-lib.sh, g27i-interlock.sh
and v9-*.sh. It had ALREADY edited, before the split: guest\ilj.py, t_ilj_cases.py, t-live.sh, t-static.sh,
Test-InterlockKit-1212.ps1, g14-writer.sh, lib\B6R1-Common.ps1, and also guest\lib.sh (rec/jcap errexit). Those edits are left in place,
not reverted, and are described below so the owning agents (T8, harness, misc) can build on them or replace them.
Sources: `D:\jarvis-work\b6r1\REVIEW-interlock-kit.md` (B-1..B-3, P-1, P-2 and the named non-blocking items) and the
early live run of Test-InterlockKit-1212.ps1 at ec4c62f (`D:\jarvis-work\b6r1\pt\ilkit-early-1214\run1-r13harness`,
`run2-r14harness`). Backups `*.bak-r15` were taken before each change. One exception: lib.sh was edited before its backup,
so `lib.sh.bak-r15` was restored from the byte-identical r14 dry-run kit copy
(`runs\jarvis-b6r1-diag-261212-20261214T180919Z-dryrun\kit\lib.sh`, sha256 790e3131..., the value listed in that
run's kit.sha256). No VM was started. `D:\jarvis-work\b6r1\final` was only read (git show / rev-parse / diff).
Protected files and CLAUDE.md were not touched. Final tip b4a6f08 = 1573d9c plus the runbook only (`git diff --stat`:
HARDWARE_RUNBOOK.md only). The Council r4 ruling (the 4 Stage 9i placeholders stay in git, the kit fills them) needs no kit change.

### Blocking findings
| Finding | Fix |
|---|---|
| B-1 6c2 strace | `il_fault_attach` uses `strace -q`, not `-qq`, because -qq suppresses the `+++ killed by SIGKILL +++` record. The two grep helpers are replaced by `ilj.py fault-log LOG INV` (via `il_fault_judge`). It requires exactly two rename-family calls. The 1st must be `"marker"` -> `"claim-<INV>-<hex>"` `= 0`. The 2nd must target `"last-invocation"` with either the syscall-entry form `= ?` or `= -1 EIO (Input/output error) (INJECTED)`. After it, exactly one exit record `+++ killed by SIGKILL +++` must follow, with no later call. Signal-delivery lines are allowed and recorded. Any other line, `<unfinished ...>` included, fails `fault-log-parsed`. A27i-6c2 also corroborates with the manager's ExecStopPost process-exit record for the same invocation (new judge arg `--poststop-exit=killed:9`, the EXIT_STATUS form the kit already uses for main kills). Unit cases (t_ilj_cases.py): 4 accepted shapes (entry kill, injected EIO, renameat2 with flags, an extra signal line). 14 rejected shapes: not injected, -qq without an exit record (both forms), no publication, three renames, a claim for another invocation, a failed claim, another target, another errno, unfinished, exited instead of killed, killed by SIGTERM, empty, a junk line. Also poststop-exit present, missing and wrong. Real strace 6.8 output is still to be confirmed in live T10. |
| B-2 strace up front | `il_strace_ok` runs at the very start of A27i-0 (Clone A and rehearsal), before `il_install`. If strace is absent, A27i-0 FAILs and finishes: nothing is installed and no A27i row starts. A27i-6c2 checks again; if strace is absent it records FAIL and skips the whole block (no fixture release, no admitted start, no stimulus, no `refused_again`), so nothing is left running. strace 6.8 (6.8-0ubuntu2) is present on jarvis-cleanbase@clean-base (`pt\strace-1214\result.txt`). |
| B-3 A27i-8d | (c) The `reset-failed` while callback 1 is live is removed: the failed unit is started directly. The only reset-failed is the final `il_reset`, after callback 1's terminal record and deactivation and after all captures and judges. Callback 1 must be seen `activating`, else FAIL (the second start is not attempted, the writer is thawed). (b) The second refused start has its own window W2 (writer frozen) and is judged: start-job failed, pre-exit $IL_DC_REFUSE, admit=incident, poststop=incident, main=no, refusal=none, legs=sync, trips=0. The whole overlap window W1 is judged for the named invocation 1: `--invocations=2 --inv=<inv1>`, ordered legs with TRIP CONFIRMED + NO_TRANSPORT, handler class incident, every handler terminal record naming inv1 (a separate handler for inv2 FAILs), exactly 1 writer TRIP, correlated, killed:9/signal. ilj.py `judge` and `ready` gained the named-invocation selection, used only when `--inv=` is given (ready) or `--invocations` > 1 (judge); every existing call is unchanged. (d) The wait for callback 1's terminal record + deactivation is `il_wait ... --need=handler --inv=<inv1>` with 300 s; expiry is a FAIL (il_wait). (e) Census 1 is judged: rc 2, callback 1 still `activating` when it is taken, inv1 halt/rb CONFIRMED with trip PENDING or ATTEMPTING and alert PENDING, the second incident (= W2 invocation, distinct from inv1) halt/rb CONFIRMED with trip and alert PENDING and handler NONE, and the summary shows `incidents=2 unhandled=2`. (a) Census 2 after quiescence: rc 2, inv1 CONFIRMED/NO_TRANSPORT/INCOMPLETE, and inv2 still trip/alert PENDING with handler NONE (`unhandled=1`). Only then is replay 2 run (once, TRIP CONFIRMED, one writer TRIP), inv2 is durable CONFIRMED/NO_TRANSPORT/INCOMPLETE afterwards, and replay 1 of the confirmed inv1 makes no TRIP. If no unhandled second incident is found, the row FAILs (was RECORDED). The expected census leg states come from the code at 1573d9c (`LEG_STATES`, `census()`). No contract ambiguity was found that needs a Council question: the contract says "Prove distinct durable incidents, bounded discovery of the unhandled incident, and replay without repeating a confirmed TRIP". |
| P-1 il_require_quiescent | `rec systemctl list-jobs` then `grep -Eq` on the file; a failed listing is not quiescence. The alert-instance listing is also `rec` + rc check + awk on the file. |
| P-2 g14 A15-statefiles | `! grep -vq ... "$REC_O"` with the find rc required to be 0. No pipeline decides. |

### Non-blocking items applied
- N-5: `il_case` raises any wait that needs `handler` to at least 300 s (`IL_HANDLER_WAIT_MIN=300`, the runbook R2-F1 bound; the alert unit's TimeoutStartSec is 240s). `il_refusal_case` passes 300 s.
- N-4: V9-8 `stop_now`s on any FAIL before `il_reset`, as V9-3 does. The trap still re-asserts HALT.
- N-7: `Test-InterlockKit-1212.ps1 -Commit` is mandatory (40 hex, the final reviewed tip), with no branch-tip default.
- t-static.sh now passes the real 1573d9c test source (the harness ships `test_linux_1573d9c.py` from `git show 1573d9c:...`) and requires the `a-full-real-source` case to run and PASS.
- N-6: Get-InterlockReview requires lowercase hex (case-sensitive `-cmatch`/`-cne`) and refuses duplicate paths (ordinal keys). With a commit that is not 40 hex it throws on real runs; a dry run logs a loud WARNING and records `IL-review-commit DRYRUN`.
- lib.sh `jcap` reads the marker back from a file instead of `journalctl | grep -Fqx` (review pipefail table).
- The r14 "mojibake" (`Â§9.1`): the file bytes are the correct UTF-8 `§` (0 occurrences of `Â§`), so this is a display artefact. Nothing changed.

### Early live run (ec4c62f) findings
1. Exit 137 at T10 (harness defect, both runs). `rec` (lib.sh) and il-lib's `il_inv_compare`, `il_capture`, `il_judge` and `il_fault_judge` ended with `set -e`. That re-armed errexit in t-live.sh (which runs `set +e`), so `wait` on the intentionally SIGKILLed target (137) aborted the script. Fix: no library function toggles errexit any more; statuses are captured as `rc=0; cmd || rc=$?`, which keeps the caller's state. Guest scripts keep errexit from lib.sh exactly as before. The only behavioural difference is inside callers' own deliberate `set +e` regions: g23 and gd-enforce call no rec there; the v9-03 trap runs with `set +e` throughout, as intended. t-live T10 also uses `rc10=0; wait "$tp" || rc10=$?`, requires 137, judges the log with `il_fault_judge` and `expect_clean T10`.
2. T9-replaced FAIL (both runs). The rm + recreate stimulus let ext4 reuse the inode. The stimulus now creates `.lock.t9new` while `.lock` exists and renames it over (`mv -f -T`), so the inode is always different, and both inode numbers are printed. **OPEN for the Council:** the Condition 2 identity rule ((dev, inode) + custody, size and times excluded for locks) cannot detect a remove-and-recreate that reuses the inode number with identical custody. The rule itself is unchanged.
3. T8 intermittent (run 2): `JARVIS-HALT-REFUSAL lines by source ['main']`, `main-process journal lines 1`. Cause, inferred (the failing capture is not in the run-2 tar, whose T8 is an earlier, passing invocation): for a stdout stream, journald caches the peer's `_COMM`/`_CMDLINE` when the stream connects. Under systemd 255 that can be the pre-exec sd-executor (or the pre-exec fork of PID 1), so the HALT pre-command's `sh` line carried a cmdline without the HALT prefix and fell through to `main`. Fix in ilj.py:
   - `eff_cmdline()` treats a pre-exec cmdline (`/usr/lib/systemd/systemd-executor ...`, `/usr/lib/systemd/systemd ...`, `/sbin/init`, non-PID-1 entries only) as unreadable, like an absent one.
   - An `sh` line without a usable cmdline is the HALT pre-command only if its MESSAGE is exactly the HALT refusal line. Any other `sh` output stays `main`, which is stricter than before: previously every cmdline-less `sh` line was halt-pre.
   - no-main-execution is unchanged: no main-class line, no ExecStart exit, no Started message.
   - A new RECORDED row `process-sources` prints class:identifier:cmdline for each process, so the live run shows the real fields.
   - Judge cases cover these shapes. Pass: the HALT line with an executor or PID-1-fork cmdline, the HALT line with no cmdline, and the rb-check and post-stop lines with an executor cmdline. Still main (FAIL): an `sh` main with an executor cmdline or none, a python main with an executor cmdline, and the HALT line with an unrelated cmdline. Also FAIL: an executor cmdline plus an ExecStart exit.
   - This must be confirmed by repeated live T8 runs.
4. `Test-InterlockKit-1212.ps1 -VmMemoryMB` (default 1536, 1024..8192) replaces the hardcoded `--memory 1024`.

### Left open (non-blocking, not done in r15)
N-1 (A27i-8b durable reconciliation after replay 1), N-2 (6c1 lock-wait evidence), N-3 (3d judge tightening), N-8 (errexit
in main-shell pipelines such as g27i grep chains; the new 8d code uses `|| true` where it matters), N-9 (fixture notes for
A29), g24:16 `[ -s ]` guard, `lr` / `ti` on the node-level judge, the T9 inode-reuse identity question (Council).

### Files (sha256 new / .bak-r15)
- guest\il-lib.sh 8a310bdd42419d621ef6aa9b85a2bc6a1d3e48e291efced5312518d67b7f254c / ab0cb9f4c3061c12111e17f86e0847cc6153010d43c6fba149f68f983fa3e136
- guest\ilj.py 52cf71923fea462ac5c6573fdb5926c7d0608a5b1dc310c6805080e55c4c6474 / c282c9259a7afba0cee34da280d8c1c4fcb99bd0ea1e7e8e3949b933321098c7
- guest\g27i-interlock.sh 4979f91e658a12cb6d7d3632bccf24c0b754fa40e1801ff0ea4f56e7b1c7fc4e / 50ab7ae561f9bd9ad23a997d7c76d3a077381c86be042e09e3226f02dc89324e
- guest\lib.sh 04670fe995b2aa98ff5c47eae9f482d3b99767337e6c62bbe2c60f2f3200d9bd / 790e3131bc3515dba1dc3dae3583d39a2f1cd3dd60d4dbd06d9e88b4b41827f2
- guest\g14-writer.sh b8b73fc6302402cef4c099694e7342c0d0bc54a4ee7fce2ef28f5266c5ef6f02 / 766fc981f328546944e6cce47926e3cce4576c4f7272573f5ce14d80ed7a6dc3
- guest\v9-03-release.sh d1760313a196b5f789273818daa229cb51625b5270cc92243e8be1d8ea94b150 / 093eea980c13803c637bccfefffcfb6b1dfa5c2926692fab8672760224b8704c
- lib\B6R1-Common.ps1 11e2bd071763e19259550482674ea4d621780279d73b3ac799507e2800d938f0 / 0497e18dd02d3d4c6ffd4eadcb53fc5962a782fdc164de4f4b10c31b9fdb4f8e
- scripts\Test-InterlockKit-1212.ps1 9057481dff8a25ca7a6d7e48c3358910e7cdd86716a86ac33376e7d59a6fe24f / 846444c442edbfc07c558fe7ba4654dc7509fbcdbf2d77a14d55bf5d155cc4cd
- scripts\interlockkit-1212\t-static.sh 4de29b8c6a4e3f2dc02059db1a6680c4713867b24c1ce6f9625ad2d0cd57887a / 8193f5f252caad2ca00b8a527ac515bfda1a2e78824b92550f781f868a3b78e2
- scripts\interlockkit-1212\t-live.sh 636501ee98e0420fb5f3ffb911930700570588fb1321b44c216e599c99811a13 / e31fcf45383ab9050574d843e3c24288bac996719968e735ba8853997ba18cb2
- scripts\interlockkit-1212\t_ilj_cases.py 171a11e4d90c8000351a124f60ede2e65f752e94cca75ab9bad25fc4b53879e4 / c2f062bf897de565f1e0c3c5a63283638c2bca4613e4613ce8c3d2e3ed96eceb
- README.md not changed. This file: its own new hash is in the hand-off; its .bak-r15 is 0cf49d2ca0b11b12f51d3a9358cef7a58dc111537ba36cf6c9ff6d3d9f64bf04.
Unchanged in r15: il_lnodes.py, the admission fixture (a19d9204..., still matches REVIEWED-INTERLOCK-SUMS.txt), the drivers.
All LF, no BOM.

### Results
- `bash -n` ("C:\Program Files\Git\bin\bash.exe" -n from PowerShell) on all 33 guest .sh and both harness .sh: rc 0
  (one r15 edit error in g14 was caught by it and fixed).
- py_compile of ilj.py and il_lnodes.py: OK. `ilj.py fault-log` CLI: an accepted log gives rc 0; a missing log gives FAIL rc 1.
- t_ilj_cases.py: 84/84 OK (48 earlier + 36 r15). t_il_lnodes_cases.py with the real source: 23 cases, 0 mismatches
  (judge unchanged).
- Dry runs at the final tip b4a6f08af9bd7c2a1145150eada0e3e8dd63958e (logs `D:\jarvis-work\b6r1\r15-dry-*.txt`):

| Run | Files | Lint | Result | kit.sha256 |
|---|---|---|---|---|
| Clone A | 32 | HALT lint PASS | FAIL 0 | 9a6812fd... |
| Clone B | 20 | lint PASS | FAIL 0 | b8827e6e... |
| Diag -Pass2 | 27 | HALT lint PASS | FAIL 0 | f8c4465a... (changed: lib.sh, g14) |
| Diag -InterlockRehearsal | 38 | HALT lint PASS | FAIL 0 | fed1ad29... |

  Extra rehearsal dry runs:
  - with `-ReviewedInterlockSums REVIEWED-INTERLOCK-SUMS.txt`: IL-review PASS (5 lines, fixture included), FAIL 0;
  - a duplicate-line record: refused, "duplicate entry";
  - an uppercase-hash record: refused, unparsable;
  - `-Commit b4a6f08` (short): loud WARNING, IL-review-commit DRYRUN.
- Still needs the live harness on real systemd 255, run with `-Commit b4a6f08af9bd7c2a1145150eada0e3e8dd63958e`:
  - T10 (the real strace 6.8 shape and EXIT_STATUS of a killed ExecStopPost);
  - T8 repeated (the process-sources row);
  - T9-replaced;
  - T11 and F1-F6.
  A27i-8d needs the rehearsal.

## r15d (g14 P-2, review parser)

Independent verification of the r15a edits to `guest\g14-writer.sh` (P-2) and `Get-InterlockReview` (N-6). Nothing reverted; no further code change was needed.

### g14-writer.sh (P-2)
- Diff vs `g14-writer.sh.bak-r15` (pre-r15, the version used in the proven 3dd8b5b Clone A runs): only the A15-statefiles judge changed, plus one comment line. The judge is now `[ "$REC_RC" = 0 ] && [ -s "$REC_O" ] && ! grep -vq '^jarvis-state:jarvis-state 600 f ' "$REC_O"`. No pipe decides PASS. The added `REC_RC = 0` condition can only turn a PASS into a FAIL (fail-closed). Every other line is byte-identical.
- Sweep: no other `! grep ... | grep -q` (or other pipeline-decided PASS) remains in g14-writer.sh.
- `bash -n` (Git bash): rc 0.
- New test `D:\jarvis-work\scripts\interlockkit-1212\t_g14_p2.sh` extracts the judge from g14-writer.sh and runs it:
  - 357,000 B of violating lines: FAIL;
  - clean input: PASS;
  - clean input plus 1 violating line: FAIL;
  - empty input: FAIL;
  - find rc=1: FAIL.
  - The old pipeline form PASSes on the 357 KB input, which reproduces the P-2 false pass.
  - Result: ALL OK, rc 0. Run against `.bak-r15`, the test refuses (rc 2: not the grep -vq form).

### Get-InterlockReview (N-6)
Tested by dot-sourcing the lib in a fresh `powershell -NoProfile`, with repo `D:\jarvis-work\b6r1\final` and commit b4a6f08af9bd7c2a1145150eada0e3e8dd63958e, `-WithFixture` (as CloneA:249 and Diag:422), `DryRun=$false`:
- `REVIEWED-INTERLOCK-SUMS.txt`: PASS, and the validated copy is written.
- Duplicate line: throws (duplicate entry).
- Duplicate via the `01-CORE-ENGINE/` prefix spelling: throws (duplicate entry).
- Uppercase hash: throws (unparsable line).
- Wrong hash (zeros): throws (REFUSED, does not match the commit).
- Short commit, real run: throws (REFUSED, needs 40-hex).
- Short commit, dry run: Write-Log WARNING plus an IL-review-commit DRYRUN row.

Not changed, for the record:
- In a dry run with a short commit, IL-review still reports PASS on the fixture comparison alone. It is preceded by the DRYRUN warning row.
- In a dry run, a hash mismatch records FAIL instead of throwing. This is the existing design.

### sha256
- g14-writer.sh b8b73fc6302402cef4c099694e7342c0d0bc54a4ee7fce2ef28f5266c5ef6f02 (.bak-r15 766fc981f328546944e6cce47926e3cce4576c4f7272573f5ce14d80ed7a6dc3)
- lib\B6R1-Common.ps1 11e2bd071763e19259550482674ea4d621780279d73b3ac799507e2800d938f0
- t_g14_p2.sh 24e6180f18bf4f3be077841e4bba63607b9f291e4eda51663cbbcdc2234cacdf
- All LF, no BOM.

---

## r15c (live harness) - 2026-12-15

Scope: t-live.sh, t-static.sh, Test-InterlockKit-1212.ps1 only. It builds on the r15a edits to these three files, which are kept as they were: the T9 rename-over stimulus, T10 `rc10=0; wait "$tp" || rc10=$?` with 137 required, t-static's real 1573d9c source case, the mandatory `-Commit`, and `-VmMemoryMB`. Backups are `*.bak-r15c`, taken of the r15a state, because `.bak-r15` already existed. No VM was started.

### Changes
- **t-live.sh: errexit and the finally.**
  1. `trap 'set +e' DEBUG` switches errexit off before every main-shell command. A library function that re-arms errexit therefore cannot carry it into the next step.
  2. Every kit call whose failure is a verdict row or an expected FAIL is now written `|| true`. This covers il_alert_props, il_refusal_case, il_reset, il_probe_on/off, il_fixture_setup, il_act_start, il_judge (including T3, T5, T6-no and F3), il_case, il_anchor_flag, il_inventory, il_inv_compare, il_fault_judge, rec and systemctl stop/kill. A function that re-arms errexit and then returns non-zero can no longer end the script. fx_case also re-asserts `set +e`. T11 is `rc11=0; ... || rc11=$?` and its exit is printed.
  3. An EXIT trap (`live_finish`) is the finally. On every exit it runs il_fault_detach and il_release_lock, then copies verdicts.tsv and writes live-out.tar. It reports a tar failure as FAIL, then prints `LIVE-DONE failed=N`.
  4. Any exit before the normal end is printed as `RESULT|FAIL|ABORT: ... (status N) in step <STEP>; every later case is NOT RUN`, with failed=1, and the T10 target is killed. This covers errexit, an `exit` inside a kit function and HUP/INT/TERM. A `STEP=` marker is set per case. The strace-absent branch now also detaches, kills and reaps the target.
- **t-live.sh: T9-replaced identity assertion.** The harness takes `stat -c %d:%i` before and after the rename-over. It judges `il_inv_compare T9-replaced` only if both values are non-empty, they differ and `.lock.t9new` is gone. Otherwise it records `RESULT|FAIL|T9-replaced: stimulus did not change identity`. The identity rule is unchanged.
- **Test-InterlockKit-1212.ps1.**
  - New `-OutDir`, default `D:\jarvis-work\b6r1\pt\iltest-<yyyyMMdd-HHmmss>`. It replaces the fixed `pt\iltest`, and an existing OutDir is refused, so runs never overwrite each other.
  - New `-DryRun`: it stages and hashes the inputs into OutDir and returns before any VBoxManage call.
  - The console header now prints the VM memory.
- **t-static.sh:** no change in r15c. r15a already passes `test_linux_1573d9c.py` (shipped by the .ps1 from `git show 1573d9c:01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py`) as the 2nd argument and requires `CASE a-full-real-source ... got=PASS`. The selected tip b4a6f08 differs from 1573d9c only in the runbook.

### OPEN for the Council (unchanged from r15a)
The Condition 2 identity rule is (dev, inode) plus custody, with size and times excluded for locks. It cannot detect a remove-and-recreate that reuses the inode number with identical custody, which ext4 does. The harness now proves that its stimulus changes the inode, but the rule's blind spot remains a Council question.

### Files (sha256 new / .bak-r15c)
- scripts\interlockkit-1212\t-live.sh cccbbc39b280a8ee025c78061916f2fd88e76f13bac2db10377976c47dfee243 / 636501ee98e0420fb5f3ffb911930700570588fb1321b44c216e599c99811a13
- scripts\interlockkit-1212\t-static.sh 4de29b8c6a4e3f2dc02059db1a6680c4713867b24c1ce6f9625ad2d0cd57887a (unchanged; .bak-r15c identical)
- scripts\Test-InterlockKit-1212.ps1 d1864d5b72f04b3a591abb3a3605de06db48c6b86ac4dbb38c1fd9c2da6d0692 / 9057481dff8a25ca7a6d7e48c3358910e7cdd86716a86ac33376e7d59a6fe24f
- All LF, no BOM.

### Results
- `bash -n` (Git bash.exe from PowerShell): t-live.sh rc 0, t-static.sh rc 0. PowerShell ParseFile on the .ps1: 0 errors.
- Parameter checks, none of which reached a VBoxManage call:
  - no `-Commit` gives a missing-mandatory-parameter error;
  - `-Commit b4a6f08` gives "bad commit";
  - `-VmMemoryMB 512` gives a ValidateRange error;
  - an existing `-OutDir` is refused.
- `-DryRun -Commit b4a6f08af9bd7c2a1145150eada0e3e8dd63958e -OutDir D:\jarvis-work\b6r1\pt\iltest-r15c-dryrun-20261215`: inputs were staged and hashed, including test_linux_1573d9c.py (13723 B) and the kit, and it ended with "no VM was cloned or started".
- Trap-pattern unit check in a scratch bash script that uses the same constructs:
  - after a function re-arms `set -e`, a failing main command continues;
  - `wait` rc capture works;
  - a guarded re-arm-and-fail continues;
  - an unguarded re-arm-and-fail prints `RESULT|FAIL|ABORT ... step d` and `LIVE-DONE failed=1`, exit 1.
- Still needs the live run on real systemd 255: T9-replaced (inode-change INFO row plus the expected FAIL row), T10 and T11 reached, and LIVE-DONE printed.

## r15b (T8 classifier) - 2026-12-15

Owner: T8 fixer (ilj.py + t_ilj_cases.py only). Independent check of the r15a T8 classifier change, then fail-closed tightening. Nothing reverted.

### Baselines compared
- `ilj.py.bak-r15` c282c9259a7afba0cee34da280d8c1c4fcb99bd0ea1e7e8e3949b933321098c7 = the pre-r15 original (equal to the r13/r14 hash c282c925...98c7, and the 37810-byte ilj.py in `run2-r14harness\kit`, which ran the failing T8).
- `ilj.py.bak-r15b` 52cf71923fea462ac5c6573fdb5926c7d0608a5b1dc310c6805080e55c4c6474 = r15a, as recorded in the r15a section. r15b is diffed against this one.
- `t_ilj_cases.py.bak-r15b` 171a11e4d90c8000351a124f60ede2e65f752e94cca75ab9bad25fc4b53879e4 (r15a, 84 cases).

### Review of r15a (verdict: correct, does not weaken no-main-execution)
- The failing run-2 capture is not available. `live-out.tar` in run1 and run2 are the same file (same size and mtime); its T8 is the passing run-1 invocation aabf2b86.... So the cause is still inferred.
- Real run-1 metadata of the HALT line: SYSLOG_IDENTIFIER=sh, _COMM=sh, _EXE and _CMDLINE absent (the process had exited), plus a _STREAM_ID. A shell main (T6) has _COMM=sh, _EXE=/usr/bin/dash and a real cmdline.
- At bak-r15, `sh` with no cmdline was halt-pre, so the run-2 `main` line must have been `sh` with a cmdline present but without the HALT prefix. A journald client context cached from the pre-exec executor fits this.
- r15a only accepts such a line as the exact HALT refusal message, which is stricter than bak-r15 (which accepted any cmdline-less `sh` output). Every other shape still falls to `main`. no-main-execution also keeps its two manager-side legs (no ExecStart exit, no Started), which do not depend on classification.

### r15b tightening (all fail closed, none widens a PASS)
1. `sh_context_ok`: _EXE and _COMM come from the same journald context as _CMDLINE. If present, they must not contradict the HALT pre-command:
   - _EXE must be dash/sh or the systemd executor/PID-1 binary;
   - _COMM must be one of sh, dash, (sh), systemd-executo, systemd, init.
   Otherwise the line is `main`. Absent fields are no evidence either way.
2. Uniqueness: a halt-pre line whose _PID has any other entry in the invocation, or whose _STREAM_ID is shared with another entry, becomes `main`. The pre-command writes exactly one line on its own stream.
3. refusal-line (`--refusal=halt`) also requires exactly one manager record ExecStartPre exited/3 (the manager's own exit record). Every `halt` caller already passes `--pre-exit=3` (il_refusal_case).
4. no-main-execution also FAILs on any process entry of the unit that has no _SYSTEMD_INVOCATION_ID. Such an entry cannot be attributed to a pre-command. In the run-1 captures, only `user@1000.service` entries lack an invocation id, so no platform entry is affected.
5. process-sources (RECORDED) now prints pid:class:ident:comm:exe:cmdline:n=lines, so the next live T8 shows the real fields.

No Council question was needed. Ambiguous entries cannot become PASS evidence.

### New judge cases (17; t_ilj_cases.py)
- (a) Pass, with the other evidence present:
  - the executor-context HALT line (comm systemd-executo, exe systemd-executor, executor cmdline, stream id);
  - the run-1 shape;
  - _COMM `(sh)`.
- (a) Fail:
  - the same shape without the exited/3 record (refusal-line and pre-exit FAIL);
  - with a Started message;
  - with an ExecStart exit.
- (b) A real main execution line FAILs:
  - a python main;
  - a python main with executor context;
  - the HALT text with a contradicting _EXE (python);
  - a dash main whose cmdline only echoes the HALT text;
  - a second line from the halt PID;
  - a halt stream id shared with another PID.
- (c) Ambiguous entries FAIL:
  - no identifier and no cmdline;
  - no invocation id;
  - another identifier;
  - an unknown _COMM;
  - an unattributed unit line.

### Files (sha256 new / .bak-r15b)
- guest\ilj.py 3e517347662189087d9a8b8d22544db32052399891614dbeaca926ac17ddc74e / 52cf71923fea462ac5c6573fdb5926c7d0608a5b1dc310c6805080e55c4c6474
- scripts\interlockkit-1212\t_ilj_cases.py 2402accd5b73891dd408b2b6377e29ed3b8d30d3a2c7a9f3f2b668597dac0ed1 / 171a11e4d90c8000351a124f60ede2e65f752e94cca75ab9bad25fc4b53879e4
- Both LF, no BOM.

### Results
- `python -I -m py_compile ilj.py`: OK.
- `python3 -I -B t_ilj_cases.py <guest dir>` (the t-static.sh invocation): SUMMARY 101/101 OK (84 earlier + 17 r15b).
- The new ilj.py re-judged the real run-1 T8 capture with the il_refusal_case T8 args (`3 halt`): no FAIL row.
  - refusal-line PASS (['halt-pre'], exited/3 records 1);
  - no-main-execution PASS (0/0/0/0);
  - process-sources `4332:halt-pre:sh:sh:-:-:n=1`.
- Still needed: repeated live T8 runs to confirm the cause, read from the process-sources row.

---

## r15e (harness review fixes) - 2026-12-15

Source: the independent review `D:\jarvis-work\b6r1\REVIEW-interlock-harness-r15c.md` (PASS-WITH-FIXES). For t-live.sh, B-1 and B-2 are applied with the review's exact text, and N-1 and N-5 are applied too. For Test-InterlockKit-1212.ps1, N-2 is applied. No kit file was touched and no VM was started. Backups are `*.bak-r15e`, taken of the r15c state.

### Changes
- **B-1:** t-live.sh line 150 now uses the review's form, `n=$(grep -o 'flags=privileged' ... | wc -l); [ "$n" = 3 ] && R PASS ... || R FAIL ...`. Before, R ran in a pipeline subshell, so LIVEFAIL was lost.
- **B-2:** an exact-name fail sweep (`STEP=fail-sweep`, the review's `XF` set) runs just before `STEP=evidence; LIVE_END=1`.
  - Any FAIL row in verdicts.tsv outside {T3-wait, T3-handler-terminal, T4-capture, T5-wait, T5-invocations, T5-invocation-unique, T6-no-no-main-execution, T9-mode-inv-lock:.lock, T9-replaced-inv-lock:.lock, T9-entry-inv-entries:/var/lib/jarvis-interlock} becomes `RESULT|FAIL|fail-sweep: unexpected FAIL rows: ...` and counts in LIVEFAIL.
  - A missing or empty verdicts.tsv is a FAIL.
  - Additions to XF are made only by exact name, with a recorded reason.
- **N-1:** the first command in live_finish after `local rc=$?` is `trap '' HUP INT TERM`, so a signal during the finally cannot cut the tar or the LIVE-DONE line short.
- **N-5:** T11 PASS now requires `rc11 = 0` as well as `STEPGROUP|gd-stoporder|OK`. This was checked against the code: gd-stoporder.sh ends with lib.sh `finish`, which prints OK iff FAILED=0 and then runs `exit "$FAILED"`, so the stop-order design must exit 0.
- **N-2 (.ps1):**
  - The console summary also shows `VERDICT|<row>|FAIL|` lines.
  - After the finally (clone deletion), the script prints `OVERALL|PASS|...` only if static exit is 0, there is exactly one line `STATIC-DONE failed=0`, live exit is 0 and there is exactly one line `LIVE-DONE failed=0`.
  - Otherwise it prints `OVERALL|FAIL|<reasons>`: a missing LIVE-DONE/STATIC-DONE, failed!=0, a non-zero or absent exit, or `-StaticOnly` (live part not run). A throw still propagates as an error.
- Review N-3, N-4, N-6, N-7 and N-8 are not changed. They are fail-visible, and N-8 is kit scope.

### Files (sha256 new / .bak-r15e)
- scripts\interlockkit-1212\t-live.sh b9cd883e967d5929177abfacf92f8bb5f4125284635ebe0a3fc3880348b3de3a / cccbbc39b280a8ee025c78061916f2fd88e76f13bac2db10377976c47dfee243
- scripts\Test-InterlockKit-1212.ps1 8db1129b38e0eb13ea645a8e43c54e73c6eaad8b91c2c90c040c6a1acfa253a5 / d1864d5b72f04b3a591abb3a3605de06db48c6b86ac4dbb38c1fd9c2da6d0692
- scripts\interlockkit-1212\t-static.sh unchanged (4de29b8c...).
- All LF, no BOM.

### Results
- `bash -n` t-live.sh and t-static.sh: rc 0. PowerShell ParseFile on the .ps1: 0 errors.
- **B-1 repro:** the reviewer's Git-bash script (`scratchpad\r15e\t1e.sh`, a copy of `r15c\t1.sh` plus one case).
  - Old pipeline form: `LIVEFAIL after pipe=0`, `LIVE-DONE failed=0`.
  - New `n=$(...)` form, with a count of 2: `LIVEFAIL after fix=1`, `LIVE-DONE failed=1`.
- **B-2 scratch test:** `scratchpad\r15e\sweep.sh` uses the sweep block copied byte-for-byte from t-live.sh.
  - Only expected FAIL rows plus PASS rows: `RESULT|PASS|fail-sweep...`, failed=0 (unchanged).
  - With T3-capture, T3-wait-extra and T9-replaced-inv-lock:Xlock added: `RESULT|FAIL|fail-sweep: unexpected FAIL rows: T3-capture T3-wait-extra T9-replaced-inv-lock:Xlock`, failed=1. This shows exact names are used, not prefixes, and that the `.` is escaped.
  - Empty verdicts.tsv: FAIL, failed=1.
- **OVERALL block (.ps1) unit check:** the six cases (all ok; live exit 137 with LIVE-DONE missing; LIVE-DONE failed=1; static failed; live part absent; -StaticOnly) gave PASS only for the all-ok case.
  - While testing it, I found and fixed one defect in my own new code: `$x = if (...) { @(...) }` unrolled a single line to a string. It is now `@(if ...)`.
- **-DryRun** `-Commit b4a6f08af9bd7c2a1145150eada0e3e8dd63958e -OutDir D:\jarvis-work\b6r1\pt\iltest-r15e-dryrun-20261215`: inputs were staged and hashed, and no VM was cloned or started.
- **Still needs the live run** on real systemd 255. If a legitimately failing row is missing from XF, the fail sweep will show it by name, and it must then be added to XF with a recorded reason.

---

## r16a (fixture/alertctx core loading) - 2026-12-15

Source: `D:\jarvis-work\b6r1\DIAG-A27i-5-1215.md` section 1 (KIT BUG: the admission fixture never reaches the candidate's `main()`). Scope: only `vmproof\guest\jarvis-death-check-admit-fixture` and `vmproof\guest\il_alertctx.py` were changed. il-lib.sh, g27i-interlock.sh and REVIEWED-INTERLOCK-SUMS.txt were not touched, and no VM was started. Backups are `*.bak-r16` next to each file. Both files are LF with no BOM.

### Change
- **Fixture:** `import runpy` is added. After the effective-command check and before `module = types.ModuleType("b6r1_candidate")`, this line is added: `runpy.run_path(MAINT, run_name="_cp0708_installed")` (with a 3-line comment).
- **il_alertctx.py:** `import runpy` and `MAINT = "/usr/local/libexec/jarvis-safety-maintenance"` are added, and the same preload goes immediately before `exec(compile(raw, CANDIDATE, ...))`.

### Verification against production (code 1573d9c)
- **Production path:** the candidate's own production path, `jarvis-death-check:247-254` (`__main__`), runs `protect(SELF)`, then `protect(HELPER)`, then `runpy.run_path(HELPER, run_name="_cp0708_installed")`.
  - The fixture already runs `protect()` on SELF, CANDIDATE and MAINT (fixture:93-94) before any load. CANDIDATE is the death-check's SELF, and MAINT is its HELPER.
  - The candidate's bytes are hash-checked against the anchor before the preload.
  - So the preload is the same call, with the same run_name, on the same custody-checked file, as production makes.
- **What the run_name triggers:** with that run_name, the maintenance helper (`jarvis-safety-maintenance:16-45`) runs `_load_installed_core()`. That function:
  - checks that every directory up to `/srv/jarvis/app/core` is root-owned and not group- or other-writable;
  - opens `safety_binding.py` and `safety.py` with O_NOFOLLOW and requires each to be root-owned, not g/o-writable, a regular file with one link;
  - compiles the source only, with no bytecode, into `sys.modules["core"]` (a package with `__path__ == []`).
- **Why the candidate then works:** the candidate's import-time `bind()` (non-main path, `:247-249, 267-268`) re-runs the helper with the default run_name. That run skips the loader, and its `from core import safety, safety_binding` now resolves to the custody-loaded modules.
- **No check is bypassed:**
  - The fixture's own checks are unchanged: custody, anchor, clone identity, candidate sha256 and effective command.
  - The preload ADDS the production custody check of `/srv/jarvis/app/core`. Before, the non-main path had no such check, and it could not have imported `core` anyway.
- **Kit B-1 / r2 Condition 4 (admission-only):**
  - The preload runs only the helper's module top level: the loader plus function definitions. It calls no operation, such as assert_flag or fold. The helper's `__main__` CLI block is not run, because run_name is not `__main__`.
  - The fixture still replaces only `flag_states()` and still calls only `main([], environ)` (admit mode, no arguments). Post-stop, alert, status, replay and the writer stay production bytes.
  - Nothing new can be reached beyond admission.
- **Residual (unchanged class):** the helper file is read twice, once by the preload and once by the candidate's bind. Both reads take the same root-owned, protect()ed path. That is the same TOCTOU class as the existing candidate read, and it is not widened.
- **il_alertctx.py:** this probe does not run `protect()` on MAINT, just as it never did for CANDIDATE (it is a diag-only probe). The preload still applies the helper's custody check to `core`.

### Local test (Windows; `D:\jarvis-work\b6r1\r16\`)
- **Tree:** `r16\tree` holds `srv\jarvis\app\core\{safety_binding,safety}.py` and `usr\local\libexec\{jarvis-death-check,jarvis-safety-maintenance}`, taken with `git archive 1573d9c`.
  - The candidate's sha256 is f2a3429ab789b4c1760d964737a44a50729678792c84f2c255ab0abf50ac4fed, which equals the reviewed pin.
- **Driver:** `r16\driver\r16_driver.py` runs under `python -I -B` (3.12.10). For each case it slices the lines under test out of the file itself (old = .bak-r16, new = edited) and runs them:
  - fixture: from after the effective-command refuse through the "candidate does not expose" check;
  - alertctx: from `with open(CANDIDATE` through `b = m.binding`.
- **Shim (test-only):** drive-less POSIX paths are mapped into the tree, stat modes are made POSIX-like (g/o-write bits cleared; uid is already 0 on Windows), and missing O_* flags become 0.
- **Results** (`r16\out\r16-results.txt`):
  - In every case, `core` was not importable without the preload.
  - fixture-old: `ModuleNotFoundError: No module named 'core'` at jarvis-safety-maintenance:45, through candidate bind:263, then load_maintenance:249. This reproduces the DIAG.
  - fixture-new: ok. The candidate exposes flag_states, present_flag, main and bind. `module.binding is sys.modules["core.safety_binding"]`, and `core.__path__ == []`, so the binding is custody-loaded from `\srv\jarvis\app\core\safety_binding.py`. The loaded modules are exactly core, core.safety and core.safety_binding.
  - fixture-new-negcustody (core dir reported g/o-writable): `RuntimeError: unprotected helper import directory: \srv\jarvis\app\core`, so it fails closed. In the real fixture this propagates as exit 1 with nothing admitted.
  - alertctx-old: the same ModuleNotFoundError.
  - alertctx-new: ok, with the same evidence. alertctx-new-negcustody: the same RuntimeError.
- **Not exercised on Windows:** real root ownership and POSIX modes (they were shimmed), O_NOFOLLOW, the real `python3 -IB` shebang on Linux, the fixture's `main()` gates (euid, anchor, systemctl effective command), and the candidate's `main()` admission itself.
  - Linux dry check: `sudo /usr/bin/python3 -IB -c "import runpy; runpy.run_path('/usr/local/libexec/jarvis-safety-maintenance', run_name='_cp0708_installed')"` must exit 0.
  - The live A27i-5 / D-IL-ALERTCTX re-run must show the `B6R1-ADMIT-FIXTURE clone=` line and a candidate TERMINAL line.

### Files (sha256 new / .bak-r16)
- guest\jarvis-death-check-admit-fixture 61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915 / a19d9204fe2af0f97eb36d0b31f2fb159951ec1a2bc7acceea2b975cb5d3d9d9
- guest\il_alertctx.py 8040c0aa7a7f2436e48e984e22d49218c72cebac77eebbcda6a052f14cb5a6e0 / 3ea9d2fd9f5c4b0c82696be6c7548a2af233e8a64beaec5b83e97290c891addb

**Re-pin needed (not done here):** in REVIEWED-INTERLOCK-SUMS.txt, `kit/jarvis-death-check-admit-fixture` must become 61923c88...6915 after the fixture change is re-reviewed (Kit B-1: reviewed fixture). Any per-run kit.sha256 and the r2 `New:` hash list (fixture a19d9204, il_alertctx 3ea9d2fd) are superseded by the hashes above.

## r16c (contract r3.3, diag order) - 2026-12-15

Source: `D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r5-RULING.md` (option (b); read as UTF-8). Scope: the contract and the
Diag driver's rehearsal order only. il-lib.sh and g27i-interlock.sh (r16b) and the admit fixture and il_alertctx.py (r16a) were not touched.
No VM and no VirtualBox command was used. LF, no BOM.

**Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r3.2 -> r3.3.**
- Old sha256 c94c41e4456dd79f1214f77340630bbd7eb183d35ba74f2328ce0ead4cd269ae (backup `CONTRACT-B6-R1.md.bak-r16c`, same hash).
- New sha256 af11357c33547cc9b05e5cc88e8201b90c18aa7ac63ddd16827553e37ded347b.
- §7.2 A27i table: the **Formal Clone A** and **Authorized HALT-held diagnostic clone** rows were replaced by the r5 rows. The
  "Common probe acceptance" text was inserted immediately below the table, with one blank line before it. It keeps the ruling's "> " quote
  marker, as the other Council texts in this contract do (for example the A27i placement and A27i-6c texts). Curly quotes and arrows are kept.
- Recorded as r3.2 was: Status line "revision 3.3 ... r2.1-r3.3"; an "r3.3 authority" line (r5, option (b), delegated by Aditya, G-3,
  Decision 58; second-person check pending (Javed)); an r3.3 change log after the r3.2 log; an "r3.3 ruled" paragraph in §9.1; the
  footer "END OF CONTRACT revision 3.3". The A27i block heading also names r5 as the source of the two rows and the acceptance text.
- Verification (Python, byte-level): each of the 3 texts appears exactly once in the contract. Each also appears as a whole line in the
  ruling bytes (`'\n' + line + '\n'`). The two rows are adjacent, and the acceptance line comes right after the blank line that follows
  the `A27i-9 and A29` row.

**Diag `D:\jarvis-work\b6r1\vmproof\Invoke-B6R1-Diag.ps1` rehearsal order.**
- Old sha256 28a68b0c883e8f9940852293e23758d3ce5a0ea285a232480022b0f9e408832c (backup `.bak-r16c`, same hash).
- New sha256 4d240f11e372ec1d92ecc7e3482388eeee05dfbffac3b3fa44ddeae749f6c637.
- Change: in `$ilSeq`, D-IL-ARMED now runs before D-IL-V9 (it ran after it). D-IL-V9 contains D-IL-V9-rb, which opens an incident.
  Every other entry and its order is unchanged. The header comment was updated to match. No second enrollment was added.
- Is the fixture untripped at D-IL-ARMED? Evidence from run `jarvis-b6r1-diag-261215-20261214T185740Z` (runner log `diag-1215.out`):
  - D-IL-S12-verify (step 26) exited 0, VERIFIED.
  - D-IL-S12-clean (step 29) recorded `db.switch=ARMED witness.state=ARMED writer_latched=false`, even though that row exited 1.
  - The step-31 latch reason names the incident `4ca94e14...` (UNCORRELATED_STOP) from D-IL-V9.
  - So no step before D-IL-V9 tripped the fixture, and with the new order D-IL-ARMED meets an ARMED fixture. The earlier steps
    are A14-A16, A18, D-IL-LIN-L/LR, D-IL-STOPORDER, A27i-0 and the D-IL-S12 steps.
  - D-IL-V9 now runs on the fixture that D-IL-ARMED tripped. Whether g27i's D-IL-V9-halt and -rb judges accept a tripped fixture
    (the r5 rows require only TRIPPED read-back and a correlated TRIP) is a kit-side question for r16b.
- Checks:
  - PowerShell ParseFile: 0 errors.
  - `-InterlockRehearsal -DryRun -VmMemoryMB 1536 -Commit b4a6f08af9bd7c2a1145150eada0e3e8dd63958e -Repo D:\jarvis-work\b6r1\final`:
    HALT lint PASS on 38 files, **FAIL count 0** (log `D:\jarvis-work\b6r1\r16c-dry-DIL.txt`). The sequence lists step 30 D-IL-ARMED,
    then step 31 D-IL-V9.
  - Extra dry run with `-ReviewedInterlockSums D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt`: FAIL count 1, row `IL-review`
    (`kit/jarvis-death-check-admit-fixture` 61923c88... != reviewed a19d9204...). Log: `r16c-dry-DIL-sums.txt`.
    - This comes from r16a's concurrent fixture edit, which needs re-review and a new sums record. It does not come from the reorder.
  - kit.sha256 changed between the two dry runs, 10 s apart: only `g27i-interlock.sh` differed (4979f91e... then 2d7094af...).
    This shows r16b was editing it at the time. The dry runs are therefore not a pin of r16b's final kit.

## r16d (g07i staging, sed, ti guard) - 2026-12-15

Scope: guest\g07i-interlock-linux.sh only (backup `g07i-interlock-linux.sh.bak-r16d`, sha256 fea6595d...), plus a new local
test `D:\jarvis-work\scripts\interlockkit-1212\t-g07i-judge.sh`. Source: `DIAG-LIN-1215.md` sections 1, 3(c), 4. No VM touched.
New g07i sha256 152740415d746af3b35cf8d48857b6134027e5df4807a7efcda91898bfe810e6; t-g07i-judge.sh 92d4d124... LF, no BOM.

### Changes
- **Mode `l` staging (s1):** after app.tar, also `rec runuser -u jarvisadmin -- tar -x -C "$H" -f /home/jarvisadmin/b6r1/rootfiles.tar`
  (the g28-hermetic.sh:13 pattern), then `rec test -f "$H/deploy/systemd/jarvis-platform.service"`. Each of the three folds
  into CAP (`CAP=1` moved before the extraction), so a failed staging fails the gate instead of surfacing as a test failure.
  Layout checked against the diag run's tars: app.tar holds `01-CORE-ENGINE/...` (test at `01-CORE-ENGINE/tests/...`, so
  ENGINE = `$H/01-CORE-ENGINE`, ENGINE.parent = `$H`); rootfiles.tar's top levels are `.github 02-DOCUMENTATION apps deploy`
  and include `deploy/systemd/jarvis-platform.service`, with 0 `01-CORE-ENGINE/` entries, so nothing in app.tar is overwritten.
- **judge_nodes (s4):** the sed is `s|^PASSED $te::([A-Za-z0-9_]+).*|\1|`, where `te` is `$T` with its dots escaped. The sweep
  found a second kill path the diag did not name: `bad=$(grep -E '^(SKIPPED|...)' | head | tr)` returns 1 under pipefail
  when there are NO bad lines, so even after the sed fix an all-PASS run would have died at that point. The same holds for
  `passed=`/`funcs=` when there are 0 PASSED lines. Now every substitution is `{ grep ... || [ $? = 1 ]; }` (no match is not
  an error, a real grep error still is), `grep -m 5` replaces `head` (no SIGPIPE), and each assignment carries `|| { ...; jok=0; }`.
  A missing or empty capture sets jok=0. Any jok=0 is a FAIL, and the verdict is always written. The tail check is
  `[[ $last =~ ... ]]` (no pipe) and now also rejects `xpass`.
  Also hardened against errexit: lr `scan()` cp (a failure gives SC=0), and the lr/ti pytest copies (`rm -f` then `cp || true`,
  so a missing copy makes judge_nodes FAIL). In the ti census, `find|wc` and the `ilfix.py parse|sed` assignment were the last
  command of an `||` list and so were fatal on failure. They now set ERR, which gives a census-unreadable FAIL + halt_guard + finish.
  The other sed in the file (`s/^state=\([A-Z]*\) .*/\1/p`) has no variable and was left alone.
- **ti guard (s3c):** before the census and the pytest run, the script checks `20-b6r1-probe.conf` and any `*b6r1*` file in
  `jarvis-platform.service.d`, `jarvis-.service.d` and `service.d` under /etc, /run, /usr/local/lib, /usr/lib and /lib
  `systemd/system`, plus `/run/b6r1-probe-mode`. If any is present (or is a symlink), the result is
  `verdict D-IL-INTEGRATION FAIL "proof-only probe drop-in present [...] -> STOP"`, then halt_guard and finish. Otherwise it records `$S-no-probe PASS`.
  This guard does not remove the probe. Removing it is r16b's g27i fix (s3 a/b).

### Tests
- `bash -n` on g07i: rc 0. `bash -n` sweep over all guest\*.sh: all rc 0.
- `t-g07i-judge.sh OLD NEW STEPS W` (Git bash). The fixtures are the real pytest blocks taken from the diag run's
  22-D-IL-LIN-LR.out (41 lines, `1 failed, 2 passed, 19 deselected`) and 33-D-IL-INTEGRATION.out (44 lines, `1 failed, 4 passed`),
  plus synthetic all-PASS (lr, lr parametrized, ti), rc=1, skipped, 2-of-3, missing and empty cases. **RESULT fails=0:**
  - the old sed fails with `char 70: unknown option to 's'`, and the new one extracts `test_lr_1_x`;
  - the OLD judge_nodes DIES (no verdict, exit 1) in all 8 cases, the all-PASS ones included;
  - the NEW one gives FAIL for real 22 (2/3) and real 33 (4/5), PASS for the 3 all-PASS cases, and FAIL for rc=1, skipped,
    2-of-3, missing and empty, with "SCRIPT-CONTINUES" every time;
  - the guard loop, on a scratch root: clean (only 10-cp0708-interlock.conf) gives empty; it catches 20-b6r1-probe.conf in /etc,
    a `*b6r1*` drop-in in /run, and the mode file.
- Dry runs at b4a6f08af9bd7c2a1145150eada0e3e8dd63958e, `-Repo D:\jarvis-work\b6r1\final`:
  - Diag `-InterlockRehearsal -DryRun -VmMemoryMB 1536`: HALT lint PASS on 38 files, FAIL count 0, kit.sha256 8afd1a1e...
    (log `r16d-dry-DIL.txt`).
  - Clone A `-DryRun`: HALT lint PASS on 32 files, FAIL count 0, kit.sha256 4d9b5c5a... (log `r16d-dry-CloneA.txt`).
  - Other agents (il-lib, g27i, fixture, il_alertctx, Diag driver) were editing concurrently, so these kit hashes are not a pin.
    No dry-run breakage was seen.
- Not verifiable off-guest: the real `runuser tar` of rootfiles.tar into `$H`, and t19 passing on systemd 255 (expected, per DIAG s1).

---

## r16b (early stop, A27i-1 probe state, env rule) - 2026-12-15

Owner: il-lib.sh and g27i-interlock.sh only (plus a new test file). Sources: `DIAG-A27i-5-1215.md` (s.2, s.4 A27i-1 and A27i-0/S12 rows), `DIAG-LIN-1215.md` s.3 (leftover probe), and `council\COUNCIL-b6r1-interlock-v2-r5-RULING.md` (option b, "Kit changes"), as relayed by the coordinator. Backups `*.bak-r16`, taken before any edit. The admission fixture, il_alertctx.py, ilj.py, g07i and the drivers were not touched. No VM was started; the dry runs only ran their read-only `VBoxManage list runningvms` precondition print.

### Changes
1. **Early stop without weakening (DIAG s.2).** New `il_adm_established START INV` (il-lib): INV is 32 hex and the LAST verdict rows `START-start-job`, `-admission`, `-admission-line` and `-record` (PENDING for INV on this boot) are PASS (`il_rows_pass` over verdicts.tsv). New `adm_skip` (g27i): when that fails, ONE FAIL row `<case>` names why and what is not run, the unit is brought to rest (stop only if still running; a running alert instance is waited for, bounded 300 s), live state RECORDED, reset. Applied in `abnormal()` (A27i-5a..g, 6a/6b: stop window and `-again` skipped), A27i-4 (cycle stop/clean skipped, loop ends), A27i-6c1, 6c2, A27i-7 (before the writer fault), A27i-8a (handler fault removed), 8b, 8c, 8d. Every skipped row would have failed closed; when the admitted start is good, nothing changes. The misleading `-again` PASS (40:224) cannot occur any more.
2. **Probe state (DIAG s.4, DIAG-LIN s.3).** `il_require_production STEP [expected]`: a probe drop-in present at entry is a FAIL (RECORDED for D-IL-V9-halt, which follows D-IL-V9-rb), then it is removed (`il_probe_off`), and `-probe-gone` plus `-production-commands` (unit HALT line, restart-block check, death-check, reviewed post-stop, platform ExecStart) are checked. If those fail, nothing is started. Used before A27i-1 and D-IL-V9-halt. Every step now ends through `step_finish` = `il_probe_end` (probe removed, `-end-probe-gone` checked) + flags + finish, except A27i-6d-pre/6e-pre (the probe must survive the boot). This covers D-IL-ARMED, A27i-3hc and A27i-3d. A27i-0, D-IL-S12-* and A27i-9 already checked or removed the probe. A27i-1 record check: absent as before, except on a diag clone where a record existed at entry (diag order runs A27i-1 after A27i-3d's fixture release): then that record must be unchanged.
3. **Env rule (A27i-0, D-IL-S12 false FAIL).** `IL_ENV_FORBIDDEN` is now exactly the runbook Stage 9i check 4 `reserved` set (= the code's RESERVED, RESERVED_PREFIXES, INJECTION_PREFIXES and INJECTION_NAMES). This adds MAINPID, MANAGERPID, JOURNAL_STREAM, NOTIFY_SOCKET, LISTEN_*, TRIGGER_*, HOSTALIASES, RESOLV_HOST_CONF, ENV and JARVIS_CLEAN_EXIT_*. Prefix suffixes use `[A-Za-z0-9_]*`, the code's startswith rule, which is stricter than the runbook. The only exemption is the exact names PYTHONDONTWRITEBYTECODE and PYTHONUNBUFFERED (`IL_ENV_ALLOWED`, = the runbook's `allowed` and the code's INJECTION_ALLOWED). The custody check also requires root:root and 1 link, as the runbook does. A failed read is not clean, and no pipeline decides. The evidence lists the names found.
4. **COUNCIL r5 probe rows.** The probe lists are unchanged. A27i-2 and D-IL-V9-rb (`identical`, kind rb) and A27i-3h (`norb`, kind halt-dc) use `il_probe_incident_case`:
   - Judge args (`IL_PROBE_INC_COMMON` + row arrays): start job failed; unit result exit-code; exactly one failing ExecStartPre (exited/4 or exited/3); the row's precommand line (rb: exactly one RESTART-BLOCK-REFUSAL from rb-check, no admission terminal, no ADMISSION-FLAG line; halt-dc: exactly one ADMISSION-FLAG phase=initial HALT for the invocation from the admission helper, admission terminal REFUSED_HALT rc=3, no HALT or restart-block refusal line); no main execution; post-stop terminal UNCORRELATED_STOP and its exact line with rc=1; ExecStopPost exited/1; exactly one INCIDENT line, id=subject=inv, opened_by=post-stop, with detail `... precommand evidence unavailable: InsufficientEvidence: unexpected start precommand list`; legs incident, HALT, RESTART_BLOCK, TRIP, alert, HANDLED in order, each once; TRIP CONFIRMED; alert NO_TRANSPORT; handler terminal incident rc 1 (exact alert line, class UNCORRELATED_STOP); exactly 1 STATE-WRITER-TRIP in the window, peer uid = manifest reader, code=TRIPPED, (correlation_id, child pid) equal to the TRIP leg; zero REFUSED-START, REFUSED_START callback, CLEAN or ADMITTED lines.
   - Exact process classes of the invocation, from the judge summary: rb `{rb-check:1, death-post:1}`, halt-dc `{death-start:1, death-post:1}`. Extra or missing processes FAIL.
   - Durable state: the census for inv shows halt/rb CONFIRMED, trip CONFIRMED, alert NO_TRANSPORT, handler INCOMPLETE. The incident file `incident-<inv>` (JSON) has incident_id = subject = inv, boot_id = this boot, class UNCORRELATED_STOP, opened_by post-stop.
   - Inventory: `il_inv_compare STEP A B INV` permits exactly one non-lock delta, a NEW `incident-<inv>` that is root:root 0600, 1 link, no ACL, regular. It is removed from a filtered copy of the post snapshot (kit and runbook-tool snapshots), then the unchanged rule runs. Any other delta, or a missing or pre-existing incident, still FAILs. Everything is relative to the pre-test baseline, so a fixture already TRIPPED by D-IL-ARMED (new r16c order) is accepted: "new incident" and "one TRIP" mean in this window.
   - Admission record preserved as found (absent stays absent; was A27i-2's unconditional absence assertion). Authenticated DB + witness TRIPPED read-back. H0/R0 checked before and after. Transport set absent for A27i-2 and D-IL-V9.
   - Production controls keep the journal-only judge: A27i-1 and D-IL-V9-halt use `il_refusal_case` (trips=0 in that window, so a previously tripped writer is fine).
5. **D-IL-ARMED hard gate.** If `D-IL-ARMED-before-auth` or `-armed-before` (ARMED/ARMED/writer_latched=false, authenticated, immediately before) is not PASS, then `D-IL-ARMED-transition` FAILs and the start, the transition assertion and `-a-again` are skipped. Otherwise the transition PASSes only if all of these rows of this start PASS: before-auth, armed-before, a-start-job, a-pre-exit, a-admission, a-no-admission-line, a-post-stop, a-no-main-execution, a-incident-correlated, a-incident-ordered, a-leg-halt, a-leg-restart-block, a-leg-trip, a-writer-trips, a-writer-trip-peer, a-writer-trip-correlated, a-trip-child-uid, a-durable, a-readback-auth and a-readback-tripped. The read-back must also show TRIPPED/TRIPPED/writer_latched=true.
- Interface with Diag.ps1 (r16c): none needed. The step names are unchanged, and D-IL-V9 sets its own probe and transport.

### Tests (new `D:\jarvis-work\scripts\interlockkit-1212\t_r16b_kit.py`, sha256 0f540ed8dbcec25ed10d0451253fc641c9aba4e5e09c40b238722dae3907ca10)
It reads the arrays and Python helpers from il-lib.sh by sourcing it in bash, and runs them with the real ilj.py. Result: **116/116 OK** (Git bash + Python 3.12).
- Judge, pass shapes modelled on the rehearsal evidence (37-A27i-2, 34-A27i-3hc, 30-D-IL-V9: process sources, exits, terminals, legs, writer TRIP correlation): rb and halt-dc PASS every row.
- 28 FAIL shapes:
  - missing: TRIP leg, writer TRIP, incident line, refusal line, handler, ExecStopPost exit, end marker, ADMISSION-FLAG, admit terminal;
  - extra: REFUSED-START, REFUSED_START callback, second writer TRIP, admission helper ran, main ran, CLEAN, second failing precommand, unit HALT line, rb line, two flag lines;
  - ambiguous/invalid: two invocations, post-stop rc 0, alert rc 0, other incident detail, uncorrelated TRIP, TRIP UNCONFIRMED, each row judged with the other row's args.
- Class, permit and incident-file helpers: 33 cases. These include permit-then-compare, where only the incident delta PASSes and a changed record or an extra entry FAILs.
- Env rule: 38 cases. The template at 1573d9c is CLEAN, and every reserved or injection name is BAD. The cases are cross-checked with the runbook's own Python rule. The differences are only stricter: `LD_preload` (the code's rule), plus the runbook's plain-line rule for `export`, which the runbook block itself enforces at Stage 9i. An unreadable file is BAD.
- il_adm_established / il_rows_pass: 11 cases.
- Existing `t_ilj_cases.py`: 101/101 OK (ilj.py unchanged).

### Files (sha256 new / .bak-r16)
- guest\il-lib.sh 10c7a67158ce2942b8cf46b04dbe1aac7d0c9b6d760307fab739257b811b0cd2 / 8a310bdd42419d621ef6aa9b85a2bc6a1d3e48e291efced5312518d67b7f254c
- guest\g27i-interlock.sh 40451a3e741d337c43be334f5de9ad2cf4a76a8085c09c8ca7cac17158cc8f2a / 4979f91e658a12cb6d7d3632bccf24c0b754fa40e1801ff0ea4f56e7b1c7fc4e
- All LF, no BOM. `bash -n` (Git bash.exe): rc 0 for both.

### Dry runs at b4a6f08af9bd7c2a1145150eada0e3e8dd63958e (-Repo final; logs `D:\jarvis-work\b6r1\r16b-dry-*.txt`)
| Run | Files | Lint | Result | kit.sha256 |
|---|---|---|---|---|
| Clone A | 32 | HALT lint PASS | FAIL 0 | 0b62766d... |
| Clone B | 20 | lint PASS | FAIL 0 | 1d70d79d... |
| Diag -Pass2 | 27 | HALT lint PASS | FAIL 0 | f8c4465a... (unchanged: no il-lib) |
| Diag -InterlockRehearsal | 38 | HALT lint PASS | FAIL 0 | aa1a9456... |
| same, -ReviewedInterlockSums | 38 | HALT lint PASS | FAIL 0, IL-review PASS | aa1a9456... |

### Needs (not done here)
- Independent review, then re-pin of the kit. The ruling requires this before rerunning the affected diag rows.
- Live confirmation of the exact incident-detail text and post-stop/alert rc on systemd 255. The patterns come from the code at 1573d9c (`refusal_evidence`, `open_incident`) and the rehearsal verdict rows, because the per-case journal JSONs were not collected.
- A27i-1's record-preserved branch applies on diag clones only. Clone A keeps the strict absence check.

## r16t8 (T8 cmdline-present classification) - 2026-12-15

Owner: T8 fixer (ilj.py + t_ilj_cases.py only). Evidence source: the live run `D:\jarvis-work\b6r1\pt\iltest-r16-1`. Its `live-out.tar` holds `b6r1proof\T8.journal.json` (17 entries, invocation c3f8dde4..., boot fd4162b3...).

### Root cause (now read from the real capture, not inferred)
- The HALT line (pid 6194) was journaled while sh was still alive, so it carries:
  - SYSLOG_IDENTIFIER=sh, _COMM=sh, _EXE=/usr/bin/dash, and a _STREAM_ID;
  - `_CMDLINE` = `/bin/sh -c "if test -f /etc/jarvis/HALT; then echo \"JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present\" >&2; exit 3; fi"`.
- journald (systemd 255) wraps an argument that contains spaces in double quotes and backslash-escapes the inner `"`. The old prefix `/bin/sh -c if test -f /etc/jarvis/HALT` therefore did not match, and the line fell to `main`.
- The r15a/r15b executor-context hypothesis does not explain this capture. The executor branch stays in place: it is harmless and fails closed.
- Manager evidence in the same capture: exactly one ExecStartPre exited/3, no ExecStart exit, no Started message.

### Fix (ilj.py)
- `HALT_PRE_ARGV` is the reviewed unit's HALT ExecStartPre as argv (`git -C D:\jarvis-work\b6r1\final show aa265c2:deploy/systemd/jarvis-platform.service`; the unit-of-record.service in iltest-r16-1 has the same line).
- `HALT_PRE_CMDLINES` holds exactly two strings derived from that argv: the space-joined form, and journald's quoted form. The quoted form is byte-equal to the live `_CMDLINE` (asserted by a case).
- A cmdline-present `sh` line is halt-pre only if `_CMDLINE` is exactly one of those two strings and `sh_context_ok` holds. This replaces the old prefix match, which is stricter: a prefix, a trailing character or a one-character change is `main`.
- Unchanged:
  - the cmdline-absent rule (exact HALT text only);
  - PID and _STREAM_ID uniqueness;
  - refusal-line needs exactly one manager ExecStartPre exited/3;
  - no-main-execution needs no main line, no unattributed unit line, no ExecStart exit and no Started message.
- No main-process line is ever reclassified: a non-`sh` identifier, or any other sh/dash cmdline, stays `main`.

### New judge cases (12; the real capture is embedded verbatim in t_ilj_cases.py as REAL_T8)
- The quoted form derived from the reviewed argv equals the live `_CMDLINE`.
- The real T8 capture with the il_refusal_case T8 args: PASS on every row.
- These mutations of the real capture FAIL:
  - cmdline one character different (`exit 4`): refusal-line and no-main-execution;
  - cmdline plus a trailing space: same;
  - an old-prefix-only cmdline: same;
  - _EXE=python: same;
  - a real python main line added: no-main-execution;
  - a python main printing the HALT text: refusal-line and no-main-execution;
  - a second line from pid 6194: same;
  - the exited/3 record removed: refusal-line and pre-exit;
  - a Started message: no-main-execution and start-job;
  - an ExecStart exit: no-main-execution.

### Files (sha256 new / .bak-r16t8)
- guest\ilj.py e019d9e5513be397cb22f5a8e9024de439bfb18d22e65ab78799591d47a99303 / 3e517347662189087d9a8b8d22544db32052399891614dbeaca926ac17ddc74e
- scripts\interlockkit-1212\t_ilj_cases.py 8578df6aac8382c7ebf4c8a608d0d58765abc1b61abed6436354a327ff3689b6 / 2402accd5b73891dd408b2b6377e29ed3b8d30d3a2c7a9f3f2b668597dac0ed1
- Both LF, no BOM.

### Results
- `python -I -m py_compile ilj.py`: OK.
- `t_ilj_cases.py <guest>`: SUMMARY 113/113 OK (101 + 12).
- `t_r16b_kit.py <guest> "C:\Program Files\Git\bin\bash.exe"` (t_r16b_kit.py 0f540ed8..., unchanged): SUMMARY 116/116 OK, rc 0.
- The real r16 T8 capture, re-judged by the CLI with the T8 args: 0 FAIL rows.
  - refusal-line PASS (['halt-pre'], exited/3 records 1);
  - no-main-execution PASS (0/0/0/0);
  - pre-exit PASS;
  - process-sources `6194:halt-pre:sh:sh:/usr/bin/dash:/bin/sh -c "if test ...:n=1`.
- Coupling note: the classifier is pinned to the reviewed HALT ExecStartPre text. If the unit of record changes that line, `HALT_PRE_ARGV` must be updated, and until then T8 fails closed.

## r17b (S12-detect exit 4) - 2026-12-15

Source: `D:\jarvis-work\b6r1\DIAG-S12-1215.md` fixes 1 and 2. That diagnosis found a kit expectation bug. The product (aa265c2) and
CONTRACT-B6-R1 §4.8 agree that `verify` at S5 runs C8 inside step 14, and that a step 14 failure exits 4.

**Correction to the r12 note at L45 (history kept).** L45 says `D-IL-S12-residual -> verify exit 1 naming the file`. That is superseded.
The correct expectation is `verify` exit 4 `STOP: B0 finding at the final inventory: present: <file>` (CONTRACT-B6-R1 §4.8: C8 runs inside
step 14 on verify; a step 14 failure exits 4). The exit-1 expectation was the kit author's. No Council ruling and no contract text set it.

**Kit `D:\jarvis-work\b6r1\vmproof\Invoke-B6R1-Diag.ps1`:**
- Old sha256 4d240f11e372ec1d92ecc7e3482388eeee05dfbffac3b3fa44ddeae749f6c637 (backup `.bak-r17b`).
- New sha256 73d0c090e8a942e30525f110ffc12863358118e5058cf4e03bd0ed88bc098923.
- Row change: `D-IL-S12-detect` now expects `'4'`, described as 'verify exit 4 STOP naming the residual file (contract 4.8: step 14 C8 failure)'.
- Residual-name check:
  - It is now keyed on `$e[0] -eq 'D-IL-S12-detect'`, not on `$want -eq 1`.
  - On stdout it requires both `STOP: B0 finding at the final inventory: ` and `present: /usr/local/libexec/jarvis-restart-block-check`.
  - The result message suffix is now `, STOP naming the residual file`.
  - A27i-9-verify (also exit 4) is not affected.
- The header comment now says "verify exit 4 STOP naming it".
- The runbook was not changed: it is pinned. The L2469 "refuses" wording is still a recorded follow-up for the next reviewed runbook revision.

**Checks:**
- PowerShell ParseFile: 0 errors. LF, no BOM.
- The new verdict expression was checked in process against the observed stdout. Exit 4 with the real line gives PASS. Exit 1 gives FAIL.
  Exit 4 naming another path gives FAIL. An `A27i-9-verify` exit 4 without the residual line gives PASS.
- Dry run `-InterlockRehearsal -DryRun -VmMemoryMB 1536 -Commit aa265c2a3d6504bf9205712baa668eb08c3f8d78 -Repo D:\jarvis-work\b6r1\final
  -ReviewedInterlockSums D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt`:
  - HALT lint PASS on 38 files, kit.sha256 5e6396b1..., **FAIL count 0**.
  - Log: `D:\jarvis-work\b6r1\r17b-dry-DIL-sums.txt`.
  - A dry run does not execute the verdict branch, so that branch is covered only by the in-process check above.
- No VirtualBox command was used.


## r17a (per-source incident order) - 2026-12-15

Owner: T8 fixer (ilj.py + t_ilj_cases.py only). Source: `D:\jarvis-work\b6r1\DIAG2-1215.md` section 1. No product code was touched.

### Change (ilj.py `judge()`, legs=ordered)
- **Scope.** The change applies only when `--admit=incident`, which is used only by `gate_incident` and `refused_again`. Every other `--legs=ordered` / `sync` call keeps the earlier rule unchanged, including "each leg once".
- **Tagging.** Incident lines are source-tagged:
  - the invocation's process class (from `proc_lines`), or
  - `handler` (the OnFailure instance whose terminal record names the invocation).
- **The `incident-ordered` row (same name) requires all of the following:**
  - admission (`death-start`) is exactly [incident, HALT, RESTART_BLOCK];
  - post-stop (`death-post`) is exactly [incident, HALT, RESTART_BLOCK];
  - the handler is exactly [TRIP, alert, HANDLED];
  - no incident line from any other source;
  - journal order is admission < post-stop < handler;
  - every HALT and RESTART_BLOCK line is CONFIRMED;
  - one incident class;
  - every line names the same incident id, which is the invocation.
- **Unchanged:** `leg-halt` and `leg-restart-block` are still added. `leg-trip`, `leg-alert`, `incident-correlated`, writer-trips, `writer-trip-correlated`, `trip-child-uid`, and the durable state and read-back (il-lib) are as before.
- **Strictness.** This is at least as strict as before; the only expectation dropped is the impossible "each flag leg journaled once". It adds:
  - per-source attribution;
  - HALT before RESTART_BLOCK within each opener;
  - all flag lines CONFIRMED (before, only the first of each);
  - HANDLED exactly once;
  - no incident re-journal by the handler;
  - one class and one id;
  - global phase order.

### Council text check
- COUNCIL-b6r1-interlock-v2-r2-RULING.md:89 (F-3), confirmed verbatim: "The incident header may be journaled before either flag attempt. HALT is the first safety action and `RESTART_BLOCK` is the second. ... Then attempt authenticated writer TRIP and alert delivery ... Verify durable state independently of journal order."
- No ruling (r1-r5) and no line of CONTRACT-B6-R1.md requires each flag leg to be journaled once. That was kit wording only.
- The r5 probe acceptance rows (single opener) are not affected: they do not use `--admit=incident`.

### New judge cases (13; the real capture D-IL-ARMED-a is embedded verbatim, 33 entries)
- The capture comes from diag run jarvis-b6r1-diag-261215b-20261214T205130Z (`out\b6r1-guest-logs.tar`, `b6r1proof\D-IL-ARMED-a.journal.json`). It is judged with the `gate_incident` args (`--pre-exit=1`, `--handler-result=failed`, `--jarvis-uid=999`).
- The real capture PASSes every row.
- These mutations FAIL `incident-ordered`:
  - the handler TRIP is missing;
  - two TRIPs;
  - the handler TRIP is placed before the post-stop;
  - RESTART_BLOCK before HALT in the admission;
  - a second incident id (also fails `incident-correlated`);
  - a second incident class;
  - the post-stop HALT is UNCONFIRMED;
  - the admission RESTART_BLOCK is UNCONFIRMED (also fails `leg-restart-block`);
  - no post-stop re-open;
  - the handler re-journals INCIDENT;
  - a third HALT line;
  - the same capture without `--admit=incident` (the earlier rule still FAILs it).

### Files (sha256 new / .bak-r17)
- guest\ilj.py e03ab240007577b8e234812fbb3421c20990fdea3718ad706ead5bb47a2df57c / e019d9e5513be397cb22f5a8e9024de439bfb18d22e65ab78799591d47a99303
- scripts\interlockkit-1212\t_ilj_cases.py 53fc9ec4fb623ae21768b3e54d79e47aa12e841e4ea82aaf7c4a886151a8c2ee / 8578df6aac8382c7ebf4c8a608d0d58765abc1b61abed6436354a327ff3689b6
- Both LF, no BOM.
- The ilj.py hash must be re-pinned (review record and kit.sha256) and re-reviewed (kit B-1).

### Results
- py_compile: OK.
- `t_ilj_cases.py`: SUMMARY 126/126 OK (113 + 13).
- `t_r16b_kit.py <guest> "C:\Program Files\Git\bin\bash.exe"`: SUMMARY 116/116 OK, rc 0.
- The CLI re-judged the real captures D-IL-ARMED-a, D-IL-ARMED-a-again, A27i-3b and A27i-3b-again with the `gate_incident` / `refused_again` args. All four: `incident-ordered` PASS and 0 FAIL rows. Incident classes: RECORD_MISSING, RECORD_RESIDUE, UNRESOLVED_INVOCATION and RECORD_RESIDUE.
- A27i-6e-post was not re-judged (its capture comes from the item 2 admission path).
## r6 contract (r3.4) (2026-12-15)

Source: Council `COUNCIL-b6r1-interlock-v2-r6-RULING.md` (AMEND, option (a); G-3, Decisions 58 and 65; second-person check pending (Javed)); ruling sha256 cea52e44f32b501356f6ca2443e393cec88b14c4e2a674874578afe6028719db.

- Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r3.3 -> r3.4.
  - old sha256 (r3.3): af11357c33547cc9b05e5cc88e8201b90c18aa7ac63ddd16827553e37ded347b
  - new sha256 (r3.4): 335c3ebe7b35747655b9dedc5412668624b4524deef2f791df3b5d602d30bd2b
  - Backup: `CONTRACT-B6-R1.md.bak-ilv2-r6` (the existing `.bak-r6` is an older, 2026-12-12 backup and was not overwritten).
- Applied: header/footer 3.4; r3.4 authority line; r3.4 change log; r6 layout table in §1.2 (r3.0 interlock rows marked legacy); §4.4 C8(d) replaced by the r6 text; §6 WP-I Condition 2 marker path now `/var/lib/jarvis-interlock-v2/clean-exit`; §6 WP-I r6 §1 pin, marker-setting and legacy texts plus a scope note; r2 Condition 2 inventory text replaced by the r6 inventory text (§6 WP-I; §7.2, §8.6a and §8.9 point to it); §7.2 r6 §3 Linux-root gate and an A17/A18 note; §8.6 Stage 9 comment and write path removed, with the r6 base `ReadWritePaths` line, Decision 44 text, drop-in lines, effective-write-path text and A18 text; §8.6a r6 Stage 9/9i text and `ILROOT`/`RECDIR`/`MARKDIR`; §8.8 r1 Stage 12 text replaced by the r6 text plus the `IN_STAGE12=no` text; §8.9 Stage 13 test 1 text; §9.1 r3.4 paragraph with the §§7.2/9.1 gate statement, the §2 boundary statements and the §5 review, pin and PR #94 credit statements.
- Style: ruling-quoted texts keep their "> "; unquoted ruling paragraphs and list items get one "> "; ini and bash lines are fenced without a marker.
- Programmatic check (`verify_r6.py`): all checks PASS.
  - The ruling's 6-line layout table appears contiguously exactly once.
  - Each of the 40 other inserted ruling lines appears exactly once, byte-identical (directly or with one added "> "), and nowhere else as a substring.
  - The replaced texts are gone: the old C8(d), the r2 inventory (both copies), the r1 Stage 12 text, the Stage 9 comment and the `:940` line, the old §8.9 sentence, the old 9i directory text and the old marker path.
  - LF, no BOM.
- No other file changed (apart from this RESULT append; RESULT backup `.bak-r6contract`). No product code, runbook, kit or VM touched. Service enforcement remains UNVERIFIED.

## r18 (Council r6 layout) - 2026-12-15

Source: `COUNCIL-b6r1-interlock-v2-r6-RULING.md` (sha256 cea52e44...), contract r3.4, runbook a17defe (Stage 9i/12 blocks, `SHA_UNIT`). Kit only: no repo worktree file, no `REVIEWED-INTERLOCK-SUMS.txt`, no VM. Backups `*.bak-r18`. All files LF, no BOM.

### Changes
- **Paths (il-lib.sh):** `IL_ROOT=/var/lib/jarvis-interlock-v2`, `IL_RECDIR=$IL_ROOT/records`, `IL_MARKDIR=$IL_ROOT/clean-exit`, `IL_LEGACY_RECDIR=/var/lib/jarvis-interlock`, `IL_LEGACY_MARKDIR=/var/lib/jarvis-clean-exit`, `IL_MARK_ENV`, `IL_PLAT_RWP` (exactly five). g07i `ti` RECDIR, il_alertctx.py mounts, t-live.sh likewise. lib.sh A17_RWP drops `-/var/lib/jarvis-interlock` (contract 7.2 "A17 and A18"). g19 Night Shift settings unchanged (ruling: own reviewed settings).
- **Inventory (ruling s.4):** ilj.py `_meta` adds the actual mount ID (`/proc/self/fdinfo` of an O_PATH|O_NOFOLLOW fd, dev+inode re-checked); `inv-scan @PATH` = shallow shared parent (identity, custody, mount ID, children); il_inventory scans parent + both children + both legacy dirs. `inv-compare` keys include `mnt_id`, adds `children:<parent>` and, with the layout args, `layout-*`/`legacy-*` rows for both captures; lock may appear only root:root 0600 1-link no-ACL on the record dir's dev AND mount ID. New `inv-layout` (il_layout) used at Stage 9i/reinstall (with `empty`) and at the r6 gate entry/exit.
- **Stage 9i (il_install):** fills `SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256` exactly once from the record's repository-root line (`il_reviewed_root`, exact path, no 01-CORE-ENGINE/ form) and checks the installed unit against it; layout rows; il_effective adds `write-paths` (exactly the five), `marker-env` (single exact `JARVIS_CLEAN_EXIT_DIR` token, no alias) and `no-mount-override`.
- **Review record (B6R1-Common.ps1 Get-InterlockReview):** requires and compares `<64hex>  deploy/systemd/jarvis-platform.service` (git `<commit>:deploy/systemd/jarvis-platform.service`, prefix refused) and ships it. Enrollment executable pin stays `-ReviewedEnrollSha256` (no change).
- **C8(d) (il_c8_absent):** both last-invocation paths and the legacy marker dir in the absence list; directory rule from a no-follow inventory (`IL_C8DIRS_PY`): legacy W8 absent or empty root:root 0700; new children empty; parent root:root 0755 with only its children on its mount.
- **D-IL-S12 (Diag + g27i):** after the r17b helper control (`D-IL-S12-detect`, unchanged), `unplant` then four controls with drop-in and helpers absent: `res-record` (`.../records/last-invocation`), `res-marker` (`.../clean-exit/marker`), `res-legacy` (`/var/lib/jarvis-interlock/last-invocation`), `res-legacymark` (`/var/lib/jarvis-clean-exit`); each `D-IL-S12-detect-*` expects verify exit 4 and a `STOP: B0 finding at the final inventory: ` line naming the object as a whole path token (or dir + entry; `Test-StopNames`); each followed by `unplant-N` + C8(d) clear; then `D-IL-S12-verify2` exit 0 VERIFIED; then `D-IL-S12-clean` reinstall.
- **r6 gate:** `D-IL-R6-prep` (g27i: production config, fixture + anchor, il_fix_release RELEASED, layout) -> `D-IL-R6-ADMISSION` (g07i `r6`) -> `D-IL-R6-after`, placed after D-IL-ARMED (item 4 isolation) and before D-IL-V9. The case is not committed yet, so it is found by pattern: every module-level `test_*` of `tests/test_cp0708_interlock_v2_integration.py` other than the five r2 C1 functions (now run by explicit node ID in `ti`); env gates = names compared `os.environ.get("JARVIS_INTERLOCK_*") != "1"` in their decorators, plus JARVIS_INTERLOCK_INTEGRATION. Offered: `JARVIS_INTERLOCK_ADMIT_FIXTURE`, `JARVIS_INTERLOCK_ADMIT_ANCHOR`, `JARVIS_INTERLOCK_EXPECT_FLAGS`. Zero new functions, any skip/fail, rc != 0 = FAIL. H0/R0 checked after the run. **Reconcile when the case lands:** test functions inside a class are not found (FAIL closed); any other env it needs must be added.
- **Incident class pins (r8 note):** `--incident-class` judge row + durable census class: A27i-3a / D-IL-ARMED-a `RECORD_MISSING`, A27i-3b and A27i-6e-next `UNRESOLVED_INVOCATION`. On Clone A, A27i-3 (a) first archives the A27i-2/3h/3c incidents (`il_fix_archive`, no record written), otherwise the code (residue checked before the record) would refuse with RECORD_RESIDUE. **The `-again` rows are not pinned:** the next start meets the first incident's own file, so the code's class is RECORD_RESIDUE (r17a captures), not the reviewer's suggested UNRESOLVED_INVOCATION, and no contract row names a class for them.
- **A18 / V9-1i:** no longer create or require `/var/lib/jarvis-interlock` (recorded only); A18 checks the base unit's ReadWritePaths are the four base paths.
- Admission fixture unchanged (sha256 61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915, r2 Kit B-1 limits intact).

### Files (sha256 new / .bak-r18 prefix)
- guest/il-lib.sh f1e47265dcbfc4b2f566c15f179fa784b264e70f6f381b3048e8f2ce0eedb302 / 10c7a671
- guest/ilj.py a8272b3059205c069dd8fc0e36c209ff730cf0737421cfcc950c281bd3f95e84 / e03ab240
- guest/g27i-interlock.sh 3286480f288e4b35a3824d4b1341d40f7adcb397497284aa2cab8190a34c94bf / 40451a3e
- guest/g07i-interlock-linux.sh 53047e05113af6fa1ae5c2dece0045e85570831b50d872a1d753182189a08cd1 / 15274041
- guest/g18-units-halt.sh 6b748e94180d8b6a1ec54ee566d40cde86adc2c08c4770b52c35fd64eff74c09 / f5127ff8
- guest/v9-01i-interlock.sh 9b69b9606d6d71100923b2d480ca06c5351c7ca866346646299bf54068856793 / 964e4f60
- guest/lib.sh a94dcc5fa2e2920f6797e4b16f1c61302cacdf6d45918891ca0771750f50aba8 / 04670fe9
- guest/il_alertctx.py 5d807a30c631afb1e57ac35eebd0ebeebcecf62298d8cb17336ae23ab67a6bdf / 8040c0aa
- Invoke-B6R1-Diag.ps1 ea476e24a4517e9b9d716637d63ae6f1d0ce89da9e1dacaab0314e2a607babf4 / 73d0c090
- lib/B6R1-Common.ps1 9811b09239e277b8be21b86a806e85e24a9d86839e74466ac62d3764908356c8 / 11e2bd07
- README.md d253de9e7a317f361950ed35c8409860421ccb4706d2325aa3a577def99e2756 / 63928888
- scripts/interlockkit-1212/t_ilj_cases.py cd8aa61e1745fac77c285f2ab8c670aee833725c20f185b792294ee47758ed85 / 53fc9ec4
- scripts/interlockkit-1212/t_r16b_kit.py 6d6d269a886d02236c58ce24458dab500be1780986849c04cbc0c9bbad77982e / 0f540ed8
- scripts/interlockkit-1212/t-g07i-judge.sh 734411dbe9ba114c7ef05190bfaf1d424c140436b0d7bbd20960073417ad878b / 92d4d124
- scripts/interlockkit-1212/t-live.sh 3cee449ad9f9d97ddc501cdca899600bc8a05030f4d72295e705a3879178d534 / b9cd883e
- Every changed packaged file needs re-review and a new kit.sha256 / review pin.

### Verification
- `bash -n` (Git bash) on all 34 guest .sh + t-g07i-judge.sh + t-live.sh: 0 errors. py_compile ilj.py, ilfix.py, il_alertctx.py, il_lnodes.py, fixture, both case files: OK. PowerShell ParseFile Diag/Common/CloneA/CloneB: 0 errors.
- t_ilj_cases.py 153/153 (126 + 22 layout/mount/legacy + 5 incident-class on the real D-IL-ARMED-a capture). t_r16b_kit.py 155/155 (116 + 39: paths, five write paths, marker env, il_reviewed_root, IL_C8DIRS_PY). t_il_lnodes_cases.py 22/0. t-g07i-judge.sh fails=0 (adds 6 r6 judge cases + discovery on a synthetic file and on the r2-only file; discovery on the real aa265c2 file returns no r6 function, so the gate FAILs there by design). Test-StopNames checked in process (6 shapes).
- Dry runs at aa265c2 (`-Repo D:\jarvis-work\b6r1\final`, sums = current REVIEWED-INTERLOCK-SUMS.txt; logs `D:\jarvis-work\b6r1\r18-dry-{A,B,D,DIL-sums}.txt`): Clone A 32 files kit 72211489..., FAIL 1; Clone B 20 files kit d6775712..., FAIL 1; Diag -Pass2 27 files kit 895e9a53..., FAIL 0; Diag -InterlockRehearsal 38 files kit a637747e..., FAIL 1. The single FAIL in A, B and DIL is `IL-review: deploy/systemd/jarvis-platform.service not in the review record` - expected until the review reissues the sums with the unit pin; the four interlock blobs still match at aa265c2. The Diag dry runs make their usual read-only `VBoxManage list runningvms` precondition query; nothing else touched VirtualBox.
## r7 contract (r3.5) (2026-12-15)

Source: Council `COUNCIL-b6r1-interlock-v2-r7-RULING.md` (AMEND items 1 and 3; confirm items 2, 4 and 5; second-person check pending (Javed)); ruling sha256 597b21d56fe07d6972dfb97da80f5b60b18e3e26ecae9d72f6321a796b2379b9.

- Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r3.4 -> r3.5.
  - old sha256 (r3.4): 335c3ebe7b35747655b9dedc5412668624b4524deef2f791df3b5d602d30bd2b
  - new sha256 (r3.5): 003848c4a5e6e98d4bbf072c9b2f2a6c80b6be5d819e084306accf7c632f457c
  - Backup: `CONTRACT-B6-R1.md.bak-ilv2-r7`.
- Applied:
  - §7.2: the r6 §3 item 4 criterion was replaced by a pointer. The item 1 gate text was inserted, with a note that the `0539fc0` in-test pin probe is supporting evidence only. The item 3 kit requirement was inserted, followed by the two exact review-record path lines (fenced `text`) and the kit r18 sentence.
  - §8.6a: the item 2 operator alias guidance was inserted after the incident status text.
  - §9.1: a new r3.5 paragraph quotes items 4 and 5 (confirmations) verbatim.
  - Header and footer now read 3.5; added an r3.5 authority line and an r3.5 change log.
- Programmatic check (`verify_r7.py`): all checks PASS.
  - Each ruled line appears exactly once, byte-identical after removing the ruling's three-space list indentation (directly or with one added "> "), and nowhere else as a substring.
  - The path lines are fenced together once.
  - The r6 item 4 text is gone.
  - LF, no BOM.
- No other file changed (apart from this append; RESULT backup `.bak-r7contract`). Service enforcement remains UNVERIFIED.

## r19 (r6 test reconcile, derivatives) - 2026-12-15

Sources: product eba4271 (code) and 0539fc0 (tests), `RESULT-r6-code.md`, Council `COUNCIL-b6r1-interlock-v2-r7-RULING.md` (items 1, 3, 5 folded in). Kit only; the worktree and REVIEWED-INTERLOCK-SUMS.txt were not touched; no VM. Backups `*.bak-r19`. LF, no BOM.

### (1) r6 gate reconciled with 0539fc0 (g07i `r6`)
- Exact node IDs (`R6_NODES`): `test_r6_platform_namespace_admission_and_clean_exit`, `test_r6_negative_child_bind_is_refused_before_the_record_transition[records]` and `[clean-exit]`. The collected set must equal them; exactly 3 PASSED; 2 functions; rc 0; any skip or failure = FAIL. The r18 pattern discovery is removed.
- Env: `JARVIS_INTERLOCK_INTEGRATION=1 JARVIS_INTERLOCK_R6=1 JARVIS_INTERLOCK_R6_UNIT=b6r1-r6-platform.service JARVIS_INTERLOCK_R6_ADMIT/_POSTSTOP=/opt/b6r1proof/jarvis-death-check-r6-{admit,poststop}`. The two `_SHA256` values come ONLY from the shipped review record. `il_r6_derivatives` fails the gate on a missing or duplicate record line, a byte mismatch, wrong custody, or a unit-identity mismatch.
- **New finding (fixed in kit):** the case reads `REPO/deploy/systemd/jarvis-platform.service` (BASE_UNIT). The engine tree `/srv/jarvis/app` has no repository root, so the gate now runs pytest from a root-owned private copy `/var/tmp/b6r1-il-r6` (app.tar + rootfiles.tar, as `l`/A28 do).
### (2) `ti` excludes the r6 nodes
Confirmed. `ti` runs the five r2 functions by explicit node ID, so the r6 nodes are never collected there (same effect as `-k 'not test_r6_'`). All five names exist at 0539fc0 (t-g07i-judge with TI_SRC: 7 test functions = 5 + 2).
### (3) Transient derivatives (Council r7 item 3)
- Generator `vmproof\r6-derivatives\build-r6-derivatives.py CANDIDATE_BLOB R2_FIXTURE OUTDIR [UNIT]` is deterministic: a rebuild gave identical bytes. Its inputs are the candidate blob `git show 0539fc0:01-CORE-ENGINE/deploy/cp0708/jarvis-death-check` (f36d94bc...) and the r2 fixture (61923c88..., unchanged).
- Both derivatives are the r2 fixture loader (`SELF` = their kit path). They keep:
  - custody, anchor and clone checks;
  - the installed candidate's bytes verified against the anchor's reviewed CANDIDATE_SHA256;
  - the effective-command check, retargeted to the transient unit (the fixture's `UNIT` literal);
  - the maintenance-helper load as in r2.
- After the hash check, the only in-memory change to the candidate is the one manager-identity call site of its mode: `manager_identity(UNIT, environ)` becomes `manager_identity("b6r1-r6-platform.service", environ)`, in `admit()` or `post_stop()` respectively. `UNIT` and the record/marker/journal unit field stay `jarvis-platform.service`.
- Admission keeps both r2 flag observations. Post-stop has no flag substitution and accepts only `--post-stop`.
- The generator refuses any replacement that does not match exactly once. It checks that each candidate diff is exactly one changed line, and that each derivative names the unit.
- Outputs are in `vmproof\r6-derivatives\out\`:
  - `candidate-admit.diff` and `candidate-poststop.diff` (one line each);
  - `admit-vs-r2-fixture.diff` and `poststop-vs-r2-fixture.diff`;
  - the `*.effective` candidates;
  - `SHA256SUMS`.

  An in-memory replay of the derivative's replacement equals the `.effective` file for both derivatives.
- Packaged as `guest\jarvis-death-check-r6-admit` and `guest\jarvis-death-check-r6-poststop` (Diag rehearsal kitNames, so both are in kit.sha256). Review-record lines are exactly `<64hex>  kit/jarvis-death-check-r6-admit` and `<64hex>  kit/jarvis-death-check-r6-poststop`. The separate `kit/jarvis-death-check-admit-fixture` entry is kept.
- Get-InterlockReview has a new `-WithR6Derivatives` switch (Diag `-InterlockRehearsal` only). It requires both lines, compares them to the kit files, refuses duplicates, and ships them. The guest re-verifies the execution bytes at D-IL-R6-prep (which chmods them 0755), at g07i `r6` and at gd-r6neg. A27i-9 makes them 0644 again.
- **For the independent reviewer to pin:** admit 14c05fa3a248bd3feca74251b98314c707185415aa05ecc24b4fa9edf9ec5c8e, poststop f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c.
### Council r7 item 1: negative mount control as an actual admission
- New `guest\gd-r6neg.sh STEP records|clean-exit CLONE` and judge `guest\il_r6neg.py`. New Diag rows `D-IL-R6-NEG-records` and `D-IL-R6-NEG-clean-exit` come after D-IL-R6-after and before D-IL-V9.
- Unit: transient `b6r1-r6-platform.service`, configured with:
  - the product's own `platform_properties()` (reviewed base + drop-in settings, imported from the integration file in the private tree);
  - exactly one `BindPaths=/var/lib/jarvis-interlock-v2/<child>`;
  - `ExecStartPre=+` mount probe (the product's `MOUNT_PROBE`), then `ExecStartPre=+` the reviewed admission derivative;
  - the inert probe as ExecStart;
  - no OnFailure and no ExecStopPost, so no handler and no TRIP.
- The judge requires all of the following:
  - one invocation;
  - the bound child: same st_dev and a different mount ID; the other child: the parent's mount ID;
  - one invocation-correlated `REFUSAL class=ADMISSION_ERROR` naming the child and "mount";
  - an admit TERMINAL with ADMISSION_ERROR rc 1;
  - fixture observations exactly ["initial"];
  - a failing ExecStartPre exited/1 and a failed start job;
  - no ADMITTED, no main (no Started, no probe main line, `ExecMainPID=0`), no writer TRIP.
- Shell-side checks:
  - last-invocation bytes and identity unchanged and still RELEASED (no PENDING);
  - marker inventory unchanged and empty;
  - only a refusal-side `incident-<inv>` may appear; incident, PERSIST and flag-leg lines are preserved as RECORDED evidence;
  - both flags verified before and after;
  - no host mount on the tree before or after.
- **Clean-state mechanism (decision, for review):** both cases run on the authorized diag clone after D-IL-ARMED and after the positive r6 case. Each case starts from the kit's reviewed reset `il_fix_release`, which archives all record and marker entries (including the previous case's incident) into a fresh root:root 0700 archive directory, writes RELEASED and requires census rc 0. Then the case verifies:
  - the layout;
  - an empty marker directory and a RELEASED record;
  - no lingering transient unit;
  - the fixture anchor without flags;
  - no host mount on the tree.

  If the reviewer requires a fresh clone per case, run each case as the first interlock step of its own authorized diag clone (no script change).
- **Open item (deviation, for the reviewer):** the mount IDs are captured by a `+` mount probe in the same unit's start phase immediately before the derivative, not inside the derivative process. Capturing them inside the derivative would change its bytes beyond the identity literal.
### (5) SHA_UNIT / unit pin
Unchanged from r18: fill exactly once from the repository-root record line, check the installed fragment, check against the commit blob on the host. Get-InterlockReview requires the unit line plus (rehearsal) both derivative lines.
### Files (sha256 new / .bak-r19 prefix)
- guest/g07i-interlock-linux.sh 367aa6592d077661311d5f7d50ca3f70a81001408069ca7c0caa314488bb1e55 / 53047e05
- guest/g27i-interlock.sh 022128bd0b7632fcd404238348283c51f43098e8cb26719f31a1f4acfd7df174 / 3286480f
- guest/il-lib.sh 9558dc0b98bb9a9a8d782e6a6716ad83cb34a2fbe02938bd8969bba6d4a974db / f1e47265
- Invoke-B6R1-Diag.ps1 794c52100317b76ff8ed371339225a85306249d4a1f1815f888e299b5a7e57ab / ea476e24
- lib/B6R1-Common.ps1 19bf4f1ae045ed56caa2eb3809c81222105aa13af9419eca007ea63b992ebbc4 / 9811b092
- scripts/interlockkit-1212/t-g07i-judge.sh 82af5cba890de0ddcfecf1001caf7bd4b456e7765d03cfcbfc624c4b6fa23313 / 734411db
- NEW guest/gd-r6neg.sh 377eff61b1bd566f5493545447f3997251877bee8da1c517799001dba409f4e6
- NEW guest/il_r6neg.py f8c6dd22eb2d7f3cbc794b630279358d554f2c121f071daff61d9b26b5c7b870
- NEW guest/jarvis-death-check-r6-admit 14c05fa3a248bd3feca74251b98314c707185415aa05ecc24b4fa9edf9ec5c8e
- NEW guest/jarvis-death-check-r6-poststop f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c
- NEW r6-derivatives/build-r6-derivatives.py a95d1b5c2c3b3d2ef15361075eee8ff69f47b18fb93e2464a4b49fc4763625f8
- NEW scripts/interlockkit-1212/t_il_r6neg_cases.py 320ae8642ab14289cf3f201759e10a252459aa10bbd5fcba4041fb9be7884e73
- SCRATCH r19/sums-scratch.txt e9d032deebfcaa77b688756778ee3bb1cd014446c4323c71bdf1a9cdcf2fdf2a: candidate hashes from RESULT-r6-code.md plus the kit fixture and derivatives. Plumbing only; NOT a review record.
- Admission fixture unchanged: 61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915.
### Verification
- `bash -n` on 35 guest scripts plus the harness: 0 errors. Python compile (including both derivatives): OK. PowerShell parse: 0 errors.
- Suites:

  | Suite | Result |
  |---|---|
  | t_ilj_cases.py | 153/153 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t_il_r6neg_cases.py (new) | 39/39 |
  | t-g07i-judge.sh | fails=0 |

  t-g07i-judge.sh covers the r6 judge cases, the exact R6_NODES/R6_UNIT constants, and TI_SRC=0539fc0 integration-file function presence.
- Dry runs at 0539fc0 with the scratch sums and `-ReviewedEnrollSha256 e4023016...` (logs `D:\jarvis-work\b6r1\r19\dry-{A,B,D,DIL}.txt`):

  | Run | Files | kit.sha256 | FAIL | IL-review |
  |---|---|---|---|---|
  | Clone A | 32 | 91b5a892... | 0 | PASS |
  | Clone B | 20 | 04fae2e0... | 0 | PASS |
  | Diag -Pass2 | 27 | 895e9a53... | 0 | - |
  | Diag -InterlockRehearsal | 42 | 1fe616f9... | 0 | PASS |

- Negative record controls (rehearsal): a missing poststop line gives IL-review FAIL; a duplicate admit line gives STOP "duplicate entry"; a wrong admit hash gives IL-review FAIL.
- **Rows that still need the reviewed record:**
  - IL-review in all three drivers needs REVIEWED-INTERLOCK-SUMS.txt reissued with the four deployment pins, the `deploy/systemd/jarvis-platform.service` line, the fixture line and both `kit/jarvis-death-check-r6-*` lines. Against the current file every driver gets IL-review FAIL for the missing unit line, and the rehearsal also for both derivative lines.
  - `-ReviewedEnrollSha256` needs the reviewed enrollment pin. The candidate value is e4023016....
  - Re-review the changed kit files and the new artifacts above, then re-pin kit.sha256.
- Not run (needs the VM): the live r6 gate, the r7 item 1 cases, and the derivatives on systemd 255.
## r8 contract (r3.6) (2026-12-15)

Source: Council `COUNCIL-b6r1-interlock-v2-r8-RULING.md` (option (b); second-person check pending (Javed)); ruling sha256 719269c4eaf181480c385765cef5a1da549724f724b6f6b127197fd8baca7d8c.

- Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r3.5 -> r3.6.
  - old sha256 (r3.5): 003848c4a5e6e98d4bbf072c9b2f2a6c80b6be5d819e084306accf7c632f457c
  - new sha256 (r3.6): 638d09981f535bad07601421dddfc92f64e9b23db2fa93b7177d012bbebe34ec
  - Backup: `CONTRACT-B6-R1.md.bak-ilv2-r8`.
- Applied:
  - §7.2: the r7 item 1 mount-ID sentence was replaced in place by the exact r8 sentence, and the gate heading notes the change. The three r8 "Allowed change and kit checks" bullets were inserted after the r7 kit requirement, each with one "> " added.
  - §9.1: a new r3.6 paragraph.
  - Header and footer now read 3.6; added an r3.6 authority line and an r3.6 change log.
- Programmatic check (in `apply_r8.py`): all checks PASS.
  - The r8 sentence appears exactly once, byte-identical, and the old sentence is gone.
  - Each bullet appears exactly once, byte-identical.
  - LF, no BOM.
- No other file changed (apart from this append; RESULT backup `.bak-r8contract`). Service enforcement remains UNVERIFIED.

## r20 (Council r8 mount evidence) - 2026-12-15

Source: `COUNCIL-b6r1-interlock-v2-r8-RULING.md` (adopt option (b)). Kit only; worktree and REVIEWED-INTERLOCK-SUMS.txt untouched; no VM. Backups `*.bak-r20` (and `r6-derivatives\out.bak-r20`). LF, no BOM.

### Admission derivative (the one allowed change)
- `build-r6-derivatives.py` now adds `mount_observation()` to the ADMISSION loader only. Its placement:
  - after the existing custody, anchor, candidate-hash and effective-command checks and the fixture banner;
  - immediately before `raise SystemExit(module.main([], os.environ))` in the same process.
- What the observation does:
  - opens `/var/lib/jarvis-interlock-v2` with O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC, then `records` and `clean-exit` relative to that parent fd;
  - takes `st_dev`/`st_ino` from `fstat` and `mnt_id:` from `/proc/self/fdinfo/<fd>`;
  - closes every fd;
  - emits ONE stderr line `B6R1-ADMIT-MOUNTS {"observation":"r8-admission-mounts","version":1,"parent":{...},"records":{...},"clean-exit":{...}}`.
- Any collection error becomes `{"error":...}`. The emission is wrapped in `try/except Exception: pass`, so the candidate's run and result are untouched. The error path was checked on the host: it returns the error JSON and does not raise.
- The candidate's in-memory delta is unchanged: `candidate-admit.diff` and `candidate-poststop.diff` keep the same bytes (one identity line). The post-stop derivative is unchanged. The candidate blob is identical at 59e9863 (f36d94bc...). The rebuild is deterministic.
- **New admit derivative sha256 3898986c5e788af3c354de6eb1653aebec3f6348634862ac52a4328f3c4ff1b5** (was 14c05fa3...). Poststop f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c (unchanged). `admit-vs-r2-fixture.diff` dbf4dc59...
### Gate (gd-r6neg.sh + il_r6neg.py)
- Mount evidence is now the admission process's own observation:
  - exactly one well-formed `B6R1-ADMIT-MOUNTS` line in the cursor-bounded capture (`mount-observation`);
  - its `_PID`, `_BOOT_ID`, `_SYSTEMD_UNIT` and `_SYSTEMD_INVOCATION_ID` are identical to the candidate's refusal and admit-terminal lines (`mount-observation-same-process`);
  - pairs (`mounts`): the bound child has the parent's st_dev and a different mount ID; the other child has the parent's st_dev and mount ID.
- The separate `+` probe is supporting evidence only (INFO). A probe line alone FAILs the gate.
- The refusal detail must be exactly `BindingError: <child> directory is not on the interlock directory mount`. The admit terminal must be `class=ADMISSION_ERROR rc=1`. The fixture observation must be initial only.
- Manager evidence: `ExecStartPreEx` must hold exactly one entry for `/opt/b6r1proof/jarvis-death-check-r6-admit`, flags privileged, code=exited, status=1, with `pid` equal to the observation's `_PID` (`admission-command-exit`). `ExecMainPID=0`, `ExecMainStartTimestampMonotonic=0` and Result=exit-code (`no-main-start`). The failing ExecStartPre journal exit and the failed job are also required.
- Still required: no ADMITTED; last-invocation RELEASED with identical bytes and identity; marker inventory empty and unchanged; both flags held before and after; no writer TRIP.
- Before the reset, the refusal-side journal (capture), the incident JSON (`$OUT/<step>.incident-<inv>.json`, or a RECORDED note when the records bind blocked persistence) and the PERSIST UNCONFIRMED entries are preserved.
### Files (sha256 new / .bak-r20 prefix)
- r6-derivatives/build-r6-derivatives.py daf7850ab7e1c2d8268bd5b9e49f2a1bac6b298cab2c8c39db977befa70346f7 / a95d1b5c
- guest/jarvis-death-check-r6-admit 3898986c5e788af3c354de6eb1653aebec3f6348634862ac52a4328f3c4ff1b5 / 14c05fa3
- guest/jarvis-death-check-r6-poststop f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c (unchanged)
- guest/il_r6neg.py 1bae0ab795358a0705024476d01d336cc03aa6dac67dec46daed8932ce76410a / f8c6dd22
- guest/gd-r6neg.sh e4d3cfa2a35f009159bd03ed26ace84d280c8d91947db7756b1a9dcbc737e829 / 377eff61
- scripts/interlockkit-1212/t_il_r6neg_cases.py e19d22d556d23065282b06a6669b44650df6d37bf0d90314ba802adabf23f7f3 / 320ae864
- SCRATCH r20/sums-scratch.txt 24210c5e5b5b641cffce3cc18fc1dcd4a7867f29ed24c77c613ef444940dc947 (r19 scratch with the new admit hash; NOT a review record)
### Verification
- `bash -n` on all guest scripts: 0 errors. Compile (ilj, il_r6neg, both derivatives, builder): OK.
- Suites:

  | Suite | Result |
  |---|---|
  | t_ilj_cases.py | 153/153 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t-g07i-judge.sh | fails=0 |
  | t_il_r6neg_cases.py | 78/78 |

  t_il_r6neg_cases.py has pass shapes for both children (with and without the supporting probe). Its FAIL mutations cover:
  - the observation: missing, two lines, error, not JSON, missing child, wrong version, other PID, other invocation, other boot;
  - the mount pairs: same mount ID, child on another device, other child's mount moved, other child on another device;
  - refusal and terminal: refusal missing, wrong class, detail naming the other child, other wording or a suffix, terminal missing or rc 0;
  - admission: ADMITTED present, a final fixture observation, no fixture observation;
  - manager evidence: exit 0, pid mismatch, not privileged, the wrong command path, the entry twice, a main PID, a main start timestamp, show output missing;
  - other: main ran, pre-start not failed, writer TRIP, two invocations, no end marker, judged as the wrong child, the probe line alone.
- Rehearsal dry run at 59e9863 with the scratch sums (`D:\jarvis-work\b6r1\r20\dry-DIL.txt`): 42 files, kit.sha256 ea11dc1c..., IL-review PASS, FAIL count 0.
- Still needs: the reviewer's REVIEWED-INTERLOCK-SUMS.txt with the new admit pin (3898986c...), poststop, unit and fixture lines plus the four deployment pins; re-review of the files above; and the live run on the diag VM.

## r21 (review r9 required fix: effective configuration read-back) - 2026-12-15

Source: REVIEW-interlock-kit.md r9 final (PASS-WITH-FIXES), its one required fix. Backups `*.bak-r21`. No pinned file changed: the derivatives, fixture and the four deployment artifacts are untouched, and REVIEWED-INTERLOCK-SUMS.txt was not written. No VM was used.

- **guest/gd-r6neg.sh** b1627465f8d547e819ca812cb90b7bd04e3e90d0a1209ef71762f071b1d56820 (was e4d3cfa2).
  - After the start and before reset-failed, it reads back the transient unit's EFFECTIVE configuration with `systemctl show`. It reads the same properties from the installed `jarvis-platform.service` (unit of record + drop-in).
  - The property set is the product's `NAMESPACE_PROPS` plus every key `platform_properties()` sets (`EnvironmentFile` maps to `EnvironmentFiles`, `CPUQuota` to `CPUQuotaPerSecUSec`), plus `BindPaths` and `BindReadOnlyPaths`.
  - It requires the two to be equal (ReadWritePaths-style lists compared order-free; a missing or doubled property FAILs).
  - BindPaths: the platform must have none and the transient exactly one self-bind `/var/lib/jarvis-interlock-v2/<child>` (src == dst).
  - New rows `<step>-effective-equal` and `<step>-effective-single-bind`. These and the existing `<step>-props-single-bind` are now in the final pass list.
- **guest/il_r6neg.py** 56d4a67f892a3b4cf2d9245a93b098323fdaae424ef6bb615de1c41edb018249 (was 1bae0ab7): new `effective()` and the CLI `il_r6neg.py effective TRANSIENT.show PLATFORM.show KEYS --child=C`.
- **t_il_r6neg_cases.py** c03a825a4c3d19d9093874352691027e972c40e442ebf7606d2ce1809aa228ce: 112/112 (78 + 34 effective cases).
  - Pass shapes: the rbind form, the plain form, ReadWritePaths reordered.
  - FAIL mutations: no bind, two binds, the other child bound, a bind from elsewhere, a bind in the platform, an added read-only bind, ProtectSystem changed, User empty, PrivateTmp=no, an extra write path, Environment changed, a key missing on either side, an empty show.
- `bash -n` on all guest scripts: 0 errors. il_r6neg.py compiles.
- Rehearsal dry run at 59e9863dbd472cf839e327fdf6773d487a549473 with `-ReviewedInterlockSums D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt` (reissued 8-line record, sha256 8666c182...): HALT lint PASS on 42 files, kit.sha256 157bba1c18b3891ead799ab12e6be8d437f3820293945dc28ddb066152c17ad2, IL-review PASS, **FAIL count 0** (log `D:\jarvis-work\b6r1\r21\dry-DIL.txt`).
- kit.sha256 changed because gd-r6neg.sh and il_r6neg.py are packaged kit files. Record the new kit identity with the run.

## r22 (review r10 multi-line show fix; live-harness r6-1 fix) - 2026-12-15

Backups `*.bak-r22`. No pinned artifact changed and REVIEWED-INTERLOCK-SUMS.txt was not written. No VM was used.

### (a) Review r10: systemctl show prints one line per entry
- **guest/il_r6neg.py** 3d281ba4041c692cf2dff7a35accbc58ebe1c22b8c44a829781e7ed598d680ef (was 56d4a67f).
- `effective()` compares the FULL list of lines per key on both sides.
  - The key must be present with at least one line on each side; absent = FAIL.
  - Order-free path-list keys (ReadWritePaths, ReadOnlyPaths, InaccessiblePaths, BindReadOnlyPaths, TemporaryFileSystem, SupplementaryGroups) compare the sorted tokens of all lines.
  - `EnvironmentFiles` compares the sorted list of lines: each line is one entry with its `(ignore_errors=...)`.
  - Every other key (Environment, User, ...) compares the exact ordered list of lines, so a doubled single-valued key FAILs.
  - `BindPaths` takes the tokens of all its lines: exactly one self-bind on the transient side, `[""]` on the platform side.
- The main judge's manager read-back now keeps every `ExecStartPreEx` line (one per command, as systemd prints them). Single-valued keys (ExecMainPID, ...) must appear exactly once.
- **t_il_r6neg_cases.py** 594f642202502a3402393da140e41e5b428db79f2f75eb6c0c50610384f4cc6b: 154/154.
  - Pass shapes: the REAL two-line `EnvironmentFiles` shape from `A27i-0.platform.show` (diag run 261215b) and the same lines reordered.
  - EnvironmentFiles FAIL shapes: doubled, missing entry, extra entry, ignore-flag changed, absent on either side.
  - Write paths: one line per entry passes; split with an extra path FAILs.
  - Other FAIL shapes: Environment order changed, User doubled, BindPaths two entries on separate lines, BindPaths absent on the platform.
  - ExecStartPreEx one-line-per-command: pass in either order; FAIL on exit 0, the admit entry twice, the admit entry missing, or ExecMainPID doubled.

### (b) Live harness iltest-r6-1: every T*-inv row "no result"
- Cause: the throwaway clone (jarvis-cleanbase, not enrolled) has no `jarvis` account. `id -u jarvis` returned an empty string, `int('')` in `inv_layout` raised, and `ilj.py main` crashed: the traceback in `result-live.txt` ran ilj.py :985 → main :919 (`inv_compare`).
- **guest/ilj.py** 13b5aeb18a50bf398f02468143730ac70e79522c633da27344bd069da6f02bd9 (was a8272b30):
  - `inv-compare` catches any read/parse/judge exception and prints ONE row `CHECK|inventory-judge|FAIL|... raised <Type>: <cause>` (rc 1), never a traceback.
  - `inv-layout` does the same with a `layout-judge` row.
  - `inv_layout` turns a non-integer reader uid/gid into a `layout-reader-identity` FAIL row (and `layout-marker` FAILs) instead of raising. A valid reader adds `layout-reader-identity` PASS.
- **guest/il-lib.sh** 47a112628917177e4182343e97305f054932060efbe526ae43119b63c7c82f7e (was 9558dc0b): `il_lay_args` passes `UNKNOWN` (no stderr noise) when there is no jarvis account.
- **scripts/interlockkit-1212/t-live.sh** 6431c9e7db48696d5ca0a614c6370f9af272ab5a7831fb5986c85582aa593b05 (was 3cee449a):
  - creates the `jarvis` account exactly as the kit's real setup does (g01-stage2.sh / runbook Stage 2: `useradd --system --user-group --create-home --home-dir /home/jarvis --shell /usr/sbin/nologin jarvis`), refusing a jarvis group without the account;
  - builds the r6 layout with the ruled custody (parent root:root 0755, records root:root 0700, clean-exit jarvis:jarvis 0700) and verifies it;
  - stops on any legacy `/var/lib/jarvis-interlock` or `/var/lib/jarvis-clean-exit` (SETUP|FAIL).
- Expected-FAIL sweep (`XF`): unchanged, already correct.
  - The T9 expected rows are `T9-mode-inv-lock:.lock`, `T9-replaced-inv-lock:.lock` and `T9-entry-inv-entries:/var/lib/jarvis-interlock-v2/records` (r18 name; the incident is planted in the new records directory).
  - The new `layout-reader-identity:a/b` rows PASS once the account exists, so no new expected-FAIL name.
- **scripts/interlockkit-1212/t_ilj_cases.py** 82cc3dcef3b94daf8d292681bb23493e5cbbd0618f6350b2ea610806f018a7cb: 163/163 (+10).
  - Missing account ('UNKNOWN' and ''): the layout and compare give FAIL rows, no crash.
  - The CLI gives FAIL rows, not a crash, for a missing file, bad JSON, an unknown uid, a bad layout JSON and an empty uid. A good pair still passes.

### Verification
- `bash -n` on all guest and harness scripts: 0 errors.

  | Suite | Result |
  |---|---|
  | t_ilj_cases.py | 163/163 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t_il_r6neg_cases.py | 154/154 |
  | t-g07i-judge.sh | fails=0 |

- Rehearsal dry run at 59e9863dbd472cf839e327fdf6773d487a549473 with `-ReviewedInterlockSums D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt` (sha256 8666c182...): HALT lint PASS on 42 files, IL-review PASS, **FAIL count 0** (log `D:\jarvis-work\b6r1\r22\dry-DIL.txt`).
- **New kit.sha256: da9da4dae509c59e83217ca5cf557b33276ef7b0e876b77bdb527d1f453ea106.**
- Live-harness inputs were staged with `Test-InterlockKit-1212.ps1 -DryRun -Commit 59e9863... -OutDir D:\jarvis-work\b6r1\pt\iltest-r22-dryrun` (no VM), ready for the coordinator's re-run.
- Changed packaged kit files needing re-review: ilj.py, il-lib.sh, il_r6neg.py.
## r9 contract (r3.7) (2026-12-15)

Source: Council `COUNCIL-b6r1-interlock-v2-r9-RULING.md` (item 1 option C; items 2-4 amend; item 5 confirm; second-person check pending (Javed)); ruling sha256 78948d546c74469ec0dcd8dd5589d071e7b1d7caf67ad67292ea8c0262c56eb2.

- Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r3.6 -> r3.7.
  - old sha256 (r3.6): 638d09981f535bad07601421dddfc92f64e9b23db2fa93b7177d012bbebe34ec
  - new sha256 (r3.7): f999e5c13c60da88d88407eb748462c375a0ec366c2a6cd407fda72eaa711dfa
  - Backup: `CONTRACT-B6-R1.md.bak-ilv2-r9`.
- Applied in §7.2:
  - Item 1: the exact `detail` values table. The r8 third bullet is annotated in place with one bracketed reference to it, and the heading notes this.
  - Items 2-4: the exact A27i-7-refusing row, the A27i-3d row and the A27i-8b text, each with the lead paragraph quoted. These go before the A27i inventory note.
  - The contract had no earlier A27i-7-refusing row; that expectation was kit-only. The r9 row now states it. The stopped and masked controls keep `UNCONFIRMED` with `delivered=NO`, as the quoted lead paragraph says.
- Applied elsewhere:
  - §9.1: a new r3.7 paragraph quoting item 5.
  - Header and footer now read 3.7; added an r3.7 authority line and an r3.7 change log.
- Programmatic check (in `apply_r9.py`): all checks PASS.
  - Each quoted line appears exactly once, byte-identical.
  - Each table appears contiguously exactly once.
  - The r8 bullet differs only by the bracketed annotation.
  - LF, no BOM.
- No other file changed (apart from this append; RESULT backup `.bak-r9contract`). The ruling grants no proof PASS. Service enforcement remains UNVERIFIED.

## r23 (DIAG3 kit fixes + Council r9, final) - 2026-12-15

Sources: `DIAG3-1215.md` (run jarvis-b6r1-diag-261215c-20261214T223306Z) and `COUNCIL-b6r1-interlock-v2-r9-RULING.md` (items 1-5). Kit only. No pinned artifact changed and REVIEWED-INTERLOCK-SUMS.txt was not written. No VM was used. Backups `*.bak-r23`. The temporary r9 switch used while the ruling was pending was removed: every ruled behaviour is unconditional.

### Fixes
- **DIAG3 #4 (r9 item 5), A27i-5f/5g** (g27i `admitted_start STEP [marker]`, new `il_marker_only`). For probe modes `--marker-now` and `--stale-marker`, `abnormal()` passes `marker`. The step then requires the marker directory to hold exactly the probe's `marker`: regular, 1 link, owner jarvis, mode 0600, within a bounded 10 s wait. Every other mode keeps "marker directory empty while running".
- **DIAG3 #5 (r9 item 5), A27i-6c** (il-lib `il_hold_lock` / `il_release_lock`):
  - The holder is now `( umask 077; exec 9<>"$IL_LOCK"; flock -x 9; exec sleep N ) &`, so `$IL_LOCK_PID` is the single process holding fd 9 and no child inherits the lock.
  - After the kill, the new row `lock-release` checks `/proc/locks`: no holder of the lock inode may be a kit process (sleep/flock). A product holder, such as the waiting post-stop in 6c2, is allowed; otherwise the row FAILs.
- **DIAG3 #7 (r9 item 5), replays**: `il_replay` passes `--incident=<id>`. ilj.py judges `incident-correlated` against `--incident` when given, else the invocation.
- **DIAG3 #9 (r9 item 5), A27i-8c-ok**: new ilj handler class `incident-complete` (incident class, rc 0). g27i passes it for `k=ok`.
- **DIAG3 #10 (r9 item 5), A27i-8d-second**: ilj.py uses the r17a per-source path for `--legs=sync --admit=incident` too:
  - admission and post-stop are each exactly [incident, HALT, RESTART_BLOCK], same incident, both flag legs CONFIRMED;
  - admission comes before post-stop;
  - there are no handler lines, and TRIP/alert stay pending.
- **Council r9 item 1, R6-NEG**: il_r6neg.py requires the exact details `BindingError: unexpected file mount: records` and `BindingError: unexpected file mount: clean-exit`.
- **Council r9 item 2, A27i-7**:
  - refusing: TRIP leg INDETERMINATE plus an expect-line `JARVIS-INTERLOCK-TRIP INDETERMINATE incident=... delivered=UNKNOWN exit=N`;
  - stopped and masked: UNCONFIRMED plus `delivered=NO`;
  - all three: `--trips=0` (zero STATE-WRITER-TRIP in the window), HALT/RB CONFIRMED, alert NO_TRANSPORT, handler failed, durable INCOMPLETE, and the new row `<n>-no-retry` (NRestarts=0).
- **Council r9 item 3, A27i-3d**: judged with r5 common probe acceptance (`IL_PROBE_INC_COMMON`) plus:
  - `--refusal=late-dc --admit=REFUSED_HALT`;
  - the admit terminal `REFUSED_HALT rc=3`;
  - exactly one `ADMISSION-FLAG phase=final ... flag=HALT` and no `phase=initial` line;
  - process classes death-start=1,death-post=1;
  - durable incident CONFIRMED/CONFIRMED/TRIP CONFIRMED/NO_TRANSPORT/INCOMPLETE and the incident file (UNCORRELATED_STOP, opened_by post-stop);
  - prior RELEASED bytes restored (sha256 before == after), marker inventory empty, and authenticated TRIPPED read-back.
- **Council r9 item 4, A27i-8b**: the live TRIP child pid is recorded (`pid=` in A27i-8b.child-status.txt). The judge uses `--trips=any --orphan-trip-pid=<pid>`, a new ilj row `writer-trip-orphan`: at most one writer TRIP, and only from that pid, uid 999, TRIPPED. An empty pid FAILs. replay2 keeps its zero-TRIP forbid.

### Judge cases on the REAL diag3 evidence
New file `scripts/interlockkit-1212/t_r23_diag3.py GUEST <extracted b6r1proof> [bash]`: **33/33**.
- replay1 with `--incident`: PASS; the r22 args false-FAIL; a wrong incident id FAILs.
- 8c-ok with incident-complete: PASS; the r22 args false-FAIL.
- 8d-second sync: PASS; the admission HALT removed FAILs.
- A27i-7 refusing/stopped/masked ruled rows: PASS; a wrong leg or a wrong `delivered=` FAILs.
- 8b orphan from the writer's peer pid 10331: PASS; another pid FAILs; r22 `--trips=0` FAILs. The diag3 run predates the pid recording, so the case uses the writer's peer pid as the recorded pid.
- 3d with the common probe args (the array is read from il-lib.sh and checked equal): every row PASS; the r22 args FAIL.
- R6-NEG records/clean-exit real captures with their live.txt: every il_r6neg row PASS, and the refusal detail equals the ruled text.
- `il_marker_only` (extracted from g27i, stubbed stat): the right marker passes; empty, extra entry, other name, root-owned, 0644 and 2 links each FAIL.
- `t_il_r6neg_cases.py` was updated to the ruled detail (the r8 wording now FAILs): 154/154.
- The lock-release check reads /proc/locks and can only be exercised on Linux (live harness / VM).

### Files (sha256 new / .bak-r23 prefix)
- guest/g27i-interlock.sh 9c0ec72dfe6ff12103489dbf4fd26e08b29582584792ae01615a6bdd6fdf33c2 / 022128bd
- guest/il-lib.sh 4aeb436af4a8c47286b67dc368cfe6b15b860304da636e844544f4558cc7f397 / 47a11262
- guest/ilj.py 0f9d14ade3d9c450120107e2a381317846399b5f0e72646f0aee5290b8e8cdb6 / 13b5aeb1
- guest/il_r6neg.py cc67a16424030757b78ab9d1d911d40fe5bc8b3ca55f576eb1c86164743b9ad4 / 3d281ba4
- scripts/interlockkit-1212/t_il_r6neg_cases.py df35debff64ef1031e4d2905ca569bbac83b3131690d926ff069c4be4495548c / 594f6422
- NEW scripts/interlockkit-1212/t_r23_diag3.py 830e8327893ba7c20c637e6e4675971f80f06b02e14f895190a632b7859e1978

### Verification
- `bash -n` on all guest and harness scripts: 0 errors.

  | Suite | Result |
  |---|---|
  | t_ilj_cases.py | 163/163 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t_il_r6neg_cases.py | 154/154 |
  | t_r23_diag3.py | 33/33 |
  | t-g07i-judge.sh | fails=0 |

- Rehearsal dry run at **5eaf45d2eebbb5f97237163a0b70b97225135923** (test-only change on top of 59e9863; deploy blobs unchanged) with `-ReviewedInterlockSums D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt` (8666c182...): HALT lint PASS on 42 files, IL-review PASS, **FAIL count 0** (log `D:\jarvis-work\b6r1\r23\dry-DIL.txt`).
- **kit.sha256 fec4cbb21ba9c03fe7edfc9281d37021a5ee4b05cf12440c4ea249ac4ae65cf9.**
- Needs re-review (packaged): g27i-interlock.sh, il-lib.sh, ilj.py, il_r6neg.py. The contract r3.7 rows for A27i-3d / A27i-7-refusing / A27i-8b and the r8 detail amendment are Council r9 texts for the contract agent.

## r24 (review r12 fixes) - 2026-12-15

Source: REVIEW-interlock-kit.md r12 (PASS-WITH-FIXES). Kit only; no pinned artifact; REVIEWED-INTERLOCK-SUMS.txt untouched; no VM. Backups `*.bak-r24`.

- **REQUIRED - 6c lock release (il-lib.sh).** New pure `il_lock_check KILLED_PID [LOCKS_FILE]`, used by `il_release_lock`. It FAILs when any of the following holds:
  - the killed holder's `/proc/<pid>` still exists after the `wait`;
  - any `/proc/locks` holder of the lock inode has an unreadable or empty cmdline (UNKNOWN: /proc/locks records the pid that CALLED flock(2), which may be dead while a kit sleep still holds the lock);
  - any holder is a kit process (sleep/flock);
  - any live process with a kit or unknown cmdline still has the lock file open on any fd.

  A live, readable non-kit holder (the waiting product post-stop in 6c2) is allowed. The `LOCKS_FILE` argument exists only for the cases; the guest uses /proc/locks.
- **Recommended - A27i-8b orphan pid.** A real defect was found while fixing this: the r23 argument `--orphan-trip-pid="$(sed ...)"` was expanded BEFORE `il_case` ran the act that writes the pid, so it was always empty and no orphan row was written.
  - Now ilj reads `--orphan-trip-pid-file=$OUT/A27i-8b.child-status.txt` at judge time (after the act). The stale file is removed before the case.
  - The new row `writer-trip-orphan-pid` FAILs on a missing file, no `pid=` line, or an empty `--orphan-trip-pid=`, and `writer-trip-orphan` then FAILs too.
- **Recommended - 5f/5g.** `il_marker_only` checks `%U:%G` = `jarvis:jarvis` (mode 600, 1 link) as before plus the group.
- **Recommended - A27i-3d inventory.** After the case, `last-invocation` (restored as a new file: new inode, same bytes, which is checked separately) is removed from the pre and post captures. Then `il_inv_compare A27i-3d <pre-nr> <post-nr> $IL_INV` runs with the incident permit, so every other record-dir entry, lock, parent, child and legacy row is compared unchanged.
- **Cases** (t_r23_diag3.py, 47/47, +14):
  - group root or other: FAIL;
  - 8b pid file OK: PASS; no pid, missing file, or empty argument: explicit FAIL; another pid: FAIL;
  - lock: no holder PASS, dead holder FAIL, live kit sleep FAIL, killed pid still alive FAIL, live readable non-kit holder PASS (run with the host bash's real /proc);
  - 3d filter + permit + compare: restored record plus incident PASS; another entry changed FAIL.

### Files (sha256 new / .bak-r24 prefix)
- guest/il-lib.sh 95f5798a75825c5b5a2d129a9db33e6693ea3a13291eae57a35e386d9f102fd1 / 4aeb436a
- guest/g27i-interlock.sh 7d0a47590e71738b871461669def1addd893d994607274fbd7fdf9b77ca15cc4 / 9c0ec72d
- guest/ilj.py bfd810c55e66741156ce52e797eb84a93f67c264324bdc4fac15f000385a0aef / 0f9d14ad
- scripts/interlockkit-1212/t_r23_diag3.py e01affae7e11b9c247e5e1a8ceb457e1a82b4fa68df612f34a492add67185aed / 830e8327

### Verification
- `bash -n` on all scripts: 0 errors.

  | Suite | Result |
  |---|---|
  | t_ilj_cases.py | 163/163 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t_il_r6neg_cases.py | 154/154 |
  | t_r23_diag3.py | 47/47 |
  | t-g07i-judge.sh | fails=0 |

- Rehearsal dry run at 5eaf45d2eebbb5f97237163a0b70b97225135923 with the reissued REVIEWED-INTERLOCK-SUMS.txt (8666c182...): HALT lint PASS on 42 files, IL-review PASS, **FAIL count 0** (log `D:\jarvis-work\b6r1\r24\dry-DIL.txt`).
- **kit.sha256 bd96ed6c962c35c262100a9a94c943b1768303605b4cfcec1b2bbc7de0d46836.**

## r25 (review r13 recommendation: A27i-3d restored-record custody) - 2026-12-15

Source: REVIEW-interlock-kit.md r13 (PASS of r24, one recommendation). Kit only; host files only (diag4 runs on the already-shipped r24 guest copy). No pinned artifact changed; REVIEWED-INTERLOCK-SUMS.txt untouched; no VM. Backups `*.bak-r25`.

- **g27i A27i-3d** b2bc7570cf85bdb27e2660a5f1b3967461fa23b560764a6a6220f30b821347e2 (was 7d0a4759).
  - The r24 filter removed `last-invocation` from both captures. It now keeps the entry and drops ONLY its inode, so the Condition 2 compare (with the incident permit) requires the restored record's type, dev, mount ID, owner, group, mode, links, ACL, size and sha256 to equal the pre-case record.
  - The runbook tool's captures (`IL-inv-A27i-3d-{pre,post}.rb.json`, `ino` field) are filtered the same way into `-ni.rb.json` counterparts, so `il_inv_compare`'s runbook-tool cross-check and the runbook permit also run for 3d. A missing runbook capture is skipped, as before.
  - The new row `A27i-3d-record-custody` (il-lib `IL_RECCUST_PY` on the post-case kit capture) requires the restored `last-invocation` to be:
    - a regular file, root:root 0600, 1 link, no extended ACL;
    - on the record directory's dev and actual mount ID;
    - from an error-free scan.
  - The existing `il_record A27i-3d RELEASED` (parses RELEASED) and the sha256 before == after check stay.
- **il-lib.sh** 88750ff2e0cb5d2b3566be2705c7ce28cc88c489adbacf5066b8aa489d449bcf (was 95f5798a): adds `IL_RECCUST_PY`.
- **t_r23_diag3.py** 17b6d33b01b6752e8f57dc9118911ef7d9e843924edba4b88964072ad11f3162: 61/61.
  - The r24 3d cases are replaced by the new filter, extracted from g27i, run with the permit and the compare:
    - a restored record (new inode) plus the incident: PASS;
    - other bytes, mode 0644, another mount ID, 2 links, a missing record, or another entry changed: FAIL;
    - the runbook-tool capture carries no `ino` after the filter, and a missing runbook capture is skipped.
  - `IL_RECCUST_PY`: a correct record passes; mode 0644, owner 999, 2 links, another mount, an ACL, a missing record or a scan error FAIL.

### Verification
- `bash -n` on all scripts: 0 errors.

  | Suite | Result |
  |---|---|
  | t_ilj_cases.py | 163/163 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t_il_r6neg_cases.py | 154/154 |
  | t_r23_diag3.py | 61/61 |
  | t-g07i-judge.sh | fails=0 |

- Dry runs at 5eaf45d2eebbb5f97237163a0b70b97225135923 with the reissued REVIEWED-INTERLOCK-SUMS.txt (8666c182...):

  | Run | Files | kit.sha256 | IL-review | FAIL | Log |
  |---|---|---|---|---|---|
  | Clone A (`-ReviewedEnrollSha256 e4023016...`) | 32 | fbee5e64f40704dd1816c1ae6f57411aefc8941f19363fbbb87b653f4c5bfdfa | PASS | 0 | `r25\dry-A.txt` |
  | Diag `-InterlockRehearsal` | 42 | 52b818f11239c143680638ad988bfeddeb9623457665c6a24ae8612cc81f779c | PASS | 0 | `r25\dry-DIL.txt` |

## r26 (review r14: merged-line defect, sweep, lint) - 2026-12-15

Source: REVIEW-interlock-kit.md r14 (FAIL, blocking, no false-pass). Kit only; no pinned artifact; REVIEWED-INTERLOCK-SUMS.txt untouched; no VM. Backups `*.bak-r26`.

- **Defect.** In r25, g27i-interlock.sh line 306 was `check A27i-3d-record-custody ... test "$rc" = 0    il_tripped A27i-3d-readback`: the newline was lost. `test` got extra arguments (rc 2, always a false FAIL) and the Council r9 item 3 read-back never ran.
  - **Cause:** my PowerShell here-string edits drop the block's trailing newline when the replacement ends at a line boundary (the same mechanism caused the joins I caught and fixed during r18-r25).
  - **Fix:** split back into two lines. g27i-interlock.sh **74c4d09bf844ec945a4772263e050fce4b7ea6a54a663f6c47ca01defc2ab10a** (was b2bc7570).
- **Sweep.** I swept all guest scripts, the r6 derivatives, the builder and the harness. Methods: a regex pass for two statements on one line, then the new lint over every `.sh`, `.py` and derivative. Only g27i:306 was found in the shipped kit.
  - Two pre-existing `cmd;  verdict/check ...` lines (g01-stage2.sh:189, g11-store.sh:56) are intentional `;`-separated statements, not merges.
  - Two harness files had joins, both fixed this round: the t-static.sh insertion during this round (caught by `bash -n` before any run), and an inline `# r26` comment that broke the `foreach (...) {` line of Test-InterlockKit-1212.ps1 (caught by the PowerShell parser).
- **New lint `scripts/interlockkit-1212/t_kit_lint.py KITDIR [HARNESS_DIR]`** ffc82796b9b3c5d9d13a06c196394a75b2ccf0c99cf5c74a4cba6200ce799a8e:
  - **L1:** a `check ROW DESC test|[ ...` predicate must be exactly one test expression: primaries with optional `!`, joined by `-a`/`-o`, a trailing `;;` allowed. Any trailing words FAIL. Backslash continuations are joined first.
  - **L2:** shell, outside quotes: 2+ blanks followed by a kit command word (il_*, check, verdict, rec, finish, step_finish, halt_guard, done, fi, esac) after a complete statement FAILs. Heredocs are skipped.
  - **L3:** python: `)` directly followed by a statement keyword or call (via tokenize) FAILs.
  - **L4:** `il_tripped A27i-3d-readback` must start its own line exactly once in g27i.
  - **Result:** the current kit plus harness gives 58 files, 3387 statements, **0 FAIL**. The r25 g27i copy gives 3 FAIL (L1, L2, L4 at :306), which proves the lint catches the defect.
- **Wired in:**
  - **t-static.sh** 9f814b8646d263338a1f797d430bca036f6a22286e553b6d40d0bcb2ef6404fe (step 1b `t_kit_lint.py "$HOME/t/kit"`);
  - **Test-InterlockKit-1212.ps1** db9d3855ba0ca852faa41666fa4ae45c7d700ed3f98813d94a09fc4595b82831, which ships t_kit_lint.py to the throwaway clone. Its `-DryRun` staging was checked.

### Verification
- `bash -n` on all scripts: 0 errors. PowerShell parse of Test-InterlockKit-1212.ps1: 0 errors.

  | Suite | Result |
  |---|---|
  | t_kit_lint.py | 0 fails |
  | t_ilj_cases.py | 163/163 |
  | t_r16b_kit.py | 155/155 |
  | t_il_lnodes_cases.py | 22/0 |
  | t_il_r6neg_cases.py | 154/154 |
  | t_r23_diag3.py | 61/61 |
  | t-g07i-judge.sh | fails=0 |

- Dry runs at 5eaf45d2eebbb5f97237163a0b70b97225135923 with the reissued REVIEWED-INTERLOCK-SUMS.txt (8666c182...):

  | Run | Files | kit.sha256 | IL-review | FAIL | Log |
  |---|---|---|---|---|---|
  | Clone A | 32 | **f8560cd88cadfab2c67145d5ca63b2db0f09df0b9210f8379e45d8c4dcee2b25** | PASS | 0 | `r26\dry-A.txt` |
  | Diag `-InterlockRehearsal` | 42 | **080f5458791031c66df1e17d4ea1e6075e692bc93b39c420efcf3a1afc01cf23** | PASS | 0 | `r26\dry-DIL.txt` |