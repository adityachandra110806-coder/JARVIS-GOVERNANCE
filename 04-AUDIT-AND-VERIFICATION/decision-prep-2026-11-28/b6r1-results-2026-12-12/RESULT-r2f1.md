# RESULT r2f1: R2-F1 runbook text fix (Stage 13 test 1 waits for the alert handler terminal record)

Date: 2026-12-14. Worktree D:\jarvis-work\b6r1\final, branch b6r1/integration-final.
Commit: **ec4c62f8a0eff0e87e1cd701a11c87fa2c227b1e** (parent 1573d9c). NOT pushed.
Only file changed: 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md (+47/-1). No code, tests, protected files or CLAUDE.md touched.
REPLACE_WITH_REVIEWED_SHA256 placeholders: 4 before, 4 after (untouched). The file is LF with no BOM and the committed blob has no CR.

## What changed

1. In the Test 1 bash block, a new step comes immediately after `systemctl start` and before the evidence captures and `systemctl stop`. It runs only in the il=yes path and only if the start failed. It follows REVIEW-interlock-code r2 R2-F1 steps 1-4:
   - It reads `systemctl show -p InvocationID --value jarvis-platform.service` and requires 32 lowercase hex characters.
   - It polls (bound 300 s, 1 s interval) `journalctl -u jarvis-halt-alert@jarvis-platform.service.service --after-cursor="$cursor" -o cat` (plus `--no-pager -q`).
   - It stops polling when exactly one line equals `JARVIS-INTERLOCK-TERMINAL mode=alert unit=jarvis-platform.service invocation=$inv_id class=REFUSED_START rc=0` (whole-line fixed match) and the instance ActiveState is inactive or failed.
   - It FAILs on timeout.
   - On every poll it FAILs on any `JARVIS-INTERLOCK-INCIDENT` in the platform or alert-instance journal after the cursor, and on any `^STATE-WRITER-TRIP ` line in the jarvis-state-writer.service journal after the cursor.
   - It also FAILs if the alert journal holds more than one TERMINAL line in total (the "unique handler terminal record" of ruling r1 C6).
   - The stop, the after snapshot, the compare and reset-failed are reached only after this step passes.
2. A sentence was added to the prose paragraph below the block saying the block now performs this wait and these checks.

The line format was confirmed from the source at 1573d9c, not guessed:
- deploy/cp0708/jarvis-death-check:1475 has `journal(f"JARVIS-INTERLOCK-TERMINAL mode={mode or '-'} unit={UNIT} invocation={state['invocation']} class={state['class']} rc={rc}")`.
- UNIT = "jarvis-platform.service" (line 50), and EXIT_OK = 0 (line 122).
- In alert mode, invocation = MONITOR_INVOCATION_ID (line 1327), and the class is REFUSED_START with EXIT_OK on the journal-only refusal path (lines 1360-1365).
- journal() prints to stderr, so with `-o cat` the MESSAGE is the bare line.
- The writer emits `STATE-WRITER-TRIP peer_uid=...` (core/state_writer.py:741).
- The alert instance name comes from the drop-in `OnFailure=jarvis-halt-alert@%n.service`.

## Deviations from the reviewer's literal wording (please confirm)

- **Variable name.** The reviewer wrote `inv=$(systemctl show ...)`, but the block already uses `inv` for the inventory path prefix (`inv=/root/jarvis-il/test1-<ts>`, used later as `"$inv-after.json"`). Reusing it would break the after snapshot and the compare, so the invocation ID is stored in `inv_id`. The command itself is the reviewer's, with `sudo` as everywhere else in the block.
- **Start-success guard.** The wait runs only when `start_rc` is nonzero. If start unexpectedly succeeds, no handler will run, so waiting 300 s with the daemon up would be wrong. The existing flow then stops the unit and the existing check fails with "systemctl start unexpectedly succeeded".
- **Failure handling.** On a wait failure the block exits at once, without stop or reset-failed. This is what the task asked ("only after that line is seen may it run stop..."). It leaves the unit failed with HALT asserted, which matches the runbook's "On any failure, stop with HALT in place".
- **Incident scope.** The INCIDENT check covers the jarvis-platform.service and alert-instance journals (where jarvis-death-check runs as post-stop and alert), not the whole system journal. That avoids matching unrelated text. TI does the same (alert + platform).

## Checks

- **bash -n:** I extracted the full new block to D:\jarvis-work\b6r1\r2f1\test1-block.sh. WSL2 cannot start on this host (HCS_E_HYPERV_NOT_INSTALLED), so I ran C:\Program Files\Git\bin\bash.exe (GNU bash 5.2.37) directly from PowerShell: `bash -n` rc=0. Negative control (D:\jarvis-work\b6r1\r2f1\bad.sh, deliberately broken): rc=2.
- **Functional smoke test** of the new wait step, with stubbed sudo/systemctl/journalctl (D:\jarvis-work\b6r1\r2f1\smoke.sh, bound shortened to 3 s in the scratch copy only):
  - correct line + inactive: passes;
  - correct line + active: timeout FAIL;
  - wrong invocation: timeout FAIL;
  - INCIDENT line: FAIL;
  - STATE-WRITER-TRIP line: FAIL;
  - second TERMINAL line (CHECK_ERROR): FAIL.
- **Tests** (from 01-CORE-ENGINE, `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\r2f1\pt`) on every test file that reads the runbook: test_deploy_runbook_sync.py, test_dev_requirements_parity.py, platform/deploy/test_wsl_deploy_w8_w9.py, platform/tools1/test_containment_linux_p4.py, platform/deploy/test_enforcement_check_fix.py, deploy_nightshift/test_nightshift_host_scripts.py, platform/ambient/test_ambient_p3.py, platform/workspace/test_approved_repos_s4.py, test_cp0708_interlock_v2_integration.py. Result: **207 passed, 15 skipped**. The full suite was not run.

## Not settled

- No live run. The block has not run on Linux/systemd 255.
- Not verified on a host:
  - that journalctl exits 0 when there are no entries after the cursor, for example in an empty writer journal (the existing block and TI already depend on this);
  - that the alert instance reaches inactive or failed within 300 s;
  - that the failed platform unit keeps its InvocationID until the handler queries it (the reviewer's "UNVERIFIED on a host"; TI covers it).
- The V9-3 kit needs the same wait (reviewer R2-F1 last line). That is kit scope and was not touched here.

## Old text (HEAD~1 = 1573d9c)

````
**Test 1 procedure (approved Stage 15 only).** Run this after the Stage 12
inhibit is released, with HALT still asserted. A failed start is expected,
and without the Stage 9i interlock `Restart=on-failure` can queue a retry (whether
`RestartPreventExitStatus` covers the `ExecStartPre` exit 3 is UNVERIFIED,
see Stage 9). Stop the unit immediately and
check its state and jobs while HALT is still asserted:

```bash
( set -uo pipefail   # no -e: every step below checks its own result
fail() { echo "FAIL: $*" >&2; exit 1; }
sudo test -f /etc/jarvis/HALT || fail "HALT is not asserted"
# Journal position before this attempt, so older attempts cannot count.
cursor=$(sudo journalctl -n 0 --show-cursor --no-pager | sed -n 's/^-- cursor: //p') ||
  fail "journal cursor query failed"
[ -n "$cursor" ] || fail "no journal cursor"
# Stage 9i interlock installed: record and marker inventory before the attempt (COUNCIL-b6r1-interlock-v2-r2 Condition 2).
il=no
dropins=$(sudo systemctl show -p DropInPaths --value jarvis-platform.service) || fail "drop-in query failed"
case "$dropins" in *10-cp0708-interlock.conf*) il=yes ;; esac
inv=/root/jarvis-il/test1-$(date -u +%Y%m%dT%H%M%SZ)
if [ "$il" = yes ]; then
  sudo /usr/bin/python3 -I -B /root/jarvis-il/inventory.py snap "$inv-before.json" || fail "inventory capture before"
fi
start_rc=0
sudo systemctl start jarvis-platform.service || start_rc=$?
# Capture this attempt's evidence BEFORE stopping (stop can unload the result).
# The stop below is attempted even if a capture fails.
unit_rc=0
sudo systemctl show -p ExecStartPre,NRestarts jarvis-platform.service > /tmp/jarvis-test1-unit.txt || unit_rc=$?
journal_rc=0
sudo journalctl -u jarvis-platform.service --after-cursor="$cursor" --no-pager -o json \
  > /tmp/jarvis-test1-journal.json || journal_rc=$?
stop_rc=0
sudo systemctl stop jarvis-platform.service || stop_rc=$?
[ "$unit_rc" -eq 0 ] || fail "unit evidence capture failed"
[ "$journal_rc" -eq 0 ] || fail "journal evidence capture failed"
[ "$stop_rc" -eq 0 ] || fail "systemctl stop failed"
[ "$start_rc" -ne 0 ] || fail "systemctl start unexpectedly succeeded"
# The HALT marker and an ExecStartPre normal exit with status 3 must share one invocation.
python3 - /tmp/jarvis-test1-journal.json <<'PY' || fail "no status-3 ExecStartPre exit tied to the HALT marker"
import json, sys
marker, exits = set(), set()
for line in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(line)
    msg = e.get("MESSAGE")
    if isinstance(msg, str) and "JARVIS-HALT-REFUSAL" in msg and e.get("_SYSTEMD_INVOCATION_ID"):
        marker.add(e["_SYSTEMD_INVOCATION_ID"])
    if (e.get("EXIT_CODE") == "exited" and e.get("EXIT_STATUS") == "3"
            and e.get("COMMAND") == "ExecStartPre" and e.get("INVOCATION_ID")):
        exits.add(e["INVOCATION_ID"])
sys.exit(0 if marker & exits else 1)
PY
jobs=$(sudo systemctl list-jobs --no-legend --no-pager --full jarvis-platform.service) ||
  fail "systemctl list-jobs failed"
[ -z "$jobs" ] || fail "a job for jarvis-platform.service is still queued: $jobs"
# With the Stage 9i interlock installed (Restart=no) the refused start leaves the unit failed and no
# retry is queued. HALT precedence: no interlock precommand ran for this attempt. Then clear only the
# failed state (records and flags are untouched).
case "$il" in yes)
  if grep -q 'JARVIS-RESTART-BLOCK-REFUSAL' /tmp/jarvis-test1-journal.json; then
    fail "an interlock precommand ran although HALT was asserted"
  fi
  sudo /usr/bin/python3 -I -B /root/jarvis-il/inventory.py snap "$inv-after.json" || fail "inventory capture after"
  sudo /usr/bin/python3 -I -B /root/jarvis-il/inventory.py compare "$inv-before.json" "$inv-after.json" ||
    fail "record or marker inventory changed or not observable (Condition 2)"
  sudo systemctl reset-failed jarvis-platform.service || fail "reset-failed failed" ;;
esac
active=$(sudo systemctl show -p ActiveState --value jarvis-platform.service) || fail "state query failed"
sub=$(sudo systemctl show -p SubState --value jarvis-platform.service) || fail "state query failed"
[ "$active" = inactive ] || fail "ActiveState=$active"
[ "$sub" = dead ] || fail "SubState=$sub"
sudo test -f /etc/jarvis/HALT || fail "HALT disappeared"
echo "PASS: test 1"
)
```

The block itself asserts the refusal evidence for this attempt only: after
the recorded journal cursor, a `JARVIS-HALT-REFUSAL` line and a manager entry
with `EXIT_CODE=exited`, `EXIT_STATUS=3` and `COMMAND=ExecStartPre` for the
same invocation ID (a normal exit with status 3, not signal 3). It
then asserts a successful, empty job query, `ActiveState=inactive`,
`SubState=dead`, and HALT still present, and prints `PASS: test 1`. Keep the
two `/tmp/jarvis-test1-*` captures with the validation record and record
`NRestarts`. A generic start failure is not refusal evidence. On any failure,
stop with HALT in place. Proceed to HALT release only after this block passes.

With the Stage 9i interlock installed, test 1 is also the Stage 13 / 15 check of HALT
precedence on the production unit: the block above additionally requires that no
`JARVIS-RESTART-BLOCK-REFUSAL` line was logged for the attempt. Also require, from the
same captures and `journalctl -u 'jarvis-halt-alert@*' --after-cursor="$cursor"`, exactly
one journal-only refusal record (`REFUSED_START`) of the failure handler for the same
invocation, no death-check admission, no new writer `STATE-WRITER-TRIP` line, and both flags
unchanged (as the reviewed A27i-1 kit check does). The block judges the record and marker
inventory by the Stage 9i inventory tool (COUNCIL-b6r1-interlock-v2-r2 Condition 2); keep both captures and the
printed lock census with the validation record.
````

## New text (ec4c62f)

````
**Test 1 procedure (approved Stage 15 only).** Run this after the Stage 12
inhibit is released, with HALT still asserted. A failed start is expected,
and without the Stage 9i interlock `Restart=on-failure` can queue a retry (whether
`RestartPreventExitStatus` covers the `ExecStartPre` exit 3 is UNVERIFIED,
see Stage 9). Stop the unit immediately and
check its state and jobs while HALT is still asserted:

```bash
( set -uo pipefail   # no -e: every step below checks its own result
fail() { echo "FAIL: $*" >&2; exit 1; }
sudo test -f /etc/jarvis/HALT || fail "HALT is not asserted"
# Journal position before this attempt, so older attempts cannot count.
cursor=$(sudo journalctl -n 0 --show-cursor --no-pager | sed -n 's/^-- cursor: //p') ||
  fail "journal cursor query failed"
[ -n "$cursor" ] || fail "no journal cursor"
# Stage 9i interlock installed: record and marker inventory before the attempt (COUNCIL-b6r1-interlock-v2-r2 Condition 2).
il=no
dropins=$(sudo systemctl show -p DropInPaths --value jarvis-platform.service) || fail "drop-in query failed"
case "$dropins" in *10-cp0708-interlock.conf*) il=yes ;; esac
inv=/root/jarvis-il/test1-$(date -u +%Y%m%dT%H%M%SZ)
if [ "$il" = yes ]; then
  sudo /usr/bin/python3 -I -B /root/jarvis-il/inventory.py snap "$inv-before.json" || fail "inventory capture before"
fi
start_rc=0
sudo systemctl start jarvis-platform.service || start_rc=$?
# Stage 9i interlock installed: before stop, the "after" inventory and reset-failed, wait (bound 300 s,
# 1 s interval) for the failure handler jarvis-halt-alert@jarvis-platform.service.service to finish
# with its terminal record for THIS failed invocation (R2-F1; COUNCIL-b6r1-interlock-v2-r1 Condition 6,
# "unique handler terminal record"). reset-failed can unload the invocation the handler still reads.
# Fail on timeout, on any JARVIS-INTERLOCK-INCIDENT and on any new STATE-WRITER-TRIP since the cursor.
# ($inv already holds the inventory path prefix, so the invocation ID is $inv_id.)
if [ "$il" = yes ] && [ "$start_rc" -ne 0 ]; then
  alert_unit=jarvis-halt-alert@jarvis-platform.service.service
  inv_id=$(sudo systemctl show -p InvocationID --value jarvis-platform.service) ||
    fail "InvocationID query failed"
  printf '%s\n' "$inv_id" | grep -Eqx '[0-9a-f]{32}' ||
    fail "no InvocationID for the failed start: '$inv_id'"
  want="JARVIS-INTERLOCK-TERMINAL mode=alert unit=jarvis-platform.service invocation=$inv_id class=REFUSED_START rc=0"
  deadline=$(( $(date +%s) + 300 ))
  while :; do
    alert_log=$(sudo journalctl -u "$alert_unit" --after-cursor="$cursor" --no-pager -q -o cat) ||
      fail "alert handler journal query failed"
    il_log=$(sudo journalctl -u jarvis-platform.service -u "$alert_unit" --after-cursor="$cursor" \
      --no-pager -q -o cat) || fail "interlock journal query failed"
    if printf '%s\n' "$il_log" | grep -q 'JARVIS-INTERLOCK-INCIDENT'; then
      fail "an interlock incident was logged: $(printf '%s\n' "$il_log" | grep 'JARVIS-INTERLOCK-INCIDENT')"
    fi
    writer_log=$(sudo journalctl -u jarvis-state-writer.service --after-cursor="$cursor" \
      --no-pager -q -o cat) || fail "writer journal query failed"
    if printf '%s\n' "$writer_log" | grep -q '^STATE-WRITER-TRIP '; then
      fail "a new STATE-WRITER-TRIP was logged since the test started"
    fi
    found=$(printf '%s\n' "$alert_log" | grep -cxF -- "$want")
    [ "$found" -le 1 ] || fail "more than one handler terminal record for invocation $inv_id"
    alert_state=$(sudo systemctl show -p ActiveState --value "$alert_unit") ||
      fail "alert handler state query failed"
    if [ "$found" -eq 1 ]; then
      case "$alert_state" in inactive|failed) break ;; esac
    fi
    [ "$(date +%s)" -lt "$deadline" ] ||
      fail "timeout (300 s) waiting for '$want' with the handler inactive or failed (ActiveState=$alert_state)"
    sleep 1
  done
  terminals=$(printf '%s\n' "$alert_log" | grep -c '^JARVIS-INTERLOCK-TERMINAL ')
  [ "$terminals" -eq 1 ] || fail "expected exactly one handler terminal record, found $terminals"
  echo "handler terminal record: $want"
fi
# Capture this attempt's evidence BEFORE stopping (stop can unload the result).
# The stop below is attempted even if a capture fails.
unit_rc=0
sudo systemctl show -p ExecStartPre,NRestarts jarvis-platform.service > /tmp/jarvis-test1-unit.txt || unit_rc=$?
journal_rc=0
sudo journalctl -u jarvis-platform.service --after-cursor="$cursor" --no-pager -o json \
  > /tmp/jarvis-test1-journal.json || journal_rc=$?
stop_rc=0
sudo systemctl stop jarvis-platform.service || stop_rc=$?
[ "$unit_rc" -eq 0 ] || fail "unit evidence capture failed"
[ "$journal_rc" -eq 0 ] || fail "journal evidence capture failed"
[ "$stop_rc" -eq 0 ] || fail "systemctl stop failed"
[ "$start_rc" -ne 0 ] || fail "systemctl start unexpectedly succeeded"
# The HALT marker and an ExecStartPre normal exit with status 3 must share one invocation.
python3 - /tmp/jarvis-test1-journal.json <<'PY' || fail "no status-3 ExecStartPre exit tied to the HALT marker"
import json, sys
marker, exits = set(), set()
for line in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(line)
    msg = e.get("MESSAGE")
    if isinstance(msg, str) and "JARVIS-HALT-REFUSAL" in msg and e.get("_SYSTEMD_INVOCATION_ID"):
        marker.add(e["_SYSTEMD_INVOCATION_ID"])
    if (e.get("EXIT_CODE") == "exited" and e.get("EXIT_STATUS") == "3"
            and e.get("COMMAND") == "ExecStartPre" and e.get("INVOCATION_ID")):
        exits.add(e["INVOCATION_ID"])
sys.exit(0 if marker & exits else 1)
PY
jobs=$(sudo systemctl list-jobs --no-legend --no-pager --full jarvis-platform.service) ||
  fail "systemctl list-jobs failed"
[ -z "$jobs" ] || fail "a job for jarvis-platform.service is still queued: $jobs"
# With the Stage 9i interlock installed (Restart=no) the refused start leaves the unit failed and no
# retry is queued. HALT precedence: no interlock precommand ran for this attempt. Then clear only the
# failed state (records and flags are untouched).
case "$il" in yes)
  if grep -q 'JARVIS-RESTART-BLOCK-REFUSAL' /tmp/jarvis-test1-journal.json; then
    fail "an interlock precommand ran although HALT was asserted"
  fi
  sudo /usr/bin/python3 -I -B /root/jarvis-il/inventory.py snap "$inv-after.json" || fail "inventory capture after"
  sudo /usr/bin/python3 -I -B /root/jarvis-il/inventory.py compare "$inv-before.json" "$inv-after.json" ||
    fail "record or marker inventory changed or not observable (Condition 2)"
  sudo systemctl reset-failed jarvis-platform.service || fail "reset-failed failed" ;;
esac
active=$(sudo systemctl show -p ActiveState --value jarvis-platform.service) || fail "state query failed"
sub=$(sudo systemctl show -p SubState --value jarvis-platform.service) || fail "state query failed"
[ "$active" = inactive ] || fail "ActiveState=$active"
[ "$sub" = dead ] || fail "SubState=$sub"
sudo test -f /etc/jarvis/HALT || fail "HALT disappeared"
echo "PASS: test 1"
)
```

The block itself asserts the refusal evidence for this attempt only: after
the recorded journal cursor, a `JARVIS-HALT-REFUSAL` line and a manager entry
with `EXIT_CODE=exited`, `EXIT_STATUS=3` and `COMMAND=ExecStartPre` for the
same invocation ID (a normal exit with status 3, not signal 3). It
then asserts a successful, empty job query, `ActiveState=inactive`,
`SubState=dead`, and HALT still present, and prints `PASS: test 1`. Keep the
two `/tmp/jarvis-test1-*` captures with the validation record and record
`NRestarts`. A generic start failure is not refusal evidence. On any failure,
stop with HALT in place. Proceed to HALT release only after this block passes.

With the Stage 9i interlock installed, test 1 is also the Stage 13 / 15 check of HALT
precedence on the production unit: the block above additionally requires that no
`JARVIS-RESTART-BLOCK-REFUSAL` line was logged for the attempt. Also require, from the
same captures and `journalctl -u 'jarvis-halt-alert@*' --after-cursor="$cursor"`, exactly
one journal-only refusal record (`REFUSED_START`) of the failure handler for the same
invocation, no death-check admission, no new writer `STATE-WRITER-TRIP` line, and both flags
unchanged (as the reviewed A27i-1 kit check does). The block waits (bound 300 s) for that
handler terminal record, `JARVIS-INTERLOCK-TERMINAL mode=alert unit=jarvis-platform.service
invocation=<InvocationID> class=REFUSED_START rc=0`, with the handler inactive or failed, before
`systemctl stop`, the "after" inventory and `reset-failed`; it fails on timeout, on any
`JARVIS-INTERLOCK-INCIDENT` and on any new `STATE-WRITER-TRIP` since the cursor (R2-F1). The block judges the record and marker
inventory by the Stage 9i inventory tool (COUNCIL-b6r1-interlock-v2-r2 Condition 2); keep both captures and the
printed lock census with the validation record.
````

---

## r2 - review r3 fixes (2026-12-14)

Commit: **b4a6f08af9bd7c2a1145150eada0e3e8dd63958e** (parent ec4c62f, a new commit, not an amend). NOT pushed.
Only file changed: 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md (+19/-10). LF with no BOM; 4 REPLACE_WITH_REVIEWED_SHA256 placeholders, unchanged.

### Applied

- **F1 (blocking).** The INCIDENT and STATE-WRITER-TRIP checks in the wait loop now use the reviewer's exact `case` text, including its two comment lines, in place of `printf | grep -q`.
  - Sweep of the R2-F1 block: the only other `| grep -q` was the InvocationID shape check (`printf | grep -Eqx '[0-9a-f]{32}'`). It is now `case "$inv_id" in *[!0-9a-f]*|'') fail ;; esac` plus `[ "${#inv_id}" -eq 32 ]`. It had been fail-closed, but I converted it for consistency.
  - The remaining greps in the block do not stop early: `grep -cxF` and `grep -c` read to EOF. The incident detail in the fail message uses a here-string with no pipe. The pre-existing `grep -q ... /tmp/jarvis-test1-journal.json` reads a file, not a pipe.
- **N1.** The wait loop also fails on any `JARVIS-INTERLOCK-ADMITTED` or `JARVIS-INTERLOCK-ADMISSION-FLAG` line in the platform and alert-instance journals after the cursor. This covers everything in the /tmp journal capture and more. The check is a `case` pattern.
  - Formats confirmed in deploy/cp0708/jarvis-death-check at 1573d9c: `JARVIS-INTERLOCK-ADMITTED unit=... invocation=... boot=... previous=...` (:1218) and `JARVIS-INTERLOCK-ADMISSION-FLAG phase=... unit=... invocation=... flag=...` (:1138).
  - The block's header comment and the prose paragraph now mention the admission lines.
- **N2.** Added the reviewer's sentence, verbatim, to the prose under the block: "On a wait failure do not run stop or reset-failed; leave the unit failed with HALT asserted for HP recovery to archive."

### Other `| grep -q` in the runbook (listed, NOT changed)

- **Stage 9i, lines 1722-1723** (block under `set -euo pipefail` from line 1538): `printf '%s\n' "$post" | grep -q -- '--post-stop' || fail ...` and `printf '%s\n' "$post" | grep -q 'flags=privileged' || fail ...`. A SIGPIPE here makes the `||` fire, so the result is a false FAIL, never a false pass. The input is a single ExecStopPostEx property value, far below 64 KiB. Not exposed, but the same pattern.
- **Stage 2, line 184** (not an interlock block): `id -nG jarvis | tr ' ' '\n' | grep -qx jarvis-stateread || sudo usermod ...`. The input is tiny; a SIGPIPE would only re-run an idempotent usermod.

### Checks

- **`bash -n`:** I extracted the full new Test 1 block (runbook lines 2667-2781) to D:\jarvis-work\b6r1\r2f1\test1-block-r2.sh and ran Git bash 5.2.37 from PowerShell: rc 0. WSL2 is still unavailable.
- **Smoke test:** D:\jarvis-work\b6r1\r2f1\smoke-r2.sh, the extracted wait step with stubbed sudo, bound 3 s in the scratch copy. The 300 KB logs are generated inside bash.

| Case | Result |
|---|---|
| pass | LOOP-OK |
| still-active | FAIL (timeout) |
| wrong-invocation | FAIL (timeout) |
| incident | FAIL |
| writer-trip | FAIL |
| two-terminals | FAIL |
| big-incident-first (300 KB) | FAIL (was a false pass before F1) |
| big-trip-first (300 KB) | FAIL (was a false pass before F1) |
| big-trip-later (300 KB, TRIP at a later line start) | FAIL |
| trip-not-col0 | LOOP-OK (ignored, correct) |
| admitted | FAIL |
| admission-flag | FAIL |
| big-pass (300 KB of benign platform and writer log) | LOOP-OK |
| uppercase InvocationID | FAIL |
| short InvocationID | FAIL |

- **Tests:** the same 9 runbook-reading files from 01-CORE-ENGINE, with basetemp D:\jarvis-work\b6r1\r2f1\pt: **207 passed, 15 skipped**. The full suite was not run.

### Still not settled

- No live run on Linux/systemd. The r3 N3 residual risks stand: journalctl rc for an empty `--after-cursor` result, the failed unit keeping its InvocationID, and the handler finishing within 300 s.
- The V9-3 kit wait should avoid the same pattern (kit scope, not touched).

### r2 diff (ec4c62f..b4a6f08)

````
diff --git a/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md b/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md
index ad440ad..6ae4713 100644
--- a/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md
+++ b/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md
@@ -2686,5 +2686,6 @@ sudo systemctl start jarvis-platform.service || start_rc=$?
 # with its terminal record for THIS failed invocation (R2-F1; COUNCIL-b6r1-interlock-v2-r1 Condition 6,
 # "unique handler terminal record"). reset-failed can unload the invocation the handler still reads.
-# Fail on timeout, on any JARVIS-INTERLOCK-INCIDENT and on any new STATE-WRITER-TRIP since the cursor.
+# Fail on timeout, on any JARVIS-INTERLOCK-INCIDENT, on any death-check admission line and on any new
+# STATE-WRITER-TRIP since the cursor.
 # ($inv already holds the inventory path prefix, so the invocation ID is $inv_id.)
 if [ "$il" = yes ] && [ "$start_rc" -ne 0 ]; then
@@ -2692,6 +2693,6 @@ if [ "$il" = yes ] && [ "$start_rc" -ne 0 ]; then
   inv_id=$(sudo systemctl show -p InvocationID --value jarvis-platform.service) ||
     fail "InvocationID query failed"
-  printf '%s\n' "$inv_id" | grep -Eqx '[0-9a-f]{32}' ||
-    fail "no InvocationID for the failed start: '$inv_id'"
+  case "$inv_id" in *[!0-9a-f]*|'') fail "no InvocationID for the failed start: '$inv_id'" ;; esac
+  [ "${#inv_id}" -eq 32 ] || fail "no InvocationID for the failed start: '$inv_id'"
   want="JARVIS-INTERLOCK-TERMINAL mode=alert unit=jarvis-platform.service invocation=$inv_id class=REFUSED_START rc=0"
   deadline=$(( $(date +%s) + 300 ))
@@ -2701,12 +2702,18 @@ if [ "$il" = yes ] && [ "$start_rc" -ne 0 ]; then
     il_log=$(sudo journalctl -u jarvis-platform.service -u "$alert_unit" --after-cursor="$cursor" \
       --no-pager -q -o cat) || fail "interlock journal query failed"
-    if printf '%s\n' "$il_log" | grep -q 'JARVIS-INTERLOCK-INCIDENT'; then
-      fail "an interlock incident was logged: $(printf '%s\n' "$il_log" | grep 'JARVIS-INTERLOCK-INCIDENT')"
-    fi
+    # Shell pattern tests, not "printf | grep -q": with pipefail, grep -q exiting at the first match
+    # SIGPIPEs printf on a log over the pipe buffer and the pipeline status hides the match.
+    case "$il_log" in *JARVIS-INTERLOCK-INCIDENT*)
+      fail "an interlock incident was logged: $(grep 'JARVIS-INTERLOCK-INCIDENT' <<<"$il_log")" ;;
+    esac
+    # HALT precedence: no death-check admission may have run for this attempt.
+    case "$il_log" in *JARVIS-INTERLOCK-ADMITTED*|*JARVIS-INTERLOCK-ADMISSION-FLAG*)
+      fail "a death-check admission line was logged although HALT was asserted" ;;
+    esac
     writer_log=$(sudo journalctl -u jarvis-state-writer.service --after-cursor="$cursor" \
       --no-pager -q -o cat) || fail "writer journal query failed"
-    if printf '%s\n' "$writer_log" | grep -q '^STATE-WRITER-TRIP '; then
-      fail "a new STATE-WRITER-TRIP was logged since the test started"
-    fi
+    case $'\n'"$writer_log" in *$'\n''STATE-WRITER-TRIP '*)
+      fail "a new STATE-WRITER-TRIP was logged since the test started" ;;
+    esac
     found=$(printf '%s\n' "$alert_log" | grep -cxF -- "$want")
     [ "$found" -le 1 ] || fail "more than one handler terminal record for invocation $inv_id"
@@ -2795,5 +2802,7 @@ handler terminal record, `JARVIS-INTERLOCK-TERMINAL mode=alert unit=jarvis-platf
 invocation=<InvocationID> class=REFUSED_START rc=0`, with the handler inactive or failed, before
 `systemctl stop`, the "after" inventory and `reset-failed`; it fails on timeout, on any
-`JARVIS-INTERLOCK-INCIDENT` and on any new `STATE-WRITER-TRIP` since the cursor (R2-F1). The block judges the record and marker
+`JARVIS-INTERLOCK-INCIDENT`, on any `JARVIS-INTERLOCK-ADMITTED` or `JARVIS-INTERLOCK-ADMISSION-FLAG`
+line and on any new `STATE-WRITER-TRIP` since the cursor (R2-F1). On a wait failure do not run stop
+or reset-failed; leave the unit failed with HALT asserted for HP recovery to archive. The block judges the record and marker
 inventory by the Stage 9i inventory tool (COUNCIL-b6r1-interlock-v2-r2 Condition 2); keep both captures and the
 printed lock census with the validation record.

````