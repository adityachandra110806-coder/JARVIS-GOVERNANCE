# REVIEW-E: WP-E `b6r1/e-ops-runbook` (`git diff af11832 a96a6b8`)

Reviewer: independent read-only Opus reviewer, 2026-12-11. I did not write this code. I changed nothing in the repo. I used only `git diff` / `git show` / `git grep` / `git rev-parse` and a scratch copy for text checks. `bash -n` ran on extracted copies only.
Spec: CONTRACT-B6-R1 **r2.5** (section 6 WP-E, sections 7.2/7.3, section 8, section 3.6). Builder report: RESULT-E.md (it was written against r2.3).
Line numbers below are at `a96a6b8`.

## VERDICT: **PASS-WITH-FIXES**

The runbook text, the unit mirrors, the Night Shift and WSL changes, and verify-stopped are good. I found two small fail-open defects in the tripwire (M-1, M-2), and one placeholder must be resolved (WP-B-CONFIRM, M-3). All three are cheap to fix and must be fixed before the integrated review. The rest are LOW or INFO.

---

## 1. Council exact texts (checked by script, byte for byte after LF normalization)

| Text | Source | Result |
|---|---|---|
| N-2 insertion after Stage 5b Step 4 ("Run `verify` before Stage 5c, ... restore procedure.") | COUNCIL-b6r1-verify-a27-r1 N-2 | **EXACT** (runbook :684). WP-D README carries the same sentence (`c9d8d24`, 1 match) |
| N-2 Stage 12 instruction (4), all three paragraphs | same | **EXACT** (runbook Stage 12 "Restore" block) |
| CQ-10 Stage 5b wording (Step 5 intro + PASS line "jarvis cannot read or write the protected store; jarvis and jarvis-state are both denied writes to the protected anchor and flags; jarvis-state keeps its intended store writes") | COUNCIL-b6r1-contract-r1 CQ-10, contract 8.3 | **EXACT** |
| CQ-10 off-host streaming (Steps 2-4 from the controller, `> x.out 2> x.err`, `cmd /c`, no `tee`) | same | present; `| tee` count in the runbook = 0 |
| R1 ReadWritePaths line `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock /srv/jarvis-repos` | COUNCIL-m1-hostfix-r1 item 3 (R1 form) | **EXACT**: once in the runbook Stage 9 block, once in root `deploy/systemd/jarvis-platform.service`; writer socket ordering carried forward as that ruling requires |

Every fenced block in contract section 8 is present byte-exact, except two expected cases: the AppArmor profile (not mirrored; WP-B owns it) and 8.1(a) (see L-1). Every quoted prose replacement in 8.2/8.5/8.6/8.7/8.9 is present. Some match only after whitespace or blockquote re-wrapping (the Stage 6/9b STOP boxes, the "What changed" note, "Run this as `jarvis`"). Those are not Council texts, and the meaning is identical.

## 2. DEPLOY-SYNC / UNIT-OF-RECORD vs files (script)
All 8 blocks are equal to their files: the env template, sweep service and sweep timer (after the extraction header); the writer socket and service and the tripwire service and timer (whole file); and the platform UNIT-OF-RECORD (whole file).
The WP-B writer units are not edited. The blobs at `a96a6b8` equal `33f5bf2` (WP-B tip) and all three WP-C branches: socket `a298a69`, service `596eb4c`, `.gitattributes` `b5013ce`. `af11832` imports exactly these blobs and can be dropped when stacking.

## 3. Root scripts
**jarvis-verify-stopped: good.** All roots are parameters: HALT, /proc, cgroup root, AppArmor file, journal socket, `--uid`/`--account`. It parses the cgroup path strictly (absolute, no `.`/`..`/empty part, last part == unit; D-E6 is fine). It parses `cgroup.events` strictly (exactly one `populated 0|1` line). It checks real/effective/saved/fs uid from `/proc/*/status`, and the AppArmor label when `enabled == Y`. An unreadable status or attr of a live process counts as unverifiable, and unverifiable is treated as a failure. An empty /proc is unverifiable. HALT is created with `O_CREAT|O_EXCL|O_NOFOLLOW`, `fchown 0:0`, `fchmod 0644`, then fsync of the file and its directory. An existing HALT is never touched. It never removes HALT and never trusts `Result=`. Usage errors exit 2 and write nothing. There is no shell and no injection surface. Only INFO notes: I-3, I-4.

**jarvis-state-tripwire: mostly good**, apart from M-1/M-2/L-2. Parsing of journal input is safe: `json.loads` per line; a non-dict entry or a non-text MESSAGE becomes an "unparsable" alert. Kernel audit strings hex-encode quotes and spaces, so the `key="value"` regex cannot be spoofed through `name=`/`comm=`. A spoofed loss phrase can only cause a false HALT, which is the safe direction. journalctl runs with an argv list and no shell, with a 50 s timeout, and a non-zero exit becomes an alert. `--assume-halt-absent` without `--dry-run` exits 2 (N-2). `--dry-run` writes neither HALT nor the cursor. The cursor file is lstat'ed and must be a regular 0600 file. The script is one-way. D-E5 is acceptable: the allowlist adds `pipe:[n]`/`socket:[n]` for inherited stdout/stderr, which is what "inherited stdout" means under systemd; plain-read denials produce a NOTE, and every other unix/net denial alerts. That is stricter than the contract.

## 4. R1 accounts / layout / ptrace / HALT
Stage 2 (b)/(c)/(d)/(e)/(f)/(g) are verbatim. All Stage 2 and Stage 12 bash blocks pass `bash -n`, as do `bootstrap-in-wsl.sh`, `provision-jarvis-kernel.sh` and `lib-nightshift.sh`. Both WSL scripts create `jarvis-state` (same account checks as Stage 2) and `jarvis-stateread` (membership exactly `jarvis`), check linger and `sudo -l -U jarvis-state`, create the store `root:jarvis-state 1771` and `/srv/jarvis/state` `jarvis-state:jarvis-stateread 0710`, and add `/srv/jarvis/state` to the symlink, ACL and stat lists. They report ptrace_scope without changing it (a warning, not a STOP, which matches "report, do not change"; the WSL2 no-GO is disclosed in N-r2-3). The HALT checks are now `test -w` for both accounts, so there is no `rm` attempt anywhere: runbook `rm -f /etc/jarvis/HALT` count = 0.

## 5. Night Shift
The unit drops `/srv/jarvis/safety`, does not list `/srv/jarvis/state`, and keeps `ProtectSystem=strict` and `ReadOnlyPaths=/etc/jarvis`. `ns_jarvis_no_extra_groups` accepts exactly `id -G` = `<gid>`, or `<gid> <stateread gid>` with stateread gid ≠ gid. It refuses any other group, any other order, and stateread together with another group. The three caller labels are updated. Correct per S-5.

## 6. D-E4 (backup gap): acceptable if recorded
The contract (8.8(3)) assigns the root copy of state and safety to `jarvis-backup`. WP-E instead keeps `jarvis-backup` as `jarvis` (on an R1 host it STOPs, because the audit pair now lives in `/srv/jarvis/state`) and adds a separate root Python block. That block refuses unless HALT and BACKUP_IN_PROGRESS are present and `backups-protected` is `root:root 0700`. It copies regular single-link files with `O_NOFOLLOW`, writes `xb`, fsyncs, and records owner, mode and SHA-256 in `SHA256SUMS`. This is arguably safer than giving `jarvis-backup` root. The Stage 12 text discloses it.
**Residual:** an R1 host has **no `/srv/jarvis/data` backup** until an R1 data-only `jarvis-backup` variant is written.
**Required:** record D-E4 as a contract deviation in the WP-E PR Decision section (owner/Council acknowledgement) and track the data-only variant as an open item. Not blocking for the branch.

## 7. WP-B-CONFIRM: resolved against the final formats (`33f5bf2`, verified in `core/state_writer.py`)
Replace the comment at runbook **:752** (`<!-- WP-B-CONFIRM: ... -->`) with this text, verbatim:

```
Exact journal formats (WP-B `33f5bf2`; CONTRACT-B6-R1 3.6 r2.5), one line per accepted request, never
rate-limited, never changing an outcome:

    STATE-WRITER-TRIP peer_uid=<int> peer_pid=<int> code=<TRIPPED|HALT_PERSIST_DEGRADED|NO_DURABLE_HALT_CONFIRMED|INTERNAL> epoch=<int|-> correlation_id=<32 lowercase hex|-> reason_len=<int> reason_sha256=<64 lowercase hex>
    STATE-WRITER-SWEEP peer_uid=<int> peer_pid=<int> cgroup=0::/system.slice/jarvis-reconciliation-sweep.service swept=<true|false> refused=<HALTED|HALTED_DURING_PASS|AUDIT|AUTONOMY|INTERNAL|-> heartbeat_at=<python repr of the float|->

The TRIP line carries no reason text and no `by` value (`reason_len`/`reason_sha256` are over the normalized reason).
Refused requests (including `ERR_SWEEP_PEER`/`ERR_SWEEP_RATE` and any refused `TRIP`) produce only the rate-limited
`STATE-WRITER-REFUSAL code=<C> verb=<V> peer_uid=<u> peer_pid=<p>[ suppressed=<n>]` line. Stage 13 R1-7 expects a
`STATE-WRITER-TRIP` line with `peer_uid=` the uid of `jarvis` and `code=TRIPPED`; Stage 15 step 6 ("writer journal
`SWEEP_PASS` from the sweep cgroup") means a `STATE-WRITER-SWEEP` line with `swept=true refused=-` and a numeric
`heartbeat_at`.
```
Also update `tests/test_deploy_runbook_sync.py` (E-T8) so it asserts both literal prefixes `STATE-WRITER-TRIP peer_uid=` and `STATE-WRITER-SWEEP peer_uid=` in Stage 5c. That stops the placeholder from coming back.

**WP-C-CONFIRM items to re-check when WP-C lands** (I spot-checked `b6r1/c-client` and all four look consistent; re-check them on the integrated commit):
1. Runbook :568 (Stage 5): R1 startup refusals. In C, `core/bootstrap.py` `_check_state_layout` raises `StateConfigurationError` when `JARVIS_STATE` equals, contains or lies inside data/workspace/app, and when the audit or autonomy DB's directory is not exactly `JARVIS_STATE`. The text says "must lie inside", while C requires *directly* inside. Fine for the template; optionally tighten the text to "directly inside".
2. Runbook :919 (Stage 6 PASS): the exact R1 preflight output, i.e. the doubled HALT detail (contract 3.6 F-ALIGN-8, C-T8/C-T30), the `codex dispatch: DISABLED` line, and `scope_guard_os_enforced = True`. Proven only by A17.
3. Runbook :931: blocker wording `state writer unavailable: <code>`. Present in C (`safety_reader.py:236`, `bootstrap.py:467`); check whether preflight prefixes it with `kill switch halted: `.
4. Runbook :2171 (Stage 13): R1-1 `scope guard is advisory: <verdict>` (C `bootstrap.py:645`; confirm the verdict names the file), R1-2 `state writer unavailable: CONNECT`, and R1-7 `TRIPPED` confirmed, then `enroll verify` exits 4.
Delete each comment when it is confirmed.

## 8. Tests E-T1..E-T11
E-T1/E-T2/E-T3/E-T7/E-T8/E-T11 are in the sync test and are real. E-T3 pins the full directive list, which is stronger than a diff check. E-T4 is in `test_verify_stopped.py` and is real (fake trees; all four uid slots; label; unreadable attr; existing HALT bytes and mtime unchanged; malformed cgroup; usage exit 2). E-T5 is in `test_tripwire.py` and is real. E-T6 covers both WSL scripts statically. E-T9 is a sandbox static scan and includes a self-test of the scanner. E-T10 runs a bash function under a fake `id`/`getent`.
Weak spots: L-5.

## 9. Weakening
None found. Every removed check was replaced as the contract requires: rm-based HALT probes became non-mutating `test -w` (R-6), and the old Stage 5b fresh-install loop became the enroll command's own refusals plus Step 1. The tripwire allowlist is slightly wider than the literal wording, but only for inherited descriptors (D-E5, disclosed).

## 10. Collisions when stacking
- WP-B/WP-C: no text overlap. `deploy/state/*` blobs are identical; drop `af11832`. `test_state_dir_holds_exactly_the_expected_files` stays valid because B and C add nothing else to `deploy/state`. E adds no production `.py`, so the P1 census (`test_t11_*`) is unaffected.
- WP-D: disjoint (cp0708). The README N-2 mirror is present.
- **m1/review-fixes has moved:** `9a3908e` → `451ae27`. That commit touches `deploy/nightshift/run-acceptance.sh` (no overlap: E's hunks are at :111/:457, theirs at :27/:122/:161/:189/:205/:292) and `tests/deploy_nightshift/test_nightshift_host_scripts.py`. Its last hunk (`@@ -717,6 +747,10`) edits the variant dict line that is the context of E's end-of-file append (`@@ -720,3 +721,68`). **A cherry-pick of `a96a6b8` onto `451ae27` will conflict there.** Resolution: keep `451ae27`'s dict (with the four new `released-*` entries) and its asserts, then append E's E-T10/E-T6 block unchanged after `assert not marker.exists(), ...`.

---

## Findings

**M-1 MEDIUM (BLOCKING before the integrated review): the tripwire reads only `journalctl -k`, so it can miss denials.**
`01-CORE-ENGINE/deploy/state/jarvis-state-tripwire:155-156`.
(a) `-k` implies `-b`. Together with `--after-cursor`, every kernel record after the cursor but in an earlier boot is skipped. A denial in the last seconds before a reboot or crash is never seen.
(b) Only `_TRANSPORT=kernel` is read. If `auditd` (or any audit-netlink consumer) is running, the kernel does not printk audit records, so AppArmor DENIED lines reach only auditd and journald's `_TRANSPORT=audit`. The tripwire then silently reports "no alert". Clone A (cleanbase, no auditd) would not expose this.
Fix: build the command as `[JOURNALCTL, "-o", "json", "--no-pager", "-q", "_TRANSPORT=kernel", "+", "_TRANSPORT=audit"]` plus `["--after-cursor", cursor]` when there is a cursor, else `["-b"]`. Duplicate records only add duplicate alerts, which is harmless.
Add tests: the argv has no `-k`; `-b` is used only without a cursor; an audit-transport-shaped message (`AVC apparmor="DENIED" ...`) alerts.
Disclose in Stage 5c that coverage beyond these two transports is UNVERIFIED until A23.

**M-2 MEDIUM (BLOCKING before the integrated review): the cursor advances even when HALT could not be created.**
`jarvis-state-tripwire:243-249`. If `ensure_halt` fails (for example `/etc/jarvis` read-only or missing), the alert prints `COULD NOT CREATE` and exits 1, but the cursor still moves past the denial. The next run (60 s later) prints "no alert", and the unit returns to a clean state. That is fail-open on retry.
Fix: call `write_cursor` only when `halt` is `"created"` or `"present (untouched)"`.
Add a test: make the HALT parent missing or unwritable; the cursor is unchanged and a second run alerts again.

**M-3 MEDIUM (BLOCKING before the integrated review, text only): the WP-B-CONFIRM placeholder at runbook :752.**
Resolve it with the exact text in section 7 above, and add the E-T8 assertion.

**L-1 LOW: Stage 2 8.1(a) is not the r2.5 text.**
Runbook :146-148 and `deploy/wsl/bootstrap-in-wsl.sh:58-64` use variables (`jarvis_groups`, `stateread_gid`) instead of r2.5's inline `( "$(id -G jarvis)" != "$gid" && "$(id -G jarvis)" != "$gid $(getent group jarvis-stateread | cut -d: -f3)" ) ||`. Both are valid bash (`bash -n` passes) and the predicate is equivalent. RESULT-E D-E1 predates r2.5.
Fix: either replace the fragment with the r2.5 text verbatim (contract 8.1 says "replace"), or record D-E1 as accepted against r2.5. In the second case keep the E-T6 assertion `"! { [" not in text`.

**L-2 LOW: an unreadable AppArmor-enabled file gives NOT APPLICABLE (exit 0).**
`jarvis-state-tripwire:118-123` catches every `OSError`. verify-stopped treats only `FileNotFoundError` as absent and anything else as unverifiable.
Fix: return False only on `FileNotFoundError`. On any other error, record the alert `apparmor state unreadable: <exc>` and do not report NOT APPLICABLE. Add a test.

**L-3 LOW: files outside the WP-E list were edited.**
`tests/platform/ambient/test_ambient_p3.py` and `tests/platform/deploy/test_enforcement_check_fix.py` were edited. This was necessary, because they pinned the old ReadWritePaths and the rm-based check, but the change is not in RESULT-E's deviation list. The contract PASS line says "listed files only".
Fix: add the two files as deviation D-E9 in the PR.

**L-4 LOW: D-E4 must be recorded** (see section 6). Track "R1 data-only `jarvis-backup` variant (not written)" as an open item.

**L-5 LOW: test gaps.**
- `tests/test_verify_stopped.py:137` `test_vanished_process_is_skipped` creates the pid directory and removes it before running, so it tests nothing. Fix: monkeypatch `open` so the `status` read raises `FileNotFoundError` while the directory exists on the first `lexists`, or delete the test.
- `test_e_t10_the_three_callers_still_call_it_and_pins_are_intact` does not check the host-pins pins. Rename it, or assert one pin line from `4af7547`/`66cce16`.
- In `test_e_t1_state_units_run_the_intended_programs`, the skip guards a tripwire assertion that does not need WP-B. Move the skip, or drop that line, which duplicates `test_e_t1_tripwire_units_shape`.
- Add the tests for M-1, M-2 and L-2.

**I-1 INFO: unclosed bold in the Stage 9b box.** Runbook :1256, `> **STOP — [F-094](...) remains OPEN.` has no closing `**`. This was carried verbatim from contract 8.7. Fix in the contract (r2.6) and the runbook together: `remains OPEN.**`.

**I-2 INFO: dry-run exit status in the Stage 5c install block.** Runbook :762 runs `jarvis-state-tripwire --dry-run --assume-halt-absent` under `set -e`. With AppArmor enabled and any earlier denial in this boot, it exits 1 and aborts the block. That is correct (STOP), but the comment should say: "exit 1 = a denial was found: STOP and investigate."

**I-3 INFO: journal field injection.** `jarvis-verify-stopped:195` builds the native-journal payload `MESSAGE=...\n` without stripping `\n` from the message. The message includes exception text and argv. Only root controls these inputs, but `message.replace("\n", " ")` costs nothing.

**I-4 INFO: threads are not scanned.** verify-stopped reads `/proc/<pid>/status` (the thread-group leader) only, not `/proc/<pid>/task/*`. A per-thread uid change needs root. This is within the contract text ("/proc/*/status").

**I-5 INFO (proof plan): A23 needs `--since-boot`.** The real run advances the cursor, so `--dry-run --assume-halt-absent` sees the denial again only with `--since-boot` (RESULT-E D-E5). Contract 7.2 A23 does not say so. Add it to the proof script and the contract.

**I-6 INFO: Night Shift unit has no writer-socket ordering.** The unit has no `Wants=/After=jarvis-state-writer.socket`. In R1 mode its `jarvis-run` commands need the writer. Not required by the contract, but worth a note for M2.

**I-7 INFO: protected backup completeness marker.** A protected backup that fails midway leaves a set without `SHA256SUMS`. `SHA256SUMS` is written last, so add one sentence: "a set without SHA256SUMS is incomplete; never use it" (mirrors `COMPLETE` for data sets).

**I-8 INFO: REVIEW-D2 D-14 not addressed.** No stage states the installed mode of `jarvis-safety-enroll`. Harmless, because the script is invoked via `python3 -I <path>`. Optional one line in Stage 5b.

Carried review notes: REVIEW-P1 note 4 (sweep comment) done, verbatim. REVIEW-X F-4 done (Stage 5 paragraph). REVIEW-D F-3 / REVIEW-D2 N-2 are closed by the Council N-2 texts (Stage 5b + Stage 12).

---
Path: `D:\jarvis-work\b6r1\REVIEW-E.md`
VERDICT: **PASS-WITH-FIXES**
BLOCKING (before the integrated review): **M-1** (tripwire transports / `-k` implies `-b`), **M-2** (cursor advanced when HALT creation failed), **M-3** (resolve WP-B-CONFIRM with the section 7 text + E-T8 assertion). Recording items (not code): L-1 (D-E1 vs r2.5), L-3 (D-E9 file list), L-4 (D-E4 deviation + open item). Stacking note: expect a trivial conflict with `m1/review-fixes` `451ae27` in `tests/deploy_nightshift/test_nightshift_host_scripts.py` at end of file.
