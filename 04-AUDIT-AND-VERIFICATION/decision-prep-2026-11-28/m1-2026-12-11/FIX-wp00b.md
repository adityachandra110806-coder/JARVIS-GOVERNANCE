# FIX — WP-00b (Clean-Linux CI parity), Phase 2 (Decision 45)

- Worktree: `D:\jarvis-work\m1\wp00b`
- Branch: `m0/test-parity`
- Fix commit: `c89743bfbb85d9eeb7dcedf83878151223790237` (on top of `307b22c`). Not pushed, not merged, not rebased.
- Input: `REVIEW-wp00b.md` (verdict PASS-WITH-FIXES).
- Cited in the commit: Decision 45 (41/43 test-run policy, 44 unit of record); AUD-1211-032, AUD-1211-023; review findings 1–8.

## Findings

| # | Severity | Status | What was done |
|---|---|---|---|
| 1 | SHOULD-FIX (register, do not fix) | **Deferred to the owner — not fixed, by instruction** | `core/f108_clock.py` is unchanged. See "Finding 1" below. The RESULT text was corrected so it describes the issue accurately. |
| 2 | SHOULD-FIX | **Fixed (version text only)** | `requirements-dev.txt` pins `pytest==9.2.0`, the same as CI and HARDWARE_RUNBOOK Stage 4. See "Finding 2" for what is still pending. |
| 3 | NIT | **Fixed** | The comment in `.github/workflows/hermetic-tests.yml` no longer says collection imports Pillow, OpenCV and Playwright. Comment only; the install line is unchanged. |
| 4 | NIT | **Fixed** | `importorskip` moved below the docstring in 3 tests (`test_demo_harness.py` 1, `test_local_dispatcher.py` 2), so `__doc__` is kept. |
| 5 | NIT | **Fixed** | The two hardlink disclosure tests (`describe_image`, `analyze_video`) write plain bytes for the fixture and have no `importorskip`. They now run on every host. |
| 6 | NIT | **Fixed** | `capabilities/messaging_whatsapp.py` resolves `PlaywrightError` through the module globals first, the same way as `sync_playwright`. |
| 7 | NIT | **Fixed, scope limit documented** | The AST guard walks nested module-level statements (`try`, `if`, `with`, loops) and class bodies, and stops at function bodies. It still scans only `capabilities/*.py`; the test says so. |
| 8 | NIT | **No change (accepted by the review)** | The f109 `deadline_first` residual race only pushes toward the expected result. Mention it if a Linux run looks odd. |

### Finding 1 — the `f108_clock` latch race (finding candidate for the owner)
- **What it is:** `open_now` and `parent_boot_open` sample the clock outside `_Latch._lock` and call `observe` later. If two threads of one process read the clock, one can observe an older tick after a newer one. The latch then closes and never re-opens.
- **Class:** a **fail-closed availability issue**. It is not a safety bypass: it never opens a release. Every later `open_now` / `parent_boot_open` in that process is False ("route deadline elapsed" / "release fence closed") until the process restarts.
- **Reachability today:** **no production caller.** No threading in `core/f108_*.py`; parent, launcher and worker are separate processes; the worker calls `open_now` in its main thread only; the in-process `supervise()` callers (`route_entrypoint`, `continuous_cycle`) are single-threaded.
- **Latent risk:** a future daemon that runs two cycles or supervisions as threads of one process.
- **Needed:** register it as a kernel finding and take an owner decision (sample under the latch lock, or assert one thread per process). Protected kernel file; nothing was changed.

### Finding 2 — what is done and what is not
- Done: the pin text. `tests/test_dev_requirements_parity.py` fails if `requirements-dev.txt`, the workflow and the runbook stop agreeing.
- **Not done (needs a network host; no install was made, by instruction):**
  - This host still has pytest 9.1.1. The file as a whole has **not** been installed or run with pytest 9.2.0 here. The tests in this report ran on 9.1.1.
  - The four pytest dependency pins (`iniconfig`, `packaging`, `pluggy`, `Pygments`) were frozen next to 9.1.1. They need a re-freeze against 9.2.0.
  - `--require-hashes` hashes: still PENDING. The file header says so (`HASHES PENDING`), and a test keeps that label until hashes exist.
  - CI still uses its own install line. Switching it to `-r 01-CORE-ENGINE/requirements-dev.txt` should wait for the re-freeze and hashes.

## Files changed (8)
- `.github/workflows/hermetic-tests.yml` (comment only)
- `01-CORE-ENGINE/requirements-dev.txt`
- `01-CORE-ENGINE/capabilities/messaging_whatsapp.py`
- `01-CORE-ENGINE/capabilities/tests/test_demo_harness.py`, `test_local_dispatcher.py`, `test_messaging_whatsapp.py`
- `01-CORE-ENGINE/tests/test_optional_deps_lazy_import.py`
- `01-CORE-ENGINE/tests/test_dev_requirements_parity.py` (new)

No file under `core/`, `security/` or `infrastructure/`. No `pytest.ini`, no platform `conftest.py`.

Outside the repo: `D:\jarvis-work\m1\RESULT-wp00b.md` — risk 1 (latch race) reworded to the description above; risk 3 and section 4 updated for the 9.2.0 pin.

## New tests (each fails without its fix)

| Finding | Test |
|---|---|
| 2 | `tests/test_dev_requirements_parity.py`: `test_dev_pytest_pin_matches_ci_workflow`, `test_dev_pytest_pin_matches_runbook_stage_4`, `test_hashes_are_labelled_pending_until_they_exist`, `test_every_dev_requirement_is_an_exact_pin` |
| 3 | `tests/test_dev_requirements_parity.py::test_ci_workflow_does_not_claim_collection_needs_optional_packages` |
| 4 | `tests/test_optional_deps_lazy_import.py`: `test_no_test_docstring_is_lost_under_importorskip`, `test_docstring_scan_sees_a_docstring_placed_after_importorskip` |
| 5 | `tests/test_optional_deps_lazy_import.py::test_hardlink_disclosure_tests_run_without_optional_packages` (child process with the packages refused; requires 2 passed, not skipped) |
| 6 | `capabilities/tests/test_messaging_whatsapp.py::test_probe_honours_a_module_level_playwright_error` |
| 7 | `tests/test_optional_deps_lazy_import.py::test_import_time_scan_sees_nested_module_level_imports` |

The comparison tests for the workflow and the runbook skip with a reason on a deployed host, where only `01-CORE-ENGINE/` exists.

## Tests run
From `01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\fix-wp00b`, pytest 9.1.1 (installed on this host).

Command:
`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp00b\bt -W ignore::DeprecationWarning tests/test_dev_requirements_parity.py tests/test_optional_deps_lazy_import.py capabilities/tests/test_messaging_whatsapp.py capabilities/tests/test_local_dispatcher.py capabilities/tests/test_demo_harness.py`

| Run | Result |
|---|---|
| Fixed tree (the command above) | **180 passed, 1 skipped, 9 deselected, 0 failed.** The skip is the symlink test (no symlink privilege on this host). The 9 deselected are `live` tests. |
| Pre-fix check: export of `307b22c` with only the new/changed test files copied in (`test_dev_requirements_parity.py`, `test_optional_deps_lazy_import.py`, `test_messaging_whatsapp.py`) | **6 failed, 20 passed, 1 deselected.** The 6 failures are the tests for findings 2 (three tests), 4, 5 and 6. This run was made before the finding-3 test was added. |

- Not proven by a failing run: the finding-3 test (added after the pre-fix run; it asserts the old comment text is gone), `test_every_dev_requirement_is_an_exact_pin` (the old file was already exactly pinned), and the two synthetic-source scan tests (they test helpers that did not exist before).
- Not run: the full suite, any Linux run, `tests/platform/...` (none touched), the f109 test (Windows skip by owner decision).

## Notes for the lead
- HARDWARE_RUNBOOK Stage 4 (line 410) still says "collection imports Pillow, OpenCV and Playwright". That is now out of date, like the CI comment was. It is a governance document and was not in this fix's scope; not changed.
- Still open from the review: the clean-clone Linux full run (acceptance), hashes and the re-freeze, and the 14 `PIN PENDING` platform packages.
- Likely merge collisions are unchanged from the review, plus `capabilities/tests/test_messaging_whatsapp.py` (one new test appended before the live section).
