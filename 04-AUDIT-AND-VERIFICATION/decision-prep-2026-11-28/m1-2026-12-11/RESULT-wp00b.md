# RESULT — WP-00b (Clean-Linux CI parity)

Status: **COMPLETE on Windows; the Linux acceptance run is NOT done** (only WP-00a may use the Linux clone runner).

- Worktree: `D:\jarvis-work\m1\wp00b`
- Branch: `m0/test-parity`
- Commit: `307b22c780063c7f1ec39f2cf0b28dde8b00ccc8` (one commit, on top of `b74ce9a`). Not pushed.
- Decision / findings cited in the commit: Decision 39; AUD-1211-023, -038, -032, -021.

## What was done, per goal

### 1. Clean-host collection (AUD-1211-023) — done
- `capabilities/image_understanding.py`, `video_understanding.py`, `messaging_whatsapp.py` no longer import Pillow / cv2 / numpy / playwright at module import. The import is inside the functions that need it.
- A missing package gives the module's own typed error when the function is called (`ImageUnderstandingError`, `VideoUnderstandingError`, `MessagingError`, message contains "not installed"). The action fails; nothing is simulated. Argument checks that existed before still run first.
- `capabilities/local_dispatcher.py` is unchanged; it now imports without the packages.
- `messaging_whatsapp` keeps `PlaywrightError` and `sync_playwright` readable as module attributes (PEP 562 `__getattr__`), so the existing test that patches them still works.
- Tests that need an optional package now skip with a reason (`pytest.importorskip`): 2 whole modules (`test_image_understanding.py`, `test_video_understanding.py`) and 12 single tests (local dispatcher 8, demo harness 1, whatsapp 2, review regressions 1).
- Found beyond the brief: `tests/platform/sim/test_sim_runall_p7.py` also fails on a clean host (F02, F03, F04 and the report test; this is in the merge12 Linux log). F02/F03/F04 now skip with a reason, and the report test tolerates only those failures. No safety scenario depends on an optional package (asserted).
- The 3 master-Linux failures: 2 were caused only by the `local_dispatcher` import and now pass without the packages; `test_video_exact_frame_limit_is_accepted` needs cv2 and now skips with a reason.
- New test file `tests/test_optional_deps_lazy_import.py` (4 tests): modules import with the packages refused; typed error at call time; argument checks keep their order; no capability module imports an optional package at module level (AST check).

### 2. Drive-independent test (AUD-1211-021) — already fixed in this tree, confirmed
- `test_is_within_filesystem_root` already uses the drive root of `tmp_path`. No change.
- Confirmed with the temp dir on C: and the worktree on D: `tests/test_path_containment.py` → 25 passed, 1 skipped.

### 3. Flaky timing tests (AUD-1211-038) — test-only changes; root cause found
- **Root cause (not plain slowness):** these tests run the F-108 parent, launcher and worker as threads of one process, so they share one F-115 high-water latch. If one thread samples a tick, is preempted, and observes it after another thread's later sample, the latch sees a "decrease" and closes for good.
- Evidence from the Linux logs:
  - merge12 full run, `f109[publication_first]`: the worker result was `F-108 release fence closed` (latch closed mid-test).
  - The next test, `f109[deadline_first]`, printed `"reason": "route deadline elapsed", "deadline_s": 2.1, "elapsed_s": 0.005` — a "deadline" after 5 ms.
  - Every later real-clock `supervise()` in the same process then failed the same way: `test_f108_proposal` (6 tests) and `test_cycle_uncertainty_fences_retry_and_next_step`. That is why they failed only in the full run.
- Local evidence of the mechanism: 3 threads calling `open_now` on one shared `FakeClock` with a 60 s deadline closed the latch in 23 of 40 trials (script kept outside the repo: `D:\jarvis-work\m1\pt\wp00b-tools\latch_race.py`).
- A second, ordinary cause was also present: short real deadlines (1.5 s / 2.1 s) and a 1 s wait for admission.
- Fixes (tests only):
  - `tests/test_spawn_boundary_integration.py`: frozen fake tick shared by parent, launcher and worker; overhead 0.5 s → 60 s; admission wait 1 s → 60 s; fresh process latch per test. The cycle test now also asserts that the admitted row carries the fake clock and that the worker (not an elapsed deadline) reported the uncertainty.
  - `tests/test_bootstrap.py` f109 orderings: fake tick that the test advances past the deadline at the exact point each ordering needs; civil deadline 2.1 s → 60.1 s (never the one that fires); fresh process latch. Also asserts the route reason is `route deadline elapsed`.
  - `tests/test_f108_proposal.py`: fresh process latch per test; frozen tick and frozen civil time for the fake-clock admissions; the two "returned at its own short deadline" bounds 0.5 s → 10 s (default deadline is 35 s); the blocker process sleeps 60 s instead of 1 s.
- All waits end on a state change, so run time did not grow (f109: about 0.25 s each, was 2.1 s).
- **No production code or production timing was changed for this finding.**

### 4. Pinned requirements (AUD-1211-032) — done, hashes pending
- Phase 2 update: the pytest pin is now 9.2.0 (CI and runbook parity; text only, see risk 3). The list below is what `307b22c` recorded.
- New `01-CORE-ENGINE/requirements-dev.txt`: exact pins from `python -m pip freeze` (pytest 9.1.1, iniconfig 2.3.0, packaging 26.3, pluggy 1.6.0, Pygments 2.20.0, colorama 0.4.6 on Windows; optional: pillow 12.3.0, opencv-python-headless 5.0.0.93, numpy 2.5.2, playwright 1.62.0, greenlet 3.5.5, pyee 13.0.1, typing_extensions 4.16.0).
- `jarvis_platform/requirements.txt`: `playwright==1.62.0`, `opencv-python-headless==5.0.0.93`; the other 14 lines are marked `PIN PENDING` (not installed on this host).
- `capabilities/requirements.txt`: already exactly pinned to the installed versions. No change.
- No installs were made.

### 5. F-122 — already fixed in this tree, confirmed
- The strict-xfail markers are gone (comments cite PR #22). `tests/test_fable_periph_capabilities_validation.py -rxX` → 40 passed, no XPASS, no XFAIL.

## Files changed (16)
Production (capabilities layer only; no kernel/gate file touched):
- `capabilities/image_understanding.py`, `capabilities/video_understanding.py`, `capabilities/messaging_whatsapp.py`

Requirements:
- `requirements-dev.txt` (new), `jarvis_platform/requirements.txt`

Tests:
- `tests/test_optional_deps_lazy_import.py` (new)
- `tests/test_spawn_boundary_integration.py`, `tests/test_bootstrap.py`, `tests/test_f108_proposal.py`
- `tests/test_review_regressions.py`, `tests/platform/sim/test_sim_runall_p7.py`
- `capabilities/tests/test_image_understanding.py`, `test_video_understanding.py`, `test_messaging_whatsapp.py`, `test_local_dispatcher.py`, `test_demo_harness.py`

## Tests run (all from `01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\wp00b`)

Common prefix: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp00b\bt -W ignore::DeprecationWarning`

| Run | Files | Result |
|---|---|---|
| With packages | `tests/test_fable_periph_capabilities_validation.py capabilities/tests tests/test_path_containment.py tests/test_review_regressions.py tests/platform/core/test_deprecated_capabilities_p4.py tests/platform/sim tests/test_spawn_boundary_integration.py tests/test_f108_proposal.py tests/test_bootstrap.py tests/test_f115_clock.py tests/test_f108_recovery_proposal.py tests/test_deploy_runbook_sync.py tests/platform/brain/test_review_fixes_1210.py tests/platform/tools2/test_tools2_audit_p4b.py` | 913 passed, 12 skipped, 0 failed, **1 error** (see below) |
| With packages | `tests/test_optional_deps_lazy_import.py` | 4 passed |
| Packages refused (`-p nodeps_plugin`) | `tests/platform/brain/test_review_fixes_1210.py tests/platform/core/test_deprecated_capabilities_p4.py tests/platform/sim tests/platform/tools2/test_tools2_audit_p4b.py tests/test_fable_periph_capabilities_validation.py tests/test_optional_deps_lazy_import.py tests/test_path_containment.py tests/test_review_regressions.py capabilities/tests` | 507 passed, 25 skipped, 0 failed, 0 errors |
| Packages refused, whole suite, `--collect-only` | (no files) | 3691 of 3716 collected, 25 deselected, **0 collection errors** |
| With packages, whole suite, `--collect-only` | (no files) | 3719 of 3744 collected, 0 errors |
| f109 with the Windows skip lifted for the run only | `tests/test_bootstrap.py::test_f109_released_worker_blank_audit_orderings` | 2 passed |
| Stress, 12 rounds | f109 (skip lifted) + `tests/test_spawn_boundary_integration.py` + `tests/test_f108_proposal.py` | 12 of 12 rounds: 39 passed, 1 skipped |
| Cross-drive (temp on C:) | `tests/test_path_containment.py` | 25 passed, 1 skipped |

- "Packages refused" is a clean-host simulation on Windows: a plugin kept outside the repo (`D:\jarvis-work\m1\pt\wp00b-tools\nodeps_plugin.py`) makes `import PIL / cv2 / numpy / playwright` raise `ModuleNotFoundError`. Before the change it reproduced the Linux errors exactly.
- The 1 error: `tests/platform/brain/test_review_fixes_1210.py::test_unconfirmed_send_is_attempted_once_and_never_revised` — `fixture 'b6_binding' not found`. It is **not from this change**: it reproduces on an unmodified export of `HEAD` (`b74ce9a`) with the same arguments, it happens only when a `tests/platform/...` path is named again after a `tests/test_*.py` path, and the file passes alone (57 passed with the tools2 file) and in tree order (the 507-pass run). It does not appear in the master or merge12 full-run logs.
- The full suite was not run (brief rule 4).

## Acceptance test status
Roadmap acceptance: "a clean-clone Linux full run with zero collection errors and no unexplained failures."
- **Not run.** Needs the Linux clone runner (WP-00a / the lead at integration).
- What is shown here instead: zero collection errors and zero failures with the four packages refused on Windows, across every module named in the Linux logs.
- Automated tests that stand for it: `tests/test_optional_deps_lazy_import.py` (always runs, with or without the packages).

## Not done, and why
- **Linux run** of the changed tests: not allowed for this WP. The f109 test is skipped on Windows by owner decision (2026-12-09); I ran it on Windows only by lifting the skip for the run, then restored the marker (it is unchanged in the commit).
- **Hashes** (`--require-hashes`) and a daemon lock file: need network access.
- **14 platform packages** stay unpinned (`PIN PENDING`): not installed here.
- **Named pytest markers** (`requires_pil` etc.) were not added: that needs a change to the governed `pytest.ini` or a new root `conftest.py`. `importorskip` with a reason gives the same result with no governed-file change.
- `tests/test_f108_proposal.py::test_pipe_holding_descendant_has_bounded_reader_wait` (Linux-only, `< 1.5 s` bound) was left alone: not in the failure evidence and cannot be checked here.
- `tests/platform/core/test_deprecated_capabilities_p4.py` still skips its image/video cases without the packages; they could now run, but the file was not in scope.

## Risks and things the lead should know
1. **Finding candidate for the owner, not fixed (`core/f108_clock.py` is unchanged; wording corrected in Phase 2 after REVIEW-wp00b finding 1):** `core/f108_clock.py` samples the clock outside the latch lock and calls `_Latch.observe` later, as two separate steps (`open_now`, `parent_boot_open`).
   - What it is: a **fail-closed availability issue**, not a safety bypass. If two threads of one process read the clock, the per-process latch can close and it never re-opens. It never opens a release. Every later `open_now` / `parent_boot_open` in that process is then False ("route deadline elapsed" / "release fence closed") until the process restarts.
   - Reachability today: **no production caller reaches it.** There is no threading in `core/f108_*.py`; parent, launcher and worker are separate processes; the worker calls `open_now` in its main thread only; the in-process `supervise()` callers (`route_entrypoint`, `continuous_cycle`) are single-threaded. Only the tests ran these parts as threads of one process.
   - Latent risk: a future daemon that runs two cycles or supervisions as threads of one process.
   - Next step: register it as a kernel finding and decide (sample under the latch lock, or assert one thread per process). It is a protected kernel file, so it needs an owner decision; nothing was changed here.
2. The three timing test groups now use the fake clock where they used the real Linux boot clock (f109 and the cycle test). Real-clock coverage stays in `tests/test_f115_clock.py`, `tests/test_f108_recovery_proposal.py` and the single-thread parts of `tests/test_f108_proposal.py`.
3. (Updated in Phase 2, commit `c89743b`.) `requirements-dev.txt` now pins pytest 9.2.0, the same as `.github/workflows/hermetic-tests.yml` and HARDWARE_RUNBOOK Stage 4. This is a text change only: this host still has pytest 9.1.1, so the file as a whole has not been installed or run with 9.2.0 here; the four pytest dependency pins need a re-freeze against 9.2.0 and hashes are still pending (network host). See `FIX-wp00b.md`.
4. Behaviour change for callers of the three capability modules on a host without the package: `import` now succeeds and the failure moves to call time as a typed error. `jarvis_platform/tools/batch2/whatsapp.py::probe` now gets `MessagingError` instead of `ImportError` in that case.
5. Line endings: the worktree has `core.autocrlf=true`; edits kept each file's existing endings.
