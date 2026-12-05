"""Build the F-107 D1 r2 review bundle for Javed at aec1c87 (B3-a compliant evidence). Run with python -I."""
import hashlib, os, shutil, subprocess, sys

E = r"D:\jarvis-work\f107-b3a-aec1c87"
OUT = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-aec1c87"
OLD = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-87aaf21"
U = os.path.join(E, "unpatched", "01-CORE-ENGINE")
P = os.path.join(E, "patched", "01-CORE-ENGINE")

if os.path.exists(OUT):
    sys.exit(f"refusing: {OUT} exists")

copies = [
    (os.path.join(U, "core", "audit_log.py"), "01-target-aec1c87/core/audit_log.py"),
    (os.path.join(U, "core", "f108_launcher.py"), "01-target-aec1c87/core/f108_launcher.py"),
    (os.path.join(U, "tests", "test_f108_proposal.py"), "01-target-aec1c87/tests/test_f108_proposal.py"),
    (os.path.join(U, "tests", "test_h0.py"), "01-target-aec1c87/tests/test_h0.py"),
    (os.path.join(E, "F-107-D1-PROPOSED.patch"), "02-patch/F-107-D1-PROPOSED.patch"),
    (os.path.join(E, "APPLIED-DIFF-aec1c87.diff"), "02-patch/APPLIED-DIFF-aec1c87.diff"),
    (os.path.join(P, "core", "audit_log.py"), "02-patch/audit_log.py.PATCHED-SCRATCH-ONLY"),
    (os.path.join(P, "tests", "test_f107_writer_order.py"), "02-patch/test_f107_writer_order.py.PATCHED-SCRATCH-ONLY"),
    (os.path.join(E, "census", "CALLER-CENSUS-aec1c87.md"), "03-census/CALLER-CENSUS-aec1c87.md"),
    (os.path.join(E, "census", "census-lexical-aec1c87.md"), "03-census/census-lexical-aec1c87.md"),
    (os.path.join(E, "census", "census_scan_v2.py"), "03-census/census_scan_v2.py"),
    (os.path.join(E, "SUMMARY-aec1c87.md"), "04-evidence-b3a/SUMMARY-aec1c87.md"),
    (os.path.join(E, "Run-WindowsEvidence.ps1"), "04-evidence-b3a/windows/Run-WindowsEvidence.ps1"),
    (r"D:\jarvis-vm\gateb\f107-linux-evidence.sh", "04-evidence-b3a/linux/f107-linux-evidence.sh"),
    (os.path.join(E, "trace-unpatched.txt"), "04-evidence-b3a/trace/trace-unpatched.txt"),
    (os.path.join(E, "trace-patched.txt"), "04-evidence-b3a/trace/trace-patched.txt"),
]
for sub in ("windows", "linux"):
    for name in sorted(os.listdir(os.path.join(E, sub))):
        copies.append((os.path.join(E, sub, name), f"04-evidence-b3a/{sub}/{name}"))

os.makedirs(OUT)
for src, rel in copies:
    dst = os.path.join(OUT, *rel.split("/"))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)

def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

# historical pointer: hash of the superseded bundle's SHA256SUMS
old_sums = sha(os.path.join(OLD, "SHA256SUMS"))
with open(os.path.join(OUT, "05-HISTORY-POINTER.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(
        "# Superseded packet (history only)\n\n"
        "The 2026-11-28 packet `JAVED-F107-BUNDLE-87aaf21` is superseded by this one. "
        "Its test runs committed the patch in a scratch repository (commit `1788235`), which breached Council B3-a's "
        "no-commit condition, and its caller census was incomplete (independent check `R-f107-evidence-verify-1204-r2`, "
        "NOT VERIFIED). Do not use its runs as B3 evidence. It is kept unchanged at "
        f"`{OLD}`; its `SHA256SUMS` file has SHA-256 `{old_sums}`.\n"
    )
print("copied", len(copies) + 1)
