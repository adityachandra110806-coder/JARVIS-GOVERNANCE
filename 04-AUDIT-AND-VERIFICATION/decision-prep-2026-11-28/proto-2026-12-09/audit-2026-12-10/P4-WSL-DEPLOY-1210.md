# P4-WSL-DEPLOY-1210: WSL2 deploy gaps W8 + W9 (owner Decision 34)

Branch `fix/p4-wsl-deploy` (worktree `D:\jarvis-work\p4\wsldeploy`), base `3c9dc1f`, commit **`66425b4`**.
Not pushed. Not merged. Master untouched. No kernel code changed (`01-CORE-ENGINE/core`, `security`,
`infrastructure`: 0 files). No Windows feature was enabled, WSL was not started, no distro created,
nothing downloaded. Prepared by Claude (Opus). Second-person check: pending (Javed). Independent review
still needed (W8 says "with independent review; PR stays draft").

Sources: `WSL2-KERNEL-DESIGN-1210.md` (sections 1, 3, W2/W3/W4/W8/W9), `OWNER-DECISIONS-2026-12-10.md`
(Decisions 13, 20, 24, 28, 33, 34), #83 runbook `fix/b6-rebase-1210:02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`
(Stage 2 layout table and block, Stage 3, Stage 5b STOP, Stage 9 `ReadWritePaths`), `01-CORE-ENGINE/deploy/cp0708/README.md`
(`/var/lib/jarvis-interlock` = root:root 0700).

## Gap -> change (file:line at 66425b4) -> test

Tests are in `01-CORE-ENGINE/tests/platform/deploy/test_wsl_deploy_w8_w9.py` unless named otherwise.

| Gap | Change | Test |
|---|---|---|
| G1a: reused `Ubuntu-24.04` | `deploy/wsl/setup-wsl.ps1:14-15` default `jarvis-kernel` at `D:\wsl\jarvis-kernel`; `:64-70` warns on another name and REFUSES `Ubuntu`/`Ubuntu-24.04`/`Ubuntu-22.04` | `test_setup_wsl_targets_dedicated_distro_and_only_checks_by_default`, `test_setup_wsl_refuses_general_purpose_distro` (runs the script) |
| G1b: no hypervisor check | `setup-wsl.ps1:28-32` read-only `Win32_ComputerSystem.HypervisorPresent`; `:47-61` second-boot-entry explanation (W2) printed as text, script never runs `bcdedit`/`dism`; exit 2 when no hypervisor. Distro list read from the HKCU `Lxss` key (`:35-45`), so WSL is not started. No download ever: unregistered distro -> prints the `wsl --install --name --location` command for the owner; only change possible is `-Import -ImageTar <user path>` after a prompt (`:95-108`) | same two tests + `test_setup_wsl_check_only_runs_read_only` (ran here: exit 2, "No hypervisor is running", bcdedit text, "does NOT run") |
| G1c: no wsl.conf hardening | new `deploy/wsl/wsl.conf.template:12-25` `systemd=true`, `[interop] enabled=false`, `appendWindowsPath=false`, `[automount] enabled=false`, `[user] default=__DEFAULT_USER__`; header `:5-10` discloses the `wsl -u root` gap. `bootstrap-in-wsl.sh:199-213` installs it root:root 0644 with the running admin user (refuses root/jarvis), backs up a differing old file. `deploy/.gitattributes:9` `wsl/*.template text eol=lf` | `test_wsl_conf_template_parses_and_hardens` (configparser), `test_wsl_conf_template_is_lf_by_gitattributes`, `test_bootstrap_installs_wsl_conf_for_a_plain_admin_user` |
| G2a: no B6 store | `bootstrap-in-wsl.sh:71` `install -d -o root -g jarvis -m 1770 /srv/jarvis/safety` | `test_bootstrap_creates_b6_layout_with_runbook_owners_and_modes` |
| G2b: HALT mode / stat checks | `:79-81` touch + chown root:root + chmod 0644 (never `ln -s`/`install`, Decision 13); `:57-59` STOP if any of `/etc /etc/jarvis /etc/jarvis/HALT /srv /srv/jarvis /srv/jarvis/safety /var/lib/jarvis-interlock` is a symlink; `:84-90` exact runbook `stat` checks (HALT `root:root 644 1 regular`, store `root:jarvis 1770`, interlock `root:root 700`, `/etc/jarvis` `root:root 755`) | same test + `test_bootstrap_read_only_checks_fail_loudly` |
| G2c: no mount / ACL check | `:92-96` `findmnt --target` = `/` AND `stat %d` = device of `/` for `/etc /etc/jarvis /srv /srv/jarvis /srv/jarvis/safety`; `:100-115` POSIX ACL check with `os.getxattr` (only ENODATA = no ACL, as `core/safety_binding.py` and the runbook; stricter than getfacl, which is why getfacl is not used) | `test_bootstrap_read_only_checks_fail_loudly` |
| G2d: no account checks | `:42-52` runbook block: uid != 0, uid <= SYS_UID_MAX, gid != 0, home, nologin, own primary group only, `passwd -S` = L; prints `sudo -l -U jarvis` as the manual review gate | same test |
| G2e: no app copy | `:156-185` first install only: `git archive <commit> 01-CORE-ENGINE` -> staging -> `/srv/jarvis/app`, all root-owned (dirs 0755, files u=rwX,go=rX), `workspace/` jarvis 0750, `/srv/jarvis/app.source-commit` receipt; skips if `/srv/jarvis/app` exists (redeploy = runbook Stage 3 swap) | `test_bootstrap_copies_app_root_owned_with_jarvis_workspace` |
| G2g: no PID-1 check / interlock dir | `:74` `install -d -o root -g root -m 0700 /var/lib/jarvis-interlock`; `:216-222` warns loudly if PID 1 is not systemd or WSLInterop is still registered (both expected before `wsl --shutdown`) | layout test + wsl.conf test |
| G2h: "Stages 1-5" text, Stage 5b | header `:1-14` and end `:225-232`: no Stage 5b enrollment (Decision 20); "the kernel stays halted ... until a reviewed enrollment command exists"; script never writes the manifest, safety DB, witness or RESTART_BLOCK and runs no systemctl | `test_bootstrap_does_not_enroll_b6_and_says_so` |
| G3: unit `ReadWritePaths` | `deploy/systemd/jarvis-platform.service:40` adds `/srv/jarvis/safety /var/lib/jarvis-interlock` (identical to the runbook unit `01-CORE-ENGINE/deploy/systemd/jarvis.service`); comment `:35-39`. `ExecStartPre` HALT refusal unchanged. **Intended pin change**: `tests/platform/ambient/test_ambient_p3.py:104-106`, `tests/platform/deploy/test_enforcement_check_fix.py:146-147` | `test_platform_unit_read_write_paths_match_the_runbook_unit`, `test_platform_unit_keeps_the_exec_start_pre_halt_refusal` + the two updated pins |
| G5: token handoff | new `deploy/wsl/copy-api-token.ps1`: reads `wsl.exe -d jarvis-kernel -u root -- cat /srv/jarvis/data/api_token` as raw stdout bytes (`:41-56`, no console decoding), validates 32-128 token chars and the `api_token` file name, writes with `[IO.File]::WriteAllBytes` (`:66`), reads back (no BOM/CR/LF), never prints the token. `-SourceFile` for offline use/tests. Gap `wsl -u root` disclosed in the header. Documented in `deploy/wsl/README.md` and setup-wsl next steps | `test_token_helper_writes_raw_token_bytes` (3 sources incl. LF/CRLF -> exact bytes), `test_token_helper_refuses_non_token_source` (BOM, short, long, bad char, UTF-16), `test_token_helper_refuses_a_destination_the_app_would_not_read`, `test_token_helper_uses_raw_bytes_not_a_powershell_redirect` |
| G6 / W9: OFFLINE vs HALTED | `apps/desktop/src/api.ts:31-40` `DAEMON_DOWN_HINT` + `DaemonUnreachable`; `:61-71` a fetch with no HTTP response throws it. `apps/desktop/src/App.tsx:26-38` sets `down`, clears stale state; `:62-66` pill shows `DAEMON NOT RUNNING` with the hint as tooltip, banner shows the hint; HALTED still only from the daemon's `halted=true`. `apps/phone/app.js:6-16` same hint text; `:29-34` clears stale state/notices/approvals. Unit's `ExecStartPre` refusal kept | `test_desktop_app_shows_daemon_down_hint_not_a_fake_halted` (source), `test_phone_app_has_the_same_hint`, `test_phone_app_shows_hint_when_the_api_is_unreachable` (runs app.js in node with fetch rejecting) |

Hint text (both apps): "daemon not running: check HALT on the host (the service refuses to start while /etc/jarvis/HALT exists; the app cannot reach the API, so it cannot tell why)".

## Not done here (outside this brief)

- **G4** (enforcement check: separate halt-enforcement line + `safety binding verified` line): part of W8 in the
  design, not in this task's fix list. Still open.
- G2f (unpinned requirements, network), G7 (keep-alive, W10 DEFER), G8 (runbook WSL stage, W13 DEFER), G9 (Windows-only
  tools, W12 DEFER).
- Desktop TypeScript is not type-checked (no `node_modules`; nothing downloaded) and the Tauri app is still NOT COMPILED.
  The desktop hint is checked by source tests only; the phone hint by a real node run.
- A CORS refusal also surfaces as a fetch network error, so it would show the same hint; the text says the app cannot tell why.

## Still needs a real WSL2 run (owner, after the hypervisor boot entry, W2/W3/W7)

1. `bash -n` and a real run of `bootstrap-in-wsl.sh` in a fresh `jarvis-kernel` distro (the bash syntax test is skipped on
   Windows on purpose: `bash` there may be WSL's `bash.exe`, which would start WSL). Not run anywhere yet.
2. W7 read-only B6 compatibility probe (design section 4 step 8): `read_mountinfo()` strict parse inside a transient unit
   with `ProtectSystem=strict` + `ReadWritePaths=/srv/jarvis/safety`, `mnt_id` of `/`, `/etc/jarvis`, the store, and the ACL
   check on the WSL kernel's ext4. The bootstrap's findmnt/st_dev/ACL checks are a first signal, not the probe.
3. That `wsl.conf` takes effect after `wsl --shutdown` (PID 1 = systemd, `/mnt` empty, `cmd.exe` not found), and that
   WSL's localhost forwarding reaches `127.0.0.1:8765` from Windows.
4. `copy-api-token.ps1` against a real distro (tested here only with `-SourceFile`) and the desktop app reading the copy.
5. Expected end state on the laptop: L1 (halted, binding unverified), by design.

## Counts

- New test file: 25 passed, 1 skipped (bash syntax, Windows) in `test_wsl_deploy_w8_w9.py`.
- `tests/platform` (from `01-CORE-ENGINE`, basetemp `D:\jarvis-work\scratch\wsldeploy-tmp\full`): **934 passed, 19 skipped,
  3 deselected, 0 failed** (baseline 909 + 25 new).
- Sim `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**.
- Encoding scan of the 13 touched files: no BOM, no invisible/non-ASCII characters. Committed blobs of
  `bootstrap-in-wsl.sh`, `wsl.conf.template`, `jarvis-platform.service`: 0 CR, no BOM. (Working-tree copies of `.tsx/.ts/.js/.py`
  are CRLF only because of `core.autocrlf=true`; the index is LF.)
- Diff: 13 files, +821 / -77.

## Review fixes (REVIEW-P4-WSL-DEPLOY-66425b4, PASS-WITH-NITS)

Applied in ONE new commit on `fix/p4-wsl-deploy` (no amend): **`d795003`** (8 files, +361 / -85). Line numbers are at that commit. Tests are in
`01-CORE-ENGINE/tests/platform/deploy/test_wsl_deploy_w8_w9.py` (now 33 tests).

| Finding | Change | Test |
|---|---|---|
| F1 sudo review gate not enforced | `bootstrap-in-wsl.sh:66-78`: `LC_ALL=C sudo -l -U jarvis` captured and printed; "may run the following commands" STOPs; anything but "is not allowed to run sudo" STOPs as inconclusive; then a second YES before any layout command | `test_bootstrap_sudo_review_gate_is_enforced` |
| F2 files from the working tree; CRLF | `:26-31` `from_commit` = `git show "$FULL:path"`, refuses CR and BOM; `:34-37` COMMIT resolved before the first YES; `:169-182` env files via `install_env` from the commit; `:247-250` wsl.conf from the commit. New `01-CORE-ENGINE/deploy/.gitattributes` `env/*.template text eol=lf` (root `deploy/.gitattributes` cannot cover a path under `01-CORE-ENGINE/`; the new file is outside the runbook-mirror dirs, so `test_no_unmirrored_files_in_deploy_dirs` still passes; the index blob was already LF, unchanged) | `test_bootstrap_installs_files_from_the_reviewed_commit_and_refuses_cr` |
| F3 HALT symlink race | `:110-113` after `/etc/jarvis` is locked: re-check `root:root 755 directory` and `-L` on `/etc/jarvis` and HALT, right before touch; `:92,115` `chown -h`. Pinned line in `test_enforcement_check_fix.py:170-171` updated to `chown -h` (intended) | `test_bootstrap_rechecks_halt_path_after_locking_etc_jarvis`, layout test |
| F4 token-file ACL inherited | `copy-api-token.ps1:59-100`: new file created with a FileStream carrying a protected ACL (current user + SYSTEM, nothing inherited); an existing destination is removed first; reparse point or directory refused; ACL verified after writing | `test_token_helper_sets_a_private_acl_and_replaces_an_existing_file` (runs PowerShell, reads the ACL back) |
| F5 `/etc`, `/var` chain unchecked | `:82` symlink list adds `/var /var/lib`; `:86-89` `/ /etc /var /var/lib` uid 0 and no group/other write; `:95` `/etc` added to the exact `root:root 755` loop; `:127` and `:135` findmnt/st_dev and ACL checks add `/var /var/lib /var/lib/jarvis-interlock` | `test_bootstrap_read_only_checks_fail_loudly` |
| F6 other registered distros accepted | `setup-wsl.ps1:71-77`: any registered distro whose name is not exactly `jarvis-kernel` is REFUSED, before the hypervisor check (registry, read-only) | `test_setup_wsl_refuses_any_registered_distro_but_jarvis_kernel_source`, `test_setup_wsl_refuses_an_existing_non_dedicated_distro` (ran against a distro registered on this laptop) |
| F7 stale approvals; sticky `down` | `App.tsx:32-38`: `setDown(e instanceof DaemonUnreachable)` (an HTTP error clears it); approvals cleared when unreachable | desktop hint test (extended) |
| F8 venv weaker than Stage 4 | `:222-240`: `sudo -H python3 -I -m venv`, pip upgrade, `pytest pytest-cov`, `capabilities/requirements.txt`, jarvis_platform requirements, `chown -hR root:root` + mode normalization | `test_bootstrap_venv_follows_runbook_stage_4` |
| F9 wsl.conf overwritten | `:252-264`: differing file shown with `diff -u`, backed up as `/etc/wsl.conf.bak.<timestamp>`, replaced only on YES (else warning) | wsl.conf test (extended) |
| F10 Stage 3 details | `:199-216`: normalized in the staging dir before `mv -T`; workspace created in staging; `sudo -u jarvis test -w workspace`; receipt via `mktemp` + `mv -T` | app-copy test (extended) |
| F11 stderr read after stdout | `copy-api-token.ps1:50` `ReadToEndAsync()` started before the stdout copy | raw-bytes source test (extended) |
| F12 citations | `:102-104` cp0708 README named as on `fix/b6-rebase-1210` (#83); `:131-134` "same method as the runbook Stage 2 block" (B6 also lists xattrs first) | n/a |

README (`deploy/wsl/README.md`) updated for F1, F2, F4, F5, F6, F9.
Still not run: `bash` (it may be WSL here), any WSL command, any download. F13 (info) unchanged: G4 still open.

Counts after the review fixes: deploy subset (`tests/platform/deploy`, `test_ambient_p3.py`, `test_deploy_runbook_sync.py`)
63 passed, 1 skipped, 3 xfailed (pre-existing); `tests/platform` **941 passed, 19 skipped, 3 deselected, 0 failed**; sim `[SIMULATED] 41/41 PASS; safety 14/14`.
Encoding scan of the 8 committed files plus the re-normalized env template (its index blob is unchanged, so it is not in the commit): no BOM, no non-ASCII; `.sh`, `.template`, `.gitattributes`, `.md`,
`.ps1` and the env template are LF in the worktree.