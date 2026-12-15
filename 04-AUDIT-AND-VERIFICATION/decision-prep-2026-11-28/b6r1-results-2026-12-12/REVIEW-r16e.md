# REVIEW-r16e: commit aa265c2 (test_lr_2 reads /proc/self/environ)

Reviewer: Claude (Opus), independent, read-only (did not write aa265c2). Worktree D:\jarvis-work\b6r1\final, branch b6r1/integration-final, parent b4a6f08.

## Verdict: PASS

No blocking findings. Two non-blocking notes (N1, N2) below.

## (1) Cause and /proc/self/environ semantics

- Evidence RUN\out\steps\22-D-IL-LIN-LR.out:90-95: `Left contains 1 more item: {'LC_CTYPE': 'C.UTF-8'}`. The value `C.UTF-8` in `LC_CTYPE` with only PATH passed is exactly the PEP 538 signature (CPython `_Py_CoerceLegacyLocale` -> `_coerce_default_locale_settings` -> `setenv("LC_CTYPE", "C.UTF-8", 1)`). Nothing in run_bounded adds it (it forwards `env` to `subprocess.Popen` unchanged, per DIAG-LIN-1215 s2 and RESULT-r16e).
- Under -I: -I implies -E, which only stops reading `PYTHONCOERCECLOCALE`. In CPython 3.12 `preconfig_init_coerce_c_locale`, with `coerce_c_locale` left at -1 and `configure_locale` on (default for the `python3` binary), coercion is enabled whenever `_Py_LegacyLocaleDetected()` is true (LC_CTYPE is C/POSIX, LC_ALL unset). With env {PATH} only, that is the case. So the cause holds under `-I -B -S`, and the VM evidence matches it.
- /proc/<pid>/environ (`environ_read` in fs/proc/base.c) copies process memory between `mm->env_start` and `mm->env_end`. execve sets that range to the env strings it copied onto the new stack. glibc `setenv`/`__add_to_environ` never writes into that area. For a new name it malloc's a new "NAME=value" string and a new or realloc'd `environ` pointer array (`last_environ`). For an existing name it swaps the pointer to a new string. It only ever changes pointers and heap memory, never the original string bytes, and the env_start/env_end range does not move. So after coercion /proc/self/environ still shows exactly the block execve received, and `os.environ` (built from `environ` after coercion) shows the extra variable. That is the observed difference.
- Caveat (theoretical, not applicable): a process can overwrite its own env area or move it with prctl(PR_SET_MM_ENV_*), which needs CAP_SYS_RESOURCE. CPython does neither, and the probe has empty capability sets (asserted on the same run).
- Not run on Linux here: WSL2 cannot start on this host (virtualization off). This conclusion rests on the VM evidence plus the kernel and glibc semantics above.

## (2) Claim strength and parse strictness

- The assertion is unchanged (`result["env"] == {"PATH": "/usr/bin:/bin"}`, test line 276). It now measures what run_bounded and Popen handed to execve, which is the product's claim. Before, it measured the probe interpreter's own startup mutations. This is not a weakening: any variable the product passes is in the execve block and still fails the test.
- I re-ran the builder simulation (r16e\sim.py, on a scratch copy of the file) and checked the logic by hand:
  - exactly PATH passes.
  - A leaked HOME fails, and so does an LC_CTYPE that execve really passed.
  - An empty environ fails (JSON is emitted with `{}`, so the assertion fails).
  - Each of these makes the probe refuse to print JSON, so `json.loads` fails: a duplicate name (the `len(env) != len(entries)` check), an '='-less entry (ValueError), an empty middle entry (ValueError), a missing NUL terminator (SystemExit), an unreadable file (OSError).
  - Only the terminator's trailing empty split is dropped (`[:-1]`). surrogateescape keeps non-UTF-8 bytes distinct, so they cannot compare equal.
- fd assertion unaffected: `fds` is listed (test line 247) before `/proc/self/environ` is opened (line 253), and the `with` block closes it.
- Python validity: the comment lines sit between implicitly concatenated literals inside parentheses, which is valid. The file collects cleanly.

## (3) Diff scope and inventory

- `git show --stat aa265c2`: only 01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py (14+/1-). No product file, deploy file, protected file, CLAUDE.md or other test changed.
- Inventory, checked independently with a fresh collect against vmproof\guest\il_lnodes.py `inventory()`: 19 expected test_l_ node IDs == 19 collected, exactly (True). There are 10 `def test_l_` and 3 test_lr_ nodes (lr_2, lr_3, lr_1), 22 nodes in total, and the function names are unchanged from b4a6f08.

## (4) Real-VM risks

- /proc/self/environ permission under uid 65534: after run_bounded's setresuid/setresgid, execve of /usr/bin/python3 (readable, not setuid) has uid==euid and gid==egid. So begin_new_exec sets the mm dumpable (SUID_DUMP_USER), and /proc/self entries are owned by 65534. `environ_open` -> `proc_mem_open` -> `mm_access(PTRACE_MODE_READ_FSCREDS)` always allows the same thread group. hidepid does not restrict self. The probe already reads /proc/self/status and /proc/self/fd under the same conditions, and those passed on the diag run. No risk.
- A minimal env with no locale triggers coercion, which is the case this fix handles. The output is well under limit=65536.

## Non-blocking notes

- N1 (process, not code): this file's hash changes, so before the LR gate reruns, refresh every external reviewed-hash record that pins it (kit interlock.reviewed.sha256 / app.tar rebuild, per DIAG-LIN-1215 checklist item 2). No in-repo hash pin references it (grep shows only prose mentions in test_cp0708_interlock_v2.py:10 and test_cp0708_interlock_v2_integration.py:6).
- N2 (cosmetic, optional): the probe's `open('/proc/self/status')` at line 245 is not closed explicitly. This predates the commit and is harmless, because CPython refcounting closes it before `fds` is listed. No change requested.

Rerun expectation: with the DIAG-LIN-1215 kit fixes s1/s3/s4 on a fresh diag clone, D-IL-LIN-LR should be 3/3.
