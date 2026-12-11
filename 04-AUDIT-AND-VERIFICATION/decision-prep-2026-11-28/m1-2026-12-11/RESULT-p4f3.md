# RESULT p4f3 (Phase 4 lane F3): kernel deny rule, F17 check, finding candidates

- Worktree `D:\jarvis-work\m1\p4f3`, branch `m1/kernel-deny` (from `integrate/m1-night-shift` c488431). Not pushed, not merged.
- Status: COMPLETE. Windows only; nothing was run on Linux.

## Commits
- `ca24a44` fix(kernel): permanently deny auto-recovery of every jarvis / jarvis-* unit (Decision 46)
- `aacf8ab` fix(sim): F17 version check needs a real `pytest X.Y` line (Decision 45)

## Files changed (4 files, +135 / -4)
- `01-CORE-ENGINE/core/recovery_authorization.py` (PROTECTED, +17 / -1)
- `01-CORE-ENGINE/tests/test_review_regressions.py`
- `01-CORE-ENGINE/jarvis_platform/sim/scenarios.py`
- `01-CORE-ENGINE/tests/platform/sim/test_sim_runall_p7.py`
- Outside the repo: `D:\jarvis-work\m1\FINDING-CANDIDATES-p4.md` (new).

## 1. Decision 46: jarvis units on the permanent deny list
- New helper `_is_self_unit(name)`, OR-ed into the one existing deny check in `_authorize`. `PERMANENT_DENY` itself is unchanged; every existing entry is kept.
- Rule: after the existing normalization (trim, lowercase, strip trailing `.service`), the base name is cut at the first `@`, `:` or `.`. The unit is FORBIDDEN (tier 3) when the base is `jarvis` or starts with `jarvis-`.
- It applies to `authorize` and `reserve_recovery` (also with `require_auto=False`), to `from_config`, and to `PersistentRecoveryAuthorizer`, which delegates to the same check.
- Before and after, each name pre-authorized (old file loaded from `git show HEAD:`):

| Service | Before | After |
|---|---|---|
| `jarvis-platform.service` | auto_approved | forbidden |
| `jarvis-interlock.service` | auto_approved | forbidden |
| `jarvis-platform@x` | auto_approved | forbidden |
| `JARVIS-x` | auto_approved | forbidden |
| `jarvis.timer` | auto_approved | forbidden |
| `jarvis.service@x` | auto_approved | forbidden |
| `jarvis` | forbidden | forbidden |
| `nginx` | auto_approved | auto_approved |

- **One choice beyond the literal wording, for the owner to confirm:** the base name is also cut at `.`, so `jarvis.timer`, `jarvis-nightshift.timer` and `jarvis.service@x` are denied too. Without it, `jarvis.timer` and `jarvis.service@x` stayed AUTO_APPROVED when pre-authorized. This only applies to the jarvis rule; the other deny entries still split at `@`/`:` as before (so e.g. `audit.timer` is unchanged and still not denied, an existing gap I did not touch).
- Not denied, by design: names that merely contain the word (`jarvisx`, `jarvis_tools`, `my-jarvis-proxy`). Underscore names such as `jarvis_x` are outside Decision 46's wording.
- No other behaviour change: a non-jarvis service gets the same verdicts as before.

## 2. sim F17 version check
- `scenarios.py`: new `pytest_version_line(text)` (regex `^pytest \d+\.\d+`, multiline). F17's check is now "pytest printed its version line (pytest X.Y)". Before, any text containing "pytest" passed, including "No module named pytest".
- Consequence handled: the check now really fails when pytest is missing, so it was added to F17's `PYTEST_DEPENDENT_CHECKS` in `test_sim_runall_p7.py`. Otherwise the missing-isolated-pytest excuse (FIX-wp00a finding 2) would no longer cover F17 on a clean clone. The end-to-end pip-less-venv test confirms the excuse still fires for exactly that cause.

## 3. Finding candidates
`D:\jarvis-work\m1\FINDING-CANDIDATES-p4.md`: the `core/f108_clock.py` two-step latch race and the Linux `/usr` containment read root. Each has location, evidence, impact, suggested fix and the owner decisions needed. No gate or containment code was changed. I read the code at the cited lines; I wrote no reproducer and ran nothing on Linux.

## Tests (from `01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\p4f3`, Windows, Python 3.12)
1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\p4f3\a tests/test_review_regressions.py tests/test_a4_recovery_integration.py tests/test_persistent_recovery_authorizer.py tests/test_mission_runner.py tests/test_h0.py tests/test_steps_2_5.py tests/test_route_entrypoint.py tests/test_reconciliation_scheduler.py tests/test_resource_kind_constraint.py tests/test_observation_sources.py`
   -> **643 passed, 6 skipped, 0 failed** (skips are pre-existing; I did not list their reasons).
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\p4f3\d tests/platform/sim/test_sim_runall_p7.py -rs`
   -> **71 passed, 0 skipped, 0 failed** (final code; includes the end-to-end pip-less-venv test).
- An earlier run of (2) had 1 failure: my own new test passed a directory that did not exist. Fixed in the test, then re-run as above.
- Fails-without-fix: kernel, the table above. Sim: the parametrized cases assert the old false-pass inputs now return False; I did not re-run F17 against the old check.

New tests:
- `test_decision_46_jarvis_units_are_denied_even_when_pre_authorized` (22 spellings x `require_auto` True/False; no budget charged)
- `test_decision_46_jarvis_units_are_denied_through_from_config` (22)
- `test_decision_46_jarvis_units_are_denied_by_the_persistent_authorizer` (22)
- `test_decision_46_other_services_are_still_auto_approved_when_pre_authorized` (9; also REQUIRES_APPROVAL when not pre-authorized)
- `test_f17_version_check_needs_a_real_pytest_version_line` (15 cases)
- `test_f17_uses_the_version_line_check_and_fails_when_pytest_is_missing`

## Not done / risks
- Full suite not run (brief rule); nothing run on Linux.
- Documentation not updated (outside my allowed files): CLAUDE.md and the runbook still describe the deny list as "JARVIS itself" without the prefix rule. The module docstring was not expanded beyond the comment on the new helper.
- Any future service that is not JARVIS but is named `jarvis-<something>` can never be auto-recovered. That is the intent of Decision 46, but worth knowing when naming units.
- The PR for `ca24a44` must carry the Decision 46 record (protected file). Second-person check: pending (Javed).
- Scratch left in `D:\jarvis-work\m1\pt\p4f3` (old_check.py, old\old_ra.py, msg files, pytest temp); safe to delete.
