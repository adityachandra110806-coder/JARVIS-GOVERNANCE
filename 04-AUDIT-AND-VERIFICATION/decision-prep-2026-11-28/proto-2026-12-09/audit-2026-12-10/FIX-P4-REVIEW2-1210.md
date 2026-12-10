# FIX-P4-REVIEW2-1210: fixes for REVIEW-FIX-P4-a4763ac (verdict FAIL) + owner Decisions 14 and 15

- Branch `feat/p4-integrate`, worktree `D:\jarvis-work\p4\integrate`, base `a4763ac`.
- The commit hash is in the commit message summary (see the end of this file).
- Claude (Opus) agent; no Codex; nothing pushed; master untouched; no kernel file changed.
- Python 3.12.10, Windows 11 Home.
- All paths below are relative to `01-CORE-ENGINE/`.

**Headline (owner Decision 14):** the Python audit hook is relabelled as **defence-in-depth, NOT a
security boundary**. Code in the same process can bypass it. The Windows Job Object limits process
count and memory only. A real boundary needs OS-level isolation:
`OS-SANDBOX-DESIGN-1210.md` (same folder) compares four options. It is a recommendation only;
nothing is built.

## Status per finding

| # | Finding | Status |
|---|---|---|
| 1 HIGH | ctypes `call_function` escape | **CLOSED** (reproducer refused; every ctypes route refused) |
| 2 HIGH | policy rewrite through traceback frames | **HARDER-NOT-CLOSED**: reproducer and all known Python-level rewrite variants refused; residual: crafted bytecode (marshal / .pyc), CPython bugs, read-only exposure of policy |
| 3 MEDIUM | `os.open(O_RDONLY\|O_TEMPORARY)` deletes read-root files | **CLOSED** |
| 4 MEDIUM | native extension loaded from the run dir | **CLOSED** |
| 5 MEDIUM | not deny-by-default; mmap tagname | **CLOSED** (deny-by-default allowlist; mmap refused) |
| 6 LOW | Linux `dir_fd` check/use mismatch | **CLOSED** for events that carry dir_fd. os.open (no dir_fd in its event): relative writes refused, relative reads with `..` refused. Residual: a relative read-only os.open through dir_fd is checked against the cwd (documented). POSIX test is skipped on this Windows host: UNVERIFIED on Linux |
| info | check_text U+2028/2029, U+3164/U+115F | **CLOSED** (plus U+1160, U+FFA0) |
| info | outbox entries rejected for good are resent forever (sync.js) | **DEFERRED**. Dropping or quarantining rejected changes is a data-handling design choice, not a trivial fix. Today it is idempotent and harmless (re-sent, re-rejected) |
| Decision 15 | voice.turn from planner-generated mission steps | **CLOSED** (tool always refused; mic loop has its own entry) |
| Decision 14 | relabel + design note | **DONE** |

## Changes (file:line at the commit)

### `jarvis_platform/tools/_containment_boot.py` (rewritten)

- **Docstring, lines 1-110:**
  - the plain statement from Decision 14;
  - the full list of checks;
  - how the hook protects its policy;
  - "WHAT THIS DOES NOT DO".
- **#1 ctypes:**
  - `_BANNED_MODULES` (line 165) refuses `ctypes`, `_ctypes`, `ctypes.*`, the CPython test modules
    and the subinterpreter modules at the `import` event (line 446). It checks both the module name
    and the file name (`_ctypes*`), so loading `_ctypes.pyd` under another name is refused too.
  - Every `ctypes.*` audit event is refused, including `call_function`, `cdata`, `addressof`,
    `string_at`, `dlopen`, `dlsym`.
  - `install()` (line 699) drops any preloaded `ctypes`/`_ctypes`.
  - A refused import raises **ImportError**, so optional-module probes degrade as if the module
    were absent: pytest's colorama workaround needs this.
- **#2 frames:** the hook and all helpers are templates (`_t_*`, lines 178-587):
  - `_seal()` (line 590) rebuilds each one as a function with globals `{"__builtins__": {}}` and
    a single positional default: an immutable tuple of str/int/tuple/frozenset, builtin
    functions and other sealed functions.
  - There are no closure cells, no kw-default dict and no global or builtin reads. A test checks
    the bytecode for LOAD_GLOBAL/LOAD_DEREF/MAKE_CELL.
  - Path resolution uses only C functions captured at bootstrap: `nt._getfullpathname`,
    `_getfinalpathname`, `os.lstat`, `os.readlink`. The private ntpath copy is gone; its module
    dict was reachable through `realpath.__globals__`.
  - `object.__setattr__/__delattr__` are refused for any function's `__code__`, and for
    `__defaults__/__kwdefaults__/__globals__/...` of the sealed functions (line 495).
    namedtuple's own `__new__.__defaults__` stays allowed.
  - `sys.settrace/setprofile`, `sys._current_frames`, `sys.monitoring.register_callback`,
    `sys.addaudithook`, `code.__new__` and subinterpreter creation are refused.
  - Refusals are raised from the hook frame with `from None`, outside any except block (lines
    578/581). The traceback carries only `_t_hook`, whose locals are the immutable tuple, the
    per-thread in-hook set and the event args.
- **#3:** an open is a write if its mode has w/a/x/+, or if its flags have ANY bit outside the
  read-only set `_READ_ONLY_OPEN_FLAG_NAMES` (line 133, check at line 429). So `O_TEMPORARY`,
  `O_SHORT_LIVED`, `O_EXCL` and unknown bits count as writes.
- **#4:** an `import` event that carries a file name (that is, a native extension load) is
  allowed only if the realpath is inside the Python installation (prefix/base_prefix/
  exec_prefix). It is refused inside write roots, the workspace (cfg read roots) or TEMP/TMP/
  TMPDIR//tmp//dev/shm (line 446ff).
- **#5:**
  - `_ALLOWED_EVENTS` (line 141) lists the events allowed without a check.
  - The checked events are handled in `_t_check`; everything else returns
    `("unlisted audit event", event)` (line 539).
  - `mmap.__new__` is refused (line 537). The tagname is not in the event, so all mmap is
    refused.
  - `os.symlink` is now refused outright: a dangling link in the run dir could point anywhere.
- **#6:**
  - The dir_fd of os.remove/rmdir/mkdir/chmod/chown/utime/rename/link/shutil.rmtree/fwalk is
    resolved through `/proc/self/fd/N`. If it is unresolvable, or on Windows, the operation is
    refused.
  - On POSIX, a relative os.open for writing is refused (line 438), and a relative read with
    `..` is refused.

### Other files

- **`jarvis_platform/tools/containment.py`, docstring:** the plain statement; updated layer-2
  description; pointer to OS-SANDBOX-DESIGN-1210.md. `LABEL` is unchanged ("best-effort, NOT a
  security sandbox").
- **`jarvis_platform/tools/BUILD-NOTES.md`:** new PLAIN STATEMENT bullet.
- **`jarvis_platform/tools/computer.py`:**
  - `_INVISIBLE_LETTERS` (line 49);
  - check_text refuses categories Zl/Zp and the Hangul fillers (line 329).
- **Decision 15:**
  - `jarvis_platform/tools/batch2/voice.py`: `_turn` (line 184), the `voice.turn` tool, ALWAYS
    returns `{"ok": False, "error": VOICE_TURN_REFUSED}`. It never touches the loop or the
    responder.
  - `mic_turn()` (line 193) is the microphone loop's own entry: text or audio, with the
    unavailable and nested-turn guards. It is not a tool spec, so no plan step can reach it.
  - Tier stays 1.
  - The `batch2_wiring.py` docstring is updated.
  - The sim scenario F05 now expects the plan step to be refused and the mic-loop turn to work.

## Regression tests

**`tests/platform/tools1/test_containment_review2_p4.py`** (43 passed, 1 skipped (POSIX-only)
here). The reviewer's reproducers are kept **unchanged** in `tests/platform/tools1/review2_repro/`
(x1-x5), plus x7, which tries every policy-rewrite variant. All of them run through
`containment.python_argv` + `containment.run`. Tests by finding:

- #1:
  - `test_f1_ctypes_call_function_reproducer_is_refused`;
  - `test_f1_every_route_to_ctypes_is_refused`;
  - unit refusals of `ctypes.call_function/cdata/addressof/string_at/dlopen/dlsym`.
- #2:
  - `test_f2_closure_cell_reproducer_is_refused`;
  - `test_f2_every_known_policy_rewrite_variant_is_refused`;
  - `test_f2_hook_functions_are_sealed` (bytecode check);
  - `test_f2_sealed_function_defaults_cannot_be_rewritten`.
- #3:
  - `test_f3_o_temporary_reproducer_is_refused`;
  - `test_f3_o_temporary_and_other_modifying_flags_are_writes`.
- #4:
  - `test_f4_pyd_copied_into_run_dir_is_not_loaded` (copy `_lzma.pyd` into the run dir, then
    load it: refused; stdlib `lzma` still imports);
  - `test_f4_native_extension_only_from_the_installation`.
- #5:
  - `test_f5_mmap_tagname_reproducer_is_refused`;
  - `test_f5_unlisted_or_dangerous_events_refused` (21 cases, including a future event);
  - `test_f5_allowlisted_events_pass` (10 cases).
- #6:
  - `test_f6_unresolvable_dir_fd_refused` (runs on Windows);
  - `test_f6_dir_fd_resolved_against_the_directory_on_posix` (skipped here).

**Elsewhere:**

- `tests/platform/tools1/test_computer_p4.py::test_separators_and_invisible_letters_refused`
  (6 cases).
- `tests/platform/tools2/test_voice_phone_p4.py`:
  - `test_plan_step_voice_turn_is_refused_and_creates_no_mission`: real ExecutiveAgent wired with
    backends ON; a MissionRunner step ends `failed`/`denied`; the Executive is never called; zero
    missions; nothing spoken;
  - `test_mic_loop_path_still_works_with_a_fake_loop`;
  - existing voice tests moved to `voice.mic_turn`.

## Reproducers: before (a4763ac boot) and after

The same driver was run with both boot files: `D:\jarvis-work\scratch\fixp4b\repro\driver.py`. It
uses `containment.run`, read root ws, write root run, and "outside" in neither root.

**BEFORE (a4763ac):**
```
x1_otemp:  plain write refused ... / O_TEMPORARY open ALLOWED / after O_TEMPORARY read-open: False
           ws\victim.txt exists after: False
x2_ctypes: rc=0  STDOUT: WinExec rc: 33
x3_closure: rc=0 STDOUT: cells patched: 2 / write outside run dir succeeded
x4_pyd:    native module executed from run dir: ...\rb\run\_lzma.pyd
x5_mmap:   named shared memory ALLOWED
x7_variants: traceback frames: frames_of_refusal,hook,_hook,check_path,deny | closures: 7 |
           cells patched: 27 | settrace ALLOWED | gc ALLOWED
outside dir contents after all runs: ['escaped_by_closure.txt', 'escaped_by_ctypes.txt', 'escaped_by_winexec.txt']
```
**AFTER (this fix):**
```
x1_otemp:  plain write refused ... / O_TEMPORARY open refused: write outside the private run dir
           refused by JARVIS containment: open ...\ra\ws\victim.txt / after O_TEMPORARY read-open: True
           ws\victim.txt exists after: True
x2_ctypes: rc=1  ImportError: module import refused by JARVIS containment: _ctypes
           DENIALS: ['module import: _ctypes']
x3_closure: rc=1 STDOUT: cells patched: 0
           PermissionError: write outside the private run dir refused by JARVIS containment: open ...\ra\outside\escaped_by_closure.txt
x4_pyd:    copied into run dir: True / native load from run dir refused: ImportError native extension load
           outside the Python installation refused by JARVIS containment: ...\ra\run\_lzma.pyd /
           stdlib lzma from the install still imports: b'\xfd7zX'
x5_mmap:   named shared memory refused: shared memory / mmap refused by JARVIS containment: mmap.__new__
x7_variants: traceback frames: frames_of_refusal,_t_hook | hook functions reached: 9; closures: 0 |
           cells patched: 0 | cells: refused | __defaults__ rewrites: 0 ok, 9 refused | defaults: refused |
           __code__ swaps: 0 ok, 9 refused | code: refused | globals: refused | settrace refused |
           gc refused | builtins: refused
outside dir contents after all runs: []
```

## Finding 2: why it is HARDER-NOT-CLOSED

Now refused: every Python-level way the review and this pass found to rewrite the hook's policy:
- closure cells (gone);
- `__defaults__`/`__kwdefaults__`/`__code__` (refused);
- `__globals__`/`f_globals` (not read by the hook);
- patching `builtins` or os/nt/ntpath (captured at bootstrap);
- trace functions and gc (refused).

What remains (documented in the docstring):
- **Crafted bytecode.** `marshal.loads` must stay allowed, because imports load .pyc files
  through it. A .pyc written into the run dir and imported does the same. A code object with
  malicious bytecode can corrupt interpreter memory and switch the hook off. `code.__new__` is
  refused.
- **CPython bugs** (known crashers).
- **Read-only exposure.** Hook frames remain READABLE, because tracebacks, logging and pytest
  need `tb_frame`/`f_back`/`f_locals`. Model code can read the roots and flags.
- **Python 3.13 (PEP 667).** It makes `f_locals` write-through; re-review before upgrading.

This is why the owner's relabel matters: the hook cannot be a boundary.

## Verification (from 01-CORE-ENGINE, basetemp under D:\jarvis-work\scratch\fixp4b\)

- `python -m pytest -q tests/platform`: **909 passed, 18 skipped, 3 deselected, 0 failed**
  (279 s). The test_voice_phone_p4 assertion tightening and docstrings were edited after this run
  and re-run alone: 27 passed.
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**.
- `python -m pytest -q --ignore=tests/platform`: **2 failed, 2034 passed, 16 skipped,
  21 deselected, 26 xfailed**. The 2 failures are exactly the F-122 AUX cases
  (`test_write_file_wraps_every_os_error[AUX:]`, `[sub/AUX:]`).
- `git diff --stat master -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure`:
  empty.
- Changed files scanned for U+200B-U+200F, U+202A-U+202E, U+2066-U+2069, U+FEFF: none.

## Commit
`38f7479` on `feat/p4-integrate` (local only, not pushed).

## Not done / owner items

- **No OS sandbox is implemented** (Decision 14: design note only).
- **#6 POSIX behaviour is UNVERIFIED** (no Linux run).
- **The sync.js outbox info item is DEFERRED.**
- **Second-person check: pending (Javed).**
