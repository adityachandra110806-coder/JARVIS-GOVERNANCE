# REVIEW WP-00a (AUD-1211-036): containment on a clean Linux host

Reviewer: Opus (independent, read-only). Branch `fix/p4-containment4-linux` (e2e2076, b8a579d),
diff base `fix/p4-containment3` (2f12eeb). Worktree `D:\jarvis-work\m1\wp00a`.

## Verdict: PASS-WITH-FIXES

The product change is small, defensive and does what RESULT-wp00a claims. No refusal was
weakened beyond the two things needed. The fixes below are SHOULD-FIX or NIT; none blocks.

## What I verified in code (`jarvis_platform/tools/_containment_boot.py`)

1. `cpython.PyInterpreterState_Clear` moved from the `introspect` set (l.977-980) to
   `_ALLOWED_EVENTS` (l.219). `cpython.PyInterpreterState_New` is still in `introspect` and so
   still refused. Subinterpreter creation is also still blocked by name in `_BANNED_MODULES`
   (`_xxsubinterpreters`, `_interpreters`, ...), so the Clear event can only fire at
   interpreter teardown. Allowing a teardown notification grants no capability. Before this
   change no test asserted that Clear was refused (grep of the base branch: only `_New` appears,
   in test_containment_review2_p4.py:180).
2. Extension stem allowlist: `ext_names` (l.945) is exactly `_STDLIB_EXT_ALLOWED` on Windows
   (same object, no change there). On POSIX it is that set plus `_STDLIB_EXT_ALLOWED_POSIX`. It is
   passed to `_t_check` in the same slot as before (l.983). The rest of the import rule is
   unchanged (l.616-648):
   banned names, then banned module prefixes, then banned file prefixes, then
   resolved path within `ext_ok` (BASE prefix lib-dynload only) and not within `nat_bad`, then the
   stem check. The builder did NOT add `sys.prefix`/venv dirs. That is correct.
3. The 32 POSIX stems are pure computation, hashing, codec or struct modules, plus three with
   dangerous calls. For those three I checked that every dangerous call stays refused by its
   audit event:
   - `mmap`: `mmap.__new__` -> refused (l.741-742).
   - `resource`: `resource.setrlimit` / `resource.prlimit` are not in `_ALLOWED_EVENTS`, so they
     fall through to "unlisted audit event" (l.743).
   - `fcntl`: `fcntl.fcntl/flock/lockf` were ALREADY allowed before this WP (l.231). `fcntl.ioctl`
     is unlisted and refused.
   - `_pickle`: `pickle.find_class` was already allowed. Its imports go through the import hook.
     This is the same exposure as pure-Python pickle, which is always importable.
   None of the stems collides with `_BANNED_MODULES` / `_BANNED_EXT_PREFIXES`. The new unit test
   pins this.
4. The NOT-added list (`_posixsubprocess`, `_posixshmem`, termios, grp, readline, `_curses*`,
   `_lsprof`, ...) stays refused as files. If a distro ships `_posixsubprocess` as a file,
   `subprocess` fails closed there.
5. Labels stay honest. The docstring and test label say "best-effort, NOT a security sandbox".
   The `_posixsubprocess.fork_exec` audit question is still marked UNVERIFIED. Nothing is claimed
   as OS-enforced.

No gate weakened. Fail-closed is kept: an unknown stem or location is refused, and unknown
events are refused. There is no bypass flag and no TEST-ONLY waiver in product code. The only
product file touched is `_containment_boot.py`, and both commits cite AUD-1211-036 and
Decision 39/42.

## Findings

1. SHOULD-FIX: the acceptance on Linux is "green" partly through skips, not passes.
   File: `tests/platform/conftest.py:20-33` (and its uses in test_build_pipeline_p5.py ×8,
   test_build_tools_p7.py:146, test_containment_p4.py:220/282, test_sim_runall_p7.py:35-51).
   Problem: on the clone, 14 contained-`python -m pytest` tests skip, because the clone's pytest
   is not visible to `python -I`. AUD-1211-036 listed tier3build ×8 and sim F17/F19/F25 as
   *failing* items. They now skip. Only one test proves the venv path on Linux
   (`test_posix_contained_pytest_runs_from_a_venv_and_keeps_its_refusals`, which passed in r2).
   The skips are honest, stated, and only fire when `python -I -c "import pytest"` fails, so a
   venv/production host runs them all. But the roadmap acceptance ("green on a clean Linux
   clone") should not be read as "these 14 pass on Linux".
   Fix: the lead should add a clone-runner variant that runs the suite from a
   `python3 -m venv --without-pip` venv with pytest available to `-I`. Then the 14 must PASS
   there. Until that runs, record them as "skipped on clone, unproven on Linux".
2. SHOULD-FIX: the sim "report" test tolerates failures when the environment is missing.
   File: `tests/platform/sim/test_sim_runall_p7.py:44-51`.
   Problem: when pytest cannot be imported by `python -I`, F17/F19/F25 failing (for ANY reason,
   including a real regression) is excused. The same applies at :37-39.
   Fix: excuse a scenario only when its failure reason mentions pytest being missing (for example
   "No module named pytest" in `r["reason"]`/`r["evidence"]`). Otherwise assert PASS.
3. NIT: a stale docstring.
   File: `_containment_boot.py:140` ("WHAT THIS DOES NOT DO").
   Problem: it still names only `(_STDLIB_EXT_ALLOWED)`. The top docstring (l.72-74) was updated.
   Fix: add "(on POSIX also _STDLIB_EXT_ALLOWED_POSIX)".
4. NIT: a comment states an unverified fact.
   File: `_containment_boot.py:215-218`.
   Problem: the comment says CPython discards a hook error raised at the Clear event. That is
   plausible and matches the observed behaviour (the denial line printed, the exit code was
   unaffected), but nothing in the evidence checks it.
   Fix: write "observed on 3.12.3:" or cite the CPython source location.
5. NIT, for the lead (already in RESULT): on Linux, `sys.prefix` = `/usr` makes all of `/usr` a
   read root. This WP did not change it. It is wider than on Windows. Register it as a finding
   (it should not be fixed here).

## Tests (acceptance check)

- `test_containment_linux_p4.py` asserts behaviour, not stand-ins. It covers:
  - both allowlists, pinned exactly;
  - 14 neighbouring events still refused (`_New`, addaudithook, setrlimit, prlimit, ioctl,
    mmap, fork, posix_spawn, fork_exec, ...);
  - POSIX stems refused on Windows, and refused outside the base lib-dynload, including a
    look-alike venv lib-dynload;
  - the NEVER list refused inside the real ext dir;
  - symlink-out refused;
  - a real contained child with zero denial lines;
  - setrlimit/mmap/ioctl refused at runtime;
  - a contained pytest in a venv that still refuses network, outside reads and process starts.
  The venv test uses a `.pth` stand-in for `pip install pytest`. That is acceptable, because the
  check is about containment and not about packaging.
- Changes to existing tests are justified:
  - The file-size test was strengthened: an explicit close, and it asserts both "WROTE" absent
    and EFBIG or limit_hit.
  - mmap tagname is Windows-only (POSIX coverage moved to the new file).
  - PIL is imported only if installed.
  - The Win32 struct test skips off Windows.
  - `test_approved_pytest_is_contained` now skips on the clone. It previously passed there
    because of an apport artefact, so this is an improvement.

## Test runs I executed (Windows, Python 3.12.10, worktree 01-CORE-ENGINE)

`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp00a\bt -rs
tests/platform/tools1/test_containment_linux_p4.py tests/platform/tools1/test_containment_p4.py
tests/platform/tools1/test_containment_review2_p4.py tests/platform/tools1/test_containment_review4_p4.py
tests/platform/tools1/test_computer_p4.py tests/platform/tier3build/test_build_tools_p7.py`
(TMP/TEMP = the rev-wp00a dir). Result: **161 passed, 10 skipped, 1 deselected, 0 failed**. All
skips have POSIX-only or symlink-privilege reasons.

## Linux evidence checked (`D:\jarvis-work\linux-runs\wp00a-r2\out\wp00a-focus.txt`)

- Result: 4 failed, 353 passed, 37 skipped, 1 deselected. All 4 failures are in sim:
  F02 (no PIL), F03 (no cv2), F04 (camera, same cause), and the report test that counts them.
  These are WP-00b scope.
- No `PyInterpreterState` or "native extension load" denial appears in the file.
- No `test_containment_linux_p4.py` test is in the skip list, so the venv test, the runtime
  refusal test and the symlink test ran and passed on Ubuntu.
- The skip list matches finding 1 (14 isolated-pytest skips plus Windows-only skips).

## Integration notes for the lead

- `tests/platform/conftest.py` is NEW. If another WP adds the same file, merge it by
  concatenation. The fixture names `isolated_pytest_ok` / `needs_isolated_pytest` must stay
  unique. Note the brief's warning about the b6_binding fixture and keeping
  `tests/platform/...` on one line: this conftest adds fixtures only and overrides nothing.
- Other WPs that touch `_containment_boot.py` (allowlists, `make_hook` `_seal` tuple order)
  will conflict at l.945 and l.983. The tuple slot name changed from `_STDLIB_EXT_ALLOWED` to
  `ext_names`, and positional order is load-bearing in `_t_check`'s unpacking.
- No edits were made to the hot files (`mission/engine.py`, `_common.py` run_cmd, `__main__.py`,
  `pytest.ini`).
- The full Windows targeted set was not re-run by the builder on b8a579d (only 3 files). My run
  above covers the changed files on b8a579d. Sim and tier3build on Windows still need a run on
  the final tip.
- The roadmap acceptance (8 sequential trial merges, green on both OS) is still outstanding and
  is the lead's step. It depends on WP-00b for PIL/cv2 and on finding 1 for real Linux passes.
