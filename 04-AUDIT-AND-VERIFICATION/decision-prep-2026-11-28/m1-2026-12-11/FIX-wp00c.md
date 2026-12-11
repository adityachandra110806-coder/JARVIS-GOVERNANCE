# FIX wp00c (branch m0/docs-quickwins, worktree D:\jarvis-work\m1\wp00c)

Fixer: Claude (Fable 5.2 agent), 2026-12-10. Owner Decisions 44 and 45 (41 for the test-run policy). Not pushed, no merge, no rebase.

## Commits (on top of 1c2d2eb)

- `f6092f1` fix(api): /api/halt uses a strict status read; review NITs 5-7
- `875b14b` deploy+docs: jarvis-platform.service is the unit of record (Decision 44)

Commit slip, disclosed: the deletion of `01-CORE-ENGINE/deploy/systemd/jarvis.service` was already staged and went into `f6092f1` instead of `875b14b`. The branch tip is consistent. `f6092f1` on its own fails `tests/test_deploy_runbook_sync.py`. I did not rewrite history (brief: no rebase/force). Treat the two commits as one unit.

## Findings

| Finding | Status | What was done |
|---|---|---|
| 2 SHOULD-FIX (halt, unknown error + unreadable status) | FIXED | `server.py` `_halt_post` uses new `_halt_confirmed()` (True only when `status().halted is True`; a raising status confirms nothing) -> 500 "halt FAILED", no `halted` key, no audit row. `_halted()` unchanged (fail-closed for gating). |
| 1a (runbook Stage 9 installs the unit of record; retire jarvis.service + mirror; MIRRORS) | FIXED | Stage 9 installs `jarvis-platform.service`; the unit text sits between `UNIT-OF-RECORD-BEGIN/END` markers; a new block shows how the file reaches the host (`git show <commit>:deploy/systemd/jarvis-platform.service`, CR check, root install, cmp), labelled "not yet run on a host". Runbook `jarvis.service` block and mirror file REMOVED; legacy note says how to remove an old install. `MIRRORS`, `_B6_MIRRORS`, `_DECISION_24_EDITS` and the fixed mirror header updated (3 remaining mirrors re-headed). |
| 1b (other runbook references) | FIXED | Renamed: Stage 2 quiesce, sweep unit comments (+ mirror), Stage 9b check, Stage 10 confinement note, Stage 12 inhibit loop / stop / state check (so the `90-backup-inhibit.conf` drop-in path is now `jarvis-platform.service.d`), Stage 13 test 1 (all lines), test 9, and "five commands" (`systemctl status jarvis-platform`). Stage 2 and Stage 9b also name the legacy unit so an old enabled `jarvis.service` is not missed. |
| 1c (MemoryMax/CPUQuota/TasksMax) | FIXED | Added to the unit: `MemoryMax=4G`, `CPUQuota=200%`, `TasksMax=256`. Test pins them. |
| 1d (RestartPreventExitStatus 2 3 vs 2 3 64 78) | FIXED as instructed | Kept `2 3 64 78`; the unit comment, runbook and README say 64/78 are usage/config errors kept on purpose. |
| 1e (does the key cover ExecStartPre exit 3?) | **UNVERIFIED, needs a Gate-B VM check** | Not checked (no VM access for this WP). Recorded as UNVERIFIED in the unit comment, runbook Stage 9 note, Stage 13 test 1 text, `deploy/systemd/README.md` and CLAUDE.md. Until checked, assume a HALT-refused start may be retried every `RestartSec`. Stage 13 test 1 stops the unit itself, so it holds either way. |
| 1f (byte-exact test, no skip) | FIXED | `test_runbook_unit_matches_the_platform_unit_entry_point` removed. New: `test_runbook_stage9_block_equals_the_unit_of_record_byte_for_byte` (whole file; a missing root unit is a failure, not a skip), `test_unit_of_record_check_detects_one_byte_changes_and_missing_markers`, `test_unit_of_record_keeps_the_retired_units_confinement_and_does_not_loop`, `test_legacy_jarvis_service_is_retired_everywhere`. The module-level skip for a deployed tree without `02-DOCUMENTATION/` is unchanged (pre-existing). |
| 1g (smaller differences) | SETTLED, disclosed | Unit of record keeps `RestartSec=5` (retired unit had 10), `Wants=network-online.target` and the extra confinement keys. Listed in the runbook Stage 9 note. Owner may prefer 10. |
| 3 (weak reason for restart loop) | FIXED by 1d | The runbook "no RestartPreventExitStatus" gap line is gone. |
| 4 NIT (stale "open decision" text in 4 files) | FIXED | Runbook, `deploy/systemd/README.md`, CLAUDE.md, README.md; also `01-CORE-ENGINE/deploy/cp0708/README.md` line 6. |
| 5 NIT (dated audit citation in env example) | FIXED | Citation dropped; behaviour text kept. |
| 6 NIT (lone `info` audit row) | FIXED | Row is now decision `allow`, event `api.halt.not_durable`. Test updated. |
| 7 NIT (waiver detection covers `_preflight` only) | DISCLOSED (no code change) | Limit written into the `_preflight_note` docstring. |

## New finding for the lead / owner (NOT fixed: protected kernel file, not in my prompt)

`core/recovery_authorization.py` `PERMANENT_DENY` names `jarvis` and `jarvis-daemon`, not `jarvis-platform`. Checked by running the code: `RecoveryAuthorizer(pre_authorized={"jarvis-platform.service"}).authorize("jarvis-platform.service")` returns AUTO_APPROVED. So if root ever lists the daemon's own unit in `JARVIS_AUTORECOVER_SERVICES`, JARVIS could restart itself unattended. It needs root to list it, and the gap existed before this branch (the unit already had this name), but Decision 44 makes this name the unit of record. Suggested fix: add `"jarvis-platform"` (and maybe `"jarvis-platform-compose"`) to `PERMANENT_DENY` plus a case in `tests/test_review_regressions.py::test_service_units_cannot_escape_permanent_denial`. Needs an owner decision (protected file). The runbook and README now warn never to list it.

## Other notes

- The Stage 9 install block and the Stage 9b legacy check lines are new shell text that has not been run on any host (said so in the runbook).
- CLAUDE.md was edited (two sentences, unit of record only), as the review finding asked.
- `deploy/wsl/bootstrap-in-wsl.sh` does not install the unit (unchanged; noted in the README).
- Apps/contract not touched: the halt 500 body shape is unchanged (text now says "does not confirm halted").

## Tests (from `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\fix-wp00c`, Windows host)

1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp00c\c tests/test_deploy_runbook_sync.py tests/test_review_regressions.py tests/platform/api tests/platform/daemon tests/platform/deploy tests/platform/ambient/test_ambient_p3.py -rs` -> **313 passed, 1 skipped** (pre-existing skip `test_wsl_deploy_w8_w9.py:236`, WSL bash on Windows). Run on the final content, before the commits.
2. `tests/test_deploy_runbook_sync.py` alone -> 17 passed. It failed first (the byte-exact test caught a real drift my rename script made inside the runbook block), then passed after the resync.
3. Fails-without-fix check for finding 2: with `_halt_confirmed` replaced by the old `_halted` behaviour, `test_unknown_trip_error_plus_unreadable_status_is_500_not_a_claimed_halt` fails (200 instead of 500).

Not run: full suite, sim tests (no sim file touched), Linux, any systemd/VM check.