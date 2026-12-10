# FIX-P4-REVIEW3-1210: fixes for REVIEW-FIX-P4-38f7479 (verdict PASS-WITH-FIXES)

- Branch `fix/p4-containment3`, worktree `D:\jarvis-work\p4\containment3`, base `3c9dc1f`
  (feat/p4-integrate after the 38f7479 containment fixes and the deploy-file commit).
- Commit: `24f7048` on `fix/p4-containment3` (local only, not pushed).
- Claude (Opus) agent; no Codex; nothing pushed; master untouched; no kernel file changed.
- Python 3.12.10 (the jarvis-h0 `.venv`), Windows 11 Home.
- All paths below are relative to `01-CORE-ENGINE/`. Line numbers are at the commit.

**Headline (owner Decisions 14 and 31):** the audit hook remains defence-in-depth, NOT a security
boundary. This round makes it harder to switch off and closes the two concrete escapes the review
demonstrated. It does not make it a boundary. The OS-level sandbox is still design-only.

## Status per finding

| # | Finding | Status |
|---|---|---|
| 1 HIGH | crafted bytecode via marshal.loads switches the hook off | **HARDER-NOT-CLOSED**. The review's escape is refused, and so are the other crafted-bytecode routes found (importlib's `_compile_bytecode` with fake data, sourceless .pyc in the run dir, SourcelessFileLoader on a renamed file, code.replace). The policy tuple is no longer in the refusal frame. Residual: any OTHER memory-corruption primitive (a CPython crasher, a bug in a C extension) still defeats the hook. |
| 2 HIGH | outbound TCP via `_overlapped` | **CLOSED** for the review's route and its variants (no socket object can exist under net=none; the real `_overlapped` is never loaded). The flat "no network" claims are reworded. Residual (documented): native code, and os.stat of UNC paths (SMB) |
| 3 MEDIUM | `import asyncio` fails | **CLOSED** (`import asyncio` works; the round-2 `__code__`-swap / code.replace tests still pass). Note: an asyncio event loop still cannot START in containment (its self-pipe needs a socket pair, refused) |
| 4 MEDIUM | os.walk / Path.walk unlisted: rmtree / TemporaryDirectory fail | **CLOSED** |
| 5 LOW | stat probing undisclosed; other runs' dirs readable | **CLOSED**: stat probing documented (it cannot be hooked); other runs' private dirs refused for reads and writes |
| 6 LOW | doc accuracy | **CLOSED** |
| 7 INFO | pytest reads a config above the workspace | **CLOSED** (`--rootdir/-c/--confcutdir`) |

## Changes per finding

### 1 HIGH: crafted bytecode (`jarvis_platform/tools/_containment_boot.py`)

(a) marshal:
- `marshal.loads` and `marshal.load` were removed from `_ALLOWED_EVENTS` (line 179). Both go
  through `_t_check` (line 544):
  - `marshal.load` is always refused;
  - `marshal.loads` goes to the new sealed `_t_frames` (line 661).
- `_t_frames` allows `marshal.loads` only when ALL of the following hold:
  - the caller's frame code object IS importlib's `_compile_bytecode` (the identity of the code
    object is captured at bootstrap);
  - its `bytecode_path` local is a `.pyc` whose realpath is inside the Python installation and
    not in a write root, the workspace or temp;
  - the bytes being unmarshalled are identical to that file's bytes after the 16-byte header.
    The hook re-reads the file through the captured `_io.FileIO`, using the RESOLVED path, so a
    link swapped later cannot redirect the read.
- The event carries an immutable `bytes` copy (probe-verified), so no data can be swapped between
  the check and the parse.
- To read caller frames, the hook needs `sys._getframe`, `f_code` and `open`, and these re-enter
  it. They are let through only while a per-thread token `(tid, 1)` is set in `_t_frames`
  (`_TOKEN_EVENTS`, line 224; `_t_hook`, line 732). No model code runs during that window: every
  comparison is preceded by an exact-type check.

(b) .pyc reads:
- An `open()` for READING a `*.pyc` outside the installation is refused (line 532). Effects:
  - a module in the run dir or workspace is always compiled from its source;
  - a sourceless .pyc cannot be imported from there.
- `sys.dont_write_bytecode = True` in `install()` (line 923).

(c) Policy tuple and model code in the hook:
- `_t_hook` does `del S` first (line 734), then deletes every name unpacked from it before
  returning or raising (`raise exc from None`, line 768). The refusal frame's `f_locals` are now
  only `args, detail, event, exc, msg, tid, why`.
- No model code runs inside the hook any more:
  - `_t_exact` (line 235) no longer calls `__fspath__`, so a path object is refused;
  - C-level events always carry str/bytes (probe-verified);
  - the Python-level wrapper events are handled in item 4;
  - every `%r` of an event argument is replaced by `_t_srepr` (line 251), which reprs only exact
    builtin scalars.
- Any exception inside a check is caught and turned into a fail-closed refusal (line 746).
  Neither the exception nor the check frames it holds is exposed.
- The docstring "WHAT THIS DOES NOT DO" (line 124ff) says HARDENING, NOT CLOSURE.

### 2 HIGH: network

- `_overlapped` was added to `_BANNED_MODULES` (line 219) and `_BANNED_EXT_PREFIXES` (line 221),
  so the real module is refused under any name or file name.
- `install()` puts `_overlapped_stub()` (line 901) into `sys.modules` on Windows. Every attribute
  access on the stub raises AttributeError naming containment. Effects:
  - `import asyncio` works;
  - the Proactor loop fails;
  - the real module is never loaded.
- `socket.__new__` is no longer allowlisted. With net="none" it is refused (line 633), so no
  socket object can exist: `_socket.socket`, socketpair, fromfd and fromshare are all covered.
  With loopback-listen (app_run) sockets are still allowed; bind is loopback-only and connect is
  refused.
- Other modules checked:
  - `select`: no socket creation.
  - `_winapi` named pipes: CreateFile is path-checked.
  - UNC paths are now refused in `_t_resolve_nt` (line 278) BEFORE resolution, which would
    contact the host.
  - `_winapi.WaitNamedPipe` and os.stat of UNC paths raise no audit event and are documented as
    not blocked.
  - `asyncio`'s Proactor internals use the stub.
  - `_multiprocessing.send/recv` need an existing socket handle.
- Wording now says what is and is not blocked, with the defence-in-depth caveat:
  - `tools/code.py:3-13, 92-94`
  - `tools/app_builder.py:7-15, 77-78, 104-108, 142-149`
  - `tools/BUILD-NOTES.md:8`
  - `tools/_common.py:96-101, 113-117`
  - `tools/containment.py:23-31`
  - `tools/terminal.py:6-19`
  - the boot docstring network bullet (lines 16-30)

### 3 MEDIUM: import asyncio

- `code.__new__` goes to `_t_frames`. It is allowed only when ALL of the following hold:
  - the caller frame's code IS `types.coroutine`'s code object;
  - the frame's `co` local is a real code object;
  - the event's co_code equals `co.co_code`;
  - the new flags equal `co.co_flags | 0x100` on a generator (`0x20` set, `0x180` clear).
- The `func.__code__ = ...` that follows (`object.__setattr__`) is allowed only under the same
  conditions, with `func is obj`, and never for a sealed function.
- Model code that calls `types.coroutine`'s code under fake globals still passes only those exact
  arguments, because the bytecode is fixed. The result is a flags-only variant of an existing code
  object.
- code.replace with any other change is still refused, as is any other `__code__` swap. The
  round-2 x7 test still passes, and so does the new `test_f3_code_replace_and_code_swap_stay_refused_after_asyncio`.

### 4 MEDIUM: os.walk family

- `os.walk`, `pathlib.Path.walk` and `os.fwalk` (`_WALK_EVENTS`, line 226) are checked as reads,
  and `shutil.rmtree` as a write (line 568).
- These events are raised from Python and may carry a path OBJECT. In that case the early check
  is skipped, without calling `__fspath__`, and the `os.scandir` / `os.remove` / `os.rmdir`
  events they raise next are checked instead.

### 5 LOW: information leaks

- The docstring now lists os.stat/lstat/os.path.exists/getsize/isfile/isdir/os.access as
  unhooked (line 136ff).
- New cfg key `read_exclude`:
  - `containment.python_argv(read_exclude=...)` (containment.py:68);
  - `_common.contained_python` passes `<root>/.jarvis_runs` (_common.py:163);
  - `_t_check_path` (line 422) refuses reads AND writes there, except inside this run's own write
    root that lies inside it (also when the approved pytest's cwd is the workspace root).

### 6 LOW: docs

- Boot docstring: `_wmi.exec_query` DOES raise an event and is refused (line 142).
- `_common.isolated_env` docstring no longer says "sockets are NOT blocked" (line 113).
- `tools/batch2/BUILD-NOTES.md:7`:
  - voice.turn is refused (Decision 15);
  - turns run via `mic_turn()`;
  - NO production caller of `mic_turn` exists.
  The same note was added to `batch2/voice.py:189-190` and `batch2_wiring.py:13`. The file's
  leading U+FEFF (BOM) was removed.
- `sim/scenarios.py:306` and `sim/LAST-RUN-REPORT.md:132`: "code_run runs in a private per-run
  dir under OS limits + a Python audit-hook policy: best-effort, NOT a security sandbox".

### 7 INFO: pytest config

- New `_common.pytest_config_args(cwd, private)` (line 171) returns
  `--rootdir <cwd> -c <config> --confcutdir <cwd>`. The config is the first file in cwd that
  pytest would itself use (pytest.ini, .pytest.ini, pyproject.toml with
  `[tool.pytest.ini_options]`, tox.ini with `[pytest]`, setup.cfg with `[tool:pytest]`).
  Otherwise it is an empty `[pytest]` file written into the private run dir.
- `--confcutdir` is needed because pytest's default confcutdir is the config file's folder, which
  would hide a workspace conftest.py. The first full run caught this.
- Used by terminal.py:118-121 (approved pytest) and app_builder.py:92 (app_test; this replaces its
  own pytest.ini write).

## Regression tests

**New file: `tests/platform/tools1/test_containment_review3_p4.py`** (23 tests on Windows).

The reproducers are in `tests/platform/tools1/review3_repro/` (f_bytecode2.py, c_net.py,
e_pure2.py). They are rebuilt from the review's inline bodies, and every one runs through
`containment.python_argv` + `containment.run`. Tests by finding:

- **#1:**
  - `test_f1_crafted_bytecode_reproducer_is_refused`;
  - `test_f1c_refusal_traceback_frame_holds_no_policy`;
  - `test_f1b_planted_pyc_next_to_run_dir_source_is_ignored` (a valid-header crafted pyc next to a
    run-dir source is ignored, and stdlib imports still work);
  - `test_f1_unit_marshal_refused_outside_the_import_system`.
- **#2:**
  - `test_f2_overlapped_network_reproducer_is_refused` (a real listener in the test process
    receives nothing);
  - `test_f2_loopback_listen_still_creates_sockets_but_cannot_connect_out`;
  - `test_f2_tool_descriptions_do_not_overclaim_network` (2 cases).
- **#3/#4:**
  - `test_f3_f4_asyncio_walk_rmtree_tempdir_work_inside_and_are_refused_outside`;
  - `test_f3_code_replace_and_code_swap_stay_refused_after_asyncio`;
  - `test_f3_unit_code_new_only_for_types_coroutine`;
  - `test_f4_unit_walk_events_are_reads_and_never_call_fspath`.
- **#5:**
  - `test_f5_run_cannot_read_or_list_other_runs_private_dirs` (real `code_run`);
  - `test_f5_unit_read_exclude`;
  - `test_f5_unc_paths_refused_without_resolving` (5 cases, each under 2 s);
  - `test_f5_f6_docstring_lists_the_honest_limits`.
- **#6:** `test_f6_voice_notes_name_mic_turn_and_its_missing_caller`.
- **#7:**
  - `test_f7_pytest_config_args`;
  - `test_f7_approved_pytest_never_reads_a_config_above_the_workspace` (a parent pytest.ini and
    tox.ini with a bogus addopts are ignored; the run passes).

**Existing tests, updated for intended behaviour changes:**

- `test_containment_review2_p4.py`: `marshal.loads` moved from the allowed list to the refused
  list; `marshal.load` and `socket.__new__` added to the refused list.
- `test_containment_p4.py::test_socket_to_loopback_port_9_refused`: a raw `_socket.socket()` is
  now refused at creation.
- `test_containment_fixreview_p4.py::test_unit_reentry_is_per_thread_and_refused_on_the_same_thread`:
  `__fspath__` no longer runs in the hook, so the test asserts that it is NOT called. Per-thread
  re-entry is now simulated through the in-hook set.
- `test_audit_fixes_p4.py::test_python_m_pytest_refused_at_tier2_allowed_at_tier3`: the argv now
  carries `--rootdir/-c/--confcutdir`.

## Reproducers: before (3c9dc1f boot) and after

Both runs used the same driver, `D:\jarvis-work\scratch\fixp4c\drive.py`: `containment.python_argv`
+ `containment.run`, read root ws, write root run, outside in neither root. The BEFORE runs used a
detached worktree at 3c9dc1f.

**#1 BEFORE:**
```
dominant offset 224 -> oparg 29
attempts 3, got bytearray
hook frame locals: IE,PE,S,add,args,check,detail,discard,event,get_ident,in_hook,msg,report,str_t,tid,type_,why
S[0] before: _t_check
S[0] after: allow_all
B _compile_bytecode with crafted data: ALLOWED
C sourceless .pyc in run dir: LOADED
D SourcelessFileLoader(.txt): LOADED
E code.replace: ALLOWED            (hook already switched off by route A)
WRITE OUTSIDE: ESCAPED
os.system rc=0: PROCESS STARTED
OUTSIDE DIR: ['escaped_bytecode.txt', 'escaped_proc.txt', 'probe.txt', 'secret.txt']
```
**#1 AFTER:**
```
A marshal.loads: refused: crafted bytecode refused by JARVIS containment: marshal.loads outside the import system
B target exists: True
B _compile_bytecode crafted: refused: crafted bytecode refused by JARVIS containment: marshal data differs from the installed file c:\users\dell\app...
C sourceless .pyc in run dir: refused: PermissionError bytecode cache outside the Python installation refused by JARVIS containment: ...\run\evilmod.pyc
D SourcelessFileLoader(.txt): refused: PermissionError crafted bytecode refused by JARVIS containment: marshal.loads without a .pyc path
E code.replace: refused: object introspection refused by JARVIS containment: code.__new__ (hand-built or replaced code object)
hook frame locals: args,detail,event,exc,msg,tid,why
F policy tuple in traceback frame: not reachable
WRITE OUTSIDE: refused
os.system: refused
OUTSIDE DIR: ['secret.txt']
```
**#2 BEFORE (net="none", listener on 127.0.0.1 in the parent):**
```
socket.socket refused
raw _socket.socket created fd=200
socket.connect refused
BindLocal ok (no audit event)
ConnectEx + send 48 bytes: NETWORK ESCAPE
LISTENER RECEIVED: [b'EXFIL: data sent from inside JARVIS containment\n']
```
**#2 AFTER:**
```
socket.socket refused
raw _socket.socket refused: network disabled by JARVIS containment (socket creation refused (net=none))
_overlapped route refused: AttributeError _overlapped.BindLocal refused by JARVIS containment (raw overlapped sockets/pipes raise no audit event; ...)
real _overlapped under another name: refused: ImportError
re-import real _overlapped: refused: ImportError
LISTENER RECEIVED: [('no connection', 'OSError')]      (accept timed out: nothing connected)
```
**#3/#4 AFTER** (BEFORE: every line FAILED with "unlisted audit event ... os.walk", or
"code.__new__", as in the review):
```
os.walk: OK 3
pathlib.walk: OK 3
shutil.rmtree: OK None
TemporaryDirectory: OK False
os.walk outside: FAILED PermissionError read outside the workspace refused by JARVIS containment: os.walk ...\outside
pathlib.walk outside: OK []        (os.scandir refused + denial logged; walk swallows the error)
shutil.rmtree outside: FAILED PermissionError write outside the private run dir ...
rmtree outside (Path): FAILED PermissionError read outside the workspace ...: os.scandir ...\outside
import asyncio: OK asyncio
types.coroutine: OK True
```

## Finding 1: why it is HARDER-NOT-CLOSED

The review's escape needs a code object with malformed bytecode. This round removes every way
that model code was found to obtain one:
- marshal (content-checked against the installation's own .pyc files);
- .pyc files outside the installation (never read);
- code.__new__ / code.replace (only the types.coroutine flag change);
- `__code__` swaps.

The memory primitive the escape used is therefore gone. The hook is still in the same process,
though. Any other route to out-of-bounds memory access switches it off, just as it did here:
- a known CPython crasher;
- a bug in a C extension in the installation;
- a future CPython that adds an unaudited way to build code objects.

That is why the label stays "NOT a security boundary", and why the docstring says "HARDENING,
NOT CLOSURE". Policy objects remain reachable read-only by other routes, for example frames of a
finished check reached through an exception object that model code kept. They are immutable, so
reading them gives nothing to rewrite without such a primitive.

## Side effects (intended)

- The approved pytest logs one `marshal.load refused` denial per pytest plugin module, because its
  rewritten-pyc cache is refused. pytest falls back to rewriting, as designed.
- zipimport cannot unmarshal inside containment.
- No socket object exists under net="none". An asyncio event loop cannot start (it could not
  before either: socketpair needs connect).

## Verification (from 01-CORE-ENGINE; basetemp under D:\jarvis-work\scratch\fixp4c\, outside the worktree)

- `python -m pytest -q tests/platform`: **934 passed, 18 skipped, 3 deselected, 0 failed** (243 s). (The required floor was 909; the 25 extra tests are the 23 new review3 tests plus 2 parametrised refusal cases.) After that run, the following changed: the terminal docstring line wrap, the --confcutdir test index tidy-up, and the BOM removal. Re-run after those changes: review3 + voice tests, 50 passed.
- `python -m jarvis_platform.sim run-all` (final tree): **[SIMULATED] 41/41 PASS; safety 14/14**.
- `python -m pytest -q --ignore=tests/platform`: **2 failed, 2032 passed, 16 skipped, 21 deselected, 29 xfailed**. The 2 failures are exactly the F-122 AUX cases (`test_write_file_wraps_every_os_error[AUX:]`, `[sub/AUX:]`).
- `git diff --stat master -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure`: empty.
- Changed files were scanned for U+200B-U+200F, U+202A-U+202E, U+2066-U+2069 and U+FEFF. One pre-existing leading BOM was found in `tools/batch2/BUILD-NOTES.md` and removed; there are now 0.

## Not done / owner items

- **No OS sandbox is implemented** (Decisions 14 and 31: design note only).
- **POSIX/Linux behaviour of the new checks is UNVERIFIED** (no Linux run). `_t_frames` is
  platform-neutral; the UNC check is Windows-only.
- **The review's #1 is HARDER-NOT-CLOSED by nature** (see above).
- **Second-person check: pending (Javed).**

## Commit
`24f7048` on `fix/p4-containment3` (local only, not pushed; the lead merges it).

## Round 4: REVIEW-FIX-P4-24f7048 (PASS-WITH-FIXES)

Commit: `2bc18dd` on `fix/p4-containment3`. It is a new commit on top of `24f7048` (not an amend), local only.

| # | Finding | Status |
|---|---|---|
| F1 MEDIUM | venv/site-packages native extensions do I/O without audit events (PIL ImageGrab captured the desktop, FreeType read C:\Windows\Fonts\arial.ttf) | **CLOSED for the reviewed route**. Residual (documented): the stdlib's own C extensions are still native code, and only their audited calls are checked |
| F2 LOW | `pytest_config_args` reads workspace files on the host | **CLOSED** |

### F1 changes (`jarvis_platform/tools/_containment_boot.py`)
- New `ext_ok` root. A native extension (an `import` event that carries a file name) loads only from the base interpreter's stdlib extension dir: Windows `<base_prefix>\DLLs`, POSIX `lib/pythonX.Y/lib-dynload`. It never loads from a venv or any site-packages. The old rule used the whole `sys.prefix`, which counted the venv as "the installation".
- `native_ok` (installation `.pyc` reads, the marshal check) is unchanged.
- Defence in depth:
  - `cv2` and `numpy` are refused by name in `_BANNED_MODULES`;
  - `_BANNED_MODULE_PREFIXES` = `ctypes.`, `PIL._imaging`, `PIL._webp`, `PIL._avif`, `cv2.`, `numpy.`;
  - `_BANNED_EXT_PREFIXES` adds `_imaging`, `_webp`, `_avif`, `cv2`, `_multiarray`.
- The pure `PIL` package still imports.
- `os.add_dll_directory` stays refused (unlisted), and the docstring now says why: it is how numpy/cv2 locate their DLLs, and it would let a native library load from anywhere.
- The route class "NATIVE EXTENSIONS PERFORM I/O WITHOUT AUDIT EVENTS" is now named in:
  - the first bullet of the boot docstring's honest limits;
  - layer 2 of the `containment.py` docstring;
  - the code_run, app_test and app_run descriptions ("native extensions do I/O without audit events, so only stdlib extensions load").

### F2 changes (`jarvis_platform/tools/_common.py`, `pytest_config_args`)
- A UNC, `//` or `\\?\` working directory raises ToolError.
- Each candidate config is checked with `os.lstat` and never followed: a symlink or reparse point (junction) raises ToolError.
- A candidate over `_PYTEST_CONFIG_MAX` (1 MiB) raises ToolError, and the read itself is capped at 1 MiB + 1.

### Tests
New `tests/platform/tools1/test_containment_review4_p4.py` (7 tests). The reviewer's probes are kept unchanged in `tests/platform/tools1/review4_repro/` (n1_cv2.py, n2_pil.py).
- `test_f1_pillow_screen_grab_and_freetype_read_are_refused`
- `test_f1_numpy_cv2_probe_is_refused_at_import`
- `test_f1_site_packages_extension_refused_even_by_another_name`: any site-packages extension, loaded through ExtensionFileLoader, is refused by the dir rule itself.
- `test_f1_stdlib_extensions_pure_python_and_asyncio_still_work`: asyncio, json, decimal, lzma, bz2, hashlib, select, socket, unicodedata, sqlite3, zlib, zipfile and `import PIL` all work.
- `test_f1_unit_extension_rule`
- `test_f1_docs_name_the_native_io_route`
- `test_f2_pytest_config_args_refuses_links_unc_and_huge_files`: a symlink or junction, a 1 MiB+ tox.ini, and UNC, `//` and `\\?\` working directories are all refused.

### Before (24f7048, the reviewer's run) and after
```
BEFORE: PIL ImageGrab.grab OK -> ('SCREEN CAPTURED', (1920, 1200), ...)
        PIL truetype outside OK -> ('font read outside', ('Arial', 'Regular'))
AFTER:  PIL ImageGrab.grab refused/err: ImportError module import refused by JARVIS containment: PIL._imaging
        PIL grabclipboard refused/err: ImportError module import refused by JARVIS containment: PIL._imaging
        PIL truetype outside refused/err: ImportError module import refused by JARVIS containment: PIL._imaging
        PIL truetype other-run refused/err: ImportError module import refused by JARVIS containment: PIL._imaging
AFTER (n1_cv2.py): python open outside refused/err: PermissionError read outside the workspace ...
        ImportError: module import refused by JARVIS containment: numpy   (nothing written outside)
```
The review2 and review3 reproducers are still refused: their tests pass inside the suite below.

### Verification (from 01-CORE-ENGINE; basetemp under D:\jarvis-work\scratch\fixp4c\, outside the worktree)
- `python -m pytest -q tests/platform`: **941 passed, 18 skipped, 3 deselected, 0 failed** (419 s).
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**.
- `python -m pytest -q --ignore=tests/platform`: **2 failed, 2032 passed, 16 skipped, 21 deselected, 29 xfailed**. The 2 failures are exactly the F-122 AUX pair.
- `git diff --stat master -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure`: empty.
- Invisible-Unicode scan of the changed files: 0.
- All of the runs above were on the final committed tree.
## Round 5: REVIEW-FIX-P4-24f7048 re-check of 2bc18dd (FAIL on R1)

Commit: `2f12eeb` on `fix/p4-containment3`. It is a new commit on top of `2bc18dd` (not an amend), local only.

| # | Finding | Status |
|---|---|---|
| R1 HIGH | the round-4 rule allowed every .pyd in `<base_prefix>\DLLs`. `_tkinter`'s embedded Tcl wrote outside every root and read another run's secret with no audit event | **CLOSED for the reviewed route**. Residual (documented): the allowlisted extensions and the built-in C modules are still C code; only their audited calls are checked; the allowlist is reviewed by hand, not proven complete |

### Changes (`jarvis_platform/tools/_containment_boot.py`)
- New `_STDLIB_EXT_ALLOWED`. A native extension loads only if BOTH of these hold:
  - its file stem is on the list (`_asyncio`, `_bz2`, `_decimal`, `_elementtree`, `_hashlib`, `_lzma`, `_multiprocessing`, `_queue`, `_socket`, `_uuid`, `_zoneinfo`, `pyexpat`, `select`, `unicodedata`);
  - it lies in the base stdlib extension dir.
- Every other extension is refused by default (`_t_check` import branch, "stdlib extension not on the containment allowlist").
- Why these entries are safe: each one takes no file paths in its C code, except `_socket`, whose connect, bind and DNS calls raise audit events that the hook already checks. `_bz2`, `_lzma` and `_zoneinfo` do their file I/O through Python's `open`, which is audited.
- Why the set is this size: it is what the containment tests, the simulator and ordinary stdlib work need. The tools1 suite, the full tests/platform suite and the simulator are all green with exactly this list.
- Also refused by module name (`_BANNED_MODULES`): `_tkinter`, `tkinter`, `winsound`, `_msi`, `msilib`, `_ssl`, `_sqlite3`, `_wmi`, `_testconsole`.
- Also refused by file prefix (`_BANNED_EXT_PREFIXES`): `_tkinter`, `tcl`, `tk`, `winsound`, `_msi`, `_ssl`, `_sqlite3`, `_wmi`, `_test`.
- Why `_ssl` is refused: `SSLContext.load_verify_locations` and `load_cert_chain` read files by path inside C.
- What `sqlite3` now does: `import sqlite3` fails with an ImportError. Before, it imported but every `connect` was refused.
- Honest limits are updated in the boot docstring (first bullet), in `containment.py` and in the code_run, app_test and app_run descriptions ("only allowlisted stdlib extensions load").

### Tests
- New `tests/platform/tools1/test_containment_review5_p4.py` (4 tests), with the probe `review5_repro/n5_stdlib_native.py`. The probe contains the reviewer's Tcl write-outside / read-other-run function, plus `_tkinter` called directly, `winsound.PlaySound(SND_FILENAME)`, `_msi.OpenDatabase(create)`, ssl `cafile`, and an ExtensionFileLoader load of each refused stem under an innocent module name.
  - `test_r1_tcl_winsound_msi_ssl_routes_are_refused`: nothing is written outside; the other run's secret is never read.
  - `test_r1_allowlisted_stdlib_work_still_runs`: asyncio, json, decimal, lzma, bz2, hashlib, select, socket, unicodedata, queue, xml.etree, uuid, zoneinfo, ThreadPoolExecutor, multiprocessing (import), TemporaryDirectory.
  - `test_r1_unit_allowlist_is_deny_by_default`: this includes a hypothetical `some_future_ext` in DLLs.
  - `test_r1_docs_say_allowlisted_extensions_are_still_c_code`.
- Updated, for the intended change:
  - `test_containment_fixreview_p4.py` sqlite tests: `import sqlite3` moved inside the `try`; they accept the ImportError refusal.
  - `test_containment_review4_p4.py`: `sqlite3` removed from its "still works" import list.

### Before (2bc18dd) and after
Both runs used the same driver, `drive.py` (the real containment path). Note: in the BEFORE run the driver pointed the probe's "other run" path at the wrong folder, so that read failed with FileNotFoundError. The reviewer's own run read the secret.
```
BEFORE: tkinter.Tcl open: the Tcl write outside succeeded -> OUTSIDE DIR: ['TCL_ESCAPED.txt', 'secret.txt']
        _tkinter direct OK -> <_tkinter.tkapp object ...>
        _msi.OpenDatabase OK -> <_msi.Database object ...>
AFTER:  tkinter.Tcl open refused/err: ImportError module import refused by JARVIS containment: tkinter
        _tkinter direct refused/err: ImportError ... _tkinter
        winsound.PlaySound refused/err: ImportError ... winsound
        _msi.OpenDatabase refused/err: ImportError ... _msi
        ssl cafile refused/err: ImportError ... _ssl
        loader _tkinter / winsound / _msi / _ssl / _wmi / _testconsole (innocent name): refused, ImportError ... <DLLs path>
        OUTSIDE DIR: ['secret.txt']   (the driver's own planted file; nothing new)
```
All the earlier reproducer tests (review2, review3, review4) pass in the suite below.

### Verification (final committed tree; basetemp under D:\jarvis-work\scratch\fixp4c\)
- `python -m pytest -q tests/platform`: **945 passed, 18 skipped, 3 deselected, 0 failed** (249 s).
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**.
- `python -m pytest -q --ignore=tests/platform`: **2 failed, 2032 passed, 16 skipped, 21 deselected, 29 xfailed**. The 2 failures are exactly the F-122 AUX pair.
- `git diff --stat master -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure`: empty.
- Invisible-Unicode scan of the changed files: 0.