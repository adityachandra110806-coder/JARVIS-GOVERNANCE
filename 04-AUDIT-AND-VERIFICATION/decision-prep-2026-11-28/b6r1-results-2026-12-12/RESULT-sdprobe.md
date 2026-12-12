# RESULT: systemd-255 probe for restart interlock v2 (sdprobe), 2026-12-12

Status: WRITTEN, NOT RUN. No VM was started by the author. The Director runs
`D:\jarvis-work\scripts\Test-SystemdProbe-1212.ps1`.

## Files

| File | What it is |
|---|---|
| D:\jarvis-work\b6r1\pt\sdprobe\sdprobe.sh | The probe. Bash, LF, no BOM, ASCII. Runs as root on the clone. `bash -n` clean (Git bash on Windows); embedded Python compiles |
| D:\jarvis-work\b6r1\pt\sdprobe\run.sh | Runs as jarvisadmin: `bash -n`, then `sudo -S -k -p '' bash t/sdprobe.sh`, then `EXIT=` and a leftover count |
| D:\jarvis-work\scripts\Test-SystemdProbe-1212.ps1 | Host harness, a copy of Test-WSL2Probe-1212.ps1 with these changes: clone `jarvis-lnx-sdprobe`, the probe's own files, sudo password on stdin, evidence fetch, SUMMARY. PowerShell parse: 0 errors |

How the harness works: it refuses if any VM is running or the clone already exists. It then makes a linked clone of
`jarvis-cleanbase@clean-base` with 1024 MB and NAT 127.0.0.1:2222 -> 22, and waits up to 5 minutes for SSH. It copies
the two files to `~/t/` and runs `bash t/run.sh` over ssh. stdin is the password file
`D:\jarvis-vm\access\vm-password-cleanbase.txt`, the same way `B6R1-Common.ps1 Invoke-Guest -Sudo` passes it (`sudo -S -k -p ''`).
sudo reads the password and never echoes it. sdprobe.sh runs `exec </dev/null` as its first command. stdout and stderr go to
`pt\sdprobe\result.txt`. The harness copies `~/t/sdprobe-evidence.txt` back to `pt\sdprobe\sdprobe-evidence.txt`,
prints the result and a SUMMARY table, then powers off and deletes the clone (`finally`). `clonevm` and `unregistervm` go
through `cmd /c ... > NUL 2>&1`, and `$ErrorActionPreference = 'Continue'`.

## Footprint on the clone (no JARVIS install)

- Units in /etc/systemd/system, all named `sdprobe-*`:
  - c1x3, c1x4, c2, c2ok, c3, c4a, c4b, pl, wr and listener, plus the template `sdprobe-alert@.service`.
  - Drop-in directories `sdprobe-<x>.service.d/10-sdprobe-interlock.conf`.
- Scripts in /opt/sdprobe (cap.sh, xattr.py, drop.py, listener.py).
- State in /var/lib/sdprobe (root) and /var/lib/sdprobe/u (sdprobe-owned). The socket is /run/sdprobe-l/sock.
- System users `sdprobe` (stands in for `jarvis`) and `sdprober` (stands in for the manifest reader).
- An EXIT trap does the following, then prints `SDPROBE|9-cleanup|PASS|FAIL`:
  1. Dumps every state file, the listener log and `journalctl -b -u 'sdprobe-*'` into the evidence file.
  2. Stops and reset-fails `sdprobe-*`.
  3. Removes all of the above and deletes both users.
  4. Runs daemon-reload and counts leftovers.

  The probe refuses to start if any sdprobe artifact already exists.

## How the dummies mirror the reviewed units

- **Base unit** (`plat_unit`), from deploy/systemd/jarvis-platform.service:
  - `Type=simple`, `User=/Group=sdprobe`, `Restart=on-failure`, `RestartSec=5`, `RestartPreventExitStatus=2 3 64 78`.
  - The full confinement set: NoNewPrivileges, PrivateTmp, ProtectSystem=strict, ProtectHome, ProtectKernel*,
    ProtectControlGroups, RestrictSUIDSGID, RestrictNamespaces, LockPersonality, PrivateDevices, empty
    CapabilityBoundingSet, SystemCallArchitectures=native, and RestrictAddressFamilies. ReadWritePaths points to the
    probe state dir.
  - The unit's own first `ExecStartPre` has no `+` and runs as User= in the sandbox. It stands in for the HALT refusal.
- **Drop-in** (`dropin`), from 10-cp0708-interlock.conf:
  - `[Unit] OnFailure=sdprobe-alert@%n.service`. The pl unit instead gets `After=sdprobe-wr.service`.
  - `[Service] Restart=no`, `ExecStartPre=+...` (appended after the unit's own one) and `ExecStopPost=+...`.
- **Alert template**, from jarvis-halt-alert@.service: `Type=oneshot` with the same directives (UMask=0077,
  NoNewPrivileges=yes, RestrictAddressFamilies=AF_UNIX, ProtectSystem=strict, ProtectHome, PrivateTmp,
  PrivateDevices, ProtectKernel*, ProtectControlGroups, LockPersonality, RestrictSUIDSGID). It has no Wants=/Requires=.
  It records `%i`, `%I` and `%n`.
- **Recorder.** Every hook is `cap.sh <tag> <phase> <action>`. It writes its own environment, `id`, `/proc/self/cgroup`,
  both invocation-ID xattrs of its own cgroup, and NoNewPrivs/CapEff/Seccomp to `<tag>.<phase>.env`. It appends
  `<phase> <INVOCATION_ID> <ns>` to `<tag>.log` and logs one `SDPROBE-J ... inv=` line to the journal.
- **No post-exit `systemctl show`.** Invocation IDs come from the env files and the journal (`INVOCATION_ID`,
  `_SYSTEMD_INVOCATION_ID`, and the `SDPROBE-J inv=` lines). `systemctl show` is read only while a unit is running
  (InvocationID in check 3, MainPID in 5c/5d), or for fields that persist (ActiveState, Result, NRestarts, Restart, After).

## Output lines (`SDPROBE|<id>|PASS/FAIL/INFO|<evidence>`)

| id | What it does | PASS means |
|---|---|---|
| 0-version | INFO only. Records systemctl --version (version and feature line), kernel, cgroup fs type, getfattr/socat/python3 presence | - |
| 0-verify | INFO only. Records the first lines of `systemd-analyze verify` on the dummy units | - |
| 1-prefail-exit3 | Unit c1x3: its own (non-`+`, sandboxed, User=) ExecStartPre exits 3, so no main process runs. Records whether ExecStopPost=+ ran and exactly which of `SERVICE_RESULT`, `EXIT_CODE` and `EXIT_STATUS` it saw (`unset` = absent from the environment). Also records whether the `+` pre2 ran, start rc, ActiveState/Result, pre1 run count (detects a restart), and whether OnFailure fired, with the alert's MONITOR_* values | ExecStopPost ran, main never ran, and the post's INVOCATION_ID equals the failing pre's |
| 1-prefail-exit4 | Same, but the drop-in `ExecStartPre=+` exits 4 (restart-block-check refusal) after the unit's own pre passed | Same as above |
| 2-poststop-fail-onfailure | Unit c2: main exits 0 and ExecStopPost=+ exits 1 ("exit 0 without marker"). Records ActiveState/Result. Records the alert instance's `%i`/`%I`/`%n`, `MONITOR_SERVICE_RESULT`, `MONITOR_EXIT_CODE`, `MONITOR_EXIT_STATUS`, `MONITOR_INVOCATION_ID`, `MONITOR_UNIT` and its own INVOCATION_ID. Also records whether the failed unit's cgroup still exists when the alert runs, and its xattrs | Unit `failed`, the alert ran with `%i` == `sdprobe-c2.service`, and MONITOR_INVOCATION_ID == the c2 post's INVOCATION_ID |
| 2b-poststop-ok-control | Same with ExecStopPost exit 0 | Unit `inactive` and no alert within ~7 s |
| 3-cgroup-xattr | Unit c3 runs (main sleeps). While it is active, root reads `trusted.invocation_id` and `user.invocation_id` on `/sys/fs/cgroup<cgroup of main>` (python3 `os.getxattr`, plus `getfattr --only-values` if installed) and compares them with the live `systemctl show -p InvocationID` and main's INVOCATION_ID. The same xattrs are read by the drop-in `ExecStartPre=+` (start) and `ExecStopPost=+` (during `systemctl stop`), each from its own `/proc/self/cgroup`. Unprivileged main's reads are recorded too | Unit active, and manager ID == env ID == the live xattr (trusted or user). Both `+` helpers read a matching value |
| 4a-drop-alert-unit | Root oneshot with the alert-unit confinement (NoNewPrivileges=yes, RestrictAddressFamilies=AF_UNIX, ...) runs drop.py. The parent forks, and the child does `setgroups([])`, `setgid`, `setuid` to sdprober. It records resuid/resgid/groups/CapEff/NoNewPrivs and tries AF_INET (shows the restriction applies). It then connects to the AF_UNIX listener unit (python3, a socat stand-in), which replies with SO_PEERCRED | Child connected; resuid and resgid == the reader uid/gid x3; no groups; CapEff 0; the listener saw the reader uid |
| 4b-drop-plus-poststop | Same drop from `ExecStopPost=+` of a User=sdprobe unit with NoNewPrivileges=true and RestrictAddressFamilies=AF_UNIX (the platform post-stop path). Parent NoNewPrivs/Seccomp/CapEff show what `+` lifts | Same as 4a |
| 5a-stop-order-with-dropin-after | Units wr (writer stand-in) and pl (platform stand-in) run, with the drop-in `After=sdprobe-wr.service` and `Restart=no`. One command, `systemctl stop wr pl` (writer named first), mimics a shutdown transaction. pl's main takes 2 s after SIGTERM (final check) and its ExecStopPost takes 1 s. Records nanosecond timestamps | wr got SIGTERM only after pl's ExecStopPost finished |
| 5b-control-no-dropin | Drop-in removed, then the same stop | wr got SIGTERM before pl's main exited. This shows that 5a's order comes from the After= line |
| 5d-control-restart-on-failure | Drop-in still removed. SIGKILL to pl's main, wait 11 s | Base unit restarts (NRestarts != 0, >= 2 main starts) |
| 5c-restart-no-dropin | Drop-in restored. Merged Restart is checked, then SIGKILL to main and wait 11 s | Merged Restart=no, unit `failed`, NRestarts 0, exactly 1 main start |
| 9-cleanup | Removal check | No sdprobe unit, file, dir or user is left |

Expected order of lines: 0-version, 0-verify, 1-prefail-exit3, 1-prefail-exit4, 2-poststop-fail-onfailure,
2b-poststop-ok-control, 3-cgroup-xattr, 4a, 4b, 5a, 5b, 5d, 5c, 9-cleanup.

## What a FAIL means for the interlock

- **1 FAIL (post did not run).** Every ExecStartPre refusal leaves PENDING/no record. Classifier inputs differ from the
  design assumptions.
- **1 PASS, but EXIT_CODE/EXIT_STATUS are set.** This is not a failure. The classifier already accepts exited/3 and
  exited/4. Record the exact values.
- **2 FAIL.** "Exit 0 without marker" does not reach OnFailure. The incident handler relies on post-stop only.
- **3 FAIL.** Per RESULT-interlock-code.md, every helper run becomes CHECK_ERROR (fail closed, but no incident handling).
  Check whether only `user.` or only `trusted.` is present, and whether the `+` helpers see a different cgroup.
- **4 FAIL.** The TRIP child cannot reach the writer from that unit context. Use the child's `error=` and its NoNewPrivs,
  Seccomp and CapEff values to see why.
- **5a FAIL with 5b PASS.** The drop-in After= does not order the stop as expected. Every orderly shutdown becomes an
  incident (RESULT-interlock-code.md, change 1).
- **5c FAIL.** Restart=no in the drop-in does not override the base unit.

Not covered: the real jarvis units and helpers (no JARVIS install), AppArmor, the actual writer socket peer checks, and a
real reboot or shutdown (5a uses one stop transaction as a proxy).
