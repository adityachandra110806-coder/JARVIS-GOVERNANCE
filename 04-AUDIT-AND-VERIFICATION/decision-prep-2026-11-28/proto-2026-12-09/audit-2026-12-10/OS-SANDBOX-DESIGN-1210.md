# OS-SANDBOX-DESIGN-1210: options for a real boundary around model-written code

**RECOMMENDATION ONLY. The owner decides. Nothing in this note is built.**
Owner Decision 14 (2026-12-10) asked for this note. The same decision relabelled the Python
audit hook as defence-in-depth.

## Why this note exists

Today, model-written code (`code_run`, `code_fix_loop`, `app_test`, `app_test_bound`, `app_run`,
approved `python -m pytest`) runs in a child Python process with two layers:

1. **Windows Job Object** (`jarvis_platform/tools/containment.py`): per-process memory, number of
   active processes, per-process CPU time, and kill-on-close for the whole tree. It does **not**
   limit files, network, registry, or what the process can touch.
2. **Python audit hook** (`_containment_boot.py`): deny-by-default policy for files, network,
   processes, ctypes, native extensions and mmap. It runs **in the same process** as the code it
   polices. Any way to corrupt interpreter memory switches it off. Examples: hand-crafted bytecode
   via `marshal.loads` or a `.pyc` written to the run dir, or a CPython bug. **It is not a security
   boundary.**

The child runs with Aditya's full user token. Once the hook is gone, it can read and write
everything his account can: documents, SSH keys, browser profiles, `HKCU`, and the network.
A real boundary must come from the OS: the kernel, not the interpreter, has to refuse the access.

## Facts about the target machine (Aditya's laptop)

- Windows 11 **Home** (Single Language), Python 3.12 from python.org in `%LOCALAPPDATA%`.
- **Hyper-V is off.** Home edition does not have Hyper-V Manager or **Windows Sandbox**.
  - Windows Sandbox needs Pro/Enterprise/Education. It is **not available**.
  - Home does have "Virtual Machine Platform", which WSL2 uses. Turning it on needs admin and
    a reboot.
  - VBS/HVCI was noted as off in earlier sessions.
- VirtualBox is already installed. It hosts the Gate B VM `jarvis-gateb2` on `D:\jarvis-vm`.
- WSL2 and Docker Desktop are **not installed**. The owner would have to install them.

## The four options

### (a) Restricted token + Low integrity level + Job Object (same Windows session)

How: the host creates the child with `CreateRestrictedToken` and `SetTokenInformation`:
- the token drops all privileges and has deny-only SIDs for Administrators;
- the token's integrity level is set to **Low** (`S-1-16-4096`);
- the child starts with `CreateProcessAsUserW`/`CreateProcessW`, suspended, inside the existing
  Job Object.

Add Job UI restrictions: no clipboard, no desktop or global atoms, no `ExitWindows`. Add
`JOB_OBJECT_LIMIT_ACTIVE_PROCESS` = 1, so the child cannot start children.

- **Filesystem:** a Low-IL process cannot **write** to anything labelled Medium (most of the user
  profile, Program Files, the repo). It can write only to Low-labelled locations, for example
  `%LOCALAPPDATA%Low` or a run dir we label Low with `icacls /setintegritylevel low`. **Reads are
  NOT blocked**: mandatory integrity control is no-write-up by default, not no-read-up. Low-IL
  code can still read `C:\Users\DELL\...`, including secrets. Reads can be narrowed by giving the
  restricted token's restricting SIDs only a few ACL'd directories. That is fragile, because
  every DLL the interpreter loads must stay readable.
- **Network:** NOT blocked. Low IL still has full network access. This needs a Windows Firewall
  rule per program path. Applying it needs admin once, and it applies to every process from
  that python.exe unless we use a copied interpreter.
- **Process:** the Job Object caps the process count. Low IL cannot open handles to Medium
  processes (UIPI and integrity checks), so it cannot inject into the daemon.
- **Registry:** writes to `HKCU` are blocked, except `HKCU\Software\AppDataLow`. Reads are allowed.
- **Effort:** medium. About 200-300 lines of ctypes in the host, plus tests. No installs, no
  admin, except for the firewall rule.
- **Works on Win 11 Home:** yes.
- **Weakness:** no read isolation and no network isolation without extra pieces. It is a
  well-trodden path: Chromium's renderer uses a similar but stricter version.

### (b) AppContainer (same Windows session)

How: `CreateAppContainerProfile` creates a per-JARVIS profile. The child is launched with
`SECURITY_CAPABILITIES` in `STARTUPINFOEX` (`PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES`), with
**no capabilities** and inside the Job Object. The interpreter directory and the run dir get ACEs
for the AppContainer SID (`ALL APPLICATION PACKAGES` or the specific package SID): read/execute
for the interpreter, modify for the run dir.

- **Filesystem:** default-deny for **both read and write**. The container sees only paths whose
  ACLs grant its SID or `ALL APPLICATION PACKAGES`. Some system directories already grant that,
  so `C:\Windows` and System32 are readable, which is fine. The user profile is **not**
  readable. This is the main advantage over (a).
- **Network:** blocked by default. Without the `internetClient` / `privateNetworkClientServer`
  capabilities, the container has no outbound connections and no inbound listening.
  Loopback to the host is also blocked by default. `app_run`'s loopback server would need a
  loopback exemption (`CheckNetIsolation LoopbackExempt`, admin) or a different design.
- **Process:** an AppContainer process cannot open handles to normal processes. With the Job
  Object it cannot start children it does not own.
- **Registry:** private per-container hive. The user's `HKCU` is not readable or writable.
- **Effort:** medium-high:
  - about 300-400 lines of ctypes: profile create/delete, ACL setup, the extended startup
    attribute list;
  - one-time ACL grants on the Python install and the run-dir root;
  - testing that python.exe and its DLLs load: needs a read/execute grant on
    `%LOCALAPPDATA%\Programs\Python\Python312` and the venv.
  No installs and no admin, except for the optional loopback exemption.
- **Works on Win 11 Home:** yes. AppContainer is how UWP/Store apps and Edge/Chrome sandbox
  processes run on every edition.
- **Weakness:**
  - It is a Windows-only design, and the deployment target in CLAUDE.md is Ubuntu 24.04, where
    it does not transfer.
  - Getting the ACLs right is the work.
  - Kernel bugs are still a shared-kernel risk.

### (c) WSL2 or Docker Desktop (Linux VM managed by Windows)

How: run the child inside a WSL2 distro or a Docker container, using Docker Desktop's WSL2
backend. Use namespaces, seccomp, a read-only rootfs, a tmpfs run dir, `--network none`,
`--pids-limit` and `--memory`. Then the same isolation code works on the Ubuntu production target
(namespaces/seccomp/bubblewrap or rootless podman), with no Docker Desktop needed there.

- **Filesystem:** only what is bind-mounted. Caution: WSL2 auto-mounts `C:\` at `/mnt/c` with the
  user's full rights. That automount must be disabled in `/etc/wsl.conf`, or the code must run in
  a container inside WSL. Otherwise WSL2 alone gives **no** filesystem isolation from Windows.
  - Watch for this exact trap.
- **Network:** `--network none` (Docker) or a network namespace: fully blocked. Loopback is
  per-container.
- **Process:** PID namespace plus a pids cgroup limit. Host processes are invisible.
- **Registry:** not reachable from Linux. Interop (`/init` running `.exe`) must be turned off
  (`[interop] enabled=false`), or Windows binaries can be started from inside.
- **Effort:**
  - **The owner must install** WSL2: `wsl --install` turns on Virtual Machine Platform, needs
    admin and a reboot, and adds about 1-2 GB.
  - Docker Desktop is optional and needs a licence check for the use case.
  - Then about 150 lines in the host to call `wsl.exe -d jarvis-sandbox -- bwrap ...` or
    `docker run ...`, plus a pinned Python in the image.
  - Startup cost is about 0.5-2 s per run, versus about 0.1 s today.
- **Works on Win 11 Home:** yes. WSL2 runs on Home through Virtual Machine Platform. It does not
  need the Hyper-V role, and it is not installed today.
- **Weakness:**
  - The model code runs in a different OS from the host. Windows-specific tools
    (`computer.*`, `_winapi` paths) cannot be tested there. That is fine for "run this Python
    snippet", not for Windows automation.
  - The WSL2 VM shares one lightweight VM across distros, so it is not a per-run VM.

### (d) A separate VM (VirtualBox, already installed)

How: a dedicated VirtualBox VM, similar to the existing `jarvis-gateb2` but separate from Gate B.
The host sends code over a narrow channel and gets stdout/stderr and an exit code back. The
channel can be a host-only network with an SSH forced-command, or a shared folder that is the
only mount. The VM is reverted to a clean snapshot after each run or batch.

- **Filesystem:** the VM sees only its own disk and the one shared folder. With no shared folder,
  copy in and out over SSH. This gives the strongest separation.
- **Network:** a host-only adapter only, or none at all with a serial/vsock channel. No route to
  the internet unless one is configured.
- **Process / registry:** completely separate OS instance. Only the hypervisor is shared.
- **Effort:**
  - VirtualBox is already present, and the Gate B VM build steps are known.
  - About 1-2 days for image, snapshot and channel scripts.
  - Per-run latency is seconds (warm VM) to tens of seconds (snapshot restore).
  - It costs RAM: 1-2 GB while the VM is up.
- **Works on Win 11 Home:** yes, already proven by Gate B.
  - Caveat: if Virtual Machine Platform is ever turned on for WSL2, VirtualBox switches to the
    slower Hyper-V backend. That interaction must be checked before doing both (c) and (d).
- **Weakness:**
  - Heaviest operationally: VM lifecycle, snapshot management, and keeping the VM patched.
  - The daemon must handle the VM being down. It must fail closed: the step is refused, as
    `ContainmentUnavailable` does today.

## Comparison

| | Blocks FS read | Blocks FS write | Blocks network | Blocks other processes | Blocks registry | Install / admin needed | Effort | On this Win 11 Home laptop |
|---|---|---|---|---|---|---|---|---|
| (a) Restricted token + Low IL + Job | no (unless restricting SIDs) | yes (Medium+ objects) | no (needs firewall rule, admin once) | yes | writes yes, reads no | none (firewall rule: admin once) | medium | yes |
| (b) AppContainer + Job | **yes** (default deny) | **yes** | **yes** (no capabilities) | yes | yes (private hive) | none (loopback exemption for app_run: admin) | medium-high | yes |
| (c) WSL2 / Docker | yes, only if automount and interop are OFF | yes | yes (`--network none`) | yes | yes (interop off) | **WSL2 install + reboot (owner)** | medium | yes, after install |
| (d) Separate VM (VirtualBox) | yes | yes | yes | yes | yes | none new (VirtualBox present) | high (ops) | yes (Gate B proves it) |

## Recommendation (owner decides)

1. **Near term, on the laptop: (b) AppContainer + the existing Job Object.**
   - It is the only option that blocks reads of the user profile, outbound network and the
     registry by default.
   - It needs nothing installed and runs on Windows 11 Home.
   - Keep the audit hook inside it as defence-in-depth.
   - `app_run` (loopback server) either stays outside the AppContainer under tier-3 approval, or
     gets a loopback exemption that the owner applies once.
   - Before it is used, write a G0 design and get an independent review. Then run the test
     battery from REVIEW-FIX-P4-a4763ac with the hook **disabled**: the OS layer alone must stop
     every reproducer.
2. **For the Ubuntu production target:** namespaces + seccomp (bubblewrap) or rootless podman with
   `--network none`, read-only bind mounts and a tmpfs run dir. This is the same design as (c).
   If the owner installs WSL2, this can be developed and tested on the laptop with automount and
   interop turned off.
3. **(d) a separate VM:** use it for high-risk runs, such as untrusted repositories or long
   autonomous build loops, where the operational cost is justified. It is not the default path.
4. **(a) alone is not recommended.** It leaves reads and network open, which are exactly what
   secret exfiltration needs.

Until one of these is built, the honest label stays as it is:
- `code_run` and related tools are **best-effort, NOT a security sandbox**;
- the tier-3 human approval is the real control.

*Prepared 2026-12-10 by Claude (Opus) as a design note for the owner. No code was written for any
option. Second-person check: pending (Javed).*
