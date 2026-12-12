# REVIEW r2 kit + contract r2.9 (independent, read-only)

Date: 2026-12-12. Reviewer: Claude (Opus) subagent, independent of the fixer (RESULT-r2-contract-kit.md).
Scope: the kit in D:\jarvis-work\b6r1\vmproof\ (r5), the contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md r2.9, and the
candidate b6r1/integration-final 7e2181a (read-only git in D:\jarvis-work\b6r1\final).
Rulings: COUNCIL-b6r1-a14-apparmor-r1-RULING.md, COUNCIL-b6r1-a14-apparmor-r2-RULING.md.
Nothing was changed except this file. No VM was started. Shell: PowerShell (plus `python -I` scratch scripts for byte compares).

## VERDICT: PASS-WITH-FIXES

BLOCKING: none.

No change weakens a check beyond what the rulings allow. No path can produce a false PASS of the P2 verdict. HALT is never
removed or modified on Clone A or in the diagnostic kit. The contract quotes byte-match the rulings. The §8.4 listings
are byte-identical to the repo files at 7e2181a. The fixes below are recommended. Do F1-F3 before the pass-2 diagnostic
run. F1 and F3 cost evidence if left. F2 is a governance flag for the director and owner.

### Fixes (non-blocking; exact fix each)

- **F1 (g19, evidence loss).** `guest/g19-negatives.sh:74-75` runs `oo=$($HJ jget ... | head -c 300)` and `co=...` as
  plain assignments under `set -euo pipefail`. If `jget` fails, for example because helpers.py crashed and A19c.json
  lacks the key, the assignment returns nonzero and the script aborts. A19(c)-(i) are then lost. The step-group FAIL
  row still appears, so this is not a false PASS.
  Fix: append `|| true` inside both substitutions, i.e. `oo=$( { $HJ jget ... 2>/dev/null || true; } | head -c 300)` (same for `co`).
- **F2 (custody, governance).** Contract change-log line 185 discloses this: "Owner Decision 53 (2026-12-12) overrules
  CQ-10 for tonight's diag, formal Clone A and Clone B V9 runs: AI-attested, not independent." That conflicts with
  text the contract quotes verbatim:
  - the r2 condition 6 text at §7.2 line 1457 and §8.4 line 1871: "the human owner-custodian’s dated off-host confirmation of that run’s `prepare.out`";
  - the r1 §8.4 text at line 1871: "the owner’s dated off-host confirmation";
  - the r2 DISSENT: "Formal Clone A requires its own human confirmation."

  The owner may overrule the Council (G-3). The contract should still name the record that holds Decision 53, and that
  record must cover formal Clone A and Clone B explicitly. Fix: add the path of the Decision 53 record to line 185, and
  have the director confirm with Aditya that it covers formal Clone A and Clone B, not only the diagnostic. I found
  Decision 53 cited only for the diagnostic (RESULT-a14-apparmor.md:14). I found no owner record text extending it to
  formal Clone A.
- **F3 (Diag driver, verdict row on exception).** `Invoke-B6R1-Diag.ps1:230-244`: if anything throws inside
  `Invoke-Pass2`, for example a missing file under `$ErrorActionPreference='Stop'`, the catch at :328 adds only
  `driver FAIL`. No `P2-verdict` row is written. This is not a false PASS, but the final verdict row is absent.
  Fix: wrap the `foreach` in `try { ... } catch { Add-Result 'P2-step-exception' 'FAIL' "$_" }`, or add `P2-verdict FAIL`
  in the outer catch whenever `$Pass2` is set and no P2-verdict row exists yet.
- **F4 (g22, negative control cgroup).** `guest/g22-stopverify.sh:38` falls back to the constant
  `/system.slice/b6r1-a22-survivor.service` when `ControlGroup` is empty. That cgroup is then not "captured", as F-A22
  requires. Fix: record `A22-negative-cgroup` with `fallback=yes/no`. Preferably read `ControlGroup` before `sh` exits,
  for example with `sleep 5` in the survivor command.
- **F5 (minor robustness).**
  - `g18:59` and `g20:13` match `status=3` as a substring. It would also match `status=30`. Use `grep -Eq 'status=3( |;|$)'`.
  - `g22:49` matches the survivor PID as a substring (`both_has`). Use a word-bounded match. This was already the case at r4.
- **F6 (housekeeping).** `vmproof/guest/__pycache__/helpers.cpython-312.pyc` (05:06, from the fixer's py_compile) sits in
  the kit source dir. New-Kit copies only named files, so it is not shipped. Delete it anyway.
- **F7 (repo runbook, outside the kit).** The runbook at 7e2181a (HARDWARE_RUNBOOK.md:740-744) carries the condition 1
  `attach_disconnected` paragraph with line wraps and an ASCII apostrophe ("writer's"). The ruling uses "writer’s".
  The content matches, but the text is not byte-exact. The contract's §8.4 copy is byte-exact. Leave it to the code
  reviewer whether that matters.
- **F8 (contract, informational).** The two r1 "proof checks" quoted bullets ("Rehearse A17 through A27 ..." and
  "Correct A23’s dry-run command ...") are not in the contract verbatim. Their substance is implemented in the kit and
  is covered by the r2 condition 5 and 6 texts, which are verbatim. The r1 ruling did not direct those bullets into the
  contract, so nothing is required.

## 1. Kit changes vs ruling conditions

| Item | Kit evidence | Result |
|---|---|---|
| g18 F-A18 | `g18-units-halt.sh` | MATCH |
| g19 A19a | `g19-negatives.sh:14-47` | MATCH |
| g19 A19b | `g19:51-63` | MATCH |
| g19 A19c | `g19:68-80`; `helpers.py` deny_open | MATCH |
| g19 A19d | `g19:85-149`; `helpers.py` wal_facts | MATCH |
| g20 / g20bc | `g20-f094.sh:30-31`; `g20bc-sweep-peers.sh:69-84` | MATCH |
| g22 F-A22 | `g22-stopverify.sh` | MATCH (F4 is a robustness note) |
| g23 | `g23-tripwire.sh` | MATCH |
| census.py | `census.py:28-34, 76` | MATCH |

- **g18 F-A18**
  - `:14` HALT is checked before anything else.
  - `:19-25`: if `/var/lib/jarvis-interlock` exists, it is listed and never modified. If it is absent, `install -d -o root -g root -m 0700` creates it.
  - `:26`: `/srv/jarvis-repos` is created `jarvis:jarvis 0750` when absent.
  - `:27-39`: both must be real non-symlink directories with the exact owner and mode, or the script records FAIL and
    STOPs before any unit install.
  - `:53-60`: ExecStartPre `status=3` and the journal `JARVIS-HALT-REFUSAL` are captured before cleanup.
  - `:62-67`: stop and reset-failed, then `ActiveState=inactive` and UnitFileState disabled or static.
  - `:47-48`: ReadWritePaths are recorded and the unit files are never edited.
- **g19 A19a**
  - `:15-16` records the original mode.
  - `:17-18` installs an EXIT trap that restores it.
  - `:23-26`: under the unchanged A17 confinement, `os.access` is false.
  - `:28-31`: the separate DAC variant unit (`run_a17_unit "$F"`, lib.sh:80-87) gives true, and nothing is written.
  - `:32-35`: preflight rc != 0 with `[FAIL] scope_guard_os_enforced = False` and blocker `scope guard is advisory`.
  - `:36-41`: `writable_governance_targets` is recorded and must contain `$F`. scope_guard.py:344 at 7e2181a returns a sorted list of strings, so the membership test is exact.
  - `:42-44`: restore, then verify against the recorded original.
  - `:45-46`: the unchanged A17 rerun must give GO-READY (HALT-only).
- **g19 A19b**
  - `:51-53`: stop the socket and the service, then require both socket entries absent.
  - `:54-56`: the blocker must contain `state writer unavailable: SOCKET_PATH`.
  - `:57-63`: restart, then PING on both sockets.
- **g19 A19c**: each path and each operation is checked separately (`:72-80`).
  - `helpers.py` deny_open: `open_ok` requires PermissionError with EACCES.
  - `connect_ok` requires OperationalError with `sqlite_errorname == SQLITE_CANTOPEN`.
  - A successful connect is recorded as `CONNECTED` and fails the control.
- **g19 A19d**
  - Database, witness and lock: every non -wal/-shm regular file of the state dir and the store is hashed (`:85-87, 113-118`). The same file set and the same hashes are required.
  - WAL and SHM are recorded before and after (`:119-120`).
  - WAL rule (`:121-149`): an empty or unchanged WAL is OK. A new or changed nonempty WAL needs either zero committed frames or committed frames byte-identical to before. An unparseable WAL, or a removed nonempty WAL, is a FAIL.
  - wal_facts follows the SQLite WAL format: header checksum, salt match, cumulative frame checksum, and frames up to the last commit frame. The heredoc `&& wrc=0 || wrc=$?` is safe under `set -e`.
  - The oversize control is 196609 bytes (`:105-107`). The 16385-byte sample is checked separately as ERR_MALFORMED (`:109-111`).
- **g20 / g20bc**
  - `jcap` (lib.sh:92-104) requires journalctl rc 0 and that an end-of-window logger marker reads back.
  - The absence of `SWEEP_PASS|STATE-WRITER-SWEEP` counts only when the capture succeeded (`g20:30-31`, `g20bc:71-72`).
  - The A20c window starts after A20b. A20b ends with ≥1 s of sleep and other work before `t1`, so A20b lines cannot fall inside it.
  - A20c(5) (`g20bc:73-84`):
    - the actual `$VPY -c` sys.path is printed and saved;
    - syspath_owners runs through `-c` from `/srv/jarvis/app`;
    - `A20c-5-covers` requires every printed entry and all its ancestors in the checked set, with the empty entry resolved to `/srv/jarvis/app`;
    - `A20c-5-empty-entry` requires `''` to be present and the cwd to have been checked.
    - Missing entries (python312.zip) are still added to `seen` (helpers.py:214-228).
  - The A20b checks are unchanged against .bak-r4 (diff shows only the A20c tail).
- **g22**
  - PING ok is required.
  - The live, nonempty ControlGroup is captured with MainPID in `cgroup.procs` (`:16-25`).
  - Both controls run as `/usr/bin/python3 -I -B <script> <unit> <cgroup>`, each as a separate argv element (`:27, 43`).
  - Exit 0 for the positive control. Exit 1 naming the survivor for the negative control.
  - H0 is checked after each control.
- **g23**
  - The probe runs `/usr/bin/python3 -I -B -S -c` and catches only PermissionError with errno EACCES at the execv (`:41-42`).
  - The kit requires rc 0 and the exact line `A23-EXPECTED-EACCES` (`:44-45`).
  - The probe-window census must be valid and contain the exec denial for /usr/bin/true (`:47-50`).
  - The exact alert line is matched as a fixed string (`:15, 60`).
  - Every alert reason is recorded (`:61-62`).
  - The allowlist source is LIVE or "E-T5 hermetic". Invalid boot evidence gives FAIL (`:64-72`).
  - The dry run uses `--dry-run --assume-halt-absent --since-boot`. Nonmutation checks: cursor stat+sha256, HALT identity, and directory listings (`:76-88`).
  - A missing, unreadable or unparseable census gives FAIL: `:21`, and `census_window` at `:25-38` with `--strict`.
  - With `-S` and the exception caught, the Ubuntu apport excepthook (sitecustomize) no longer loads. That explains the
    three apport denials in the first rehearsal; this is my inference, to be confirmed live.
- **census.py**: `--strict` exits 3 on any unparseable line and 4 on unreadable stdin, and SUMMARY carries `lines=`
  (`census.py:28-34, 76`). It ships in formal Clone A's manifest: `Invoke-B6R1-CloneA.ps1` `$kitNames` (+census.py,
  25 files) and in the Diag kit (27 files).
  - The prior diag's A23 census shows `unique=4 denied=4` over serials 2629-2632: one record per denial. Kernel+audit
    transport double counting therefore does not happen on this image. That supports the "exactly one exec record"
    rule (gd-enforce.sh:36-40).

## 2. Weakening vs .bak-r4 / .bak-r3 (reviewed baseline: the .bak-r4 hashes equal REVIEW-CLONEA-CANDIDATE's g18 b123217a, g19 bc296060, g20 19bce578, g20bc 6ef44cc6, g22 d75f332a, g23 c6fd4e6b)

Relaxed conditions, every one allowed by the ruling:

1. **A19a, unchanged-A17 blocker check.** The old check "blocker scope guard is advisory naming $F" in the unchanged A17
   is replaced by the DAC-variant checks. F-A19a found the old check unreachable because of the read-only mount, and
   its exact text replaces it.
2. **A19a restore.** The old check required exactly `jarvis-state:jarvis-state 600`. The new one requires equality with
   the recorded original ("Restore and verify the original mode"). The probe's statefiles-600 checks still cover the
   absolute mode during pass 2.
3. **A19b.** `CONNECT` becomes `SOCKET_PATH` (F-A19b).
4. **A19c.** sqlite3 failure changes from PermissionError to OperationalError/SQLITE_CANTOPEN (F-A19c). This is
   stricter overall, because a successful `connect()` alone now fails.
5. **A19d.** WAL/SHM changes used to fail via the `*.db*` hash compare. SHM churn and an empty WAL are now admissible,
   and a changed WAL is admissible only with no new committed frames. Condition 5 explicitly allows this.
6. **A23.** The probe now passes on rc 0 plus the marker line, where it used to require rc != 0 plus PermissionError
   text. This is the condition 5 exact text, and it is stricter because only EACCES is caught.

Everything else is equal or stricter:
- g18: exact ActiveState and UnitFileState, plus the directory STOP.
- g19d: every file hashed; 16385 now checked.
- g20 and g20bc: capture proof plus STATE-WRITER-SWEEP.
- g22: PING and a live cgroup.
- g23: exact alert, dry-run flags, cursor and HALT nonmutation, strict census.
- gd-enforce scan:
  - counts are now summed by record, where it used to count unique rows;
  - the a23 window needs exactly one exec record, where it used to allow any number;
  - a capture-validity check is new.
- lib.sh: `run_a17_preflight` expands to the identical command line as .bak-r5.

**HALT lint (my own grep).** I grepped every non-backup `guest/*.sh`, `guest/*.py`, `*.ps1` and `lib/*.ps1` for
rm/mv/truncate/unlink/install/chmod/chown/touch/cp/ln/tee/dd/sed -i and for `>` redirects on lines that mention HALT or
/etc/jarvis:
- The only HALT removal is `v9-03-release.sh:42` (`rm -- "$HALT"`). Its EXIT, HUP, INT and TERM trap re-asserts HALT (`:25-36`) and is installed before the rm.
- `v9-reassert.sh` only creates HALT and sets its owner and mode.
- `g01-stage2.sh:98-134` asserts HALT (touch/chown/chmod 0644) at Stage 2. It creates and never removes.
- `g19:169` touches `/etc/jarvis/x`, not HALT, inside a ReadOnlyPaths confinement that must fail with EROFS.
- `rm -rf` in g28 and gd-syntax target `/var/tmp/b6r1-hermetic` and a `mktemp -d` dir.
- `New-Kit -CloneA` refuses v9 files and runs Test-HaltLint (B6R1-Common.ps1:191-226). Both the Clone A and the Diag kits go through it.

Result: HALT is never removed or modified on Clone A or in the diagnostic kit. The V9 release is confined to
v9-03-release.sh with its trap (unchanged since 11-12 17:15, sha c7d6801e...).

## 3. Diag -Pass2

- **Order** (`Invoke-B6R1-Diag.ps1:192-229`):
  - ratelimit off, then the boot record;
  - window a14: A14-A16 (cold start 1), probe c1, coldstart c2;
  - then a17, then a20bc (before a18), then a18, a19, a20, a22, a23, a24;
  - window a25: g25 (A25-A27), then the host A27 enrollment block;
  - the final scan and the boot-end record come last.

  A27 is the last proof step. Every proof step sits between its own `mark`/`scan` pair.
- **Scan rules** (`gd-enforce.sh:20-45`):
  - the capture is valid only with journalctl rc 0, census `--strict` rc 0 and a SUMMARY line;
  - outside a23, `nd+nx` must be 0. In a23 exactly one intentional exec record is allowed and no other DENIED record;
  - any LOSS row, matching audit_lost, rate limit, backlog, hold-queue overflow, "callbacks suppressed" or printk limit, gives FAIL;
  - boot_id and window bounds are recorded.
- **Positive control.** Capture validity is per window: journalctl rc plus census parse. There is no per-window kernel
  marker. The a23 window's "exactly 1" exec record, and g23's ≥1, prove at least once that kernel/audit records reach
  the journal. That stops a silently empty capture from passing every window. Optional improvement: write a marker to
  `/dev/kmsg` per window.
- **Window gaps.** There are sub-second gaps between `--until @u` and the next `mark`. Nothing runs in them except
  ssh/mark, and the scan sleeps 2 s before `u`. Same-second overlap at a mark over-includes, which fails closed.
- **Labelling.** The label appears in the title (`:80`), the log (`:82`), the `label` results row (`:335`) and the
  `P2-candidate` and `P2-verdict` evidence.
- **Gates.**
  - RAM gate: refuses below 2.3 GB free or when any VM is running (`:63-71`).
  - `CustodianWaitMinutes` defaults to 600 (`:40`).
  - The clone name must match `^jarvis-b6r1-diag-\d{6}[a-z]?$` and must not already exist (`:52, 307`).
  - Protected-VM pre-state is recorded and both protected VMs must be poweroff (`:304-305`).
- **Teardown** (`Complete-Teardown`, B6R1-Common.ps1:335-371) runs in `finally`. It collects the guest tar and checks its
  sha256, powers off, runs `unregistervm --delete`, and records `A29-deleted`. It then re-records the protected state:
  gateb2 must be byte-identical, and the cleanbase diff is recorded.
- **Continue and verdict.**
  - Each pass-2 entry runs regardless of earlier failures (`:233-238`).
  - `P2-verdict` is FAIL if any row added since pass 2 began has status FAIL (`:239-243`).
  - Guest FAIL verdicts become rows through `Invoke-Step`'s VERDICT parse, and a nonzero step exit adds a FAIL row (B6R1-Common.ps1:139-144).
  - Soft statuses in pass-2 scripts are limited to A15-label NOT-RUN (AppArmor absent), A19g NOT-RUN and A23 NOT-RUN
    (AppArmor absent). An AppArmor-absent clone would still FAIL `E-c1-label` and `E-c2-label`, which require
    `jarvis-state (enforce)`. So no false PASS.
  - The only gap is F3: a thrown exception leaves no verdict row.
- **Bash pitfalls checked.**
  - `rec` always returns 0 and toggles `set +e`.
  - Pipelines under pipefail use `{ grep || true; }`.
  - Command substitutions inside command arguments do not trigger `set -e`.
  - The jcap marker grep `-q` matches the last line, so there is no SIGPIPE.
  - The only abort hazard found is F1.
- **PowerShell pitfalls checked.**
  - `$ok -is [array]` is normalized.
  - `Add-Result` uses `[void]`, so it leaks no pipeline output.
  - `Invoke-Guest` returns the exit code and does not throw.
  - `$ScriptDir` uses a `$PSScriptRoot` → `$MyInvocation.MyCommand.Path` fallback.
  - Inside the dot-sourced lib, `$PSScriptRoot` is the lib's own dir, so `KitSrc` resolves correctly.

## 4. Contract r2.9

- **Header and footer.** Line 3 says "revision 2.9" and line 2132 says "END OF CONTRACT revision 2.9".
- **Change log.** The r2.9 change log (`:169-186`) has every item, including the §8.9 R1-1..R1-3 row and the Decision 53
  custody disclosure (line 185; see F2).
- **Byte compare** (my own script, `python -I`). It takes the "> " blockquotes, the curly-quoted strings and the
  code-block lines from both rulings' CONDITIONS and searches the contract for each, unmodified:
  - 22 of 24 MATCH exactly;
  - the 2 non-matches are the r1 proof-check bullets (F8).
  - Matched items:
    - r1 §8.4 three paragraphs (each once, line 1867-1871);
    - r2 condition 1 paragraph (line 1794);
    - **NSS paragraph** (cond 2, §3.10);
    - **condition 6** (2 occurrences: §7.2 :1457 and §8.4 :1871);
    - WP-E "any logged UNIX-socket denial" (:1378);
    - F-A18 (§7.2 A18 + §8.6);
    - **F-A19a** (A19 + §8.9 R1-1);
    - F-A19b and F-A19c (each 2);
    - F-A22 A22 text;
    - A19(d) WAL text;
    - A20/A20c journal sentence (2);
    - A23 probe text;
    - the profile header (2);
    - the ExecStart;
    - the four rule lines.
- **§8.4 listings vs repo at 7e2181a, byte-for-byte** (whole block, not only rule lines):
  - the profile listing equals `01-CORE-ENGINE/deploy/apparmor/jarvis-state` (1432 bytes, IDENTICAL);
  - the service DEPLOY-SYNC block equals `deploy/state/jarvis-state-writer.service` (IDENTICAL; the ExecStart has `-I -B -S`);
  - the socket block equals `deploy/state/jarvis-state-writer.socket` (IDENTICAL).
  - Rule order: `/usr/lib/python3.12/ r,` sits immediately before `/**`, and the three rules sit immediately after `/etc/localtime r,` in order.
- **Runbook at 7e2181a.** It has:
  - the same ExecStart;
  - the F-A18 `install -d ... 0700` (2 occurrences, same count as the contract);
  - the §8.8 verifier invocation (3 occurrences, same count as the contract);
  - `SOCKET_PATH` in Stage 13 R1-2;
  - no `CONNECT` and no old `-I -B -c`.

  Stage 13 R1-1..R1-3 (runbook :2226-2235) correspond to contract §8.9 (:1995-1998). The condition 1 paragraph is not
  byte-exact in the runbook (F7).
- **§8.9 edit.** The R1-1..R1-3 edit did land after the fixer record. The contract sha changed from 1dcb357c... in the
  record to af22209e... (mtime 05:12:24). I re-checked it at the end of this review: still af22209e..., and the quote
  compare is unchanged (22/24, the 2 being F8).

## 5. Clone A / Clone B drivers vs REVIEW-CLONEA-CANDIDATE

- `.bak-r5` of both drivers equals the reviewed hashes: CloneA c41d6ea0, CloneB bea58720.
- The diffs contain only the intended changes:
  - CloneA: the `$ScriptDir` fallback, and census.py added to `$kitNames` (+4/-2).
  - CloneB: the `-HpAuthorizationRecord` default moved after `param()`, and `$ScriptDir` used for the lib and `hp-records` (+6/-3).
- The HP-record checks (whole-word clone name, Decision 50, owner line, record under hp-records) are unchanged.
- `lib\B6R1-Common.ps1` is unchanged from the reviewed 7481c563.
- All reviewed safety properties hold: forbidden VM names, linked clone only, port 2222, cmd /c capture, LF/no-BOM kit,
  HALT lint, teardown deletion.
- Guest lib.sh and helpers.py `.bak-r5` equal the reviewed 98d7586c and d0b693d2. Their diffs are additive (`run_a17_unit`,
  `jcap`, new helper verbs), and `run_a17_preflight` builds a byte-identical command.

Other observation: the worktree D:\jarvis-work\b6r1\final is dirty (`M core/state_writer.py`,
`tests/test_state_writer.py`, `tests/test_state_writer_linux.py` on top of 7e2181a). The drivers archive the committed
`-Commit` from `-Repo` (default C:\Users\DELL\Downloads\jarvis-h0), so uncommitted edits are not shipped. Condition 6
wants the suites on the *final tip*, so the director should settle whether those edits become a new tip. If they do,
the diagnostic must run on that tip.

## sha256 of reviewed files

Contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` (r2.9, final check): `af22209e6af9cf1bb1a0243c3971b2cef701dd3c1b0a907b5cb7117a5c84e134`

```
308bba80c2ed3adf37c1a752f3a62127be6e23f66ebb23b4938d2e75d81a126c  guest/census.py
a6c3199a05c2ab374469270ca7289489eb01720ef6cdb89711d8d9351e944d78  guest/g00-platform.sh
892a657e7fc96297434d9fde2d935779b49f5779e3b527f710a733aeac6bff97  guest/g01-stage2.sh
de408b0facc0acd766c90791ec318419ab500f91972fa97afd6b58ada55a117f  guest/g02-install.sh
d2acfaf9fe817a04751ca8a0815ebece419e3cd7dbb17674f824a2ab87913a92  guest/g03-prehash.sh
226dad3ae1e358bf557884fada9327dcf21e235587ff4ecd1a925a014ffc71d5  guest/g04-preenroll.sh
e87016a1ffb079d2da01f4c9d2ada25a7cc451b91175131507ac2218e4d11cd2  guest/g07-lr-suites.sh
7ebdb0b5308d350450d59028318b4618f4948f59db7893d4a41af1cbce0dfc83  guest/g08-postenroll.sh
25d3e8ad2fad327f3c91ce488e54f858f77c339bd8aedb819be15d451a575b4c  guest/g11-store.sh
766fc981f328546944e6cce47926e3cce4576c4f7272573f5ce14d80ed7a6dc3  guest/g14-writer.sh
0c4835c94ce553a407a1174ae4544271c8497f97024bfdbf2981359dbc62a6be  guest/g17-preflight.sh
4d1251fdf6c0cfb0d771d9b71813563ae74c74a093eb65ee1b6db4630ec54460  guest/g18-units-halt.sh
52e876edb6c0517c8399e12e7547d0980adaf923f1b7556397e5f263efed9e30  guest/g19-negatives.sh
1616ba73eda9d3586466e7ad267b3f992cf832dda30209b202681fc5637bb2f5  guest/g20-f094.sh
1d01ea601f89b27291635e52b645b723e379030bb75638d09e0ca5e5fa2a2943  guest/g20bc-sweep-peers.sh
bd660cb631a937c7baa3b218160b00e37c2d203f5c5bea77ed2386d58b9e71f1  guest/g22-stopverify.sh
71670d15b5d387699d2059a3c5db8e1ce3378ca8264cf28488a815bd43f2b2da  guest/g23-tripwire.sh
ff584c5ab2edd1891403b0475e472325050219e51d69cfd3d7fab770e59b5b15  guest/g24-autonomy.sh
8bee7086cd8a86d7ffb3c7b14163e3ab073afcdb225fda0e3eb6bd845c7d67ba  guest/g25-status-trip.sh
1d5034413c5bfaae4ad19b45a44a9a95f34173ac17d5835bf81d5dc9f3145bae  guest/g28-hermetic.sh
ce85b3672f1691c765c6d4dd18843584d0d3f5a07fb2eb11231cea517e1ff221  guest/g29-collect.sh
b343b4fe111a6c6800addc8aa4da89bc0f4544eb33b4ab194848ae8b70959ca0  guest/gd-census.sh
7a49fc3c3146b0fca67a3c9e33ead03290616c0a15d1f175ee431a705aaf3dff  guest/gd-enforce.sh
459fd98df5ed989415c7cfc2838e90eba41a3f2db4ed41c4a9f35b03d7f7e590  guest/gd-syntax.sh
d1c1f58ce339cb84dfa7477b9b7fe6ce8bc42932f9742adb8638faf6ca71b078  guest/hbstate.py
9fa185effc3d841a7ad699bc386392cc88f3783b1c622667bac1cf3edc6bb32d  guest/helpers.py
790e3131bc3515dba1dc3dae3583d39a2f1cd3dd60d4dbd06d9e88b4b41827f2  guest/lib.sh
67b32bd7c62c7840158696f9982e8cf52799cc4f767003a14ed65ee10633ecc0  guest/proofclient.py
6136cc28b76384e8874744ac3e20da275af5baad4766167aa8818088bd154226  guest/v9-00-marker.sh
6892b837456d43f5959a78d61352ea820445c1d5c9fced302118dfd06cc71f51  guest/v9-01-units.sh
c7d6801e39aeefc438ea9f9835f700f5cb48a86ee587cd0399128336056483b5  guest/v9-03-release.sh
4dabffed3659353e7bc0b428126a0251c3d3f5655db792268b58f17d24930354  guest/v9-reassert.sh
7b3545474b9c31392099791ccb3f4397ce0342fb7ab54879f05ed6112cba14b9  Invoke-B6R1-CloneA.ps1
648fe79b2b02cb57bfc08ce54d0a04c2f1810a8dcebe8ab5e4b967f8f35a74ea  Invoke-B6R1-CloneB-V9.ps1
5d7a99121b870086be3b6980efdb7fd336b4ce9579c8c2196093192967fd1a30  Invoke-B6R1-Diag.ps1
7481c56335232ce967f23872bf3a52e1c80d028f0b7f1d0dd1f7b38ecd6f9224  lib/B6R1-Common.ps1
```

All r5 hashes equal RESULT-r2-contract-kit.md §2. If any file changes after this review, this record no longer covers it.

Live behaviour of every r5 change remains UNVERIFIED until the pass-2 diagnostic run.

Ruled by: none (independent review only). Second-person check: pending (Javed).

File: D:\jarvis-work\b6r1\REVIEW-r2-kit.md. VERDICT: PASS-WITH-FIXES (BLOCKING: none).
