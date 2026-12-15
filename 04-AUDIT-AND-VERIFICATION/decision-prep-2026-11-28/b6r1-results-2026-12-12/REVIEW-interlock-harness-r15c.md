# REVIEW - interlock kit live harness r15c (independent, read-only)

Reviewer: independent Opus agent (not the author). Date: 2026-12-15. No kit file edited, no VM started.

## Scope and inputs (sha256 verified, match the r15c record)
- `D:\jarvis-work\scripts\interlockkit-1212\t-live.sh` cccbbc39...dfee243 (vs `.bak-r15c` 636501ee...811a13 = r15a, and `.bak-r15`)
- `D:\jarvis-work\scripts\Test-InterlockKit-1212.ps1` d1864d5b...0d692 (vs `.bak-r15c` 9057481d...6fe24f, and `.bak-r15`)
- Kit as sourced: `D:\jarvis-work\b6r1\vmproof\guest\lib.sh` 04670fe9..., `il-lib.sh` 8a310bdd... (r15a)
- Records: `D:\jarvis-work\b6r1\RESULT-interlock-kit.md` sections r15a, r15c
- Early live runs: `D:\jarvis-work\b6r1\pt\ilkit-early-1214\run1-r13harness\`, `run2-r14harness\` (result-live.txt)

## Verdict: PASS-WITH-FIXES

Two blocking findings, both in t-live.sh, both "a FAIL that does not reach `LIVE-DONE failed=N`". Both are
older than r15c (present at r15a), but r15c's stated goal is that LIVE-DONE tells the truth, and the live run
is the evidence, so they must be fixed before it. The r15c mechanics themselves (DEBUG trap, `|| true`, EXIT
trap, ABORT, T9 identity guard, T10 137) are correct; the PowerShell harness is correct and keeps the base VMs
protected.

## Trap behaviour tested (Git bash 5.x, scratch copy `C:\Users\DELL\AppData\Local\Temp\claude\s\577795292605\scratchpad\r15c\t1.sh`, same constructs incl. `set -euo pipefail` then `set +e`)
| Case | Result |
|---|---|
| `rc=0; wait "$p" \|\| rc=$?` on a SIGKILLed child, DEBUG trap active | rc=137; trap does not clobber `$?` |
| `false; echo $?` with DEBUG trap | 1 (status preserved) |
| function re-arms `set -e`, returns 3, called `f \|\| true` | continues; next command sees errexit off |
| function `set -e; false; ...` called `f \|\| true` | -e ignored inside (bash rule), continues |
| same function called unguarded | exits; EXIT trap prints ABORT path, `LIVE-DONE failed=1`, exit 1 |
| `( exit 5 )`, `$(exit 4)` | EXIT trap NOT run in subshells; runs once at the end |
| unbound variable (`set -u` from the script/lib) | exits; ABORT, failed=1 |
| `kill -TERM $$` | `exit 143` -> live_finish rc=143, ABORT, failed=1 |
| `exit 0` inside a function (LIVE_END=0) | ABORT, failed=1 (never PASS) |
| `echo x \| { read -r n; R FAIL ...; }` | prints `RESULT\|FAIL` but LIVEFAIL stays 0, `LIVE-DONE failed=0` (see B-1) |

DEBUG trap: not inherited by functions or subshells (no `set -T`), so it never changes a kit function's own
logic; `$!`, `wait`, traps unaffected. `trap - EXIT DEBUG` + `exit` inside live_finish: runs exactly once, exit
status = LIVEFAIL. LIVE-DONE failed=0 after an abort is impossible (LIVE_END is set only on the last line before
`exit`). Tar failure -> `RESULT|FAIL` + LIVEFAIL=1. Missing verdicts.tsv -> FAIL. Note the kit no longer toggles
errexit at all (il-lib.sh:9-10, lib.sh:37), so the DEBUG trap is defence in depth.

## Blocking findings

### B-1 t-live.sh:150 - a FAIL inside a pipeline subshell is not counted
`grep -o 'flags=privileged' ... | wc -l | { read -r n; [ "$n" = 3 ] && R PASS ... || R FAIL ...; }` runs `R` in
a pipeline subshell (no `lastpipe` in non-interactive bash), so `LIVEFAIL=1` is lost: the console shows
`RESULT|FAIL|flags=privileged count ...` and the run still ends `LIVE-DONE failed=0`, exit 0. Reproduced (table
above). It is the only `R` call inside a pipeline/subshell in t-live.sh.

Exact fix (replace line 150):
```bash
n=$(grep -o 'flags=privileged' "$OUT/T-standin.ex" | wc -l); [ "$n" = 3 ] && R PASS "ExecStartPreEx/ExecStopPostEx show flags=privileged for the 3 '+' commands" || R FAIL "flags=privileged count $n (expect 3)"
```

### B-2 t-live.sh - kit FAIL rows that no expect_* reads are invisible to failed=N (and to the console summary)
Kit functions record FAIL rows only via lib.sh `verdict` (verdicts.tsv + a `VERDICT|` line; they set lib.sh's
`FAILED`, not `LIVEFAIL`). A kit FAIL reaches `LIVE-DONE failed=N` only through `expect_clean` / `expect_fail` /
`cap_*`. Test-InterlockKit-1212.ps1:75 prints only `^(RESULT|INFO|LIVE-DONE)`, so an uncounted `VERDICT|...|FAIL`
is also off the console summary. Rows nobody reads:
- fx_case (t-live.sh:173-179) for F1, F2, F4, F5, F6: `<F>-window`, `<F>-capture` (only `cap_has` follows; F1's
  `cap_lacks ... ADMITTED` (185) PASSes on an empty/failed capture).
- `il_probe_on F2p fixture` (234): `F2p-probe-order`, `F2p-probe-exec` - no `expect_clean F2p`.
- T3 (187-198): `T3-probe-*`, `T3-window`, `T3-capture*` and every other T3 judge row - only `expect_fail` on two
  rows. A broken capture/probe makes those two rows FAIL too, so the failure-path "PASS" is then not evidence.
- T5 (205-213): `T5-window`, `T5-capture*`, other judge rows - same pattern.
- T6 (215-223): `T6-window`, `T6-wait`, `T6-capture` (prefix `T6-`, not `T6-yes`/`T6-no`).
- T9-mode / T9-replaced / T9-entry: only the one expected row is required; any other FAIL row of those compares is
  ignored.
The `|| true` added in r15c does not itself cause this (with errexit off the status was ignored before too), but the
r15c text "every kit call whose failure is a verdict row" is only true for verdicts.tsv, not for failed=N.

Both early live runs give the complete expected-FAIL set (`run1`/`run2` result-live.txt, every `VERDICT|*|FAIL`):
T3-wait, T3-handler-terminal, T4-capture, T5-wait, T5-invocations, T5-invocation-unique, T6-no-no-main-execution,
T9-mode-inv-lock:.lock, T9-entry-inv-entries:/var/lib/jarvis-interlock (+ T9-replaced-inv-lock:.lock, now expected
to FAIL; run2 also had the T8 flake rows, already counted by `expect_clean T8`).

Exact fix (insert immediately before t-live.sh:337 `STEP=evidence; LIVE_END=1`):
```bash
# r15c-review B-2: every kit FAIL row must be one of the expected failure-path rows (exact names)
STEP=fail-sweep
XF='^(T3-wait|T3-handler-terminal|T4-capture|T5-wait|T5-invocations|T5-invocation-unique|T6-no-no-main-execution|T9-mode-inv-lock:\.lock|T9-replaced-inv-lock:\.lock|T9-entry-inv-entries:/var/lib/jarvis-interlock)$'
if [ ! -s "$OUT/verdicts.tsv" ]; then R FAIL "fail-sweep: verdicts.tsv missing or empty"
else
  unexp=$(awk -F'\t' '$3 == "FAIL" {print $2}' "$OUT/verdicts.tsv" | grep -Ev "$XF" | sort -u | tr '\n' ' ')
  if [ -z "$unexp" ]; then R PASS "fail-sweep: no FAIL row outside the expected failure-path set"; else R FAIL "fail-sweep: unexpected FAIL rows: $unexp"; fi
fi
```
(If a later live run shows another legitimately-failing row in a failure-path case, it must be added to `XF` by
name with a recorded reason, never by prefix.)

## Non-blocking findings
- N-1 t-live.sh:30-46 - live_finish keeps the HUP/INT/TERM traps; a signal during the finally (e.g. during tar)
  runs `exit 14x` inside the EXIT trap and ends with no tar and no LIVE-DONE. Fail-visible (no LIVE-DONE, exit != 0),
  not masking. Optional: first line of live_finish `trap '' HUP INT TERM` (tar is bounded). An ssh disconnect may
  also SIGPIPE the echo lines. Director rule: missing `LIVE-DONE` or `live exit` != 0 = FAIL.
- N-2 t-live.sh:16-17,45 - the EXIT trap is installed after `source lib.sh/il-lib.sh` (it needs their functions), so
  a source-time failure (lib.sh:29 non-root, errexit during source) exits without LIVE-DONE. Same rule as N-1.
- N-3 t-live.sh:316 - `il_fault_attach` returns 0 whenever strace exists (it backgrounds strace then sleeps), so an
  attach failure goes to the then-branch, not the "attach failed" else-branch. Not masking: the target then
  publishes, rc10=0 -> `T10 ... (expect 137)` FAIL, fault-log judge and claim check FAIL.
- N-4 t-live.sh:319 - `wait "$tp"` is unbounded; il_release_lock always kills+reaps the holder, so the target
  cannot spin forever in practice. The .ps1 ssh call (line 73) has no timeout either; a guest hang would hold the
  clone up until the operator intervenes (the finally still powers it off and deletes it).
- N-5 t-live.sh:331-335 - T11 judges `STEPGROUP|gd-stoporder|OK` only; rc11 is printed, not required. lib.sh
  `finish` prints OK iff it exits 0, so consistent; optional `[ "$rc11" = 0 ] &&` in the PASS condition.
- N-6 lib.sh:9 leaves `pipefail` on in t-live.sh (only `-e` is undone). Pipelines deciding a row (49 `... | grep -q .`,
  326 `ls | grep -q`) could in theory see SIGPIPE on the writer and FAIL spuriously. Fail-closed, not masking.
- N-7 `expect_clean`/`step_rows` match by prefix (`index($2, p) == 1`): `expect_clean T1` would also read T10/T11
  rows if the order ever changed. Correct as ordered today.
- N-8 kit, out of r15c scope: `il_fault_judge` (il-lib.sh:658-666) writes no FAIL row when ilj.py exits non-zero
  but printed CHECK lines (only n=0 FAILs); `il_judge` (192) does FAIL on rc != 0. The fault-log CHECK rows still
  carry the verdict; consider aligning.

## T9 judging (t-live.sh:266-293) - correct
`.lock` is chmod 0600 and inventoried (T9d); `i9a=stat %d:%i`; the replacement is created (umask 077 -> root 0600,
same custody) while `.lock` exists and `mv -f -T` renames it over, so the inode must differ; `i9b` after. The rule
is judged only if both are non-empty, differ, and `.lock.t9new` is gone; otherwise a distinct
`RESULT|FAIL|T9-replaced: stimulus did not change identity` - never a PASS. Creation or mv failure lands in that FAIL
branch. Only identity differs between T9d and T9e, so the expected `T9-replaced-inv-lock:.lock` FAIL isolates the
identity rule. The OPEN Council item (inode reuse blind spot of the rule) is correctly left open.

## T10 (t-live.sh:294-328) - correct
137 is required (`[ "$rc10" = 137 ] && R PASS || R FAIL`), and judging continues regardless: il_fault_judge +
`expect_clean T10` + no-record/claim-preserved check. The else branch detaches strace, releases the lock, kills and
reaps the target; `tp=` is cleared after, and live_finish kill -9s a live target only on abort.

## Test-InterlockKit-1212.ps1 - correct
- `-Commit` mandatory, `^[0-9a-f]{40}$` (no branch-tip default; the r15 delta removed `rev-parse b6r1/integration-final`).
  It is not checked to be the reviewed tip beyond that; the `git show` calls throw if absent.
- `-VmMemoryMB` ValidateRange 1024..8192, default 1536, used only in `modifyvm $Clone --memory`.
- `-OutDir` default per-second timestamp; an existing path is refused before `New-Item` (line 33).
- `-DryRun` returns at line 50, after staging/hashing and before the first VBoxManage call (51).
- Base VMs protected: refuses if any VM is running or the clone name exists; only
  `clonevm jarvis-cleanbase --snapshot clean-base --options link --name jarvis-lnx-iltest`; a failed clone throws
  before `try`, so nothing is deleted; the `finally` powers off and `unregistervm --delete` only `$Clone`. No base VM
  or snapshot is modified.
- The .ps1 prints no verdict of its own; with B-1/B-2 fixed, `LIVE-DONE failed=0` plus `live exit 0` is the run's
  pass signal.

## Required before the live run
Apply B-1 and B-2 to t-live.sh (new `.bak` first), `bash -n`, recompute hashes in the record. No kit change needed.

## r2 - re-check of r15e (2026-12-15)

Inputs: t-live.sh b9cd883e... (diffed against `.bak-r15e` = cccbbc39..., the version reviewed above) and
Test-InterlockKit-1212.ps1 8db1129b... (diffed against `.bak-r15e` = d1864d5b...). Read-only; no VM started.

**Verdict: PASS.** Both blocking findings are fixed exactly as specified. N-1, N-2 and N-5 are applied correctly.
Nothing else changed.

### What changed (full diff read)
- B-1 (t-live.sh:151): the exact replacement line, so `R` now runs in the main shell.
- B-2 (t-live.sh:338-345): the exact sweep block, inserted before `STEP=evidence; LIVE_END=1`. A missing or empty
  verdicts.tsv is a FAIL.
- N-1 (t-live.sh:32): `trap '' HUP INT TERM` is the 2nd line of live_finish, after `local rc=$?`, so rc is kept.
- N-5 (t-live.sh:336): T11 PASS needs `rc11 = 0` AND `STEPGROUP|gd-stoporder|OK`; anything else falls to R FAIL.
- N-2 (.ps1:31, 68, 76, 86-97):
  - the static and live exit codes are captured;
  - VERDICT FAIL lines are now on the console;
  - an OVERALL line comes after the finally.

### Tests (Git bash, PowerShell; scratch `C:\Users\DELL\AppData\Local\Temp\claude\s\577795292605\scratchpad\r15c\t2.sh`, `...\r15c\ov\`)
- B-1 repro with the new line, 1 of 3 privileged flags: `RESULT|FAIL` and LIVEFAIL=1. The bug is gone.
- Sweep (block copied verbatim):

| verdicts.tsv content | Sweep result | LIVEFAIL |
|---|---|---|
| missing | FAIL | 1 |
| empty | FAIL | 1 |
| only expected FAIL rows (plus PASS rows) | PASS | 0 |
| + `F1-capture` FAIL | FAIL, names it | 1 |
| near-miss names `T3-waitX`, `T9-mode-inv-lock:Xlock` | FAIL (anchored, `.` escaped) | 1 |

- OVERALL block (copied verbatim from the .ps1, run against synthetic result files):

| Case | OVERALL |
|---|---|
| everything good (exit 0, STATIC-DONE failed=0, LIVE-DONE failed=0) | PASS |
| live exit 1 | FAIL |
| exit 0 with `LIVE-DONE failed=2` | FAIL |
| LIVE-DONE missing | FAIL |
| LIVE-DONE printed twice | FAIL |
| `failed=00` | FAIL (exact string compare) |
| live exit code null (part never reached) | FAIL (`$null -ne 0` is true) |
| static exit 1 | FAIL |
| result files missing | FAIL |
| `-StaticOnly` | always FAIL ("live part not run") |
| CRLF line endings | PASS (Get-Content strips them; correct) |

  PASS needs every one of the four conditions, so no failure path can print OVERALL|PASS.
- `bash -n t-live.sh`: rc 0. PowerShell ParseFile on the .ps1: 0 errors.

### Notes (non-blocking)
- A `throw` inside the try (SSH never up, scp failure) runs the finally and then ends the script, so no OVERALL line
  is printed at all. That can never be a PASS. Rule: no `OVERALL|PASS` line means FAIL.
- The .ps1 has no newline at the end of the file (cosmetic).
- N-3, N-4, N-6, N-7 and N-8 stay open as recorded; none blocks the live run.

The live run may proceed with these bytes (t-live.sh b9cd883e..., Test-InterlockKit-1212.ps1 8db1129b...).