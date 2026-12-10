# P4 containment for model-written code (audit H11 / register candidate C-3)

Date: 2026-12-10. Builder: Claude (agent). Branch: `feat/p4-containment` (worktree `D:\jarvis-work\p4\containment`, based on bundle/platform `3b2c206`).
Commit: `2388e38` (local only, NOT pushed). Status: BUILT AND TESTED. NOT reviewed. NOT merged.

**Label (used everywhere): containment is "best-effort, NOT a security sandbox".** Real isolation (WSL2/Docker/namespaces/seccomp) is still a named resource gap. The tier-3 human approval is still the real control.

## What was built

New files:
- `01-CORE-ENGINE/jarvis_platform/tools/containment.py`: the host side.
- `01-CORE-ENGINE/jarvis_platform/tools/_containment_boot.py`: the child-side bootstrap (stdlib only, started as a script with `python -I`).

Changed files: `tools/_common.py`, `code.py`, `app_builder.py`, `terminal.py`, `BUILD-NOTES.md`.

Covered: `code_run`, `code_fix_loop`, `app_test`, `app_test_bound` (through app_test), `app_run`, and the approved tier-3 `terminal_admin` `python -m pytest`.

1. **Private per-run directory inside the workspace.** Each run gets `<workspace root>/.jarvis_runs/<prefix>XXXX`, which is also HOME/TMP. It is removed after the run. The exception is app_run, whose directory stays while the server lives.
   - The env is scrubbed and allowlisted: `isolated_env` for code/app, and `terminal_env` with HOME/TMP moved to the private dir for pytest.
   - code_run now refuses when no workspace is configured. Every other file/app tool already did this.
   - app_test runs on a copy in the private dir. When the app has no pytest config file of its own, an empty `pytest.ini` is added to the copy, so pytest does not search for config above the workspace.
   - The approved pytest keeps its step working directory as cwd.
2. **OS resource limits on the whole child tree, fail closed.**
   - **Windows:** the child is created with CREATE_SUSPENDED and assigned to a Job Object, then resumed with `NtResumeProcess`. The job is set up through ctypes: `CreateJobObjectW`, then `SetInformationJobObject` with `JOBOBJECT_EXTENDED_LIMIT_INFORMATION`. The limits are:
     - per-process memory: 512 MiB
     - active processes: 32
     - per-process user CPU time: 20 s (app_run has no CPU limit)
     - KILL_ON_JOB_CLOSE and DIE_ON_UNHANDLED_EXCEPTION

     On timeout the job is terminated, and the handle is always closed at the end of the run, so the whole tree dies. app_run job handles are kept until the server stops, through `app_builder.stop(pid)` or the daemon exiting.
   - **POSIX:** `resource.setrlimit` runs in `preexec_fn` (RLIMIT_AS, CPU, NPROC, FSIZE, NOFILE), followed by `setsid`. On timeout the process group is killed. A setrlimit failure now makes the spawn fail. The old code swallowed it.
   - **Fail closed:** if the limits cannot be applied, the tool raises `ToolError("containment could not be applied (...): refused, nothing was run")`. Only trusted wiring can turn containment off, through `code/app_builder/terminal.configure(containment=False)`. A `containment` key in step args is ignored (tested), and a disabled run is labelled `DISABLED by trusted wiring` in its result.
3. **No network for Python children.**
   - `socket.socket` (replaced by a subclass that refuses to construct), `create_connection`, `getaddrinfo`, `gethostbyname*`, `gethostbyaddr`, `socketpair` and `create_server` raise `PermissionError("network disabled by JARVIS containment ...")`.
   - An audit hook also refuses `socket.connect`, `sendto` and `sendmsg`, plus bind and DNS events, so the raw `_socket` module is caught too.
   - app_run uses `net="loopback-listen"`: bind and DNS lookups are allowed only for loopback (127.x, ::1, localhost), and every connect or sendto is refused.
4. **File policy (audit hook).**
   - `open()` for writing, and os.remove/rename/mkdir/rmdir/chmod/utime/truncate/link/symlink/shutil.rmtree, are refused outside the private dir. For pytest the step's working directory inside the workspace is also allowed.
   - `open()` for reading and `os.listdir`/`os.scandir` are refused outside the workspace root and the Python runtime's own directories (sys.prefix/base_prefix/exec_prefix and sys.path at bootstrap time, never a filesystem root).
   - The hook also refuses process start (subprocess.Popen, os.system/exec/spawn/posix_spawn/fork, startfile, `_winapi.CreateProcess`, pty.spawn), os.kill of other processes, `ctypes.dlopen` of a named library and `ctypes.dlsym`.
   - Each refusal writes a `[JARVIS-CONTAINMENT] denied ...` line to stderr.
5. **Labels.**
   - The docstrings of containment.py, code.py, app_builder.py and terminal.py, the tool descriptions (code_run, code_fix_loop, app_test, app_run, terminal_admin) and BUILD-NOTES all say "best-effort, NOT a security sandbox".
   - Every contained result carries `"containment": "best-effort, NOT a security sandbox"`, `containment_denials` (parsed from stderr, at most 20) and `limit_hit` ("memory", "timeout (whole process tree killed)", "cpu time or process quota", POSIX "cpu time"/"file size"). Windows results also carry `peak_process_memory`.

## What it does NOT protect against (honest limits)
- **Audit hooks are not a security boundary.** Native code that does not go through an audited CPython API bypasses the network, file, process and ctypes policy. Examples: a compiled extension module already in site-packages, a CPython bug, a memory-corruption trick.
- **Reads are allowed** inside the whole workspace root and the Python installation (including paths added by `.pth` files).
- **Check-then-use races** are not prevented: for example, a symlink swapped between the realpath check and the open.
- **Windows has no file-size or open-files limit.** The memory limit is per process, not per job.
- **POSIX escape:** a grandchild that calls `setsid` itself escapes the timeout's process-group kill. Python children cannot spawn at all under the policy, but a non-Python native child could. RLIMIT_NPROC is per user, not per tree.
- **Inherited stdio:** app_run's server keeps the daemon's stdout/stderr, as before.
- **Leftover run dirs:** app_run's private dir is not removed automatically.
- **asyncio:** `socketpair` is refused, so asyncio event loops do not work in code_run.
- **Not covered:** non-Python commands (git, pip, systemctl through terminal) get no Job Object or policy. They keep the existing allowlist and scrubbed env.
- **No real isolation:** there is no namespace, user, filesystem or network isolation. WSL2/Docker remains a named resource gap.

## Test evidence (real counts, run on this Windows host)
- New `tests/platform/tools1/test_containment_p4.py`: 23 tests. On Windows: 21 passed, 2 skipped (`test_posix_rlimits_applied` and `test_posix_file_size_limit`, reason "POSIX rlimits ... do not exist on Windows"). `test_job_object_caps_the_process_count` is Windows-only and skips on POSIX with a named reason. The tests cover:
  - a read outside the workspace, a listing outside it, a write outside the private dir, and a remove or rename outside it
  - sockets to 127.0.0.1:9, through the socket module and through raw `_socket`
  - DNS lookups, through the socket module and through raw `_socket`
  - subprocess and os.system spawns, and ctypes calls
  - a 1.5 GiB allocation (refused with `limit_hit` memory)
  - the Job Object process cap
  - whole-tree kill on timeout: it returns well inside timeout + 5 s, and the grandchild does not survive
  - fail closed when limits are unavailable (Popen never called), a step that cannot disable containment, and the trusted-wiring disable label
  - app_test contained, app_run serving on loopback and then stopped, and the app_run policy (loopback bind ok; bind 0.0.0.0, connect and DNS denied)
  - the approved pytest's conftest denied an outside read, and the labels
- **Failing before:** the same file run against an exported `3b2c206` tree gave 20 failed, 1 passed, 2 skipped. The one that passed is `test_code_run_timeout_returns_promptly`, which was already true for single-process code.
- **Full suite** (`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\p4\tmp-containment tests\platform` from 01-CORE-ENGINE): **709 passed, 17 skipped, 2 deselected** (base 687 passed, 15 skipped). The 22 extra passes are 21 from the new file plus the new `test_code_run_refuses_without_a_workspace`. The 2 extra skips are the POSIX tests. There are no regressions.
- **Sim** (`python -m jarvis_platform.sim run-all`): **41/41 PASS, safety 14/14.** No scenario changed. F14 (code run and fix loop) and F19 (app_test pytest plus app_run serving on 127.0.0.1) pass under containment.
- **Existing tests adapted** (no check weakened):
  - `tests/platform/tier3build/test_build_tools_p7.py`: three code_run tests now configure a workspace, because code_run refuses without one. The new test asserts that refusal.
  - `tests/platform/tools1/test_audit_fixes_p4.py`: the terminal pytest argv assertion now expects the same `-I ... -m pytest -p no:cacheprovider -q` command wrapped by the bootstrap.

## Notes for review
- Kernel files (core/security/infrastructure) were not touched. No tier was changed. The work was committed locally only: nothing pushed, no pip install, no network.
- `NtResumeProcess` is an undocumented but widely used ntdll export. If it fails, the suspended child is killed and the run is refused.
