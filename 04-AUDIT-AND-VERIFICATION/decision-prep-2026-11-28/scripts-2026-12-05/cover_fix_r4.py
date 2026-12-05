"""Apply R-f107-evidence-verify-1204-r3 corrections to the aec1c87 cover (cover r2). Run with python -I."""
import sys

f = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-aec1c87\COVER-BRIEF.md"
t = open(f, encoding="utf-8").read()

def rep(old, new):
    global t
    n = t.count(old)
    if n != 1:
        sys.exit(f"expected 1 occurrence, found {n}: {old[:70]!r}")
    t = t.replace(old, new)

rep("Here the patch was applied with `git apply` inside plain extracted trees that are not git repositories (`patched\\.git` absent). It was not committed anywhere, and it is not on any repository branch, push or PR.",
    "Here the patch was applied with `git apply` inside plain extracted trees that are not git repositories: no `.git` in either tree, and git discovers no repository from either root (confirmed by the independent check `R-f107-evidence-verify-1204-r3`). These runs made no commit. The statement covers the verified scratch trees and the run records in this packet (the Linux script's probe checks only for a `.git` directory at the patched root); the patch is also not on any branch of the JARVIS repository or in any PR.")
rep("| Windows | patched (from `01-CORE-ENGINE`) | 2055 | 2 | only the 2 F-122 XPASS: the patch adds no failure |",
    "| Windows | patched (from `01-CORE-ENGINE`, supplemental run) | 2055 | 2 | only the 2 F-122 XPASS in this one recorded Windows run |")
rep("| Linux VM | patched | 1995 | 5 | F-138, F-122, F-140, `test_post_crash_inspection` (cwd), F-092 A5 deadline timing candidate |",
    "| Linux VM | patched | 1995 | 5 | F-138, F-122, F-140, `test_post_crash_inspection` (cwd), F-092 A5 deadline (3.646 s in this log) |")
rep("1. **Test portability defect in the patch's own test:** `test_post_crash_inspection` starts its child with `cwd=os.getcwd()` and fails (exit 1 instead of 73) when pytest runs from the repository root; it passes from `01-CORE-ENGINE`. Not an AuditLog behaviour change.",
    "1. **Test portability defect in the patch's own test:** `test_post_crash_inspection` starts its child with `cwd=os.getcwd()`. From the repository root the child fails with `ModuleNotFoundError: No module named 'core'` (exit 1 instead of 73) on both Windows (`win-patched.txt:62`) and Linux (`linux-patched.txt:89`). It passed in the one supplemental Windows run from `01-CORE-ENGINE`; no Linux engine-cwd run was made. Not an AuditLog behaviour change. If fixing it requires changing the pinned patch, that goes back to Council under B3-a.")
rep("2. **F-092 A5 deadline overshoot (unrelated to the patch):** intermittent on the VM (2.03 s vs 1.0-1.2 s). Disclosed on PR #1; referred to Council.",
    "2. **F-092 A5 deadline overshoot (unrelated to the patch):** the Linux patched log in this packet records **3.646 s** against the 1.2 s upper bound (`linux-patched.txt:56-57`); a separate earlier result of 2.03 s was reported from an isolated VM run. Council ruled TEST-TIMING with the cause unresolved (COUNCIL-f092-a5-deadline-candidate-1204-r1): a Low note on F-092, diagnosis brief commissioned. Disclosed on PR #1.")
rep("Interpreter trace (`04-evidence-b3a/trace/`): both trees 0 CRITICAL, 10 HIGH, 15 total, identical findings.",
    "Interpreter trace (`04-evidence-b3a/trace/`): both trees 0 CRITICAL, 10 HIGH, 15 total; the two files are byte-identical. Every command and exit status: `04-evidence-b3a/COMMANDS.md`. No per-test collection diff exists; the +32 figure comes from aggregate outcome counts (2,088 vs 2,120 per platform).")
open(f, "w", encoding="utf-8", newline="\n").write(t)
print("cover updated")
