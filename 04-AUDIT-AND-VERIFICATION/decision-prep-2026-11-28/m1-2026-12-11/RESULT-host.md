# RESULT-host: ready-to-run Night Shift host scripts (roadmap Phase 5 / WP-01 + WP-11 host side)

Owner Decisions 33/34 (WSL2 kernel, W1-W13), 40 (Docker or Podman in WSL2, rootless default),
44 (unit of record), 45 (ready-to-run host scripts). Second-person check: pending (Javed).

- Worktree: `D:\jarvis-work\m1\host`
- Branch: `m1/host-scripts` (based on `integrate/m1-base-1210`, b74ce9a)
- Commits: `d31a2fc` (scripts, units, checklist, tests), `f6f3abe` (keep the new `.gitattributes` LF)
- Not pushed, not merged. No existing file changed except an 8-line index appended to
  `deploy/wsl/README.md`.

**Nothing was run for real.** The host has no hypervisor, no WSL2 and no Docker. Only dry runs,
refusals, `bash -n` and the read-only `--streak` mode executed. Every script and unit below is
**UNVERIFIED-ON-HOST**.

## Files and what each does

| File | What it does |
|---|---|
| `deploy/wsl/New-JarvisKernelDistro.ps1` | Windows. Checks `wsl.exe` and a running hypervisor first and REFUSES (exit 2) if absent. Imports an Ubuntu 24.04 rootfs (`-RootfsTar`; no download unless `-AllowDownload` with `-RootfsSha256`) as the NEW distro `jarvis-kernel` at `D:\wsl\jarvis-kernel` (W3). Optional `-RepoPath/-Commit`: `git archive` of the reviewed commit, unpacked root-owned to `/root/jarvis-stage/src`. Creates an admin user (no password set). Writes the hardened `wsl.conf` (W4) from the existing template: staged LF/no BOM, copied with `install`, nothing piped into `wsl`. Stops only this distro (`--terminate`). Refuses any other distro name, an already-registered `jarvis-kernel`, a location that overlaps another distro or looks like a VM folder. `-DryRun` prints every step and every reason a real run would refuse. |
| `deploy/wsl/provision-jarvis-kernel.sh` | Root, inside the distro. Idempotent, `set -euo pipefail`, `--dry-run`. Daemon account `jarvis` (checked, never altered); `/etc/jarvis`, `/srv/jarvis`, data/backups, B6 store `root:jarvis 1770`, interlock dir; root-owned HALT `0644` (host always left HALTED); env files from the templates (kept if present); app tree root-owned with `workspace/` and a commit receipt (first install only); venv from exact pins only (refuses any non-`==` line); installs `deploy/systemd/jarvis-platform.service` and refuses it unless it has `RestartPreventExitStatus=2 3 64 78` and the HALT refusal (Decision 44). Does NOT enable or start the unit. Stops before runbook Stage 5b (Decision 20). Ends with the runbook's read-only checks (modes, same mount, no ACL, jarvis cannot remove HALT). |
| `deploy/wsl/requirements-jarvis-kernel.txt` | The pin file. Active pin: `pytest==9.2.0` (the runbook Stage 4 pin). `anthropic` is PIN-PENDING (no network to check a version). |
| `deploy/nightshift/install-docker-in-wsl.sh` | Root. Default: rootless Docker run as `jarvis` by `jarvis-rootless-docker.service` (socket `/run/jarvis-docker/docker.sock`, because the daemon unit's `ProtectHome=true` hides `/run/user`). Disables and masks rootful `docker.service`; stops if the `docker` group has a member; never adds `jarvis` to it. `--engine podman` option. Writes `/etc/jarvis/jarvis-sandbox.env`, installs the drop-in. Prints `ENGINE ENFORCEMENT STATUS: ROOTLESS / ADVISORY / UNVERIFIED` (exit 5 unless ROOTLESS). |
| `deploy/nightshift/jarvis-rootless-docker.service` | The rootless engine unit (User=jarvis). |
| `deploy/nightshift/20-nightshift.conf` | Drop-in for `jarvis-platform.service`: three optional `EnvironmentFile=` lines only (sandbox env, image record, root-only secrets file). Loosens nothing. |
| `deploy/nightshift/build-sandbox-image.sh` | Root. Builds `deploy/sandbox/Dockerfile` as `jarvis` on the rootless engine. REFUSES an unpinned base image (no skip flag). Records tag, image id, base and Dockerfile hash in `/etc/jarvis/jarvis-sandbox-image.env` (`JARVIS_SANDBOX_IMAGE` is what the runner reads). The Dockerfile is not on this branch; the script says so and stops. |
| `deploy/nightshift/run-acceptance.sh` | Root. AC1 start/submit/stop/restart; AC2 `pytest -m requires_docker` (a skip is not a pass); AC3 `original_fingerprint` + git HEAD/status before vs after; AC4 task DONE with sandbox containers seen; AC5 0.02-minute budget -> FAILED + `BUDGET_EXCEEDED` in the report; AC6 only with `--include-halt-test`, last, creates the real HALT and checks containers and child processes are gone within 5 s (host left HALTED); AC7 `report <id> --verify` exit 0, no MISMATCH. Writes `ACCEPTANCE-<time>.md`; exit 0 only if all seven PASS and the engine is ROOTLESS. Halted host: nothing runs, exit 3. |
| `deploy/nightshift/nightshift-nightly.sh` | Root. Reads `/etc/jarvis/nightshift.conf` (values literal, never evaluated), submits, waits with a timeout, renders and verifies the report, appends one row to `/var/lib/jarvis-nightshift/NIGHTS-LOG.md` with "Owner verdict" = PENDING. Never removes HALT, never starts the daemon. `--streak` counts AC8 (USEFUL + Verify OK, consecutive). `--install-timer` copies the script and units into place without enabling. |
| `deploy/nightshift/jarvis-nightshift.service` / `.timer` | Oneshot at 01:30; `ProtectSystem=strict`, `ReadOnlyPaths=/etc/jarvis` (cannot un-halt). Enabled by no script. |
| `deploy/nightshift/nightshift.conf.example` | Approved repo, goal, budgets. |
| `deploy/nightshift/lib-nightshift.sh` | Shared helpers. |
| `deploy/nightshift/OWNER-CHECKLIST.md` | 11 ordered owner steps, each labelled UNVERIFIED-ON-HOST. |
| `deploy/nightshift/README.md`, two `.gitattributes` | Index; LF rules for `.timer`, `.conf`, `.example`, the pin file. |
| `01-CORE-ENGINE/tests/deploy_nightshift/test_nightshift_host_scripts.py` | 53 tests. |

## Tests run

Command (from `D:\jarvis-work\m1\host\01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\host`):

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\host\bt tests/deploy_nightshift/test_nightshift_host_scripts.py
```

Result: **53 passed, 0 failed, 0 skipped** (Windows PowerShell 5.1 and Git Bash 5.2 were both
present). With the two existing deploy test files that scan `deploy/`
(`tests/platform/deploy/test_wsl_deploy_w8_w9.py`, `test_b6_test_binding_scope.py`):
96 passed, 1 skipped (the skip is in an existing file; reason not looked up). The full suite
was not run (brief rule 4).

What the tests cover: PowerShell dry run prints numbered steps and creates nothing; a real run
refuses with exit 2 when no hypervisor (the tests force that refusal through a restrictive-only
environment hook, so they can never import a distro); six input refusals; each shell script's
`--dry-run` exits 0, runs no command, ends "nothing was changed"; unknown arguments refused;
unpinned requirements and unpinned base image refused; config values with `$(...)` stay
literal; CRLF config refused; eight AC8 streak cases; static rules (shebang,
`set -euo pipefail`, LF, no `curl | sh`, no HALT removal, no docker-group grant, daemon unit
never enabled, only run-acceptance starts it, only AC6 creates HALT outside provisioning).
Shell tests skip with a reason when no real bash exists; static tests always run.

## UNVERIFIED-ON-HOST (everything real)

1. The whole PowerShell import path: `wsl --import`, `/mnt/d` staging path, `--terminate`
   applying `wsl.conf`, the default `-DownloadUrl` (not checked against the publisher).
2. Provisioning on real Ubuntu 24.04: apt package names, account checks, `install_app`,
   `systemd-analyze verify`, the ACL check.
3. Rootless Docker under WSL2: whether Ubuntu `docker.io` ships `dockerd-rootless.sh` (the
   script stops with a clear message if not); the engine as a system unit with
   `RuntimeDirectory`; cgroup limits rootless; the container uid writing the task worktree (no
   keep-id in rootless Docker; open in `deploy/sandbox/README.md`); the daemon reaching the
   socket from inside its hardened unit.
4. Podman path: probably blocked by the daemon unit's `NoNewPrivileges` /
   `RestrictNamespaces` / `ProtectHome`. The unit is not loosened.
5. `run-acceptance.sh` and `nightshift-nightly.sh` real paths: written against the M1
   interface contracts (submit prints the id on its last line; `list` is tab-separated;
   `report` exit codes; labels `jarvis.sandbox=1`), read from the WP worktrees, never executed
   against a daemon.
6. The timer under WSL2: the distro must be running at 01:30 (W10 deferred).

## Not done, and why

- **Two blockers no script removes:** B6 enrollment (runbook Stage 5b) is a STOP (Decision 20)
  and F-093/F-094 block deployment. With B6 in the base, the daemon cannot run missions on the
  laptop until those are cleared by their own reviewed changes. The checklist says so at the
  top; steps 1-7 can be done before that, step 8 onward cannot.
- `deploy/sandbox/Dockerfile` is not on this branch (WP-04); its base image is PIN-PENDING, so
  `build-sandbox-image.sh` will refuse until the owner pins it.
- `anthropic` is not pinned (no network): the Claude provider will not load until a pin is added.
- The sandbox runner reads only `JARVIS_SANDBOX_IMAGE` (the tag). The recorded image id is
  checked by these scripts before each run, not by the runner.
- No runbook change (W13 deferred); `deploy/systemd/README.md` still describes the units as
  drafts. Existing `setup-wsl.ps1` / `bootstrap-in-wsl.sh` are untouched and overlap with the
  two new `deploy/wsl` scripts.

## Risks for the reviewer

- `jarvis-nightshift.service` runs as root (so the log is root-owned) and calls `runuser`; its
  hardening under real systemd is untested.
- The rootless engine lets the daemon run containers with everything the `jarvis` account can
  reach, outside the daemon unit's `ProtectSystem` view. Root-owned files stay out of reach.
- `run-acceptance.sh --include-halt-test` creates the real HALT file. That is the point of AC6,
  it is opt-in and last, and the script never removes HALT.
- `provision-jarvis-kernel.sh` re-creates HALT on every run (fail-safe direction).
- The Windows-side `wsl -u root` gap (W4) is unchanged and disclosed in every relevant file.
