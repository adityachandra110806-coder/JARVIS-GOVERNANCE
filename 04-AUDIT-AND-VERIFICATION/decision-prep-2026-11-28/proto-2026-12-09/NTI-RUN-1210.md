# NTI run 2026-12-10 (F-093/F-094, experiments X0-X5b): results

Status: **evidence only.** No finding registered, no design choice made, no repo file changed,
no hold lifted. F-093 and F-094 stay OPEN. Ruled by: none. Second-person check: pending (Javed).

Authorization:
- JARVIS-OPEN-DECISIONS-2026-11-27.md line ~537: Council decision 6 answered YES (disposable linked clone of jarvis-cleanbase).
- `followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md`:
  - Decision 11 (line 20): the clone may download only sqlite3, apparmor-utils and dpkg-dev. The X1 source downloads are not run; they are GAP.
  - Decision 12 (line 25): delete the leftover VM jarvis-nti-1210.

## 0. Run history and what differs from the kit

1. **First attempt, 11:30-11:33. STOPPED** before X0. The clean base lacks `sqlite3`, `apparmor-utils`
   and `dpkg-dev`, and has no local .debs (`evidence\guest-info.txt`, `evidence\guest-apt.txt`).
   The clone `jarvis-nti-1210r` was deleted. Nothing ran.
2. **Decision 12 done, 11:35.** jarvis-nti-1210 was confirmed `VMState="poweroff"`, then removed with
   `unregistervm --delete`. That left an orphan saved-state file in the VM's own folder
   (`Snapshots\2026-12-09T22-29-34-843056100Z.sav`, 250,550,635 bytes). I removed that folder too.
   Both steps are logged.
3. **Run, 11:36-11:46,** on a fresh linked clone `jarvis-nti-1210s` (port 2231):
   - **Packages (decision 11).** Ran `apt-get install -y --no-install-recommends sqlite3 apparmor-utils
     dpkg-dev` with no `apt-get update` (6,924 kB fetched). apt also pulled 14 other new packages
     (binutils*, libdpkg-perl, make, bzip2, python3-apparmor, ...). It also **upgraded 2 installed
     packages, `apparmor` and `libapparmor1`, from 4.0.1really4.0.1-0ubuntu0.24.04.7 to ...24.04.9**,
     because apparmor-utils .9 depends on them. **So all experiments ran on AppArmor userspace
     24.04.9, not the base's .7.** See `evidence\apt-simulate.txt` and `evidence\apt-install.txt`.
   - **Network.** After the install, the guest's internet routes were deleted (default, 8.8.8.8,
     8.8.4.4) so no other download was possible, and again after the reboot. A connect test then
     failed (`curl: (7) ... Couldn't connect`). See `evidence\net-cut-phase1*.txt` and
     `evidence\net-cut-phase2.txt`. No other download happened.
   - **Kit copy.** The kit was copied to `D:\jarvis-work\linux-runs\nti-1210\kit-run\`; the original
     is untouched. Exact diff in `kit-run.diff` (sha256 `e63ac88a...85ab`):
     - x0: the `apt-get update` and `apt-get install` lines became a `dpkg-query` check that the
       same 7 packages are installed.
     - x1-a: the deb-src, `apt-get update` and `apt-get source systemd` lines were removed, so the
       source half reports GAP.
     - x1-b: `x1b_source` reports GAP and returns before any `curl`.
   - **Order deviation after X0.** X0 reported 1 FAIL (see X0 below), so `run-all.sh phase1` stopped
     after X0 as designed. I then ran the remaining scripts in `run-all.sh` order with a host-written
     `run-rest.sh` (sha256 `460ea465...0f66`): x1, x2, x3, x5, x5b, then x4 phase1. The kit README
     allows this ("You can also run a single experiment after x0-setup.sh"). The profile was not
     changed. Then: reboot, `run-all.sh phase2` (unchanged), which wrote the summary and sha256 list.
   - Not run: the optional X4 host-side snapshot/rollback step (an Aditya decision, plan 5.5).

Target: Ubuntu 24.04.5 LTS, kernel 6.8.0-155-generic (`Ubuntu 6.8.0-155.155-generic 6.8.12`),
systemd 255.4-1ubuntu8.18, AppArmor parser 4.0.1 (pkg .9), Python 3.12.3, SQLite 3.45.1. Repo
`aec1c878fde4` (shallow copy of master, never the real repo).

## 1. Summary (`out\nti-SUMMARY.txt`)
```
SUMMARY: X0 PASS=11 FAIL=1 GAP=1
SUMMARY: X1 PASS=65 FAIL=0 GAP=4
SUMMARY: X2 PASS=18 FAIL=0 GAP=2
SUMMARY: X3 PASS=15 FAIL=0 GAP=5
SUMMARY: X5 PASS=14 FAIL=0 GAP=2
SUMMARY: X5b PASS=26 FAIL=0 GAP=3
SUMMARY: X4-phase1 PASS=7 FAIL=0 GAP=1
SUMMARY: X4-phase2 PASS=11 FAIL=0 GAP=3
FAIL lines:
FAIL: preprocessed profile has exec rules:
```
The kit's PASS counts are its own line counts. My verdicts below also note harness weaknesses I
found in the output. Where those apply, a kit PASS is downgraded to INCONCLUSIVE.

## 2. Per experiment

### X0 setup: **FAIL (1 line); all setup steps themselves PASS**
```
FAIL: preprocessed profile has exec rules:
INFO:     owner @{HOME}/.Private/** mrixwlk,
INFO:     owner @{HOMEDIRS}/.ecryptfs/*/.Private/** mrixwlk,
```
- The static check "the preprocessed profile (with abstractions/base) has no x rule" fails.
  `include <abstractions/base>` brings in two owner-only `ix` rules for eCryptfs private
  directories.
- So the profile draft as written is **not** "no x rule anywhere" (its own comment and the paper's
  E2 intent).
- The `jarvis` account's home is `/nonexistent`, and the X1-b behavior matrix still denied every exec
  route. But the static property that the check tests does not hold.
- Everything else passed: repo pin, packages, AppArmor enabled, accounts (jarvis uid 999 with
  jarvis-stateread, jarvis-state uid 996), layout, HALT, harness, both profiles loaded
  (`jarvis-nti-x (enforce)`, `jarvis-nti-xc (complain)`), DBs provisioned in DELETE mode, no -wal.
- GAP: the Codex stand-in is a copy of `/usr/bin/true` (D-1(b) unverified).

### X1-a (PROPOSED criteria): behavior **PASS**; source half **GAP** (decision 11)
```
INFO: MainPID=3741 outside=/proc/3741/attr/current='jarvis-nti-x (enforce)' inside='jarvis-nti-x (enforce)'
INFO: label='jarvis-nti-x (enforce)' NoNewPrivs=1 Seccomp=2 CapBnd=0000000000000000
GAP: X1-a source: apt-get source systemd NOT run (owner decision 11 ...)
```
- Criterion (2): label `jarvis-nti-x (enforce)` read from outside and inside. Met.
- Criterion (3): full unit shows NoNewPrivs=1, Seccomp=2, empty CapBnd. Met.
- Criterion (1): the source call order in Ubuntu's `exec_invoke()`. Not tested (GAP), so X1-a as a
  whole is not fully met.

### X1-b (PAPER + PROPOSED): behavior **PASS**; kernel source diff **GAP** (decision 11)
- All 12 cases executed under the control. Under AppArmor-only and under the full NTI unit, every
  case was `denied EACCES`. The exception is `tmp_copy`, which was blocked one step earlier: the
  image could not be written (`setup_denied EACCES`).
- No exec succeeded under the profile (paper 5.2 FAIL condition not hit).
- Excerpt:
```
INFO: case codex: control=[executed ] aa=[denied EACCES] e3=[executed ] nti=[denied EACCES]
INFO: case ldso: control=[executed ] aa=[denied EACCES] e3=[executed ] nti=[denied EACCES]
INFO: case memfd: control=[executed ] aa=[denied EACCES] e3=[denied EACCES] nti=[denied EACCES]
INFO: case tmp_copy: control=[executed ] aa=[setup_denied EACCES] e3=[denied EACCES] nti=[setup_denied EACCES]
PASS: X1-b burst: all 300 execs denied
```
- **E3 alone** (no AppArmor) let codex, systemctl, sh, python re-exec, /proc/self/fd, fexecve and
  ld.so execute. It stopped memfd, memfd via /proc, shebang, the NoExecPaths copy and the /tmp copy.
- **Escape probes:** under both AppArmor-only and NTI, all 11 were blocked: manager bus, D-Bus,
  inet/inet6, signal peer, ptrace-read peer, PROT_EXEC mmap of codex, writes to state/app/HALT,
  unlink HALT.
  - Under NTI, inet was blocked with EAFNOSUPPORT, from RestrictAddressFamilies, before AppArmor.
  - Under NTI, unlink HALT was blocked with EROFS, from ProtectSystem, before AppArmor.
  - The bound binary stayed readable with O_RDONLY + fstat.
- "No PTRACE_EVENT_EXEC" is inferred from execve returning an error. No tracer was attached (as the
  plan says).
- Source half: GAP. The kernel is the 6.8 line (tag `Ubuntu-6.8.0-155.155`), but the diff was not
  fetched.

### X1-c (PAPER): **PASS** for what exists; **GAP** for the publisher, snapshot, observe and publish
```
INFO: closure: forbidden=[] subprocess=True ctypes=False
PASS: X1-c census control: one deliberate exec is seen (kernel=1 audit=0 ALLOWED exec records)
INFO: census preflight-cur: exit=1 exec records kernel=0 audit=0
INFO: census status-cur: exit=0 ... sweep-cur: exit=2 ... preflight-nti: exit=1 ... all kernel=0 audit=0
```
- No forbidden module or `capabilities.*` was loaded.
- `subprocess` **is** imported by `core.bootstrap` + `core.reconciliation_sweep`. It is not on the
  forbidden list; recorded as a fact.
- Zero exec records for noop, both preflights, status and the sweep, and the control was seen.
- Caveat: the control produced a single record. Record loss is shown in X1-d.

### X1-d (PROPOSED): **PASS**
```
INFO: auditd: installed=no active=inactive
INFO: systemd-journald-audit.socket: enabled=disabled active=inactive
INFO: DENIED exec records ... _TRANSPORT=kernel: 8, _TRANSPORT=audit: 0
INFO: burst: denied in process=300; records kernel=10 audit=0
INFO: kernel rate-limit/backlog notices during burst: 1
```
- The default transport is `_TRANSPORT=kernel`.
- Records are heavily lost:
  - 24 exec routes were denied in the AppArmor-only run, but only 8 DENIED exec records arrived
    (names: /dev/fd/3, codex x3, /proc/self/fd/3, dash, python3.12, systemctl).
  - Only 10 of the 300 burst denials produced a record.
- This supports the paper's "absence of records is never evidence".

### X2 commit cutoff (PAPER; PROTOTYPE publisher): **PASS** (prototype only)
- Control: committed and credited.
- HALT, inhibit, epoch and deadline crossed before (a), at (a) and at (b): no commit
  (`refused_a` / `refused_c`).
- Each crossed after (c): commit landed but was **not** credited.
- A competing writer got `busy:database is locked` between (b) and (d).
- With the paper's 0700 epoch dir the publisher returned `refused_a epoch` (design question 1).
- GAP: the real publisher and helper do not exist.

### X3 (PAPER / PROPOSED)
| Item | Result | Excerpt |
|---|---|---|
| X3-0 F-093 reproduced | PASS | `[FAIL] scope_guard_os_enforced = False`; blocker `scope guard is advisory` |
| X3-0 F-094 reproduced | PASS | Stage 9b-confined sweep `exit=2`, `workspace not writable` |
| X3-0 extra observation | INFO | Under the confined unit (AppArmor + E3), Stage 6 also showed `[FAIL] executable_identity_bound = False` and the blocker `executable configuration: FD_EXEC_UNAVAILABLE`. Reported as seen, not interpreted |
| X3-1 ScopeGuard ENFORCED for jarvis (PROPOSED) | PASS | `"uid": 999, "os_enforced": true, "verdict": "ENFORCED: ..."`; jarvis-state ADVISORY |
| X3-2 Stage 6 under the NTI layout | GAP (as expected) | `halted: True (runtime construction failed: attempt to write a readonly database)`; DB stayed DELETE (PASS) |
| X3-3 PID 1 evidence | PASS, with one weak point | InvocationID 57ffc447..., ExecMainCode=1, Status=1; 16/16 journal entries carry `_UID=999` and `_SYSTEMD_UNIT`; a forged entry was not attached; a detached child died with the unit. **Weak point:** the "cgroup empty after the step" PASS is trivial. `ControlGroup=` was already empty, because the oneshot unit had failed and was cleaned up, so nothing was really inspected |
| X3-4 UID inventory | PASS | Found plain (996x4), saved-UID `[0,0,996,0]` and fsuid `[0,0,0,996]` processes |
| X3-5 policy digest | PASS | `2ddb92f8...` -> `f9e2b79e...` after a one-rule change -> `2ddb92f8...` after restore |
| helper, Stage 15 and negative tests | GAP | not implemented at aec1c87 |

### X4 maintenance (PROPOSED): **PASS** for the in-guest mechanisms; **GAP** for the rest
- **Phase 1:**
  - The inhibit blocked the unit (`ConditionResult=no`); the unit ran after the inhibit was removed.
  - A pending job was visible (`nti-x4-dependent.service start waiting`); after cancel + stop, no
    job was left and the dependent unit never ran.
  - The stop result was verified (`ActiveState=failed Result=signal`).
  - The timer under `/usr/local/lib/systemd/system` was masked and could not be started.
  - Design note: `Failed to mask unit: File /etc/systemd/system/nti-x4-etc.service already exists.`
- **Phase 2:**
  - boot_id changed `ed5c3932...` -> `22db52b7...`.
  - The boot guard re-asserted HALT: `guard 22db52b7... 26.00`, then `bootprobe halt=yes ...
    uptime=28.22`.
  - The tmpfs epoch was gone.
- GAP: the off-guest witness and whole-guest rollback (host step not run); lost ACK, competing
  writer, drift and reset orders (tools absent).

### X5 read freshness (PAPER; reference read rule): **PASS** (reference rule only)
```
INFO: X5-1: commits=3000 reads=7103 overlapping=482 errors=24 violations=0 error_kinds=sqlite_OperationalError:24
INFO: X5-2 rule read: ERR sqlite_OperationalError:attempt_to_write_a_readonly_database   (owner recovery: ok 3000 delete)
INFO: X5-3 rule read: ERR wal_present_before   (after restore: OK 999999)
INFO: X5-4 rule read while EXCLUSIVE held: ERR sqlite_OperationalError:database_is_locked
INFO:   real: killswitch halted=True detail=safety_store_unavailable_at_init:_attempt_to_write_a_readonly_database
INFO:   real: autonomy current=OBSERVE / audit constructor_or_verify_raised=OperationalError
INFO: journal_mode after KillSwitch() as owner on a DELETE-mode copy: wal
```
- **X5-1:** 0 stale reads in 482 overlapping reads. The criterion needs more than 100 overlapping
  reads with zero stale reads. Met.
- **X5-2 to X5-4:** every injection made the read fail closed, and owner recovery restored the last
  commit. Note: in X5-3 the mode-drift-only case failed closed through a SQLite readonly error,
  *before* the rule's journal-mode check. So that check itself was not exercised.
- **X5-5:** the real modules as non-owner fail closed (halted / OBSERVE / audit raised). The DBs
  stayed in DELETE mode.
- **X5-6:** confirmed: `KillSwitch()` switches the DB to WAL.
- GAP: truthful freshness through the real code; the clean-state Stage 6 output.

### X5b halt channel (PAPER + PROPOSED; PROTOTYPE sink): **PASS**, except oversize **INCONCLUSIVE**
- **T1:** a confined client got ACK. HALT was fsynced before the ACK. Log entry:
  `verb=HALT ... uid=999 ... unit=/system.slice/nti-x5b-t1.service`.
- **T2:** a true LOWER went from APPROVE_TO_ACT to PROPOSE through the real AutonomyDial, with no
  HALT.
- **T3-T13:** each of LOWER-to-higher, RAISE, CLEAR, UNHALT, ARM, RESET, bare LOWER, `LOWER bogus`,
  lowercase `halt` and an empty datagram became HALT. The level stayed PROPOSE.
- **Harness defect: T14 'none' and the 305-byte oversize case.** In both, the client probe
  connected, then crashed in `bytes.fromhex` before sending anything (`ValueError: non-hexadecimal
  number found ...`). For the oversize case, `od` collapses repeated lines to `*`. The sink logged
  `reason=empty` for both (halt log lines 14-15).
  - T14 therefore tested "connect, then close without sending". That is a fair stand-in for "none".
  - **No 305-byte datagram was ever sent, so the oversize PASS is INCONCLUSIVE.** The 40-datagram
    fuzz (0-300 random bytes, all became HALT, level not raised) partly covers sizes above 256.
- `nobody` and `jarvis-state`: EACCES.
- **Sink killed mid-request:** the client got `eof` with no ACK, and the socket kept serving. The
  killed request left **no durable HALT** (the paper's residual).
- **Flood of 40 against MaxConnections=8:** `{"ack":8,"connect_error":0,"eof":32,"timeout":0}`,
  with 32 refusals in the journal. The socket served afterwards.
- No path cleared a halt or raised autonomy (paper 5.2 FAIL condition not hit).
- GAP: halt.log cap/rotation, PID-1-socket-unavailable, integration with the real trip/set_level.

## 3. Design questions from plan section 3 (evidence only, not answered)

The plan lists 4 questions.

1. **Epoch readability (X2).** With the epoch dir root 0700 and the file 0600, the stand-in publisher
   running as jarvis-state returned `refused_a epoch` (cannot read the epoch, so it fails closed).
   This matches the question's premise: under those modes the publisher cannot do check (a) or (c).
   Who should do those checks is not decided here.
2. **Timer masking (X4).** On systemd 255.4-1ubuntu8.18, `systemctl mask` of a unit whose file is in
   `/etc/systemd/system` failed: `Failed to mask unit: File /etc/systemd/system/nti-x4-etc.service
   already exists.` The same mask on a unit under `/usr/local/lib/systemd/system` worked, and the
   masked timer could not be started. A runtime drop-in was not tested.
3. **Writer journal mode (X5-6).** The real `KillSwitch()` run as owner on a DELETE-mode copy left it
   in `wal`. X3-2 also shows that the non-owner Runtime cannot be built over DELETE-mode, owner-only
   DBs at aec1c87 (`attempt to write a readonly database`). Both results point the same way as the
   question.
4. **Kernel pin (X1-b).** The test VM ran 6.8.0-155.155-generic (upstream 6.8.12), not an HWE kernel.
   The behavior matrix holds for that kernel. The source diff against v6.8 was not run
   (decision 11). The production pin is not known from this run.

Other observations, for the record only (not registered): the X0 `ix` rules from abstractions/base;
`FD_EXEC_UNAVAILABLE` / `executable_identity_bound = False` under confinement (X3-0); DENIED-record
loss (X1-d); the X5b oversize harness defect; the trivial X3-3 cgroup check; `subprocess` present in
the X1-c closure; the apparmor .7 -> .9 upgrade pulled in by decision 11's packages.

## 4. VM actions and integrity
Every VM command is logged in `D:\jarvis-work\linux-runs\nti-1210\runner.log`.
- No VM was running at either preflight. Port 2231 was used, not 2222. Inherited rules were deleted
  on both clones.
- `jarvis-nti-1210r` (first attempt) and `jarvis-nti-1210s` (this run) were powered off and deleted
  with `unregistervm --delete`. Neither is registered and neither folder exists.
- jarvis-nti-1210 was deleted under decision 12. Registered VMs now: jarvis-gateb, jarvis-gateb2,
  jarvis-cleanbase.
- **jarvis-gateb2:** state record byte-identical at every checkpoint (sha256 `D37A20AE...63DD` pre,
  post, pre2, post12, post2). Never touched.
- **jarvis-cleanbase:** `showvminfo` output identical at every checkpoint: powered off, snapshot
  `clean-base` (UUID 5c57150a...), same disk, same 2222 rule. Its disk files were never written.
  - Only `jarvis-cleanbase.vbox` and `.vbox-prev` were rewritten. VirtualBox maintains the linked-
    clone media registry there.
  - The `.vbox` is now 5418 bytes (5601 at start). 5418 is the size it had before the 03:52 clone
    existed. The 183-byte drop matches the media entry of the deleted jarvis-nti-1210 being removed.

## 5. Evidence (all under `D:\jarvis-work\linux-runs\nti-1210\`)

Copy-back check:
- In the guest: `sha256sum` of 30 files plus a tar. On the host: `Get-FileHash` of every extracted
  file.
- **30/30 match, 0 mismatches.**
- `nti-out.tar` sha256 `8095831800754281dc1cabf15d316986a640d1d9999b468443a02433749a5ff6`, identical on
  guest and host.
- The guest's hash list is `guest-SHA256SUMS.txt` (sha256 `9827ca20...8483`).

| File (under `out\`) | sha256 |
|---|---|
| out\nti-SUMMARY.txt | 5ac5c6cd5fe9ac3165cda23f7796629ed6df83e04084394ef01cac88a8238aba |
| out\nti-sha256.txt | 83548e827a1e39df9f80036d6e3a7dfa72bf4c1d16d223e08cb2f762050faca4 |
| out\nti-X0.txt | cfe23f7256c6da5a707c2cb49500cdf1552deef598136fb7ef0f900117384318 |
| out\nti-X1.txt | 62c32e91bae34c4a270378310328f23e1dd658b5a472de7e1aafd1713f4874c1 |
| out\nti-X1-files\x1b-control.json / x1b-aa.json / x1b-e3.json / x1b-nti.json | eec5c031... / bbf230ed... / c189c2b8... / f0b22e62... |
| out\nti-X1-files\x1a-label.json / x1c-closure.json | 638bd1e6... / 6d449822... |
| out\nti-X1-files\x1b-esc-aa.json / x1b-esc-nti.json | 0e6127b6... / da230f4a... |
| out\nti-X2.txt | 9d66f5afcdd08fa045924a69cde377c3088af576d80a6c6c92eae9419c225bb0 |
| out\nti-X3.txt | 4a4e00813acf876aed6b164e2cd1a8e2a46b3bc5ae4b8c18d61ce9b44f885c04 |
| out\nti-X3-files\x3-stage6-cur.txt / x3-stage6-nti.txt / x3-sweep-9b.txt | 806bc6f8... / 36bac9b0... / 5eb5533b... |
| out\nti-X4.txt | 2169e299933e3486c40d0bcfb93d3fe658f364de985cc1b71f40812c67a2006f |
| out\nti-X5.txt | 953f6a99eca058fc1e8f955cc908a01e10a2468f0b8d447248eaa6dbec17a0ee |
| out\nti-X5b.txt | 4ae29f5c4cc2c3a1a5531b84243bae833c9d90e04d6891ed037c397e18b6965d |
| out\nti-X5b-halt.log | 8150e7aee96d898562b6c9828f5e7106f6523088f1cb64fc5c1a92fcc904c592 |
| phase1.console / rest.console / phase2.console | 163456b1... / dc34984b... / ddb4ed55... |

The full 64-hex values for every file are in `guest-SHA256SUMS.txt`. The extracted files are in
`out\`.

Host-side files (written by me, not copied from the guest):

| File | sha256 |
|---|---|
| kit-run.diff | e63ac88ac4a302410cef5ea7c623ac98eb8f440de92878f728d3915642e285ab |
| run-rest.sh / launch.sh / launch-rest.sh | 460ea465... / 843b213c... / 498d984f... |
| evidence\apt-simulate.txt / apt-install.txt | e8ede306... / ac89593c... |
| evidence\net-cut-phase1.txt / -phase1b.txt / -phase2.txt | d5a8c6e0... / 85d9ded1... / 4e93e618... |
| evidence\guest-info.txt / guest-apt.txt (first attempt) | 7371a963... / 3394eff6... |
| nti-repo.tar (shallow aec1c87, uploaded) | 783fe85063fea4e96d22ea61dad41be44125fec03d1ba7c44e4deea99c2f0b33 (guest-verified) |
| kit-run\x0-setup.sh / x1-exec.sh (changed copies) | 7755886c... / 853f2090... (guest-verified); the other kit files are identical to D:\jarvis-work\build\nti |
