# REVIEW: interlock v2 proof kit r13 (independent, read-only)

Reviewer: independent Opus agent; it did not build the kit. Date: 2026-12-14. No VM was started and no kit or code file was changed.
Only two files were written: this record and `D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt`.

Scope: `D:\jarvis-work\b6r1\vmproof\` r13 (drivers, `lib\B6R1-Common.ps1`, `guest\*`), `D:\jarvis-work\scripts\Test-InterlockKit-1212.ps1`.
Requirements: CONTRACT-B6-R1 r3.1, COUNCIL-b6r1-interlock-v2-r1/-r2/-r3. Code under test: `1573d9c`, read with `git show` / `git cat-file`.
The r14 delta (COUNCIL r3: `g07i-interlock-linux.sh`, new `il_lnodes.py`, Diag, t-static, contract r3.2) is reviewed in the last section.
Coordinator items are also reviewed: the R2-F1 handler-terminal wait, and the pipefail / `| grep -q` false-pass class.

## Verdict: PASS-WITH-FIXES

The V9 (Clone B) path and the hash plumbing are sound. Fix the blocking findings before the formal Clone A run, and before the rehearsal counts as evidence for those rows:
- B-1..B-3 below;
- P-1 and P-2 in the pipefail section (both trivial one-line fixes).

None of them is a safety violation. B-1 and B-2 are fail-closed: the row cannot pass. B-3, P-1 and P-2 are false-PASS paths. The r14 delta passes.

## Review record: reviewed hashes (full values in REVIEWED-INTERLOCK-SUMS.txt)

The hashes were computed from `git cat-file blob 1573d9c:01-CORE-ENGINE/<path>`. The blobs have no CR. `deploy/cp0708/.gitattributes` sets `* text eol=lf`, so they are byte-equal to what `git archive` ships and Stage 9i installs.

| Artifact | sha256 | Expected prefix |
|---|---|---|
| deploy/cp0708/jarvis-restart-block-check | 0f81cfce98b24f10d9c6fb209b1b28cde362b169b3e829b07c4a7f0f0943c711 | 0f81cfce OK |
| deploy/cp0708/jarvis-death-check | f2a3429ab789b4c1760d964737a44a50729678792c84f2c255ab0abf50ac4fed | f2a3429a OK |
| deploy/cp0708/jarvis-halt-alert@.service | df03f6b1fc25a91185dfab1aec32086109464417a83d0e5a64f9e14ced734782 | df03f6b1 OK |
| deploy/cp0708/10-cp0708-interlock.conf | 067519508dcc6e1aab20843c8b1108f268235255981da5ab2934de3d2c545066 | 06751950 OK |
| kit/jarvis-death-check-admit-fixture (vmproof\guest, LF, no BOM) | a19d9204fe2af0f97eb36d0b31f2fb159951ec1a2bc7acceea2b975cb5d3d9d9 | a19d9204 OK |

For information, not pinned by this record: `jarvis-safety-maintenance` at 1573d9c is c44a39ce...4552. That equals the CloneA `-ReviewedHelperSha256` default. `il_install` checks it against the runbook's `SHA_MAINT`.

The sums file was checked with the exact `Get-InterlockReview` regex (`lib\B6R1-Common.ps1:377`): 5 lines parsed, 2 `#` comment lines allowed, LF, no BOM.

## Blocking findings

**B-1: the 6c2 strace harness most likely can never PASS** (`guest\il-lib.sh:640-648`). This is fail-closed, but it blocks A27i-6.
- `strace -qq` suppresses process-exit messages. The `+++ killed by SIGKILL +++` line that `il_fault_publish_killed` greps for (`:648`) is therefore not written.
- With `signal=SIGKILL` delivered at syscall entry, the injected call may print as `renameat(...) = ?` without `(INJECTED)`.
- Harness T10 was added in r13 and has never run live. The only live run, `pt\iltest` 2026-12-12 11:59, used the r12 t-live.sh.
- Fix:
  - use `-q`, not `-qq`;
  - accept `= ?` or `(INJECTED)` on the `last-invocation` rename line;
  - corroborate with the manager's ExecStopPost process-exit record (`killed`/`KILL`) for the same invocation.
- Then prove it in T10 on real systemd 255 at the reviewed tip.
- Checked and fine: claim and publication both go through `renameat`. Claim: `os.rename(..., src_dir_fd=, dst_dir_fd=)` at death-check:591. Publication: `safety_binding.py:304` `os.replace` with dir fds. strace's per-syscall `when=2` counter therefore lines up.

**B-2: strace is a hard precondition, but nothing checks for it early** (`il-lib.sh:639`, `g27i-interlock.sh:280-294`).
- If strace is absent, 6c2 records FAIL, but the stimulus continues:
  - the post-stop is not interrupted and publishes CLEAN;
  - `refused_again A27i-6c2-again` then makes an admitted start of the inert probe, through the fixture, and leaves it running;
  - Clone A stops at A27i-6 after spending A27i-0..5.
- This is fail-closed and does no harm: the probe is inert and the real flags stay held. It still wastes the formal clone.
- Fix:
  - confirm that strace is on jarvis-cleanbase@clean-base, or record an authorization to install it on the disposable clones;
  - add a presence check in A27i-0 (and in the rehearsal) that FAILs before any A27i row;
  - if strace is absent at 6c2, skip the stimulus and its `refused_again`.

**B-3: A27i-8d overlap row has a false-PASS path and gaps** (`g27i-interlock.sh:442-473`).
- (a) `:465-468`: when `--status` shows no unhandled second incident, the row records `RECORDED` ("not coalesced") and passes. The ruled property ("bounded discovery of the unhandled incident" and its replay, r2 C7) is then unproven. It must FAIL, or at least be NOT-PROVEN with a non-PASS step status.
- (b) `:458`: the 8d capture is taken but never judged. For the second, refused start there is no correlated judge: no-main-execution, ordered legs, exactly one correlated TRIP per incident, handler class. The only check is `rc != 0` (`:452`).
- (c) `:450`: `systemctl reset-failed jarvis-platform.service` runs while callback 1 is live. This is the reset-before-handler-terminal pattern that the runbook's R2-F1 (ec4c62f) forbids. It is unnecessary, because a failed unit can be started directly. Remove it, or justify it against the handler's later reads of manager state.
- (d) `:457`: the 120 s wait for the handler to become quiescent gives no verdict when it expires.
- (e) `:454-455`: census 1 (inside the bounded handler window) is only RECORDED.

## Non-blocking findings (should fix)

- **N-1 A27i-8b durable reconciliation missing** (`g27i:419-420`). Replay 1 runs with `--trips=any`. No `il_incident_durable` or `il_tripped` follows either replay. r2 C7 asks that an indeterminate TRIP be reconciled against authenticated writer evidence before retrying. Add a census plus read-back after replay 1, and require `trip=CONFIRMED` before replay 2.
- **N-2 A27i-6c1: "waits for the record lock" is not evidenced** (`g27i:250-262`). The PID is found only by `SubState=stop-post` and its cmdline. Add positive evidence, for example a `/proc/locks` waiter on the `.lock` inode for that PID, or `/proc/PID/wchan`/stack. The code's `LOCK_TIMEOUT` is 10 s (death-check:94). The kit's 1 s hold plus polling leaves a small margin, so record the elapsed time.
- **N-3 A27i-3d judge is loose** (`g27i:177`). It uses `--poststop=any --handler-class=any`. Tighten to `REFUSED_START` with `--precommand=admission`, per r2 C7 "positive evidence of the refusing precommand".
- **N-4 V9-8** (`v9-03-release.sh:194-197`). `il_reset` runs even when the refusal case FAILed. V9-3 `stop_now`s first (`:88`); do the same here. Not a HALT risk, because the trap re-asserts HALT.
- **N-5 Bounded wait 120 s** (`il-lib.sh:537`, and the refusal paths in g27i). The runbook R2-F1 uses 300 s, and the alert unit has `TimeoutStartSec=240s`. Align to at least 300 s.
- **N-6 Get-InterlockReview hardening** (`lib\B6R1-Common.ps1:359-365, 376-383`).
  - The commit-blob comparison is skipped silently when `$commit` is not 40 hex. Only dry runs can reach this today; all three drivers require 40 hex for real runs (CloneA:56, CloneB:60, Diag:62). Throw instead.
  - Duplicate record lines win last, silently. Reject them.
  - `-match` and `-ne` are case-insensitive, so uppercase hashes pass the host check. The guest then fails closed at `il-lib.sh:301`. Require lowercase.
- **N-7 Live harness** (`Test-InterlockKit-1212.ps1:28`). The default commit is the current `b6r1/integration-final` tip, which is now past 1573d9c with runbook commits. The harness extracts runbook blocks from that tip. Run it with `-Commit` set to the final reviewed tip. Its r13 tests T9, T10, T11 and F1-F6 have not run live yet.
- **N-8 errexit/pipefail** (`lib.sh:9`; `set -e` re-armed at `il-lib.sh:155,182`). Plain pipelines that match nothing abort the step before the intended FAIL verdict and the end-of-step `il_flags`. Examples: `g27i:460-461` (`grep`/`grep -vx`). This is fail-closed, but the evidence is truncated. Add `|| true` and judge explicitly.
- **N-9 Fixture notes** (`jarvis-death-check-admit-fixture`).
  - It checks the maintenance helper's custody, not its hash (`:92-93`). The hash rests on `il_install`'s `SHA_MAINT` check. That is acceptable, but record it.
  - The candidate runs as module `b6r1_candidate`, so `load_maintenance()` takes its non-`__main__` `runpy` path (death-check:248-249). The candidate's own `SELF`/`HELPER` protect calls are bypassed; the fixture's `protect()` covers custody. This is within r2 C4: the only semantic substitution is still `flag_states()`. Record it in A29.
- **N-10 Informational, ilj `ready()`** (`ilj.py:595-603`). It accepts a terminal record of any mode from the handler unit's processes. The judge then enforces `mode=alert`, the class and journal-only. Adequate.

## Checked and found correct

- **HALT.**
  - The only removal is `v9-03-release.sh:51`. It runs after the clone-name, marker, H0, R0 and V9-1 preconditions, and under the EXIT/HUP/INT/TERM trap that re-asserts HALT.
  - Lint coverage:
    - Clone A and Diag kits: `New-Kit -CloneA` HALT lint (CloneA:80, Diag:101).
    - Clone B: everything except the release and reassert scripts (CloneB:83-85).
    - Runbook blocks: runtime lint in `il_block` (`il-lib.sh:276-278`).
  - The runbook Stage 12 uninstall block at 1573d9c removes only interlock files ("never HALT or RESTART_BLOCK").
  - Fixture flags live only in `/var/lib/b6r1-proof-anchor`. `il_flags` checks H0 and R0 identity in every step.
- **Protected VMs.**
  - `Invoke-VB` (`lib:40-60`) allows only `clonevm jarvis-cleanbase --snapshot clean-base ... link`. It refuses `startvm`/`modifyvm`/`controlvm`/`unregistervm` on anything but this run's clone.
  - `Get-ProtectedState` is read-only (showvminfo and a file listing).
  - The live harness uses the fixed name `jarvis-lnx-iltest`, refuses if any VM is running, and clones only linked from clean-base.
- **Reviewed-hash plumbing.**
  - The record is checked against the commit blobs on the host before any clone exists (CloneA:249, CloneB:173, Diag:422). The fixture is checked with `-WithFixture` on Clone A and Diag.
  - The host rewrites a normalized record, `b6r1/interlock.reviewed.sha256`.
  - The guest fills exactly the four runbook `SHA_*` placeholders (`il-lib.sh:297-304`) and re-checks installed bytes (`:312-316`).
  - The fixture's custody and hash are checked against the record (`:451-454`). The candidate hash is pinned in the root-private anchor, and the fixture re-verifies it before exec (fixture:105-113).
- **Clone B exclusions.** The kit has no fixture, probe or ilfix (CloneB:77-81). `v9-03` refuses if the probe drop-in is present (`:30`). The fixture and `il_fixture_setup` refuse on the V9 marker and on the clone-name pattern.
- **Judge.** The cursor-bounded capture requires journalctl rc 0 and both markers read back. Invocation IDs come only from manager entries (`_PID 1`, `_UID 0`) and `_SYSTEMD_INVOCATION_ID`. For refusals it requires:
  - exactly one `exited/<status>` ExecStartPre exit;
  - the refusal line by source, made exclusive;
  - no admission line;
  - no main execution: no main-process lines, no ExecStart exit, no Started message;
  - one handler terminal record of class `REFUSED_START`, journal-only, with `precommand=` attribution;
  - no incident legs and zero writer TRIPs in the window.
- **Positive control.** D-IL-V9 (`g27i:534-545`) shows that `no-main-execution` FAILs on a real execution capture.
- **Inventory.** The Condition 2 lazy-lock rule is implemented in `ilj.py:564-576`. It is cross-checked with the runbook's own `inventory.py`.
- **Stop order.** `gd-stoporder.sh` implements the ruled target stimulus: one `start --no-block` of the Conflicts/After target from inactive, with both stand-ins confirmed live. The negative control changes only the edge.
- **D-IL-ARMED.** The status immediately before is `ARMED/ARMED/false`, authenticated. The transition is checked after the `il_tripped` read-back.

## Coordinator item: wait for the handler terminal record (R2-F1, ec4c62f) before stop/reset-failed

The kit's refusal paths all go through `il_case` (`il-lib.sh:621-631`). `il_case` calls `il_wait` with `--need=job,handler` before any live state, capture, judge or `il_reset`. `ilj.py ready()` (`:580-606`) returns READY only when both hold:
- the handler unit has a `JARVIS-INTERLOCK-TERMINAL` line naming this platform invocation;
- that handler invocation has deactivated (success or failure-result message).

The judge then fails on any incident leg, any `STATE-WRITER-TRIP`, or a handler class other than `REFUSED_START`. If the wait expires, the case records FAIL.

| Path | Waits for handler terminal before reset/stop? |
|---|---|
| V9-3-interlock (`v9-03:82`, via `il_refusal_case`) | YES (job,handler, 120 s). On any FAIL, `stop_now` before `il_reset` (`:88`) |
| V9-8-interlock (`v9-03:194`) | YES. But `il_reset` runs even after FAIL (N-4) |
| A27i-1, A27i-2, D-IL-V9-rb, D-IL-V9-halt (`il_refusal_case`) | YES |
| A27i-3h, A27i-3c, A27i-3d (`g27i:138,148,177`) | YES (job,handler) |
| gate_incident / refused_again (A27i-3a/3b, 5x, 6x, 7x, 8x -again, D-IL-ARMED, 6e-next) | YES (job,handler; incident class) |
| A27i-5x/6a/6b/6c1/6c2/7x/8c (stop window) | YES (stopped,handler) |
| A27i-8a (entry fault), A27i-8b (handler killed) | Not applicable: no terminal record by design. Visible handler failure is checked |
| **A27i-8d second refused start (`g27i:450-458`)** | **NO.** Reset-failed runs while callback 1 is live, and the second start has no `il_wait`/judge. The silent 120 s loop gives no verdict. Blocking, as part of B-3 |
| `il_probe_off` / `il_uninstall` stops | Run only after a prior case has completed its wait. `il_require_quiescent` follows |

The deadline (120 s) is shorter than the runbook's 300 s (N-5). No path other than A27i-8d can reset-fail before the handler's terminal record without a FAIL verdict.

## Coordinator item: pipefail / `cmd | grep -q` false-pass class (SIGPIPE 141)

`lib.sh:9` sets `set -euo pipefail` in every guest script's main shell. `bash -c "..."` children do NOT inherit pipefail: no script exports SHELLOPTS (searched). Inside them, a pipeline's status is grep's and is immune to 141. The judges (`ilj.py`, `il_lnodes.py`, `il_alertctx.py`) are Python and read files.

The kit's V9-3 wait is immune:
- `il_wait` redirects `journalctl` to a file and runs `ilj.py ready` on that file (`il-lib.sh:168-169`);
- `il_capture` and `il_mark` grep or parse files directly;
- every census check (`il_incident_durable`, `il_record`) greps a file directly;
- every must-not-appear journal condition (incident legs, TRIPs, forbid-lines, no-main) is evaluated in `ilj.py`, not in a shell pipeline.

Main-shell pipelines under pipefail:

| Where | Kind | Assessment |
|---|---|---|
| **`il-lib.sh:236` `il_require_quiescent`: `systemctl list-jobs ... \| grep -Eq '(jarvis-\|b6r1-)' && ok=0`** | must-not-appear (pending job) | **P-1, BLOCKING (by rule).** If systemctl fails, or the output is over 64 KiB and grep matches early (141), `ok=0` is skipped and a false "quiescent" PASS results. This gates Stage 9i, `il_uninstall`, `il_fix_release` and A27i-9. Real job lists are small, so the likelihood is low, but the fix is trivial: `rec systemctl list-jobs ...`, check `REC_RC=0`, then `grep -Eq` on `$REC_O`. |
| **`g14-writer.sh:57`: `if [ -s ] && ! grep -v '^jarvis-state:jarvis-state 600 f ' "$REC_O" \| grep -q .`** | must-not-appear (non-conforming state file) | **P-2, BLOCKING (by rule; A15, outside the interlock delta).** More than 64 KiB of violating lines gives 141, `!` turns it into true, and A15 PASSes falsely. Use `! grep -vq ... "$REC_O"`, which needs no pipe. |
| `il-lib.sh:648` `il_fault_publish_killed` (via `check`, main shell) | pass condition | False FAIL only, on a small strace log. Already covered by B-1. |
| `lib.sh:100` jcap marker `journalctl ... \| grep -Fqx` | pass condition | False FAIL only (fail-closed). Prefer journalctl to a file, then grep. |
| `g07i:26`, `g07-lr-suites.sh:48` `! tail -1 \| grep -Eq ...`; `g07i:65` `tail -n 1 \| grep -q` | negative / pass | Safe. `tail -1` writes one short line, so SIGPIPE cannot occur. |
| `g27i:101`, `g27i:402` `tr ... </proc/PID/cmdline \| grep -q`; `il-lib.sh:503` `printf name \| grep -Eq`; `g01:85` | identification | Safe: tiny input. |

`bash -c` checks (no pipefail; immune to 141, but note the vacuous-input case):
- `il-lib.sh:373` (`! grep ... \| grep -q jarvis-state-writer`), `g24-autonomy.sh:16`, `gd-enforce.sh:59`, `g19:41/77/79`, `gd-alertctx.sh:57`, `g27i:290`, `il-lib.sh:389`.
- Two of them PASS vacuously if their input file is missing or empty:
  - `il-lib.sh:373`: covered by sibling checks on the same file, `ProtectSystem=no` etc.;
  - `g24:16`: has no `-s` guard. Add `[ -s ]`.
- Non-blocking.

## r14 delta (COUNCIL r3) - reviewed

Files reviewed:
- `guest\il_lnodes.py` (new, 7991 B);
- `guest\g07i-interlock-linux.sh` (7105 B; `l` mode rewritten);
- `Invoke-B6R1-Diag.ps1` (ships `il_lnodes.py`, line 100; D-IL-LIN-L text, line 270; still `New-Kit -CloneA`, so it is HALT-linted);
- `scripts\interlockkit-1212\t-static.sh` and `t_il_lnodes_cases.py`;
- `blockers\CONTRACT-B6-R1.md` r3.2.

**Verdict for the delta: PASS** (non-blocking notes below). Against the r3 "exact requirement for `g07i ... l`":
- **10 names / 19 node IDs.** They are hard-coded as the ruling's table (`il_lnodes.py:27-41`). An internal self-check enforces 10 unique functions and 19 unique nodes (`:51-52`). The IDs match ruling r3's table and RESULT r14's list.
- **Collected IDs match the inventory.** Collection is `pytest -q --collect-only ... -k 'not test_lr_'` (`g07i:54`). The first block, up to the first blank line, must consist only of node-ID lines. Missing, unexpected or duplicate nodes FAIL (`:90-116`).
- **One PASSED per expected node.** `-rA` `PASSED <id>` lines are counted. A count other than 1 FAILs (`:129-132`). A PASSED line outside the inventory FAILs (`:133-134`).
- **Real exit status.** `PRC=$REC_RC` and `CRC=$REC_RC` are taken immediately after each `sh_rec` (`g07i:55,57`). Each must be 0 (`il_lnodes.py:72-75`). The r13 reconstruction from the summary is gone, and `IL_L_CASES=12` is gone (searched).
- **Stop on skip, xfail, xpass, failure or error.** Any such line FAILs (`:61,127-128`), and so does a summary naming them (`:62,140-141`).
- **Failed capture.** Each evidence copy is `cp` plus `cmp` (`g07i:51`). `CAP=0` FAILs the judge and the gate (`:65`).
- **jarvisadmin, cgroup v2, systemd 255.** The run is `runuser -u jarvisadmin -- env -i ...` on the private tree from `app.tar` (`:45-49`). `cgroup2fs` is checked (`:60`) and the systemd version is recorded.
- **Source cross-check.** The run's source must define exactly the 10 `test_l_` names (`:79-88`).
- **Fail closed.** Any exception prints `IL-L|FAIL` and exits 1 (`:179-185`).
- **Contract r3.2.** The ruling's replacement sentence appears exactly once. The old "12 named" sentence survives only in the change-log row at L249, which is expected.

**The 22 vs 23 cases (director's question).**
- `t_il_lnodes_cases.py` has 22 unconditional cases.
- One more, `a-full-real-source` (`:90-91`), runs only when a second argument (the real `1573d9c` test file) is given.
- The builder ran it with the source (23 cases). The director ran it with the guest dir only (22). `t-static.sh:27` also passes only the kit dir, so the harness runs 22.
- Both are correct. Recommend that t-static also pass the real 1573d9c test file, so the real-source case runs in the harness.

**t-static fix confirmed.** The r13 `donec=$(grep -c ...)` merge (`.bak-r14:58`) has been restored to `done` plus `c=$(...)`. The director's `bash -n` (rc 0 on all 36 .sh) covers it.

Non-blocking notes for r14:
- `lr` (and `ti`) still use the r13 `judge_nodes`: a distinct-function count plus a `tail -1` summary grep. That still meets r2 C8 (3 named `test_lr_`, real `REC_RC`). Consider moving `lr` to the node-level judge (3 nodes) for symmetry. `ti`'s `IL_TI_CASES` default of 5 is unverified against the integration file; that is outside the r14 scope.
- The inventory is pinned to `1573d9c`. If the final reviewed tip changes that test file, the gate FAILs. That is correct under r3 and needs a new ruling or inventory.
- `RESULT-interlock-kit.md` r14 text contains mojibake (`Â§9.1`). Cosmetic.

**Ruled by:** none (independent review record). **Second-person check:** pending (Javed).

---

## r2 - re-review of r15a (2026-12-15; read-only, no VM started)

Scope: the r15a section of RESULT-interlock-kit.md (line 189) and the r15d section. Each file was diffed (`git diff --no-index`) against its `*.bak-r15`.

### Backup provenance (lib.sh)
`lib.sh.bak-r15` is 790e3131bc3515dba1dc3dae3583d39a2f1cd3dd60d4dbd06d9e88b4b41827f2. That equals the `lib.sh` line in every dry-run and real kit.sha256 from 2026-12-12 through the r14 dry run `jarvis-b6r1-v9-261212-20261214T180908Z-dryrun`, including the version I reviewed in r1. The first kit carrying the new hash 04670fe9... is the r15 dry run `...20261214T182614Z`. The restored backup is therefore a faithful pre-edit copy.

### Hashes reviewed (current at review time)
| File | sha256 | .bak-r15 |
|---|---|---|
| guest\il-lib.sh | 8a310bdd42419d621ef6aa9b85a2bc6a1d3e48e291efced5312518d67b7f254c | ab0cb9f4... |
| guest\ilj.py | 52cf71923fea462ac5c6573fdb5926c7d0608a5b1dc310c6805080e55c4c6474 | c282c925... |
| guest\g27i-interlock.sh | 4979f91e658a12cb6d7d3632bccf24c0b754fa40e1801ff0ea4f56e7b1c7fc4e | 50ab7ae5... |
| guest\lib.sh | 04670fe995b2aa98ff5c47eae9f482d3b99767337e6c62bbe2c60f2f3200d9bd | 790e3131... |
| guest\g14-writer.sh | b8b73fc6302402cef4c099694e7342c0d0bc54a4ee7fce2ef28f5266c5ef6f02 | 766fc981... |
| guest\v9-03-release.sh | d1760313a196b5f789273818daa229cb51625b5270cc92243e8be1d8ea94b150 | 093eea98... |
| lib\B6R1-Common.ps1 | 11e2bd071763e19259550482674ea4d621780279d73b3ac799507e2800d938f0 | 0497e18d... |
| scripts\interlockkit-1212\t-static.sh | 4de29b8c6a4e3f2dc02059db1a6680c4713867b24c1ce6f9625ad2d0cd57887a | 8193f5f2... |
| scripts\interlockkit-1212\t_ilj_cases.py | 171a11e4d90c8000351a124f60ede2e65f752e94cca75ab9bad25fc4b53879e4 | c2f062bf... |
| scripts\interlockkit-1212\t-live.sh | **in flux**: diffed while it already carried r15c edits; now cccbbc39b280a8ee025c78061916f2fd88e76f13bac2db10377976c47dfee243 (not the r15a value 636501ee) | e31fcf45... |
| scripts\Test-InterlockKit-1212.ps1 | **in flux**: diffed at the r15a content; now d1864d5b72f04b3a591abb3a3605de06db48c6b86ac4dbb38c1fd9c2da6d0692 (not the r15a value 9057481d) | 846444c4... |

Review the later r15b/r15c deltas of t-live.sh and Test-InterlockKit-1212.ps1 on top of these values. ilj.py is unchanged from r15a (52cf7192), so no T8 delta has landed yet.
I re-ran `t_ilj_cases.py` on copies in the scratchpad: **SUMMARY 84/84 OK**.

### Blocking findings: status
- **B-1 CLOSED (pending live T10).**
  - `il_fault_attach` now uses `strace -q`.
  - `ilj.py fault-log` requires all of the following:
    - exactly 2 rename-family calls;
    - the 1st is `"marker"` -> `claim-<inv>-<hex>`, `= 0`;
    - the 2nd targets `last-invocation` with `= ?` or `= -1 EIO (...) (INJECTED)`; both mean the syscall was replaced at entry, so it never ran;
    - exactly one `+++ killed by SIGKILL +++` after it, and no later call;
    - any unparsed line, `<unfinished ...>` included, is a FAIL.
  - A27i-6c2 also requires the manager's ExecStopPost process-exit record `killed/9` for the same invocation (`--poststop-exit`). It keeps the claim-preserved and PENDING checks.
  - No new false-pass: every accepted shape still requires claim preserved, PENDING, no CLEAN line and the next start refused.
  - Minor: `il_fault_judge` ignores the judge's rc and relies on its rows. That is sound today, because `fault_log` prints only after computing every row and a crash gives zero rows, which is a FAIL. Still, add `[ "$rc" = 0 ] || verdict ... FAIL` for symmetry with `il_judge`.
- **B-2 CLOSED.**
  - `il_strace_ok` runs first in A27i-0: FAIL and `finish`, before `il_install`.
  - In A27i-6c2, an absent strace now skips the whole block: no fixture release, no admitted start, no `refused_again`. Nothing is left running.
  - The builder reports strace 6.8 on clean-base (`pt\strace-1214`); I did not re-verify that.
- **B-3 CLOSED (pending the rehearsal).**
  - (c) There is no reset-failed while callback 1 is live. The only reset-failed is the final `il_reset`, after every capture and judge.
  - Callback 1 must be seen `activating`, else FAIL, with no second start and the writer thawed.
  - (b) The second start is judged in its own window W2: start-job failed, `pre-exit 1`, admit incident, post-stop incident, main=no, legs=sync, trips 0.
  - W1 is judged for the named inv1 (`--invocations=2 --inv=inv1`): ordered legs, TRIP CONFIRMED / NO_TRANSPORT, exactly 1 correlated writer TRIP, and every handler terminal record naming inv1.
  - (d) The bounded 300 s wait for callback 1's terminal record is a FAIL on expiry.
  - (e) Census 1 is judged:
    - rc 2;
    - taken while callback 1 is still activating;
    - inv1: trip PENDING or ATTEMPTING;
    - inv2: distinct from inv1, trip and alert PENDING, handler NONE;
    - `incidents=2 unhandled=2`.
  - (a) Census 2 must show inv2 unhandled with `unhandled=1`, else FAIL. Then replay 2 must produce one TRIP and leave inv2 durable CONFIRMED. Replay 1 of inv1 must produce no TRIP.
  - The census field formats match the code at 1573d9c (`census()` at death-check:1435-1441, `LEG_STATES` :77-80).
  - The named-invocation branches in `ilj.py judge`/`ready` run only with `--invocations>1` (judge) or an explicit `--inv` (ready). No other kit call passes `--inv` to `ready`, and no other call passes `--invocations`, so existing judgments are unchanged.
- **P-1 CLOSED.** `rec systemctl list-jobs` checks rc, then greps the file. A failed listing is not quiescence. The alert-unit listing is also `rec`, with an rc check. The `rec` calls overwrite REC_O/REC_RC, but no caller reads REC_* across `il_require_quiescent` (checked: `il_install`, `il_uninstall`, `il_fix_release`, A27i-9, D-IL-S12).
- **P-2 CLOSED.** `[ REC_RC = 0 ] && [ -s ] && ! grep -vq ... "$REC_O"`. No pipe decides. The r15d test reproduces the old false pass on 357 KB and shows the new form FAILs.

### Other checks requested
- **errexit.**
  - `rec`, `jcap`, `il_inv_compare`, `il_capture` and `il_judge` no longer toggle errexit. They capture with `x=0; cmd || x=$?`, which is semantically identical inside guest scripts: lib.sh:9 still sets `-euo pipefail`, and the command itself was never errexit-fatal before either.
  - The only deliberate `set +e` regions are g23:28-33/57, gd-enforce:26-29/84/123-124, g27i:591 (which restores `-e`) and the v9-03 trap. None of them calls `rec` or an `il_*` function, so none relied on rec re-arming `-e`.
  - Guest scripts stay fail-closed: every failure is still a FAIL verdict or a nonzero exit. The only behavioural change is the intended one, in t-live.sh's `set +e` (the exit-137 abort).
- **T8 classifier.**
  - The `sh` rule is now stricter than before. An `sh` line counts as halt-pre only with a HALT-prefixed cmdline, or with no usable cmdline and exactly the HALT refusal message. Any other `sh` line is `main`.
  - The relaxation: a pre-exec executor or PID 1-fork cmdline is treated like an absent one. That affects only helper-identifier entries (rb-check, death-*, fixture), which are then classified by SYSLOG_IDENTIFIER, exactly as an absent cmdline already was.
  - no-main-execution is unchanged: no main-class line, no ExecStart exit, no Started message. The V9 positive control and the T6 case still exercise it.
  - No weakening of practical significance. Confirm with repeated live T8 runs (the `process-sources` row).
- **V9-8.** `[ "$FAILED" = 0 ] || stop_now` now runs before `il_reset`, inside the trap. Confirmed.
- **300 s waits.** `il_case` raises any handler wait to at least `IL_HANDLER_WAIT_MIN=300`. `il_refusal_case` passes 300. The 8d W1 wait is 300.
- **Get-InterlockReview (N-6).** It now uses an ordinal (case-sensitive) hashtable, `-cmatch`/`-cne`, and refuses duplicates, including a duplicate written once with and once without the `01-CORE-ENGINE/` prefix. A non-40-hex commit throws on real runs. `REVIEWED-INTERLOCK-SUMS.txt` still parses: r15d dry test PASS.
- **t-static.** It ships and uses the real 1573d9c source, and requires `a-full-real-source` to PASS (23 cases).

### Still open (non-blocking; unchanged from r1)
N-1 (8b reconciliation after replay 1), N-2 (6c1 lock-wait evidence), N-3 (3d judge), N-8 (remaining main-shell grep chains), N-9 (fixture notes for A29), the g24:16 `[ -s ]` guard, `lr`/`ti` on the node-level judge. Plus the OPEN Council question on T9 inode-reuse identity.

### Verdict r2: PASS
All five blocking findings (B-1, B-2, B-3, P-1, P-2) are closed, and I found no new false-pass path. The formal run still needs live proof:
- T10: the real strace 6.8 log shape and the ExecStopPost `killed/9` record;
- T8, repeated;
- T9-replaced, T11, F1-F6;
- the A27i-8d rehearsal.

Review the pending r15b (T8 ilj.py) and r15c (t-live, t-static, Test-InterlockKit-1212.ps1) deltas on top of the hashes above.
---

## r3 - review of r15b (T8 classifier; 2026-12-15; read-only)

Reviewed:
- `guest\ilj.py` 3e517347662189087d9a8b8d22544db32052399891614dbeaca926ac17ddc74e, diffed against `.bak-r15b` 52cf7192... (= the r15a I reviewed in r2);
- `t_ilj_cases.py` 2402accd5b73891dd408b2b6377e29ed3b8d30d3a2c7a9f3f2b668597dac0ed1.

I re-ran the cases on copies: **SUMMARY 101/101 OK**.

### False-pass check: none found
- **`sh_context_ok`** only removes paths to `halt-pre`. A contradicting `_EXE`/`_COMM` turns the line into `main`, which makes no-main-execution stricter.
- **The PID/stream uniqueness demotion** can only turn halt-pre into main.
- **`--refusal=halt`** now also needs exactly one manager ExecStartPre exited/3 record. That is redundant with `--pre-exit=3`, which every halt caller passes, and stricter.
- **no-main-execution** additionally FAILs on any unit process entry without `_SYSTEMD_INVOCATION_ID`.
- No branch adds a PASS. The relaxations remain those reviewed in r2: an executor or PID 1-fork cmdline is treated as absent, and the HALT line is accepted by exact message.

### False-FAIL risk on real systemd 255: low, with evidence
- **Real captures available.** The four `live-out.tar` files (`pt\iltest`, `pt\iltest.prev-1212`, `ilkit-early-1214\run1-r13harness`, `run2-r14harness`) are byte-identical (sha256 02298578...). Their members are dated Dec 12 11:59, so all of them are the **r12 live run**, not run 1 or run 2. The early-1214 runs never brought back their own evidence tar, most likely because of the exit-137 abort that r15c fixed. Correct the r15b claim "re-judged the real run-1 T8 capture": the capture it judged is the r12 T8 (invocation aabf2b86...), whereas run 1's T8 was 6cc5c71b... according to its result-live.txt. It is still a real systemd 255 capture.
- **Scan of all 15 real journal captures in that tar.** I used my own script over every entry:
  - Unit process entries lacking `_SYSTEMD_INVOCATION_ID`: only `user@1000.service` (61 journal, 3 syslog). jarvis-platform, the alert instance, the transient units and the stand-ins have none.
  - Shared `_STREAM_ID` within one invocation: always a single PID writing several lines on its own stream. Examples: the death-check post-stop and the alert, 3 lines each; system units in the T4 bogus-cursor capture.
  - No stream is ever shared between two PIDs.
  - The real HALT `sh` line has `_COMM=sh`, no `_EXE` or `_CMDLINE`, 1 line on its PID and 1 line on its stream. It is classified halt-pre.
  - The shell main (T6) has `_COMM=sh`, `_EXE=/usr/bin/dash` and a real cmdline. It is classified main.
- **Code check.** Both helpers at 1573d9c write every journal line with `print(..., file=sys.stderr)` (death-check `journal()`, restart-block-check). These are stdout-stream entries. journald attaches unit and invocation metadata when the stream connects, while the process is alive, so the real helpers will carry `_SYSTEMD_INVOCATION_ID`. The base HALT pre-command echoes one line.
- **I re-judged the real T8 capture** with the exact `il_refusal_case ... 3 halt` arguments:
  - refusal-line PASS (exited/3 records 1);
  - no-main-execution PASS (0/0/0/0);
  - process-sources `4332:halt-pre:sh:sh:-:-:n=1`.
  - The only FAILs were `refused-start-precommand` and `handler-precommand`. They come from the r12 fake helpers in that old capture, which printed no `precommand=`. The real code prints `precommand=` in both lines (death-check REFUSED-START and CALLBACK), and the current t-live fakes do too (t-live:112,123). They are not an r15b effect.
- **Residual risks, not blocking. Watch the next live T8 and the rehearsal:**
  - (1) A different `_COMM` for the pre-exec context than the allowed set (`sh`, `dash`, `(sh)`, `systemd-executo`, `systemd`, `init`) would demote a correct HALT line to main. That is fail-closed, and visible in `process-sources`.
  - (2) If the pre-command's stdout and stderr ever reached journald as two lines on one stream, the PID-uniqueness rule would FAIL. The HALT line is a single echo, so this is not expected.
  - (3) A long-running window could in principle see PID reuse. That is negligible in these windows.

### Verdict r3: PASS
The r15b delta adds no false-pass path, and I see no false-FAIL on the real systemd 255 shapes that are available. Confirm with repeated live T8 runs, which will now bring back their own evidence, reading the process-sources row, and with the diag rehearsal on the real helpers.
---

## r4 - review of r16a (admission fixture + il_alertctx.py core preload; 2026-12-15; read-only)

Reviewed:
- `guest\jarvis-death-check-admit-fixture` 61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915 (LF, no BOM, 7522 B). Its `.bak-r16` is a19d9204... = the pinned value in REVIEWED-INTERLOCK-SUMS.txt.
- `guest\il_alertctx.py` 8040c0aa7a7f2436e48e984e22d49218c72cebac77eebbcda6a052f14cb5a6e0 (`.bak-r16` 3ea9d2fd...).

The diffs are minimal: `import runpy`, plus one call before the candidate is exec'd:
- fixture: `runpy.run_path(MAINT, run_name="_cp0708_installed")`;
- il_alertctx.py: the same call, plus a `MAINT` constant.

### Root cause confirmed against 1573d9c (and a miss in my r1)
- The candidate runs `bind()` at import whenever `__name__ != "__main__"` (death-check:267-268). Its non-main `load_maintenance()` (:247-249) runs the helper with runpy's default run name.
- The helper loads `/srv/jarvis/app/core` only when `__name__ in ("__main__", "_cp0708_installed")` (maintenance:42-43). It then executes `from core import safety, safety_binding` (:45).
- Under `python3 -IB`, `core` is not on the path, so the old fixture (and il_alertctx.py) could never get past the exec: `ModuleNotFoundError`. That matches DIAG-A27i-5-1215 and the r16 local slice tests.
- In r1 (N-9) I noted that the fixture took the non-main path but judged it harmless. That was wrong: it made every fixture row fail. It was fail-closed (nothing admitted), but blocking.

### Conformance with COUNCIL-b6r1-interlock-v2-r2 Condition 4 (Kit B-1)
The ruling permits "a separately named, root-owned, independently reviewed and hash-pinned admission executable derived from the candidate. Its only semantic fixture substitution is the source of the two admission flag observations ... Fail closed on any custody, clone identity, effective-command or flag-verification error. Keep the candidate's manager identity, record checks, locking and PENDING publication ... No environment switch or proof mode is allowed in the production helper."

The preload complies:
- **Not a new substitution.** It reproduces exactly what the production `__main__` path does (death-check:250-254): `protect(SELF)`, `protect(HELPER)`, then `runpy.run_path(HELPER, run_name="_cp0708_installed")`.
  - The fixture already `protect()`s CANDIDATE, MAINT and itself (fixture:92-93): root-owned, not group/other-writable, every path component, a regular file with one link.
  - The preload runs only after the clone-identity, anchor, candidate-hash and effective-command checks.
- **No new capability.** The helper run executes only its module top level:
  - `_load_installed_core()`, with the custody check of `/srv/jarvis/app`, `/app/core`, `safety_binding.py` and `safety.py` (root-owned, not writable by others, single-link regular files, source-only, no bytecode);
  - the `from core import ...` line;
  - function definitions.

  The helper's `main()` is guarded by `if __name__ == "__main__"` (:338) and is not run. No flag is written. The returned namespace is discarded. The candidate's own `bind()` then re-runs the helper and resolves `core` from those verified `sys.modules` entries. This is the same module set and the same custody rule as production.
- **Substitution boundary unchanged.** The only behavioural substitution remains `flag_states()`. Manager identity, record checks, locking, PENDING publication and the final boundary are still the candidate's code.
- **Fail-closed.** An unprotected core directory or source raises before the candidate runs: the r16 local negative case gives `RuntimeError: unprotected helper import directory`. The fixture exits non-zero with no admission and no terminal record. The judge (`--admit=ADMITTED` or the incident cases) then FAILs.

### Residuals named by the builder
- **(1) Helper read twice.** The fixture preload, then the candidate's `bind()` re-run under the default run name. **Acceptable, not blocking.**
  - The second read gets no custody re-check. The fixture's one-time `protect(MAINT)` precedes both reads.
  - The file and every parent are root-owned and not writable by group or others, so only root could swap it between the two reads.
  - The second run does not reload `core`; it reuses the custody-loaded modules.
  - Production reads the helper once. This divergence is proof-only and adds no privilege.
  - Still not hash-pinned by the fixture, as recorded in r1 (N-9): the MAINT hash rests on `il_install`'s `SHA_MAINT` check and the custody check. Recommend recording it in A29.
- **(2) `il_alertctx.py` does not `protect()` MAINT.** **Not blocking; fix recommended.**
  - il_alertctx.py is a diag-only probe (D-IL-ALERTCTX), outside the review record and the formal Clone A kit.
  - The core custody check inside `_load_installed_core` still applies.
  - MAINT custody and hash were verified at Stage 9i (`il_install`: root:root 755, sha256 == `SHA_MAINT`).
  - Add a `protect(MAINT)` equivalent (lstat of every component, uid 0, no 022, regular file, nlink 1) for parity with the fixture.

### Evidence limits
- The r16 local results (`r16\out\r16-results.txt`) are Windows slice simulations: old fixture fails, new fixture loads core with custody, negative-custody case refuses; same for alertctx.
- They do not exercise real systemd, `-IB` on Linux, or the real admission. A live rehearsal must show A27i-3a/-4/-5 actually admitting through the fixture (a `JARVIS-INTERLOCK-ADMITTED` line, then the PENDING record) and D-IL-ALERTCTX producing its pin, child and trip rows.

### Verdict r4: PASS
The fixture stays within r2 Condition 4. The preload adds no capability and is custody-checked as in production.

**Re-pin required.** The fixture bytes changed, so `Get-InterlockReview -WithFixture` and `il_fixture_setup` will refuse until REVIEWED-INTERLOCK-SUMS.txt carries the new value. Replace the fixture line with exactly:

```
61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915  kit/jarvis-death-check-admit-fixture
```

The other four lines (the 1573d9c interlock artifacts) are unchanged.
---

## r5 - review of r16c (Diag order, contract r3.3) and r16d (g07i) (2026-12-15; read-only)

Reviewed:

| File | sha256 (current) | Backup |
|---|---|---|
| `Invoke-B6R1-Diag.ps1` | 4d240f11e372ec1d92ecc7e3482388eeee05dfbffac3b3fa44ddeae749f6c637 | `.bak-r16c` 28a68b0c... |
| `CONTRACT-B6-R1.md` | af11357c33547cc9b05e5cc88e8201b90c18aa7ac63ddd16827553e37ded347b | `.bak-r16c` c94c41e4... |
| `guest\g07i-interlock-linux.sh` | 152740415d746af3b35cf8d48857b6134027e5df4807a7efcda91898bfe810e6 | `.bak-r16d` fea6595d... |

`REVIEWED-INTERLOCK-SUMS.txt` now carries the r4 fixture line, 61923c88...6915. That matches the current fixture file.

### r16c: Diag order. PASS
- The only functional change is in `$ilSeq`: `D-IL-ARMED` moves to immediately after `D-IL-S12-clean` and before `D-IL-V9`. Comments were updated to match.
- The steps that now precede D-IL-ARMED are A14-A16, A18, D-IL-LIN-L/-LR, D-IL-STOPORDER, A27i-0 (install only) and D-IL-S12-*. None of them starts the guarded unit with the interlock installed, so none opens an interlock incident.
- That satisfies r5's "Run D-IL-ARMED before any incident-producing diagnostic on that fixture, including D-IL-V9-rb".
- r5 also requires a hard ARMED gate. Its "On any failed precondition, record FAIL and skip the test start and transition assertion" and "Make `D-IL-ARMED-armed-before` a hard gate" are in g27i (r16b). **The ordering alone does not satisfy r5; r16b is required.**

### r16c: contract r3.3. PASS (byte-exact)
I compared the contract with my own script, decoding both files as UTF-8:
- the r5 **Formal Clone A** row (ruling line 13, 1590 chars) occurs exactly once in r3.3 and 0 times in r3.2;
- the **Authorized HALT-held diagnostic clone** row (line 14, 1684 chars) likewise occurs once in r3.3 and never in r3.2;
- the **Common probe acceptance** text (line 16, 1504 chars, including its `> ` quote marker) also occurs once in r3.3 and never in r3.2. It sits immediately below the §7.2 A27i table, as the ruling directs.

The r3.2 Formal Clone A and diagnostic rows were removed. The remaining diff consists only of:
- the revision label 3.3 in the header and footer;
- an r3.3 authority line;
- an r3.3 change log;
- a note on the A27i heading;
- a §9.1 r3.3 paragraph.

The file is LF with no BOM.

Ruling line 18 ("Formal V9-3-interlock and V9-8 retain their §7.3 ... no formal V9 credit ... UNVERIFIED") is not a contract insertion instruction. It is paraphrased in §9.1 r3.3, and §7.3 is unchanged. That is acceptable.

### r16d: g07i. PASS
- **`judge_nodes`.**
  - The sed now uses a `|` delimiter: `$T` contains `/`, which made the old `s/.../` an invalid command.
  - Dots in `$T` are escaped.
  - A grep with no match is not an error (`|| [ $? = 1 ]`).
  - A real grep, sed or tail error sets `jok=0`, which forces FAIL. A missing or empty capture also FAILs.
  - The verdict is always written; the `$S-nodes` RECORDED row and then PASS or FAIL.
  - The summary is tested with a bash regex instead of a pipe. The pattern now also includes `xpass`.
  - **No new false-pass:** PASS still needs `jok=1`, rc 0, the exact function count, no SKIPPED/FAILED/ERROR/XFAIL/XPASS line, and a clean summary.
  - **This corrects a miss in my r1 and r14 reviews:** under lib.sh's errexit and pipefail, the old sed error aborted `lr` and `ti` before any verdict. That was fail-closed (nonzero exit), but it meant those gates could never pass.
- **`lr`.**
  - A failed copy of the app inventory sets `SC=0`, so the no-cache check FAILs.
  - The pytest capture is removed and then copied with `|| true`; a failed copy reaches `judge_nodes` as missing, which is a FAIL.
- **`l`.**
  - A failure in the app.tar extraction, the new rootfiles.tar extraction, or `test -f $H/deploy/systemd/jarvis-platform.service` sets `CAP=0`. The il_lnodes judge then FAILs on capture.
  - rootfiles.tar holds only repo-root paths (`$RootFilesPaths`: apps, deploy, the runbook, the workflow). It has no `01-CORE-ENGINE/` entries and is H3 hash-verified, so it cannot alter the engine tree under test.
  - Its unit file is the commit's unit of record that `test_l_i2_t19_units_parse` reads. This mirrors A28 r11b.
- **`ti`.**
  - The run refuses (FAIL plus `finish`) if any proof-only b6r1 drop-in exists. It checks `jarvis-platform.service.d`, `jarvis-.service.d` and `service.d` under /etc, /run, /usr/local/lib, /usr/lib and /lib (`20-b6r1-probe.conf` and `*b6r1*`), and also refuses if `/run/b6r1-probe-mode` exists. This blocks literal-OnFailure evidence from a probe configuration.
  - The census guards are sound: any find or parse error, or an empty state, is a FAIL plus `finish`, never a silent abort.
  - Minor: the guard does not cover `/etc/systemd/system.control` or `/run/systemd/system.control` (set-property drop-ins). The kit never writes there. Non-blocking.
- **Not run by me:** `t-g07i-judge.sh`. I reviewed it by reading only. The live D-IL-LIN-L/LR/INTEGRATION rehearsal remains the proof.

### Note for r16b, from the r5 ruling
r5 records that the `identical`/`norb` probes produce `UNCORRELATED_STOP`, an incident and a correlated TRIP. That is the product's ExecStartPreEx command-list attribution check (death-check:652). The kit's r13 expectation of a journal-only REFUSED_START for A27i-2, A27i-3h and D-IL-V9-rb was therefore wrong. I did not catch this in r1; my analysis took the judge's expectations at face value. r16b must implement:
- the probe incident judge (common acceptance);
- the inventory allowance for exactly one incident entry, with A27i-2's record-absence assertion replaced by the baseline comparison;
- probe removal and verification of the production commands before A27i-1 and D-IL-V9-halt;
- the hard ARMED gate.

I will review those when the r16b section appears.

### Verdict r5: PASS
Both r16c and r16d pass, with no new false-pass found. Formal readiness still depends on r16b, on a re-pin review of the amended kit, and on rerunning the affected diagnostic rows, as r5 requires.
---

## r6 - review of r16b (il-lib.sh, g27i-interlock.sh; 2026-12-15; read-only)

Reviewed:
- `guest\il-lib.sh` 10c7a67158ce2942b8cf46b04dbe1aac7d0c9b6d760307fab739257b811b0cd2 (`.bak-r16` 8a310bdd = my r2-reviewed version);
- `guest\g27i-interlock.sh` 40451a3e741d337c43be334f5de9ad2cf4a76a8085c09c8ca7cac17158cc8f2a (`.bak-r16` 4979f91e).

I checked both against COUNCIL-b6r1-interlock-v2-r5 (Common probe acceptance, Kit changes, the ARMED hard gate), DIAG-A27i-5-1215 and DIAG-LIN-1215, and the code and runbook at 1573d9c/b4a6f08. I did not run t_r16b_kit.py (the builder reports 116/116).

### (1) Early stop: no new PASS path
- `adm_skip` returns 0 (skip) only after writing one FAIL row naming the reason.
- `il_adm_established` requires a 32-hex invocation and that the last verdict rows `<start>-start-job`, `-admission`, `-admission-line` and `-record` (PENDING for that invocation on this boot) are PASS.
- Those row names exist exactly as written:
  - `admitted_start` judges with `--start-job=done --admit=ADMITTED`, which produces the start-job, admission and admission-line rows;
  - `il_record $s PENDING` produces `$s-record`.
- When the start is established, `adm_skip` returns 1 and changes nothing.
- The skipped rows (stop window, `-again`, the writer or handler faults, 8d) could only have failed closed without a subject. The skip removes the misleading `-again` PASS on a refused start that was never preceded by an admission.
- Bringing the unit to rest is benign: a stop only if the unit is running, then a bounded wait for the handler, then reset after RECORDED live state.
- **PASS.**

### (2) Probe state
- `il_require_production` runs before A27i-1 and D-IL-V9-halt.
  - A leftover probe at entry is a FAIL, except a RECORDED entry for D-IL-V9-halt, where the D-IL-V9-rb probe is expected.
  - It then removes the probe, requires probe-gone, and checks the production commands (`il_base_ok`).
  - If the configuration is not verified, the start is skipped with a FAIL.
- `step_finish` removes the probe and checks `-end-probe-gone` at every step exit except A27i-6d-pre and A27i-6e-pre. Their -post halves keep the inert-ExecStart revalidation.
- `il_probe_off` runs `stop`, `reset-failed` and `daemon-reload` at step end. That happens after every capture and judge, and on an already-quiescent unit it is harmless.
- **A27i-1 record check vs contract r3.3: consistent.**
  - The r3.3 Formal Clone A row requires "unchanged inventory under Condition 2", which `il_refusal_case`'s `il_inv_compare` provides on every clone.
  - The record-absence assertion is an extra, stricter check. It still applies on Clone A, which is any clone not named `jarvis-b6r1-diag-*`, and whenever the record was absent at entry.
  - On Clone A, A27i-1 runs right after A27i-0, before any fixture release, so the record is necessarily absent.
  - The diag-only branch ("record found at entry unchanged", inode + sha256) is equivalent to what Condition 2 already proves for that entry. It exists only because the diag order runs A27i-1 after A27i-3d's fixture release.
  - No requirement is weakened.
- **PASS.**

### (3) Environment rule: equals the runbook and code name sets
- `IL_ENV_FORBIDDEN` holds exactly the runbook Stage 9i check-4 `reserved` names (b4a6f08 runbook, the "4. Environment files" check). They equal the code's RESERVED, RESERVED_PREFIXES, INJECTION_PREFIXES and INJECTION_NAMES (death-check:114-119).
- Prefix suffixes are `[A-Za-z0-9_]*`, a superset of the runbook's `[A-Z0-9_]*`: stricter, matching the code's `startswith`.
- Every name is followed by `[[:space:]]*=`, so the match is exact. For example, `ENVX=` is not taken for `ENV`.
- The only exemption is the exact names PYTHONDONTWRITEBYTECODE and PYTHONUNBUFFERED, matching the runbook's `allowed` and the code's INJECTION_ALLOWED. Custody now also requires root:root with one link. A failed read is not clean, and no pipeline decides.
- **The flagged `export X=` / plain-line difference.**
  - The kit regex accepts `export`, leading whitespace and spaces before `=`, which makes its name check catch more spellings.
  - It does not itself flag non-plain lines (`export`, continuation).
  - The runbook flags any non-`NAME=value` line, and that runbook block runs verbatim inside `il_install` (Stage 9i) on every install, so non-plain lines are still refused there.
  - There is no broader allowance.
- **PASS.**

### (4) `il_probe_incident_case` vs the r5 Common probe acceptance
| Requirement (r5) | Implementation |
|---|---|
| Effective probe configuration verified before start | `il_probe_on`: `-probe-order` and `-probe-exec` checks (recorded as FAIL rows; they do not gate the start, but any failure fails the step) |
| H0 and R0 verified and unchanged | `il_flags $s-pre`, and `il_flags $s` after the case |
| One start; good cursor-bounded capture tied to unit, boot, start job and invocation | `il_case` (window, bounded 300 s wait for job+handler, capture with both markers, judge with `--boot`, single invocation) |
| Failed start, result exit-code, row precommand source and exit | `--start-job=failed --unit-result=exit-code`; rb: `--pre-exit=4 --refusal=rb`; halt-dc: `--pre-exit=3 --refusal=halt-dc` plus the admit terminal REFUSED_HALT rc=3; exact process classes (`rb-check=1,death-post=1` / `death-start=1,death-post=1`) |
| Zero successful admissions, zero ExecStart | `--admit=none` or `REFUSED_HALT`, forbid `ADMITTED`; `--main=no` |
| One post-stop UNCORRELATED_STOP with exit 1, detail naming the unexpected precommand list | `--poststop=UNCORRELATED_STOP` (exactly one), expect-line on the terminal rc=1, `--poststop-exit=exited:1`, expect-line on the INCIDENT line (`subject=id`, `opened_by=post-stop`, detail `... InsufficientEvidence: unexpected start precommand list`) |
| Zero REFUSED_START terminals or callbacks | poststop class exact; forbid `REFUSED-START`, `CALLBACK ... class=REFUSED_START`, `CLEAN` |
| Exactly one new durable incident (boot, invocation) | census `il_incident_durable`; `il_incident_file` (id = subject = inv, boot, class, opened_by); inventory permit of exactly one new entry |
| HALT then RB confirmed, then one confirmed TRIP and an alert disposition | `--legs=ordered` (each leg once), `--trip-leg=CONFIRMED --alert-leg=NO_TRANSPORT`, handler terminal incident rc 1 plus expect-line |
| TRIP matched to exactly one accepted STATE-WRITER-TRIP (correlation ID, peer PID, reader UID, code=TRIPPED) | `--trips=1`, writer-trip-peer, writer-trip-correlated, trip-child-uid (`--jarvis-uid` passed by `il_case`) |
| Authenticated DB/witness TRIPPED | `il_tripped $s-readback` |
| Condition 2 inventory and locks; sole permitted non-lock delta = the new incident entry | `il_inv_compare ... $IL_INV`: the permit requires `incident-<inv>` absent before and root:root 0600, 1 link, regular, no ACL after; it is removed only from a filtered copy, then the unchanged rule runs. Applied to both the kit and the runbook-tool snapshots. If not permitted, the unfiltered compare also FAILs |
| Admission record preserved as found; no PENDING or CLEAN; markers unchanged | `il_rec_id` before/after (absent, or inode + sha256), forbid CLEAN and ADMITTED, marker dir in the exact compare |
| Fail on missing, ambiguous, invalid or extra evidence | every arg is exact; a missing row is a FAIL; `IL_INV=None` makes the permit FAIL |

- **Baseline-relative on a tripped fixture.** "One new incident" comes from the pre/post inventory and the census for this invocation. "One TRIP" is counted in this window only. Read-back requires TRIPPED, which a pre-tripped writer also shows, but per r5 that is acceptance evidence alongside the correlated TRIP in the window, not the proof by itself.
- **Live-confirmation risks (false-FAIL only):**
  - the exact INCIDENT detail text, and whether the handler re-journals an INCIDENT line (the expect-line requires exactly one);
  - the REFUSED_HALT class name.

  The builder modelled these on the code and the rehearsal verdict rows, not on journal JSON.
- **PASS.**

### (5) D-IL-ARMED hard gate
- `il_status D-IL-ARMED-before` produces `-before-auth`. The `-armed-before` check requires ARMED/ARMED/false.
- If either row is not PASS, the step records a `D-IL-ARMED-transition` FAIL and skips both the start and the transition assertion, as r5 requires.
- The transition is a check that needs all 20 named rows to be PASS (last row of each name) and the read-back TRIPPED/TRIPPED/`writer_latched=true`. I verified that the row names exist with exactly these spellings:
  - from the `gate_incident D-IL-ARMED-a` judge: start-job, pre-exit, admission, no-admission-line, post-stop, no-main-execution, incident-correlated, incident-ordered, leg-halt, leg-restart-block, leg-trip, writer-trips, writer-trip-peer, writer-trip-correlated, trip-child-uid;
  - from `il_incident_durable`: `-a-durable`;
  - from `il_tripped`: `-a-readback-auth` and `-a-readback-tripped`.
- A missing row is a FAIL. Capture or invocation failures make the judge rows missing or FAIL, so the transition cannot PASS without the same test's evidence.
- **PASS.**

### Verdict r6: PASS
I found no new false-pass path. The r16 kit below has been reviewed for the re-run of the affected diagnostic rows, as r5 requires. Formal proof still requires those reruns to pass live.

**Reviewed kit, current hashes (r1..r6 reviews).**

Interlock and changed files:

| File | sha256 |
|---|---|
| guest/il-lib.sh | 10c7a67158ce2942b8cf46b04dbe1aac7d0c9b6d760307fab739257b811b0cd2 |
| guest/g27i-interlock.sh | 40451a3e741d337c43be334f5de9ad2cf4a76a8085c09c8ca7cac17158cc8f2a |
| guest/ilj.py | 3e517347662189087d9a8b8d22544db32052399891614dbeaca926ac17ddc74e |
| guest/lib.sh | 04670fe995b2aa98ff5c47eae9f482d3b99767337e6c62bbe2c60f2f3200d9bd |
| guest/g14-writer.sh | b8b73fc6302402cef4c099694e7342c0d0bc54a4ee7fce2ef28f5266c5ef6f02 |
| guest/v9-03-release.sh | d1760313a196b5f789273818daa229cb51625b5270cc92243e8be1d8ea94b150 |
| guest/jarvis-death-check-admit-fixture | 61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915 (pinned in REVIEWED-INTERLOCK-SUMS.txt) |
| guest/il_alertctx.py | 8040c0aa7a7f2436e48e984e22d49218c72cebac77eebbcda6a052f14cb5a6e0 |
| guest/g07i-interlock-linux.sh | 152740415d746af3b35cf8d48857b6134027e5df4807a7efcda91898bfe810e6 |
| guest/il_lnodes.py | 6061c727cd8e08830222f4cae1d5b2d38d42d5a7151bf2fae506b4d86195fec1 |
| guest/ilfix.py | 8ece2a1cb87008a2e0438d8cc78f9554e162446295a1481ade3f743396855e0d |
| guest/probe_daemon.py | fa72547a18064199261d7db134a4629e20bafc9279c1cbbe468e71c55bc4a1a6 |
| guest/gd-stoporder.sh | 8589aa09a585013009f602412ee0aef846f8cf237f1b8381b433f837d08fd981 |
| guest/gd-alertctx.sh | 0ce83cdff80aa75152dd3a345eee379f558d116a0128b6ee8ac9984ef329c0a1 |
| guest/v9-01i-interlock.sh | 964e4f60b3feb0ca44c5354fe0e9b2b591a2ec2d3f1037ebc73b235162cf3bdc |
| Invoke-B6R1-Diag.ps1 | 4d240f11e372ec1d92ecc7e3482388eeee05dfbffac3b3fa44ddeae749f6c637 |
| Invoke-B6R1-CloneA.ps1 | e4cac606490eea9150e762632f32abf1a43e41ff7768d820b37e917abeeb99a7 |
| Invoke-B6R1-CloneB-V9.ps1 | 3a435c2b82f0e7078446e3594923b992bcba064ff9240801a21039bdf19d01d0 |
| lib\B6R1-Common.ps1 | 11e2bd071763e19259550482674ea4d621780279d73b3ac799507e2800d938f0 |

- **Unchanged pre-interlock guest files** (g00-g29 except g07i/g14/g27i, census.py, helpers.py, hbstate.py, proofclient.py, gd-census/enforce/syntax, v9-00/-01/-reassert). They are as shipped in the proven 3dd8b5b kit, and were in scope only for HALT/VM-safety and pipefail sweeps.
- **Out of this statement:** the live-test harness (t-live.sh, t-static.sh, Test-InterlockKit-1212.ps1 r15c deltas; t_r16b_kit.py). These are not kit files and are not reviewed after r15a.
---

## r7 - review of r16t8 (ilj.py HALT pre-command cmdline; 2026-12-15; read-only)

Reviewed:
- `guest\ilj.py` e019d9e5513be397cb22f5a8e9024de439bfb18d22e65ab78799591d47a99303 (`.bak-r16t8` 3e517347 = my r3-reviewed version);
- `t_ilj_cases.py` 8578df6aac8382c7ebf4c8a608d0d58765abc1b61abed6436354a327ff3689b6.

I re-ran the cases on copies: **SUMMARY 113/113 OK**.

### What changed
`HALT_PRE_PREFIX` (a `startswith` test) was replaced by an exact membership test: `_CMDLINE in HALT_PRE_CMDLINES`, still together with `sh_context_ok` (the `_EXE`/`_COMM` consistency check). Nothing else changed: the no-cmdline exact-message branch, the PID and stream uniqueness demotion, the exited/3 requirement and no-main-execution are all unchanged.

### Correctness against the reviewed unit and the live capture
- `HALT_PRE_ARGV` equals the unit's HALT line split as systemd splits it: `/bin/sh`, `-c`, and the single-quoted script.
- That `ExecStartPre=/bin/sh -c '...'` line is byte-identical at aa265c2, 1573d9c and b4a6f08 (checked with `git show`).
- I extracted `b6r1proof/T8.journal.json` from `pt\iltest-r16-1\live-out.tar`. The live entry is:
  - `_CMDLINE='/bin/sh -c "if test -f /etc/jarvis/HALT; then echo \"JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present\" >&2; exit 3; fi"'`
  - `_EXE=/usr/bin/dash`, `_COMM=sh`, one stream.
- It equals the second accepted form exactly, and `classify_proc` now returns `halt-pre`. This confirms the builder's root cause: the old prefix test failed because of the quotes.

### Quoting rule (general vs this string)
- journald (systemd 255) builds `_CMDLINE` with `get_process_cmdline(..., PROCESS_CMDLINE_QUOTE)`. That quotes an argument with double quotes when it contains whitespace or a shell-special character (`` "\`$*?['()<>|&;! ``), and backslash-escapes `"`, `\`, `` ` `` and `$` inside the quotes.
- The kit's form quotes only when the argument has a space, and escapes only `\` and `"`. **That is not the general rule. For this fixed argv it gives the same string:**
  - `/bin/sh` and `-c` contain no special character;
  - the script contains spaces (so it is quoted under both rules) and `"` (escaped under both);
  - it contains no `$`, backtick or backslash.
- The live capture confirms the output. Since only this one constant argv is ever matched, the general rule is not needed.
- If the reviewed HALT line ever changes, for example to contain `$`, the mismatch fails closed: the line would be classed `main` and the row FAILs. The constant must then be re-derived. The comment ties it to aa265c2.

### False-pass analysis
- **Only the two exact strings are accepted:**
  - the space-joined argv;
  - the journald-quoted argv.
  No prefix, suffix or near match is accepted.
- **Could a real main line reach `halt-pre`?** Only if the process were literally `/bin/sh -c '<the reviewed HALT script>'` with a non-contradicting `_EXE`/`_COMM`. Such a process is functionally the HALT pre-command.
- **Even then, the remaining strictness still applies:**
  - the line must be the only entry for its PID and stream;
  - `--refusal=halt` needs exactly one manager ExecStartPre exited/3 record;
  - no-main-execution also requires no ExecStart exit, no Started message and no unattributed unit entries.
- A shell main with any other cmdline (the T6 positive control, or a `dash` main echoing the HALT text) stays `main`, as the cases show.
- No strictness from r15b is lost.

### Verdict r7: PASS
The r16t8 change is a strict narrowing, from a prefix match to two exact strings, and it is correct for the reviewed unit on systemd 255 as the live capture proves. There is no false-pass. The reviewed-kit list in r6 is superseded for this one file: **guest/ilj.py e019d9e5513be397cb22f5a8e9024de439bfb18d22e65ab78799591d47a99303**.
---

## r8 - review of r17a (ilj.py per-source incident order) and r17b (Diag S12-detect) (2026-12-15; read-only)

Reviewed:

| File | sha256 (new) | Backup |
|---|---|---|
| `guest\ilj.py` | e03ab240007577b8e234812fbb3421c20990fdea3718ad706ead5bb47a2df57c | `.bak-r17` e019d9e5 = my r7-reviewed version |
| `t_ilj_cases.py` | 53fc9ec4fb623ae21768b3e54d79e47aa12e841e4ea82aaf7c4a886151a8c2ee | - |
| `Invoke-B6R1-Diag.ps1` | 73d0c090e8a942e30525f110ffc12863358118e5058cf4e03bd0ed88bc098923 | `.bak-r17b` 4d240f11 = my r5-reviewed version |

I re-ran the cases on copies: **SUMMARY 126/126 OK**.

### r17a: per-source incident order. PASS
- **Scope.** The new branch runs only when `--legs=ordered` **and** `--admit=incident`. In the kit, that means `gate_incident` and `refused_again` only (start-gate incidents: A27i-3a/3b, D-IL-ARMED-a, the `-again` rows, 6e-next).
- **Other `ordered` calls are unchanged** because they pass `--admit=none`, `ADMITTED` or `REFUSED_HALT` and so keep the old rule:
  - `incident_args` (A27i-5/6/7/8c, 8d W1);
  - `il_probe_incident_case`.
- **The rule.** Every incident line of the invocation (unit) and of its handler invocation is tagged with its source, using the PID's process class from `proc_lines`, which includes the r15b demotions. Then all of the following must hold:
  - the admission (`death-start`) sequence is exactly [incident, HALT, RESTART_BLOCK];
  - the post-stop (`death-post`) sequence is exactly the same;
  - the handler sequence is exactly [TRIP, alert, HANDLED];
  - there is no incident line from any other source (`other` empty);
  - the sources appear in phase order: all admission lines, then all post-stop lines, then all handler lines;
  - every HALT and RESTART_BLOCK line is CONFIRMED;
  - exactly one incident class appears;
  - every line carries id = the invocation.
- **Unchanged.** The `leg-halt`/`leg-restart-block` rows, `--trip-leg`/`--alert-leg` (first occurrence), writer-trip count, peer, correlation and child-uid checks are untouched.
- **False-pass analysis.** The old rule required each flag leg exactly once in journal order. That is impossible for an admission-opened incident, because the code journals the header and both flag legs again when post-stop re-opens the existing incident. So the old rule false-FAILed on every start-gate incident; the r14-era rehearsal shows `incident-ordered` FAIL on all four real captures.
- **The new rule is strictly tighter in every other respect:** exact sequences per source, no foreign source, phase ordering, one class, one id.
- **The one shape the old rule accepted and the new one rejects** is single journaling (admission only, no post-stop re-open). The code at aa265c2 never produces it for this path, and if it ever did, the new rule fails closed. No shape that the old rule rejected is accepted now, except the double journaling that the code mandates.
- **Real captures.** I ran the judge, with the `gate_incident` arguments, on the four start-gate captures in `runs\jarvis-b6r1-diag-261215b-20261214T205130Z\out\b6r1-guest-logs.tar`: D-IL-ARMED-a, A27i-3b, A27i-3b-again and A27i-6e-next.
  - **New ilj.py: zero FAIL rows on all four.** Each shows admission [incident, HALT, RB], post-stop [incident, HALT, RB], handler [TRIP, alert, HANDLED], phased, one class, id = the invocation.
  - **Old ilj.py:** `incident-ordered` FAIL on all four, confirming the false FAIL.
- **Observation (not kit; DIAG2 s2, product layout defect pending Council r6).** The `-again` and 6e-next incidents carry class `RECORD_RESIDUE`, not the expected unresolved-record class. `refused_again` and `gate_incident` do not pin the incident class. After the r6 product fix, consider pinning the expected class per row: `RECORD_MISSING` for 3a, `UNRESOLVED_INVOCATION` for 3b, 6e and the `-again` rows.

### r17b: D-IL-S12-detect expectation. PASS
- **Contract basis.** Contract §4.8 (line 943) says: "At S5, run both step 13 probes and all read-only parts of step 14, including the full C8 inventory ... A step 13 or 14 failure exits 4." A residual interlock file is a C8 (step 14) finding, so the correct expectation is exit **4**, not 1. My r1 review accepted "exit 1" without checking; that was an error.
- **Real evidence.** `28-D-IL-S12-detect`: exit 4, stdout exactly `STOP: B0 finding at the final inventory: present: /usr/local/libexec/jarvis-restart-block-check`.
- **The new check is specific:** exit 4 **and** stdout containing both the `STOP: B0 finding at the final inventory: ` prefix and `present: /usr/local/libexec/jarvis-restart-block-check`.
  - Exit 4 alone would also match "unrecognized or unsafe state", for example the tripped witness that A27i-9-verify produces. The STOP-line requirement prevents that from being accepted as the residual detection.
- **Scoping.** The extra check is keyed on the step name `D-IL-S12-detect` (previously on `$want -eq 1`).
  - `A27i-9-verify` (want 4) is still judged on its exit code alone, as before.
  - `D-IL-S12-verify` (want 0) still needs `VERIFIED`.
- **Evidence source.** The check now reads stdout only (previously stdout+stderr). The real output is on stdout and stderr is empty, so a stderr-only message would FAIL, which is fail-closed.

### Verdict r8: PASS
r17a and r17b add no false-pass. The reviewed-kit list (r6, r7) is superseded for:
- **guest/ilj.py e03ab240007577b8e234812fbb3421c20990fdea3718ad706ead5bb47a2df57c**;
- **Invoke-B6R1-Diag.ps1 73d0c090e8a942e30525f110ffc12863358118e5058cf4e03bd0ed88bc098923**.

A further round is expected after Council r6 (product layout fix for the admission defect, possible kit path changes).
---

## r9 - review of r18/r19 (Council r6 layout, r6 gate, derivatives, r7 negative control) (2026-12-15; read-only) - PARTIAL, r20 pending

Rulings: COUNCIL-b6r1-interlock-v2-r6, -r7, -r8 (r8 arrived during this review; it adopts option (b), an in-process mount observation in the admission derivative's loader). Product candidate: `59e9863`.

Diffed against `*.bak-r18`, which are the files I reviewed in r6-r8:

| File | sha256 (current) |
|---|---|
| il-lib.sh | 9558dc0b98bb9a9a8d782e6a6716ad83cb34a2fbe02938bd8969bba6d4a974db |
| ilj.py | a8272b3059205c069dd8fc0e36c209ff730cf0737421cfcc950c281bd3f95e84 |
| g27i-interlock.sh | 022128bd0b7632fcd404238348283c51f43098e8cb26719f31a1f4acfd7df174 |
| g07i-interlock-linux.sh | 367aa6592d077661311d5f7d50ca3f70a81001408069ca7c0caa314488bb1e55 |
| g18-units-halt.sh | 6b748e94180d8b6a1ec54ee566d40cde86adc2c08c4770b52c35fd64eff74c09 |
| v9-01i-interlock.sh | 9b69b9606d6d71100923b2d480ca06c5351c7ca866346646299bf54068856793 |
| lib.sh | a94dcc5fa2e2920f6797e4b16f1c61302cacdf6d45918891ca0771750f50aba8 |
| il_alertctx.py | 5d807a30c631afb1e57ac35eebd0ebeebcecf62298d8cb17336ae23ab67a6bdf |
| Invoke-B6R1-Diag.ps1 | 794c52100317b76ff8ed371339225a85306249d4a1f1815f888e299b5a7e57ab |
| lib\B6R1-Common.ps1 | 19bf4f1ae045ed56caa2eb3809c81222105aa13af9419eca007ea63b992ebbc4 |

New files, also reviewed:

| File | sha256 |
|---|---|
| gd-r6neg.sh | 377eff61... (r19 version) |
| il_r6neg.py | f8c6dd22... (r19 version) |
| jarvis-death-check-r6-admit | 14c05fa3... |
| jarvis-death-check-r6-poststop | f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c |
| build-r6-derivatives.py | a95d1b5c... |

**Product files at 59e9863.** The deployment blobs and the unit of record are byte-identical across eba4271, 0539fc0 and 59e9863, checked with `git cat-file`. Between 0539fc0 and 59e9863 only the integration test, test_cp0708_enroll.py, the README and the runbook changed. The integration-test change keeps both r6 test functions and every env name: it adds a `/var/lib` view entry, LF SHA-256 pin comparison, and a watch-error assertion.

### Layout paths
- `IL_ROOT=/var/lib/jarvis-interlock-v2`, `records`, `clean-exit`, and the legacy record and marker directories match the r6 §1 table and the runbook live assignments.
- I searched the guest kit for remaining legacy path uses. Only the following remain, all as intended:
  - the legacy constants;
  - comments;
  - recorded-only `stat`/`ls` in A18 and V9-1i;
  - il_alertctx mount evidence;
  - g19 Night Shift, whose own reviewed settings r6 leaves unchanged.
- The effective platform checks are exact:
  - `il_rwp_exact`: exactly the five write paths, each once, no `-` form;
  - `il_marker_env_exact`: exactly one `JARVIS_CLEAN_EXIT*` token, equal to the reviewed value;
  - `no-mount-override`: no ReadOnly, Inaccessible, Bind, BindReadOnly, TemporaryFileSystem, Exec or NoExec paths.
- A18 checks that the base unit has exactly the four base paths. A17_RWP no longer carries the legacy directory.

### Inventory mount IDs and lock census (r6 §4)
- `_mnt_id` reads `/proc/self/fdinfo` mnt_id from an `O_PATH|O_NOFOLLOW` descriptor and re-checks dev+inode against the `lstat`. A failure becomes a scan error, which invalidates the observation.
- `mnt_id` is now part of:
  - parent identity;
  - every entry's metadata, so entries are compared exactly;
  - the shallow-parent children (identity, custody and mount ID; nlink, size and times excluded);
  - both lock rules: a new lock must be root:root 0600, 1 link, no ACL, on the record directory's dev **and** mount ID; an existing lock keeps every field.
- `inv_layout` checks the following in **both** captures of every unchanged-inventory comparison, and in empty mode at Stage 9i and reinstall:
  - the parent is root:root 0755 with exactly the two children;
  - each child is the same object (dev, inode) as scanned;
  - the custody is exact and there is no ACL;
  - parent and children have equal mount IDs, never inferred from st_dev;
  - the legacy W8 record directory is absent, or an empty root:root 0700 directory;
  - the legacy marker directory is absent.
- **PASS.**

### C8(d), both paths and legacy
- `il_c8_absent` adds `$IL_LEGACY_REC` and `$IL_LEGACY_MARKDIR` to the absence list. It keeps the new `last-invocation`, the alert template (r7 item 4) and the drop-in search directories.
- `IL_C8DIRS_PY`, run over a no-follow inventory, refuses any of the following:
  - scan errors;
  - a parent that is not root:root 0755;
  - unexpected parent entries;
  - a child with wrong custody, wrong mount ID or any entry (locks included);
  - a legacy record directory that is not an empty root:root 0700 directory;
  - a present legacy marker directory.
- Minor (non-blocking): the legacy W8 directory's mount ID is not compared with anything. Contract C8(d) asks for "custody, mount and ACL checks" on present directories. For a single W8 directory, "mount" can only mean a recorded value, so add it to the evidence.
- **PASS.**

### D-IL-S12 residue controls (r6 §4)
- Each of the four controls behaves as follows:
  - it runs after `unplant-1` has removed the helper residue;
  - it plants exactly ONE object, refusing to plant over an existing object, and creates missing directories with recorded custody;
  - it requires the drop-in, both helpers and the alert template to be absent (direct C8 regression);
  - verify must exit 4 **and** `Test-StopNames` must find a `STOP: B0 finding at the final inventory: ` line naming the object as a whole path token, or its directory plus its entry name as whole tokens;
  - `unplant-N` removes the planted files and created directories in reverse order and re-proves C8(d) clear.
- `D-IL-S12-verify2` then requires exit 0 and `VERIFIED` before the reinstall.
- The four objects are the new record, the new marker (jarvis-owned), the legacy record, and the legacy marker directory.
- Minor (non-blocking): the dir-plus-leaf alternative in `Test-StopNames` is looser than an exact path match. It is acceptable because only one residue is planted at a time and C8 is proven clear between controls. Tighten it once the reviewed enrollment wording is fixed.
- **PASS.**

### SHA_UNIT, the review record and Get-InterlockReview
- `il_install` fills `SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256` exactly once from the record's repository-root line (`il_reviewed_root`, exact path) and checks the installed `/etc/systemd/system/jarvis-platform.service` against it before Stage 9i runs. Any mismatch stops Stage 9i. This is r7 item 5.
- Get-InterlockReview:
  - parses `deploy/systemd/jarvis-platform.service` only as a repository-root path (an `01-CORE-ENGINE/` prefix is refused) and compares it to `git show <commit>:deploy/systemd/jarvis-platform.service`;
  - `-WithR6Derivatives`, used by the Diag rehearsal only, requires both `kit/jarvis-death-check-r6-*` lines, compares them to the kit files and ships them;
  - refuses duplicates.
- On the guest, `il_r6_derivatives` re-checks that the normalized record has exactly one line per derivative, then checks custody (root:root 0755, 1 link), bytes == pin, exactly one `UNIT = "b6r1-r6-platform.service"`, and no symlink in the path.
- **PASS.**

### r6 gate (g07i `r6`)
- **Nodes:** exactly the three node IDs at 59e9863: `test_r6_platform_namespace_admission_and_clean_exit` and `test_r6_negative_child_bind_is_refused_before_the_record_transition[records|clean-exit]`.
  - The collected set must equal them.
  - Exactly 3 PASSED lines, 2 functions via `judge_nodes`, and rc 0 are required.
  - A skip, failure or failed capture is a FAIL.
- **Env** equals the product's names exactly: INTEGRATION, R6, R6_UNIT, R6_ADMIT(_SHA256), R6_POSTSTOP(_SHA256). The SHA values come only from the verified record.
- The case runs from a root-owned private tree (app.tar + rootfiles.tar), because BASE_UNIT is repo-relative.
- `ti` selects the five r2 functions by explicit node ID, so the r6 nodes are never collected there.
- **PASS** (needs live proof).

### Derivatives (r7 item 3): I rebuilt them myself
- I ran `build-r6-derivatives.py` on the **59e9863** `jarvis-death-check` blob (f36d94bc..., extracted by me with `git cat-file`) and the r2 fixture (61923c88...). I got **byte-identical** outputs:
  - admit 14c05fa3a248bd3feca74251b98314c707185415aa05ecc24b4fa9edf9ec5c8e;
  - poststop f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c.
- **Candidate delta: exactly one line per mode.**
  - `admit()`: `manager_identity(UNIT, environ)` -> `manager_identity("b6r1-r6-platform.service", environ)`.
  - `post_stop()`: the same substitution.
  - The candidate's `UNIT` global, and with it the record, marker, incident and journal unit, stays `jarvis-platform.service`.
  - Each derivative refuses unless its call site occurs exactly once.
- **Derivative vs the r2 fixture.** The changes are:
  - `SELF` (its kit path);
  - the fixture-level `UNIT` literal, used only by the effective-command `systemctl show`;
  - the in-memory replacement after the candidate hash check;
  - for post-stop: argument `--post-stop` only, the check moved to `ExecStopPost`, and the entire flag-observation substitution **removed**.
- **r2 Kit B-1 limits are kept:**
  - custody of SELF, candidate and helper;
  - the anchor root:root 0700 with only its allowed entries;
  - clone identity `jarvis-b6r1-(a|diag)-*` and no V9 marker;
  - the candidate hash from the anchor;
  - the inert ExecStart.
- **Admission** keeps both r2 flag observations, with the real flags verified before each.
- **PASS** for the post-stop derivative. The admission derivative is superseded by r20 (Council r8: in-process mount emission in its loader) and is **not pinned here**.

### r7 item 1 negative control (gd-r6neg.sh / il_r6neg.py, r19 versions)
- Every r7 element except the mount-ID capture is implemented:
  - order after D-IL-ARMED and the positive r6 case (isolation);
  - the actual `ExecStartPre=+` derivative, with the fixture's initial-only observation (`["initial"]`) and the real flags held;
  - a RELEASED record and empty marker directory at entry, from the kit reset;
  - the product's own `platform_properties()` with no BindPaths of its own, plus exactly one `BindPaths=` self-bind;
  - an invocation-correlated `REFUSAL class=ADMISSION_ERROR` whose detail names the child and "mount";
  - the admit terminal `ADMISSION_ERROR rc=1`;
  - exactly one failing ExecStartPre exited/1 and a failed start job;
  - no Started message and no probe main line (plus `ExecMainPID=0` as corroboration);
  - no ADMITTED line and no writer TRIP;
  - the record bytes and identity (inode + sha256) unchanged and still RELEASED. A publish-and-restore would change the inode, so it is caught;
  - the marker inventory empty and unchanged;
  - only `incident-<inv>` may appear;
  - refusal-side incident and PERSIST lines kept as INFO and the census RECORDED;
  - flags checked before and after.
- **The mount-ID capture:** r19 captures mount IDs in a separate `+` probe process. Per Council r8 that is supporting evidence only, because each `+` command gets its own mount namespace. The gate must use the admission process's own emission: **r20**.
- **Clean-state reset (`il_fix_release`): safe; it cannot mask evidence.**
  - It runs at the start of each case, after the previous case's verdicts, captures and census are written.
  - It **moves**, never deletes, every record and marker entry into a fresh collision-safe root:root 0700 archive.
  - It records the census before and after.
  - It requires census rc 0 and the RELEASED record after the reset.
- **Accepted in my view:** the same clone with a verified reset satisfies "a clean disposable starting state for each case", since the incident and record evidence is preserved in the archive and in `$OUT`. A fresh clone per case remains the stricter alternative.

### Incident class pins and Clone A A27i-3 archiving
- `--incident-class` requires every incident header line of the invocation to carry the class, with at least one line. The durable census class is pinned too:
  - `RECORD_MISSING` for 3a and D-IL-ARMED-a;
  - `UNRESOLVED_INVOCATION` for 3b and 6e-next.
- I accept the builder's correction of my r8 suggestion: the `-again` rows meet the first incident's own file, which is residue, so the class there is `RECORD_RESIDUE`. They stay unpinned because no contract row names a class for them.
- On Clone A, `il_fix_archive` runs before 3a. It archives the A27i-2/3h/3c incidents (moved, not deleted, after their own verdicts) and writes no record, so 3a tests the missing record itself. The `-archived` check requires only locks to remain and the marker directory to be empty.
  - Minor: the check's `ls -A` runs in `bash -c`, so a missing directory would read as empty. A missing record directory would still make the 3a class pin FAIL (fail-closed).
- **PASS.**

### Other notes (non-blocking)
- The Diag row text for `D-IL-R6-ADMISSION` still says "every non-r2 test of the integration file". It is stale; the gate uses the exact node IDs.

### Pins computed by me for the reissued record (59e9863; LF; git blob bytes)
```
0f81cfce98b24f10d9c6fb209b1b28cde362b169b3e829b07c4a7f0f0943c711  deploy/cp0708/jarvis-restart-block-check
f36d94bc602bdfdc81b17a323250b5bbc9bacb1bf804e26d5d226866cce40bc2  deploy/cp0708/jarvis-death-check
df03f6b1fc25a91185dfab1aec32086109464417a83d0e5a64f9e14ced734782  deploy/cp0708/jarvis-halt-alert@.service
6346f3daa43a44b53d1298048f755ef50639e2df58fefecad921366d486b747e  deploy/cp0708/10-cp0708-interlock.conf
7845cad01c6197d4b12491c4b9a50a25d0004bd2f6a33da9cc521514e4dad1d5  deploy/systemd/jarvis-platform.service
61923c8889a6b7d1bb82a9fdb35408cc49d3552d2fd24999daa0ba9a50ba6915  kit/jarvis-death-check-admit-fixture
f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c  kit/jarvis-death-check-r6-poststop
```
- The `kit/jarvis-death-check-r6-admit` line is **withheld until the r20 admission derivative is reviewed** (Council r8).
- For information: enrollment executable at 59e9863 is e4023016a1cb49c024203ee226cd3bf8fb1be095997a7798ec4d8242cb1cbfbf. It goes in the drivers' `-ReviewedEnrollSha256`, not in this record, and its review belongs to the separate code reviewer.
- `REVIEWED-INTERLOCK-SUMS.r6.txt` has **not** been written yet.

### Verdict r9 (partial): PASS for everything reviewed above
Pending: the r20 delta (admission derivative, gd-r6neg.sh, il_r6neg.py), then the reissued record.
### r9 completion - review of r20 (Council r8 in-process mount evidence) and the final r9 verdict (2026-12-15)

Reviewed:

| File | sha256 | Backup |
|---|---|---|
| guest/jarvis-death-check-r6-admit | 3898986c5e788af3c354de6eb1653aebec3f6348634862ac52a4328f3c4ff1b5 | `.bak-r20` 14c05fa3 |
| guest/jarvis-death-check-r6-poststop | f500bab41cc1731a8f4f57bbaaaafb67199ed2c1d9196efd498ea44664d0043c | unchanged |
| guest/gd-r6neg.sh | e4d3cfa2a35f009159bd03ed26ace84d280c8d91947db7756b1a9dcbc737e829 | `.bak-r20` 377eff61 |
| guest/il_r6neg.py | 1bae0ab795358a0705024476d01d336cc03aa6dac67dec46daed8932ce76410a | `.bak-r20` f8c6dd22 |
| r6-derivatives/build-r6-derivatives.py | daf7850ab7e1c2d8268bd5b9e49f2a1bac6b298cab2c8c39db977befa70346f7 | - |
| t_il_r6neg_cases.py | e19d22d556d23065282b06a6669b44650df6d37bf0d90314ba802adabf23f7f3 | - |

I re-ran the cases on copies: **78/78 OK**.

**Rebuild.** I ran the r20 generator on my own extraction of the 59e9863 `jarvis-death-check` blob (f36d94bc) and the r2 fixture (61923c88). It gives byte-identical derivatives: admit 3898986c..., poststop f500bab4.... `candidate-admit.diff` and `candidate-poststop.diff` are still exactly one line each, the identity literal. The candidate's in-memory delta is unchanged.

**Admission derivative vs r19 (Council r8 "Allowed change"): conforms.**
- **One added function, `mount_observation()`.** Its behaviour:
  - it opens `/var/lib/jarvis-interlock-v2` with `O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC`;
  - it opens `records` and `clean-exit` with the same flags **relative to the parent descriptor** (`dir_fd=parent`);
  - it reads `st_dev`/`st_ino` with `fstat` and `mnt_id` from `/proc/self/fdinfo/<fd>`;
  - it closes every descriptor in `finally`;
  - it returns one JSON object (observation `r8-admission-mounts`, version 1). Any error becomes `{"error": ...}`; it never raises.
- **Placement:** after the custody, anchor, clone, candidate-hash and effective-command checks and the fixture banner, and immediately before `raise SystemExit(module.main([], os.environ))` in the same process.
- **Emission:** exactly one stderr (journal stream) line, `B6R1-ADMIT-MOUNTS <json>`, wrapped in `try/except: pass`. A collection or emission failure therefore leaves the candidate's execution and result intact. The kit check then FAILs on the missing, malformed or `error` observation.
- **Nothing else changed:** fixture limits (r2 Kit B-1), the two flag observations, custody and the single candidate identity delta are all as before.
- The post-stop derivative is unchanged.

**Gate (il_r6neg.py / gd-r6neg.sh) vs Council r8.** The judge implements the following:
- `mount-observation`: exactly one well-formed observation in the whole capture, with no `error` and integer dev/mnt_id for parent and both children.
- `mount-observation-same-process`: one identical (`_PID`, `_BOOT_ID`, `_SYSTEMD_UNIT`, `_SYSTEMD_INVOCATION_ID`) for the observation, the single refusal and the single admit terminal, with unit = the transient unit and invocation = the window's single invocation.
- `mounts`: the exact r8 replacement sentence. The bound child has the parent's st_dev and a **different** mount ID; the other child has the parent's st_dev **and** mount ID.
- The separate `+` probe is INFO only. The case "supporting-probe-alone-is-not-evidence" FAILs.
- `refusal`: the detail is exactly `BindingError: <child> directory is not on the interlock directory mount`, class ADMISSION_ERROR, correlated by invocation.
- `admit-terminal`: exactly `class=ADMISSION_ERROR rc=1`.
- `fixture-observations`: `["initial"]`.
- **Manager evidence:**
  - `admission-command-exit`: one `ExecStartPreEx` entry for the admission derivative, flags privileged, exited/1, pid == the observation's `_PID`, which ties the observation to the reviewed command;
  - `pre-start-failed`: one failing ExecStartPre journal exit and one failed job;
  - `no-main-start` (judge and live): ExecMainPID=0, main start timestamp 0, Result exit-code;
  - `no-main-execution`: no Started message and no probe main line.
- No ADMITTED line and no writer TRIP.
- The shell keeps the checks reviewed in r19: record bytes and identity RELEASED and unchanged, marker inventory empty and unchanged, only `incident-<inv>` permitted, both flags held before and after.
- New: before the next reset, the incident JSON is copied to `$OUT` (or the records-bind case records why it is absent), and the PERSIST UNCONFIRMED lines are extracted. The overall PASS requires every gate row above.

**One required fix (non-blocking for the pins, required before the rehearsal row counts).**
- Council r8 requires, for each child: "verify the clean entry state, the effective unit properties, and exactly one configured child self-bind".
- gd-r6neg.sh verifies the *requested* properties: `platform_properties()` carries no `BindPaths`, and the case adds one.
- It does **not** read back the transient unit's *effective* configuration. After the start, and before `reset-failed`, add a `systemctl show -p BindPaths -p BindReadOnlyPaths -p ReadWritePaths -p ProtectSystem -p ProtectHome -p PrivateTmp -p PrivateDevices -p User -p Group ...` check of `b6r1-r6-platform.service` against the reviewed settings, with exactly one BindPaths entry equal to `$IL_ROOT/$CHILD` and no BindReadOnlyPaths.
- Add that row, and `-props-single-bind`, to the final `il_rows_pass` list.
- The mount observation already proves the bind took effect in the admission process, so this is a completeness gap, not a false-PASS. It changes only gd-r6neg.sh, not any pinned artifact.

**Reissued review record written:** `D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.r6.txt` (LF, no BOM, sha256 8666c182e2f82e651c0affea4652f0939012eaa4eeb47aebf1297739ca354895).
- It holds 8 lines, all computed by me:
  - the four deployment blobs at 59e9863;
  - the repository-root unit of record;
  - the fixture;
  - both r6 derivatives.
- It was checked with the exact Get-InterlockReview regexes: 8 parsed, no duplicate, no unparsable line. All three kit pins equal the packaged files.
- The admission derivative pin is the r20 one (3898986c...).

### Verdict r9 (final): PASS-WITH-FIXES
- r18, r19 and r20 kit, the derivatives and the reissued record pass. No false-pass path was found.
- Required before the D-IL-R6-NEG rehearsal rows count: the effective-unit-properties and single-bind read-back in gd-r6neg.sh, described above.
- The minor notes in the partial r9 above remain non-blocking.
- Service enforcement remains UNVERIFIED until the live rehearsal, formal A27i and V9-3-interlock.
---

## r10 - review of r21 (gd-r6neg.sh effective-configuration read-back) (2026-12-15; read-only)

Reviewed:

| File | sha256 (current) | Backup |
|---|---|---|
| `guest\gd-r6neg.sh` | b1627465f8d547e819ca812cb90b7bd04e3e90d0a1209ef71762f071b1d56820 | `.bak-r21` e4d3cfa2 = my r20-reviewed version |
| `guest\il_r6neg.py` | 56d4a67f892a3b4cf2d9245a93b098323fdaae424ef6bb615de1c41edb018249 | `.bak-r21` 1bae0ab7 |
| `t_il_r6neg_cases.py` | c03a825a4c3d19d9093874352691027e972c40e442ebf7606d2ce1809aa228ce | - |

I re-ran the cases on copies: **112/112 OK**.

**Kit identity.** The r21 rehearsal dry run (`runs\jarvis-b6r1-diag-261212-20261214T221937Z-dryrun`, log `r21\dry-DIL.txt`) has kit.sha256 **157bba1c18b3891ead799ab12e6be8d437f3820293945dc28ddb066152c17ad2**, 42 files, FAIL count 0. Every one of the 42 entries equals the current guest file (0 mismatches). That includes:
- fixture 61923c88;
- r6-admit 3898986c;
- r6-poststop f500bab4;
- gd-r6neg b1627465;
- il_r6neg 56d4a67f.

**What r21 adds.**
- `getprops.py` writes the key set: the product's `NAMESPACE_PROPS` plus every key that `platform_properties()` sets.
- After the start and before `reset-failed`, the kit runs `systemctl show` on the transient unit and on the installed `jarvis-platform.service` with the same keys plus BindPaths and BindReadOnlyPaths.
- `il_r6neg.py effective` produces two rows:
  - `effective-equal`: every key is present once on both sides and equal; set-valued paths are compared order-free;
  - `effective-single-bind`: the transient unit has exactly one BindPaths token, `<root>/<child>` (or `src:dst[:opts]` with src == dst == that path), and the platform has an empty BindPaths.
- `props-single-bind`, `effective-equal` and `effective-single-bind` are in the final pass list. A judge rc other than 0, or a check count other than 2, is a FAIL.

**Correct as far as it goes:**
- The name mapping is right for every key that `platform_properties()` can produce at 59e9863. `EXCLUDED_SERVICE_KEYS` drops Type, Exec*, Restart, RestartSec and RestartPreventExitStatus. The base unit plus drop-in yield CapabilityBoundingSet, CPUQuota, EnvironmentFile, Group, LockPersonality, MemoryMax, NoNewPrivileges, PrivateDevices, PrivateTmp, ProtectControlGroups, ProtectHome, ProtectKernelModules, ProtectKernelTunables, ProtectSystem, ReadWritePaths, RestrictAddressFamilies, RestrictNamespaces, RestrictSUIDSGID, SystemCallArchitectures, TasksMax, User, WorkingDirectory and Environment. All of these keep their names in `systemctl show` except EnvironmentFile -> EnvironmentFiles and CPUQuota -> CPUQuotaPerSecUSec, which are mapped.
- Comparing against the installed platform unit is sound: the base unit is pinned (SHA_UNIT) and the drop-in is pinned.
- A property missing on either side FAILs. A `-`-prefixed or second bind FAILs.
- I found no false-pass path.

**BLOCKING (a false FAIL that will hit every live run).**
- `systemctl show` prints **one line per entry** for array properties such as `EnvironmentFiles`.
- The reviewed base unit has two `EnvironmentFile=` lines. A real capture from this kit, `A27i-0.platform.show` in the 261215b diag tar, shows:
  ```
  EnvironmentFiles=/etc/jarvis/jarvis.env (ignore_errors=no)
  EnvironmentFiles=/etc/jarvis/jarvis-platform.env (ignore_errors=yes)
  ```
- `effective()` requires `len(a) == 1 and len(b) == 1` for every key. EnvironmentFiles will always land in "missing/ambiguous", so `effective-equal` FAILs on both D-IL-R6-NEG cases even when the configuration is correct.
- The 112 cases do not catch this because they model EnvironmentFiles as a single line.
- **Fix:**
  - compare the full ordered list of lines per key, requiring a non-empty and identical list on both sides, with order-free comparison for set-valued keys;
  - keep "absent on either side" as a FAIL;
  - add cases with the real two-line EnvironmentFiles shape, plus a doubled or missing entry.
- This is fail-closed, so there is no safety risk, but it blocks the rehearsal row.

**Residual risk (watch live, fail-closed):** `Environment` is compared order-sensitively. The transient assignment order follows `platform_properties()` (base, then drop-in), which should match the platform's merged order.

### Verdict r10: FAIL (one blocking false-FAIL; no false-pass)
- Fix the multi-line property comparison in `il_r6neg.py effective` and add the two-line case. The rest of r21 is correct.
- The 8-line `REVIEWED-INTERLOCK-SUMS.r6.txt` is unaffected: gd-r6neg.sh and il_r6neg.py are not pinned there.
- kit.sha256 will change with the fix (157bba1c... is not final).
---

## r11 - review of r22 (2026-12-15; read-only)

Reviewed packaged files, diffed against `*.bak-r22`:

| File | sha256 (current) | Backup |
|---|---|---|
| `ilj.py` | 13b5aeb18a50bf398f02468143730ac70e79522c633da27344bd069da6f02bd9 | a8272b30 (r18/r19-reviewed) |
| `il-lib.sh` | 47a112628917177e4182343e97305f054932060efbe526ae43119b63c7c82f7e | 9558dc0b |
| `il_r6neg.py` | 3d281ba4041c692cf2dff7a35accbc58ebe1c22b8c44a829781e7ed598d680ef | 56d4a67f (r21) |

I re-ran the cases on copies: t_ilj_cases **163/163 OK**, t_il_r6neg_cases **154/154 OK**. The r6neg cases now include the real two-line EnvironmentFiles shape.

**Exception handling is fail-only.**
- `inv-compare` wraps reading, parsing and judging. On any exception it prints ONE `CHECK|inventory-judge|FAIL|...` row and exits 1, and no other rows are printed.
- `inv-layout` likewise replaces the rows with one `layout-judge` FAIL.
- `il_inv_compare`/`il_layout` turn each CHECK row into a verdict, so an exception always yields a FAIL and can never stand in for or hide a PASS.

**An UNKNOWN uid can never pass custody.**
- `il_lay_args` now passes `UNKNOWN` when there is no jarvis account.
- `inv_layout` records `layout-reader-identity` FAIL and judges marker custody against -1, which is also a FAIL.
- `IL_C8DIRS_PY` calls `int(juid)` without a guard. It raises, the check sees non-`OK` output, and the row FAILs.

**The r10 blocking item is closed (multi-line properties).**
- `parse_show` keeps every line of a key.
- `effective()` compares per key:
  - path-list keys (ReadWritePaths, ReadOnlyPaths, InaccessiblePaths, BindReadOnlyPaths, TemporaryFileSystem, SupplementaryGroups) as the sorted list of all tokens on all lines;
  - EnvironmentFiles as the sorted list of lines, one entry per line;
  - every other key as the exact ordered list of lines.
- Sorted lists rather than sets are compared, so an extra, missing or doubled entry changes the list and FAILs. A key absent on either side FAILs.
- BindPaths counts tokens over all lines. Exactly one self-bind is allowed on the transient unit, and the platform must print exactly `BindPaths=` (empty).
- In the journal judge:
  - single-valued `systemctl show` keys (ExecMainPID, ExecMainStartTimestampMonotonic, Result) are used only when they appear exactly once; a duplicate becomes None, which FAILs;
  - ExecStartPreEx keeps every line, and the admission entry must still be unique.
- **No false-pass found.**

**Harness (not packaged).** t-live.sh 6431c9e7 creates the jarvis account as g01 does, builds the r6 layout with the ruled custody, and stops on legacy directories. I read only the description; the live run will exercise it. It is outside the reviewed kit identity.

**Reviewed kit identity.** The r22 rehearsal dry run (`runs\jarvis-b6r1-diag-261212-20261214T222637Z-dryrun`) has kit.sha256 **da9da4dae509c59e83217ca5cf557b33276ef7b0e876b77bdb527d1f453ea106**, 42 files. All 42 entries equal the current guest files (0 mismatches). `REVIEWED-INTERLOCK-SUMS.r6.txt` is unchanged and still valid, since none of its 8 pinned artifacts changed.

### Verdict r11: PASS
r22 closes r10's blocking false-FAIL and adds no false-pass. The kit identity above (da9da4da..., 42 files) is reviewed for the rehearsal re-run.
---

## r12 - review of r23 (DIAG3 kit fixes + Council r9) (2026-12-15; read-only)

Reviewed packaged files, diffed against `*.bak-r23`, which are my r11-reviewed versions:

| File | sha256 (current) | Backup |
|---|---|---|
| g27i-interlock.sh | 9c0ec72dfe6ff12103489dbf4fd26e08b29582584792ae01615a6bdd6fdf33c2 | 022128bd |
| il-lib.sh | 4aeb436af4a8c47286b67dc368cfe6b15b860304da636e844544f4558cc7f397 | 47a11262 |
| ilj.py | 0f9d14ade3d9c450120107e2a381317846399b5f0e72646f0aee5290b8e8cdb6 | 13b5aeb1 |
| il_r6neg.py | cc67a16424030757b78ab9d1d911d40fe5bc8b3ca55f576eb1c86164743b9ad4 | 3d281ba4 |

**Suites, run on copies:**
- t_r23_diag3.py **33/33**, run on the real diag3 evidence I extracted from `runs\jarvis-b6r1-diag-261215c-20261214T223306Z\out\b6r1-guest-logs.tar`;
- t_il_r6neg_cases **154/154**;
- t_ilj_cases **163/163**.

**New tip 5eaf45d.** The only change is in `tests/test_cp0708_interlock_v2_integration.py`: `show()` now keeps every line of list-valued Exec properties and fails on any other repeated key. The r6 node IDs and the deployment blobs are unchanged, so the 8-line `REVIEWED-INTERLOCK-SUMS.r6.txt` stays valid.

**Kit identity.** The r23 rehearsal dry run (`jarvis-b6r1-diag-261212-20261214T231418Z-dryrun`) has kit.sha256 **fec4cbb21ba9c03fe7edfc9281d37021a5ee4b05cf12440c4ea249ac4ae65cf9**, 42 files. All entries equal the current guest files.

### Checks against Council r9 and DIAG3
- **r9 item 1 (R6-NEG detail).** The detail must be exactly `BindingError: unexpected file mount: <child>`. All other r8 evidence is unchanged. PASS.
- **r9 item 2 (A27i-7).**
  - refusing: TRIP leg INDETERMINATE plus an expect-line `JARVIS-INTERLOCK-TRIP INDETERMINATE ... delivered=UNKNOWN exit=N`;
  - stopped/masked: UNCONFIRMED plus `delivered=NO`, which is new and tighter than before;
  - all three: `--trips=0` (zero STATE-WRITER-TRIP in the window), HALT/RB CONFIRMED and alert NO_TRANSPORT via `incident_args`, handler failed, durable leg and INCOMPLETE, and the new `-no-retry` row (NRestarts=0 from the live state captured before reset).
  - Stopped/masked semantics are otherwise unchanged. PASS.
- **r9 item 3 (A27i-3d), the full row.**
  - The judge runs with the r5 `IL_PROBE_INC_COMMON` arguments, which cover:
    - failed start, exit-code result, no main;
    - post-stop UNCORRELATED_STOP rc=1 with the precommand-list detail;
    - ordered legs, TRIP CONFIRMED, NO_TRANSPORT, handler incident;
    - exactly one correlated writer TRIP;
    - no REFUSED_START, no CLEAN, no ADMITTED.
  - Added on top of those:
    - `late-dc`: exactly one `ADMISSION-FLAG phase=final flag=HALT` from the admission, plus an expect-line, and a forbid on `phase=initial`;
    - the admit terminal `REFUSED_HALT rc=3`;
    - exact process classes;
    - durable incident and incident file;
    - prior RELEASED bytes restored (sha256 before == after);
    - marker directory empty;
    - authenticated TRIPPED read-back.
  - The `phase=final` line can only occur after `publish_record(... PENDING ...)` (admit(), death-check), so it evidences the RELEASED -> PENDING -> restored sequence.
  - Minor (non-blocking): 3d does not run the Condition 2 inventory compare with the incident permit. The restored record has a new inode, so the record is compared by bytes only; other record-directory entries are not compared. Add a permit-compare that excludes `last-invocation` identity.
  - PASS.
- **r9 item 4 (A27i-8b orphan).**
  - `writer-trip-orphan` allows at most one writer TRIP. Every TRIP must have peer_pid == the recorded live child pid, peer_uid == the reader, and code TRIPPED.
  - A TRIP from any other pid FAILs, and two TRIPs FAIL. replay2 keeps zero TRIPs.
  - The builder's claim that "an empty pid makes the orphan row FAIL" is **inaccurate**. With `--orphan-trip-pid=` empty the option is falsy and no orphan row is written: a TRIP would still FAIL through `writer-trip-correlated`, but zero TRIPs plus no pid writes no row at all. This is not a false-pass in practice, because the same missing child status makes `A27i-8b-child-creds` FAIL.
  - Fix: add an explicit FAIL when the recorded pid is empty.
  - PASS (non-blocking note).
- **r9 item 5 confirmations.**
  - **5f/5g marker (`il_marker_only`).** It applies only when the probe mode contains `--marker-now` or `--stale-marker`, and every other mode keeps "empty while running". It requires exactly one entry, named `marker`, a regular non-symlink file with owner jarvis, mode 600 and 1 link, within a bounded 10 s wait. Group is not checked; add `%G` = jarvis. PASS (minor).
  - **Replay correlation (`--incident=<id>`).** The judge matches every incident line to the requested incident ID instead of the replay unit's invocation. PASS.
  - **8c-ok (`incident-complete`).** Exactly one handler terminal of an incident class with rc 0, set only for `k=ok`. Later args override in `parse_args`, so it replaces the `incident_args` handler class. PASS.
  - **8d-second sync.** The r17a per-source rule applies with `--legs=sync`: admission and post-stop are each exactly [incident, HALT, RB], CONFIRMED, one class, id = the invocation, and admission < post-stop; the handler has no lines; TRIP and alert are pending. PASS.
  - **6c lock release: one verification gap (REQUIRED FIX).**
    - The holder is now correct: the subshell opens fd 9, `flock -x 9` takes the lock, then the subshell execs `sleep`, so `IL_LOCK_PID` is the only process holding fd 9 and the kill releases it.
    - The new `lock-release` row reads `/proc/locks`. For a **flock(2)** lock the kernel records the pid of the process that *called* flock, which here is the short-lived `flock` utility, already exited.
    - If the kit's sleep survived the kill, `/proc/locks` would show that **dead** pid. Its `/proc/<pid>/cmdline` is unreadable, so the holder is not classified as kit, and the row **PASSes while the kit still holds the lock**.
    - That is a false-pass of the "verify that the lock is available" check (r9 item 5).
    - Product holders (the death-check's own flock) are live processes whose cmdline is readable.
    - **Fix:**
      - classify a holder whose cmdline is unreadable or empty as **unknown, and FAIL**;
      - also require `/proc/$killed_pid` to be gone after the `wait`;
      - optionally check that no process still has `$IL_LOCK` open on fd 9.
    - The release itself is correct, so this affects the evidence only.

### Verdict r12: PASS-WITH-FIXES
- **Required:** the lock-release dead-holder fix (6c1/6c2 evidence).
- **Recommended:** an explicit FAIL on an empty 8b orphan pid; a group check in `il_marker_only`; a 3d inventory permit-compare.
- No other false-pass found. The kit identity fec4cbb2... will change with the required fix. The 8-line review record is unaffected: no pinned artifact changed.
---

## r13 - review of r24 (2026-12-15; read-only)

Reviewed packaged files, diffed against `*.bak-r24`, which are my r12-reviewed versions:

| File | sha256 prefix (current) | Backup |
|---|---|---|
| il-lib.sh | 95f5798a | 4aeb436a |
| g27i-interlock.sh | 7d0a4759 | 9c0ec72d |
| ilj.py | bfd810c5 | 0f9d14ad |

I re-ran the suites on copies:
- t_r23_diag3.py **47/47** (on my extraction of the diag3 evidence);
- t_ilj_cases **163/163**;
- t_il_r6neg_cases **154/154**.

**Kit identity.** The r24 rehearsal dry run (`jarvis-b6r1-diag-261212-20261214T232201Z-dryrun`) has kit.sha256 **bd96ed6c962c35c262100a9a94c943b1768303605b4cfcec1b2bbc7de0d46836**, 42 files. All entries equal the current guest files. `REVIEWED-INTERLOCK-SUMS.r6.txt` is unaffected.

**r12 required fix (lock-release): CLOSED.** `il_lock_check` FAILs on any of the following:
- the killed holder's `/proc/<pid>` still exists after the wait;
- the lock inode is unreadable;
- any `/proc/locks` holder of the inode has an empty or unreadable cmdline (UNKNOWN), which is exactly the dead `flock` pid that r12 identified;
- any holder is a kit process (sleep/flock);
- any live process with the lock file open on any descriptor has an unknown or kit cmdline.

Only a live process with a readable product cmdline, such as the waiting post-stop in 6c2, is allowed. A failing cmdline read falls back to empty, which means UNKNOWN and FAIL, so a surviving kit holder can no longer pass. **No false-pass found.**

**8b orphan pid: improved.** r24 also fixes a latent r23 bug: the pid used to be read when the `il_case` arguments were built, *before* the act wrote `child-status.txt`, so it was always empty or stale. Now:
- the stale file is removed first;
- ilj reads `--orphan-trip-pid-file` at judge time;
- the new `writer-trip-orphan-pid` row requires one numeric pid;
- `writer-trip-orphan` FAILs when the pid is missing;
- at most one writer TRIP is accepted, and only from that pid, the reader uid and TRIPPED.

PASS.

**5f/5g:** the marker must now be `jarvis:jarvis 600 1`. PASS.

**3d inventory compare: safe, with one recommended addition.**
- `last-invocation` is removed from both captures, and `il_inv_compare` then runs with the incident permit. Every other record entry, lock, the parent, the children, mount IDs and the legacy rows are compared unchanged. Exactly one new `incident-<inv>` (root:root 0600) is permitted.
- The restored record is checked by **bytes** (sha256 before == after) and parses as RELEASED.
- Its **identity** necessarily changes, because restore is a rename, so excluding it from the identity compare is correct.
- Its **custody** (root:root 0600, 1 link, regular, record mount) is *not* explicitly checked by the kit. The product publishes with that custody, and the next admission reads the record with uid 0, gid 0 and mode 0600 checks.
- Recommended (non-blocking): add an explicit `stat`/mount check of the restored record. Alternatively, keep the entry in the compare but compare every field except `ino`.
- Minor: the filtered `-nr` captures have no runbook-tool (`.rb.json`) counterparts, so the runbook inventory cross-check is skipped for 3d only.

### Verdict r13: PASS
r24 closes the r12 required fix and adds no false-pass. The reviewed kit identity is kit.sha256 bd96ed6c..., 42 files: the kit diag rehearsal 4 is using. Recommended, non-blocking: the explicit custody check on the restored 3d record.
---

## r14 - review of r25 (3d restored-record custody; 2026-12-15; read-only)

Reviewed:
- `il-lib.sh` 88750ff2 (`.bak-r25` 95f5798a): adds `IL_RECCUST_PY`;
- `g27i-interlock.sh` b2bc7570 (`.bak-r25` 7d0a4759).

**Kit identities, all entries matching the current guest files:**
- Clone A dry run `jarvis-b6r1-a-261215-20261214T232748Z-dryrun`: kit.sha256 **fbee5e64...**, 32 files;
- Diag dry run `jarvis-b6r1-diag-261212-20261214T232755Z-dryrun`: kit.sha256 **52b818f1...**, 42 files.

**The design is correct.**
- `last-invocation` now stays in the 3d Condition 2 compare, with only its `ino` removed. Type, dev, mount ID, owner, group, mode, links, ACL, size and sha256 must equal the pre-case capture.
- The runbook tool's `.rb.json` captures are filtered the same way, so the runbook cross-check runs for 3d.
- `IL_RECCUST_PY` independently requires a regular root:root 0600 single-link file with no ACL, on the record directory's dev **and** actual mount ID, from an error-free capture.
- There is no false-pass in the logic.

**BLOCKING: a merged line in g27i-interlock.sh (line 306).**
```
    check A27i-3d-record-custody "restored last-invocation custody: $got" test "$rc" = 0    il_tripped A27i-3d-readback
```
The newline before `il_tripped A27i-3d-readback` was lost. That has two effects:
- (a) `test "$rc" = 0 il_tripped A27i-3d-readback` is a `test` with too many arguments. It always returns 2, so `A27i-3d-record-custody` **always FAILs**, even on correct custody: a false FAIL.
- (b) `il_tripped A27i-3d-readback` **never runs**. The r9-ruled "authenticated DB and witness read-back" row for 3d disappears.

The step still FAILs overall, through (a), so this is not a false-pass. But formal Clone A A27i-3 cannot pass with this kit, and the ruled evidence is missing. `bash -n` and t_r23_diag3 (61/61) do not catch it, because the line is syntactically valid and the cases judge captures rather than run the shell.

**Fix:** split the line in two. Then add a static check, for example in t-static or t_r16b_kit, that every `check` line in g27i ends after its condition command, or a test that greps for `il_tripped A27i-3d-readback` at the start of a line.

### Verdict r14: FAIL (one blocking line merge; no false-pass)
- Clone A must not run on the r25 kit (fbee5e64... / Diag 52b818f1...) until line 306 is split and the kit is re-hashed.
- diag4 runs the r24 kit bd96ed6c, which does not contain this defect.
---

## r15 - review of r26 (r14 blocker; lint; 2026-12-15; read-only)

Reviewed:
- `g27i-interlock.sh` 74c4d09b (`.bak-r26` b2bc7570);
- the new `t_kit_lint.py` ffc82796.

The t-static.sh and Test-InterlockKit-1212.ps1 harness deltas only wire up the lint; they are not packaged.

**The r14 blocker is closed.** The only change is the split of line 306:
- line 306 is now `check A27i-3d-record-custody ... test "$rc" = 0`;
- line 307 is `il_tripped A27i-3d-readback`.

3d therefore now runs, in order:
- the inventory compare that keeps `last-invocation` with only its inode excluded (kit and runbook-tool captures);
- the explicit restored-record custody check (`IL_RECCUST_PY`: root:root 0600, 1 link, no ACL, record dev and mount ID);
- the authenticated DB/witness TRIPPED read-back, as r9 item 3 rules.

**Lint, run by me on copies:**
- current kit plus harness: `SUMMARY files=58 statements=3387 fails=0`;
- the same kit with the **r25** `g27i-interlock.sh` (`.bak-r26`): it flags line 306 three times, via L1 (the predicate `test` has 5 words), L2 (`il_tripped` after 4 blanks) and L4 (the read-back does not start its own line). `fails=3`.

**My own merged-line sweep, independent of the lint:**
- I grepped all guest `.sh` files for a statement followed by 3+ blanks and a kit command word. The only hits are g01:189 and g11:56. Both are intentional `;`-separated pairs, unchanged from the proven 3dd8b5b kit.
- I grepped the guest Python files and derivatives for `)` followed by 2+ blanks and a statement or call. There were no hits.
- So the builder's sweep is confirmed.

**Kit identities, all entries equal to the current guest files:**
- Clone A `jarvis-b6r1-a-261215-20261214T233327Z-dryrun`: kit.sha256 **f8560cd88cadfab2c67145d5ca63b2db0f09df0b9210f8379e45d8c4dcee2b25**, 32 files;
- Diag `jarvis-b6r1-diag-261212-20261214T233333Z-dryrun`: kit.sha256 **080f5458791031c66df1e17d4ea1e6075e692bc93b39c420efcf3a1afc01cf23**, 42 files.

`REVIEWED-INTERLOCK-SUMS.r6.txt` is unaffected.

### Verdict r15: PASS
The r14 blocker is closed and the 3d row runs custody plus read-back as ruled. No false-pass found. Clone A may use the f8560cd8... kit and the Diag the 080f5458... kit.