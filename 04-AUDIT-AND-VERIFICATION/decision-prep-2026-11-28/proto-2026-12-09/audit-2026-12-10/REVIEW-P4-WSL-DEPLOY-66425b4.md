# REVIEW-P4-WSL-DEPLOY-66425b4: independent review of `git diff 3c9dc1f 66425b4` (fix/p4-wsl-deploy)

Reviewer: Claude (Opus), independent read-only review, 2026-12-10. No edits, commits or pushes. WSL was not
started, nothing was downloaded, no bcdedit or feature change. The builder's note P4-WSL-DEPLOY-1210.md was read
only after this review's own findings were formed.

References used: owner Decisions 13, 20, 28 and 34 (OWNER-DECISIONS-2026-12-10.md); WSL2-KERNEL-DESIGN-1210.md
sections 2-4; #83 runbook `fix/b6-rebase-1210:02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` (Stage 2 lines
64-229, Stage 3 lines 240-345, Stage 4 lines 389-402, Stage 9 unit lines 805-843); B6 code
`fix/b6-rebase-1210:01-CORE-ENGINE/core/safety_binding.py`.

## Verdict: PASS-WITH-NITS

Nothing here weakens a safety gate, enrolls B6, or contradicts what `safety_binding.py` checks. Every new check
fails closed. Owners and modes match the runbook table and the B6 checks exactly. The unit's `ReadWritePaths` is
byte-identical to the runbook unit, and the `ExecStartPre` HALT refusal is unchanged. The app hint is honest and
XSS-safe. The committed blobs are LF with no BOM. The findings below are hardening and accuracy items. F1-F3 are
worth fixing before the owner runs the bootstrap on the laptop. None blocks the draft PR.

## Evidence run

- Detached scratch worktree `D:\jarvis-work\scratch\rev-66425b4` at 66425b4, basetemp outside it; removed afterwards.
  The branch worktree `D:\jarvis-work\p4\wsldeploy` was not modified (`git status --short`: 0 entries).
- From `01-CORE-ENGINE`: `python -m pytest -q tests/platform/deploy tests/platform/ambient/test_ambient_p3.py
  tests/test_deploy_runbook_sync.py`: **56 passed, 1 skipped, 3 xfailed**.
  - Skip: `test_bootstrap_bash_syntax` (Windows, by design).
  - The 3 xfails are pre-existing `test_deploy_runbook_sync.py` cases: "needs #83 runbook (Decision 24)".
  - The node-based phone test and the PowerShell token and setup tests ran. node is on PATH, and setup-wsl returned
    exit 2 here because no hypervisor is running.
- `bash -n deploy/wsl/bootstrap-in-wsl.sh` with Git for Windows' bash (`C:\Program Files\Git\bin\bash.exe`, MSYS
  5.2.37, not WSL): exit 0.
- Committed bytes (`git show 66425b4:<path>`): bootstrap-in-wsl.sh, wsl.conf.template, jarvis-platform.service,
  setup-wsl.ps1, copy-api-token.ps1, README.md, .gitattributes, app.js and api.ts all have 0 CR, no BOM and 0
  non-ASCII bytes. `git check-attr`: `.sh`, `.template` and `.service` are `text eol=lf`.
- Read-only host facts:
  - `Win32_ComputerSystem.HypervisorPresent` = False.
  - HKCU Lxss lists `jarvis-f090-test`, `Ubuntu-24.04`, `Ubuntu` and `jarvis-f107-proof`, all v2 on `D:\wsl\...`.
    BasePath has no `\\?\` prefix, so the location comparison works.

## Check-by-check

1. **bootstrap-in-wsl.sh as root**
   - Runs under `set -euo pipefail` (l.15) and refuses to run as root (l.24).
   - Every `$(...)` used inside `[[ ]]` or `test` fails closed: empty output never equals the expected value.
   - Quoting is consistent. `$me` is regex-checked before it goes into `sed`.
   - Owners and modes match runbook Stage 2 l.148-177 and table l.72-86:
     - `/etc/jarvis` is root:root 755.
     - `/srv` and `/srv/jarvis` are root:root 0755.
     - data and backups are jarvis:jarvis 0750.
     - The store is root:jarvis 1770. This is what `pin_directory` requires: `safety_binding.py:391`,
       `st_gid == writable_group and mode == 0o1770`.
     - HALT is root:root 0644 with a single link, matching `verified_flag`/`check_file` at `safety_binding.py:498`
       and `:310-312` (`S_ISREG`, `st_nlink == 1`, `(0,0,0o644)`). It is created with touch, chown and chmod, never
       `ln -s` (Decision 13).
     - `/var/lib/jarvis-interlock` is root:root 0700, matching the `private=True` rule at `safety_binding.py:394`
       (`st_gid == 0 and mode == 0o700`).
   - The mount checks (`findmnt --target` = `/`, plus `st_dev` = device of `/`) are the runbook's l.187-190 check
     plus a device check, so they are stricter.
   - The ACL check is copied from runbook l.193-208: only ENODATA counts as "no ACL", and EOPNOTSUPP refuses.
   - No enrollment: no manifest, safety DB, witness, RESTART_BLOCK or systemctl in the code lines (test-pinned).
   - No world-writable result is created.
   - Re-runs: they re-assert the exact modes, re-create HALT if an operator removed it (stricter), skip an existing
     app, and leave existing env files alone. Two exceptions: `/etc/wsl.conf` is overwritten (F9), and the
     symlink race is covered in F3.
2. **setup-wsl.ps1**
   - No line executes bcdedit, dism, a feature change or a download. The `wsl.exe --install` command is printed as
     text only.
   - The only executing `wsl.exe` is `--import`. It is gated by `-Import`, an explicit `-ImageTar` that must exist
     as a file, no existing `ext4.vhdx`, and a `Read-Host` y/N prompt. Under `-NonInteractive` that prompt throws,
     so nothing runs.
   - Detection is read-only: CIM for the hypervisor, the HKCU registry for distros, and WSL is not started.
   - The `Ubuntu*` names are refused. Other existing distros are not refused (F6).
3. **wsl.conf.template**
   - All keys and sections are valid for WSL 2.x: `[boot] systemd`, `[interop] enabled/appendWindowsPath`,
     `[automount] enabled`, `[user] default`.
   - The `wsl -u root` gap is disclosed in the header, the README, the setup output and the bootstrap's closing text.
4. **copy-api-token.ps1**
   - Raw stdout bytes go through validation and `WriteAllBytes`. No BOM, CR or LF is added, and the read-back
     check confirms it.
   - The token is never printed: stderr is swallowed, and error messages hold no content.
   - The `api_token` file name is enforced, consistent with `main.rs` `read_token`. The distro name is
     regex-checked before it goes into the argument string.
   - `wsl -u root` is used and disclosed.
   - The destination ACL is inherited, not set (F4).
5. **jarvis-platform.service**
   - l.40 `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety
     /var/lib/jarvis-interlock` is identical to runbook l.830.
   - `ExecStartPre` (l.21) is unchanged by the diff.
   - The two pinned tests changed only that string, and the new test compares it against the in-tree runbook-mirror
     unit. This is honest.
6. **W9 hint**
   - HALTED is shown only when the daemon reports `halted=true`. A network error yields "DAEMON NOT RUNNING" plus
     the hint.
   - The text is rendered via React JSX text and a `title` attribute (desktop) and via `textContent` (phone). No
     innerHTML, so no XSS.
   - Desktop state is cleared on unreachable, and phone state, notices and approvals are cleared. Leftover stale
     state is covered in F7.
7. **Encoding**: LF, no BOM (see Evidence).

## Findings

**F1 (Low-Medium): the `sudo -l -U jarvis` review gate is printed but not enforced.**
- File: `deploy/wsl/bootstrap-in-wsl.sh:52-53`.
- Scenario: runbook l.139-143 makes `sudo -l -U jarvis` a manual review gate before the layout block ("Reject
  incompatible grants or an inconclusive/error result"). The script prints the output with `|| true` and continues
  straight into the privileged layout and app install. The only YES prompt came earlier (l.29), before the output
  existed. A host-wide sudoers rule that gives jarvis root (for example a `%sudo`-style rule that matches, or a
  leftover drop-in in a re-used image) would make the root-owned HALT decoration, and the script would not pause.
- Fix: after printing, ask a second prompt: "Type YES if no sudo grant above applies to jarvis". Optionally also
  STOP automatically if the output contains `may run the following commands`.

**F2 (Low-Medium): the env files and wsl.conf come from the checkout's working tree, not from the reviewed
COMMIT. On a Windows checkout the env template is CRLF.**
- File: `bootstrap-in-wsl.sh:135-146, 199-204` (compare `:160-166`, where the app comes from `git archive "$FULL"`).
- Scenario: the app is pinned to `$COMMIT`, but `jarvis.env`, `jarvis-platform.env` and `wsl.conf` are read from
  whatever files sit in `$APP_SRC`: uncommitted edits, or a different checked-out commit. Also,
  `01-CORE-ENGINE/deploy/env/jarvis.env.template` has no `eol=lf` attribute, and this host has
  `core.autocrlf=true` (system gitconfig). The checkout here has 30 CRs in that file. If the owner copies a Windows
  working tree into the distro (instead of the git bundle the design asks for), `/etc/jarvis/jarvis.env` is
  installed with CRLF. systemd tolerates `\r`, but any shell that sources the file gets `\r` in the values.
- Fix: install all three from the commit, for example
  `git -C "$APP_SRC" show "$FULL:01-CORE-ENGINE/deploy/env/jarvis.env.template" > "$tmp"` and then
  `sudo install ... "$tmp"`. Also refuse a template containing `\r`. Optionally add an `eol=lf` attribute for
  `01-CORE-ENGINE/deploy/env/*.template`.

**F3 (Low): the symlink check on HALT can race with the HALT write, and touch, chown and chmod all follow a
symlink.**
- File: `bootstrap-in-wsl.sh:57-59` (check), `:61-63` (directory locked to root 755), `:79-81` (touch, chown,
  chmod without `-h`).
- Scenario: if `/etc/jarvis` already exists and is writable by a non-root account, that account can plant
  `HALT -> /etc/shadow` after the l.57 check and before l.63 makes the directory root:root 755. Then l.79-81 touch
  the target, `chown root:root` it and `chmod 0644` it, which makes /etc/shadow world-readable. The l.85 stat check
  then STOPs, but only after the damage. On a fresh distro only root can write `/etc`, so this is theoretical. It
  becomes real only with a pre-existing, mis-owned `/etc/jarvis`, which is exactly the "never trust an old tree"
  case runbook l.102-108 warns about.
- Fix: repeat `[ -L /etc/jarvis/HALT ] && die ...` immediately before l.79, after l.63 has locked the directory.
  Use `chown -h` (it does not hurt the regular-file case). Decision 13 and the test both forbid `install(1)` for
  HALT, so keep touch.

**F4 (Low): the token copy's destination ACL is inherited, not set or checked.**
- File: `deploy/wsl/copy-api-token.ps1:23, 64-66`.
- Scenario: the default `%LOCALAPPDATA%\JARVIS\api_token` inherits the user, SYSTEM and Administrators ACL, so other
  standard local users cannot read it. That default is fine. But `-Destination` accepts any path whose leaf is
  `api_token`. Under `C:\ProgramData\...` or `C:\Users\Public\...` the file inherits `BUILTIN\Users` read access,
  so other local accounts can read the API token. `WriteAllBytes` also writes through an existing file, keeping
  that file's ACL, or through a reparse point at that path.
- Fix: after writing, set a protected ACL with only the current user and SYSTEM (`icacls <file> /inheritance:r
  /grant:r "%USERNAME%:F" "SYSTEM:F"`, or `Set-Acl` with `SetAccessRuleProtection($true,$false)`). Or refuse
  destinations outside `$env:LOCALAPPDATA`/`$env:USERPROFILE`. Optionally refuse an existing destination that is a
  reparse point.

**F5 (Low): the B6-walked ancestors `/etc` and `/var`, `/var/lib` are not fully verified, and the interlock
directory gets no mount or ACL check.**
- File: `bootstrap-in-wsl.sh:65-68` (owner and mode check covers only `/ /srv /srv/jarvis`), `:93`, `:100` (no
  `/var /var/lib /var/lib/jarvis-interlock`).
- Scenario: `pin_directory` (`safety_binding.py:383-395`) walks `/etc`, and per cp0708 the helpers' record
  directory walks `/var/lib/jarvis-interlock`. On each component it requires uid 0, `mode & 0o022 == 0`, no ACL and
  the root mount. The script prints "ok: layout ..." without checking `/etc` owner or mode, or anything on the
  `/var` chain. A non-standard image would pass the bootstrap and then halt later with a terse B6 reason, which is
  what design G2c wanted to avoid.
- Fix: add `/etc` to the l.65 owner/mode loop. Add `/var /var/lib /var/lib/jarvis-interlock` to the findmnt and
  `st_dev` loop and to the ACL argument list, and `/var /var/lib` to the l.57 symlink list.

**F6 (Low): setup-wsl only refuses the `Ubuntu*` names. Other existing distros with history are accepted.**
- File: `deploy/wsl/setup-wsl.ps1:63-70, 88-94`.
- Scenario: `-Distro jarvis-f107-proof` or `-Distro jarvis-f090-test` (both registered on this laptop with earlier
  test history, design section 2.2 item 8) produces only a WARNING and then "ok: ... is registered". That breaks the
  W3 fresh-install rule, which the refusal list is meant to enforce.
- Fix: refuse any registered distro whose name is not `jarvis-kernel` unless an explicit `-AllowOtherDistro` switch
  is given. Or refuse every name other than `jarvis-kernel`, since W3 fixes the name.

**F7 (Low): the desktop app keeps stale approvals, and `down` can stick after an HTTP error.**
- File: `apps/desktop/src/App.tsx:26-35`.
- Scenario 1: on `DaemonUnreachable` the state is cleared, but `approvals` keeps its last list, with action buttons,
  while the pill says DAEMON NOT RUNNING. Clicking fails, but it shows stale data.
- Scenario 2: after one network error, a later HTTP error (for example 401 or 503 while the daemon starts) leaves
  `down=true` and `state=null`, so the pill still says "DAEMON NOT RUNNING" although the daemon answered.
- Fix: `setApprovals([])` on unreachable. In the catch, call `setDown(e instanceof DaemonUnreachable)`, which also
  clears it for an ApiError.

**F8 (Low): the venv is weaker than runbook Stage 4.**
- File: `bootstrap-in-wsl.sh:188-191`.
- Scenario: runbook l.392-401 uses `sudo -H ... python3 -I`, installs `pytest pytest-cov` and
  `capabilities/requirements.txt` (mandatory for the hermetic baseline), and then normalizes the venv
  (`chown -hR root:root`, dirs 0755, files `u=rwX,go=rX`). The script does none of these. Ownership is root anyway,
  so this is not a jarvis-write exposure. But the Stage 8 baseline cannot run from this venv, and the modes rely on
  sudo's umask.
- Fix: mirror the Stage 4 block (`-H`, `-I`, the normalization pass). Either install pytest and capabilities
  requirements too, or state that the venv is daemon-only and that Stage 4/8 still apply.

**F9 (Nit): re-runs overwrite `/etc/wsl.conf`, and only the first differing original is backed up.**
- File: `bootstrap-in-wsl.sh:205-208`.
- Scenario: extra hardening the owner adds later (for example `[boot] protectBinfmt=true` or a `[network]` key) is
  silently dropped on a re-run, because `.pre-jarvis` already exists. The brief asks that a re-run never weaken a
  stricter existing state.
- Fix: if `/etc/wsl.conf` differs from the rendered template and `.pre-jarvis` already exists, show the diff and
  ask before replacing, or STOP.

**F10 (Nit): the Stage 3 copy differs slightly from the runbook.**
- File: `bootstrap-in-wsl.sh:168-180`.
- Differences:
  - The receipt is written in place (`tee` to the final path), not through a pending temp file plus `mv -T`
    (runbook l.339-344).
  - There is no positive `sudo -u jarvis test -w "$APP/workspace"` check (runbook l.333).
  - The tree is moved into place before chown and chmod. Exposure is nil: everything is root:root and jarvis is not
    in group root. Normalizing in `$STAGE` before the `mv` would still publish only a correct tree.
- Fix: align with runbook l.333 and l.339-344.

**F11 (Nit): copy-api-token reads stdout to EOF before it reads stderr.**
- File: `copy-api-token.ps1:51-52`.
- Scenario: if `wsl.exe` wrote more than the pipe buffer (about 4 KiB) to stderr before closing stdout, both
  processes would block. This is unlikely with `cat`.
- Fix: read stderr asynchronously (`$p.StandardError.ReadToEndAsync()` before the `CopyTo`).

**F12 (Nit): two citations are inaccurate on this branch.**
- (a) `bootstrap-in-wsl.sh:72` (and the builder note) cite `deploy/cp0708/README.md` for the interlock directory
  mode, but no cp0708 README exists in the 66425b4 tree. It exists on `fix/b6-rebase-1210` (B6) and becomes valid
  only after that merges.
- (b) The ACL comment at l.97-99 says "Same method as core/safety_binding.py refuse_posix_acl". B6 first calls
  `listxattr` and refuses on a listing error (`safety_binding.py:85-90`), then `getxattr`. The script, like the
  runbook, uses `getxattr` only. The result is equivalent for ACL presence, but the comment should say "same as the
  runbook block".

**F13 (Info, not a defect of this diff):**
- The hint "check HALT on the host" will also appear when the WSL VM has idled out (design G7, deferred as W10) or
  when localhost forwarding fails. The text's "cannot tell why" covers this honestly.
- `HypervisorPresent = True` does not prove Virtual Machine Platform is enabled. A later `--import` would fail
  visibly. A CIM failure returns False and prints the boot-entry advice, which fails safe.
- G4 (enforcement-check halt line) remains open, as the builder states.
- Decision 28 (no LAN until HTTPS): nothing in this diff opens a LAN listener. The app still targets 127.0.0.1.

## Summary for the caller

Verdict PASS-WITH-NITS:
- F1 (sudo review gate not enforced) and F2 (env and wsl.conf from the working tree, not the commit; CRLF risk):
  Low-Medium.
- F3 (HALT symlink race, theoretical on a fresh distro) and F4-F8: Low.
- F9-F12: Nits.
- Tests: 56 passed, 1 skipped, 3 pre-existing xfails. Git-bash syntax check OK. Encoding clean.
