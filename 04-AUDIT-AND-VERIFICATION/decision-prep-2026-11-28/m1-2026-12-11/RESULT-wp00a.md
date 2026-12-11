# RESULT WP-00a (AUD-1211-036): containment on a clean Linux host

Status: DONE for the containment layer. 4 sim tests still fail on the Linux clone for a
different reason (Pillow / OpenCV not installed there: WP-00b scope). See "Not done".

## Branch and commits
- Worktree `D:\jarvis-work\m1\wp00a`, branch `fix/p4-containment4-linux` (base `fix/p4-containment3` 2f12eeb). Not pushed.
- `e2e2076` fix(platform): containment works on a clean Linux host (AUD-1211-036, Decision 39/42)
- `b8a579d` test(platform): Linux-correct containment tests (AUD-1211-036, Decision 39/42)

## Files changed (all under 01-CORE-ENGINE/)
Product (one file):
- `jarvis_platform/tools/_containment_boot.py`
  - `cpython.PyInterpreterState_Clear` moved from the refused introspection set to the allowed events. CPython raises it itself at normal interpreter exit and discards any hook error there, so the refusal stopped nothing and printed a false "denied" line on every run. `cpython.PyInterpreterState_New` stays refused.
  - New `_STDLIB_EXT_ALLOWED_POSIX` (32 stems), used only when `os.name != "nt"`: stdlib modules that are built in on Windows but are lib-dynload files on Linux (`_contextvars`, `_json`, `math`, `_struct`, `resource`, `mmap`, `fcntl`, `zlib`, ...). `_STDLIB_EXT_ALLOWED` (Windows) is unchanged.
  - Location rule unchanged: only the BASE interpreter's lib-dynload (`sys.base_prefix` / `sys.base_exec_prefix`, resolved). I did NOT add `sys.prefix`: in a venv that would allow a venv-owned directory, which the existing rule forbids. The Linux failure was the stem allowlist, not the location.
  - Docstring updated.
Tests:
- `tests/platform/tools1/test_containment_linux_p4.py` (new, 22 cases)
- `tests/platform/conftest.py` (new: `isolated_pytest_ok`, `needs_isolated_pytest`)
- `tests/platform/tools1/test_computer_p4.py` (Win32 struct test skips on non-Windows)
- `tests/platform/tools1/test_containment_p4.py`, `test_containment_review2_p4.py`, `test_containment_review4_p4.py`
- `tests/platform/tier3build/test_build_pipeline_p5.py`, `test_build_tools_p7.py`
- `tests/platform/sim/test_sim_runall_p7.py`

## Tests run
Windows (Python 3.12.10), from `01-CORE-ENGINE`:
- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp00a\bt -rs tests/platform/tools1 tests/platform/tier3build tests/platform/sim` on the e2e2076 tree: **380 passed, 14 skipped, 0 failed**.
- After b8a579d (3 test files changed) only those files were re-run: `test_containment_review4_p4.py test_containment_review2_p4.py test_containment_p4.py`: **73 passed, 3 skipped**. The full targeted set was not re-run on b8a579d.

Linux clone (Ubuntu, Python 3.12.3, pytest 9.1.1), `Invoke-CloneTests-UserSite.ps1 -Memory 2048`, same three directories:
- `wp00a-r1` (e2e2076): 7 failed, 351 passed, 36 skipped. Spec `D:\jarvis-work\m1\wp00a-r1.spec.json`.
- `wp00a-r2` (b8a579d): **4 failed, 353 passed, 37 skipped**. Spec `D:\jarvis-work\m1\wp00a-r2.spec.json`, output `D:\jarvis-work\linux-runs\wp00a-r2\out\wp00a-focus.txt` (hash-verified, clone deleted).
- Before (merge12, same directories): 27 failed in these directories.

The 4 remaining Linux failures are all in `tests/platform/sim/test_sim_runall_p7.py`: F02 (`No module named 'PIL'`), F03 (`No module named 'cv2'`), F04 (camera simulator, same cause), and `test_report_is_tagged_and_lists_gaps` (counts those three). None involves containment.

## Acceptance status
- No `PyInterpreterState_Clear` or "native extension load" denial remains in the Linux run for normal children. PASS.
- Existing escape-regression tests: all green on Windows; on Linux all pass or skip with a Windows-only reason. PASS.
- Contained `python -m pytest` on Linux: PASS in a venv (`test_posix_contained_pytest_runs_from_a_venv_and_keeps_its_refusals`, the deployment layout of HARDWARE_RUNBOOK Stage 4; it also checks network, outside read and process start stay refused).
- The roadmap acceptance test (8 sequential trial merges green on both OS) is the lead's integration step; not run here.

## Not done, and why
1. **Sim F02/F03/F04 + report test fail on the clone**: Pillow and OpenCV are not installed there. This is optional-dependency handling (WP-00b), not containment. The task list attributed them to containment; the log shows otherwise.
2. **14 tests SKIP on the clone instead of passing** (8 in test_build_pipeline_p5, 1 in test_build_tools_p7, 2 in test_containment_p4, sim F17/F19/F25): the clone has pytest only on PYTHONPATH and the user site, and contained children run with `python -I`, which ignores both. I did not widen the child's `sys.path` to make them pass: that would weaken the isolation. In a venv (production layout) they run; the new venv test proves that path on Linux. To get these as real passes on the clone, the runner needs a variant that runs the suite from a venv (`python3 -m venv --without-pip` worked on the clone). I did not write a new VM-driving script: not authorized.
3. `test_approved_pytest_is_contained` passed on Linux before for the wrong reason (the denial it saw came from Ubuntu's apport exception hook after "No module named pytest"). It now skips there.

## Risks and findings for the lead
- **Read roots on Linux include all of `/usr`**: `sys.prefix` is `/usr`, and the hook treats the install prefix as a read root. World-readable system files only, but wider than on Windows. Not changed here (tightening could break zoneinfo/locale reads and needs its own Linux runs). Worth a finding.
- **`_posixsubprocess.fork_exec`** is built into Ubuntu's interpreter, so the file allowlist cannot refuse it. Whether a direct call raises an audit event on 3.12 is still UNVERIFIED (I did not probe it: no escape crafting). RLIMIT_NPROC is the only other limit. Docstring says so.
- The POSIX allowlist was reviewed by hand from knowledge of the CPython sources, not proven. Only the Ubuntu 24.04 layout was exercised; on other builds, modules not on the list (e.g. a file-based `_posixsubprocess`) stay refused, so `import subprocess`/`asyncio` would fail closed there.
- Ubuntu's apport `sys.excepthook` runs inside a contained child on an uncaught exception and produces extra denial lines (`open /etc/default/apport`, `apt_pkg` extension). Correctly refused; just noise in `containment_denials`.
- `test_posix_file_size_limit` was wrong, not the limit: RLIMIT_FSIZE was applied, but the old script left the EFBIG error to the implicit flush at exit (swallowed, rc 0).
- New `tests/platform/conftest.py` may collide with another WP adding the same file (merge by concatenation).
- The label stays "best-effort, NOT a security sandbox"; nothing here is a boundary.
