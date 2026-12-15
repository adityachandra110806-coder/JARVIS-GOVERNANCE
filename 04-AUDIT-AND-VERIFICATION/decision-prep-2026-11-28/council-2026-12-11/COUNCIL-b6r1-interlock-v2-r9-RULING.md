RULING: COUNCIL-b6r1-interlock-v2-r9

1. **Adopt C.** Amend r8 and the r3.7 kit expectation. At `59e9863`, `Directory.open()` rejects the child’s mount before `open_child()` reaches its own mount check. The refusal already identifies the affected child. Option C preserves the mount check and its evidence requirements with a kit-only correction. [Pinned mount check](/D:/jarvis-work/b6r1/wtfull-59e9863/01-CORE-ENGINE/core/safety_binding.py:297) · [DIAG3 item 2](/D:/jarvis-work/b6r1/DIAG3-1215.md)

   Use these exact `detail` values in the invocation-correlated `ADMISSION_ERROR` refusal:

   | Control | Exact `detail` |
   |---|---|
   | `D-IL-R6-NEG-records` | `BindingError: unexpected file mount: records` |
   | `D-IL-R6-NEG-clean-exit` | `BindingError: unexpected file mount: clean-exit` |

2. **A27i-7-refusing requires `INDETERMINATE`.** The active writer socket can accept and queue a request while the service refuses startup. Zero writer TRIPs in the capture window establishes only what was observed in that window. The stopped and masked controls still require `UNCONFIRMED` with `delivered=NO`. [TRIP classification](/D:/jarvis-work/b6r1/wtfull-59e9863/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check:1051) · [A27i-7 evidence](/D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261215c-20261214T223306Z/out/steps/65-A27i-7.out:581)

   **Exact §7.2 row**

   | Control | Required evidence |
   |---|---|
   | **A27i-7-refusing** | Keep the writer socket active and require the writer service to refuse startup. Require one correlated TRIP attempt reporting `delivered=UNKNOWN`, a durable TRIP leg of `INDETERMINATE`, and zero `STATE-WRITER-TRIP` entries in the cursor-bounded fault window. Require both real flags held, HALT and `RESTART_BLOCK` legs `CONFIRMED`, alert `NO_TRANSPORT`, and a visibly failed handler with durable state `INCOMPLETE`. Forbid automatic retry. Authorized recovery must reconcile the indeterminate attempt against authenticated writer evidence before any retry. |

3. **Extend r5 common probe acceptance to A27i-3d.** The fixture’s single precommand fails the exact-list check, so the late admission refusal and the subsequent `UNCORRELATED_STOP` are both required evidence. The late-flag case publishes `PENDING` before the final check and restores the prior record on refusal. [Admission record and final check](/D:/jarvis-work/b6r1/wtfull-59e9863/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check) · [A27i-3d evidence](/D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261215c-20261214T223306Z/out/steps/54-A27i-3d.out:137)

   **Exact §7.2 row for contract r3.7**

   | Control | Required evidence |
   |---|---|
   | **A27i-3d — deterministic late HALT** | Start from the verified `RELEASED` record with the reviewed one-precommand admission fixture and inert main. Introduce fixture `HALT` only at the final observation, after publication of the invocation’s `PENDING` record. Require exactly one invocation-correlated `JARVIS-INTERLOCK-ADMISSION-FLAG phase=final` line naming `HALT`, an admission terminal `class=REFUSED_HALT rc=3`, a failed start with manager result `exit-code`, no successful admission or main execution, and restoration of the prior `RELEASED` record bytes. Apply r5 common probe acceptance with this record sequence: `RELEASED` → `PENDING` → restored `RELEASED`, with no `CLEAN` publication and unchanged marker inventory. Require one post-stop `UNCORRELATED_STOP` terminal with exit 1 and detail identifying the unexpected start precommand list, one durable incident for the same boot and invocation, the ordered confirmed flag legs, and exactly one correlated confirmed writer TRIP with authenticated DB and witness read-back. Require durable alert `NO_TRANSPORT` and handler `INCOMPLETE`. |

4. **A27i-8b allows zero or one writer TRIP in the kill-and-thaw window.** Record the live TRIP child PID before killing the handler. If a writer TRIP appears, require `peer_pid` equal to that recorded PID, the manifest-reader `peer_uid`, and `code=TRIPPED`. A queued request may commit after thaw even when the killed handler produced no terminal TRIP leg. Keep the zero-TRIP requirement for the second replay and require authenticated reconciliation before any retry of an ambiguous attempt. [A27i-8b evidence](/D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261215c-20261214T223306Z/out/steps/66-A27i-8.out:401)

5. **Confirm the remaining kit corrections.** A27i-5f/5g require the fixture-created marker with verified custody. A27i-6c must release the actual lock holder and verify that the lock is available. Replay incident lines are judged against the requested incident ID. A27i-8c-ok requires handler exit 0 when alert delivery completes the incident. A27i-8d-second requires the incident header and both confirmed flag legs in order from each of admission and post-stop, tied to the same incident. These five corrections need no further ruling. DIAG3 item 1 is a separate repository test fix for repeated `systemctl show` properties. [DIAG3 diagnosis](/D:/jarvis-work/b6r1/DIAG3-1215.md)

This ruling grants no proof PASS. Service enforcement remains **UNVERIFIED**, and Javed’s second-person check is pending. No files were changed and no tests or VMs were run.

END OF RULING