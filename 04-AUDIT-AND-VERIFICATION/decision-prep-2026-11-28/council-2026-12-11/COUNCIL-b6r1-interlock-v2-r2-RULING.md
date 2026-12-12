## RULING

**AMEND.** B1, B2 and Kit B-1 block formal proof on `07282b1`. Retain the platform’s writer ordering edge and correct the stop-order probe. Keep both flags in force on Clone A and the diagnostic clone. Authorize a reviewed admission-only fixture for the inert probe on those clones. Keep V9D within its existing V9 authorization.

Service enforcement remains **UNVERIFIED**. The amendments require independent review of the revised candidate and kit, the Linux gates below, formal A27i, and V9-3-interlock on the reviewed bytes. No file was changed and no VM or test was run for this ruling.

## REASONS

- **B1 is a deployment blocker.** `ProtectSystem=strict` with the alert unit’s `ReadWritePaths=` creates mount boundaries that the protected `/etc/jarvis` pin rejects. The fallback record pin also fails on its self-bind, so `handler_lock()` cannot open and the callback ends in `HANDLER_UNAVAILABLE`. The child inherits the namespace. The platform’s privileged post-stop can still assert the flags, but that does not deliver TRIP, alert, or the required journal-only refusal. Probe 4a used a stand-in listener and credential drop. The live kit harness used fake helpers and ended `LIVE-DONE failed=0`. Neither traversed the installed binding from the real alert context. [Independent review](/D:/jarvis-work/b6r1/REVIEW-interlock-code.md:24) · [Protected pin](/D:/jarvis-work/b6r1/final/01-CORE-ENGINE/core/safety_binding.py:576) · [Live harness results](/D:/jarvis-work/b6r1/pt/iltest/result-live.txt) · [systemd 255 namespace implementation](https://github.com/systemd/systemd/blob/v255/src/core/namespace.c)
- **5a measured a real early stop with a flawed transaction assumption.** The script named the writer first. Systemd 255 submits a separate manager call per unit and waits for the jobs after submitting them. PID 1 can dispatch the writer stop before the platform stop is queued. The writer’s TERM timestamp was 3,489 ms before the platform’s post-stop end. That demonstrates the risk of the command used. When both stop jobs are queued together, systemd reverses `After=` and includes `ExecStopPost=` in the platform’s stop ordering. 5b reused the same submission pattern, and 5c/5d tested `Restart=`. [Probe script](/D:/jarvis-work/b6r1/pt/sdprobe/sdprobe.sh:485) · [Raw probe evidence](/D:/jarvis-work/b6r1/pt/sdprobe/sdprobe-evidence.txt) · [systemctl 255 implementation](https://github.com/systemd/systemd/blob/v255/src/systemctl/systemctl-start-unit.c#L321-L361) · [systemd 255 ordering](https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html#Before=)
- **The kit has three distinct coverage gaps.** The stock admission helper checks the real flags before reading any record and checks them again after preparing `PENDING`. A27i-3h exercises the first check. A27i-6c kills post-stop before it can acquire the record lock, while I2-T22 injects an exception at CLEAN publication after claim. The kit’s inventory also compares lazily created lock files and suppresses some capture errors. Each gap needs its own proof requirement. [Admission and final recheck](/D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check:1036) · [Kit inventory](/D:/jarvis-work/b6r1/vmproof/guest/il-lib.sh:69) · [Kit fault rows](/D:/jarvis-work/b6r1/vmproof/guest/g27i-interlock.sh:213) · [I2-T22](/D:/jarvis-work/b6r1/final/01-CORE-ENGINE/tests/test_cp0708_interlock_v2.py:560)
- **F-3 partly misstates the implementation.** `open_incident()` logs the incident header, attempts HALT, and then calls `persist_incident()` for the first time with the HALT outcome. It attempts `RESTART_BLOCK` next. This satisfies the intended safety order. The kit should distinguish the journal header, the flag attempts, and durable incident state. [Incident implementation](/D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check:760)

## CONDITIONS

1. **B1 — replace the alert sandbox paragraph in r1 Condition 4.** Use this text in the contract, Stage 9i and kit.

   > The root alert service uses the service settings below. Its effective `ProtectSystem` is `no` and its effective `ReadWritePaths` is empty. Reject any additional namespace setting that introduces a mount boundary rejected by the protected binding or record pin. Preserve the existing writer dependency, TRIP child, incident recovery and transport requirements of Condition 4. Stage 15 requires a separately confined and reviewed transport.

   Replace the alert unit’s `[Service]` section with:

   ```ini
   [Service]
   Type=oneshot
   ExecStart=/usr/local/libexec/jarvis-death-check --alert
   TimeoutStartSec=240s
   WorkingDirectory=/
   UMask=0077
   NoNewPrivileges=yes
   RestrictAddressFamilies=AF_UNIX
   ProtectHome=yes
   PrivateTmp=yes
   PrivateDevices=yes
   ProtectKernelTunables=yes
   ProtectKernelModules=yes
   ProtectControlGroups=yes
   LockPersonality=yes
   RestrictSUIDSGID=yes
   ```

   > Before formal proof, run a Linux-root integration test on an enrolled disposable clone. Use `systemd-run` with the exact alert execution properties to exercise the installed helper’s `--status`, both flag pins and the real TRIP child. Judge `--status` against the fixture’s known census and expected exit. Record mount-ID checks, the child’s real, effective and saved IDs, empty supplementary groups, capability masks, inherited descriptor census, `NoNewPrivs`, and the authenticated writer’s peer and read-back evidence. Also trigger the installed, literal `OnFailure` instance through systemd. Require a correlated journal-only refusal and a correlated incident whose TRIP reaches the real writer. A transient unit under another name supplies sandbox evidence only. Verify the effective alert properties and absence of writer activation dependencies in Stage 9i and the kit. Re-pin `SHA_ALERT` from independent review.

   Keep the protected pin policy. A path-scoped AppArmor profile or a split privileged flag service is a separate design option with its own review and live proof.

2. **B2 — retain lazy locks and replace the inventory requirement.** Apply the following to Stage 9i, Stage 13 test 1, A27i refusal rows, V9-3-interlock, V9-8, and the kit.

   > Stage 9i requires both directories empty before fresh installation or reinstall. On first use, the helpers may create `.lock` and `.handler.lock` in `/var/lib/jarvis-interlock`. For an unchanged-inventory proof, record both lock names separately. An absent lock may become a root:root `0600`, single-link regular file on the verified record mount with no extended ACL. A pre-existing lock must retain its identity and verified custody. Any other lock change fails. Compare every other record entry and every marker entry by no-follow inventory, including identity, custody and regular-file content. Verify both parent directories’ identity and custody. Exclude parent size and timestamps from the comparison because lock creation can change them. A failed scan, stat, mount check, ACL check or hash invalidates the observation. Preserve both captures and the lock census.

3. **Stop ordering — retain the following production `[Unit]` section.**

   ```ini
   [Unit]
   OnFailure=jarvis-halt-alert@%n.service
   After=jarvis-state-writer.service
   ```

   Replace the drop-in’s ordering comment and add the following to the runbook and contract.

   > The platform orders after the writer service and, through the base unit, after the writer socket. When their stop jobs are queued together, systemd completes the platform stop, including `ExecStopPost`, before stopping the writer service or socket. For an operator stop, issue a blocking stop of `jarvis-platform.service` alone. Check the manager result and the correlated receipt or incident, and drain any alert or transport work while the writer remains available. Then follow the applicable runbook sequence, stopping the writer socket before the writer service. A multi-unit `systemctl stop` call supplies no transaction guarantee. An orderly admitted run with a verified final safety check, exit 0 and a matching marker must produce `CLEAN` with no incident. If the run observed HALT, lost the writer before completing its final check, or lacks a valid receipt, preserve the incident under Condition 3 and Decision 59.

   Replace probe 5a/5b’s stop stimulus with starting this test-only target once per trial, from inactive, with both stand-ins confirmed live.

   ```ini
   [Unit]
   Description=Stop both systemd ordering proof stand-ins
   Conflicts=sdprobe-pl.service sdprobe-wr.service
   After=sdprobe-pl.service sdprobe-wr.service
   ```

   > Capture the single transaction’s jobs and monotonic events. With the ordering edge, require platform post-stop completion before writer TERM. For the negative control, remove only the writer ordering edge and retain the same delayed post-stop. Require the writer to stop while the platform stop is still outstanding. Keep the separate restart-policy controls. A27i-6d additionally requires a real orderly reboot and the previous-boot CLEAN receipt. Host shutdown ordering covers the platform stop. It does not guarantee time for an asynchronous failure handler during an abnormal shutdown.

4. **Kit B-1 — replace §7.2 A27i’s placement and scope text and proof rows with the following.** Keep all existing incident, writer and journal evidence requirements except where this ruling refines them.

   > Run A27i after all of A27 and before A28/A29. Keep H0 and R0 verified, byte- and identity-unchanged, through the teardown of Clone A and every diagnostic fixture. The reviewed proof-only drop-in may use the literal guarded unit with an inert main on those named disposable clones. For admission-dependent rows only, it may use a separately named, root-owned, independently reviewed and hash-pinned admission executable derived from the candidate. Its only semantic fixture substitution is the source of the two admission flag observations. Use a fixed, root-private fixture anchor for those observations and verify both real flags at entry and at the final boundary. Fail closed on any custody, clone identity, effective-command or flag-verification error. Keep the candidate’s manager identity, record checks, locking and `PENDING` publication. Post-stop, alert, status, replay and writer use the reviewed production bytes. Install the variant outside the production install set. Revalidate the inert `ExecStart` before each use and after each boot. No environment switch or proof mode is allowed in the production helper.

   | Location | Required rows and evidence |
   |---|---|
   | **Formal Clone A** | Run **A27i-0, -1, -2 and -3h** with production helpers. Require reviewed installation and effective configuration, the production HALT exit 3, the inert probe’s restart-block exit 4, and the stock helper’s initial HALT exit 3 respectively. Require the applicable correlated refusal and negative execution, record and TRIP evidence. Then run **-3a/-3b and -4 through -8** with the admission fixture and inert main. Require missing and previous unresolved record refusal, two `PENDING` → `CLEAN` cycles, and the prescribed stop, marker, boot, writer and handler fault cases. Keep the original invocation/boot evidence, persisted state, cursor-bounded captures, writer peer PID/UID and correlation ID, and authenticated DB/witness read-back. This proves the components exercised and re-TRIP on the post-A27 clone. Retain a deterministic late-flag test that introduces a fixture flag after `PENDING` preparation and proves that main execution is refused. |
   | **Authorized HALT-held diagnostic clone** | Rehearse the amended kit before formal proof. On an enrolled, untripped fixture, run **D-IL-S12** with the maintenance inhibit, C8 quiescence, a residual-file negative control, and the uninstall → `VERIFIED` → reinstall sequence. Establish `ARMED/ARMED` and an authenticated writer reporting `writer_latched=false` immediately before **D-IL-ARMED**. Use the inert admission fixture to open one incident and prove its correlated first persisted transition to TRIPPED by the real writer. Use a fresh untripped fixture if that precondition is lost. Run the V9 capture positive control and failure paths in rehearsal. Label rehearsals diagnostic. |
   | **Clone B / authorized V9D** | Run the existing V9 sequence. At V9-3-interlock use the production unit and stock helpers, inside the existing authorized HALT trap, with R0 unchanged. At V9-8 require HALT precedence after reassertion. Keep the original V9 evidence and apply Condition 2’s inventory definition. No admission fixture, synthetic release record, or incident injection belongs in V9. |
   | **A27i-9 and A29** | On Clone A, drain jobs, remove every proof helper, anchor, drop-in, mode file and fault artifact, and confirm the base production command before uninstall. Prove C8 absence and H0/R0, retain post-A27 `verify` exit 4, and archive candidate and fixture hashes, configuration, journals, and teardown evidence at A29. |

   Add to the Stage 12 uninstall instructions:

   > `IN_STAGE12=no` is permitted for partial Stage 9i rollback and the reviewed A27i-9 teardown on the named disposable Clone A. The teardown path requires verified H0/R0, drained jobs, removal of proof overrides, and the same custody, archive and C8 absence checks. A production restore requires the maintenance inhibit. Archive directory entries by top-level no-follow moves. Inventory and hash eligible top-level artifacts without descending into a refused claim that is itself a directory.

5. **F-3 — replace the action-order sentences in r1 Condition 3 and the matching kit expectation.**

   > The incident header may be journaled before either flag attempt. HALT is the first safety action and `RESTART_BLOCK` is the second. Persist each outcome as it becomes available and preserve the root-owned incident before dispatching optional work. A failed assertion or persistence step does not skip either flag attempt. Then attempt authenticated writer TRIP and alert delivery, persisting each leg’s outcome. Verify durable state independently of journal order. The journal header alone is insufficient evidence of a persisted incident.

6. **F-4 — accept the proof drop-in subject to Condition 4. Replace A27i-6c with the following.**

   > A27i-6c runs two interruption cases. First, kill the identified post-stop control process while it waits for the record lock. Record the live control PID and manager state and require the matching `PENDING` record, no `CLEAN`, and refusal of the next admission. Second, use a separately reviewed Linux-root fault harness to stop the post-stop process after the real marker rename into the private claim and before durable CLEAN publication. Establish the claim and matching `PENDING` before killing the process. Require preserved evidence, no CLEAN receipt and refusal of the next admission. Keep I2-T22 as a regression for the publication-exception path. Report all three observations by the point of interruption they actually cover.

7. **Review follow-ups — require the following before acceptance.**

   - **Stage 12.** Add to §8.8 and the runbook: “An admitted platform run that observes Stage 12 HALT exits 1 under Q-6 and opens an incident. Keep the writer available while the platform stops and the handler resolves or records its TRIP outcome. Capture and archive the correlated incident before offline restore. A platform already quiescent creates no new stop incident. Preserve the halt, inhibit, writer stop and offline verification requirements.”
   - **Restart-block check.** Require real and effective UID 0 before flag inspection. Log a UID mismatch and exit 1. Keep the exit-4 refusal line exclusive to that helper and retain the base HALT precommand’s exact line.
   - **Admission wording and classification.** Use `JARVIS-INTERLOCK-ADMISSION-FLAG phase=<initial|final> unit=<unit> invocation=<id> flag=<HALT|RESTART_BLOCK>` for death-check flag refusals. Require the judge to attribute the exit and wording to the expected precommand. Production `REFUSED_START` also requires positive evidence of the refusing precommand and its matching flag. A correlated helper check error must have a distinct outcome. A present flag plus missing main-exit metadata is insufficient on its own. Exercise the check-error control while a flag is present.
   - **Shared alert instance.** Keep the existing instance name. Add to the runbook: “After any interlock incident, run `jarvis-death-check --status` within the bounded handler window and after the handler becomes quiescent. Account for every incident ID, including one with no terminal handler record. Under authorized recovery, replay only unfinished legs by incident ID. Reconcile an indeterminate TRIP against authenticated writer evidence before retrying. A durably confirmed TRIP must never be replayed.” Add an A27i-8 overlap case in which the first callback remains active when the second failure arrives. Prove distinct durable incidents, bounded discovery of the unhandled incident, and replay without repeating a confirmed TRIP. An ambiguous commit remains unresolved for authorized recovery.

8. **Linux gates — add to the contract and A7 kit.**

   > Before formal Clone A starts, pass the Windows and non-root Linux full suites on the final independently reviewed tip. Run Linux on a disposable clone with unified cgroup v2 and the target systemd 255 environment. Require all 12 named Linux interlock cases and their collected parameter variants to pass. Run all three `test_lr_` interlock tests as root on an authorized diagnostic VM with `JARVIS_INTERLOCK_LR=1`. Complete the live alert and stop-order proofs in Conditions 1 and 3 there before formal proof. Repeat the three LR cases in formal Clone A A7, before A8, using `python -B -m pytest -s -p no:cacheprovider -q -rA tests/test_cp0708_interlock_v2_linux.py -k test_lr_` from the engine tree. Retain the existing command-scoped test environment, app-tree scans and off-host evidence. Each required node must show PASS. A skip, missing result, failed capture or failure stops the gate.

## DISSENT/RISKS

Removing the alert service’s filesystem write allowlist broadens its root filesystem access. The remaining hardening and verified executable, import and path custody are required. The transport gate remains a separate Stage 15 prerequisite.

The admission fixture proves the record state machine and downstream production components under held real flags. The inert main supplies its own marker. A27i therefore does not establish that the production daemon emitted a marker on a live armed shutdown. V9 establishes the production unit’s restart-block refusal within its authorized window. Neither result authorizes arming.

`OnFailure` can coalesce callbacks, and an interrupted TRIP can leave the writer’s commit outcome indeterminate. The acceptance claims are durable incident discovery, correlation, authenticated read-back and suppression of replay for a durably confirmed leg.

**Ruled by:** Council (delegated by Aditya, G-3, Decision 58).  
**Second-person check:** pending (Javed).