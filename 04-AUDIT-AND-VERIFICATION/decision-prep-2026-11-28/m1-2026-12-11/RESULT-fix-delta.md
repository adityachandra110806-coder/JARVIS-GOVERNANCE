# RESULT: fixes for REVIEW-M1-fixes-delta (branch m1/review-fixes)

- Fixer: Opus agent, 2026-12-11.
- Worktree: D:\jarvis-work\m1\revfix. The commit sits on top of 9a3908e.
- Input: D:\jarvis-work\m1\REVIEW-M1-fixes-delta.md (verdict PASS-WITH-FIXES, 0 BLOCKING).
- **Commit: `451ae27`**, on m1/review-fixes, local only. Nothing was pushed or merged, and master was not touched.
  - Trailer: "Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed)." plus Co-Authored-By.
- Files changed (4 files, +104 / -33):
  - `deploy/nightshift/run-acceptance.sh`
  - `01-CORE-ENGINE/jarvis_platform/daemon/intake.py`
  - `01-CORE-ENGINE/jarvis_platform/report/morning.py`
  - `01-CORE-ENGINE/tests/deploy_nightshift/test_nightshift_host_scripts.py`

## Items

### A. The released-path AC7 now checks the report's base commit (`run-acceptance.sh`, `report_diff_check`)

The new checks run after the branch-tip check and before the stat check. Every one of them uses `ns_as_jarvis git "${AC7_HARD[@]}" -C "$REPO"`.

1. **The base is a commit.** `cat-file -e "$base^{commit}"` must succeed.
2. **The base is an ancestor of the tip.** `merge-base --is-ancestor "$base" "$tip"` must succeed.
   - If check 1 or 2 fails, the result is FAIL: "base commit X is not an ancestor of the branch tip Y".
3. **The patch applies to the base.** This only runs when the patch is non-empty.
   - It runs as one `ns_as_jarvis bash -c`, the same pattern as the live path.
   - Inside it: `idx=$(mktemp -u)`, a trap that removes `$idx` and `$idx.lock`, `export GIT_INDEX_FILE`, then `git read-tree "$base"`, then `git apply --cached --check "$patch"`.
   - If it fails, the result is FAIL: "the saved patch ... does not apply to base ...".
4. **The message carries the committed-only shortstat.** `diff --no-ext-diff --no-textconv --no-color --shortstat "$base" "$tip"` goes into the success DIFF_MSG as "committed-only stat base..head: '...'".
   - The message also says: "The patch and the summary come from the same daemon capture; this checks consistency with the reported base and head, not an independent recomputation".
   - The same wording was applied to the header (lines 25-37), the function comment and the dry-run plan line.

### C. USAGE grammar

- `intake.py:39` and the comment at about :360 now read `report <id> [--out FILE | --verify [--report FILE]]`.
- I also applied the review's optional change to `report/morning.py`'s USAGE. The code there already refuses `--out` together with `--verify`, and `--report` without `--verify`.

### D. New AC7 test variants

| Variant | Expected result |
|---|---|
| `released-empty-agree` | The task changes nothing: tip = base, the patch is empty, the report says "diff stat: empty". Must give RC=0, the summary `'empty'`, and the committed-only stat `'empty'`. |
| `released-patch-symlink` | `7.patch` is a symlink to a valid patch. Must give RC=1, "is missing". |
| `released-wrong-base` (item A) | The report's base is an unrelated commit with the same tree, made with `git commit-tree`. Must give RC=1, "not an ancestor". |
| `released-patch-not-applicable` (item A) | The patch context is changed from `-1` to `-9`, so `apply --stat` still matches the report but the patch does not apply. Must give RC=1, "does not apply to base". The old code would have passed this case. |
| `released-bad-branch` (item E) | The branch is `jarvis/night/../7`. Must give RC=1, "unexpected branch name". |

- The positive released variants now also assert three things: "applies to that base", the committed-only stat, and the "not an independent recomputation" wording.
- **Limit: the symlink variant SKIPS on this Windows host.** Creating a symlink fails with WinError 1314 (privilege not held). It runs on Linux. It is still unproven by a run here.

### E. Hardening comment, branch check, data default

- **Hardening comment.** It now says the options are the *subset* of `hardened_git_args` that applies to AC7's local commands. It lists every `-c` option exactly. It names what is left out: GIT_CONFIG_NOSYSTEM, GIT_CEILING_DIRECTORIES, gpg.*program and core.sshCommand, none of which can run here.
- **Branch check.** The old regex `^jarvis/night/[A-Za-z0-9._-]+$` allowed `.`, so `..` got through. It is replaced with `[[ "$branch" =~ ^jarvis/night/[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ ]]`. That is BRANCH_PREFIX plus `isolation._TASK_ID`, and it is checked before the patch path is built.
- **Data default.** It is now `data="${JARVIS_DATA:-${JARVIS_HOME:-/srv/jarvis}/data}"`.

### F. Daemon suite

- It was run on Windows; the results are below.
- The Linux run (REVIEW-M1-fixes finding 2) is still open. It is not part of this task.

## Tests

- Setup: run from `D:\jarvis-work\m1\revfix\01-CORE-ENGINE`, with `TMP` and `TEMP` set to `D:\jarvis-work\m1\pt\revfix3`.
- Every command has the form `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\revfix3\bt-<label> <paths>`.

| Label | Paths | Result |
|---|---|---|
| ac7 | `tests/deploy_nightshift/test_nightshift_host_scripts.py -k ac7_git_cross_check` | 16 passed, 1 skipped (`released-patch-symlink`: no symlink privilege) |
| dns | `tests/deploy_nightshift tests/test_deploy_runbook_sync.py` | 98 passed, 2 skipped (POSIX /srv paths; the symlink variant) |
| daemon | `tests/platform/daemon` | **173 passed, 5 skipped** (POSIX process-group tests in `test_halt_watcher_wp05.py`) |
| ws | `tests/platform/workspace tests/platform/report` | 166 passed, 6 skipped (2 symlink-privilege, 4 POSIX ownership/mode) |

- There were no failures.
- `git diff --check` was clean.
- `run-acceptance.sh` still has no CR and no BOM.

## PR-body disclosure text for review item B (paste as is)

> **Behaviour change on Windows (REVIEW-M1-fixes NIT 5, disclosed per REVIEW-M1-fixes-delta finding B).** NIT 5 makes the S2 sandbox gate (`jarvis_platform/sandbox/__init__.py`) return UNVERIFIED whenever docker-group membership is anything other than a definite "not a member". On Windows there is no `grp` module, so `_in_docker_group` returns `None`. As a result, **on Windows docker-group membership cannot be determined, so tier-1 sandboxed test runs (`sandbox_test_run`) always refuse (UNVERIFIED)**. That includes a rootless Podman Machine. This is fail-safe and intended to stay that way: the Windows `docker-users` group is rootful-equivalent and is not checked. Linux behaviour is unchanged. A host with no `docker` group still gets `False`, so rootless Podman on Linux still verifies. The code is not relaxed. Any relaxation for Windows needs its own Council ruling. The same sentence belongs in the S2 Decision section.

(Optional, not done here: a one-line note after the S2 sentence in `deploy/sandbox/README.md`.)
