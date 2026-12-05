"""Write MANIFEST.md and SHA256SUMS for the aec1c87 F-107 bundle. Run with python -I."""
import hashlib, os

OUT = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-aec1c87"
ROLE = {
    "01-target-aec1c87": ("Unpatched repository file at aec1c87 (committed bytes)", "repository copy"),
    "02-patch/F-107-D1-PROPOSED.patch": ("The D1 r2 patch under review", "pinned input (independently reviewed r2)"),
    "02-patch": ("Scratch output of applying the patch (never committed)", "NON-INDEPENDENT"),
    "03-census": ("Caller census r8 at aec1c87, its AST scanner (r8), the construction grep and the generated appendix", "NON-INDEPENDENT"),
    "04-evidence-b3a": ("B3-a test runs and traces at aec1c87 (Windows, official Gate B VM)", "NON-INDEPENDENT"),
    "COVER-BRIEF.md": ("Cover brief for Javed", "NON-INDEPENDENT"),
    "05-HISTORY-POINTER.md": ("Pointer to the superseded 87aaf21 packet", "NON-INDEPENDENT"),
}

def role(rel):
    best = ""
    for k in ROLE:
        if (rel == k or rel.startswith(k + "/")) and len(k) > len(best):
            best = k
    return ROLE.get(best, ("", ""))

files = []
for root, _, names in os.walk(OUT):
    for n in names:
        rel = os.path.relpath(os.path.join(root, n), OUT).replace("\\", "/")
        if rel in ("SHA256SUMS", "MANIFEST.md"):
            continue
        files.append(rel)
files.sort()

def sha(rel):
    return hashlib.sha256(open(os.path.join(OUT, *rel.split("/")), "rb").read()).hexdigest()

lines = [
    "# MANIFEST: F-107 D1 r2 review packet at aec1c87 (2026-12-04)",
    "",
    "Built by Claude (the coding assistant) with `D:\\jarvis-work\\f107-scripts\\build_bundle_aec1c87.py` and "
    "`manifest_aec1c87.py`. Pin: master `aec1c878fde45c68620283d60f312f44b1f5aeeb`. "
    "`SHA256SUMS` covers every file except itself (this MANIFEST included).",
    "",
    "| File | Bytes | SHA-256 | Role | Independence |",
    "|---|---|---|---|---|",
]
for rel in files:
    r, ind = role(rel)
    size = os.path.getsize(os.path.join(OUT, *rel.split("/")))
    lines.append(f"| `{rel}` | {size} | `{sha(rel)}` | {r} | {ind} |")
lines += [
    "",
    "## Pinned repository references (Council B3-b): read at aec1c87, not copied",
    "",
    "| Path at aec1c87 | SHA-256 (committed bytes) | Bytes | Git blob |",
    "|---|---|---|---|",
    "| `01-CORE-ENGINE/core/bootstrap.py` | `0e4c948a2c15831b532f03a054188f288503dac137bb88798997db5c6848c8d1` | 8759 | `046f45cdfcf1246c9127635526c0d1e970a0c2ca` |",
    "| `01-CORE-ENGINE/core/route_entrypoint.py` | `1239b9a06b3b5756ec15a83066e7c8bc678d156e1a417404c21f6ba1b94709dd` | 31939 | `db8203626050378ba05447f9f2eeb6fcc4612c68` |",
    "| `01-CORE-ENGINE/core/mission_runner.py` | `e3c059d127e01cff4374dd0353f6a668c9d7ce93cd92a659b1c00604139b2d7d` | 94572 | `491133ebf037a2d80e9da969d79fb54d107d27d7` |",
    "",
    "",
    "AuditLog-referencing tests carried forward from the 87aaf21 manifest for interpreting the runs (bytes unchanged since 87aaf21; `test_continuous_cycle.py` holds driver calls the census lists):",
    "",
    "| Path at aec1c87 | SHA-256 (committed bytes) | Bytes | Git blob |",
    "|---|---|---|---|",
    "| `01-CORE-ENGINE/tests/test_codex_cli_dispatcher.py` | `fd84339685bfbaf635a22a8ee3c3a1031e071aec3269cc1ba477e557032272e1` | 20623 | `0e911579e40d72d65c8b26838b268dfd03f0538d` |",
    "| `01-CORE-ENGINE/tests/test_continuous_cycle.py` | `ea1027269721c72656b6228f8d89e164a3add92d5bb5940f2c464ab06f7f64c3` | 51570 | `a82e8bda4d151b9fefb36f3430649b6d6626c69a` |",
    "| `01-CORE-ENGINE/tests/test_observation_sources.py` | `b0d47efc3e6ebd11ac1ad92a3ee1bec8ef36e4234a6ffeeb396f12f648606e0a` | 17872 | `a7f3f070dff13ad7d979d5b892a044ace580a1fc` |",
    "| `01-CORE-ENGINE/tests/test_protected_state_registry.py` | `5f26037beff3e9c662c44e2e9eb2a1783907be3e45c68fdacfac9458da25f6a6` | 7372 | `b479ce3b9eb4af94883a3f066eb25f58bb2974ac` |",
    "| `01-CORE-ENGINE/tests/test_route_entrypoint.py` | `304c9f2f46c9582148fd1350fb1d7e76ffdafdbb41e683ccd266533ea43c86f7` | 41415 | `ae61eb629a867b513b787a19a92ba52d7f4e3ad9` |",
    "",
    "Hashes computed by Claude from `git -c core.autocrlf=false archive aec1c87` bytes (`git hash-object --no-filters` for the blob).",
]
open(os.path.join(OUT, "MANIFEST.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

sums = [f"{sha(rel)}  {rel}" for rel in files + ["MANIFEST.md"]]
sums.sort(key=lambda s: s.split("  ", 1)[1])
open(os.path.join(OUT, "SHA256SUMS"), "w", encoding="utf-8", newline="\n").write("\n".join(sums) + "\n")

# self-check
bad = 0
for line in open(os.path.join(OUT, "SHA256SUMS"), encoding="utf-8"):
    h, rel = line.rstrip("\n").split("  ", 1)
    if sha(rel) != h:
        bad += 1
print("files", len(files) + 1, "mismatches", bad)
