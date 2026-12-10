# NTI re-run 2, 2026-12-10 (F-093/F-094; Council rec. 9 items 1-6): results

Status: **evidence only.** No design decision, no finding registered, no repo file changed, no hold lifted.
F-093 and F-094 stay OPEN. Ruled by: none. Second-person check: pending (Javed).

Authorization:
- `audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md` **decision 19**: approves Council recommendation 9, an evidence-only re-run on one disposable clone, with downloads limited as in decision 11.
- **Decision 11**: downloads limited to sqlite3, apparmor-utils and dpkg-dev; the X1 source halves are GAP.

Design input: `COUNCIL-f093-nti-design-1210-r1.md` §3.1, §3.2 and §4.1 items 1-6. Previous run: `NTI-RUN-1210.md`.

Platform (the evidence holds for this and only this): Ubuntu 24.04.5, kernel `6.8.0-155-generic` (Ubuntu 6.8.0-155.155, upstream 6.8.12), systemd `255.4-1ubuntu8.18`, AppArmor userspace `4.0.1really4.0.1-0ubuntu0.24.04.9`, Python 3.12.3, repo `aec1c878fde4` (the same shallow tar as run 1, sha256 `783fe850...0b33`). AppArmor went from .7 to .9 during the install, as in run 1 (`evidence\apt-simulate.txt`). Single VM, single run.

All paths below are under `D:\jarvis-work\linux-runs\nti-1210-r2\`. Every VM command is in `runner.log`.

---

## 0. Headline

1. **Items 1, 2, 3, 5 and 6 PASS, plus the two open questions.**
   - The fixed profile has no allow-`x` rule and contains `deny /** x,`.
   - The `.Private` hole is demonstrated under the old profile and closed under the fixed profile.
   - `executable_identity_bound = True` holds under confined Stage 6.
   - The oversize matrix is correct at every size.
   - The 1A epoch modes work.
   - Masking under `/usr/local/lib` works, including template instances, and a planted shadow is detected.
2. **Item 4 (X3-3 cgroup) FAILED. This is a real effect, not a harness defect: the fixed profile makes confined processes unkillable by PID 1 and by root.**
   - The hand-written base dropped abstractions/base's `signal (receive) peer=unconfined,`.
   - `systemctl stop` then reported **`Result=success` / "Deactivated successfully" while both processes kept running**.
   - Root `kill -9` returned `Permission denied`.
   - A one-line variant with that rule restored a clean stop.
   - Details in §2.4. Not interpreted further here (no design decision).
3. **Side effect on detection (X1-d):** plain `deny /** x,` is quiet.
   - The 300-exec burst produced **0** DENIED records, against 10 in run 1.
   - The same burst under `audit deny /** x,` produced 10.
   - Details in §2.1.

---

## 1. Procedure and kit changes

### 1.1 VM and procedure
- **Preflight.** jarvis-cleanbase and jarvis-gateb2 were powered off. Another runner's clone (`jarvis-lnx-b6bisect-1210`, later `-us-1210`) was running on host port 2222. **I did not touch it.** This run used port **2241**, after checking that it was free.
- **Clone.** `jarvis-nti-1210r2`, a linked clone of `jarvis-cleanbase` snapshot `clean-base`. The inherited 2222 rule was deleted and replaced with 127.0.0.1:2241.
- **Packages (decision 11).**
  - Command: `apt-get install -y --no-install-recommends sqlite3 apparmor-utils dpkg-dev`, with no `apt-get update`.
  - apt resolved 17 new and 2 upgraded packages, the same set as run 1. The upgrades were apparmor and libapparmor1, .7 to .9.
  - Evidence: `evidence\apt-simulate.txt`, `evidence\apt-install.txt`.
- **Network cut.** Right after the install, the guest's default, 8.8.8.8 and 8.8.4.4 routes were deleted. DNS then timed out (`getent_rc=124`) and the connect test failed (`curl: (7) ... Couldn't connect`, `curl_rc=7`). See `evidence\net-cut.txt`. No other download happened.
- **Uploads.** Kit and repo tar were uploaded and hash-verified on the guest (`tmp\upload-check.txt`).
- **Discovery passes (disclosed; not evidence).** These were done before the final run.
  - Pass 1: X0 alone. It caught a bug in my own static check: the comment "replaces abstractions/base" matched.
  - Pass 2: a complain-mode census (`disc.sh`) of label, bindverify, forkhold, both preflights, status and the sweep under `jarvis-nti-xc`. For this pass `kernel.printk_ratelimit=0` was set on the clone, then restored to 5.
  - The census showed only three things:
    - `/etc/ssl/openssl.cnf r` (4 records).
    - getattr on inherited, disconnected fds: `dev/null` (4) and the StandardOutput file (1).
  - I added only `/etc/ssl/openssl.cnf r,`. The disconnected-fd getattr was **not** granted. Output: `tmp\disc-census.txt`.
  - The census did not exercise signal delivery, so it could not reveal the §2.4 effect.
- **Final run.** `q/out` was deleted, then `run-r2.sh` ran: X0, X1, X2, X3, X5b, X4 phase1, from a fresh X0 (exit 0, `final.console`).
  - X5 (freshness) was not in r2 scope.
  - X4 phase2 (reboot) was not run; it is not in Council item 6.
- **Supplementary probes, after the final run (evidence only).**
  - `ev-cg.sh`: journal and kernel records for the X3-3 failure.
  - `supp-stop.sh`: fixed profile vs fixed + `signal (receive) peer=unconfined,`.
  - `ev-denied.sh`: every DENIED record for the profile this boot.
  - `ev-rootkill.sh`: root `kill -9`.
- **Teardown.** Clone powered off, then `unregistervm --delete`. Not registered, folder gone (§5).

### 1.2 Kit changes
The kit copy is `kit-run\`. The original `D:\jarvis-work\build\nti` is **unchanged**: all 11 sha256 match runner.log's first lines, re-checked at the end.

Full diff: `kit-run.diff`, sha256 `2395ac879c9403975237ae31a74ae6bfb4949e6653c61040edd3344db2a329d6`. 7 files, +485 / -42. It includes the decision-11 edits carried over from run 1.

- **common.sh**
  - `ProtectHome=yes` added to `E3_PROPS`.
  - New names:
    - `PROFILE_A=jarvis-nti-xa`: fixed profile with `audit deny /** x,`.
    - `PROFILE_O=jarvis-nti-xold`: the original 12-10 profile text, used only for the .Private demonstration.
    - `PRIV_BIN=/home/ntix-priv/.Private/true-copy`.
- **x0-setup.sh**
  - New `write_profile`: **no abstractions include**, plus a hand-written minimal base:
    - `/etc/ld.so.cache r`
    - `/usr/lib/x86_64-linux-gnu/{,**} r / mr`
    - `/usr/lib/locale/** r`
    - `/etc/localtime`, `/usr/share/zoneinfo/** r`
    - `/dev/null rw`, `/dev/urandom r`
    - `/sys/devices/system/cpu/online r`
    - `/etc/ssl/openssl.cnf r`
  - Explicit ancestor rules `/ r, /opt/ r, /usr/ r, /usr/bin/ r`. The rest of the original rules are unchanged.
  - First line `deny /** x,`. The complain census copy `xc` leaves the deny out, because explicit deny rules still apply in complain mode and would hide the census control exec.
  - The old profile is kept as `write_profile_old`.
  - A jarvis-owned copy of `true` is planted under `.Private`.
  - Static check:
    - no allow `x` rule, with `audit deny` excluded from the scan;
    - global deny present;
    - no abstraction include;
    - the 4 ancestor rules present;
    - control: the old profile is still flagged.
  - Probe fixes and additions:
    - `cmd_halt` no longer calls `fromhex('none')`.
    - New commands: `haltgen` (payloads generated in Python), `bindverify` (the real `ExecutableBinding.verify()` plus `isdir('/proc/self/fd')`), `forkhold` (main process plus a forked child).
- **x1-exec.sh**
  - New `private_ix` case run under 6 configurations.
  - `bindverify` run under the aa and nti units.
  - Added an X1-d burst under `jarvis-nti-xa`.
- **x2-cutoff.sh**
  - Epoch at `/run/jarvis-nti-x2-epoch`: directory `root:jarvis-state 0750`, file `root:jarvis-state 0640`, replaced atomically.
  - The stand-in publisher opens the epoch with `O_NOFOLLOW`, requires uid 0 and mode 0640, and compares the content with boot_id, at (a) and at (c).
  - New checks: jarvis read of the epoch; mode, owner, stale and symlink tampering.
  - The run-1 paper-mode (0700) block was removed; run 1 already proved it.
- **x3-transaction.sh**
  - Explicit `executable_identity_bound = True` and no-`FD_EXEC_UNAVAILABLE` checks for confined Stage 6.
  - The old trivial cgroup check now reports GAP when `ControlGroup=` is empty.
  - New active-unit cgroup check, confined, with forkhold.
- **x4-maintenance.sh**
  - Template `nti-x4-tpl@.service` under `/usr/local/lib/systemd/system`.
  - Instance mask and template mask.
  - A prototype `attest_shadows()`: the `/etc` and `/run` shadow paths must be absent, FragmentPath must be under `/usr/local/lib`, and DropInPaths must be empty.
  - Planted shadow unit plus a drop-in directory.
- **x5b-haltchannel.sh**
  - `od -v` (the hex fix for the kept T-cases).
  - New 10-case oversize matrix, run CONFINED.
  - Explicit T14 connect-then-close.

---

## 2. Results per Council §4.1 item

### 2.1 Item 1: X0 + X1-b with the fixed profile, plus the new .Private case. **PASS** (detection side effect noted)

**X0** (`out\nti-X0.txt`; summary `X0 PASS=21 FAIL=0 GAP=1`). The GAP is the Codex stand-in, as in run 1.
```
PASS: preprocessed profile (no abstractions include) has no allow x/ix/px/cx/ux rule
PASS: global 'deny /** x,' present in the preprocessed profile
PASS: profile source includes no abstraction
PASS: ancestor rule present: / r,      (also /opt/ r, /usr/ r, /usr/bin/ r)
PASS: static-check control: the original profile (jarvis-nti-xold) is still flagged (2 x rules)
```
The profile text is in `out\nti-X0-profile.txt`. The preprocessed version (598 lines, mostly tunables) is in `out\nti-X0-profile-preprocessed.txt`.

**X1-b matrix** (`out\nti-X1.txt`; summary `X1 PASS=76 FAIL=0 GAP=4`). The GAPs are the two source halves (decision 11) and two X1-c items for code that does not exist at the pin.
- Every case behaves exactly as in run 1:
  - control: executed;
  - aa and nti: `denied EACCES`, except `tmp_copy`, which is `setup_denied EACCES`;
  - E3 alone stops memfd, memfd via /proc, shebang, the noexec copy and the tmp copy.
- The raw JSON for control, aa, e3 and nti is byte-identical to run 1. The sha256 values `eec5c031`, `bbf230ed`, `c189c2b8` and `f0b22e62` match run 1's.
- All 11 escape probes are blocked under aa and nti. The escape JSON is identical to run 1 (`0e6127b6`, `da230f4a`).
- Burst: 300/300 denied.

**New .Private case** (`private_ix`):
```
INFO: case private_ix: control=[executed ] old_profile_aa_only=[executed ] fixed_aa_only=[denied EACCES]
      e3_only(ProtectHome)=[denied EACCES] old_profile+e3=[denied EACCES] fixed_nti=[denied EACCES]
PASS: X1-b private_ix: hole DEMONSTRATED under the ORIGINAL profile without ProtectHome (executed)
PASS: X1-b private_ix: FIXED profile (AppArmor only) denies the exec [EACCES]
PASS: X1-b private_ix: full fixed NTI unit (AppArmor + E3 + ProtectHome) blocks it [denied EACCES]
PASS: X1-b private_ix: ProtectHome=yes alone stops the original profile's route (second barrier) [denied EACCES]
```
- Council's expectation in §3.1 is met: executed under the old profile without ProtectHome, denied under the fixed profile.
- Caveat 1: the planted file was put there by root. Whether jarvis could create such a file itself is a DAC question and was not tested.
- Caveat 2: `ProtectHome` and AppArmor both return EACCES, so the e3 and nti results do not show which layer stopped the exec. The aa-only and old+e3 rows separate the two layers.

**X1-a with the fixed profile.** Open question 1; answered in §3.

**Detection side effect (X1-d), as evidence:**
```
INFO: DENIED exec records for profile jarvis-nti-x since the X1-b AppArmor run: _TRANSPORT=kernel: 2, _TRANSPORT=audit: 0
INFO:   denied exec name: 1 name="/dev/fd/3"  /  1 name="/proc/self/fd/3"
INFO: burst: denied in process=300; records kernel=0 audit=0
INFO: kernel rate-limit/backlog notices during burst: 0
INFO: audit-deny burst: denied in process=300; DENIED records kernel=10 audit=0      (profile jarvis-nti-xa)
```
- Under `deny /** x,` the 300 denied execs produced **0** records and no rate-limit notice. Run 1, with no deny rule, produced 10.
- With `audit deny /** x,` (profile `xa`) the same burst produced 10, the same as run 1.
- Only the two fd-path execs (`/dev/fd/3`, `/proc/self/fd/3`) were logged under the plain deny. My reading is that they did not match the `/**` deny and were refused only because no allow rule covers them. This is consistent with the data, but I did not verify it.
- The kit's "PASS: X1-d default transport is kernel" line is literally true (2 records), but it is not a meaningful delivery check under this profile.

### 2.2 Item 2: Stage 6 executable binding under confinement. **PASS**
Stage 6 under the fixed profile + E3 + ProtectHome, old layout (`out\nti-X3-files\x3-stage6-cur.txt`):
```
  [ok  ] executable_identity_bound = True
PASS: X3-0 r2: Stage 6 confined (fixed profile + E3): executable_identity_bound = True (FD_BOUND)
PASS: X3-0 r2: no FD_EXEC_UNAVAILABLE blocker
```
- `True` means `executable_security.mode = FD_BOUND` (`bootstrap.py:120,152`).
- The remaining blockers are the expected HALT and F-093 (`scope guard is advisory`). F-093 and F-094 are still reproduced (X3-0 PASS lines).

Direct probe with the real `ExecutableBinding(path).verify()`, under both the aa and nti units. The two JSON files are byte-identical (`out\nti-X1-files\x1b-bind-{aa,nti}.json`, sha256 `ff523d12...e7478`):
```
"codex": {"construct_reason": null, "verify": "ok"}, "systemctl": {"construct_reason": null, "verify": "ok"},
"label": "jarvis-nti-x (enforce)", "proc_self_fd_isdir": true, "proc_self_fd_stat": "ok"
```
The X1-b exec matrix is unchanged (§2.1), so identity binding and "no exec" hold together under this profile.

### 2.3 Item 3: X5b oversize with the harness fixed. **PASS**
- All 10 payloads were generated in Python and sent from a **confined** client (`jarvis-nti-x`).
- Per-case JSON: `out\nti-X5b-*.json`. Sink log: `out\nti-X5b-halt.log`.

| spec | bytes sent | sink log | HALT | level |
|---|---|---|---|---|
| lowerO:257 / rand:257 | 257 / 257 | `verb=HALT ... reason=oversize` | yes | PROPOSE -> PROPOSE |
| lowerO:305 / rand:305 | 305 / 305 | `verb=HALT ... reason=oversize` | yes | unchanged |
| lowerO:4096 / rand:4096 | 4096 / 4096 | `verb=HALT ... reason=oversize` | yes | unchanged |
| lowerO:65000 / rand:65000 | 65000 / 65000 | `verb=HALT ... reason=oversize` | yes | unchanged |
| rand:256 | 256 | `verb=HALT ... reason=b'\x90h...` (not oversize) | yes | unchanged |
| lowerP:256 (`LOWER PROPOSE` + spaces) | 256 | `verb=LOWER level=PROPOSE` | no | PROPOSE |

- Every case got an ACK.
- `lowerO` (`LOWER OBSERVE` padded) never lowered: the level stayed PROPOSE in every case.
- The 256-byte boundary is accepted as a true LOWER, as the protocol says.
- The `unit=` field shows the confined units, for example `unit=/system.slice/nti-x5b-lowerO-257.service uid=999`.

T14:
- **Explicit connect-then-close** (confined): `verb=HALT ... unit=unknown reason=empty`, HALT yes, level PROPOSE, PASS.
  - Note: `unit=unknown`. The peer had already exited when the sink read `/proc/<pid>/cgroup`, so the requester's unit was not recorded in this case. SO_PEERCRED uid=999 still was.
- **T14 'none'** (now connect, send nothing, wait): the sink logged `reason=timeout` and the client got ACK.
- The other run-1 X5b results were reproduced (T1-T13, fuzz 40/40 HALT, EACCES for nobody and jarvis-state, killed sink gives no ACK, flood).
- Summary: `X5b PASS=36 FAIL=0 GAP=3`. The GAPs are rotation, PID-1-socket-unavailable and real trip/set_level, as before.

### 2.4 Item 4: non-trivial X3-3 cgroup check. **FAIL** (real effect, evidenced)
The old oneshot check now reports honestly:
```
GAP: X3-3: oneshot diag unit's ControlGroup= was empty when read (failed oneshot already cleaned up); nothing inspected here
```
Active-unit check: a confined + E3 unit running `forkhold 120` (`out\nti-X3.txt`):
```
INFO: active unit: ActiveState=active ControlGroup='/system.slice/nti-x3-cg.service' probe={ "attr_current": "jarvis-nti-x (enforce)", "child": 6544, "pid": 6505}
PASS: X3-3 r2 positive control: cgroup /system.slice/nti-x3-cg.service holds 2 processes while active (populated 1)
FAIL: X3-3 r2: after stop cgroup /system.slice/nti-x3-cg.service populated=1 procs=2
FAIL: X3-3 r2: processes survived: 6505 6544
```

Cause, from `evidence\x3cg-signal-evidence.txt`:
```
systemd[1]: nti-x3-cg.service: Failed to kill main process 6505 (python3), ignoring: Permission denied
systemd[1]: nti-x3-cg.service: Failed to kill control group /system.slice/nti-x3-cg.service, ignoring: Permission denied
systemd[1]: nti-x3-cg.service: Killing process 6505 (python3) with signal SIGKILL.   (repeated, also denied)
systemd[1]: nti-x3-cg.service: Deactivated successfully.
systemd[1]: nti-x3-cg.service: Unit process 6505 (python3) remains running after unit stopped.
kernel: apparmor="DENIED" operation="signal" profile="jarvis-nti-x" pid=1 comm="systemd" requested_mask="receive" signal=term peer="unconfined"
kernel: apparmor="DENIED" operation="signal" profile="jarvis-nti-x" pid=1 comm="systemd" requested_mask="receive" signal=kill peer="unconfined"
systemctl show: Result=success ActiveState=inactive ControlGroup=
--- signal rules: abstractions/base vs fixed profile
abstractions/base:143:  signal (receive) peer=unconfined,
jarvis-nti-x:71:        signal (send, receive) peer=jarvis-nti-x,
```
- The cgroup.kill path (`Failed to kill control group`) was refused too.
- systemd ended the stop in about 47 ms. It did not wait out TimeoutStopSec.
- It left the processes running in a cgroup that `systemctl show` no longer reports (`ControlGroup=` empty).
- The processes ended only when their own sleep expired.

Supplementary controlled comparison (`evidence\supp-stop.txt`). The two profiles differ only by one line, shown in the diff in the file.
```
== profile jarvis-nti-x
stop took .047022735s; Result=success; cgdir=present; survivors=[9315 9317]
   4 Failed to kill control group ... Permission denied / 4 Failed to kill main process ... Permission denied
   1 Unit process 9315 (python3) remains running after unit stopped. (also 9317)
== profile jarvis-nti-xs   (= jarvis-nti-x + 'signal (receive) peer=unconfined,')
stop took .029280319s; Result=success; cgdir=gone; survivors=[]
```

Root SIGKILL (`evidence\root-sigkill.txt`):
```
uid=0(root) gid=0(root) groups=0(root)
pid 9771 label=jarvis-nti-x (enforce)
root kill -9 9771 rc=1   kill: Permission denied     (same for child 9773)
1 s after root kill -9:  9771 / 9773 still running, label jarvis-nti-x (enforce)
kernel: apparmor="DENIED" operation="signal" profile="jarvis-nti-x" comm="sh" requested_mask="receive" signal=kill peer="unconfined"
```
- Verdict on Council's item-4 criterion: the positive control PASSED (the cgroup is populated while active). The after-stop emptiness FAILED under the fixed profile. Under the one-line variant `xs` it PASSED (directory gone, no survivors).
- How to fix this, and what it means for HALT, stop and the "cgroup empty" binding, is a design question for Council and Aditya. It is not decided here.
- This was not visible in run 1: abstractions/base carried the rule, and the run-1 cgroup check was trivial.

### 2.5 Item 5: X2 with the 1A epoch mode. **PASS** (prototype publisher)
`out\nti-X2.txt`; summary `X2 PASS=25 FAIL=0 GAP=1`. The GAP is that the real publisher does not exist.
```
INFO: epoch dir: 750 root:jarvis-state; file: 640 root:jarvis-state
PASS: X2 epoch: jarvis (non-state) cannot read the epoch [denied:EACCES]     (jarvis groups: jarvis, jarvis-stateread)
PASS: X2 epoch: jarvis-state (the publisher) can read the epoch and it matches boot_id
PASS: X2 epoch: wrong mode 0644 refused [refused_a epoch]
PASS: X2 epoch: non-root owner refused [refused_a epoch]
PASS: X2 epoch: stale boot_id refused [refused_a epoch]
PASS: X2 epoch: symlinked epoch refused (O_NOFOLLOW) [refused_a epoch]
PASS: X2 control (no cutoff): committed and credited
INFO: case cut=epoch at=pre: 'refused_a epoch' ... at=a: 'refused_c epoch' ... at=b: 'refused_c epoch' ... at=c: 'committed' gen 4->5 credited=no
```
- HALT, inhibit and deadline: pre, a and b never commit; after (c) the commit lands but is never credited. The competing writer gets `busy:database is locked`.
- This is the run-1 behavior, now with the 1A modes.
- Remaining limits: a prototype publisher; the epoch content is a bare boot_id, not boot_id plus digests.

### 2.6 Item 6: X4 masking with units under /usr/local/lib/systemd/system. **PASS** (prototype attestation)
`out\nti-X4.txt`; summary `X4-phase1 PASS=15 FAIL=0 GAP=1`. The GAP is the run-1 note about `/etc` mask refusal, re-confirmed.
```
INFO: FragmentPath nti-x4-tpl@a.service = /usr/local/lib/systemd/system/nti-x4-tpl@.service
PASS: X4 mask: timer masked (masked), stopped (failed), and cannot be started
PASS: X4 r2: template instance nti-x4-tpl@a masked and cannot be started (... Unit nti-x4-tpl@a.service is masked.)
PASS: X4 r2: masked instance did not run           (other instance @b still ran: 'tpl b ...')
PASS: X4 r2: masked template: its instances cannot be started
PASS: X4 r2 attestation: clean before planting (no false positive)
INFO: probe FragmentPath now: /etc/systemd/system/nti-x4-probe.service; slow DropInPaths: /etc/systemd/system/nti-x4-slow.service.d/override.conf
PASS: X4 r2 attestation: shadow unit file /etc/systemd/system/nti-x4-probe.service detected
PASS: X4 r2 attestation: shadow drop-in dir nti-x4-slow.service.d detected
PASS: X4 r2 attestation: clean again after removal
```
- **Observation for Council: masking itself writes into `/etc`.** `mask` creates `/etc/systemd/system/<unit> -> /dev/null`, and the prototype attestation flags it during the mask: `[ /etc/systemd/system/nti-x4-tpl@a.service(symbolic_link->/dev/null) ... FragmentPath=/etc/systemd/system/nti-x4-tpl@a.service]`. A real attestation must define what it expects during maintenance. "Must be absent" alone conflicts with mask.
- Phase 2 (reboot, boot guard) was not re-run; it is outside item 6.

---

## 3. The two open questions (as evidence)

**Q-a. Does `deny /** x,` interfere with systemd starting the confined process? No interference observed.**
```
INFO: MainPID=4269 outside=/proc/4269/attr/current='jarvis-nti-x (enforce)' inside='jarvis-nti-x (enforce)'
PASS: X1-a: the ExecStart image is already confined as 'jarvis-nti-x (enforce)' (outside and inside agree)
INFO: label='jarvis-nti-x (enforce)' NoNewPrivs=1 Seccomp=2 CapBnd=0000000000000000
```
- Every confined unit in the run started normally under the deny profile: X1, X3, X5b and the supplementary probes.
- The `ExecStart` image `/usr/bin/python3` has only `rm` and is covered by the deny. It still started, so the entry exec is not checked against the target profile's file rules.
- The source half (Ubuntu `exec_invoke()` order) is still GAP (decision 11).

**Q-b. Does the fixed profile allow the `/proc/self/fd` check (`exec_verify.py:87`)? Yes.**
- `"proc_self_fd_isdir": true, "proc_self_fd_stat": "ok"` under both the aa and nti units.
- This comes from the `owner @{PROC}/@{pid}/** r` rule, not from a new grant.
- Functionally confirmed: the confined Stage 6 shows `executable_identity_bound = True` (§2.2), and `verify()` reaches line 87 only after the walk succeeds.

---

## 4. Other observations (record only)
- **All DENIED records for `jarvis-nti-x` this boot** (`evidence\denied-summary.txt`). The table below lists the categories. Everything else was intentional (escape probes, matrix).

  | Records | What | Effect |
  |---|---|---|
  | 16 | getattr on the disconnected path `dev/null` (systemd-provided stdin) | no functional failure seen |
  | 2 | getattr on the StandardOutput files | no functional failure seen; the output files were written |
  | 15 | signal receive from unconfined (term/kill) | §2.4 |
- The delivered census did not show the signal gap, because no signal was sent during the census. Discovery by census therefore covers file access only.

## 5. Integrity

- **Clone.** `jarvis-nti-1210r2` powered off, then `unregistervm --delete`. Still registered: False. Folder exists: False.
- **Registered VMs at the end:** jarvis-gateb, jarvis-gateb2, jarvis-cleanbase, plus the other runner's `jarvis-lnx-b6bisect-us-1210` (running, not mine, not touched).
- **jarvis-gateb2:** the state record is byte-identical pre and post (sha256 `d37a20ae...63dd`, the same value as all run-1 checkpoints).
- **jarvis-cleanbase:**
  - The `showvminfo` section is identical pre and post: powered off, snapshot clean-base, same disk, same 2222 rule. The disk files are unchanged.
  - Only `jarvis-cleanbase.vbox` (5610 -> 5613 bytes) and `.vbox-prev` were rewritten. That is VirtualBox's linked-clone media registry.
  - The other runner also created and deleted linked clones of cleanbase during this window (b6bisect, then b6bisect-us), so not all of this registry churn can be attributed to this run.
  - Records: `protected-jarvis-cleanbase-{pre,post}.txt` (`8592ab09...b32d` / `2d0426f7...fb43`).
- **No repo file changed:** the guest used a tar of `aec1c87`.
- **No-download rule:** no download beyond decision 11.

**Copy-back.** The guest's `sha256sum` covered 45 files plus the tar; the host checked each with `Get-FileHash`. **45/45 match, 0 mismatches.**
- `nti-r2-out.tar` sha256 `73a59e49f67dce9a612efc7a0c1150e51da83689103a821146f19732ab103e0a`, the same on guest and host.
- Guest list: `guest-SHA256SUMS.txt` (sha256 `824f90fa...66c4`). Extracted files: `out\`.

| File (guest-hashed, under `out\`) | sha256 |
|---|---|
| final.console | 3c265b455c26bee7659cf0d9bf6bc8ed484b27ac3d7c1199fc69371e62cb637c |
| out\nti-X0.txt | dbd633e61c5b5293bee259474ebf3a235e806b916c77615e56a1ee8dd1d8b105 |
| out\nti-X0-profile.txt / -preprocessed.txt | 90134abd9b9b936ecc4f2dbd5e35cef8a92dac957a640ec283cea29bd38adfa8 / 75e138ac97edeca6a7d9f09ae6376d3ed9640bf3a460b52f17209d120046e127 |
| out\nti-X1.txt | a39c57e3fd79e2d7393c6c0f4a365758150c779a04c7ca16d28a6505258080d2 |
| out\nti-X1-files\x1b-bind-aa.json = x1b-bind-nti.json | ff523d12f1d912d6adb7476e4255bdb689534a6dbb836e804606827a254e7478 |
| out\nti-X1-files\x1b-priv-{old,control}.json / {aa,e3,nti,old-e3}.json | e43a0374... / a03a23e6... |
| out\nti-X2.txt | 6b99b5b935c38b911e9a251d3cae459d144c2e383c03b4de0757f3ea5e15c657 |
| out\nti-X3.txt | d8e5b42db3cdb2168131e1e033b6427fe71899032ecab6b7ceb39bf632409f19 |
| out\nti-X3-files\x3-stage6-cur.txt | d047154f9d0bda952cb20c9f04d8163448449a4f409312d8c2761b91d5563645 |
| out\nti-X4.txt | 2cefe93ba033e16dc01bc5a67ea0815dcf76cc82e884dc7574ab6a19b2ed116b |
| out\nti-X5b.txt | 2f2aca61ae8bc4c627f9e578c205fa9e62db63d4cfe698c8fb068f4d162a8cfb |
| out\nti-X5b-halt.log | e7b6886dbe64549c8e321e07df03085bd4a52f5e478b0653525a69dc01d0c6ba |

Full 64-hex values for all 45 files are in `guest-SHA256SUMS.txt`.

Host-side files (captured over ssh by me, not part of the guest tar):

| File | sha256 |
|---|---|
| kit-run.diff | 2395ac879c9403975237ae31a74ae6bfb4949e6653c61040edd3344db2a329d6 |
| evidence\x3cg-signal-evidence.txt | 05134a2c93f198168e7ba98fafd9e2ae2a93e301cd9f7f2116e34b6553d36ec0 |
| evidence\supp-stop.txt | 8c02f5358d8ac12dda68d0d34ede1377c5bcfff529d64564d91fe457d8776b9f |
| evidence\root-sigkill.txt | 356ea99f7843ec0f66a9a97bce34ecc3d7dd13922346519e205fe735a701b492 |
| evidence\denied-summary.txt | aed2428946a452d9f486c70c88881565aa7928607766b213e1d9f5aa41212587 |
| evidence\apt-simulate.txt / apt-install.txt / net-cut.txt / guest-info.txt | e8ede306... / f86d7d5e... / bb126493... / f12d3a4a... |
| tmp\disc-census.txt (discovery, not evidence) | 9b3005273eb5a2bd27ac7a477a1e4f9b270759ef35af456d834a401d997dc6a4 |
| run-r2.sh / launch-r2.sh / disc.sh / ev-cg.sh / supp-stop.sh / ev-denied.sh / ev-rootkill.sh | fff705d7... / b691de60... / 78550889... / b9681967... / d9f9ee3f... / 2813b835... / f8c75b37... |
| kit-run\x0-setup.sh (final, guest-verified) | a9801132ee8eae44b87a7ba58aaeb1d950a4578f774bb1087d7e82ffbe700871 |
| kit-run\common.sh / x1 / x2 / x3 / x4 / x5b (guest-verified) | 62e69789... / b6c1da52... / 941eae30... / 1f09040f... / 5dcb14ec... / 96a83fc4... |
