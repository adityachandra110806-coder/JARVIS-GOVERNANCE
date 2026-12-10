STATUS: FINAL (recommendation, addendum to r1)
Ruled by: Council (delegated by Aditya) — RECOMMENDATION ONLY; owner decides. Second-person check: pending (Javed)
Date: 2026-12-10

# COUNCIL-f093-nti-design-1210-r2-addendum: recommendation after NTI run 2 (F-093 / F-094)

The Council here is a fresh, read-only Claude agent (G-3 EDIT 12-04). No Codex was used. Nothing was run on any VM. No repo file, kit file, register row or hold was changed. This file is the only output. Aditya may overrule any part of it.

This addendum amends `COUNCIL-f093-nti-design-1210-r1.md` (accepted in full as Decision 19, `audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md`). Where it says nothing, r1 stands.

**This document authorizes no implementation, no protected-file edit, no installation, no experiment and no register change. F-093 and F-094 stay OPEN.**

Inputs read:
- Run 2 record: `followups\proto-2026-12-09\NTI-RUN2-1210.md`
- Run 2 evidence under `D:\jarvis-work\linux-runs\nti-1210-r2\`: `evidence\x3cg-signal-evidence.txt` (quoted in run record §2.4), `evidence\supp-stop.txt`, `evidence\root-sigkill.txt` (both read directly), and `kit-run.diff` (summarized in run record §1.2)
- Run 1 record: `NTI-RUN-1210.md` (via r1 §1)
- Owner decisions 11 and 19

Platform (run 2 evidence holds for this and only this): Ubuntu 24.04.5, kernel `6.8.0-155-generic`, systemd `255.4-1ubuntu8.18`, AppArmor userspace `4.0.1really4.0.1-0ubuntu0.24.04.9`, Python 3.12.3, repo `aec1c87`. Single VM, single run, prototypes only.

---

## 1. What run 2 proves, fails and leaves open

Legend as in r1: PROVEN / FAILED / INCONCLUSIVE / GAP.

### PROVEN (prototype level, this platform, one run)
- **Item 1, X0 + X1-b with the fixed profile.** The preprocessed profile has no allow `x` rule, includes no abstraction, and has the global deny and the 4 ancestor rules. The static-check control still flags the old profile (`out\nti-X0.txt`, PASS=21). The X1-b exec and escape matrices are byte-identical to run 1 (`out\nti-X1.txt`, same sha256 values). The `.Private` hole is **demonstrated** under the old profile without ProtectHome. It is **closed** by the fixed profile alone, and closed by `ProtectHome=yes` alone (`private_ix` rows). This closes r1 §3.1's X0 FAIL by evidence. One caveat stays open: root planted the file, and whether jarvis could create one itself is a DAC question that was not tested.
- **Item 2, executable binding under confinement.** Stage 6 confined shows `executable_identity_bound = True` (FD_BOUND) with no FD_EXEC_UNAVAILABLE (`out\nti-X3-files\x3-stage6-cur.txt`). The real `ExecutableBinding.verify()` returns `ok` for both binaries under aa and nti (`x1b-bind-{aa,nti}.json`, identical). This confirms r1 §3.2's diagnosis: FD_EXEC_UNAVAILABLE was a kit-profile defect.
- **Open question Q-a.** `deny /** x,` does not block systemd's entry exec into the profile (X1-a label test).
- **Open question Q-b.** `/proc/self/fd` isdir/stat is allowed by the existing `owner @{PROC}/@{pid}/** r` rule.
- **Item 3, X5b oversize.** All 10 payloads were sent from a confined client. Every case over 256 bytes, LOWER-prefixed or random, gives `reason=oversize`, HALT, and no level change. The 256-byte `LOWER PROPOSE` is accepted as a true LOWER (`out\nti-X5b-*.json`, `out\nti-X5b-halt.log`). Run 1's INCONCLUSIVE is cleared.
- **Item 5, X2 with the 1A epoch modes** (0750 dir / 0640 file, `root:jarvis-state`). jarvis cannot read the epoch. jarvis-state can. Wrong mode, wrong owner, stale boot_id and a symlink are all refused. The cutoff matrix is unchanged (`out\nti-X2.txt`).
- **Item 6, X4 under `/usr/local/lib/systemd/system`.** Masking works for the timer, for a template instance and for the template itself. The prototype attestation detects a planted `/etc` shadow unit and a drop-in directory, with no false positive before or after (`out\nti-X4.txt`).

### FAILED
- **Item 4, X3-3 cgroup emptiness after stop: a real effect, not a harness defect.** The positive control passed: 2 processes were in the cgroup while it was active. After `systemctl stop`, both processes survived. systemd logged `Failed to kill main process ... Permission denied` and `Failed to kill control group ... Permission denied`, then **`Deactivated successfully`, `Result=success`**, and cleared `ControlGroup=`. The kernel logged `apparmor="DENIED" operation="signal" ... requested_mask="receive" signal=term|kill peer="unconfined"` (`evidence\x3cg-signal-evidence.txt`). Root `kill -9` returned EPERM, and the processes were still running 1 s later (`evidence\root-sigkill.txt`). A controlled one-line comparison (`evidence\supp-stop.txt`) is decisive: the profile plus `signal (receive) peer=unconfined,` gives cgroup gone and no survivors. Cause: the hand-written base that replaced `abstractions/base` (r1 rec 2) left out base line 143.

### New side results
- **X1-d.** Under plain `deny /** x,`, a 300-exec burst produced **0** DENIED records and no rate-limit notice. Under `audit deny /** x,`, the same burst produced 10, as in run 1. Only the two fd-path execs, which fall to the implicit "no allow" deny, were logged under the plain deny.
- **X4.** `systemctl mask` itself writes `/etc/systemd/system/<unit> -> /dev/null`, which the "must be absent" attestation flags during maintenance.
- **X5b T14.** On connect-then-close the sink logged `unit=unknown`, with SO_PEERCRED uid=999 still recorded. HALT was still applied.
- **Discovery.** The profile needed `/etc/ssl/openssl.cnf r`. A residual of 18 DENIED records remained: getattr on disconnected `dev/null` and the StandardOutput files. They were not granted, and no functional failure was seen (`evidence\denied-summary.txt`). The census covers file access only. It could not and did not reveal the signal gap.

### Still open (GAP)
- The X1 source halves (decision 11).
- The real helper, publisher, sink, observe mode, §2.4/§2.5 code and P1.
- X4 phase 2 (reboot) was not re-run, and host-side rollback with an off-guest witness is still not done.
- X5 real-code freshness.
- Whether the kernel `cgroup.kill` interface (as opposed to systemd's per-PID kill) is subject to AppArmor signal mediation. systemd's message says its cgroup kill attempt was refused, but the run does not show which kernel interface it used. **Council has not verified this.**

---

## 2. The signal issue

### 2.1 Why it is safety-critical
- **HALT and stop must be able to end the confined process.** The NTI design relies on two things. One is the kill switch's ability to stop the confined unit, through HALT, an inhibit, deadline expiry or maintenance stop. The other is the r1 §3.4 binding, "cgroup empty after stop", which is what lets the helper decide a step is over and uncredited. An unkillable confined process defeats both. It can keep running after HALT, and it holds DB handles and its place in the commit window.
- **The failure is silent.** systemd reports `Result=success`, `ActiveState=inactive` and an empty `ControlGroup=` while the processes live on. Any check that trusts systemd's unit state would credit a "stopped" unit that is still running. This is worse than a loud failure.
- **Root cannot fix it by hand.** `kill -9` as root is refused, because CAP_KILL does not override AppArmor signal mediation. The only exits observed were the process ending by itself, or removing or replacing the profile (Council inference, not tested in the run).
- **It inverts the asymmetry principle.** The confined component must be the most stoppable part of the system, not the least.

### 2.2 Options

| Option | Rule | Pros | Cons |
|---|---|---|---|
| **S-A (recommended)** | `signal (receive) peer=unconfined,` exactly as in abstractions/base | Proven in run 2 (`supp-stop.txt`). It is the long-standing status quo of every base-including profile, and it covers any signal systemd may use: KillSignal, FinalKillSignal, the SIGCONT after TERM, SendSIGHUP, watchdog SIGABRT, RestartKillSignal. It does not widen what the confined process can **send**: send stays `peer=jarvis-nti-x`, and the X1-b signal escape probe is unaffected. | Any unconfined process that also passes DAC can send any signal. That means root, and unconfined uid-999 processes such as the main daemon. Those senders could already kill it. The extra power is SIGSTOP/SIGUSR*. Freezing is covered by the deadline cutoff. Killing is fail-safe: the step is not credited. |
| S-B | `signal (receive) set=(term, kill, cont) peer=unconfined,` (add `hup` / `abrt` only if the unit uses SendSIGHUP or a watchdog) | Removes stop/usr1/usr2 from unconfined senders. | Fragile, and it fails the same silent way. Any signal systemd sends that is not in the set (a future systemd version, a unit-file change, RestartKillSignal, a watchdog) is denied and reported as success. It needs pinned `KillSignal=SIGTERM`, `FinalKillSignal=SIGKILL`, `SendSIGHUP=no`, no `WatchdogSec=`, and a matching inventory test on every systemd update. Untested. |
| S-C | `peer=` a systemd-specific label | — | On Ubuntu 24.04, PID 1 and root admin shells run **unconfined**. There is no narrower label to name, so `peer=unconfined` already is the label-based minimum. Confining systemd is out of scope. **Not viable.** |
| S-D | No signal rule; rely on the kernel `cgroup.kill` or freezer | — | Not shown to work. systemd's cgroup kill path was refused in run 2. It also leaves root `kill -9` broken. **Not acceptable as the primary path.** |

### 2.3 Recommendation
1. **Adopt S-A** in the `jarvis-nti` profile design (paper r3), with the line taken verbatim from abstractions/base.
2. **Extend the static check:** the preprocessed profile must contain `signal (receive) peer=unconfined,` (or a strict superset). A profile without it fails X0, in the same way a missing global deny does.
3. **Never treat systemd's `Result=` as proof of death.** The helper's stop/HALT verification must use the cgroup path captured while the unit was active (r1 §3.4) and require `cgroup.events populated 0` or the directory's absence. It must also check that no process anywhere carries a `jarvis-nti*` label (scan `/proc/*/attr/current`). Any survivor means HALT stays asserted, the step is not credited, and the operator is alerted. This is required even with S-A, because run 2 shows systemd will report success over survivors whatever the cause.
4. **Inventory every non-file rule in abstractions/base.** Paper r3 lists each rule class in the installed abstractions/base (signal, ptrace, unix, network, dbus, capability, change_profile, and any others) and states, for each one, keep, drop or narrow, and why. Census discovery covers file access only (run record §4), so a hand-written base must be checked class by class. This class of omission is how item 4 failed.
5. S-B is not recommended now. It can be revisited only together with a pinned unit signal configuration and an inventory test on each systemd update.

### 2.4 Re-test required (run 3)
- (a) **Item 4 again** under the S-A profile: an active forkhold unit, positive control populated, `systemctl stop`, then cgroup gone, no survivors, and no `operation="signal"` DENIED records.
- (b) **HALT-path kill test.**
  - Set-up: a confined unit holds a write transaction between (b) and (c), using the X2 prototype publisher or a forkhold that holds `BEGIN IMMEDIATE`.
  - The HALT path stops it: the prototype helper does HALT, epoch revoke, then `systemctl stop`.
  - PASS when all four hold:
    - the captured cgroup is empty;
    - no labelled survivor exists;
    - no commit landed, or a post-(c) commit is not credited;
    - the DB is not left locked.
  - Variants:
    - a child that traps and ignores SIGTERM, which forces the FinalKillSignal SIGKILL path after a short `TimeoutStopSec=`;
    - a SIGSTOP'd child, which SIGKILL must still end;
    - a step whose systemd stop is made to fail, to show that the label scan catches survivors even when systemd reports success. Use the old profile as a negative control.
- (c) **Root kill:** root `kill -9` on a confined PID succeeds, and the PID is gone within 1 s.
- (d) **Regression**, because the profile text changes: X0 static check (including the new signal and `audit` requirements), the X1-a label test, and the full X1-b exec and escape matrices, which should be byte-identical to runs 1 and 2. The escape probe "confined process signals outside its label" must still be blocked.

---

## 3. Audit keyword: amend r1 rec 8 (and rec 2)
- **Amendment.** The global tripwire rule is `audit deny /** x,`, not plain `deny /** x,`. In AppArmor, explicit deny rules are not logged by default. Run 2 shows exactly that: 0 records for 300 denials under the plain deny, and 10 under `audit deny`. Without the keyword, r1 rec 8's tripwire never fires for any exec the global deny catches. The static check must require the `audit` qualifier on the global deny. The kit already excludes `audit deny` from the allow-x scan.
- **Record loss still applies.** With `audit deny`, delivery was 10 of 300 (about 3%), the same as run 1's no-deny burst. Everything in r1 §3.3 is unchanged:
  - detection is a one-way tripwire;
  - absence proves nothing;
  - rate-limit or loss notices in a step window fail the transaction;
  - counts are never cited as evidence of no attempt.
  The safety claim rests only on prevention (the X1-b matrix).
- **Tripwire scope (new).** Run 2 saw 18 benign DENIED records: getattr on disconnected `dev/null` and on the StandardOutput files. If rec 8 is read as "any DENIED record for the profile = HALT", these would cause a spurious HALT on every step. Council recommends that paper r3 choose one of two approaches:
  - (i) The tripwire keys on security-relevant classes only: exec / mmap-exec (the `audit deny` records and implicit exec denials), signal send, ptrace, unix/dbus connect, network, and writes to protected paths. Disconnected-path getattr on inherited fds is listed as known noise.
  - (ii) The noise is removed at the source.
  Council recommends (i), plus a small explicit allowlist of the known-noise records. Council does **not** recommend `flags=(attach_disconnected)` to silence the noise without a separate analysis, because it changes how disconnected paths are mediated. Either choice is a design text change, not authorized here.
- Optional, as r1 §3.3(b): measure the burst on `_TRANSPORT=audit` with `systemd-journald-audit.socket` enabled. It improves the tripwire. It is not a precondition.

---

## 4. X4: how the attestation treats the mask symlink
The attestation is defined in two states. The helper records which state applies, in its root-only transaction record.

- **Normal state.** For every NTI unit and template: `/etc/systemd/system/<unit>`, `/etc/systemd/system/<unit>.d/`, `/run/systemd/system/<unit>` and `/run/systemd/system/<unit>.d/` are all absent. FragmentPath is under `/usr/local/lib/systemd/system/`, DropInPaths contains only reviewed drop-ins (the inhibit drop-ins, r1 Q2), and LoadState is `loaded`.
- **Maintenance state.** Only for the units named in the current maintenance record, `/etc/systemd/system/<unit>` may exist if and only if all of the following hold:
  - `lstat` shows a symlink;
  - it is owned by root;
  - `readlink` is exactly `/dev/null` (literal string, no relative or other target);
  - systemd reports `LoadState=masked` / `UnitFileState=masked`.
  Nothing else is allowed: no regular file, no other target, no `.d/` directory, no `/run` mask, and no mask on any unit not named in the record.
- **A mask outside maintenance, or on a safety unit, is a failure.** A `/dev/null` symlink on a unit not under declared maintenance is a shadow and fails attestation. This covers the boot guard, the attestation timer and the halt sink, where a mask would silently disable a safety function. After unmask, the unit must return to the normal state before the epoch can be re-authorized.
- **One mask form only.** The helper uses persistent `systemctl mask`, which is the tested form. `mask --runtime` is not used, because it is untested (r1 2C). The attestation rejects `/run` masks in both states.
- **Re-test.** This can be folded into run 3 or a later run as a prototype check: a mask of a unit in the record passes during maintenance; a mask of an unlisted unit fails; a symlink to a target other than `/dev/null` fails; and the state is clean after unmask. Council marks this optional for run 3, because it is attestation logic rather than kernel behavior.

---

## 5. Other small amendments for paper r3
- **`/etc/ssl/openssl.cnf r`.** Accept it as a read-only grant. Python's `hashlib`/`ssl` load OpenSSL, which reads this file. Council's reasoning, not verified in the run: `openssl.cnf` can tell OpenSSL to load provider or engine modules, and those can be mmap'd under the existing `/usr/lib/x86_64-linux-gnu/** mr` rule. So the file's sha256 should be part of the attested inputs, bound in the epoch digests alongside the loaded-policy digest. As always, the file must be root-owned and not writable by jarvis or jarvis-state.
- **`unit=unknown` on connect-then-close.** This is a forensic attribution gap, not a safety gap: HALT is unconditional and the uid is recorded.
  - The sink must resolve the peer's unit **at accept, before reading any data**, using SO_PEERCRED's pid.
  - If the peer is gone, the sink logs `unit=unknown` with uid and pid. It must never re-resolve later, because PID reuse could attribute the HALT to an unrelated process, which is worse than `unknown`.
  - Optional hardening: use `SO_PEERPIDFD` (Linux 6.5+; present in 6.8 by Council's understanding, **not verified on this kernel**) to check that the pid has not been recycled before reading `/proc/<pid>/cgroup`.
  - Paper r3 records `unit=unknown` as a disclosed residual.
- **ControlGroup= is cleared even with survivors.** Run 2 adds this to r1 §3.4: an empty `ControlGroup=` means only that systemd forgot the cgroup, not that it is empty. This strengthens §2.3 point 3.
- **The `.Private` caveat** (root-planted file) stays a disclosed DAC assumption. ProtectHome has now been shown to be an independent second barrier for that route.

---

## 6. Decisions for Aditya (each APPROVE / REJECT / DEFER)

1. **Accept NTI run 2 as evidence.** Items 1, 2, 3, 5 and 6 and Q-a/Q-b are PROVEN at prototype level. Item 4 is FAILED (a real AppArmor signal-mediation effect). The plain-deny X1-d result is a design defect in r1 rec 8. The evidence is valid only for kernel 6.8.0-155 / AppArmor .9 / systemd 255.4-1ubuntu8.18, one run. *Council recommends: APPROVE.*
2. **Signal remedy S-A.** The `jarvis-nti` profile design adds `signal (receive) peer=unconfined,` verbatim from abstractions/base, and the X0 static check requires it (§2.3 points 1-2). *Recommend: APPROVE (paper r3 design change only).*
3. **Narrowed signal set S-B** (`set=(term, kill, cont)`). *Recommend: DEFER (revisit only with pinned unit signal settings and a per-systemd-update inventory test; not now).*
4. **Stop/HALT verification does not trust systemd.** The helper requires the captured cgroup to be empty and no `jarvis-nti*`-labelled process anywhere, independent of `Result=`. A survivor means HALT stays, the step is not credited, and the operator is alerted (§2.3 point 3). *Recommend: APPROVE.*
5. **Non-file rule inventory.** Paper r3 lists every non-file rule class of abstractions/base with a keep/drop/narrow reason (§2.3 point 4). *Recommend: APPROVE.*
6. **Amend r1 rec 8 (and rec 2).** The global tripwire is `audit deny /** x,`, and the static check requires the `audit` qualifier. Record loss (about 3% delivery under burst) and the one-way-tripwire rules stay as in r1 §3.3 (§3). *Recommend: APPROVE.*
7. **Tripwire scope.** The tripwire keys on security-relevant denial classes, with a small explicit allowlist for the known disconnected-path getattr noise. No `attach_disconnected` without separate analysis (§3). *Recommend: APPROVE (design direction).*
8. **X4 mask attestation.** A two-state attestation: absent in normal state; in a declared maintenance state, exactly `/etc/systemd/system/<unit> -> /dev/null` (root-owned, literal target) for units named in the maintenance record, and nothing else. A mask on any other unit, or a `/run` mask, fails (§4). *Recommend: APPROVE.*
9. **`/etc/ssl/openssl.cnf r`** accepted, with its sha256 bound into the attested inputs (§5). *Recommend: APPROVE.*
10. **`unit=unknown` on connect-then-close.** Accepted as a disclosed attribution residual. The sink resolves the unit at accept and never re-resolves after exit. SO_PEERPIDFD is optional hardening (§5). *Recommend: APPROVE.*
11. **Authorize run 3** on one disposable linked clone of jarvis-cleanbase (never jarvis-gateb2 or cleanbase itself), evidence only. Downloads are limited exactly as in Decision 11 (sqlite3, apparmor-utils, dpkg-dev), or none. Scope is limited to:
    - (a) item 4 again under S-A;
    - (b) the HALT-path kill test with its variants;
    - (c) the root `kill -9` test;
    - (d) audit-keyword detection: the burst under `audit deny /** x,` in the main profile, with the static check requiring `audit`;
    - (e) the regression needed because the profile text changes: X0, X1-a, and the X1-b exec and escape matrices.
    The X4 two-state attestation prototype is optional. No other experiment, and no source download. *Recommend: APPROVE (not urgent; no Javed action needed).*
12. **X1 source downloads** (r1 decision 10). *Recommend: DEFER (unchanged; needed before any G1/PC4 claim, not before run 3).*
13. **R1-only protected-code proposal** (r1 decision 12). *Recommend: DEFER until run 3 passes and Javed is back (after 2026-12-21).*
14. **Register note.** F-093 and F-094 stay OPEN. Candidate note through the decision-7 candidates process: "NTI run 2 on a VM clone 2026-12-10: X0 fixed by evidence; executable binding holds under confinement; confined processes unkillable without a signal-receive rule (item 4 FAIL); not closed, not resolved for any profile". *Recommend: APPROVE.*

---

## 7. Not authorized by this document

This recommendation authorizes **no implementation**. It authorizes none of the following:
- any code, test, unit, profile, kit or runbook edit;
- any protected-file scope;
- any privileged installation or policy loading on any host;
- any experiment or re-run (run 3 needs Aditya's decision 11 above);
- any download, any VM action or any register change;
- lifting any hold;
- any closure or "resolved" status.

**F-093 and F-094 stay OPEN.** Every item above needs Aditya's explicit decision. Second-person check: pending (Javed).
