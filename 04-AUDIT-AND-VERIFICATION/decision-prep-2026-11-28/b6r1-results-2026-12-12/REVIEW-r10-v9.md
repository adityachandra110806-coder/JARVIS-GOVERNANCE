# REVIEW r10 - v9-03-release.sh sweep-PID source (independent, read-only)

Date: 2026-12-12. Reviewer: Claude (Opus) subagent. Scope: D:\jarvis-work\b6r1\vmproof\guest\v9-03-release.sh
(current, 12743 B) against .bak-r8 (11946 B, original) and .bak-r10 (12906 B, r8 InvocationID version);
guest\lib.sh; pt\runB-final, pt\runB2, pt\runA-final verdicts; pt\v9pidtest (test.sh, snippet.sh, result.txt).
No VM touched.

## VERDICT: PASS (no blocking items)

## (1) Diff vs .bak-r8 and line endings - OK
- `fc /n .bak-r8 current` shows ONE changed block: old lines 86-87 (`swpid=$(systemctl show -p ExecMainPID ...)` +
  check text "(sweep ExecMainPID)") replaced by current lines 83-90: 4 comment lines, the swpid pipeline (87),
  the `case` guard (88), a RECORDED verdict (89), and the check text changed to "(sweep PID from its swept:true line)" (90).
  The check's regex body (line 91) is unchanged. Nothing else differs.
- Line endings: 0 CR bytes; first bytes `#!/` (no BOM). LF-only.
- snippet.sh in v9pidtest is byte-for-byte the same two lines as 87-88; the tested v9-03-release.sh copy is the same size (12743).

## (2) Can a wrong PID reach the writer-line match (false PASS)? - No realistic path
`jctl_since "$t5" -u jarvis-reconciliation-sweep.service` = `journalctl -o short-iso-precise --since @t5 -u UNIT`.
systemd's unit match (`add_matches_for_unit`) is an OR of:
  a. `_SYSTEMD_UNIT=UNIT` (trusted, from the sender's cgroup: only processes in the sweep unit's cgroup);
  b. `_PID=1` + `UNIT=UNIT` (PID 1's own messages; printed as `systemd[1]`, never `python[N]`);
  c. `_UID=0` + `OBJECT_SYSTEMD_UNIT=UNIT` (only root senders);
  d. `_UID=0` + coredump `MESSAGE_ID` + `COREDUMP_UNIT=UNIT` (systemd-coredump, root).
So a non-root process outside the sweep cgroup cannot put any line into the capture. In short output the
`[N]` is the trusted `_PID` (journald's `SYSLOG_PID` is only used when `_PID` is absent, which it never is for local
senders); only the `python` identifier text is sender-controlled.

For a false PASS, the single extracted PID must equal the writer line's `peer_pid`, which the writer takes from
SCM_CREDENTIALS of the connection that was admitted, and the same full line must also carry `peer_uid=999` and
`cgroup=0::/system.slice/jarvis-reconciliation-sweep.service` (the writer's own cgroup read of the peer). Any process satisfying that
is already inside the sweep unit as uid jarvis, and the swept:true line must come from it (or from another
member of the same cgroup that has the same PID). Mismatch cases (a child connects, the parent prints) give a wrong or two
distinct PIDs, so NONE or no match: FAIL (fail-closed). Only root can forge (b)/(c)/(d) lines, and root is outside
the threat model for this proof (root runs the kit).

Non-blocking hardening (recommended, not required): the second grep is unanchored, so it also scans the
message body. A `" python[N]: "` substring inside the sweep's own JSON (e.g. an error string in `results`) would
add a second PID and cause NONE (a false FAIL, never a false PASS). To read only the syslog prefix:
`grep -oE '^[^ ]+ [^ ]+ python3?\[[0-9]+\]: '` (format `TIMESTAMP HOST IDENT[PID]: MSG`; host `cleanbase` has no spaces).

## (3) set -euo pipefail - OK
- `swpid=$(A | B | C | sort -u || true)`: the `|| true` covers the whole pipeline inside the substitution, so a
  pipefail failure (no match: grep 1; missing file: grep 2, stderr suppressed) gives an empty result with status 0.
  The assignment status is 0, so set -e does not abort.
- `case` turns empty or multi-line (two PIDs joined by a newline matches `*[!0-9]*`) into NONE. LC_ALL=C (lib.sh) makes
  `[!0-9]` ASCII. swpid is digits-only or `NONE` before it is put into the `bash -c` regex (no injection).
- `$(systemctl show -p ExecMainPID ...)` at line 89 is inside a command's arguments, so its status is ignored. It is informational only.
- Proven live: v9pidtest/result.txt under `set -euo pipefail` sources the snippet for r1=5425, r2=5427, empty, two-PID,
  same-twice, and missing-file. Results: 5425, 5427, NONE, NONE, 5427, NONE. The real writer lines MATCH for both runs; empty gives NOMATCH.

## (4) Identical duplicate collapsing to one PID - acceptable
`sort -u` collapses two swept:true lines from the same PID into one. The writer-side check still requires exactly
one `^STATE-WRITER-SWEEP ` line (grep -c = 1) and a full-line match with that PID + uid + cgroup, so two accepted
passes cannot hide behind the collapse. Small wording difference: the comment (line 85-86) says "must hold exactly one
'"swept": true' line", but the code requires exactly one distinct PID. Optional: add a count check
(`[ "$(grep -cF '"swept": true' ...)" = 1 ]`) or change the comment. Not blocking.

## (5) Other post-exit systemd queries on the oneshot sweep unit (V9-5..V9-8)
Every `systemctl show` / state query in v9-03-release.sh:
| Line | Query | Unit | Effect | Risk |
|---|---|---|---|---|
| 40, 48 | `writer_pid` = `systemctl show -p MainPID --value` | jarvis-state-writer (long-running) | gating (V9-3-newpid) | none (unit active; passed in both runs) |
| 89 | `systemctl show -p ExecMainPID --value` | sweep (after exit) | RECORDED text only | none (will print 0, harmless) |
| 159-160 | `systemctl show -p ExecStartPre` then `grep -q 'status=3'` | sweep, after a FAILED start under HALT | gating (V9-8-sweep) | low: a failed unit stays loaded (not GC'd, default CollectMode=inactive), so the ExecStartPre exec status is kept. The same pattern on the same real unit already PASSED in Run A (A20-real-unit, A18-...sweep...-status3, runA-final 01:32). |
No ExecMainPID/MainPID/InvocationID/ActiveState queries gate anything else in V9-5..V9-8. V9-6 uses the journal
(`jctl_since -u sweep -u writer`, OR of the two units) and heartbeat snapshots, not unit properties.
Nit: V9-8 uses `grep -q 'status=3'`, which is looser than A20's `status=3(/|[^0-9]|$)`. Could also match status=30..39. Not blocking.

## Residual risks for the formal re-run (not caused by this fix, not blocking)
- V9-6, V9-7 and V9-8 have NEVER run on a real clone: both formal runs stopped at V9-5 (stop_now line 111).
  ERR_SWEEP_RATE (V9-6-rate) depends on the writer's rate window being longer than about 3-5 s between the V9-5 and V9-6 starts,
  then ERR_SWEEP_PEER (shell + raw), then F108_NOT_AVAILABLE_IN_R1 / ledger null / audit unchanged (V9-7). Any of these
  could still fail on first real exposure. That would not be a regression from r10.
- Start-limit: 3 starts of the sweep unit (V9-5, V9-6, V9-8) are below the default StartLimitBurst=5 per 10 s. OK.
- Make sure the host driver stages the NEW guest\v9-03-release.sh into the clone (the kit copies in runs\...\kit are the old ones).
  Record its sha256 in the run.

## Blocking list
None.

File: D:\jarvis-work\b6r1\REVIEW-r10-v9.md - VERDICT: PASS
