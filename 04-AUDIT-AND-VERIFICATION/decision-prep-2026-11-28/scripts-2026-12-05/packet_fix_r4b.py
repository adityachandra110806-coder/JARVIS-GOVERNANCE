"""Apply R-f107-evidence-verify-1204-r4b corrections (cover r3, summary, manifest labels, census r5 copy). Run with python -I."""
import shutil, sys

B = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-aec1c87"
E = r"D:\jarvis-work\f107-b3a-aec1c87"

def edit(path, pairs):
    t = open(path, encoding="utf-8").read()
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            sys.exit(f"{path}: expected 1, found {n}: {old[:80]!r}")
        t = t.replace(old, new)
    open(path, "w", encoding="utf-8", newline="\n").write(t)

for n in ("CALLER-CENSUS-aec1c87.md", "census-lexical-aec1c87.md", "census_scan_v2.py"):
    shutil.copyfile(f"{E}\\census\\{n}", f"{B}\\03-census\\{n}")

edit(f"{B}\\COVER-BRIEF.md", [
    ("These runs made no commit. The statement covers the verified scratch trees and the run records in this packet (the Linux script's probe checks only for a `.git` directory at the patched root); the patch is also not on any branch of the JARVIS repository or in any PR.",
     "These runs made no commit. The statement is limited to the verified scratch trees and the run records in this packet (the Linux script's probe checks only for a `.git` directory at the patched root); it makes no claim about other repositories, branches or PRs."),
    ("AuditLog citations shifted in `test_objection`, `test_f108_proposal`, `test_patch` and `test_review_regressions` (details in the census).",
     "AuditLog citations shifted in `test_objection`, `test_f108_proposal` and `test_patch`; `test_review_regressions` citations did not shift (its only insertion, at line 287, follows the AuditLog test). Details in the census."),
    ("## 5. Caller census (r4, `03-census/CALLER-CENSUS-aec1c87.md`)",
     "## 5. Caller census (r5, `03-census/CALLER-CENSUS-aec1c87.md`)"),
    ("- Counts: 11 non-test modules reach AuditLog;",
     "- r5 (after `R-f107-evidence-verify-1204-r4b`): adds the driver routes `memory_documents_integration_harness.main()` -> `run_development_integration_harness` and the continuous-cycle outer loop -> `run_one_continuous_cycle`; traces `BLOCKED`/`ESCALATED` results through the F-108 worker and launcher (the route reply carries the real status, the launcher accepts only `dispatched`, so the attempt ends `uncertain`); qualifies the launcher's verification requirement (the legacy terminal branch skips the AuditLog read).\n- Counts: 11 non-test modules reach AuditLog;"),
])

edit(f"{E}\\SUMMARY-aec1c87.md", [
    ("| Windows | patched (from `01-CORE-ENGINE`, the 11-28 method) | 2055 | 2 | only the 2 F-122 XPASS: **the patch adds no failure** |",
     "| Windows | patched (from `01-CORE-ENGINE`, the 11-28 method; one supplemental run) | 2055 | 2 | only the 2 F-122 XPASS in this one Windows run; both root runs record the patch-added test's failure (finding 1) |"),
    ("1. **Test portability defect in the patch's own test:** `test_post_crash_inspection` starts a child with `cwd=os.getcwd()` and fails (child exit 1 instead of 73) when pytest runs from the repository root; it passes from `01-CORE-ENGINE`. Not an AuditLog behaviour change.",
     "1. **Test portability defect in the patch's own test:** `test_post_crash_inspection` starts a child with `cwd=os.getcwd()`; from the repository root the child fails with `ModuleNotFoundError: No module named 'core'` (exit 1 instead of 73) on both Windows and Linux. It passed in the one supplemental Windows run from `01-CORE-ENGINE`; no Linux engine-directory run exists. Not an AuditLog behaviour change."),
    ("2. **F-092 timing candidate (unrelated to the patch):** the A5 slow-body deadline test failed intermittently on the VM (also 1/10 isolated on a quiet VM; 2.03 s vs bound 1.0-1.2 s). Disclosed on PR #1.",
     "2. **F-092 A5 timing (unrelated to the patch):** the Linux patched log in this packet records 3.646 s against the 1.2 s bound; a separate isolated-run result of 2.03 s (1 of 10 quiet runs) was reported earlier. Council ruled TEST-TIMING with the cause unresolved and authorized a trace. Disclosed on PR #1."),
])
shutil.copyfile(f"{E}\\SUMMARY-aec1c87.md", f"{B}\\04-evidence-b3a\\SUMMARY-aec1c87.md")

edit(r"D:\jarvis-work\f107-scripts\manifest_aec1c87.py", [
    ('"03-census": ("Caller census r3 at aec1c87 and its scanner", "NON-INDEPENDENT"),',
     '"03-census": ("Caller census r5 at aec1c87, its AST scanner (r5) and the generated appendix", "NON-INDEPENDENT"),'),
])
print("packet corrected")
