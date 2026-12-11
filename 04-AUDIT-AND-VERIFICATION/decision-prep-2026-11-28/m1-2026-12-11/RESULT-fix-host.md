# RESULT: fix-host (branch m1/fix-host)

- Worktree: `D:\jarvis-work\m1\fixhost`, branch `m1/fix-host` from `m1/host-pins` 45430f1.
- Commit: **ab98226** (one commit). Not pushed, not merged; master untouched.
- Message ends with: "Ruled by: Council (delegated by Aditya, 2026-12-11, G-3): COUNCIL-m1-hostfix-r1. Second-person check: pending (Javed)." and the Co-Authored-By line.
- Status: DONE on my files. **3 tests under tests/platform/ now fail.** They pin the old ReadWritePaths line, and the platform fixer must update them (see the last section).

## Items

### Council B1 (COUNCIL-m1-hostfix-r1)
- **Condition 1 (provisioning): done.**
  - `deploy/wsl/provision-jarvis-kernel.sh` creates `/srv/jarvis-repos` (`install -d -o jarvis -g jarvis -m 0750`) in step 3, before the step-8 `systemd-analyze verify`. The header lists it.
  - `deploy/wsl/bootstrap-in-wsl.sh` does the same.
  - OWNER-CHECKLIST step 7 and the runbook Stage 9 note carry the three ruling commands verbatim (`install -d`, `runuser -u jarvis -- git clone "$REPO_SOURCE" ...`, `chmod 0750`). The runbook uses `sudo`.
- **Condition 2 (step 7): done.**
  - `OWNER-CHECKLIST.md` step 7 now has the clone commands, then `nano /etc/jarvis/jarvis.env` with `JARVIS_APPROVED_REPOS=/srv/jarvis-repos/approved-repo`, plus the notes on colon-separated entries and keeping the setting in jarvis.env.
  - It sets `NIGHTSHIFT_REPO=/srv/jarvis-repos/approved-repo` in nightshift.conf.
  - It ends with the root approval check, verbatim (`source .../lib-nightshift.sh; ns_load_all_env; ns_jarvis_py -m jarvis_platform.workspace.approved_repos check ...`), which must exit 0 and print `approved: ...`.
  - `nightshift.conf.example` uses the new path and explains why.
  - The CLI `approved_repos check <path>` **already exists** (`approved_repos.py:322`), so nothing is needed from the platform fixer for it.
- **Condition 3 (unit): done.**
  - `deploy/systemd/jarvis-platform.service` has exactly `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock /srv/jarvis-repos`, the non-R1 variant. I added a comment block above it giving the Decision 44 change and the reason.
  - The runbook Stage 9 UNIT-OF-RECORD block was re-copied from the file by script, byte for byte. A Decision 44 change note and the provisioning text were added after the block.
  - The exact-line assertion in `tests/test_deploy_runbook_sync.py` is updated.
  - The nightly unit `jarvis-nightshift.service` is unchanged (no clone root; asserted by a test). There is no state-writer unit on this branch.
  - The sandbox mounts are unchanged.
- **Condition 4 (tests): done.**
  - The two dry-run assertions now use `SAMPLE_REPO=/srv/jarvis-repos/approved-repo`. The conf-example test asserts the exact path and that it is not under `/srv/jarvis/`.
  - New `test_clone_under_the_new_root_is_refused_until_registered_and_old_root_stays_denied`, run on a tmp copy of the documented layout:
    - deny_reason is None for the new root;
    - an existing clone is refused (NOT_APPROVED) before registration;
    - a parent entry does not approve it;
    - it is accepted after exact registration;
    - the old location stays DENIED (JARVIS_HOME) even when registered.
  - New `test_documented_sample_path_clears_the_deny_list_and_the_old_one_does_not` (POSIX only; it skips on Windows) checks the literal `/srv` paths with `{JARVIS_HOME:/srv/jarvis, JARVIS_DATA:/srv/jarvis/data}`.
  - The existing deny-list tests are untouched.

### Council S2
- **CLAUDE.md: done.** Lines 74, 146, 148, 150, 155 (the comment and the historical sentence), 157 (the last sentence), 158 and 159 now carry the ruling text verbatim, including its curly quotes ('Commands', JARVIS's).
  - The existing `- ` list markers were kept on the bullet lines.
  - All four `<!-- LEAD: adjust ... -->` comments are removed (grep: 0).
  - The line count is unchanged. Nothing else in CLAUDE.md was changed.
- **deploy/nightshift/README.md: done.** The opening paragraph is the ruling text verbatim.

### Review B2: done
- `lib-nightshift.sh` `ns_submit` sends stderr to a temp file and takes the id from the last **stdout** line only.
- `NS_SUBMIT_OUT` holds stdout followed by stderr, for the log.
- A non-zero exit or a non-numeric last stdout line is still a refusal.
- `NS_TASK_ID` is reset at the start.

### Review S6: done
- `run-acceptance.sh` AC7:
  - renders into the root-owned `$OUT_DIR/report-<id>.md`;
  - runs `--verify --report <that file>`;
  - then `report_diff_check`, which:
    - reads branch, base, head and the diff stat summary (or "diff stat: empty") from the report;
    - finds the task worktree with `git worktree list --porcelain`, not from the report;
    - checks that the worktree HEAD equals the report head;
    - recomputes the stat as `isolation.capture_diff` does: throw-away index, `add -A` excluding `.jarvis_runs`, `diff --cached --stat <base>`;
    - compares the last line.
  - PASS needs both checks.
- `nightshift-nightly.sh` verifies the root-owned `$REPORT` with `--report`.
- OWNER-CHECKLIST step 11 has the owner re-run `report <id> --verify --report <root-owned file>`.

### Review S7: done
- AC4: the new `ns_task_containers ID` filters on `label=jarvis.sandbox=1` AND `label=jarvis.task=<id>`. `ns_wait_task` counts only those polls, so the nightly gets this too.
- AC5: the report's first line must equal `**VERIFIED** AUDIT CHAIN: INTACT | FINAL MISSION STATE: BUDGET_EXCEEDED`, and the line `- **VERIFIED** budget limit that stopped the task, from the budget record: \`wall_clock\`` must be present. The grep for the word anywhere in the report is removed.

### Review S8: done
- `test_ns_submit_reads_the_id_from_stdout_only` covers 3 stub orders × PYTHONUNBUFFERED=1 and unset (6 cases):
  - the stub orders are id-first, notice-first, and intake-style print with no flush;
  - a control assertion shows that the merged stream ends with the notice in the id-first case and in the print+unbuffered case, so the old parsing would have failed.
- `test_ns_submit_refusal_and_non_numeric_stdout` covers 2 cases.
- `test_ac7_git_cross_check` covers 4 cases with a real git repo and worktree: agree, stat differs, head differs, no worktree.
- `test_acceptance_reads_the_reports_structured_lines` checks that the report-format strings AC5/AC7 parse still exist in morning.py.
- `test_clone_root_is_writable_for_the_daemon_only` and `test_owner_checklist_step7_registers_and_checks_the_clone`.

### NITs
- **N1: done.** `build-sandbox-image.sh` now says "not found under --source-dir" (header, dry-run line and die message). Its test is updated.
- **N3 ("tests passed" when the exit code is missing) and N5 (uncaught `--out` OSError): NOT done.** Both are in `jarvis_platform/report/morning.py` (`:596` and `:932-934`), which belongs to the platform fixer. Handed over below.
- run-acceptance `--help` range corrected to the new header (`2,40p`).

## Tests (from D:\jarvis-work\m1\fixhost\01-CORE-ENGINE, TMP/TEMP=D:\jarvis-work\m1\pt\fixhost)

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fixhost\bt-final tests/deploy_nightshift tests/test_deploy_runbook_sync.py tests/platform/deploy tests/platform/ambient/test_ambient_p3.py
-> 3 failed, 139 passed, 2 skipped (78 s)
```

- tests/deploy_nightshift plus tests/test_deploy_runbook_sync.py: all pass. One skip: the POSIX-only sample-path test on Windows.
- tests/test_wsl*: none at the top level. The only test_wsl file is `tests/platform/deploy/test_wsl_deploy_w8_w9.py`, which is included above.
- The 3 failures are all the old-ReadWritePaths pin in platform-fixer files:
  - `tests/platform/deploy/test_wsl_deploy_w8_w9.py::test_platform_unit_read_write_paths_match_the_runbook_stage9_block` (line 250-251);
  - `tests/platform/deploy/test_enforcement_check_fix.py::test_unit_serves_api_in_daemon_and_loads_platform_env_after_kernel_env` (line 152-153);
  - `tests/platform/ambient/test_ambient_p3.py::test_systemd_unit_hardening_keys` (line 105-106).

## Needed from the platform fixer (m1/fix-platform)
1. **Required, or the merged branch is red.** In the three tests above, append ` /srv/jarvis-repos` to the expected string, giving `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock /srv/jarvis-repos`. Optionally cite "Decision 44 change, COUNCIL-m1-hostfix-r1 B1" in a comment.
2. N3, `morning.py:596`: treat `returncode is None` as "exit code not recorded", not "tests passed".
3. N5, `morning.py:932-934`: catch the OSError from the `--out` write, print a message and return 64 or 1, not a traceback. Also consider refusing or noting `--out` together with `--verify`.
4. Nothing is needed for the approval CLI: `python -m jarvis_platform.workspace.approved_repos check <path>` exists and prints `approved: <path>` with exit 0.
5. If the platform fixer changes the report's first line, budget-record line or diff lines, `test_acceptance_reads_the_reports_structured_lines` fails on purpose. AC5 and AC7 in `run-acceptance.sh` would then need updating too.

## Notes
- All host scripts and units remain UNVERIFIED-ON-HOST. Only dry runs and the stubbed bash and git tests ran here.
- AC7's git cross-check assumes the task worktree still exists after the mission. It does: nothing in production calls `isolation.release`. If release is wired later, AC7 reports FAIL "no worktree ... on <branch>" rather than passing.
- When integrating F-093 R1, switch to the ruling's R1 variant: drop `/srv/jarvis/safety`, keep `/srv/jarvis-repos`. Re-copy the unit into Stage 9 and update the 4 exact-line assertions (1 mine, 3 platform).
