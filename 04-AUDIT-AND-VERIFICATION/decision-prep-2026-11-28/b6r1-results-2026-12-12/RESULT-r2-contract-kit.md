# RESULT r2 contract + kit (fixer for COUNCIL-b6r1-a14-apparmor-r1 §8.4 and -r2 conditions)

Status: DONE (2026-12-12). Scope: D:\jarvis-work\blockers\CONTRACT-B6-R1.md and D:\jarvis-work\b6r1\vmproof\ only. Repo not touched. No VM started.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
## 1. Contract r2.9 (DONE)

File: D:\jarvis-work\blockers\CONTRACT-B6-R1.md (backup of r2.8: CONTRACT-B6-R1.md.bak-r5, sha256 e0c2c66085c759661d32b6968c58eda200ac37e981587fa4161837ef1762bf79). New sha256 bcfb2a544030d77cb59518f37b71ef99dc0c9eaf2604ba8454db466f0bd7cf11 (after the r6 F2 custody edit, section 5; before that af22209e6af9cf1bb1a0243c3971b2cef701dd3c1b0a907b5cb7117a5c84e134 after the §8.9 follow-up below; first r2.9 publish was 1dcb357cb814283254ebece7d4f8f58e2c60e4490f12751e53a146ce0b5ae0cf).

| Section | Change |
|---|---|
| header/footer | revision 2.9 |
| change log | r2.9 table (every item) + custody disclosure line "Formal Clone A/B custody: Owner Decision 53 (2026-12-12) overrules CQ-10 for tonight's diag, formal Clone A and Clone B V9 runs: AI-attested, not independent." + §8.9 R1-1..R1-3 row |
| 3.10 | step (2): r2 cond 2 NSS exact paragraph + engineering summary (stateread_gid seam; no UNIX-stream allow/quiet deny/tripwire exception) |
| 6 WP-E | tripwire operation set: "any logged UNIX-socket denial" |
| 7 intro | writer interpreter -I -B -S |
| 7.2 | "Proof prerequisites" = cond 6 exact text; A18 = F-A18 exact; A19(a)(b)(c) exact replacements; A19(d) WAL/SHM exact + 196609-byte oversize + separate 16385 malformed; A20 and A20c journal sentence exact + A20c(5) actual python -c entries incl. empty-entry cwd; A22 = F-A22 exact + separate-argument invocation; A23 probe = cond 5 exact text + dry-run flags, HALT/cursor nonmutation, alert reasons, E-T5 |
| 8.4 | Stage 5c block + attach_disconnected exact paragraph; ExecStart -I -B -S; r1 §8.4 three paragraphs replace the "starting set" paragraph; cond 6 appended to the retest paragraph; header flags=(enforce, attach_disconnected); four rules at the exact positions |
| 8.6 | F-A18 exact text (Stage 9, before starting any unit needing the directory) |
| 8.9 | Stage 13 R1-1, R1-2, R1-3 = exact F-A19a, F-A19b, F-A19c texts (director follow-up; matches repo runbook 7e2181a) |
| 8.8 | sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg" after stopping socket and service |

Byte-compare (scratch script bytecmp.py, UTF-8 substring match against the ruling files, "> " stripped): 26 quoted items
(r1 §8.4 x3 + ruling-8.4-text.txt x3, r2 c1 header + paragraph, c2 NSS + WP-E wording, c3 ExecStart + 4 rules, F-A18,
F-A19a/b/c, F-A22 A22 text + §8.8 invocation, c5 A19d/A20/A23 quotes, A23 dry-run flags, c6 proof gate): **all MATCH,
FAILS 0**. Listing order checks: /usr/lib/python3.12/ r, immediately before /**: True; three rules immediately
after /etc/localtime r, in order: True. Old header flags=(enforce) { and old -I -B -c ExecStart: absent.

§8.9 follow-up (director request): Stage 13 R1-1, R1-2, R1-3 replaced by the ruling's exact F-A19a/b/c texts (curly apostrophe kept), matching repo runbook commit 7e2181a; r2.9 change-log row added and the earlier 'not changed' disclosure removed. Byte-compare: R1-1/R1-2/R1-3 MATCH; full 26-item compare re-run FAILS 0; no 'unavailable: CONNECT' left in §8.9. (Note: this section's inline code lost its backticks when first written; content unchanged.)
## 2. Kit r5 (DONE; .bak-r5 = previous version beside each changed file; gd-census.sh and lib\B6R1-Common.ps1 unchanged, their backups removed)

All guest files LF, no BOM, ASCII only; `bash -n` rc 0 on every changed .sh (Git bash), py_compile OK (helpers.py, census.py).

| File | sha256 | diff vs .bak-r5 | Change |
|---|---|---|---|
| guest\g18-units-halt.sh | 4d1251fdf6c0cfb0d771d9b71813563ae74c74a093eb65ee1b6db4630ec54460 | +48/-12 | F-A18: provision /srv/jarvis-repos jarvis:jarvis 0750; /var/lib/jarvis-interlock created `install -d -o root -g root -m 0700` only if absent (existing record listed, never modified); both must be real non-symlink dirs with exact owner/mode, else FAIL + STOP before any unit install/start; per unit: status (ExecStartPre status=3) + journal JARVIS-HALT-REFUSAL captured BEFORE cleanup, then stop + reset-failed; ActiveState=inactive and UnitFileState disabled or static; ReadWritePaths recorded |
| guest\g19-negatives.sh | 52e876edb6c0517c8399e12e7547d0980adaf923f1b7556397e5f263efed9e30 | +121/-24 | A19a: record original mode, o+w, unchanged-A17 os.access=false, separate disposable A17 transient unit (+file in ReadWritePaths) os.access=true without writing, preflight refuses with `[FAIL] scope_guard_os_enforced = False` + `scope guard is advisory`, ScopeGuard `writable_governance_targets` recorded and must contain the file, EXIT trap restores mode even on failure, restore verified, unchanged A17 rerun GO-READY (HALT-only). A19b: both socket entries absent, blocker `state writer unavailable: SOCKET_PATH`, restart, PING both. A19c: per path per operation (open r+ PermissionError EACCES; sqlite3.connect itself OperationalError SQLITE_CANTOPEN; CONNECTED fails). A19d: hashes every non -wal/-shm file (db, witness, lock), WAL/SHM before/after recorded, WAL rule (empty/unchanged OK; new/changed nonempty must have no committed frames or identical committed frames; unparseable or removed nonempty WAL FAIL); oversize 196609 bytes; 16385 sample now checked separately as ERR_MALFORMED |
| guest\g20-f094.sh | 1616ba73eda9d3586466e7ad267b3f992cf832dda30209b202681fc5637bb2f5 | +5/-3 | A20: `jcap` journal-capture check (rc 0 + window marker read back) and absence of SWEEP_PASS and STATE-WRITER-SWEEP only counted if the capture succeeded |
| guest\g20bc-sweep-peers.sh | 1d01ea601f89b27291635e52b645b723e379030bb75638d09e0ca5e5fa2a2943 | +8/-4 | A20c: same journal-capture rule; A20c-5-covers now requires every printed entry incl. the empty entry (= cwd /srv/jarvis/app) AND all ancestors in the checked set; new A20c-5-empty-entry. A20b checks unchanged |
| guest\g22-stopverify.sh | bd660cb631a937c7baa3b218160b00e37c2d203f5c5bea77ed2386d58b9e71f1 | +29/-12 | PING ok required; live nonempty ControlGroup (MainPID in cgroup.procs) captured before stop; both controls `/usr/bin/python3 -I -B <script> <unit> <cgroup>` as separate argv (as root); exit 0 / exit 1 naming survivor; H0 checked after each; pipefail-safe substitutions |
| guest\g23-tripwire.sh | 71670d15b5d387699d2059a3c5db8e1ce3378ca8264cf28488a815bd43f2b2da | +65/-17 | probe `/usr/bin/python3 -I -B -S -c` execv /bin/true, catches only PermissionError with errno EACCES, prints A23-EXPECTED-EACCES (kit requires rc 0 + exact line); probe-window census must show the exec DENIED for /usr/bin/true; exact alert line `JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched)` (fixed string); every alert reason recorded; dry run `--dry-run --assume-halt-absent --since-boot` with cursor (stat+sha256) and HALT identity nonmutation checks; allowlist source LIVE or "E-T5 hermetic"; census checks FAIL on missing census.py, journalctl error, census --strict error/unparseable, missing SUMMARY |
| guest\census.py | 308bba80c2ed3adf37c1a752f3a62127be6e23f66ebb23b4938d2e75d81a126c | +13/-5 | `--strict`: exit 3 on any unparseable line, 4 on unreadable stdin; SUMMARY adds lines= (tested on host) |
| guest\gd-enforce.sh | 7a49fc3c3146b0fca67a3c9e33ead03290616c0a15d1f175ee431a705aaf3dff | +71/-10 | scan strict (capture validity check, records summed by count, a23 window requires exactly 1 intentional exec denial record, else zero DENIED; LOSS = FAIL; boot_id recorded); new modes probe / coldstart / boot |
| guest\lib.sh | 790e3131bc3515dba1dc3dae3583d39a2f1cd3dd60d4dbd06d9e88b4b41827f2 | +24/-3 | `run_a17_unit EXTRA_RWP CMD` (run_a17_preflight unchanged expansion), `jcap` |
| guest\helpers.py | 9fa185effc3d841a7ad699bc386392cc88f3783b1c622667bac1cf3edc6bb32d | +90/-6 | exc_rec adds sqlite_errorcode/name; deny_open per op (open_ok/connect_ok); new writable, scope_report, wal_facts (WAL parser tested on a real SQLite WAL incl. a corrupted tail frame) |
| Invoke-B6R1-CloneA.ps1 | 7b3545474b9c31392099791ccb3f4397ce0342fb7ab54879f05ed6112cba14b9 | +4/-2 | census.py in $kitNames (25 files); $ScriptDir fallback from $MyInvocation |
| Invoke-B6R1-CloneB-V9.ps1 | 648fe79b2b02cb57bfc08ce54d0a04c2f1810a8dcebe8ab5e4b967f8f35a74ea | +6/-3 | pre-existing bug fixed: -HpAuthorizationRecord default no longer uses $PSScriptRoot in param(); default computed after param from $ScriptDir ($PSScriptRoot or $MyInvocation) |
| Invoke-B6R1-Diag.ps1 | 5d7a99121b870086be3b6980efdb7fd336b4ce9579c8c2196093192967fd1a30 | +167/-66 | new -Pass2 (condition-6 second diagnostic pass end to end, no cmd files: ratelimit off, boot record, A14-A16 + probe c1 + coldstart c2, A17, A20b/A20c, A18, A19, A20/A21, A22, A23, A24, A25-A27 + host A27 block LAST, each in a marked+strict-scanned window, final boot record, P2-verdict row; continues after a failure; teardown), -DryRun, -CloneName (jarvis-b6r1-diag-<yymmdd>[a-z]); label "DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53)" in title, log and a results row; kit.sha256 recorded; RAM gate 2.3 GB and CustodianWaitMinutes 600 kept; loop mode kept (skips waiting in dry run) |

## 3. Dry runs (all via `powershell -NoProfile -File`, which exercises the $PSScriptRoot fallback)

| Run | Result |
|---|---|
| Invoke-B6R1-CloneA.ps1 -DryRun | exit 0; FAIL count 0; HALT lint PASS on 25 kit files (incl. census.py) |
| Invoke-B6R1-CloneB-V9.ps1 -CloneName jarvis-b6r1-v9-261212 -HpAuthorizationRecord ...\HP-AUTH-B6R1-V9-261212.txt -DryRun | exit 0; FAIL count 0; V9 HALT lint PASS (only v9-03-release.sh/reassert touch HALT); V9-pre-record row recorded |
| Same without -HpAuthorizationRecord (default path) | exit 0; FAIL count 0 |
| Invoke-B6R1-Diag.ps1 -DryRun -Pass2 | exit 0; FAIL count 0; HALT lint PASS on 27 diag kit files; 42 pass-2 rows (DRYRUN) |
| Invoke-B6R1-Diag.ps1 -DryRun (loop mode) | exit 0; FAIL count 0 (first attempt waited in the command loop; that background run was stopped by me, then the loop was made to skip waiting in dry run; its incomplete folder ...T233707Z-dryrun was deleted at the director's request) |

No VM was started or created (dry runs only). Repo D:\jarvis-work\b6r1\final not touched.

## 4. Notes for director / reviewers
- Pass 2 sets printk ratelimit 0 on the diag clone (as in the first diag) to avoid kauditd suppression; recorded.
- Pass 2 uses the candidate's own committed profile/units (Stage 5c via g14); no candidate profile is copied in.
- g19 A19a scope_report builds `core.bootstrap.Runtime()` inside the DAC variant unit as jarvis (read-only path), to record `writable_governance_targets` (preflight output does not print it).
- g23 probe passes multi-line `-c` code through systemd-run (no `$`/`%` in it); untested live.
- Live behaviour of every r5 kit change is UNVERIFIED until the pass-2 diagnostic run.

Status: DONE.

## 5. r6 fixes from REVIEW-r2-kit.md (PASS-WITH-FIXES); backups .bak-r6 beside each changed file (contract: CONTRACT-B6-R1.md.bak-r6)

| Fix | File | New sha256 | Change |
|---|---|---|---|
| F1 | guest\g19-negatives.sh | f8f362ae456408b2447ebfda972ba54ccd30e0adf3b95a3d32a1e4b5302e5036 | A19c `oo=`/`co=` jget calls wrapped `{ ... \|\| true; } \| head -c 300` (cannot abort under set -e/pipefail) |
| F3 | Invoke-B6R1-Diag.ps1 | 5710b071f87f496a76a68e4aaccc3ff3777854e84b231d120bdfee6446990b2a | try/catch around Invoke-Pass2: an exception writes a `P2-verdict FAIL` row; teardown still in finally |
| F4 | guest\g22-stopverify.sh | eff10026dca9cc09016c059db42af7d0dabf656a58c4b91116c81798588564bb | RECORDED row `A22-negative-cgroup-fallback` (whether the hard-coded cgroup was used); F5 survivor PID match word-bounded (`grep -qw`) |
| F5 | guest\g18-units-halt.sh | f5127ff8778cbc4c4144074ad4378d4b9efb0e44b0d79a3e4842e5a9eb8a9cd4 | `status=3(/\|[^0-9]\|$)` instead of `status=3` |
| F5 | guest\g20-f094.sh | dfff13b7a67ff0d21878ee496cdb0229607935dcd7555484c4e11cb6e6cf65e7 | same exact-status match |
| F6 | guest\__pycache__\ | - | deleted (stray pyc from my py_compile; was never shipped) |
| F2 | CONTRACT-B6-R1.md | bcfb2a544030d77cb59518f37b71ef99dc0c9eaf2604ba8454db466f0bd7cf11 | custody row: record path of Owner Decision 53 (OWNER-DECISIONS-2026-12-10.md, which exists) + sentence that, for the diag, formal Clone A and Clone B V9 runs only, the overrule supersedes the human-custodian wording in the r1 §8.4 text and condition 6 (quoted texts verbatim) |

Checks: `bash -n` rc 0 on g18/g19/g20/g22 (Git bash on the host; repeat `bash -n` / gd-syntax.sh on the clone before use). Quote byte-compare re-run: 26 items FAILS 0; §8.9 R1-1..R1-3 MATCH.

Dry runs (r6):
| Run | Result |
|---|---|
| Invoke-B6R1-CloneA.ps1 -DryRun | exit 0; FAIL count 0; HALT lint PASS (0 hits) on 25 files |
| Invoke-B6R1-CloneB-V9.ps1 -CloneName jarvis-b6r1-v9-261212 -HpAuthorizationRecord ...\HP-AUTH-B6R1-V9-261212.txt -DryRun | exit 0; FAIL count 0; V9 HALT lint PASS |
| Invoke-B6R1-Diag.ps1 -DryRun -Pass2 -Commit 3dd8b5b044d25df0cacd2ff1478774fc78792219 -Repo D:\jarvis-work\b6r1\final | exit 0; FAIL count 0; HALT lint PASS (0 hits) on 27 files; H3 app.tar sha256 3af70b98cefa6083715ba268efb140014abc0752038479cb7677f451e71d2d51 |
Note: the candidate 3dd8b5b lives in the D:\jarvis-work\b6r1\final worktree, so the live Diag run needs `-Repo D:\jarvis-work\b6r1\final` (the default -Repo is C:\Users\DELL\Downloads\jarvis-h0).
