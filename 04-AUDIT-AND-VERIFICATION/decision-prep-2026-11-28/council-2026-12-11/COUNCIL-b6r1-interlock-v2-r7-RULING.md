RULING: COUNCIL-b6r1-interlock-v2-r7

**AMEND items 1 and 3. Confirm items 2, 4, and 5 as specified below.** Service enforcement remains **UNVERIFIED**. Javed’s second-person check is pending.

1. **Negative mount control.** The probe at `0539fc0` proves that the candidate’s pin functions reject a same-filesystem child bind. The transient start itself succeeds, so the probe does not establish that admission refuses the start before publishing `PENDING`. Retain it as supporting evidence and replace the gate criterion with this text.

   > On an authorized disposable diagnostic clone isolated from the positive first-transition fixture, run the reviewed transient admission derivative as the actual `ExecStartPre=+` command, with verified real HALT and `RESTART_BLOCK` held and the reviewed admission fixture allowing the initial flag observation to pass. Start each case from a verified `RELEASED` record and empty marker directory. Run one case for a self-bind of `records` and one for a self-bind of `clean-exit`, with the reviewed platform namespace settings plus that case’s single bind. Capture the parent and both child mount IDs in the admission process and prove that the bound child has the same `st_dev` and a different mount ID. Require the invocation-correlated `ADMISSION_ERROR` for the named child’s mount, a failed pre-start, no main execution, no `ADMITTED` line, and no publication of `PENDING`. Preserve the before and after `last-invocation` bytes and identity, the marker inventory, the real flag checks, and any refusal-side incident or persistence evidence. Use a clean disposable starting state for each case.

2. **Alias refusal.** Keep the asymmetry already present at `0539fc0`. `--status` is a read-only census and does not call `check_process_environment`. `--replay` takes the handler lock, runs unfinished recovery legs, and can update incident state or issue a TRIP. Keep alias refusal in replay, admission, post-stop, and alert. Correct the builder’s description and use this wording in the operator guidance.

   > `--status` ignores inherited marker settings and aliases. For authorized `--replay`, remove inherited `JARVIS_CLEAN_EXIT*` aliases from the operator environment before invoking the helper. Admission and post-stop require exactly one `JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit` assignment and refuse aliases. Alert and replay refuse aliases without requiring the canonical setting.

3. **Transient derivatives.** The proof-kit builder produces both derivatives, and an independent reviewer approves the exact bytes and the delta from their respective reviewed inputs. Use this text for the kit requirement.

   > Adapt the literal transient unit identity used by the admission and post-stop manager-identity checks and by the admission fixture’s effective-command check. Keep `UNIT` and the record and marker unit field equal to `jarvis-platform.service`. Preserve the real manager invocation and boot identity, the reviewed admission fixture’s two flag observations and custody checks, and the stock post-stop behavior. Review any loading and self-path changes needed to run the derivative from its kit path. Keep the derivatives in the proof kit and retain stock installed post-stop and literal callback coverage in A27i. Record one LF SHA-256 entry per derivative in `REVIEWED-INTERLOCK-SUMS.txt`, using the exact packaged paths, and include both in `kit.sha256`. Verify the packaged and guest execution bytes against the independent pins. Populate the five `JARVIS_INTERLOCK_R6_*` derivative inputs from that verified kit and its reviewed literal unit identity. Fail the gate on a missing or duplicate pin, a byte mismatch, or an identity mismatch.

   Use these exact review-record paths for the new entries.

   ```text
   <64-lowercase-hex>  kit/jarvis-death-check-r6-admit
   <64-lowercase-hex>  kit/jarvis-death-check-r6-poststop
   ```

   Kit r18 does not yet supply those inputs. Reconcile its gate before rehearsal and retain the separate existing admission-fixture entry.

4. **C8(d).** Confirm no-follow absence of `/etc/systemd/system/jarvis-halt-alert@.service` at every existing C8(d) call site. Contract r3.4 already states the requirement, and the candidate adds the path to enrollment’s inventory.

5. **Stage 9i base-unit pin.** Confirm `SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256` in the committed block and exactly one `<64-lowercase-hex>  deploy/systemd/jarvis-platform.service` entry in the independent review record. Verify that entry against the selected commit’s repository-root blob, fill the placeholder exactly once in the execution copy, and verify the installed base fragment against the same pin before interlock installation. This applies r4’s execution-copy procedure to the additional artifact required by r6 §5. Reissue all four existing deployment-artifact pins with the final review.

This ruling was read-only. No files were changed, no pins were issued, and no tests or VMs were run.

END OF RULING