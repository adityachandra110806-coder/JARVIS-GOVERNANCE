# P4 deploy sync with #83 runbook (owner Decision 24) - 2026-12-10

Branch feat/p4-integrate (worktree D:\jarvis-work\p4\integrate). Start HEAD 38f7479 (checked).
New local commit: **3c9dc1f** "deploy: match #83 B6 runbook paths (owner decision 24)". Not pushed. Master untouched.
No kernel code (core/, security/, infrastructure/) touched. The runbook on this branch is not edited.

## Files changed (3c9dc1f)

| File | Change |
|---|---|
| 01-CORE-ENGINE/deploy/env/jarvis.env.template | `JARVIS_SAFETY_DB=/srv/jarvis/data/jarvis_safety.db` -> `/srv/jarvis/safety/jarvis_safety.db` (#83 Stage 5) |
| 01-CORE-ENGINE/deploy/systemd/jarvis.service | `ReadWritePaths=` gains ` /srv/jarvis/safety /var/lib/jarvis-interlock`, copied verbatim from #83 Stage 9 |
| 01-CORE-ENGINE/tests/test_deploy_runbook_sync.py | conditional strict xfail on the two B6 mirror comparisons and the whole-set check, plus a new bounding test (see below) |

10a7838 (planner `fake`) is kept. The merged runbook still reads `JARVIS_PLANNER_PROVIDER=fake`.
The two reconciliation-sweep mirrors are unchanged because #83 does not change Stage 9b.

## What the sync test pins

There are four mirrors: deploy/env/jarvis.env.template (Stage 5), deploy/systemd/jarvis.service (Stage 9), and
jarvis-reconciliation-sweep.service and .timer (Stage 9b). Each one is a fixed header followed by the runbook's
DEPLOY-SYNC block, byte for byte. #83 changes only one line in the Stage 5 block and one line in the Stage 9 block.

## Proof with #83 merged

Scratch worktree D:\jarvis-work\scratch\p4sync, created with `git worktree add --detach` at 3c9dc1f.
- First trial merged `fix/b6-rebase-1210` at b01ed87. Result: clean, 12 passed.
- After the outage, the trial was re-run against the branch's current HEAD **9174a46**:
  `git merge --no-edit 9174a46` -> "Auto-merging 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md / Merge made by the 'ort' strategy."
  **No conflict.** #84's DEPLOY-SYNC marker insertions and #83's changed lines are in separate hunks, so no hunk needed resolving.
  9174a46 (relative to b01ed87) changes only runbook prose. None of it is inside a DEPLOY-SYNC block, so no further template or service change was needed and no new commit was made.

`python -m pytest -v -rxX tests/test_deploy_runbook_sync.py` (scratch merge 9d9cdb5 = 3c9dc1f + 9174a46):

```
tests/test_deploy_runbook_sync.py::test_runbook_markers_wrap_one_block_each PASSED [  8%]
tests/test_deploy_runbook_sync.py::test_mirrored_file_matches_runbook_block[deploy/env/jarvis.env.template] PASSED [ 16%]
tests/test_deploy_runbook_sync.py::test_mirrored_file_matches_runbook_block[deploy/systemd/jarvis-reconciliation-sweep.service] PASSED [ 25%]
tests/test_deploy_runbook_sync.py::test_mirrored_file_matches_runbook_block[deploy/systemd/jarvis-reconciliation-sweep.timer] PASSED [ 33%]
tests/test_deploy_runbook_sync.py::test_mirrored_file_matches_runbook_block[deploy/systemd/jarvis.service] PASSED [ 41%]
tests/test_deploy_runbook_sync.py::test_no_unmirrored_files_in_deploy_dirs PASSED [ 50%]
tests/test_deploy_runbook_sync.py::test_whole_set_is_in_sync PASSED      [ 58%]
tests/test_deploy_runbook_sync.py::test_only_the_decision_24_mirrors_are_out_of_sync PASSED [ 66%]
tests/test_deploy_runbook_sync.py::test_polkit_block_matches_governed_rules_file_read_only PASSED [ 75%]
tests/test_deploy_runbook_sync.py::test_check_detects_one_byte_change_in_a_file PASSED [ 83%]
tests/test_deploy_runbook_sync.py::test_check_detects_one_byte_change_in_the_runbook_block PASSED [ 91%]
tests/test_deploy_runbook_sync.py::test_check_detects_missing_marker_and_altered_header PASSED [100%]
============================= 12 passed in 0.34s ==============================
```

Negative control, run in the same scratch merge: the template was put back to the old `/srv/jarvis/data/...` path.
Result: `3 failed, 9 passed`. Once #83's runbook is present, the xfail is off and drift fails for real.
The scratch worktree was removed afterwards and pruned. `Test-Path` returns False.

## Handling on feat/p4-integrate alone (option b, a stricter form of a)

The xfail is `pytest.mark.xfail(condition, strict=True, reason="needs #83 runbook (Decision 24); merge #83 first")`.
It is applied only to the env-template and jarvis.service comparisons and to the whole-set check.
- **Condition:** the runbook does not yet contain #83's Stage 5 line, matched as a whole line (`\nJARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db\n`). The inline prose mention in 9174a46 does not match it.
- **strict=True:** if a marked test passes while the condition holds (XPASS), the run fails.
- **After #83 merges:** the condition becomes False, so all comparisons are hard assertions again. No follow-up commit to remove the marker is needed, and master never sits on an XPASS(strict) failure.
- **New test `test_only_the_decision_24_mirrors_are_out_of_sync`** limits the xfail. Before #83, the only allowed problems are "body differs" for exactly those two mirrors. Each mirror body must also equal its current runbook block with exactly #83's one line swapped in. Any other drift fails now. After #83, no problems are allowed.

Why not an unconditional strict xfail (option a)? With merge order #83 before #84, #84's merge check would XPASS and fail. #84 would then need an extra commit after #83 lands. The conditional form is just as strict and avoids that.

Standalone result: `9 passed, 3 xfailed in 0.33s` (3 XFAIL, all with reason "needs #83 runbook (Decision 24); merge #83 first").

## Counts (feat/p4-integrate at 3c9dc1f, from 01-CORE-ENGINE, basetemp D:\jarvis-work\scratch\p4sync-tmp\)

- `python -m pytest -q tests/platform`: **909 passed, 18 skipped, 3 deselected, 0 failed** (236 s).
  An earlier run showed 534 errors. Cause: the basetemp parent folder did not exist (FileNotFoundError at tmp_path setup), not a code problem. The folder was created and the run repeated.
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**.

## Follow-ups (outside Decision 24's scope; not changed)

1. `deploy/systemd/jarvis-platform.service` (repo root) says "Same writable set as the runbook's jarvis.service (Stage 9)". It still has the old `ReadWritePaths`, and two platform tests pin that old line (tests/platform/ambient/test_ambient_p3.py:104, tests/platform/deploy/test_enforcement_check_fix.py:146). Under B6 the platform daemon could not write `/srv/jarvis/safety`. This needs an owner decision to extend Decision 24 to this file.
2. `deploy/wsl/bootstrap-in-wsl.sh` installs the template as /etc/jarvis/jarvis.env but creates no `/srv/jarvis/safety` store and no manifest. With #83's B6 kernel this fails closed, which is consistent with the Stage 5b STOP (Decision 20), but the WSL path will stay halted until enrollment exists.
3. `/var/lib/jarvis-interlock` in ReadWritePaths (from #83) must exist when the unit starts, or systemd refuses to set up the namespace. That is #83's cp0708 deployment concern. It is not new here.
