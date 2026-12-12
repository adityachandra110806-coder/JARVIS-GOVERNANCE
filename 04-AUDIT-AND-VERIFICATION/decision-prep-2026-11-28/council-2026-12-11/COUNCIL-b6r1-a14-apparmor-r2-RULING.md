## RULING

**APPROVE with conditions.** Fix the writer’s listener adoption, remove its startup dependency on NSS, and use `-S` with four path-specific reads. Fix A18 in the deployment runbook and kit. Correct the contract and kit for A19a–c and A22. Approve the six r4 kit changes subject to the corrections below and independent review.

**Require a second diagnostic enforce pass on the integrated candidate before formal Clone A.** After that pass, independent review, and the Windows and Linux full suites on the final tip, start formal Clone A at A0 on a fresh linked clone.

## REASONS

- **Listener adoption.** The c1 journal shows `getsockname` failing with a disconnected path and the writer raising `EACCES` while adopting the inherited listener, even in complain mode. X1 served on both cold starts after the profile change. X2 passed the enforced A14–A16 functional checks with matching reply credentials and no writer restarts. I independently matched the X2 SHA-256 to the installed hash in the run log. [Writer listener code](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/core/state_writer.py:1170), [Diagnostic results](D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261212-20261211T225854Z/out/RESULTS.md:219)
- **NSS and Python startup.** The enforced X2 startup window contains two AF_UNIX stream creation denials. The isolated `grp` and `pwd` probes reproduced that denial pattern while returning successfully. The writer directly calls `grp.getgrnam` for `jarvis-stateread`. The `pwd` probe establishes the behavior of that lookup in isolation. The tripwire alerts on any matching logged UNIX-family denial, and A23 recorded 12 such alerts. A quiet explicit deny would affect what AppArmor emits. Any matching `DENIED` record that still reaches the classifier remains an alert. Using `-S` disables automatic `site` initialization and avoids granting the six site-related reads observed in the census. [NSS probes](D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261212-20261211T225854Z/out/RESULTS.md:250), [Writer startup code](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/core/state_writer.py:1206), [Tripwire classifier](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/state/jarvis-state-tripwire:73), [Python 3.12 `site` documentation](https://docs.python.org/3.12/library/site.html)
- **A18, A19, and A22.** The archived platform journal records `226/NAMESPACE` for the missing interlock directory after the kit provisioned `/srv/jarvis-repos`. ScopeGuard checks effective writability with `os.access`, so the read-only mount masks the A19a mode change. Its CLI blocker is generic. A19b stops the socket unit with `RemoveOnStop=yes`, and the client reports `SOCKET_PATH` during path validation. A19c shows `EACCES` through Python’s file API and `unable to open database file` through SQLite. Git records both state scripts as `100644`. A22 initially returned 126 and later passed both controls through Python with a live cgroup captured. The Stage 12 runbook already uses the corrected invocation. [ScopeGuard](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/security/scope_guard.py:303), [State client](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/core/state_client.py:250), [Runbook Stage 12](D:/jarvis-work/b6r1/final/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:1714), [Diagnostic results](D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261212-20261211T225854Z/out/RESULTS.md:351)
- **Kit and proof.** The r4 changes address real evidence gaps. Two still need tightening. The A19d hash filter can hide a changed WAL containing database writes, and formal Clone A omits `census.py` even though the updated A23 invokes it and tolerates census failure. The archived A23 census also shows three apport read denials after the intentional exec denial. I verified the guest-log archive SHA-256 against RESULT. The archive records the earlier rehearsal, with Decision 53 custody, as diagnostic evidence. [A19 kit](D:/jarvis-work/b6r1/vmproof/guest/g19-negatives.sh:46), [A23 kit](D:/jarvis-work/b6r1/vmproof/guest/g23-tripwire.sh:30), [Formal kit manifest](D:/jarvis-work/b6r1/vmproof/Invoke-B6R1-CloneA.ps1:66), [RESULT](D:/jarvis-work/b6r1/RESULT-a14-apparmor.md)

## CONDITIONS

**1. Disconnected listener paths.** Replace the §8.4 profile header, deployed profile header, and B-T22 expected header with:

```apparmor
profile jarvis-state flags=(enforce, attach_disconnected) {
```

Add this Stage 5c text to §8.4 and the runbook:

> `attach_disconnected` permits AppArmor to mediate the disconnected paths of the two inherited systemd listeners. Keep the writer’s existing namespace settings, socket ownership and modes, and listener FD and pathname validation. Independent review must assess disconnected-path aliasing against the exact candidate policy and record acceptance before formal proof.

**2. NSS.** Approve a product-code fix in `core/state_writer.py`. Add this text to the writer startup requirements in §3.10(2) and the Stage 5c runbook:

> The confined writer takes the daemon UID, store GID, and reader UID from the validated protocol-2 binding. It resolves `jarvis-stateread` once per startup from `/etc/group` and verifies that GID against the state directory. Require exactly one well-formed local entry for that name and a valid positive numeric GID. Missing, duplicate, malformed, or unreadable data refuses startup with exit 78 before SQLite opens. Keep the enrollment-time local-account and NSS consistency checks. The writer startup path must perform no NSS account or group lookup.

Use the existing `stateread_gid` test seam. The approved candidate carries **no UNIX-stream allow rule, quiet denial, or tripwire exception**. If the exact candidate still produces an NSS-like denial, identify its caller before declaring the fix complete. In §6 WP-E, replace “unix connect to a non-allowed path” with “any logged UNIX-socket denial” to match the classifier.

**3. Interpreter and read rules.** In §8.4, the deployed service, its fixture, the Stage 5c `DEPLOY-SYNC` block, and the synchronization assertion, use:

```ini
ExecStart=/usr/bin/python3 -I -B -S -c "import sys; sys.path.insert(0, '/srv/jarvis/app'); from core.state_writer import main; raise SystemExit(main())"
```

Apply these additions in the §8.4 list, deployed profile, and B-T22 expected list. Insert the first line immediately before `/usr/lib/python3.12/** r,`. Insert the final three immediately after `/etc/localtime r,` in the order shown.

```apparmor
  /usr/lib/python3.12/ r,
  /usr/share/zoneinfo/Etc/UTC r,
  /usr/lib/locale/locale-archive r,
  /usr/lib/x86_64-linux-gnu/gconv/gconv-modules.cache r,
```

Keep the existing B-T22 invariants and negative controls. The approved list excludes both system site directories, both `.pth` files, and both site-related `.pyc` files from X2.

**4. A18, A19a–c, and A22.**

| Finding | Disposition and exact replacement text |
|---|---|
| **F-A18** | **Deployment runbook and kit fix.** Add to §8.6 and Stage 9 before starting any unit that requires the directory, and mirror in §7.2 A18 and `g18`: “With HALT asserted, provision `/srv/jarvis-repos` as `jarvis:jarvis 0750` per Stage 9. If `/var/lib/jarvis-interlock` is absent, create it with `sudo install -d -o root -g root -m 0700 /var/lib/jarvis-interlock`. Require a real, non-symlink directory with `root:root 0700`. Stop setup on a mismatch and preserve any existing invocation record. Require each real unit to emit `JARVIS-HALT-REFUSAL` from `ExecStartPre` and return status 3. Capture that status before cleanup, then stop and reset any failed state. Require `ActiveState=inactive` and unit-file state `disabled` or `static` as applicable.” Retain the required `ReadWritePaths` entries. |
| **F-A19a** | **Contract and kit fix.** Replace A19(a) with “Record the original mode of `/srv/jarvis/state/jarvis_autonomy.db`, then set `o+w` under HALT. In the unchanged A17 confinement, verify that the file remains effectively nonwritable as `jarvis`. For the DAC negative control only, add `/srv/jarvis/state/jarvis_autonomy.db` to `ReadWritePaths` in a separate disposable A17 transient unit. As `jarvis`, verify effective writability without writing the file, require preflight to refuse with `scope_guard_os_enforced = False` and `scope guard is advisory`, and record the exact file in ScopeGuard’s `writable_governance_targets`. Restore and verify the original mode even on failure. Rerun the unchanged A17 and require its HALT-only result.” |
| **F-A19b** | **Contract and kit fix.** Replace A19(b) with “Stop `jarvis-state-writer.socket` and `jarvis-state-writer.service`. Require both socket entries to be absent and A17 preflight to refuse with a blocker containing `state writer unavailable: SOCKET_PATH`. Restart the socket unit and verify `PING` on both sockets.” |
| **F-A19c** | **Contract and kit fix.** Replace A19(c) with “For every existing state DB and the enrolled safety DB, as `jarvis`, require `open(path, 'r+')` to fail with `PermissionError` and `errno=EACCES`. Require `sqlite3.connect(path)` itself to fail with `sqlite3.OperationalError` and `SQLITE_CANTOPEN` (`unable to open database file` on the proof image). Check each path and each operation individually. A successful connection fails the control.” |
| **F-A22** | **Contract and kit fix.** In §8.8 use `sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg"` after stopping the socket and service. In §7.2 A22 say “Require a successful control-socket `PING` and capture the live, nonempty writer `ControlGroup` before stopping the socket and service. Run both verifier controls as root via `/usr/bin/python3 -I -B`, passing the tested unit and its captured cgroup. Require exit 0 for the positive control and exit 1 identifying the survivor for the negative control. Verify H0 in both cases.” Keep the Stage 12 runbook’s existing idle-cgroup handling. |

**5. Kit acceptance.** Subject to independent review of the exact shipped kit, apply these conditions:

- **`g18` and `g22`.** Apply item 4. Require the actual inactive state at A18. At A22, pass the interpreter, script path, unit, and cgroup as separate arguments.
- **`g19`.** Add to A19(d): “Require unchanged database, witness, and lock hashes. Record before and after WAL and SHM evidence. SHM churn and creation or removal of an empty WAL are admissible. A new or changed nonempty WAL must be shown to contain no new committed changes before the control passes.” Use the §3.1 cap. Send **196609 bytes** as the oversize control. If retained, check the padded 16385-byte sample separately as malformed.
- **`g20` and `g20bc`.** Add to A20 and A20c: “Require successful journal capture and absence of both `SWEEP_PASS` and `STATE-WRITER-SWEEP` in the applicable negative window.” Keep the exact A20b admission, refusal, and unchanged-heartbeat checks. Check the entries of the actual A20c `python -c` invocation and their ancestors, including the working directory represented by the empty entry.
- **`g23`.** Ship `census.py` in formal Clone A’s kit and fail the census check on missing, unreadable, or unparseable evidence. Replace the A23 probe description in §7.2 with “Run the confined throwaway probe with `/usr/bin/python3 -I -B -S`. Attempt `os.execv('/bin/true', ['true'])`. Catch only the expected `EACCES` at that call and emit `A23-EXPECTED-EACCES` for the kit to verify. Require the matching AppArmor exec denial and the journal alert `JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched)`.” Keep `--dry-run --assume-halt-absent --since-boot`, verify HALT and cursor nonmutation, and record every alert reason. If there is no live allowlisted `getattr` sample, identify E-T5 as the hermetic evidence.

**6. Proof gate.** Add this to the §8.4 retest paragraph and the §7.2 proof prerequisites:

> Before formal Clone A, run A14–A27 under enforce on a fresh, authorized disposable diagnostic clone using the exact integrated candidate and reviewed proof kit. Record candidate, installed profile, units, and kit hashes, the boot ID, audit-window bounds, and the raw records. Exercise two cold writer starts with PING on both sockets, SAFETY_STATUS, A15, and A16 on both sockets. Run A20b/A20c before A18 and A27 last. Require every applicable outcome, H0 throughout, and zero `jarvis-state` `DENIED` records across the captured windows except the single intentional A23 exec denial. Audit loss, suppression, or an invalid capture within those windows invalidates the pass. Record any separately bounded early-boot notices and preserve tripwire behavior. Keep the rehearsal labelled `DIAGNOSTIC - not proof evidence`. After independent review and the Windows and Linux full suites pass on the final tip, start formal Clone A at A0 with its own authorization, fresh enrollment, and the human owner-custodian’s dated off-host confirmation of that run’s `prepare.out` before commit. Keep HALT asserted through teardown.

## DISSENT/RISKS

AppArmor documents an aliasing risk for `attach_disconnected`. Approval is conditional on review of that risk for this writer’s exact confinement. The record establishes that X2 fixes listener adoption. The integrated `-S` unit, NSS change, and corrected kit still require live verification together. The early-boot audit-loss notice and the three extra A23 denials remain part of the first rehearsal’s record. Decision 53 covers that diagnostic’s custody. Formal Clone A requires its own human confirmation. [AppArmor profile reference](https://www.apparmor.net/man/4.0/apparmor.d/), [A23 diagnostic evidence](D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261212-20261211T225854Z/out/RESULTS.md:497)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed). No files changed.