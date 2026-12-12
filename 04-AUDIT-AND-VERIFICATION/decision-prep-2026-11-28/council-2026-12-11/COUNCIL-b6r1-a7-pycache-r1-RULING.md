## RULING

**AMEND — option (d).** Keep the enrollment invocation `sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll`. Add `-B` to the A7 test subprocesses that import from the app tree and retain the zero-cache gate.

**Clone A may be rerun as soon as the test and kit changes are applied and the exact resulting candidate is independently reviewed and recorded under §7.** `d9d8215` alone is insufficient. Decision 47 and `HP-AUTH-B6R1-A-261212` cover a fresh disposable Clone A with HALT asserted throughout.

## REASONS

- Run 3 recorded both cache directories after A7, with no pre-suite inventory or ownership and mode data in that check. It also recorded three test failures. I verified that `d9d8215` changes only tests. It corrects the listing tuple comparison and preserves CQ-11’s command-scoped `PYTHONPATH` for the maintenance worker. [Run 3 A7 output](D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-a-261211-20261211T163240Z/out/steps/06-A7.out:80)
- The LR enrollment fixture calls `main()` in-process. The installed enrollment helper reads, compiles, and executes the two validated app modules directly from source, bypassing Python’s bytecode-cache loader for those modules. The stronger explanation for both observed directories is the A7 state-writer probe. It starts a fresh `python -I -c` without `-B` and imports `core.state_writer`, which imports `infrastructure`. The maintenance worker also starts without `-B` and imports `core`. [LR enrollment fixture](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/tests/test_cp0708_enroll_linux.py:162) · [Installed helper](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance:16) · [State-writer probe](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/tests/test_state_writer_linux.py:268) · [Maintenance worker launcher](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/tests/test_cp0708_maintenance.py:31)
- The enrollment script checks `sys.flags.isolated == 1`, which `-I -B` satisfies. A local interpreter check confirmed that `-I` ignores `PYTHONDONTWRITEBYTECODE` and that explicit `-B` suppresses bytecode writes with isolation active. Adding `-B` to enrollment alone would leave the identified test subprocesses unchanged. [Enrollment isolation check](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:219)

## CONDITIONS

**Append to the expected/recorded column of contract §7.2 A7:**

> Keep `-B` and `-p no:cacheprovider` on the A7 pytest command. Pass `-B` explicitly to every Python test subprocess that imports from `/srv/jarvis/app`, retaining `-I` where already required and preserving CQ-11’s command-scoped `PYTHONPATH` for test workers that need it. Inventory `/srv/jarvis/app` recursively immediately before and after A7. Record both scans off-host. `A7-no-cache` passes only when both scans complete successfully and neither finds an entry named `.pytest_cache` or `__pycache__`. On a scan error or a finding, record FAIL, preserve the evidence, and STOP before A8.

Apply this to the state-writer probe, the maintenance worker, and any other A7 child that imports from the app tree. Replace the kit’s truncated post-run scan with the two complete scans. Keep CQ-11 wheel verification and §4.7’s live-check and interruption requirements in force. Contract §4 and §8.3, the Stage 5b runbook, and the enrollment README require no amendment.

## DISSENT/RISKS

Run 3 shows where the caches were found. The exact producer of each directory remains unproven. A fresh clone and the two inventories will establish whether caches appear before or during A7. Run 3 remains a failed proof.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).