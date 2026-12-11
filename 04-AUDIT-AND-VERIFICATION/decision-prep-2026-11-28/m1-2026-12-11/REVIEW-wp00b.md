# REVIEW: WP-00b (Clean-Linux CI parity)

- Reviewer: independent Opus reviewer, read-only (REVIEW-BRIEF.md, Decision 45)
- Worktree `D:\jarvis-work\m1\wp00b`, branch `m0/test-parity`, commit `307b22c`; diff base `integrate/m1-base-1210`
- 16 files changed, 403 insertions and 58 deletions. No file under `core/`, `security/` or `infrastructure/`, no `pytest.ini` and no `tests/platform/conftest.py` is touched (checked with `git diff --stat`).

## Verdict: PASS-WITH-FIXES

The lazy imports behave the same when the packages are installed. The skip reasons are honest. The timing fixes are test-only and do not hide a production bug that is reachable today. The `f108_clock` latch race is real, but no production caller can reach it today (finding 1).

Two things stop a plain PASS:
- `requirements-dev.txt` pins pytest 9.1.1, but CI and HARDWARE_RUNBOOK Stage 4 use pytest 9.2.0 (finding 2).
- The roadmap acceptance test has not been run: a clean-clone Linux full run, plus hashes. The builder says so openly.

## Findings

1. **SHOULD-FIX (register as a finding; do not fix in this WP).** The `core/f108_clock.py` two-step latch race is real.
   - Where: `core/f108_clock.py:354` (`open_now`: `sample()`, then `wall_now()`) and `:322` (`_latch().observe(now.tick)`). Also `:365` with `:371` (`parent_boot_open`). The clock is sampled outside `_Latch._lock` and observed later, after other checks.
   - How it closes: thread A samples t1 and is preempted. Thread B samples t2 > t1 and observes it. A then observes t1 < high and sets `_closed = True`. The latch is per process and never re-opens.
   - Effect: fail-closed. It never opens a release, so this is not a safety bypass. It is a permanent loss of availability for that process: every later `open_now` / `parent_boot_open` is False, which surfaces as "route deadline elapsed" or "release fence closed" until the process restarts.
   - Reachability today: none in production.
     - `grep` finds no `threading` in `core/f108_*.py`.
     - Parent, launcher and worker are separate processes (`f108_launcher.py:155` spawns `python -m core.f108_worker`).
     - The worker calls `open_now` in its main thread only (`f108_worker.py:56`, then `assert_release`).
     - The one in-process caller of `supervise()` besides `route_entrypoint` is `core/continuous_cycle.py:439`, and it is single-threaded. No `jarvis_platform` code calls `supervise` or `run_one_continuous_cycle`.
   - Latent risk: a future threaded daemon that runs two cycles or supervisions at once in one process would hit it. The fake-clock seam is not affected, because each `FakeClock` has its own latch.
   - Fix, for a later gate-change decision: take the sample under the latch lock. For example, `_Latch.sample_and_observe(reader)` holds `_lock` across `reader()` and the compare. Or document and assert a single-thread-per-process invariant. This is a protected kernel file, so it needs a decision.

2. **SHOULD-FIX.** The pytest pin does not match CI.
   - Where: `requirements-dev.txt:16` pins `pytest==9.1.1`. `.github/workflows/hermetic-tests.yml` ("Install test dependencies") installs `pytest==9.2.0`, and HARDWARE_RUNBOOK line 395 also says 9.2.0 ("the release the Stage 8 baseline was proven on").
   - The builder flagged this in the file header and RESULT risk 3. Still, the new file is not the proven baseline.
   - Fix: on a network host, pin `pytest==9.2.0` and re-freeze its dependencies (`iniconfig`, `packaging`, `pluggy`, `Pygments`) against it. Then have CI install `-r 01-CORE-ENGINE/requirements-dev.txt` so there is one source of truth. Add hashes at the same time (the roadmap "New:" item, still pending).
   - The other pins are correct. They match `pip freeze` on this host exactly (I checked all 13). `pillow`, `opencv-python-headless`, `numpy` and `playwright` are identical to `capabilities/requirements.txt` (case-insensitive) and to `jarvis_platform/requirements.txt` for the two packages pinned there. Inline `# PIN PENDING` comments are valid pip syntax, and the platform-marker line for colorama is valid.

3. **NIT.** A stale CI comment.
   - Where: `hermetic-tests.yml` says "collection imports Pillow, OpenCV and Playwright". After this WP, collection no longer needs them.
   - Fix: reword the comment. Optionally add a matrix leg without `capabilities/requirements.txt`, so CI itself proves AUD-1211-023, not only the subprocess simulation.

4. **NIT.** `importorskip` placed above the docstring drops the test's docstring.
   - Where: `capabilities/tests/test_demo_harness.py:346`, `capabilities/tests/test_local_dispatcher.py:1153` and `:1182`. The docstring is now a dead string expression, so `__doc__` is lost. It records why the hardlink checks exist.
   - Fix: move the `importorskip` lines below the docstring.

5. **NIT (coverage on clean hosts).** Two disclosure tests skip without Pillow/cv2 when they do not need them.
   - Where: `test_describe_image_hardlink_to_external_file_is_blocked` and `test_analyze_video_hardlink_to_external_file_is_blocked` assert `match="multiply-linked"`, which is a confinement refusal raised before the image or video library is used. They need the package only to create the fixture file.
   - Fix: write plain bytes to the fixture file instead, so these security tests run on every host.
   - The `*_refuses_path_outside_workdir` tests are right to skip: without the package they would pass trivially on the typed error.
   - CI installs the packages, so CI coverage is unchanged.

6. **NIT.** The behaviour change is narrow but real.
   - Where: `capabilities/messaging_whatsapp.py:117`. The probe now uses the local `PlaywrightError` from `_load_playwright()`, not a module-level name. A test that monkeypatches `mod.PlaywrightError` would now be ignored, though no current test does that. `sync_playwright` is honoured through `globals().get` (`:119`). Note also that monkeypatch's undo leaves the real `sync_playwright` in module globals after the first patching test. That is harmless.
   - Fix (optional): resolve `PlaywrightError` the same way, through `globals().get`.

7. **NIT.** The AST guard covers only top-level statements.
   - Where: `tests/test_optional_deps_lazy_import.py:93` scans only `tree.body`. A module-level `try: import cv2` or `if ...: import PIL` would not be seen. It also does not cover `jarvis_platform/` or test modules.
   - Fix: walk the module body recursively, stopping at function and class definitions, or accept the limit and document it.

8. **NIT.** The f109 deadline_first ordering has a residual race, but it only pushes the result toward the expected outcome.
   - Where: `tests/test_bootstrap.py`. `pass_boot_deadline()` advances the shared fake tick from the worker thread while the parent thread may be between `sample()` and `observe()` on the same `FakeClock` latch. That is the finding-1 mechanism again.
   - A closed latch makes `parent_boot_open` False, which is the result this ordering expects anyway. The new reason assertion still holds, so the test cannot fail spuriously. It could pass for a slightly different internal reason.
   - Acceptable. Mention it if a Linux run ever looks odd.

## Focus questions

- **Lazy imports keep behaviour identical when the packages are installed.** Yes.
  - The same names are imported from the same modules on first call.
  - `UnidentifiedImageError` and `OSError` are still caught (`image_understanding.py:189`).
  - Argument checks still run first: the type check at `describe_image:177-184` and the `direction` check at `synthesize_test_video:81`.
  - `from __future__ import annotations` (line 38 in image, 39 in video) keeps the `Image.Image` annotations unevaluated, so importing the modules does not fail.
  - `local_dispatcher` wraps the typed errors exactly as before, and `jarvis_platform/tools/batch2/whatsapp.py:158` has no `ImportError` handler that would change meaning.
- **The skip reasons are honest.** Yes.
  - Each skip names the package and the requirements file.
  - The sim F02/F03/F04 skip message reports the scenario's real FAIL status.
  - The report test accepts failures only for scenarios whose package is missing, and asserts that no MANDATORY safety scenario is among them.
- **The timing fixes are test-only and do not mask a real bug.** Yes.
  - The root cause is genuine: in-process threads share one latch (finding 1), and the old f109 test closed the process latch for every later test.
  - Making the latch fresh per test is proper isolation.
  - Loosening the bounded check from 0.5 s to 10 s still sits far below the 35 s default.
  - New assertions make the tests stronger: the route reason `route deadline elapsed`; the fake `clock_id` on the admitted row; the uncertainty reported by the worker.
  - The `clock=` and `launcher.CLOCK` seams already existed as TEST-ONLY seams. Nothing new is reachable from production.
- **The pins.** See finding 2.

## Test runs (from `01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\rev-wp00b`)

Prefix: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp00b\<x> -W ignore::DeprecationWarning`

| Run | Files | Result |
|---|---|---|
| With packages | `tests/test_optional_deps_lazy_import.py capabilities/tests/{test_messaging_whatsapp,test_image_understanding,test_video_understanding,test_local_dispatcher,test_demo_harness}.py tests/test_review_regressions.py tests/test_spawn_boundary_integration.py tests/test_f108_proposal.py tests/test_bootstrap.py tests/test_f115_clock.py` | 598 passed, 6 skipped, 9 deselected, 0 failed (30.8 s) |
| With packages | `tests/platform/sim` | 48 passed (118.6 s) |
| Timing, repeated in one process | `tests/test_spawn_boundary_integration.py tests/test_f108_proposal.py tests/test_spawn_boundary_integration.py` | 37 passed, 1 skipped (a Linux-only descriptor test) |
| Packages blocked (`sys.modules[...] = None` wrapper calling `pytest.main`) | `capabilities/tests tests/test_review_regressions.py tests/test_optional_deps_lazy_import.py` | 333 passed, 19 skipped, 0 failed, 0 errors. Every optional-package skip carries a reason. |

- `pip freeze` matches every pin in `requirements-dev.txt`.
- I did not run f109 on Windows (owner skip), any Linux run, or the full suite (brief rules).

## Integration notes for the lead

- **Acceptance still open:** the clean-clone Linux full run with zero collection errors belongs to WP-00a or to integration. Hashes and the `PIN PENDING` lines need a network host.
- **Likely collisions:**
  - `tests/test_bootstrap.py` (f109 block), `tests/test_f108_proposal.py` and `tests/test_spawn_boundary_integration.py` collide with any WP that touches F-108/F-115 tests.
  - `capabilities/tests/test_local_dispatcher.py` collides with any dispatcher WP.
  - The new autouse `fresh_process_latch` fixtures patch `f108_clock._PROCESS_LATCH` by name. A WP that renames it will break these tests.
- No hot files are touched (`engine.py`, `_common.py`, `__main__.py`, `pytest.ini`, platform `conftest.py`).
- `jarvis_platform/tools/batch2/whatsapp.py::probe` now gets `MessagingError` instead of `ImportError` on a host without playwright. No caller depends on `ImportError` (checked with grep).
- Finding 1 should be registered as a new kernel finding (availability, fail-closed), so it is decided before any multi-threaded daemon is built.
