Round 4 is ready for independent review under Council ruling (a). Windows PowerShell **5.1.26100.9818 passed all 64 controlled checks**. I ran no privileged commands, touched no VM, and made no repository edits.

[jfx-manifest.sha256](D:/jarvis-work/b1c1-fixtures/jfx-manifest.sha256) covers all 24 payload files in the 25-file kit. I verified every hash and the exact inventory with both PowerShell and Python. The manifest SHA-256 is `d4f2dce30c99e5d7f23ebd3eb9838413879b5f39f94dd0951dbb9f9373d9e96d`.

| Council gate | Round 4 evidence |
| --- | --- |
| 1. PowerShell 5.1 | Controlled tests cover one-line upload, download and hold responses, failed transfers, launch-failure transcripts, exact phase verdicts, and empty or unrelated required journal observations. |
| 2. Rollback archives | Local tarballs verify `whole-request` and `whole-admit` from the retained archive and the restored phases from the final archive. The tests bind the exact signed proof and closed witness head and reject missing, corrupt, conflicting, wrong-branch and stale coverage. |
| 3. Safety and provenance | The host gate blocks on an unavailable or failed NAT query and requires a read-only observation of protected-VM adapter nonmembership. Independent review and live isolation verification remain pending. |
| 4. Evidence credit | `B1-S6` records the numeric `jfx-jarvis` UID and mapped `/etc/jfx/HALT` blocker. The README records the boot-hook order and exact stdout handling. C1 output labels each specified broader claim **INSUFFICIENT EVIDENCE**, including effective-unit update. |

**Files added** are [jfx-host-test.ps1](D:/jarvis-work/b1c1-fixtures/jfx-host-test.ps1) and [jfx-archive.py](D:/jarvis-work/b1c1-fixtures/jfx-archive.py). The revised [README](D:/jarvis-work/b1c1-fixtures/README.md) contains the exact Director commands, full condition-to-check-ID mapping, and evidence limits.

After independent PASS and written approval of this manifest, the Director should run setup, then B1 through reboot, and verify the B1 archive off-guest before starting C1. Run the coherent database rollback first. For the whole-guest trial, prepare the baseline, power off and snapshot the clone, boot and admit the synthetic intent, then verify the retained archive and witness closure before powering off to restore. After the distinct restored boot, verify the final archive across both branches before teardown and any authorized disposal. A failed experiment or missing required observation stops the sequence. If export cannot be verified, preserve the evidence and leave the halted clone powered off.

Live Ubuntu, systemd, AppArmor, VirtualBox, reboot and restore behavior remain unverified.