## RULING

**B — Require a green Linux run with the Stage 4 dependencies installed. PR #84 may not be updated now.** Hold the fast-forward of `bundle/platform` to `cand/pr84-1211` at `c3ad34b`.

## REASONS

- All 18 Windows test chunks at `f5a4f93` exited 0, totaling **3,697 passed**. The Linux log matched its recorded SHA-256 and showed **3,382 passed, 7 failed, 9 errors**, with exit code 1. [Windows summary](D:/jarvis-work/m1/logs/trial-final/SUMMARY.txt) · [Linux test log](D:/jarvis-work/linux-runs/pr84-trial-f5a4f93/out/trial-full.txt)
- The Linux log shows **nine collection errors** across eight capabilities test modules and `test_fable_periph_capabilities_validation.py`. Missing Pillow, OpenCV, or Playwright explains the collection errors and the seven test failures, including the F04 webcam assertions and the report assertion that aggregates F02–F04. The log contains no reported containment denial or `EAGAIN`. Stage 4 requires these dependencies for the full baseline. WP-00b adds missing-dependency handling in the stacked M1 branch, outside the #84 candidate. [Linux test log](D:/jarvis-work/linux-runs/pr84-trial-f5a4f93/out/trial-full.txt) · [Hardware runbook](D:/jarvis-work/m1/pr84/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md)
- The Opus review covers both candidate commits and identifies the Linux evidence gate as the sole blocker. Local Git confirms that `c3ad34b` is a fast-forward from `bundle/platform` and differs from `21532d6` only in where the `conftest.py` module docstring closes. Both suite logs cover `f5a4f93`, whose candidate parent is `21532d6`. [Candidate review](D:/jarvis-work/m1/REVIEW-pr84-candidate.md) · [Trial record](D:/jarvis-work/m1/RESULT-pr84-candidate.md)

## CONDITIONS

- Rebuild the recorded sequential merge trial with `c3ad34b`, preserving #83 before #84. Attach the Opus review and green full-suite Windows and clean-Linux results for that exact trial tip. In the disposable Linux clone, install the Stage 4 requirements, including `capabilities/requirements.txt`, before running the suite.
- Record the original dependency-related failures and the separate Linux `RLIMIT_NPROC` follow-up in the PR. Once 8a is satisfied, fast-forward `bundle/platform`, keep #84 draft, and leave `master` untouched.

## DISSENT/RISKS

The clean-clone run did not exercise the dependency-backed paths that failed, and it does not resolve the known Linux same-UID `RLIMIT_NPROC` defect. No files or refs were changed during this review.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).