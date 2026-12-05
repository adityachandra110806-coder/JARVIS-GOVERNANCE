"""Apply R-f107-evidence-verify-1204-r5 cover/summary/manifest corrections. Run with python -I."""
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


A5_NOTE = "(not attributed to the patch: the unpatched Linux run did not hit it, but one run cannot show it is patch-independent; cause unresolved)"
edit(f"{B}\\COVER-BRIEF.md", [
    ("2. **F-092 A5 deadline overshoot (unrelated to the patch):**",
     f"2. **F-092 A5 deadline overshoot {A5_NOTE}:**"),
    ("In tests, `tests/test_demo_harness.py:66-95` adds a runtime/audit-close test,",
     "In tests, `capabilities/tests/test_demo_harness.py:66-95` adds a runtime/audit-close test (shifting the later AuditLog citations in that file; see the census),"),
    ("The VM runs here are hermetic runs as an ordinary user;",
     "The VM runs here are default-suite runs as an ordinary user (the default suite is meant to be hermetic but sent one real SSDP multicast packet, F-140, which failed under UFW);"),
])
edit(f"{E}\\SUMMARY-aec1c87.md", [
    ("Hermetic test runs only; no target-host permission proof.",
     "Default-suite test runs only (meant to be hermetic, but one test sends a real SSDP multicast packet, F-140, which failed under UFW on the VM); no target-host permission proof."),
    ("2. **F-092 A5 timing (unrelated to the patch):**",
     f"2. **F-092 A5 timing {A5_NOTE}:**"),
    ("a separate isolated-run result of 2.03 s (1 of 10 quiet runs) was reported earlier.",
     "a separate 2.03 s result was reported earlier from a 10-run isolated loop on a quiet VM; which invocation produced it is not recorded."),
])
shutil.copyfile(f"{E}\\SUMMARY-aec1c87.md", f"{B}\\04-evidence-b3a\\SUMMARY-aec1c87.md")

rows = [
    ("test_codex_cli_dispatcher.py", "fd84339685bfbaf635a22a8ee3c3a1031e071aec3269cc1ba477e557032272e1", 20623, "0e911579e40d72d65c8b26838b268dfd03f0538d"),
    ("test_continuous_cycle.py", "ea1027269721c72656b6228f8d89e164a3add92d5bb5940f2c464ab06f7f64c3", 51570, "a82e8bda4d151b9fefb36f3430649b6d6626c69a"),
    ("test_observation_sources.py", "b0d47efc3e6ebd11ac1ad92a3ee1bec8ef36e4234a6ffeeb396f12f648606e0a", 17872, "a7f3f070dff13ad7d979d5b892a044ace580a1fc"),
    ("test_protected_state_registry.py", "5f26037beff3e9c662c44e2e9eb2a1783907be3e45c68fdacfac9458da25f6a6", 7372, "b479ce3b9eb4af94883a3f066eb25f58bb2974ac"),
    ("test_route_entrypoint.py", "304c9f2f46c9582148fd1350fb1d7e76ffdafdbb41e683ccd266533ea43c86f7", 41415, "ae61eb629a867b513b787a19a92ba52d7f4e3ad9"),
]
add = "".join(
    f'    "| `01-CORE-ENGINE/tests/{n}` | `{h}` | {s} | `{b}` |",\n' for n, h, s, b in rows)
m = r"D:\jarvis-work\f107-scripts\manifest_aec1c87.py"
edit(m, [
    ('    "Hashes computed by Claude from `git -c core.autocrlf=false archive aec1c87` bytes (`git hash-object --no-filters` for the blob).",\n',
     '    "",\n'
     '    "AuditLog-referencing tests carried forward from the 87aaf21 manifest for interpreting the runs (bytes unchanged since 87aaf21; `test_continuous_cycle.py` holds driver calls the census lists):",\n'
     '    "",\n'
     '    "| Path at aec1c87 | SHA-256 (committed bytes) | Bytes | Git blob |",\n'
     '    "|---|---|---|---|",\n'
     + add +
     '    "",\n'
     '    "Hashes computed by Claude from `git -c core.autocrlf=false archive aec1c87` bytes (`git hash-object --no-filters` for the blob).",\n'),
    ('"03-census": ("Caller census r5 at aec1c87, its AST scanner (r5) and the generated appendix", "NON-INDEPENDENT"),',
     '"03-census": ("Caller census r6 at aec1c87, its AST scanner (r6) and the generated appendix", "NON-INDEPENDENT"),'),
])
print("cover, summary, manifest script updated")
