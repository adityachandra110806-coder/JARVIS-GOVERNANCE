### S2

**RULING — APPROVE (a).** Require a verified rootless engine for tier-1 `sandbox_test_run`.

**REASONS** — At `ec1c093`, the engine report is advisory only. `run_sandboxed_test` checks for a usable runner but does not require `ROOTLESS`. Decision 40 names Docker Engine or Podman inside WSL2, and the deployment documentation specifies rootless as the default. Decisions 41 and 43 authorize unattended tests only inside the no-network sandbox.

**CONDITIONS** — Before starting a test, require `ROOTLESS` verification for the engine endpoint the selected runner will actually use. Refuse on `ADVISORY`, `UNVERIFIED`, `NO_ENGINE`, or a failed check. Invalidate cached verification when the engine or endpoint changes. Keep the bound-worktree mount, forced no-network setting, and result attestation. Preserve the tier-3 approval requirement for host execution and the existing routing for other sandbox callers. The PR Decision section must record the gate and disclose that the platform advisory does not downgrade the kernel’s `ENFORCED` labels. Test verified execution and refusal without container or host test launch.

### S3

**RULING — AMEND.** Make scope close HALT-aware and retain the worktree for explicit cleanup after HALT clears.

**REASONS** — `task_scope` calls `_close_scope` from `finally`. Diff capture and worktree removal reach direct, untracked host Git subprocesses. The HALT watcher cannot stop them through its process registry. I found no startup path that releases worktrees retained by scope close.

**CONDITIONS** — Pass the mission engine’s fail-closed HALT check into scope close. Check before capture, before release, and at each cleanup Git launch. When HALT prevents capture, record `captured: false`, `reason: "not captured: system halted"`, and `released: false`. When capture completed before HALT, preserve the captured evidence and record that release was skipped or interrupted. Keep the worktree for operator cleanup after a confirmed non-halted check. Track any cleanup subprocess already in flight so the watcher can stop it. Test HALT on entry and HALT between capture and release.

### S4

**RULING — AMEND.** On POSIX, put the optional file at `/etc/jarvis/approved_repos.json` under root control.

**REASONS** — The current registry merges the root-set environment list with JSON under `<JARVIS_DATA>`. The F-093 R1 contract assigns `/srv/jarvis/data` to `jarvis`, `/srv/jarvis/state` to the `jarvis-state` writer, and `/etc/jarvis` to root. Repository approval belongs with operator configuration. A root-owned file can still be replaced through a daemon-writable parent.

**CONDITIONS** — Require a root-owned regular file, `root:root` mode `0644`, reached through root-controlled directories. Reject symlinks and paths with daemon write or replacement access, including through supplementary groups or ACLs. Validate the opened file before reading it. A missing, unsafe, or invalid file contributes zero approvals. Report unsafe or invalid configuration, continue to honor `JARVIS_APPROVED_REPOS` from the root-managed service environment, and refuse every task repo if neither trusted source approves it. Preserve the always-deny list and the pre-worktree recheck. Make POSIX file updates operator-only. Keep the Windows development behavior and label it `ADVISORY`. Test that the daemon cannot add or replace an approval and that valid environment approvals still work.

### S1

**RULING — APPROVE.**

**REASONS** — `build_daemon()` calls `startup_reap()` before standalone API authorization. The reaper force-removes every container with the shared sandbox label. The current `api` command already disables its process ledger at `api/server.py:900`, after construction and authorization.

**CONDITIONS** — Move container reaping and daemon ledger configuration to the queue-owning `JarvisDaemon.start()` path. Keep standalone API construction and authorization free of either reaper and keep its in-memory HALT watcher. Permit the current label-wide reaper only on an engine dedicated to one controller. If the API or another controller can launch containers on the same engine, scope reaping to containers owned by the restarting daemon. Test that starting standalone `api` alongside a daemon leaves the daemon’s live processes and containers alone.

### DISSENT / RISKS

- No dissent. S2 gates unattended tests. Rootful engine access remains a host-level risk for other paths, and rootless containers still share the host kernel.
- S3 may leave worktrees on disk until an operator can review and clean them up. A HALT arriving after a subprocess starts relies on process tracking and termination.
- Verified by read-only inspection of `integrate/m1-night-shift` at `ec1c093`, the named review, the owner decisions, and the F-093 R1 contract. The review records `PASS-WITH-FIXES` with no `BLOCKING` finding. No runtime tests were executed and no files were changed.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).