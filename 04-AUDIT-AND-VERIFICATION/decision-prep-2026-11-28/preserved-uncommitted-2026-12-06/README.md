Uncommitted work found in old local worktrees during the 2026-12-06 final sweep, saved as patches so nothing is lost. Not applied anywhere; not reviewed.
- b2-implementation-worktree (base 3980783, 2026-09-08): core/mission_runner.py + tests/test_mission_runner.py, 98 lines added.
- c4-implementation-worktree (base 359dce5, 2026-09-09): core/campaign_state.py, 14 lines added.
Apply only after review: git apply <patch> on the named base commit.

**Result (2026-12-06): both patches are SUPERSEDED by master aec1c87.** Every non-blank added line is present on master (whitespace-normalized check, D:\jarvis-work\f107-scripts\patch_superseded_check.py): b2 78/78 (known_risk_tier check in validate_step, core/mission_runner.py:132,494; tests in tests/test_mission_runner.py), c4 12/12 (CampaignStateStore.open_readonly, core/campaign_state.py:227). Nothing to apply; kept here only as history.

**Untracked files (2026-12-06):** 24 untracked non-temp files from the 11 old .worktrees are copied under untracked-from-old-worktrees/<worktree>/. 17 are byte-identical (line endings ignored) to master aec1c87; 7 are older drafts of files master has since changed (c4: core/objection.py, tests/test_objection.py; cr013: tests/test_event_instance.py x2; cr014-resource-kind-enforcement: configs/operational_event_taxonomy.json; cr015: core/observation_sources.py, tests/test_observation_sources.py; historical-decisions: RETROSPECTIVE-DECISIONS.md). Kept as history only.
