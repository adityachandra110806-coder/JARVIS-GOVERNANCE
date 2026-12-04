Revised the 26-file B1/C1 kit. The [Director runbook](D:/jarvis-work/b1c1-fixtures/README.md) contains the exact command sequence, snapshot and reboot points, and the Council condition-to-check map.

Added four files:

- [jfx-host.ps1](D:/jarvis-work/b1c1-fixtures/jfx-host.ps1) guards clone UUID, disk ancestry, host-only networking, pinned SSH, and verified exports before disposal.
- [jfx-lifecycle.py](D:/jarvis-work/b1c1-fixtures/jfx-lifecycle.py) checks real JARVIS holds, fixture ownership, the install manifest, and teardown.
- [jfx-apparmor](D:/jarvis-work/b1c1-fixtures/jfx-apparmor) supplies the enforcing profile for the B1 MAC check.
- [jfx-manifest.sha256](D:/jarvis-work/b1c1-fixtures/jfx-manifest.sha256) lists the other 25 files. Its SHA-256 is `26b61fe805e298ed7085464f8d37aeecfe2f30a76b49639489695d0f5e92cd21`.

B1 now checks exact role output and binds heartbeat read-back to the completed sweep invocation. C1 now tests admission and unit creation after witness and authorization faults, including a reply dropped after durable acknowledgement. The Director sequence verifies the host witness and pre-rollback archive before restoring the powered-off clone.

Windows-side Python, Bash, and PowerShell syntax checks passed, and all 25 manifest entries matched. No privileged commands or guest experiments ran. AppArmor enforcement, systemd behavior, and reboot and rollback evidence remain unverified. The live run still requires independent re-review.