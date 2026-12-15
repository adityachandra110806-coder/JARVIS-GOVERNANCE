# RESULT r6 code: COUNCIL-b6r1-interlock-v2-r6, code and tests

Worktree `D:\jarvis-work\b6r1\final`, branch `b6r1/integration-final`. The runbook agent committed `a17defe`, then these two local commits followed. Nothing was pushed.

| Commit | Subject |
|---|---|
| `eba4271` | interlock r6: shared-parent layout for records and clean-exit (Council r6) |
| `0539fc0` | interlock r6: tests for the shared-parent layout and the r6 Linux-root gate |

`core/safety_binding.py` is byte-identical: `git diff aa265c2 HEAD` is empty and its LF SHA-256 is still `c6b29214...e874`. No `[P-LIST]` file changed. `jarvis-safety-maintenance` is unchanged and its LF SHA-256 still equals `HELPER_SHA256`.

## LF SHA-256 at HEAD (0539fc0), from the committed blobs

| File | LF SHA-256 | vs aa265c2 |
|---|---|---|
| `01-CORE-ENGINE/deploy/cp0708/jarvis-death-check` | `f36d94bc602bdfdc81b17a323250b5bbc9bacb1bf804e26d5d226866cce40bc2` | changed (SHA_DC) |
| `01-CORE-ENGINE/deploy/cp0708/jarvis-restart-block-check` | `0f81cfce98b24f10d9c6fb209b1b28cde362b169b3e829b07c4a7f0f0943c711` | identical (SHA_RBC) |
| `01-CORE-ENGINE/deploy/cp0708/jarvis-halt-alert@.service` | `df03f6b1fc25a91185dfab1aec32086109464417a83d0e5a64f9e14ced734782` | identical (SHA_ALERT) |
| `01-CORE-ENGINE/deploy/cp0708/10-cp0708-interlock.conf` | `6346f3daa43a44b53d1298048f755ef50639e2df58fefecad921366d486b747e` | changed (SHA_DROPIN) |
| `01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` | `e4023016a1cb49c024203ee226cd3bf8fb1be095997a7798ec4d8242cb1cbfbf` | changed (new enrollment pin) |
| `deploy/systemd/jarvis-platform.service` | `7845cad01c6197d4b12491c4b9a50a25d0004bd2f6a33da9cc521514e4dad1d5` | changed (runbook `SHA_UNIT`) |
| `01-CORE-ENGINE/core/interlock_marker.py` | `2a45f863fedddbde9c2d4ef468be9b4e85d0ce8db0e486e4f2de4ae689991461` | changed ([P-DIR]) |

These are candidate hashes. They are not reviewed pins. Fill `REVIEWED-INTERLOCK-SUMS.txt` and `SHA_UNIT` only from the independent review record.

## Per-file summary

- **jarvis-death-check**
  - New constants: `ILROOT=/var/lib/jarvis-interlock-v2` with policy (0,0,0755), `RECORD_DIR=ILROOT/records` and `MARKER_DIR=ILROOT/clean-exit`. `MARKER_PARENT` is removed.
  - `pinned_interlock(policy)` pins the parent with `pin_directory(ILROOT, mount_policy=policy)`. It requires exact root:root 0755 and exactly the children `{clean-exit, records}`.
  - `open_child()` opens a child relative to the parent fd. The open uses O_NOFOLLOW and `Directory.open`'s mount check. It also checks the child's mount_id against the parent, exact uid/gid/0700 and `refuse_posix_acl`.
  - `pinned_records()` builds `binding.Directory(RECORD_DIR, fd, parent.mount)` and keeps a `.interlock` reference to the parent. Because of this, the record pin rejects a separate child self-bind even when the generic walker would admit one.
  - `open_marker_dir(current, reader, records)` (same signature) opens `clean-exit` relative to the same pinned parent. It refuses a records directory that was not pinned under the interlock parent.
  - Unchanged: the claim rename between dirfds, both directory syncs, `validate_claim`, the manager-evidence path, the record, marker and incident schema versions (2/2/1) and the protocol.
  - `check_process_environment` now refuses any other `JARVIS_CLEAN_EXIT*` name in every mode. Where the marker is required, it needs the exact new value. When the environment is the live `os.environ`, it also refuses competing assignments, counted from `/proc/self/environ`.
- **10-cp0708-interlock.conf**: has exactly the two ruled lines and 3 comment lines. `Restart=no`, `OnFailure`, `After=` and the command order are kept.
- **deploy/systemd/jarvis-platform.service**: the ruled comment line is removed and the `ReadWritePaths` line is exactly as ruled. There is no other change. The runbook Stage 9 mirror (a17defe) matches: `test_deploy_runbook_sync` passes.
- **core/interlock_marker.py [P-DIR]**
  - `MARKER_DIR` is the new value and `LEGACY_MARKER_DIR` names the legacy path.
  - `marker_required` refuses an alias `JARVIS_CLEAN_EXIT*` name, even when the main setting is unset.
  - It also refuses the legacy value (named in the error), any other value, and, for the live environment, competing execve assignments.
  - Unset with no alias still means no interlock.
- **jarvis-safety-enroll (C8(d) only)**
  - `INTERLOCK_FILES` gains the alert unit file, the new `records/last-invocation` and `/var/lib/jarvis-clean-exit`.
  - New `INTERLOCK_DIRS`: legacy record dir root 0700 must be empty; the parent root 0755 may hold only `clean-exit` and `records`; `records` root 0700 must be empty; `clean-exit` reader 0700 must be empty.
  - Each present directory gets a no-follow, fd-by-fd walk from `/`: exact owner/group/mode, the same mount as its parent directory, no POSIX ACL, and no unexpected entry. Any failure is a finding.
  - Absent directories are skipped. The check runs at every existing C8 call site through `_writer_inventory`.
  - `HELPER_SHA256` and the kernel pins are unchanged. `errno` was added to the imports (stdlib).
- **deploy/cp0708/README.md**: new layout table rows, the r6 rationale, the marker-setting rule and the C8(d) note.
- **Tests**
  - `test_cp0708_interlock_v2_linux.py`:
    - The L marker and claim fixtures now use `jarvis-interlock-v2/{clean-exit,records}`.
    - `t19` adds an assertion on the merged five write paths and the marker environment.
    - The LR-1 custody fixture uses the shared parent and the candidate's own `pinned_records`.
    - LR-2 (the aa265c2 fix) and LR-3 are unchanged.
  - `test_cp0708_interlock_v2.py`: the drop-in exact lines, r6 unit/drop-in write-path test, layout constants, the parent-pin requirement, and marker-setting exactness (legacy, alias, competing) for both the helper and the module. The `Ilk` harness uses the r6 tree.
  - `test_cp0708_enroll.py`: the D-T27 fixture uses the r6 layout, `DEATH_CHECK_LF_SHA256` is re-pinned, and there are 6 new C8(d) B0 cases (each runs for prepare and commit).
  - `test_interlock_clean_exit.py`: new `MARKER_DIR`, plus legacy and alias refusal cases.
  - Six unit-of-record `ReadWritePaths` assertions (runbook_sync x2, wsl_w8_w9, nightshift, enforcement_check_fix, ambient_p3) now use the r6 line. Each also asserts that the legacy directory is absent.
  - `test_cp0708_interlock_v2_integration.py`:
    - The r2 `PIN_PROBE` now uses the candidate's `pinned_records` and `open_marker_dir`, and asserts the record mount equals the parent mount.
    - The literal OnFailure row reads `records/`.
    - New gated r6 cases (see below).

## r3 inventory

The judge's inventory (`il_lnodes.py inventory`) matched a Windows `pytest --collect-only tests/test_cp0708_interlock_v2_linux.py -k "not test_lr_"` exactly: 19 nodes and no diff. The file has 10 `def test_l_` names, and `-k test_lr_` selects exactly 3 nodes (lr_2, lr_3, lr_1).

## New Council r6 Linux-root gate (`tests/test_cp0708_interlock_v2_integration.py`)

- **Gate**: module gate (root, Linux, `JARVIS_INTERLOCK_INTEGRATION=1`) plus `JARVIS_INTERLOCK_R6=1`. Select with `-k test_r6_`.
- **Kit impact**: the r2 D-IL-INTEGRATION run must now add `-k 'not test_r6_'`. Otherwise 3 SKIPPED r6 nodes appear in its output.
- **`test_r6_platform_namespace_admission_and_clean_exit`**:
  - The transient unit gets the reviewed base [Service] settings plus the drop-in's `Environment`/`ReadWritePaths`, minus commands and restart. It runs `User/Group=jarvis` with the kit probe main (`probe_daemon.py --mode-file /run/b6r1-probe-mode`).
  - Commands: `+credprobe pre`, `+ADMIT`, `+POSTSTOP --post-stop`, `+credprobe post`.
  - It compares about 40 effective namespace properties between the transient unit and the installed `jarvis-platform.service`. The installed fragment must have the reviewed bytes and exactly the five write paths, with no mount override on the interlock or legacy trees.
  - It checks the privileged flags in `ExecStartPreEx`/`ExecStopPostEx`.
  - Requirement 1: host custody, exact RELEASED bytes, empty `clean-exit`, same host mount IDs, and verified real HALT/RB. For the actual main: credentials from `/proc/PID/status`, mount IDs from `/proc/PID/root`, and an `os.setns` child with the main's exact uid/gid/groups that gets EACCES creating in the parent and listing or traversing `records`.
  - Requirement 2: the ADMITTED and admit TERMINAL lines, the fixture's initial and final observations, and exact PENDING bytes read independently.
  - Requirement 3: a fanotify `FAN_OPEN_PERM` watch on `records/` holds the post-stop's open of `claim-<inv>-*`. During the hold the test checks that the event fd and the lstat of the claim both equal the marker inode observed while the main was held by `--hold-file`. It also checks that the marker has gone from `clean-exit` and that the `last-invocation` inode is still the PENDING one, i.e. the check happens before CLEAN publication. After that come the CLEAN line with the marker digest, CLEAN bytes, the post-credprobe `success/exited/0`, an empty marker dir, no claim/incident/TRIP/CHECK-ERROR, and unchanged real flags.
- **`test_r6_negative_child_bind_is_refused_before_the_record_transition[records|clean-exit]`**:
  - Uses the same platform settings plus `BindPaths=<child>`, with a `+` probe that runs the installed candidate's `pinned_records`/`open_marker_dir`.
  - Requires the child mnt_id to differ from the parent's while `st_dev` is equal, a refusal with the exact detail text, and record bytes, inode and both listings unchanged. No admission runs, no incident opens, no TRIP.

## Test results (Windows, `python -m pytest -q` from 01-CORE-ENGINE, `--basetemp D:\jarvis-work\b6r1\r6code\pt`)

**Final run at 0539fc0.** One invocation covered 14 files: `test_cp0708_interlock_v2.py`, `_linux.py`, `_integration.py`, `test_cp0708_enroll.py`, `test_cp0708_enroll_linux.py`, `platform/daemon/test_interlock_clean_exit.py`, `test_deploy_runbook_sync.py`, `platform/deploy/test_wsl_deploy_w8_w9.py`, `deploy_nightshift/test_nightshift_host_scripts.py`, `platform/deploy/test_enforcement_check_fix.py`, `platform/ambient/test_ambient_p3.py`, `test_fable_periph_scope_guard.py`, `platform/test_b6_test_binding_scope.py` and `test_review_regressions.py`.

- **Result**: 868 passed, 35 skipped (the Linux, LR and integration files on Windows), 4 xfailed, 4 errors.
- **The 4 errors are not from r6.** They are in `test_enforcement_check_fix.py::test_real_*` / `test_enforcement_check_cli_runs_the_real_kernel`, all `fixture 'b6_binding' not found`.
  - **Corrected after review (N5):** they come from running test files from several directories in one invocation. They are not tied to `platform/test_b6_test_binding_scope.py`: the reviewer got the same errors without that file. `tests/platform/conftest.py`, which defines `b6_binding`, is unchanged.
  - The same errors occur on a clean aa265c2 worktree (checked, then removed).
  - Run alone at HEAD, `test_enforcement_check_fix.py` gives 11 passed.
- **Earlier r6 run**: the interlock, enroll and clean-exit set alone gave 410 passed, 31 skipped, 0 failed.
- **Runbook Stage 9 mirror** (`test_deploy_runbook_sync.py`, with the runbook at a17defe): passes, including both unit-of-record tests on the r6 line.
- **Not run here**: the Linux L/LR and r6 Linux-root cases. They skip on Windows and need the VM. The integration file parses, and its r6 nodes collect.

## Not settled / for the caller

1. **Transient derivatives (kit work).** The test only defines their interface (`JARVIS_INTERLOCK_R6_{UNIT,ADMIT,ADMIT_SHA256,POSTSTOP,POSTSTOP_SHA256}`) and checks custody, the pinned SHA and that each names the unit. They have to be built, reviewed and pinned.
   - The candidate binds `manager_identity(UNIT, ...)` to the cgroup leaf `jarvis-platform.service`, so a transient unit needs an adapted identity in both the admission and post-stop paths.
   - The adaptation must keep `UNIT` (the record and marker unit field) as `jarvis-platform.service`. If it does not, the RELEASED record and the daemon's marker will not match.
   - The post-stop derivative also cannot run from a non-`SELF` path as `__main__` unless it loads the way the fixture does.
   - The admission derivative's effective-command check must target the transient unit.
2. **C8(d) extension is wider than the old code.** It now also requires no-follow absence of `/etc/systemd/system/jarvis-halt-alert@.service`, as the ruling's C8(d) text says. The aa265c2 code did not check that file.
3. **Alias refusal is new.** It applies in the modes that call `check_process_environment`: admission, post-stop, alert and `--replay`. **Corrected (N5, Council r7 item 2):** `--status` does not call it and does NOT refuse aliases. An operator shell with any `JARVIS_CLEAN_EXIT*` variable set gets CHECK_ERROR on `--replay` only.
4. **The negative control stops short of full admission.** It exercises the candidate's own pins (the exact functions admission runs before the PENDING publish), not a full admission. A full admission would open a persistent incident in the live tree. Council may want that stated in the kit/contract text.
5. **Assumption about `+` commands.** Both live cases assume that systemd 255 `+` commands see the unit's bind mounts, as DIAG2 observed. If they do not, the negative control fails visibly (mount IDs equal) rather than passing.
6. **Line endings.** The working copy shows CRLF/LF mixed warnings (autocrlf). The committed blobs are LF; the table above was computed from the blobs.
7. **Credential emulation (review N2).** The cannot-write and cannot-traverse leg is a root process that joins the main's mount namespace and takes the main's exact uid, gid and groups. It is not the main process itself. The EACCES results are real DAC results, and the marker is published by the actual main.

## Review fixes (REVIEW-r6-code.md, PASS-WITH-FIXES): commit `59e9863`

Commit `59e9863` is on top of the runbook commits bb9f02b and 7ceaa89. No product bytes changed: death-check, drop-in, unit, enroll and interlock_marker have empty diffs, so the hash table above still holds. Only test files and `deploy/cp0708/README.md` changed.

- **F1**: direct `_interlock_dir_findings` tests (a)-(g) in `tests/test_cp0708_enroll.py`.
  - The cases are: a positive control, stray parent entry, file in records, symlinked child, wrong mode (child and parent), a separate leaf mount via a monkeypatched `_fd_mount_id`, and POSIX ACL in three forms (listed, getxattr present, EOPNOTSUPP).
  - They are gated to Linux, because they need O_DIRECTORY, dir_fd and fdinfo. They are not root-gated, since the owner is a parameter, so they run on any Linux. They are skipped on Windows.
  - **They have NOT been run yet.** There is no Linux here: WSL fails with HCS_E_HYPERV_NOT_INSTALLED. They must run on the VM.
  - A platform-independent wiring test (passes on Windows) checks that each present directory is inspected once with its reviewed owner, mode and permitted entries, and that absent ones are skipped.
  - The C8(d) B0 cases now assert that the finding names the intended path. Where the run is root on Linux, they also assert the specific `unexpected entries` text.
- **F2**: watch errors are asserted on the success path.
- **N1**: the main-view comparison is now parent mnt_id vs `/var/lib` mnt_id, both read through `/proc/<pid>/root` (one namespace). The probes now also report `varlib`.
- **N4**: README now says the `+` helpers may have separate mount namespaces.
- **r7 item 3**: `r6_derivative` compares `lf_sha256`.
- **N5**: the corrections above.
- **Results**: `test_cp0708_enroll.py`, `_integration.py`, `test_cp0708_interlock_v2.py` and `_linux.py` (basetemp `D:\jarvis-work\b6r1\r6code\pt2`) gave 394 passed, 40 skipped, 0 failed. The r3 inventory still matches `il_lnodes.py` (19 nodes, no diff; 3 `test_lr_`).

