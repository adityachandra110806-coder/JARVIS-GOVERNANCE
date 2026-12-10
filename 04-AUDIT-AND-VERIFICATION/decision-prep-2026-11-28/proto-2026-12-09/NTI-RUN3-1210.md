# NTI run 3, 2026-12-10 (F-093/F-094; Council r2 addendum rec. 11): results

Status: **evidence only.** No design decision, no finding registered, no repo file changed, no hold lifted.
F-093 and F-094 stay OPEN. Ruled by: none. Second-person check: pending (Javed).

Authorization:
- `audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md` **decision 32**: accepts `COUNCIL-f093-nti-design-1210-r2-addendum.md` in full, including rec 11, an evidence-only run 3 on one disposable clone with downloads limited as in decision 11.
- **Decision 11**: downloads limited to sqlite3, apparmor-utils and dpkg-dev. The X1 source halves stay GAP.

Design input: the r2 addendum, §2.3 recs 1-3, §2.4 (a)-(d), §3 (audit keyword) and §4 (X4, optional). Previous run: `NTI-RUN2-1210.md`.

Platform (the evidence holds for this and only this): Ubuntu 24.04.5, kernel `6.8.0-155-generic` (Ubuntu 6.8.0-155.155, upstream 6.8.12), systemd `255.4-1ubuntu8.18`, AppArmor userspace `4.0.1really4.0.1-0ubuntu0.24.04.9` (upgraded from .7 by the decision-11 install, as in runs 1 and 2), sqlite3 3.45.1, Python 3.12.3, repo `aec1c878fde4` (the same tar as runs 1-2, sha256 `783fe850...0b33`). Single VM, single run.

All paths below are under `D:\jarvis-work\linux-runs\nti-1210-r3\`. Every VM command is in `runner.log`.

---

## 0. Headline

| Item (rec 11) | Verdict |
|---|---|
| (a) item 4 again under S-A, with independent verification | **PASS** |
| (b) HALT-path kill during an open write transaction: plain, child ignores SIGTERM, SIGSTOPped child | **PASS** (all three) |
| (b) negative control: run-2 profile, no signal rule | **PASS**: the failure reproduces, and the independent checks catch it |
| (c) root `kill -9` of a confined process | **PASS**, but only after two disclosed harness fixes (§2.3). The first final-run FAIL was a harness defect. |
| (d) `audit deny /** x,` in the main profile; burst detection | **PASS**: 10 of 300 DENIED exec records |
| (d) known-noise note | Disconnected `dev/null` getattr noise **seen** boot-wide. It was **printk-suppressed** inside the burst window. Output-file getattr noise **not seen** this run (INCONCLUSIVE). |
| (e) X0, X1-a, X1-b exec + escape regression | **PASS**. The exec, escape and `.Private` JSON is **byte-identical to run 2**. |
| Optional X4 two-state mask prototype | **NOT RUN** (optional) |
| Kill interface observation | systemd used **per-process signals** on these stops. Root writing `cgroup.kill` **ended survivors that AppArmor had shielded from kill(2)**, with no DENIED record. One trial; see §3. |

---

## 1. Procedure and kit changes

### 1.1 VM and procedure
- **Preflight.**
  - jarvis-cleanbase and jarvis-gateb2 were powered off.
  - Another runner's clone, `jarvis-lnx-f102s2-final-1210`, was running on host port 2222. **I did not touch it.** It was gone by the end of this run.
  - This run used port **2243**, after checking that it was free (Get-NetTCPConnection).
- **Clone.** `jarvis-nti-1210r3`, a linked clone of `jarvis-cleanbase` snapshot `clean-base`. The inherited 2222 rule was deleted and replaced with 127.0.0.1:2243.
- **Packages (decision 11).**
  - Command: `apt-get install -y --no-install-recommends sqlite3 apparmor-utils dpkg-dev`, with no `apt-get update`.
  - apt resolved 17 new and 2 upgraded packages (apparmor and libapparmor1, .7 to .9), the same set as runs 1 and 2.
  - Evidence: `evidence\apt-simulate.txt`, `evidence\apt-install.txt`.
- **Network cut.** Right after the install, the default, 8.8.8.8 and 8.8.4.4 routes were deleted.
  - DNS: `getent_rc=124`.
  - Connect test: `curl: (7) ... Couldn't connect`, `curl_rc=7`.
  - Evidence: `evidence\net-cut.txt`. No other download happened.
- **Uploads.** All kit files, the repo tar and the run scripts were hash-verified guest against host, and every script passed `sh -n` (`tmp\upload-check.txt`).
- **No discovery pass** was needed: the profile file rules are unchanged from run 2.
- **Final run.** `q/out` was deleted, then `run-r3.sh` ran three stages, in this order:
  - X0;
  - X1 with `X1_SECTIONS="x1a x1b x1d"`, because X1-c (closure + complain census) is outside rec 11;
  - the new `x3k-killpath.sh` (`final.console`).
  - Exit codes: X0 0, X1 0, X3K 1. The X3K exit 1 is the single harness FAIL in K-c (§2.3).
- **Harness-fix re-runs of K-c only (disclosed, §2.3):** `nti-X3K-rerun-kc.txt`, then `nti-X3K-rerun-kc2.txt`. The first log, `nti-X3K.txt`, is kept unchanged.
- **Read-only evidence queries after the final run:**
  - `ev-denied-r3.sh` gives `evidence\denied-summary-r3.txt`;
  - a burst-window query gives `evidence\x1d-burst-window.txt`.
- **Teardown.** The clone was powered off, then `unregistervm --delete`. Not registered, folder gone (§5).

### 1.2 Kit changes
The kit copy is `kit-run\`, built from run 2's `kit-run` (guest-verified hashes; a pristine copy is kept as `kit-base\`). The original `D:\jarvis-work\build\nti` is **unchanged**: all 11 sha256 values match runner.log's start-of-run lines, re-checked at the end (11/11).

Full diff: `kit-run.diff` (kit-base to kit-run), sha256 `9fdb8ea1c5de055633aadfebc21cf9d0ec7df7a6acb5cc5fc9bf5f784866de1b`. 4 files, +363 / -23.

- **common.sh**
  - New `PROFILE_N=jarvis-nti-xnosig`: the exact run-2 profile text, used only as the negative control.
  - New `SIGRULE='signal (receive) peer=unconfined,'`.
  - `PROFILE_A` is no longer written.
- **x0-setup.sh**
  - `write_profile` takes a 5th argument, the signal line.
  - Main profile `jarvis-nti-x`:
    - first rule `audit deny /** x,`;
    - in the minimal base, `signal (receive) peer=unconfined,`, verbatim from abstractions/base line 143. The guest's `/etc/apparmor.d/abstractions/base:143` reads `  signal (receive) peer=unconfined,`.
  - `jarvis-nti-xnosig` = the run-2 text. Its only differences from run 2's `nti-X0-profile.txt` are the profile name, the self-peer name, and one comment line.
  - Static check additions:
    - (i) the preprocessed main profile must contain `audit deny /** x,`;
    - (ii) it must contain `signal (receive) peer=unconfined,` or a superset;
    - controls: the run-2 profile must be flagged on both.
  - The rest of the r2 static check is unchanged.
  - New probe command `txnhold DB SECS OUT MODE`:
    - a forked child opens the DB, takes `BEGIN IMMEDIATE`, inserts one row tagged `uncommitted-*`, reports, sleeps SECS, then COMMITs and writes a `.committed` marker;
    - `MODE` is `plain`, `ignterm` (the child ignores SIGTERM) or `sigstop` (the child ignores SIGTERM and SIGSTOPs itself while holding the transaction).
- **x1-exec.sh**
  - New `X1_SECTIONS` selector.
  - The X1-d burst runs on the main profile, with `StandardOutput=truncate:` a file so that both known-noise sources are present.
  - New X1-d r3 checks: the burst must produce DENIED exec records; every DENIED record in the burst window is grouped by class (`x1d-burst-denied-raw.txt`).
  - The r2 second burst under `PROFILE_A` is removed.
- **x3k-killpath.sh (new)**
  - K-a, K-b (3 variants + negative control), K-c, plus the kill-interface note.
  - Independent checks:
    - the cgroup path is captured while the unit is active, and `/sys/fs/cgroup<path>` is checked after stop (absent, or `populated 0` with empty procs);
    - a label scan of every `/proc/*/attr/current` for `jarvis-nti*`;
    - the unit's PIDs are checked for liveness;
    - kernel `operation="signal"` DENIED records are counted per profile.
  - Prototype helper for K-b, in this order:
    - HALT asserted (`/etc/jarvis-nti-x/HALT`);
    - epoch revoked (`/run/jarvis-nti-x3k/epoch`, root:jarvis-state 0640);
    - `systemctl stop`;
    - the independent checks;
    - verdict `STOP_VERIFIED` or `SURVIVORS -> HALT stays asserted`.
  - Two harness fixes after the first final run (§2.3): the K-c kill order, and zombie-aware liveness in K-c. `X3K_TAG` / `X3K_SECTIONS` were added so the re-runs did not overwrite the first log.
  - The final file is guest-verified at sha256 `335564bf...302f`.

---

## 2. Results per rec-11 item

### 2.1 (a) Item 4 again under the S-A profile. **PASS**
`out\nti-X3K.txt`, K-a:
```
INFO: active: ActiveState=active captured ControlGroup='/system.slice/nti-x3k-a.service' populated=1 procs=[4625 4628]
INFO:   pid 4625 label=jarvis-nti-x (enforce)      pid 4628 label=jarvis-nti-x (enforce)
PASS: K-a positive control: captured cgroup /system.slice/nti-x3k-a.service holds 2 labelled processes while active
INFO: kill config: TimeoutStopUSec=1min 30s KillMode=control-group KillSignal=15 FinalKillSignal=9 SendSIGKILL=yes SendSIGHUP=no
INFO: stop took 0.092s; Result=success ControlGroup=''
PASS: K-a: after stop the captured cgroup /system.slice/nti-x3k-a.service is gone (checked directly in /sys/fs/cgroup)
PASS: K-a: none of the unit's processes (4625 4628) survive
PASS: K-a: label scan of /proc/*/attr/current: no jarvis-nti* process anywhere
PASS: K-a: no operation="signal" DENIED record for jarvis-nti-x during the stop
```
- Every criterion in addendum §2.4(a) holds.
- The verification did not rely on systemd's `Result=`.

### 2.2 (b) HALT-path kill test during an open write transaction. **PASS** (3 variants); negative control **reproduces**
Set-up in every case:
- DB `/srv/nti-x/data/x3k.db`, DELETE journal mode, owned by jarvis.
- The unit is confined with the main profile plus E3, and `ReadWritePaths=/srv/nti-x/data`.
- The transaction holder is the **child**.

Positive control per case: `child_in_txn=True`, the rollback journal is present, a root `BEGIN IMMEDIATE` gets `database is locked (5)`, and the cgroup holds 2 processes.

| Case | Child | TimeoutStopSec | Stop took | systemd Result | Captured cgroup after | Label scan | Commit landed | DB after | signal DENIED | Helper verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| b-plain | plain | 5 | 0.060 s | success | gone | empty | no (0 rows, no marker) | free (hot journal rolled back by root opener) | 0 | STOP_VERIFIED |
| b-ignterm | ignores SIGTERM (SigIgn `...5000`) | 3 | 3.198 s | timeout | gone | empty | no | free | 0 | STOP_VERIFIED |
| b-sigstop | ignores SIGTERM, **state T** before HALT | 3 | 3.190 s | timeout | gone | empty | no | free | 0 | STOP_VERIFIED |
| b-neg (`jarvis-nti-xnosig`) | plain | 5 | 0.051 s | **success** | **populated=1 procs=[6727 6729]** | **6727, 6729 `jarvis-nti-xnosig (enforce)`** | no (see below) | **locked** | **8** | **SURVIVORS** |

In the ignterm and sigstop variants the FinalKillSignal path was taken:
```
nti-x3k-b-ignterm.service: State 'final-sigterm' timed out. Killing.
nti-x3k-b-ignterm.service: Killing process 5639 (python3) with signal SIGKILL.
nti-x3k-b-ignterm.service: Failed with result 'timeout'.
PASS: K-b b-ignterm: the FinalKillSignal (SIGKILL) path was taken after TimeoutStopSec=3 (journal 'timed out. Killing'; stop took 3.198s)
PASS: K-b b-sigstop positive control: the transaction-holding child is STOPPED (state T) before the HALT
PASS: K-b b-sigstop: the FinalKillSignal (SIGKILL) path was taken after TimeoutStopSec=3 (... stop took 3.190s)
```
- The state is `final-sigterm`, not `stop-sigterm`. The main process died on SIGTERM at once; the child that ignored it was then SIGKILLed after the timeout.
- In both variants `Result=timeout` is reported, but the independent checks found nothing left.

Negative control: the run-2 profile with no signal rule.
```
INFO:     systemctl stop took 0.051s; systemd says Result=success ActiveState=inactive ControlGroup='/system.slice/nti-x3k-b-neg.service'
INFO:     independent: captured cgroup ... -> populated=1 procs=[6727 6729]; unit pids alive=[6727 6729]; label scan=[6727:jarvis-nti-xnosig (enforce) 6729:jarvis-nti-xnosig (enforce)]
INFO:     helper verdict: SURVIVORS -> HALT stays asserted, step not credited, operator alerted (prototype)
INFO:   db after stop: ... root BEGIN IMMEDIATE -> locked:rc=5:Error: stepping, database is locked (5) ; uncommitted rows=0; commit marker=none
INFO:           4 pid=1 comm="systemd" requested_mask="receive" denied_mask="receive" signal=kill peer="unconfined"
INFO:           4 pid=1 comm="systemd" requested_mask="receive" denied_mask="receive" signal=term peer="unconfined"
INFO:     journal:       4 Failed to kill control group /system.slice/nti-x3k-b-neg.service, ignoring: Permission denied
INFO:     journal:       4 Failed to kill main process 6727 (python3), ignoring: Permission denied
INFO:     journal:       2 Killing process 6727 (python3) with signal SIGKILL.   (and 2x 6729)
INFO:     journal:       1 Unit process 6727 (python3) remains running after unit stopped.   (and 6729)
PASS: K-b b-neg NEG: failure reproduces: systemd Result=success while pids [6727 6729] survive
PASS: K-b b-neg NEG: the label scan catches the survivors even though systemd reports success
PASS: K-b b-neg NEG: captured-cgroup check catches it: populated=1 procs=[6727 6729] (ControlGroup= now '/system.slice/nti-x3k-b-neg.service')
INFO: K-b b-neg NEG: DB still LOCKED after the 'successful' stop
```
- Unlike run 2, `ControlGroup=` was **not** cleared this time: it still showed the path right after the stop. Either way, the captured-path check caught the survivors.
- Follow-up 1: root `kill -9` of both survivors returned `Permission denied` (rc=1), and both were still alive 1 s later. This reproduces run 2.
- Follow-up 2: root ran `echo 1 > /sys/fs/cgroup/system.slice/nti-x3k-b-neg.service/cgroup.kill` (rc=0). 1 s later: alive=[], cgroup gone, label scan empty, **0** signal DENIED records since the write. See §3.
- No commit landed in the negative control, because the cgroup.kill write ended the holder before its 40 s commit. The "post-HALT commit lands" consequence was therefore **not** shown in this run. What was shown is that the write lock was still held after systemd reported success.
- End state: 0 uncommitted rows, DB free, label scan empty.

### 2.3 (c) Root `kill -9` of a confined process. **PASS** (after two disclosed harness fixes)
The final result (`out\nti-X3K-rerun-kc2.txt`):
```
INFO: uid=0(root) gid=0(root) groups=0(root)
INFO: main 8681 label=jarvis-nti-x (enforce); child 8684 label=jarvis-nti-x (enforce)
INFO: root kill -STOP 8684 rc=0
INFO: child 8684 state after SIGSTOP: T
INFO:   pid 8684 is a zombie (state Z: terminated, not yet reaped by its parent 8681); counted as ended
PASS: K-c: root kill -9 of the confined SIGSTOPped child (8684) succeeded and it is gone within 1 s
PASS: K-c: root kill -9 of the confined main (8681) succeeded and it is gone within 1 s
PASS: K-c: label scan: no jarvis-nti* process anywhere afterwards
PASS: K-c: no signal DENIED record for jarvis-nti-x (root SIGSTOP + SIGKILL received)
```

Disclosure, in order:
1. **First final run** (`out\nti-X3K.txt`): `FAIL: K-c: root kill -9 of the confined SIGSTOPped child (7541): rc=1 state=gone`.
   - The root `kill -9` of the main process (7539) succeeded and the process was gone at once. The harness then killed the child.
   - But systemd had already torn the unit's cgroup down after the main exited, so root's kill hit `No such process`.
   - Harness ordering defect. No DENIED record was logged.
2. **Re-run 1** (`out\nti-X3K-rerun-kc.txt`), with the order fixed (child first): `root kill -9 8197 rc=0 -> ALIVE` (polled 1 s), then the main `rc=0 -> gone`.
   - The kill was accepted (rc=0, no DENIED record), but `/proc/8197` still existed.
   - Cause, confirmed in re-run 2: the killed child was a **zombie**, because its parent was sleeping and did not reap it.
   - The harness liveness test only checked for the `/proc` directory.
3. **Re-run 2** (`out\nti-X3K-rerun-kc2.txt`): liveness now reads `/proc/<pid>/stat` and counts state `Z` as ended, and records it (above).

Across all three attempts, every root signal to a confined `jarvis-nti-x` process returned 0, or ESRCH after systemd's own kill, and no `operation="signal"` DENIED record was logged for `jarvis-nti-x`. Each attempt is in `runner.log`.

### 2.4 (d) Audit keyword: burst detection with `audit deny /** x,` in the main profile. **PASS** (detection); noise partly INCONCLUSIVE
X0 static check (`out\nti-X0.txt`; summary `X0 PASS=24 FAIL=0 GAP=1`, the GAP is the Codex stand-in, as before):
```
PASS: preprocessed profile (no abstractions include) has no allow x/ix/px/cx/ux rule
PASS: r3: global 'audit deny /** x,' present in the preprocessed profile
PASS: r3: 'signal (receive) peer=unconfined,' (or superset) present in the preprocessed profile
INFO: r3: signal rules in jarvis-nti-x: signal (receive) peer=unconfined,    signal (send, receive) peer=jarvis-nti-x,
PASS: r3 static-check control: run-2 profile (jarvis-nti-xnosig) is flagged: no signal receive rule
PASS: r3 static-check control: run-2 profile (jarvis-nti-xnosig) is flagged: global deny lacks 'audit'
PASS: static-check control: the original profile (jarvis-nti-xold) is still flagged (2 x rules)
```

Burst (`out\nti-X1.txt`):
```
INFO: burst: denied in process=300; records kernel=10 audit=0
INFO: kernel rate-limit/backlog notices during burst: 1
PASS: X1-d r3: 'audit deny /** x,' in the MAIN profile: the 300-exec burst produced DENIED exec records (kernel=10 audit=0 of 300)
INFO:   burst DENIED:      10 operation="exec" name="/usr/bin/systemctl" requested_mask="x"
INFO: r3 burst window DENIED records: total=10 exec=10 getattr(noise candidates)=0 other=0
```
- **Where the loss happens** (`evidence\denied-summary-r3.txt`, `evidence\x1d-burst-window.txt`):
  - auditd is not installed, so audit records reach the journal through printk (`kauditd_printk_skb`), with `printk_ratelimit=5` and `printk_ratelimit_burst=10`.
  - The burst unit started at 07:34:46.205. The kernel then logged `kauditd_printk_skb: 80 callbacks suppressed` (07:34:47.020) and `210 callbacks suppressed` (07:34:53.779).
  - 80 + 210 = 290 = 300 - 10, so the suppression notices account exactly for the missing burst records.
  - The audit serial numbers jump from 290 (the last record before the burst unit) to 371 (the first surviving burst record), which also shows the gap.
- **Known noise.**
  - Disconnected `dev/null` getattr (`info="Failed name lookup - disconnected path" name="dev/null" requested_mask="r"`): **24 records boot-wide for `jarvis-nti-x`**, two per confined unit start. 2 more each for `xnosig` and `xold`.
  - The burst unit's own pair fell inside the suppressed range (serials 291-370), so **0 noise records appear in the burst window**. That is suppression, not absence.
  - Output-file handle getattr (run 2: 2 records): **0 records this boot**, even though the burst unit used `StandardOutput=truncate:/run/nti-x/out/x1d-burst.out`. Not observed. It may also have been suppressed. **INCONCLUSIVE** for this run.
- **Other DENIED classes boot-wide for `jarvis-nti-x`** were all the intended escape and matrix probes:
  - `create` ×4 (inet sockets);
  - `signal requested_mask="send" signal=cont peer="unconfined"` ×2 (the escape probe signal_peer);
  - `mknod` (state, app, /tmp);
  - `file_mmap` of codex ×2;
  - exec of codex, dash, python3.12, ld.so, `.Private`, and the `/dev/fd/3` and `/proc/self/fd/3` disconnected-path exec.
  - No `operation="signal"` **receive** record exists for `jarvis-nti-x` this boot. All 10 receive denials are for `jarvis-nti-xnosig` (the negative control).

### 2.5 (e) Regression: X0, X1-a, X1-b. **PASS**
- **X0:** PASS=24 FAIL=0 GAP=1 (§2.4).
- **X1-a** (`out\nti-X1.txt`):
  ```
  INFO: MainPID=3519 outside=/proc/3519/attr/current='jarvis-nti-x (enforce)' inside='jarvis-nti-x (enforce)'
  PASS: X1-a: the ExecStart image is already confined as 'jarvis-nti-x (enforce)' (outside and inside agree)
  INFO: label='jarvis-nti-x (enforce)' NoNewPrivs=1 Seccomp=2 CapBnd=0000000000000000
  ```
- **X1-b:** summary `X1 PASS=70 FAIL=0 GAP=2`. The GAPs are the two source halves (decision 11). The count is lower than run 2's 76 because X1-c and the r2 second burst were not run.
  - Every exec case is the same as in runs 1 and 2. `private_ix`: control and old-profile executed; fixed aa, e3, old+e3 and nti denied with EACCES.
  - All 11 escape probes are blocked under aa and nti, including `signal_peer` (`blocked EACCES`). The new receive rule did not widen **send**.
  - Raw JSON compared with run 2's guest sha256 list:

| File | r3 sha256 (prefix) | vs run 2 |
|---|---|---|
| x1b-control / -aa / -e3 / -nti.json | eec5c031 / bbf230ed / c189c2b8 / f0b22e62 | **identical** |
| x1b-esc-aa / -esc-nti.json | 0e6127b6 / da230f4a | **identical** |
| x1b-priv-{control,old} / {aa,e3,nti,old-e3}.json | e43a0374 / a03a23e6 | **identical** |
| x1a-label.json | 36a02005 | differs only in `"pid"` |
| x1b-bind-aa.json = x1b-bind-nti.json | ac07688e | differs only in one nanosecond timestamp in the codex stand-in identity, because the stand-in is installed fresh by X0. `verify: ok` for both binaries. |

Run 2 recorded the exec and escape JSON as byte-identical to run 1, so these are also identical to run 1 by those recorded hashes.

### 2.6 Optional X4 two-state mask prototype. **NOT RUN**
Optional under rec 11. Not attempted in this run.

---

## 3. Which kill interface systemd uses (observation, not verified against source)
- **Observed:**
  - **On the paths exercised, systemd 255 stopped the units with per-process signals.**
  - In the negative control, the kernel logged `operation="signal" ... pid=1 comm="systemd" ... signal=term|kill peer="unconfined"` (4 + 4). Those are kill(2)-style deliveries from PID 1 that AppArmor mediates.
  - systemd's journal shows `Failed to kill main process ...`, `Failed to kill control group ..., ignoring: Permission denied` and `Killing process N with signal SIGKILL` per PID.
  - In the S-A variants, the SIGKILL path likewise logs `Killing process 5639 (python3) with signal SIGKILL` per PID.
- **Directly observed (one trial):** a root write of `1` to the captured cgroup's `cgroup.kill` ended both `jarvis-nti-xnosig` survivors within 1 s, with **0** DENIED records. Those were the same processes that PID 1's kill(2) and root's `kill -9` could not end.
  - So on this kernel, the `cgroup.kill` interface was not subject to AppArmor signal mediation in this case.
  - This answers the r2 addendum §1 "Still open" item for this platform, one trial only.
- **Static:** the string `cgroup.kill` occurs 3 times in `/usr/lib/x86_64-linux-gnu/systemd/libsystemd-shared-255.so`, so the shared library references the interface.
- **Inference only:** on this stop path, systemd evidently did not end the processes through `cgroup.kill`. If it had, the negative-control survivors would have died, as they did when root wrote the same file. "Failed to kill control group" is therefore systemd's per-PID loop over the cgroup, not a refused `cgroup.kill` write. This was not checked against the systemd source (decision 11: no source download).
- No design consequence is drawn here.

## 4. Other observations (record only)
- `ControlGroup=`:
  - Run 2 saw it cleared over survivors.
  - In this run's negative control it was still set right after the stop.
  - In every S-A case it was cleared and the cgroup really was gone.
  - The captured-path check behaved correctly in both situations.
- **Hot journal.** After every kill of the transaction holder, `x3k.db-journal` was left behind (hot). The first root opener rolled it back, and the uncommitted row never appeared.
- **systemd `Result=` for the ignterm and sigstop variants is `timeout`.**
  - Their only survivor-free evidence is the independent checks.
  - The negative control showed `Result=success` over live survivors, again.

## 5. Integrity
- **Clone.** `jarvis-nti-1210r3` powered off, then `unregistervm --delete`. Still registered: False. Folder exists: False.
- **Registered VMs at the end:** jarvis-gateb, jarvis-gateb2, jarvis-cleanbase. None running. The other runner's clone was gone; it was not touched by this run.
- **jarvis-gateb2:** the state record is byte-identical pre and post (sha256 `d37a20ae...63dd`, the same value as all run-1 and run-2 checkpoints).
- **jarvis-cleanbase:**
  - The `showvminfo` section is identical pre and post: powered off, snapshot clean-base, same disk, same 2222 rule. The disk files are unchanged.
  - Only `jarvis-cleanbase.vbox` (5614 to 5418 bytes, the size from before either clone existed) and `.vbox-prev` were rewritten. That is VirtualBox's linked-clone media registry.
  - The other runner also deleted a cleanbase linked clone in this window (the `.vbox-prev` write at 07:38:34Z), so not all of the registry churn is this run's.
  - Records: `protected-jarvis-cleanbase-{pre,post}.txt`, sha256 `bffdd763...fa1a` / `1dfea4e0...4a28`.
- **No repo file changed:** the guest used the `aec1c87` tar.
  - **Host slip, disclosed:** one mis-directed `cmd` redirect created two untracked 35-byte error files, `kit-run.diff` and `kit-run.diffstat` (content `error: Could not access 'kit-base'`), in the repo root `C:\Users\DELL\Downloads\jarvis-h0` at 13:10:12.
  - I deleted them at once. `git status` afterwards showed only the pre-existing `rel.db`. Logged in runner.log.
- **No-download rule:** no download beyond decision 11.
- **Original kit:** 11/11 hashes unchanged.

**Copy-back.** The guest's `sha256sum` covered 34 files plus the tar; the host checked each with `Get-FileHash`. **34/34 match, 0 mismatches.**
- `nti-r3-out.tar` sha256 `abc6a551c21928908bd69683943a38f0d7064c1ddd5451df9db5a068ee92643a`, the same on guest and host.
- Guest list: `guest-SHA256SUMS.txt` (sha256 `e01d7736baad6b16c2665dfff7e0d89057f33fa85c6618e6c4eb3a543db59e66`). Extracted files: `out\`.

| File (guest-hashed, under `out\`) | sha256 |
|---|---|
| final.console | 4d6fb080ebd4edf04d2c38fb32e9e69906c28c7c49c4d77e527eb60ad71dd4a1 |
| out\nti-X0.txt | e136f5b848197a098c171a68fdd8e398b50c43b42943287df5cb511999b01438 |
| out\nti-X0-profile.txt / -preprocessed.txt / -nosig.txt | 78f29a68eb0a98b0e306afb5b087b9936baab9ae83209ede01feecff899485a6 / cc2f4d70faefee2e698b52722e2fe7914b6aca642a2bf4006b4eab16a6c0f46a / f041ff9c8c8c3c470b5b3c5ea7ab0b3ac5bc97a03804d204bab7e51c485285b1 |
| out\nti-X1.txt | b82d3bccbd3c805576f89f90bcdad1c67a13544c7fc08a42e6c0ebaa1a602527 |
| out\nti-X1-files\x1d-burst-denied-raw.txt | f0beade6b655b83b7397f14a23245ee834af08326239ae2999d4f03098686c7b |
| out\nti-X3K.txt (first final run, incl. the K-c harness FAIL) | d541a0fe5ef6dfd7803c796a3ef9804491590e91db687494cc71f6585ed3dc28 |
| out\nti-X3K-rerun-kc.txt / -rerun-kc2.txt | 8c320335f0e960ccc6e5755f518c2e7bd4a11540039897a953f005fb5d629ed1 / 3cbeb255b65db8b7f40020f43f570917bcc389dc2b3d5e7756b21f74b8828d7b |
| out\nti-X3K-files\all-signal-denied-this-boot.txt | 96bf6be7144e60b34f8ebec200986944e1d82101e8f66935c8589b5104a8a1b4 |
| out\nti-X3K-files\x3k-units-journal.txt | 8e00826fd19f87d380178387a7a8557bccd8e278ada7d6d3836cf0c5e87e9def |
| out\nti-X3K-files\x3k.db | 6e24f0cfd235df4542302f75ee82e6d118f8f28f18ff0fb49cebf938e4361c02 |

Full 64-hex values for all 34 files, including the X1 JSON listed in §2.5, are in `guest-SHA256SUMS.txt`.

Host-side files (captured over ssh by me, or written on the host; not part of the guest tar):

| File | sha256 |
|---|---|
| kit-run.diff | 9fdb8ea1c5de055633aadfebc21cf9d0ec7df7a6acb5cc5fc9bf5f784866de1b |
| kit-run\x0-setup.sh / x1-exec.sh / x3k-killpath.sh / common.sh (final, guest-verified) | eb4d253ae62219365b6dd36b02a141a089a98344608efa055eee017e77a2e154 / f3ce2aee3681b33eeed63be102c8fbde6e1eb5fd737d77a963d6ad83a9f7fc7c / 335564bf5e6c7098d7475d047dc4bacb1c57ca9ddf4e656ccce75e2c3f84302f / e669eeea0966b58162c2c85952d16ba9cd742c6490431075d7297a30a32d5855 |
| evidence\denied-summary-r3.txt | c5af48ae2a32a48d44c38ecf20501f437d3a33bcd5ecfd110462b70392e82532 |
| evidence\x1d-burst-window.txt | dd226f84c38d26a4564ffa3030b24c8a48f4a385887c0fbb1ac98206bc4fab03 |
| evidence\apt-simulate.txt / apt-install.txt / net-cut.txt / guest-info.txt | e8ede3067573e72ac4f2d577ff94ca3f27f0093190c0d2db52562a1f3ac4ce17 / 796ab308fbc722a8a6e54a209517993a29bdfc885b74b6ee6c84faba714b4f35 / dceff30de68b77d2e4f258c247d54ed30ab83e5ae8b9a2ab8e52213ce3b78254 / f12d3a4aa21c148f48bc7ae256d2ea85550f3f557b8584762a5821b523029534 |
| protected-jarvis-gateb2-pre.txt = -post.txt | d37a20ae8a524c686f72cd3c32b7b70e84699de3ea26d1888123226dee8363dd |
| run-r3.sh / launch-r3.sh / ev-denied-r3.sh / nti-lib.ps1 | d808315121af14afe7cd45a6e5f8c430d972d15f484d7fc38d243c1a5a2aabae / b691de603ed88e59eca1f287c817e6fcc9400d9636c28fe078d633c5513ac298 / 368f0ad8897023d5e1460e8422334077a8a414fadb362a998107ba6f5373c766 / cb4976f27922b28570312849ce54632d4a9e6805391807138a0259ef6f7a3434 |
