# W-b6-sandbox-diagnosis-1208-r1 - RESULT

Investigator: Claude (read-only). Date: 2026-12-08. No VM was started and no Codex was used.
Inputs: PR #49 at 9a6503544fdc80ebad997e6019c3ea1da48e8fc8. Evidence archive b6m-evidence.tar.gz, sha256
177FFD5C1088F99B0F5FE57B7B0064258B98ACBD2B1FDC0B7FCC883D5F8CEECE (re-verified), extracted to
D:\jarvis-scratch\wave5\b6diag\x\b6m\. Checklist W-b6-manual-checklist-1206-r1 Appendix A.

## 1. P3-SD-EXIT78 / P3-MARKER-RECORD / P3-SD-EXIT1 / P3-SD-CLEAN-1/2

### What the evidence shows (PROVEN)
- rows/P3-SD-EXIT78.journal and rows/P3-SD-CLEAN.journal: the first start fails in
  `ExecStartPre=+/usr/local/libexec/jarvis-death-check` with
  `"reason":"unknown trip state (BindingError)"`, then `HALT_CONFIRMED` and `restart_block CONFIRMED`.
  Later restarts are refused by the `/etc/jarvis/HALT` ExecStartPre (status 3).
- The helper logs only the exception TYPE (`main()`: `block_and_alert(f"unknown trip state ({type(exc).__name__})")`).
  The exception message was never recorded. The raising line is therefore INFERRED (see below), not read from a log.
- `jarvis-restart-block-check` ran first in the same unit and returned 0. It pins only `/etc/jarvis`.
  So `pin_directory(/etc/jarvis)` passes inside the unit's namespace.
- The A/B: rows/P3-SD-CLEAN-NS.journal shows two clean starts (`B6PROOF-FIXTURE-RUN mode=clean`). The only
  difference is drop-in 30-b6proof-nosandbox.conf, which sets `ProtectSystem=no` and `ReadWritePaths=`.
  PrivateTmp and ProtectHome stay on, so the helper still runs in a mount namespace in the passing case.
  This proves that systemd 255 applied the effects of ProtectSystem/ReadWritePaths to the `+` ExecStartPre
  helper (at least in its mount view), despite the `+` prefix.
- rows/P1-R-DIR-MOUNT.txt: a bind-mounted directory makes `pin_directory` raise
  `BindingError: unexpected directory owner or mount: /srv/b6p1/d-bind`. This proves the binding
  rejects a bind-mounted path component.
- P3-DC-RELEASED PASS: the same helper and state return 0 as root on the host mount table.

### Code path (from `git show 9a65035:...`)
`jarvis-death-check main()` calls `consume_marker(binding.load_binding(), *invocation())`:
1. `load_binding()` calls `pin_directory(/etc/jarvis)`. This passes (same check as restart-block-check).
2. `consume_marker` calls `pin_directory(RECORD_DIR=/var/lib/jarvis-interlock, private=True)`. Reading this
   directory passes, because it is not a separate mount under ProtectSystem=strict.
3. `pin_directory(MARKER_DIR=/srv/jarvis/data, writable_group=gid)`, in core/safety_binding.py:
   `if info.st_uid != 0 or mount_id(fd) != mount: raise BindingError(f"unexpected directory owner or mount: {current}")`.
   Here `mount` is the mnt_id of `/` and the policy is `mount_policy: same-as-root`.

### Root cause
INFERRED, with high confidence: systemd sets up `ReadWritePaths=` by bind-mounting each listed path onto
itself, so it can be remounted read-write under ProtectSystem=strict. Inside the unit's namespace,
`/srv/jarvis/data` therefore has its own mnt_id, different from `/`. The `same-as-root` walk in
`pin_directory` rejects it at step 3. Outside the unit (no bind mount) and under the NS drop-in
(`ReadWritePaths=` empty), the path is on the root mount and the walk passes.
This is consistent with every row above. Only the exact raising line is not logged.

### Second blocker behind the first (INFERRED, not yet observed)
If step 3 passed, `records.publish()` would write into `/var/lib/jarvis-interlock`. That path is read-only
under ProtectSystem=strict (it is not in ReadWritePaths), so the write would fail with EROFS (an OSError,
not a BindingError).

### Latent daemon-side issue (INFERRED, not yet observed)
The fixture replaces the daemon, so this was not exercised. The real daemon runs sandboxed and the
safety store `/srv/jarvis/safety` is not in ReadWritePaths, so the store is read-only for the daemon and
the witness and DB trip writes would fail. If the store is added to ReadWritePaths, it becomes a self-bind
mount and `SafetyBinding.store()` fails the same `same-as-root` check. The same applies to the daemon's
`write_clean_marker` (it pins /srv/jarvis/data).
Conclusion: `mount_policy=same-as-root` cannot coexist with ProtectSystem=strict for any path the daemon
must write.

## 2. Fix options

**A. Unit-only change** (files: runbook Stage 9 [governed, not protected]; deploy/cp0708/10-cp0708-interlock.conf [#49]).
- A1: drop ProtectSystem/ReadWritePaths (as in the NS drop-in), or use `ProtectSystem=yes` with no ReadWritePaths.
- `ProtectSystem=full` does not work: it bind-mounts `/etc`, which breaks the `/etc/jarvis` pin.
- Safety impact: removes the read-only OS view of /etc, /var and /srv for the daemon. Only DAC remains.
  This weakens the "OS-enforced" layer.
- Adding paths to ReadWritePaths makes the failure worse, not better.
- Not recommended.

**B. Namespace-aware mount policy** (files: core/safety_binding.py [PROTECTED]; deploy/cp0708/jarvis-death-check
and jarvis-safety-maintenance [#49]; deploy/cp0708/README.md; manifest `mount_policy` value; tests
test_cp0708_* plus a new P1 row; runbook Stage 9 ReadWritePaths gains `/srv/jarvis/safety` and
`/var/lib/jarvis-interlock`).
- Add a policy such as `same-device-or-self-bind`: a component on a different mount is accepted only if
  /proc/self/mountinfo shows that mount's device (major:minor) equals that of `/`, and its root-in-filesystem
  field equals its own mountpoint path. That is an identity self-bind, which is exactly what systemd creates.
- Keep the mnt_id pin from the first walk for `verify()`/`open()`.
- Safety impact: still rejects a bind of a different directory or filesystem over the store (P1-R-DIR-MOUNT
  must still FAIL closed). Mounting inside a namespace already needs CAP_SYS_ADMIN, which the daemon does not have.
- `/var/lib/jarvis-interlock` stays root-only 0700 by DAC, so making it rw in the namespace does not give
  the daemon write access.

**C. Run the start gate in a separate unsandboxed oneshot** (jarvis-start-gate.service, Requires/Before
jarvis.service). This fixes only the helper. The daemon-side issue in section 1 remains, so C alone is
insufficient.

**Recommendation: B.** It is the only option that keeps ProtectSystem=strict and also makes the real daemon's
trip path workable.

**Proof on re-run:**
- With the unchanged runbook sandbox plus the new ReadWritePaths, P3-SD-CLEAN-1/2, P3-SD-EXIT78,
  P3-MARKER-RECORD and P3-SD-EXIT1 PASS.
- P1-R-DIR-MOUNT (foreign bind) still raises.
- A new row (a different-directory bind over /srv/jarvis/data inside a ReadWritePaths unit) is refused.
- Add a sandboxed daemon-identity trip row (witness and DB writes under the unit).
- Also make the helper log `str(exc)` so the raising site is recorded.

## 3. P4-F3 checker defect

- PROVEN: strace/P4-F3.strace line 592 is `8982  20:53:10.522557 setuid(999)       = 0` (padded).
  Line 591 is `setgroups(1, [988]) = 0`.
- The driver (drv.py line 696, CHECKLIST.md line 2053) uses `rf"\bsetuid\({juid}\) = 0"`.
- Fix: `rf"\bsetuid\({juid}\)\s+= 0\b"`.
- The P4-F3 product verdict should be re-scored from the existing trace. That trace already shows the
  setuid call succeeding.

Other strace regexes with the same single-space assumption (they work today only because those lines are
long enough that strace adds no padding):
- drv.py line 623 / CHECKLIST.md line 1980, `\) = (\d+)`. Change to `\)\s+= (\d+)`.
- drv.py line 689 / CHECKLIST.md line 2046, execve `\) = 0`. Change to `\)\s+= 0`.
- Already correct: line 701 (`\)\s+= -1 EIO`).
- Not strace output: line 425 (systemctl show parsing).
