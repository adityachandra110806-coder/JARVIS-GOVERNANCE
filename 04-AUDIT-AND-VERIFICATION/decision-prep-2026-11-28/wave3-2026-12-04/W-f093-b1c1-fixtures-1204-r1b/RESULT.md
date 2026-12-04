Created the 22-file B1/C1 fixture kit in `D:\jarvis-work\b1c1-fixtures`. The [README](D:/jarvis-work/b1c1-fixtures/README.md) contains the exact guest and Windows commands, the Council check map, evidence collection, and teardown.

**Files created**

- `README.md`, `setup.sh`, `teardown.sh`, `b1.sh`, `c1.sh`
- `jfx-verifier`, `jfx-common.py`, `jfx-maintenance.py`, `jfx-witness.py`, `jfx-stage.conf`
- B1 units `jfx-boot-guard.service`, `jfx-verifier.service`, `jfx-executor.service`, `jfx-probe.service`, `jfx-stage6.service`, `jfx-stage15.service`, `jfx-sweep.service`, `jfx-operational.service`
- C1 units `jfx-c-blocker.service`, `jfx-c-worker.service`, `jfx-c-endpoint.service`, `jfx-c-endpoint.socket`

**Council condition map**

| Condition | Check IDs |
|---|---|
| Stage 6 and Stage 15 outputs, PID 1 identity, disarm, receipt freshness and teardown | `B1-S6`, `B1-S15`, `B1-RECEIPTS`, `B1-HANDOFF-END` |
| Same-UID impersonation, descriptor isolation and MAC | `B1-IMPERSONATION`, `B1-FD`, `B1-MAC` |
| Confined sweep, sole-writer heartbeat, helper loss and reboot | `B1-HEARTBEAT`, `B1-HELPER-LOSS`, `B1-BOOT-INJECT`, `B1-POST-REBOOT` |
| Persistent inhibit, pending job, reserved UID, competing writer and incomplete inhibit | `C1-INHIBIT`, `C1-PENDING`, `C1-UID`, `C1-WRITER`, `C1-INCOMPLETE` |
| Coherent three-database rollback and missing or unresolved witness history | `C1-POST-SNAPSHOT`, `C1-COHERENT`, `C1-WITNESS-FAIL` |
| Powered-off whole-guest rollback with a retained host witness | `C1-WHOLE-BASELINE`, `C1-WHOLE-PREBOOT`, `C1-WHOLE-ADMIT`, `C1-WHOLE-POSTBOOT`, `C1-WHOLE-ROLLBACK` |
| Policy drift, lost authorization acknowledgement, both reset orders, replay fencing and fresh rearm | `C1-POLICY`, `C1-ACK`, `C1-HALT-FIRST`, `C1-KILL-FIRST`, `C1-REARM`, `C1-SESSION-LOSS` |

**Director run order**

1. Boot the isolated clone from the authorized powered-off baseline. Run `sudo bash setup.sh`, then `sudo bash b1.sh`. Require zero FAIL and a PASS on helper loss. Run `sudo bash b1.sh arm-reboot && sudo systemctl reboot`.
2. Reconnect and run `sudo bash b1.sh post-reboot`, then `sudo bash c1.sh`.
3. Create the Windows witness ledger. Run C1 `whole-prepare`, power off the clone, and take the disk-only snapshot. Boot, run `whole-request`, get the host reservation and authorization, then run `whole-admit`. Copy out the proof, close the host reservation, and copy out the evidence **before rollback**.
4. Power off, restore the clone snapshot, and boot. Run `whole-recover-request`, obtain a fresh view and separate authorization from the same host ledger, then run `whole-verify`. Copy out the second evidence archive and run `sudo bash teardown.sh`.

Bash and Python syntax checks passed. A Windows smoke test exercised the witness reserve and close protocol, three-database commit and restore, and replay-fence reconstruction. The Ubuntu systemd, reboot, and hypervisor rollback paths still require Director execution. `B1-MAC` is explicitly **VOID** because the kit has no dedicated enforcing MAC profile. The writer-exclusion and witness results assume a trusted fixture root and a Director-controlled host ledger.