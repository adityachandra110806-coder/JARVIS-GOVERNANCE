STATUS: FINAL (recommendation)
Ruled by: Council (delegated by Aditya) — RECOMMENDATION ONLY; owner decides. Second-person check: pending (Javed)
Date: 2026-12-10

# COUNCIL-f093-nti-design-1210-r1: design recommendation after the NTI run (F-093 / F-094)

The Council here is a fresh, read-only Claude agent (G-3 EDIT 12-04). No Codex was used. Nothing was run on any VM. No repo file, kit file, register row or hold was changed; this file is the only output. Aditya may overrule any part of it.

**This document authorizes no implementation, no protected-file edit, no installation, no experiment and no register change. F-093 and F-094 stay OPEN.**

Inputs read:
- Run record: `followups\proto-2026-12-09\NTI-RUN-1210.md`
- Raw evidence: `D:\jarvis-work\linux-runs\nti-1210\out\out\nti-X0.txt`, `nti-X1.txt` (via `out\rest.console`), `nti-X2.txt`, `nti-X3.txt`, `nti-X3-files\*.txt`, `nti-X4.txt`, `nti-X5.txt`, `nti-X5b.txt`, `nti-X5b-halt.log`; `evidence\apt-install.txt`, `evidence\guest-info.txt`; `kit-run\x0-setup.sh` (profile text, lines 15-80), `kit-run\x2-cutoff.sh`, `kit-run\x3-transaction.sh`, `kit-run\x5b-haltchannel.sh`
- Plan: `D:\jarvis-work\build\nti\NTI-EXPERIMENT-PLAN.md` (section 3 = Q1-Q4)
- Paper: `followups\wave4-2026-12-06\W-f093-notoolimage-proposal-1206-r2a\RESULT.md`; ruling `COUNCIL-f093-notoolimage-review-1206-r2\RESULT.md` (ACCEPT WITH REQUIRED EDITS = G0 building blocks R1/R2/R3 only)
- Register: `FINDINGS.md:276-277` (F-093 High OPEN, F-094 Medium OPEN)
- Owner records: `JARVIS-OPEN-DECISIONS-2026-11-27.md` (Council decision 6 answered YES, disposable linked clone); `audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md` decisions 11 (downloads limited to sqlite3, apparmor-utils, dpkg-dev; X1 source halves GAP) and 12 (delete jarvis-nti-1210)
- Code at the pin: `01-CORE-ENGINE\security\exec_verify.py` (read in full), `core\bootstrap.py:114-123`

Platform the evidence holds for (and only for): Ubuntu 24.04.5, kernel `6.8.0-155-generic` (Ubuntu 6.8.0-155.155, upstream 6.8.12), systemd `255.4-1ubuntu8.18`, AppArmor userspace `4.0.1really4.0.1-0ubuntu0.24.04.9` (upgraded from .7 during the run), Python 3.12.3, SQLite 3.45.1, repo `aec1c87`. Single VM, single run, no repetition.

---

## 1. Evidence summary per experiment

Legend: **PROVEN** = directly shown by raw output on this platform (still one run). **FAILED** = criterion not met. **INCONCLUSIVE** = kit said PASS but the output does not support it. **GAP** = not tested.

### X0 setup (`out\out\nti-X0.txt`)
- **FAILED:** "preprocessed profile has no x rule". `include <abstractions/base>` (x0-setup.sh:22) brings in `owner @{HOME}/.Private/** mrixwlk,` and `owner @{HOMEDIRS}/.ecryptfs/*/.Private/** mrixwlk,`. The paper's E2 claim ("The profile has no `x`/`ix`/`px`/`cx`/`ux` rule", r2a §1.2) is false for the draft profile as written.
- PROVEN: accounts, layout, DBs in DELETE mode, no `-wal`, both profiles loaded (enforce + complain).
- GAP: the Codex stand-in is a copy of `/usr/bin/true`; D-1(b) (real binary) is unverified.
- Note: X1-X5b were run after this FAIL (the run record discloses the order deviation, §0.3). Every later AppArmor result was therefore obtained **with the ix rules present**. No X1-b case placed a jarvis-owned file under a `.Private` path, so **the run neither exploited nor excluded the ix route**. Practical reachability is low (jarvis home is `/nonexistent`; DAC normally stops jarvis creating files under `/home/*` or `/root`), but that rests on DAC, not on the profile.

### X1-a systemd ordering (`rest.console`, `nti-X1-files\x1a-label.json`)
- PROVEN (behavior): main process label `jarvis-nti-x (enforce)` read from outside and inside; NoNewPrivs=1, Seccomp=2, CapBnd=0. This also shows the confined image needed no `x` rule on itself to start (the onexec transition is taken from the unconfined state).
- GAP (decision 11): the source call order in Ubuntu's patched `exec_invoke()`. The label read is strong indirect evidence of ordering, not proof that the image was confined from its first instruction.

### X1-b kernel exec denial (`rest.console:29-102`)
- PROVEN: 12 exec routes (codex, systemctl, sh, python re-exec, /proc/self/fd, fexecve, memfd, memfd via /proc, shebang, ld.so, NoExecPaths copy, /tmp copy) all EACCES under AppArmor-only and under full NTI; controls all executed; 300/300 burst denied. 11 escape probes blocked in both configurations (manager bus, D-Bus, inet/inet6, signal, ptrace-read, PROT_EXEC mmap of codex, writes to state/app/HALT, unlink HALT).
- PROVEN: E3 alone does **not** stop codex, systemctl, sh, python re-exec, /proc/self/fd, fexecve or ld.so. AppArmor is the only exec barrier for those routes; E3 is a second barrier for memfd, shebang-on-noexec and noexec paths only.
- Weakness: "no PTRACE_EVENT_EXEC" is inferred from execve returning an error; no tracer was attached (as planned).
- Weakness: "bound executable still readable (O_RDONLY + fstat)" (rest.console:89,101) opened the full path directly. It did **not** model `exec_verify.py`'s walk from `/`, which is why it passed while Stage 6 failed (see X3-0 and §3).
- GAP (decision 11): the Ubuntu kernel AppArmor delta against v6.8.

### X1-c import closure and census (`rest.console:103-135`)
- PROVEN: no forbidden module or `capabilities.*` in the closure of `core.bootstrap` + `core.reconciliation_sweep`; `subprocess` is present (via `exec_verify`), not forbidden.
- PROVEN, with caveat: zero exec records for noop, both preflights, status and the sweep; the 1-exec control was seen. Given X1-d, a zero count at low volume is credible but is not proof of zero attempts.
- **Key side result:** the complain-mode census of preflight and sweep logged `operation="open"` on `/` (4), `/usr/` (2), `/usr/bin/` (2), `/opt/` (2) (rest.console:119-130). These are exactly the directories `exec_verify.py:57-66` opens with `O_RDONLY|O_DIRECTORY` and that the draft profile does not grant. This explains FD_EXEC_UNAVAILABLE (§3).
- GAP: `core.state_publish`, snapshot, observe mode, publish (do not exist at `aec1c87`).

### X1-d DENIED-record transport (`rest.console:136-151`)
- PROVEN: default transport is `_TRANSPORT=kernel`; auditd not installed; `systemd-journald-audit.socket` disabled; `_TRANSPORT=audit` carried nothing.
- PROVEN: heavy record loss. Burst: 300 denials in one unit produced 10 records, with 1 kernel rate-limit/backlog notice. That is the clean loss measurement.
- Caution on "8 of 24": the comparison window covered the AppArmor-only run (and the record names show memfd and shebang cases absent). Some of the missing records may be naming/attribution effects rather than pure loss; the 8/24 figure should not be quoted as a loss rate. The burst figure (about 3% delivered) is the one to use.
- GAP: delivery rate on the audit transport (never enabled).

### X2 commit cutoff (`out\out\nti-X2.txt`; PROTOTYPE publisher)
- PROVEN for the prototype: control committed and credited; 4 cutoffs (HALT, inhibit, epoch, deadline) at pre/(a)/(b) never commit; after (c) commit lands and is never credited; competing writer gets `database is locked` between (b) and (d).
- PROVEN: under the paper's modes (root 0700 dir, 0600 file; x2-cutoff.sh:186) the publisher returns `refused_a epoch` every time (Q1).
- Caveat: the matrix ran with a world-readable epoch (0755 dir, 0644 file; x2-cutoff.sh:21,100). The mode Council recommends below (0640 `root:jarvis-state`) is untested.
- GAP: real publisher and helper.

### X3 transactions and attribution (`out\out\nti-X3.txt`, `nti-X3-files\`)
- PROVEN: X3-0 reproduces F-093 (`scope_guard_os_enforced = False`, writable protected state under data) and F-094 (Stage 9b-confined sweep exit 2, `workspace not writable`). This is evidence **for the findings**, not for a fix.
- OBSERVED (X3-0): under AppArmor + E3, `executable_identity_bound = False`, blocker `executable configuration: FD_EXEC_UNAVAILABLE` (`x3-stage6-cur.txt`). Without AppArmor (Stage 9b sweep, `x3-sweep-9b.txt`) the same check is `true`, mode `FD_BOUND`. Cause: §3.
- PROVEN: X3-1 ScopeGuard `ENFORCED` for jarvis (uid 999) under the account split with unchanged code; ADVISORY for jarvis-state (the owner), as expected. Caveat: the registry was resolved under state by calling `resolve_runtime_protected_paths(STATE)`; the paper's `state_dir` change is not implemented.
- GAP (expected): X3-2 Stage 6 under the NTI layout fails closed at Runtime construction (`attempt to write a readonly database`); DB stayed DELETE.
- PROVEN except one item: X3-3 InvocationID, ExecMainCode/Status, 16/16 journal entries with trusted `_UID=999` and `_SYSTEMD_UNIT`, forged entry not attached, detached child killed with the unit.
- **INCONCLUSIVE: X3-3 "cgroup empty after the step".** `ControlGroup=` was already empty (the oneshot unit had failed and been cleaned up), so `x3-transaction.sh:137` tested `[ -n "" ]` and passed trivially. Nothing was inspected.
- PROVEN: X3-4 UID inventory catches plain, saved-UID and fsuid processes; X3-5 loaded-policy digest changes with one rule and is reproducible.
- GAP: helper, Stage 6/15 transactions, negative tests, SIGKILL after release, distinct boot.

### X4 maintenance (`out\out\nti-X4.txt`)
- PROVEN: inhibit via `ConditionPathExists=!` blocks and releases; pending job visible and cancellable; stop result verified; a timer under `/usr/local/lib/systemd/system` can be masked and then cannot start; after reboot boot_id changed, the boot guard re-asserted HALT before the NTI-ordered probe, tmpfs epoch gone.
- PROVEN (Q2): `systemctl mask` fails for a unit file in `/etc/systemd/system` (`File ... already exists`).
- GAP: off-guest witness and whole-guest rollback (host step not run); lost ACK, competing writer, drift, reset orders.

### X5 read freshness (`out\out\nti-X5.txt`; reference read rule, not real code)
- PROVEN for the reference rule: 3000 commits vs 2 readers, 482 overlapping reads, 0 stale; hot journal, `-wal`, EXCLUSIVE all fail closed; owner recovery restores the last commit.
- Caveat: 24 of 7103 reads failed closed under contention (SQLITE_BUSY class). In the real code that would show as a spurious `halted` / OBSERVE. Fail-safe, but an availability cost to disclose.
- Caveat: the paper's check (ii) "journal_mode must report delete" was never exercised; mode drift failed earlier with a readonly error.
- PROVEN: real modules as non-owner fail closed (halted / OBSERVE / audit raises), DBs stay DELETE; real `KillSwitch()` as owner switches the DB to WAL (Q3).
- GAP: freshness through the real `status()` / `current()` / `verify_chain()`; clean-state Stage 6 output.

### X5b halt channel (`out\out\nti-X5b.txt`, `nti-X5b-halt.log`; PROTOTYPE sink)
- PROVEN for the prototype: confined client (T1) gets ACK after fsynced HALT, with SO_PEERCRED uid and unit logged; true LOWER lowers via the real AutonomyDial; T3-T13 all become HALT, level never rises; `nobody` and `jarvis-state` get EACCES; killed sink gives no ACK and leaves no durable HALT (paper residual), socket survives; flood of 40 vs MaxConnections=8 gives 8 ACK + 32 refusals, socket survives.
- Note: only T1 ran confined; T2-T14 and the fuzz ran from a login session scope as jarvis (log lines show `session-22.scope`). That is fine for a parser test, but it is not a confined-client test.
- **INCONCLUSIVE: the 305-byte oversize case.** The client crashed in `bytes.fromhex` before sending (`od` collapsed repeated bytes to `*`), the sink logged `reason=empty`, and the kit's PASS came from a HALT file written for an empty connection. T14 "none" ended up as connect-then-close, which is a fair stand-in for "none".
- Partial coverage: the 40-datagram fuzz (0-300 random bytes) produced one sink record with `reason=oversize` (halt log, the fuzz pid 6437), verb HALT, level not raised. So one random oversize datagram was handled correctly. A LOWER-prefixed oversize datagram, the case that matters for truncation, was never sent.
- GAP: halt.log cap/rotation, PID-1-socket-unavailable, integration with real `trip()` / `set_level()`.

### Platform change during the run
- `apparmor` and `libapparmor1` went from `...24.04.7` to `...24.04.9` (`evidence\apt-install.txt:19-21,68-70`); conffiles were refreshed (`apt-install.txt:129`). The kernel was not changed. See §4.3.

---

## 2. Design questions Q1-Q4

### Q1. Epoch readability (who performs cutoff checks (a) and (c))

| Option | What | Evidence | Trade-off |
|---|---|---|---|
| **1A** | Keep `/run/jarvis-nti` root 0700 for interlock, transaction records and halt log. Move the epoch to its own root-owned directory readable by jarvis-state only, e.g. `/run/jarvis-nti-epoch/` `root:jarvis-state 0750`, file `epoch` `root:jarvis-state 0640`. The publisher reopens it by path with `O_NOFOLLOW` at (a) and at (c), checks owner root and mode, and compares the content to the current boot_id and digests. Revocation = unlink (or atomic replace). Any error refuses. | X2 matrix: an epoch the publisher can read gives correct pre/(a)/(b)/(c) behavior, and revocation by `rm` was the tested cutoff (x2-cutoff.sh:108). The 0700 case fails closed every time. | jarvis-state learns the epoch content (boot_id, digests; not secret). jarvis (group jarvis-stateread, not jarvis-state) cannot read it. Adds one INSTALLED_ARTIFACTS path and its parent (E6 analogue). |
| 1B | The root helper performs (a) and (c). The publisher does BEGIN IMMEDIATE, then asks the helper over a private channel, waits for "go", then commits. | None: untested. | Adds an IPC protocol inside the commit window and a new root endpoint. The window between "go" and COMMIT is no shorter than 1A's (c)-to-(d). More moving parts for no gain in the cutoff guarantee. |
| 1C | systemd passes the epoch to the publisher (`LoadCredential=` or `OpenFile=`). | None. | `LoadCredential=` copies at start, so a revocation after start is invisible at (c): **unsafe**. `OpenFile=` keeps an fd, but atomic-replace revocation would leave the publisher reading the old inode. Rejected unless revocation is defined as in-place truncate, which is fragile. |

**Recommendation: 1A.** It keeps every check inside the publisher's own transaction, where the X2 protocol shape was shown to work, and only widens read access to the principal that already owns protected state.
**Unproven:** the 0640 `root:jarvis-state` variant itself; the epoch content beyond a bare boot_id (the kit wrote only boot_id, while the paper binds digests); behavior with the real publisher.

### Q2. Timer masking (unit location)

| Option | What | Evidence | Trade-off |
|---|---|---|---|
| **2A** | Install NTI units, templates and timers under `/usr/local/lib/systemd/system/` (root-owned). Keep the inhibit drop-ins (paper §4.4). `mask` then works as the paper's §4.4 requires. Add the would-be shadow paths `/etc/systemd/system/<unit>` and `/etc/systemd/system/<unit>.d/` to the attestation and to INSTALLED_ARTIFACTS as "must be absent or exactly the reviewed drop-in". | X4: mask of a `/usr/local/lib` timer worked and the masked timer could not start. Mask of an `/etc` unit failed. | `/etc` overrides `/usr/local/lib`, so a root-placed file in `/etc` could shadow a unit. Root is already trusted (paper §5.3), and the attestation catches it. §7.2 paths change. |
| 2B | Keep units in `/etc/systemd/system`; replace "mask" by `systemctl stop` + `disable` of the timer, with the `ConditionPathExists=!` inhibit on the triggered service as the real barrier. | X4: the inhibit blocks the unit (ConditionResult=no). | A stopped timer can be restarted by anything with manager access (root only). Loses the "cannot be started" property that mask gives. Weaker but simple. |
| 2C | Runtime drop-in or `mask --runtime` under `/run/systemd/system`. | Not tested. | `/run` ranks below `/etc` in systemd's unit search order, so a runtime mask is not expected to override a unit file in `/etc`. Council has not verified this on 255.4. Not recommended without a test. |

**Recommendation: 2A**, keeping the `ConditionPathExists=!` inhibit as a second barrier (2B's mechanism) on every NTI service.
**Unproven:** 2A with the real NTI unit set and templates (`@.service` instances); shadow detection by the attestation timer.

### Q3. Writer journal mode

| Option | What | Evidence | Trade-off |
|---|---|---|---|
| **3A** | The paper's §2.5 change: journal mode from `JARVIS_SQLITE_JOURNAL`, exactly `WAL` (default) or `DELETE`; any other value fails closed; set only in root-owned jarvis-state unit files. Bundle it with the §2.4 non-owner read path in one R1 protected-scope package (`safety.py`, `audit_log.py`, and confirm whether `autonomy.py` also sets a mode). | X5-6: `KillSwitch()` as owner forces WAL. X3-2: the non-owner Runtime cannot even be built over DELETE-mode owner-only DBs at the pin. X5-1 to X5-4: the DELETE-mode read rule holds for the reference implementation. | A protected-code change in three gate files. Default behavior is unchanged for non-NTI layouts. Needs ruled protected scope, G1 and owner approval. |
| 3B | Keep WAL and design a WAL-aware non-owner read. | X5-3: a plain `mode=ro` read on a WAL DB failed (`unable to open database file`). Read-only WAL needs a writable or pre-existing `-shm`, and the §2.5 staleness argument does not carry over. | Reopens B1 (the r1 defect). Not recommended. |
| 3C | Force DELETE everywhere (no switch). | None beyond 3A's. | Changes every layout, including Windows and tests, for an NTI-only need. Larger blast radius. |

**Recommendation: 3A**, as a design prerequisite for **any** NTI run with real code, not only for the read path (as the plan's Q3 says). It is not authorized here.
**Unproven:** real-code freshness (X5 only tested a reference rule); check (ii) was never exercised; the contention fail-closed rate (24/7103 in X5-1) in the real Stage 6 path.

### Q4. Kernel pin

| Option | What | Evidence | Trade-off |
|---|---|---|---|
| **4A** | Pin the 24.04 GA kernel line (`linux-image-generic`, 6.8.0-*), never the HWE metapackage. The helper's epoch authorization records `uname -r` and `/proc/version_signature` and refuses an unattested kernel. Any kernel update re-runs the X1-b matrix on a clone before the epoch can be authorized on the new kernel. | X1-b matrix PROVEN on 6.8.0-155.155. The paper's source argument is for v6.8. | Gives up HWE hardware support. The source half (Ubuntu delta) is still GAP. |
| 4B | Allow HWE (6.11+), redo the §1.3(b) source argument and X1-b on it. | None. | Doubles the evidence burden; the AppArmor code moves between 6.8 and 6.11+. |
| 4C | Behavior-only pin: any kernel is acceptable if the X1-b matrix passes on that exact build. | X1-b shows the matrix is a practical attestation tool. | Without a source review, an untested route could exist. Acceptable only as an addition to 4A, not a replacement. |

**Recommendation: 4A, with 4C's matrix re-run on every kernel change.** The production host's actual kernel is not known from this run; Aditya or Javed must record it.
**Unproven:** the Ubuntu-6.8.0-155.155 AppArmor delta against v6.8 (decision 11 GAP); any kernel other than 6.8.0-155.

---

## 3. Required design changes

### 3.1 X0 FAIL: the profile must not carry an allow-`x` rule

| Option | What | Pros | Cons |
|---|---|---|---|
| **P-A (recommended)** | Write `jarvis-nti` **without** `include <abstractions/base>`. Use a hand-written minimal base: `/etc/ld.so.cache r`, `/usr/lib/x86_64-linux-gnu/** mr` (or the exact libs), locale files, `/dev/null rw`, `/dev/urandom r`, the needed `@{PROC}` entries, and nothing else. Add an explicit global `deny /** x,` as a tripwire against any future include. The static check becomes: no allow rule with any x mode in the preprocessed profile, AND the global deny present. | The static property then holds by construction. The policy no longer depends on a distribution-maintained file that changes with package updates (see §4.3). Smallest surface. | Permission discovery is needed (complain census plus enforce-mode functional runs). A missing rule breaks the unit, which fails closed. Needs maintenance when Python or glibc layout changes. |
| P-B | Keep `abstractions/base`, add `deny @{HOME}/.Private/** x,` and `deny @{HOMEDIRS}/.ecryptfs/*/.Private/** x,` (or the global `deny /** x,`). | Little discovery work; deny overrides allow in AppArmor. | The preprocessed profile still contains allow-`ix` lines, so the static checker must reason about deny subtraction, which is easy to get wrong. A future base update can add other exec rules that a narrow deny does not cover (the global deny would). Keeps a dependency on a changing conffile. |
| P-C | Keep base, accept the owner-only `ix` as a residual, rely on DAC and the `/nonexistent` home. | No change. | The paper's E2 claim and the PC4 source-level argument would be false as written. **Not acceptable.** |

Also recommended, whichever of P-A/P-B is chosen:
- Add `ProtectHome=yes` to E3. It makes `/home`, `/root` and `/run/user` inaccessible, giving a second barrier for exactly the paths the `ix` rules name. E3's current `NoExecPaths=` list (`/srv /tmp /var /run /dev/shm`) does not cover `/home` or `/root`.
- Add an X1-b case that targets the hole: root plants a jarvis-owned copy of `true` under `/home/<x>/.Private/` and the confined client tries to exec it. Expected: **executed** under the old profile without ProtectHome (this demonstrates the X0 hole), and **denied** under the fixed profile. Only then is X0 closed by evidence rather than by argument.
- Unverified by Council: whether a global `deny /** x,` interferes with systemd's onexec transition into the profile. X1-a's evidence suggests the target profile's file rules are not consulted for the entry exec, but the fixed profile must be re-checked with the X1-a label test.

### 3.2 FD_EXEC_UNAVAILABLE under confinement: a kit-profile defect, not a design conflict

- **Mechanism (high confidence).** `ExecutableBinding._open()` (`security/exec_verify.py:53-66`) opens `/` and then each ancestor directory with `O_RDONLY|O_CLOEXEC|O_NOFOLLOW|O_DIRECTORY`. Any `OSError` maps to `FD_EXEC_UNAVAILABLE` (`:74-75`). The kit profile grants `r` on `/opt/jarvis/`, `/opt/jarvis/codex/`, `/opt/jarvis/codex/bin/`, the codex file and `/usr/bin/systemctl` (x0-setup.sh:35-39), but **not** on `/`, `/opt/`, `/usr/` or `/usr/bin/`. The complain-mode census recorded exactly those four opens for preflight and sweep (rest.console:119-130). Unconfined (Stage 9b, no AppArmor) the same check returns `FD_BOUND` (`x3-sweep-9b.txt`).
- **Why it is not a design conflict.** Paper r2a §1.2 E2 already says `r` is granted "on the two bound executables and their ancestor directories". The kit implemented only part of the ancestor chain. Granting `r` on a directory allows `open(O_DIRECTORY)` and readdir, not exec or mmap, so `executable_identity_bound` and "no tool image" are compatible.
- **Required changes:**
  1. The paper (r3) lists the ancestor rules explicitly: `/ r, /opt/ r, /opt/jarvis/ r, /opt/jarvis/codex/ r, /opt/jarvis/codex/bin/ r, /usr/ r, /usr/bin/ r`, plus the two files `r`. Disclosed cost: jarvis can list `/`, `/opt`, `/usr` and `/usr/bin` (directory names only).
  2. The X1-b "bound executable readable" probe calls the real `ExecutableBinding(path).verify()` from the repo under the profile, not a direct-path open.
  3. The re-run must show `executable_identity_bound = True` (mode FD_BOUND) under the confined Stage 6 unit, together with an unchanged X1-b exec matrix.
- **Residual tension to state honestly.** `ExecutableBinding.run()` (`exec_verify.py:101-110`) execs `/proc/self/fd/N`. Under NTI that call is unreachable by design and kernel-denied if reached (X1-b `proc_self_fd` case). So NTI keeps the *identity* half of CP-13 and gives up the *exec* half. That is the paper's stated lost capability (§1.5), not a new conflict.
- Council has not verified that `/proc/self/fd` `isdir` (`exec_verify.py:87`) is permitted by the fixed profile. The census showed no denial for it, but complain records are also lossy, so the functional Stage 6 result is the test.

### 3.3 X1-d: what record loss means for detection

- Detection is a **one-way tripwire**. A DENIED record is a true positive (profile violation, so HALT, not credited). Absence proves nothing; about 3% delivery under burst on the default transport. The safety claim must rest only on prevention (X1-b, enforce mode), as the paper already says (§1.3(d), §5.3).
- **Recommended additions:**
  - (a) The helper treats any kernel rate-limit or audit-loss notice in the step's monotonic window (printk "callbacks suppressed", `audit: ... lost`/backlog messages) as a failed transaction (HALT, not credited). X1-d saw 1 such notice during the burst. Whether the notices themselves are reliably delivered is **unproven**.
  - (b) Evaluate enabling `systemd-journald-audit.socket` (ships with systemd, no new package) or auditd with a sized backlog. Measure the burst delivery rate on `_TRANSPORT=audit` in the re-run. This is not a precondition; it only improves the tripwire.
  - (c) Never use DENIED-record counts as evidence of "no attempt" in any register note, G1 or certification text.

### 3.4 Smaller corrections for paper r3
- §1.2 E3: add `ProtectHome=yes` (3.1).
- §2.2 / §7.2: the epoch directory and file per 1A; unit paths per 2A, plus the `/etc` shadow paths.
- §1.3(c): record `subprocess` in the closure (via `exec_verify`) as a fact.
- §5.3: add "fail-closed read errors under write contention cause spurious HALT/OBSERVE readings (X5-1: 24/7103)".
- §4.2 Binding: the helper must capture the unit's cgroup path while the unit is active (or derive it from the unit name) and check `cgroup.events populated 0` or the directory's absence after stop. `ControlGroup=` is cleared once a failed oneshot is collected (X3-3).

---

## 4. What must be re-run before any implementation

### 4.1 Required re-runs (a single disposable linked clone of jarvis-cleanbase; never jarvis-gateb2 or cleanbase itself)
1. **X0 + X1-b with the fixed profile** (P-A, ancestor rules, `ProtectHome=yes`): static check PASS; the 12-case matrix plus the new `.Private` case denied; controls executed; escape probes unchanged.
2. **Stage 6 executable binding under confinement:** `executable_identity_bound = True` (FD_BOUND), using the real `ExecutableBinding.verify()` probe.
3. **X5b oversize with the harness fixed:** pass payloads as raw bytes generated inside Python (or base64), not via `od` hex. Send datagrams of 256 (boundary, a valid `LOWER PROPOSE` padded), 257, 305, 4096 and about 65000 bytes, each both **LOWER-prefixed** (e.g. `LOWER OBSERVE` + padding) and random. PASS: every >256 case logs `reason=oversize`, verb HALT, level unchanged; the 256 case behaves as the protocol says. Also re-run T14 explicitly as connect-then-close.
4. **Non-trivial X3-3 cgroup check:** a unit that stays active (e.g. `sleep` main process plus a forked child). Record the cgroup path and confirm `cgroup.procs` is non-empty **while active** (positive control), then stop and confirm `populated 0` or directory absence. A test where the cgroup path is empty must report GAP, not PASS.
5. **X2 with the 1A epoch mode** (`root:jarvis-state 0640`, dir 0750): control credited; epoch revocation at pre/(a)/(b) refuses; jarvis (non-state) cannot read the epoch.
6. **X4 masking with units under `/usr/local/lib/systemd/system`**, including a template instance, plus a planted `/etc` shadow detected by the attestation step (prototype).
7. Optional (improves the tripwire): X1-d burst on `_TRANSPORT=audit` with `systemd-journald-audit.socket` enabled.

Downloads: items 1-6 need no source download. If the clone is the same cleanbase, they need only the decision-11 packages. A zero-download run is also possible: `apparmor_parser` is in the `apparmor` package (already installed); `aa-status` can be replaced by `/sys/kernel/security/apparmor/profiles`; the `sqlite3` CLI by Python's `sqlite3` module. That route would also keep AppArmor at .7 (see 4.3).

### 4.2 Required before a G1 or any PC4 claim (not before the re-run)
- **X1 source halves:** `apt-get source systemd` (Ubuntu `exec-invoke.c` order and any patches touching it) and the Ubuntu kernel tag vs v6.8 diff for `fs/exec.c` and `security/apparmor/`. These are what the paper's PC4 argument rests on; without them §1.3(a)/(b) stay SUSPECTED. They need an owner decision to allow those downloads (decision 11 refused them for this run).
- X4 host-side whole-guest rollback with an off-guest witness (paper §4.4 evidence; still an owner decision).
- Every GAP that needs the real helper, publisher, observe mode, sink, §2.4/§2.5 code and P1. Those can only be tested after an authorized implementation, so they are G1/installed-evidence items, not pre-implementation items.

### 4.3 Does the AppArmor .7 -> .9 upgrade require a re-run on .7?
- **What changed:** userspace only (`apparmor`, `libapparmor1`; parser 4.0.1 either way). The kernel, which does the enforcement X1-b measured, did not change. The policy compiler and the shipped `/etc/apparmor.d/abstractions/*` conffiles may differ between .7 and .9 (apt refreshed at least one conffile, `apt-install.txt:129`). Council did not diff the two package versions.
- **Effect on validity:** the results are valid for kernel 6.8.0-155 + AppArmor userspace .9. They are not automatically valid for .7, mainly because the X0 result came from `abstractions/base`, which ships in the `apparmor` package. Council believes (from general knowledge, unverified) that the eCryptfs `ix` lines have been in `abstractions/base` for many releases and are in .7 too.
- **Recommendation:** no separate re-run on .7 just for this. Instead:
  - (a) adopt P-A (no abstractions include), which removes most of the version sensitivity;
  - (b) decide the production pin (Council suggests: the fully updated noble at deployment time, which already means .9 or later);
  - (c) require the final pre-G1 evidence run on that exact pin, with package versions recorded.
  - Only if Aditya wants the production host held at .7 should the re-run use the zero-download route in 4.1, which stays on .7.

---

## 5. Decisions for Aditya (each APPROVE / REJECT / DEFER)

1. **Accept the 2026-12-10 NTI run as evidence**, with Council's downgrades: X0 FAILED; X5b oversize and X3-3 cgroup INCONCLUSIVE; X1 source halves GAP; valid only for kernel 6.8.0-155 / AppArmor .9 / systemd 255.4-1ubuntu8.18; prototypes and a reference read rule, not real components. *Council recommends: APPROVE.*
2. **X0 remedy:** the `jarvis-nti` profile is written without `abstractions/base` (minimal hand-written base plus global `deny /** x,`), and `ProtectHome=yes` is added to E3 (§3.1, P-A). *Recommend: APPROVE (as a paper r3 design change only).*
3. **FD_EXEC_UNAVAILABLE classified as a kit-profile defect** (missing `/`, `/opt/`, `/usr/`, `/usr/bin/` read rules), not an NTI vs executable-binding design conflict. Paper r3 lists the ancestor rules explicitly, and the probe uses the real `ExecutableBinding.verify()` (§3.2). *Recommend: APPROVE.*
4. **Q1:** a root-owned epoch file readable by group jarvis-state (0640 in a 0750 dir); the publisher performs (a) and (c) itself (option 1A). *Recommend: APPROVE.*
5. **Q2:** NTI units installed under `/usr/local/lib/systemd/system`, `/etc` shadow paths attested, inhibit drop-ins kept (option 2A). *Recommend: APPROVE.*
6. **Q3:** the §2.5 `JARVIS_SQLITE_JOURNAL` switch (WAL|DELETE, else fail closed) is a prerequisite bundled with the §2.4 read path in any future R1 protected-scope proposal (option 3A). Design direction only; no implementation. *Recommend: APPROVE.*
7. **Q4:** production pins the 24.04 GA 6.8 kernel line (no HWE). Epoch authorization refuses an unattested kernel, and every kernel update re-runs the X1-b matrix first (4A + 4C). Aditya/Javed record the production host's actual kernel. *Recommend: APPROVE.*
8. **Detection policy:** DENIED records are a one-way tripwire only. Rate-limit or loss notices in a step window fail the transaction. Record counts are never cited as evidence of no attempt (§3.3). *Recommend: APPROVE.*
9. **Authorize the re-run package in §4.1, items 1-6** (optional 7) on one disposable linked clone, with downloads limited as in decision 11, or zero downloads. Evidence only. *Recommend: APPROVE (schedule at your choice; it is not urgent and needs no Javed action).*
10. **Allow the X1 source downloads** (`apt-get source systemd`; Ubuntu kernel tag diff) on a disposable clone. *Recommend: DEFER. Needed before any G1/PC4 claim, not before the §4.1 re-run.*
11. **Require a separate re-run on AppArmor .7** because of the .7 -> .9 upgrade. *Recommend: REJECT, unless you want production held at .7. Instead fix the production pin and run the final evidence on that exact pin (§4.3).*
12. **Start an R1-only protected-code proposal** (§2.4 read path + §2.5 journal switch + registry `state_dir`, serialized with P1) now. *Recommend: DEFER until the §4.1 re-run passes and Javed is back (after 2026-12-21).*
13. **Register note:** F-093 and F-094 stay OPEN. A candidate note, "NTI mechanisms measured on a VM clone 2026-12-10; X0 profile FAIL; not closed, not resolved for any profile", goes through the decision-7 candidates process. *Recommend: APPROVE.*

---

## 6. Not authorized by this document

This recommendation authorizes **no implementation**, no code, test, unit, profile or runbook edit, no protected-file scope, no privileged installation or policy loading on any host, no experiment or re-run, no download, no VM action, no register change, no hold lifted, and no closure or "resolved" status for F-093 or F-094. Every item above needs Aditya's explicit decision; the second-person check is pending (Javed).
