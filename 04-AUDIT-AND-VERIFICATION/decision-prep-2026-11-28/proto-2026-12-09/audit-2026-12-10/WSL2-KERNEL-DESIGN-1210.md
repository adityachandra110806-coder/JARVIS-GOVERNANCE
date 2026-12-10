# WSL2-KERNEL-DESIGN-1210: running the JARVIS daemon and B6 safety kernel inside WSL2 on the laptop

**RECOMMENDATION ONLY. The owner decides. Nothing in this note was built, installed, enabled or run.**
This note was asked for by Owner Decision 33 (2026-12-10, `OWNER-DECISIONS-2026-12-10.md`): keep #83 (B6)
strictly fail-closed; on Aditya's Windows 11 Home laptop, run the daemon and safety kernel inside WSL2
Ubuntu, where B6 can verify its binding, and let the Windows apps talk to it.

Sources read (read-only):
- Branch `feat/p4-integrate` at `3c9dc1f`: `deploy/wsl/*`, `deploy/systemd/*`, `deploy/env/*`,
  `deploy/check/enforcement_check.py`, `01-CORE-ENGINE/deploy/{systemd,env}/*`,
  `01-CORE-ENGINE/jarvis_platform/__main__.py`, `.../api/server.py`, `.../daemon/daemon.py`,
  `.../tools/{computer,containment}.py`, `apps/desktop/*`, `apps/phone/*`.
- Branch `fix/b6-rebase-1210` at `9174a46`: `01-CORE-ENGINE/core/safety_binding.py`,
  `core/safety.py`, `core/bootstrap.py`, `01-CORE-ENGINE/deploy/cp0708/README.md`,
  `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` (Stages 2, 5, 5b, 6).
- `OS-SANDBOX-DESIGN-1210.md`, `../TRIAL2-1210.md`, `OWNER-DECISIONS-2026-12-10.md`.
- Read-only host commands run on the laptop today (no elevation): `wsl --version`, `wsl -l -v`,
  `systeminfo`, `Win32_DeviceGuard`, the HKCU `Lxss` registry key, `VBoxManage --version / list vms`.
- Memory record `project_b4_test_vm_2026_12_01.md` (why Hyper-V was turned off).

Labels used below: **[CODE]** = verified by reading the code/file at the stated commit and line.
**[HOST]** = verified by a read-only command on the laptop today. **[RECORD]** = from an earlier
session record, not re-checked today. **[INFERRED]** = my reasoning or general WSL/systemd knowledge,
not verified on this machine; each one needs a check on real hardware.

Important branch fact **[CODE]**: `feat/p4-integrate` does **not** contain B6 (`core/safety_binding.py`
is absent; `git merge-base --is-ancestor fix/b6-rebase-1210 feat/p4-integrate` = no). Everything below
about B6 behaviour assumes #83 is merged before #84 (Decision 24's merge order).

---

## 1. Target picture

```
 Windows 11 Home (Aditya's user session)                 WSL2 utility VM (Hyper-V platform)
 ------------------------------------------              -----------------------------------------
 Desktop app (Tauri)  --http://127.0.0.1:8765-->  [WSL localhost relay]  -->  distro "jarvis-kernel"
 Browser UI / phone page (http://127.0.0.1:8765/phone/)                         systemd (PID 1)
 (token file copied once into %LOCALAPPDATA%\JARVIS\api_token)                  jarvis-platform.service
                                                                                  User=jarvis
 NOT on Windows: no daemon, no kernel, no safety DB,                              python -m jarvis_platform daemon --api
 no HALT, no Python process of JARVIS                                             API bound 127.0.0.1:8765
                                                                                /etc/jarvis (root:root 755)
 Phone on Wi-Fi: NO access (Decision 28: LAN off until HTTPS)                    HALT, jarvis.env, safety-manifest.json
                                                                                /srv/jarvis/{app,venv} root-owned
                                                                                /srv/jarvis/safety root:jarvis 1770
                                                                                /srv/jarvis/{data,backups} jarvis 0750
```

**What runs in WSL2** (one dedicated distro, recommended name `jarvis-kernel`, stored on `D:\wsl\jarvis-kernel`):
- The platform daemon with the in-process API: `ExecStart=/srv/jarvis/venv/bin/python -m jarvis_platform daemon --api`
  (`deploy/systemd/jarvis-platform.service:24` **[CODE]**).
- The H0 kernel (`core/`, `security/`, `infrastructure/`) and B6 (`core/safety_binding.py`, `core/safety.py`).
- The governance anchor `/etc/jarvis` (HALT, `jarvis.env`, `jarvis-platform.env`, `safety-manifest.json`,
  `RESTART_BLOCK`), the B6 safety store `/srv/jarvis/safety`, data/backups, root-owned app and venv
  (layout table, runbook Stage 2 lines 70-87 **[CODE]**).
- systemd units: `jarvis-platform.service` (and later the reconciliation sweep timer and the cp0708
  interlock drop-ins, all still "do not install" today).

**What runs on Windows:**
- Desktop app (Tauri; not compiled yet, `apps/desktop/src-tauri/src/main.rs:3` says "NOT COMPILED" **[CODE]**).
  Its CSP allows only `connect-src 'self' http://127.0.0.1:8765` (`tauri.conf.json:15` **[CODE]**), and the default
  base URL is `http://127.0.0.1:8765` (`apps/desktop/src/api.ts:35` **[CODE]**). No change is needed for WSL2 if
  the relay forwards that port (below).
- A browser opening `http://127.0.0.1:8765/phone/` (the phone PWA is served by the API; README **[CODE]**).
- Nothing else. Windows-only tools (computer control) cannot run in WSL (see gap G9).

**How they connect:**
- The API binds `127.0.0.1` only; `JARVIS_API_BIND_LAN` set to anything but empty/0 raises `LanBindRefused`
  (`api/server.py:657-665` **[CODE]**). Port from `JARVIS_API_PORT`, default 8765 (`server.py:19,665` **[CODE]**).
- WSL2 NAT mode with `localhostForwarding=true` (the default) forwards ports that a Linux process binds on
  localhost or wildcard to Windows `localhost:<port>` **[INFERRED: Microsoft .wslconfig documentation; verify with
  `curl.exe -s http://127.0.0.1:8765/api/state` from Windows]**. Mirrored networking mode would also work but is
  not needed; keep the default NAT mode so nothing is exposed beyond Windows loopback.
- Auth: every `/api/*` call needs `X-Jarvis-Token`, compared with `hmac.compare_digest`; a configured token
  shorter than 32 characters fails closed (`server.py:233-240` **[CODE]**). The token is created at
  `$JARVIS_DATA/api_token` mode 0600 (`server.py:28-45` **[CODE]**) = `/srv/jarvis/data/api_token`, owner `jarvis`.
- CORS origins allowed: `tauri://localhost`, `http(s)://tauri.localhost`, `http(s)://localhost|127.0.0.1[:port]`
  (`server.py:24-25` **[CODE]**). Unchanged by WSL.
- Token handoff to the Windows app: the desktop `read_token` command reads a file that must be **named**
  `api_token`, at most 512 bytes, one token-shaped string (`main.rs:21-49` **[CODE]**). The Windows side cannot read
  `/srv/jarvis/data/api_token` directly (0600 jarvis in a 0750 jarvis directory; `\\wsl.localhost\` access runs as
  the distro's default user **[INFERRED]**). The operator copies it once (command in section 4, step 9). That copy is
  a Windows-side secret file: any process of Aditya's Windows user can read it, which equals today's native exposure.
- No LAN, no phone over Wi-Fi, no port proxy, no firewall rule: Decision 28 stays in force. Phone use stays
  "tunnel to the laptop" as `apps/phone/README.md` says.

---

## 2. What B6 needs inside WSL2, and whether WSL2 can satisfy it

### 2.1 Requirement list (from the code)

| # | B6 requirement | Where in code (`fix/b6-rebase-1210` @ `9174a46`) | Can WSL2 satisfy it? |
|---|---|---|---|
| R1 | Linux only: `pin_directory` refuses unless `sys.platform == "linux"` | `safety_binding.py:374-375`; `require_daemon` `:442-443` | **Yes** [CODE + INFERRED]: WSL2 is a real Linux kernel; `sys.platform` is `linux`. (This is exactly why Windows fails: TRIAL2.) |
| R2 | Fixed anchor `/etc/jarvis`, manifest `root:root 0644`, canonical ASCII JSON, 8 exact fields | `:18-25`, `load_binding` `:504-523`, `read_record` `:53-59` | **Yes** on the distro's ext4 root. Needs the Stage 5b manifest, which does not exist (see 2.3). |
| R3 | Every directory from `/` to the anchor and to the store: `st_uid == 0`, not group/other-writable, not writable by the checking process, no POSIX ACL | walk `:383-400` (uid `:386`, mode/writable `:393-395`, ACL `:389`) | **Yes** [INFERRED]: Ubuntu 24.04 WSL image has `/`, `/etc`, `/srv` as `root:root 755`. Check with the Stage 2 `stat` lines. |
| R4 | Anchor walk policy is always `same-as-root`: every component's `mnt_id` (read from `/proc/self/fdinfo/<fd>`) equals the `mnt_id` of `/` | `:433-435`, `:506`; `MountWalk.admit` `:209-213`; `mount_id` `:66-71` | **Likely yes** [INFERRED]: `/etc` is not a separate mount in a WSL2 distro; `/` is the distro's ext4 VHDX. `/proc/self/fdinfo` has `mnt_id` on any modern kernel (WSL kernel here is 6.18.33.2-2 **[HOST]**). Must be checked (section 4 step 8). |
| R5 | Store walk uses the manifest policy `same-as-root-or-identity-self-bind`; under systemd `ProtectSystem=strict` + `ReadWritePaths=/srv/jarvis/safety`, the store is a self-bind, so `/proc/self/mountinfo` is read and must parse **strictly**: one malformed line refuses the whole table | `:437-439`, `check_identity_self_bind` `:227-248`, `parse_mountinfo` `:147-173`, `_mountinfo_path` `:119-126` | **Unknown; highest risk** [INFERRED]. WSL2 adds mounts that a plain VM does not have: `/usr/lib/wsl/drivers` and `/usr/lib/wsl/lib` (9p/overlay), `/mnt/wsl` (tmpfs), `/mnt/wslg` and its binds, `/tmp/.X11-unix`, `/init`, and (unless disabled) drvfs `/mnt/c`, `/mnt/d`. The parser only validates the mount ID, parent ID, device, root and mountpoint fields strictly (super-options with `C:\` or `;` are not path-validated), so these are *probably* accepted, but any noncanonical root/mountpoint field (for example a `//` prefix or a path that `normpath` changes) refuses the table and B6 halts. Must be tested in the service namespace (section 4 step 8). |
| R6 | Same device: the store's mount must have the same `major:minor` as `/`, and `linux_makedev(root.device) == st_dev` of `/` | `:241-244` | **Likely yes** [INFERRED]: `/srv/jarvis/safety` lives on the same ext4 VHDX as `/`. Fails if anyone puts `/srv` on a second VHD or on `/mnt/*`. |
| R7 | No idmapped mounts | `:114-116`, `:239-240` | Yes [INFERRED]; WSL does not idmap the root. |
| R8 | POSIX ACL absence must be **provable**: `listxattr`/`getxattr` on each descriptor, only `ENODATA` counts as "no ACL"; `EOPNOTSUPP` refuses | `refuse_posix_acl` `:74-98` | **Yes on ext4** [INFERRED]: requires the WSL kernel built with ext4 POSIX ACL support (expected; verify with the runbook Stage 2 Python ACL block, lines 193-208). **Never** on `/mnt/c` (drvfs/9p): if any walked path were there, B6 refuses. |
| R9 | HALT: real file, `root:root 0644`, link count 1, stable identity; a symlink halts `FAIL_CLOSED` (Decision 13) | `verified_flag` `:493-501`; `check_file` `:309-312` | **Yes.** Note the WSL bootstrap does not `chmod 0644` HALT (gap G2b): under a `027` umask it would be `0640` = unverifiable = halted. |
| R10 | Daemon identity: real/effective/saved UID and GID equal the manifest's `daemon_uid`/`store_gid`; `CapEff`, `CapPrm`, `CapAmb` all zero | `require_daemon` `:441-455` | **Yes** under `User=jarvis`, `CapabilityBoundingSet=` (`jarvis-platform.service:10-11,45` **[CODE]**). |
| R11 | Store files: DB `root:jarvis 0660`, witness `jarvis:jarvis 0640`, sidecars `jarvis:jarvis 0660`, no `-journal`; store dir `root:jarvis 1770` | `db_inventory` `:475-490`, `read_witness` `:461-463`, `:390-392` | **Yes** on ext4, but only after Stage 5b (which is a STOP). |
| R12 | SQLite descriptor corroboration via `/proc/self/fd` | `core/safety.py:195-207` | Yes [INFERRED]; `/proc` is normal in WSL2. |
| R13 | Env overrides must equal the manifest (`JARVIS_SAFETY_DB`, `JARVIS_HALT_FILE`) | `core/safety.py:341-345` | Yes: `01-CORE-ENGINE/deploy/env/jarvis.env.template` already sets `/srv/jarvis/safety/jarvis_safety.db` and `/etc/jarvis/HALT` **[CODE]** (Decision 24). |
| R14 | Writable store at run time under the unit's sandbox | runbook unit `ReadWritePaths=... /srv/jarvis/safety /var/lib/jarvis-interlock` (`01-CORE-ENGINE/deploy/systemd/jarvis.service` **[CODE]**) | **Not met by the platform unit**: `deploy/systemd/jarvis-platform.service:37` has only `/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups` **[CODE]**. With B6 enrolled, `ProtectSystem=strict` makes the store read-only for the daemon, so a trip cannot be recorded in the DB/witness (gap G3). |
| R15 | systemd as PID 1 (for the unit, `ProtectSystem`, `ReadWritePaths` self-binds, `ExecStartPre` HALT refusal) | unit file | **Yes** with `/etc/wsl.conf` `[boot] systemd=true` (WSL 0.67.6+; installed WSL is 2.7.11.0 **[HOST]**). |

### 2.2 Things on WSL2 that are likely to fail or need care

1. **Strict mountinfo parsing inside the service namespace (R5)**: the one real unknown. Test it before anything else.
2. **`/mnt/c` and other drvfs mounts**: harmless to B6 as long as nothing JARVIS-governed lives there (all B6 paths are
   fixed under `/etc/jarvis` and `/srv/jarvis/safety`), but they give the `jarvis` account read/write to Windows files
   with Aditya's rights. Disable automount (`[automount] enabled=false`). OS-SANDBOX-DESIGN-1210 (c) flags the same trap.
3. **Windows interop**: with interop on, a process in the distro can start `*.exe` in Aditya's Windows session, outside
   every Linux boundary. Disable it (`[interop] enabled=false`, `appendWindowsPath=false`), as `deploy/wsl/README.md`
   already recommends **[CODE]**.
4. **`wsl.exe -u root` from Windows**: any process of Aditya's Windows user becomes root in the distro with no password,
   so it can delete HALT, rewrite the manifest or the store. This **cannot** be fixed from inside the distro
   (`deploy/wsl/README.md` "Limit of WSL2 enforcement" **[CODE]**). B6's "OS-enforced" therefore means "enforced against
   the Linux `jarvis` account", not "enforced against Windows software". The same applies to `wsl --export`,
   `--unregister`, and mounting the `ext4.vhdx` file.
5. **Stage 5b reference guard**: Step 1 runs `systemd-detect-virt --vm -q` (runbook line 529 **[CODE]**). On WSL2,
   `systemd-detect-virt` normally reports `wsl` (a container type) and `--vm` may report `microsoft` or nothing
   **[INFERRED]**, so the guard may or may not stop. Either way it is not the real control: Decision 20 limits the
   reference steps to a *fresh, disposable VM*, and the laptop's working distro is not disposable.
6. **Distro lifetime**: WSL stops an idle distro/VM when no WSL client process is open **[INFERRED; behaviour has changed
   across WSL versions, verify on 2.7.11]**. A systemd service alone may not keep it alive, so the daemon could stop
   silently when the last terminal closes (gap G7).
7. **Clock after sleep/hibernate**: WSL2 clocks have drifted after host sleep in the past **[INFERRED]**. Relevant to the
   F-135 clock host gate and to audit timestamps; check with `date` vs Windows time after a sleep.
8. **Existing distros**: `Ubuntu`, `Ubuntu-24.04`, `jarvis-f090-test`, `jarvis-f107-proof` are registered, version 2,
   on `D:\wsl\...` **[HOST]**. They have earlier test history. Stage 5b's "fresh install, no earlier JARVIS safety state"
   rule and custody thinking argue for a **new** distro, not reusing `Ubuntu-24.04`.

### 2.3 What state will the kernel actually reach on WSL2 today?

Ladder (each level needs everything above it):

| Level | What is done | Kernel / daemon state | Evidence basis |
|---|---|---|---|
| L0 (today) | Nothing; hypervisor off | WSL2 cannot start; distros "Stopped" | **[HOST]** `wsl -l -v`; `systeminfo` shows "Hyper-V Requirements" (no hypervisor running); VBS status 0. **[RECORD]** `bcdedit /set hypervisorlaunchtype off` was run on 2026-12-01. |
| L1 | Hypervisor on, distro created, wsl.conf, Stages 1-5 layout (bootstrap), HALT root-owned, **no manifest** | `load_binding()` fails (manifest missing) -> `KillSwitch` latches `safety binding unavailable` -> `Runtime` sets `_store_blocker`, leaves `autonomy=None`, `audit=None` (`core/bootstrap.py:227-270` **[CODE]**). `jarvis-platform.service` never starts its Python: `ExecStartPre` exits 3 while HALT exists (`jarvis-platform.service:21` **[CODE]**). Preflight (run manually as jarvis): `safety binding verified: False`, `restart block: UNKNOWN`, blockers include `kill switch halted: safety binding unavailable` (runbook lines 697-701 **[CODE]**). **This is the realistic end state on the laptop today: halted, fail-closed.** | code + runbook text; not run on WSL2 |
| L1 demo-able facts | | `sudo -u jarvis rm -f /etc/jarvis/HALT` is denied; `sudo -u jarvis touch /etc/jarvis/TEST` is denied (bootstrap lines 51-64 **[CODE]** check this). This is a real OS-enforced fact against the `jarvis` account. | to be shown live |
| L2 | Stage 5b enrollment (manifest, store, witness epoch 1 ACTIVE/ARMED, RESTART_BLOCK) | `safety binding verified: True`, `[ok] kill_switch_os_enforced = True`, still halted by HALT, and `[FAIL] scope_guard_os_enforced = False` (F-093, Decision 21; runbook lines 727-741 **[CODE]**). | **Blocked**: Stage 5b is a STOP ("needs a reviewed enrollment command", Decision 20). No reviewed live enrollment CLI exists; the maintenance helper only prepublishes the manifest (`cp0708/README.md` "Ceremony gates" **[CODE]**). |
| L3 | Operator removes HALT | Strict preflight still refuses (F-093: ScopeGuard flags daemon-writable data and B6 store), daemon exits 2 (`EXIT_REFUSED`) (`__main__.py:240-245` **[CODE]**, `daemon.py:156-167` **[CODE]**). | Blocked by F-093 (account-split design, waits for Javed) |
| L4 | F-093 + F-094 remedies, reviewed enrollment/B0-B3 ceremony, HP-only release (Stage 15) | Daemon runs missions under B6 | Roadmap |

So on WSL2 today the honest best case is **L1** (and L2 only if the owner explicitly treats a throwaway WSL distro as a
"disposable VM" for evidence, see decision W5). The daemon will **not** run missions on WSL2 under the governed path.
That is the fail-closed design working, not a WSL problem.

To get further: (a) a reviewed enrollment command (lifts the Stage 5b STOP); (b) the F-093/NTI account split (lifts the
ScopeGuard blocker); (c) F-094; (d) the WSL2 mount-table evidence in R5; (e) the platform unit fix G3.

Side note on the halted UX **[CODE]**: `daemon --api` is built to keep the API up while halted so the UI shows HALTED
instead of OFFLINE (`__main__.py:230-235`, `hold_on_halt`). The unit's `ExecStartPre` HALT refusal prevents the process
from starting at all, so the app will show **OFFLINE** at L1-L2. With B6 unverified, `/api/autonomy` dereferences
`rt.autonomy` (None) without a guard (`server.py:309-310`), which is the same class of failure TRIAL2 recorded.

---

## 3. Gap list against the current `deploy/wsl` scripts and related deploy files (`feat/p4-integrate` @ `3c9dc1f`)

What the scripts **do** **[CODE]**:
- `setup-wsl.ps1`: checks `wsl.exe` exists; if `Ubuntu-24.04` is not registered, asks, then runs `wsl.exe --install -d Ubuntu-24.04`;
  prints next manual steps (set version 2, add `systemd=true`, run bootstrap, run the enforcement check). Asks before
  every command; makes no silent changes.
- `bootstrap-in-wsl.sh`: refuses to run as root; asks for `YES`; `apt-get install` python3/venv/pip/git/sqlite3/curl/jq;
  creates the `jarvis` system user (refuses an orphan group); creates `/etc/jarvis` root 755, `/srv` and `/srv/jarvis`
  root 755, `/srv/jarvis/{data,backups}` jarvis 0750; copies `jarvis.env.template` and `jarvis-platform.env.example`
  (root 0644) if a repo path is given; creates HALT root-owned; **checks that `jarvis` cannot remove HALT or write in
  `/etc/jarvis`**; creates a root-owned venv and installs `jarvis_platform/requirements.txt`. Installs and starts no unit.

| Gap | What is missing or wrong | Effect on B6 / the target picture |
|---|---|---|
| G1a | `setup-wsl.ps1` reuses any registered `Ubuntu-24.04`. One already exists on `D:\wsl\Ubuntu-24.04` with earlier history **[HOST]**. | Custody/fresh-install rule not met. Needs a distro-name and location parameter (`jarvis-kernel`, `D:\wsl\jarvis-kernel`). |
| G1b | `setup-wsl.ps1` does not check the hypervisor (`bcdedit`, `systeminfo`), Virtual Machine Platform, or VirtualBox impact. | The script cannot explain why WSL2 does not start (today's L0 state). |
| G1c | `/etc/wsl.conf` is left to the owner by hand; no interop/automount hardening is written or verified. | Interop and `/mnt/c` stay on by default: the Linux boundary has a Windows side door. |
| G2a | Bootstrap does **not** create the B6 store `/srv/jarvis/safety` `root:jarvis 1770` (runbook Stage 2 line 168). | B6 store walk fails even after a manifest exists. |
| G2b | Bootstrap does not `chmod 0644` HALT and does not run the runbook's exact `stat` checks (lines 180-186). | Under a non-022 umask HALT is `0640` -> B6 reads it as unverifiable (still halted, but Stage 6 PASS fails). |
| G2c | No same-mount check (`findmnt -n -o TARGET --target` = `/` for `/etc /etc/jarvis /srv /srv/jarvis /srv/jarvis/safety`, line 187-190) and no ACL check (lines 193-208). | Mount/ACL problems are found only later as a B6 halt with a terse reason. |
| G2d | No account-compatibility checks (`passwd -S` = L, UID <= SYS_UID_MAX, home, shell, primary group; lines 126-135) and no `sudo -l -U jarvis` review step. | Weaker than the runbook. |
| G2e | No Stage 3: the app is not copied root-owned into `/srv/jarvis/app`, no source-commit receipt, no `workspace/` (jarvis 0750). | Daemon cannot start; preflight `workspace_writable` fails. |
| G2f | Requirements installed unpinned from the network (the script says so). `capabilities/requirements.txt` is not installed. | Not reproducible; owner Decision 10 (no downloads) applies to the laptop, so the owner must approve the downloads. |
| G2g | No systemd PID-1 check and no `/var/lib/jarvis-interlock` (root 0700) creation. | The unit and the cp0708 interlock cannot be set up as the runbook expects. |
| G2h | Says "runbook Stages 1-5" but Stage 5b exists now (and is a STOP). | Must say plainly: ends at L1, binding unverified, by design. |
| G3 | `deploy/systemd/jarvis-platform.service:37` `ReadWritePaths` lacks `/srv/jarvis/safety` and `/var/lib/jarvis-interlock`, which the runbook's `jarvis.service` has (Decision 24). | With B6 enrolled the daemon cannot write a trip to the store under `ProtectSystem=strict`; trip durability fails (exit 78 path per cp0708 README). |
| G4 | `deploy/check/enforcement_check.py` returns `ENFORCED` only if preflight passed **and** not halted (`summarize`, `REQUIRED_OK` includes `scope_guard_os_enforced`). | On WSL2 it will always print `ADVISORY` today (HALT + F-093), even though HALT is OS-enforced against `jarvis`. It does not show `safety binding verified`. A separate "halt enforcement" verdict line is needed so the result is not misread either way. |
| G5 | No token-handoff helper for the Windows app. | Owner has to know the `cmd /c` trick; a PowerShell `>` redirect writes a BOM + CRLF, and Rust `trim()` does not strip U+FEFF, so `read_token` would refuse the file [INFERRED from `main.rs:15-19,45-46`]. |
| G6 | `ExecStartPre` HALT refusal vs `hold_on_halt` (section 2.3 side note). | App shows OFFLINE, not HALTED. Needs an app message ("daemon not running: check HALT on the host") or a decision. |
| G7 | No keep-alive / start-at-logon for the distro. | Daemon may stop when the WSL VM idles out [INFERRED]. |
| G8 | `HARDWARE_RUNBOOK.md` has no WSL stage; `deploy/wsl/README.md` says "convenience path, not a governed procedure" **[CODE]**. | Nothing on WSL2 counts as a governed deployment until a reviewed stage exists. |
| G9 | Windows-only tools: `computer.py:261` refuses unless `sys.platform == "win32"` **[CODE]**; `containment.py` uses Windows Job Objects on `nt` and only `resource` limits on `posix` **[CODE]**. | Inside WSL, computer control is unavailable and code-run containment is rlimits only. A Windows-side "body" agent would be a new design. (Upside: the approval broker uses Unix sockets, `approval/client.py:25` `platform_supported`, so F-102 has a natural home in WSL.) |

---

## 4. Owner prerequisites, step by step (for the owner to run later; nothing here was run)

**Read this first: VirtualBox impact.** On this laptop, with the Windows hypervisor on, VirtualBox 7.x fell back to
NEM ("VT-x is not available, fall back to NEM") and the Linux guests **froze** (soft lockups at 4, 2 and 1 CPU)
**[RECORD 2026-12-01]**. VirtualBox 7.2.22 is installed **[HOST]**; VMs `jarvis-gateb2` (official Gate B), `jarvis-cleanbase`,
`jarvis-gateb` exist **[HOST]**. In general, VirtualBox with Hyper-V on runs through the Windows Hypervisor Platform
API, which is slower and less stable than native VT-x **[INFERRED]**; on this machine it was unusable. **So WSL2 and
the VirtualBox VMs should not be expected to work in the same boot.** Recommended: a second boot-menu entry, one with
the hypervisor on (WSL2), one with it off (VirtualBox). VBS/HVCI stays off in both unless the owner decides otherwise
(today `EnableVirtualizationBasedSecurity=0`, VBS status 0 **[HOST]**).

All commands below: **elevated** PowerShell unless marked "inside the distro". Run them yourself, one at a time.

1. **Read-only checks (no changes).**
   ```powershell
   bcdedit /enum "{current}"
   dism /online /get-featureinfo /featurename:VirtualMachinePlatform
   dism /online /get-featureinfo /featurename:Microsoft-Windows-Subsystem-Linux
   dism /online /get-featureinfo /featurename:HypervisorPlatform
   wsl.exe --version
   wsl.exe -l -v
   ```
   Note `hypervisorlaunchtype` (expected `Off`) and whether VirtualMachinePlatform is Enabled. (The non-elevated
   check today could not read feature states.)

2. **Create a "WSL2" boot entry with the hypervisor on; leave the default entry off (for VirtualBox).**
   ```powershell
   bcdedit /copy "{current}" /d "Windows 11 - WSL2 (hypervisor on)"
   # prints: The entry was successfully copied to {GUID}
   bcdedit /set "{GUID}" hypervisorlaunchtype auto
   bcdedit /set "{current}" hypervisorlaunchtype off
   bcdedit /timeout 10
   ```
   Undo: `bcdedit /delete "{GUID}"`. (Alternative without a boot menu: `bcdedit /set hypervisorlaunchtype auto`
   + reboot, and `off` + reboot to return to VirtualBox.)

3. **Enable Virtual Machine Platform only if step 1 showed it Disabled** (WSL2 needs it; the Hyper-V role is not
   needed and not available on Home):
   ```powershell
   dism /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
   ```
   Do not enable `HypervisorPlatform` unless you want to try VirtualBox under the hypervisor (not recommended here).

4. **Reboot and choose "Windows 11 - WSL2 (hypervisor on)".** Check: `systeminfo | findstr /i hypervisor` shows
   "A hypervisor has been detected"; `wsl.exe -l -v` lists the distros.

5. **Create a fresh, dedicated distro on D:** (downloads the Ubuntu 24.04 image: needs the owner's OK under Decision 10).
   ```powershell
   wsl.exe --help            # confirm --name and --location are supported by this WSL version
   wsl.exe --install Ubuntu-24.04 --name jarvis-kernel --location D:\wsl\jarvis-kernel
   ```
   If `--name/--location` are not supported: install, then `wsl.exe --export` / `wsl.exe --import jarvis-kernel D:\wsl\jarvis-kernel <tar>`.
   Create a normal admin user with a password at first start. Do **not** reuse `Ubuntu-24.04`.

6. **Inside the distro** (`wsl.exe -d jarvis-kernel`): write `/etc/wsl.conf` (root-owned), then restart WSL.
   ```bash
   sudo tee /etc/wsl.conf >/dev/null <<'EOF'
   [boot]
   systemd=true
   [interop]
   enabled=false
   appendWindowsPath=false
   [automount]
   enabled=false
   [user]
   default=<your-admin-user>
   EOF
   ```
   Copy the reviewed code in **before** this step (via `/mnt/c` while automount is still on, or afterwards through
   Explorer at `\\wsl.localhost\jarvis-kernel\tmp\`), as a git bundle, not a working tree.
   Then on Windows: `wsl.exe --shutdown`, and start `wsl.exe -d jarvis-kernel` again.
   Check inside: `ps -p 1 -o comm=` prints `systemd`; `ls /mnt` is empty; `cmd.exe` is not found.

7. **Inside the distro: layout.** Run the runbook Stages 1-5 blocks (or `deploy/wsl/bootstrap-in-wsl.sh` once gaps
   G2a-G2h are fixed). Stop at Stage 5b: **it is a STOP**. HALT stays in place.

8. **Inside the distro: read-only B6 compatibility probe (evidence, no enrollment).** Proposed contents (to be written
   and reviewed before running): (a) `findmnt` and `stat` checks from Stage 2; (b) the Stage 2 ACL Python block;
   (c) `python3 -I -c` that imports `core.safety_binding` from `/srv/jarvis/app` and calls `read_mountinfo()` and
   `mount_id()` on `/`, `/etc/jarvis`, `/srv/jarvis/safety`; (d) the same inside a transient unit with the platform
   unit's sandbox:
   ```bash
   sudo systemd-run --wait --pipe -p User=jarvis -p ProtectSystem=strict -p ProtectHome=true -p PrivateTmp=true \
     -p ReadWritePaths=/srv/jarvis/safety -p WorkingDirectory=/srv/jarvis/app \
     /srv/jarvis/venv/bin/python -I -c "import core.safety_binding as b; print(len(b.read_mountinfo()))"
   ```
   Expected: a mount count, no `BindingError`. Any `BindingError` here means B6 cannot run on WSL2 as written and
   the result goes back to the owner, not into a code change.

9. **Token copy for the desktop app (later, once the daemon has created the token).** From Windows, use `cmd /c` so
   no BOM/CRLF is added:
   ```powershell
   New-Item -ItemType Directory -Force "$env:LOCALAPPDATA\JARVIS" | Out-Null
   cmd /c "wsl.exe -d jarvis-kernel -u root -- cat /srv/jarvis/data/api_token > %LOCALAPPDATA%\JARVIS\api_token"
   ```
   Point the desktop app's Settings token path at `%LOCALAPPDATA%\JARVIS\api_token`.

10. **Return to VirtualBox work:** reboot and pick the default entry (hypervisor off). Check VBox.log says
    `VT-x w/ nested paging`, not NEM, before booting `jarvis-gateb2`.

---

## 5. Honest pitch wording (what is enforced vs simulated vs roadmap)

Use these sentences as written, or tighter, never stronger:

**Enforced on the laptop (inside WSL2, once steps 1-7 are done):**
- "JARVIS's safety kernel runs in a real Linux system on the laptop. The halt file is owned by root, and the JARVIS
  account cannot delete it or write next to it. We show that live: the delete is refused by the operating system."
- "The service refuses to start while the halt file exists: systemd checks it before JARVIS's own code runs."
- "The kill switch is fail-closed: if it cannot prove its own configuration, it halts. Today, on this laptop, it is
  halted, on purpose, because the final enrollment step is not yet reviewed."
- "The local API listens only on this computer, needs a 32-plus-character token, and refuses to open to Wi-Fi until it
  has HTTPS."

**Must be said alongside it (limits):**
- "That protection is against the JARVIS account inside Linux. Anyone already in control of my Windows login could
  still become root in the Linux side. A dedicated server or VM does not have that gap."
- "On the laptop the daemon does not run missions yet: it stays halted until the enrollment ceremony and one open
  design item (F-093) are finished and reviewed."

**Simulated (label as SIMULATED on screen):**
- Mission runs, approvals and tool calls shown from the simulation harness (`jarvis_platform.sim`) or with the
  test-only verified-binding fixture of Decision 33. That fixture exists only in tests; there is no production bypass.
- The planner set to `fake` plans nothing real (`deploy/env/jarvis-platform.env.example` **[CODE]**).

**Roadmap (say "next", never "done"):**
- Reviewed B6 enrollment command and B0-B3 ceremony; HP-only release.
- F-093 account split; F-094; Stage 15 operator release.
- HTTPS for the API, then phone over Wi-Fi.
- An OS-level sandbox for model-written code (OS-SANDBOX-DESIGN-1210, Decision 31).
- A Windows-side "hands" agent for computer control that talks to the WSL2 daemon.
- Approve/Deny in the app (F-102 broker; Unix sockets, which WSL2 supports).

Do **not** say: "the kill switch is OS-enforced on Windows", "the laptop is a secure deployment", "JARVIS runs
autonomously on the laptop", or quote the enforcement check's verdict without explaining that `ADVISORY` there means
"halted and not deployable", not "no protection" (gap G4).

---

## 6. Decisions for Aditya (each can be APPROVE / REJECT / DEFER / EDIT)

| # | Decision | Recommendation |
|---|---|---|
| W1 | Adopt the target picture in section 1: daemon, kernel, B6 store, HALT and units in one dedicated WSL2 distro; Windows hosts only the desktop app and browser UI; connection only via `127.0.0.1:8765` (WSL NAT localhost forwarding), token auth; no LAN until HTTPS (Decision 28 unchanged). | **APPROVE** |
| W2 | Hypervisor via a **second boot entry** (WSL2 on / VirtualBox off), not permanently on, because VirtualBox guests froze under NEM on this laptop. | **APPROVE** |
| W3 | Create a **new** distro `jarvis-kernel` on `D:\wsl\jarvis-kernel` (one Ubuntu 24.04 image download, an exception to Decision 10), instead of reusing the existing `Ubuntu-24.04` or proof distros. | **APPROVE** |
| W4 | `/etc/wsl.conf` hardening: `systemd=true`, interop off, `appendWindowsPath=false`, automount off, non-root default user. Record openly that `wsl -u root` from Windows remains an unfixable laptop gap. | **APPROVE** |
| W5 | Treat the laptop's `jarvis-kernel` distro as a **real host** for Decision 20: Stage 5b stays a STOP there, so the kernel stays at L1 (halted, binding unverified). | **APPROVE** |
| W6 | A **separate throwaway** WSL distro may run the Stage 5b reference enrollment as evidence only (HP authorization, then delete), to prove B6 reaches `safety binding verified: True` on WSL2. | **DEFER** until Javed is back (Decision 22 gives him the B6 proofs) |
| W7 | Allow the **read-only** B6 compatibility probe of section 4 step 8 (mountinfo parse in the service namespace, ACL, mnt_id). Script drafted, reviewed, then run by the owner; no enrollment, no unit installed. | **APPROVE** |
| W8 | Fix gaps G1-G6 on the `feat/p4-integrate` (#84) branch: setup-wsl distro name/location and hypervisor check; bootstrap store `1770`, HALT `0644`, mount/ACL/account checks, Stage 3 copy, interlock dir, honest "ends at L1" text; `jarvis-platform.service` `ReadWritePaths` adds `/srv/jarvis/safety /var/lib/jarvis-interlock`; enforcement check prints a separate halt-enforcement line and the binding line; token-copy helper. Branch only, independent review, PR stays draft. | **APPROVE** |
| W9 | Halted UX: keep the unit's `ExecStartPre` HALT refusal (OS-level belt); the app shows "daemon not running: check HALT on the host" instead of trying to show HALTED. | **APPROVE** (keep the refusal) |
| W10 | Start-at-logon / keep-alive for the distro (a Windows scheduled task the owner creates). | **DEFER** until the probe shows whether the distro idles out |
| W11 | Adopt the pitch wording in section 5 (enforced vs simulated vs roadmap) for any investor material. | **APPROVE** |
| W12 | Windows-only capabilities (computer control, Job Object/AppContainer containment) stay on Windows; a Windows "hands" agent that talks to the WSL2 daemon is a later design. | **DEFER** |
| W13 | Add a governed WSL stage to `HARDWARE_RUNBOOK.md` (today WSL is a convenience path only). | **DEFER** until Javed is back (runbook change needs the second-person check) |

*Prepared 2026-12-10 by Claude (Opus) as a design note for the owner. Read-only research: no code changed, nothing
committed, nothing installed, no Windows feature enabled, WSL not started. Second-person check: pending (Javed).*
