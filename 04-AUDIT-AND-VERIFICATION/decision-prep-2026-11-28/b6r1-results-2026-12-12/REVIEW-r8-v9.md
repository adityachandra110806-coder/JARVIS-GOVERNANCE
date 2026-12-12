# REVIEW r8: V9-5 sweep-PID fix (v9-03-release.sh)

Reviewer: independent Claude agent (Opus), read-only. Date: 2026-12-12. Nothing was changed apart from this file. No VMs were touched.

## Files and hashes (SHA-256)
- `D:\jarvis-work\b6r1\vmproof\guest\v9-03-release.sh` = `1c93f60dfe3f65904173cc6aeee2bf7e22fa181e06584cb5973ce00dc64a7a7d` (matches the expected 1c93f60d...a7a7d)
- `D:\jarvis-work\b6r1\vmproof\guest\v9-03-release.sh.bak-r8` = `c7d6801e39aeefc438ea9f9835f700f5cb48a86ee587cd0399128336056483b5`

## (1) Diff scope and encoding
`git diff --no-index` shows a single hunk (@@ -80,7 +80,13 @@). One line was removed: `swpid=$(systemctl show -p ExecMainPID ...)`. It was replaced by 3 comment lines, `swinv=`, `swpid=` (from journalctl JSON through python3 -I -B), a `case` guard, and a `verdict V9-5-sweep-pid RECORDED` line. Nothing else changed. The new file has no BOM and 0 CR bytes, so it is LF only. **OK.**

## (2) Correctness on Ubuntu 24.04 / systemd 255
- **InvocationID after a oneshot exits:** systemd keeps the unit's InvocationID after it goes inactive, until the next start or a GC of the unit. `systemctl show -p InvocationID` therefore returns the ID of the run that just finished. ExecMainPID reads 0 at that point, as run 20261212T013507Z showed. **OK.**
- **Trusted fields:** journald adds `_SYSTEMD_UNIT` and `_SYSTEMD_INVOCATION_ID` from the peer's cgroup. For stdout-stream entries it uses the stream's peer credentials, taken when the stream connected (before the process exits). `_PID` on a stream entry is the process that opened the stream: the forked main process, which then execs python. Children that inherit the fd log under that same stream `_PID`. **OK.**
- **pid-1 messages are excluded:** "Starting/Finished/Deactivated/Consumed" are logged by systemd[1] with `UNIT=` and `INVOCATION_ID=`, not the underscore fields. Their `_SYSTEMD_UNIT` is init.scope, so the match leaves them out. **OK.**
- **Other logging processes in the unit:** `final\01-CORE-ENGINE\deploy\systemd\jarvis-reconciliation-sweep.service` has one `ExecStartPre=/bin/sh -c 'if test -f /etc/jarvis/HALT; ...'`. It prints only when HALT is present. By V9-5, HALT has been released, so it prints nothing and adds no journal entry. `core/reconciliation_sweep.py` has no subprocess, fork, syslog or systemd.journal use (grep). If an ExecStartPre line or a second process ever did log, the set would hold more than one PID, the result would be NONE, and the check would FAIL. That is a false FAIL, never a false PASS. **OK.**
- **Journal flush race:** journalctl reads journal files that journald writes as it processes messages. The kit starts the unit, waits 1 s, and reads the sweep journal (line 72). V9-5-swept then needs the JSON `"swept": true` line, and that is the same python[PID] stdout entry the new code keys on. If V9-5-swept passed, the entry was already in the journal before the swpid query ran. The only leftover race is a lost entry, which gives NONE and a FAIL. That fails safe. A retry is optional and not blocking. If you want one, wrap the query in `for i in 1 2 3; do ...; [ "$swpid" != NONE ] && break; sleep 1; done`.
- **Quoting in the check (lines 90-91):** `$swpid` expands inside a single-quoted ERE inside a double-quoted `bash -c` string. Both possible values (all digits, or `NONE`) contain no quotes, no regex metacharacters and no whitespace. **OK.**
- **set -euo pipefail (lib.sh:9):** the `swpid=$( a | python || echo NONE )` form cannot abort. If journalctl or python fails, pipefail makes the pipeline fail and `|| echo NONE` runs. That can produce `"<pid>\nNONE"` or plain `NONE`. The `case ''|*[!0-9]*` guard turns any non-numeric or multi-line value into NONE, and the newline counts as a non-digit. `swinv=$(systemctl show ...)` could abort under `set -e` only if systemctl show itself failed. For a loaded unit it returns 0, and an abort would still hit the HALT-reasserting trap. If swinv is empty, the `_SYSTEMD_INVOCATION_ID=` match finds nothing, giving NONE and a FAIL. **OK.**

## (3) Can it produce a false PASS?
No. A PASS needs exactly one `STATE-WRITER-SWEEP` line, and that line must fully match (`-x`) `peer_pid=$swpid` and `cgroup=$SWEEP_CG`. A `NONE` value can never equal a numeric peer_pid. A numeric swpid comes only from journald's trusted `_PID` on entries whose trusted `_SYSTEMD_UNIT` is the sweep unit and whose `_SYSTEMD_INVOCATION_ID` is this run. So the writer's SO_PEERCRED pid is still tied to the sweep unit's own process, and the cgroup clause ties it a second time. The run evidence is consistent with this: `pt\runB-final\b6r1proof\V9-5-writer-journal.cat` has one line `peer_pid=5425 cgroup=0::/system.slice/jarvis-reconciliation-sweep.service`, and `journal-boot.txt` has the unit's own `python[5425]` swept:true JSON line between systemd[1] Starting and Finished. If a timer fire landed between the start and the query, InvocationID would move to the new run. The PID would then differ, or two SWEEP lines would appear in the window, and either way the check FAILs. **Safe.**

## (4) Contract wording
In `D:\jarvis-work\blockers\CONTRACT-B6-R1.md`, V9-5 (line 1512) requires `STATE-WRITER-SWEEP peer_uid=<jarvis> ... swept=true refused=- heartbeat_at=<t>` "for the SWEEP_PASS accepted from uid jarvis, cgroup /system.slice/jarvis-reconciliation-sweep.service". ExecMainPID and peer_pid are not mentioned anywhere in V9-5. (MainPID appears only for the writer in A15, A16 and V9-3.) The peer_pid binding is a stricter check that the kit adds on top of the contract. Changing where the PID comes from does not depart from the contract, so **no Council note is needed**. Recording it in the run notes is enough, and the RECORDED verdict line already does that.

## Non-blocking nits
- N1: the check evidence text on line 90 still says `(sweep ExecMainPID)`. Change it to `(sweep _PID, journal invocation)` so the verdicts.tsv wording is accurate. This is cosmetic only.
- N2: an optional 3x1 s retry on the swpid query, as described above.

## VERDICT: PASS
No blocking items.

Path: D:\jarvis-work\b6r1\REVIEW-r8-v9.md. Verdict: PASS (2 non-blocking nits).
