"""Update the cover's census section for census r4 and recopy the census files. Run with python -I."""
import shutil, sys

B = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-aec1c87"
C = r"D:\jarvis-work\f107-b3a-aec1c87\census"
for n in ("CALLER-CENSUS-aec1c87.md", "census-lexical-aec1c87.md", "census_scan_v2.py"):
    shutil.copyfile(f"{C}\\{n}", f"{B}\\03-census\\{n}")

f = f"{B}\\COVER-BRIEF.md"
t = open(f, encoding="utf-8").read()
i = t.index("## 5. Caller census")
j = t.index("## 6. Questions for the reviewer")
new = """## 5. Caller census (r4, `03-census/CALLER-CENSUS-aec1c87.md`)

Re-derived at `aec1c87` with every line re-cited (r3), then corrected after the independent check `R-f107-evidence-verify-1204-r3` (r4). Changes from the 87aaf21 r2 census:
- `capabilities/reflection.py:73` reaches the writers (`run_project` -> `demo_harness` `MissionRunner.run` -> `run_step`).
- Both harnesses reach `verify_chain` through `Runtime.preflight()` (`demo_harness.py:545`, `memory_documents_integration_harness.py:81`); neither blocks on the result.
- The five direct test calls missed by the old lexical scan (`tests/test_h0.py:902,1133,1150`; `tests/test_review_regressions.py:255,263`) are listed; the AST scanner `census_scan_v2.py` finds them.
- `core/f108_launcher.py:140-141` (`serve` -> `launch_one` -> worker `Popen`) is what actually starts the worker, so it reaches the writers on POSIX only (on Windows no worker is spawned, `:133-138`); `core/bootstrap.py:190` default `main` runs preflight; `core/route_entrypoint.py:591` production `main` calls `supervise(payload)`.
- r4: indirect test drivers are listed (15 test files have driver calls, 6 of them with no direct AuditLog site), e.g. `capabilities/tests/test_reflection.py:8,25` and `tests/test_spawn_boundary_integration.py:109,199`. Driver rows are lexical: some calls hit fakes.
- r4: the `Runtime()` constructor count is 5 (r3 said 6 but listed 5).
- r4: error handling is qualified: a pre-dispatch audit write failure becomes `BLOCKED` (via the `_refuse` write) or `ESCALATED` (`mission_runner.py:898-930`); only post-dispatch failures, a failed `_refuse` write, and halt/scope/autonomy errors propagate. With the D1 patch, a raised COMMIT (`commit_ambiguous`, patched `audit_log.py:528-534`) can leave a committed OUTCOME row, so the action status must be read from durable state rather than assumed `UNKNOWN`.
- Current-source delta 87aaf21 -> aec1c87: in production source only `capabilities/demo_harness.py` citations moved (F-008). In tests, `tests/test_demo_harness.py:66-95` adds a runtime/audit-close test, and AuditLog citations shifted in `test_objection`, `test_f108_proposal`, `test_patch` and `test_review_regressions` (details in the census).
- Counts: 11 non-test modules reach AuditLog; 13 test files have direct AuditLog sites.
- Observation (not a ruling), unchanged: no production caller reads `AuditWriteError.admission_hold`, `.stage` or `.outcome`.

"""
t = t[:i] + new + t[j:]
open(f, "w", encoding="utf-8", newline="\n").write(t)
print("cover census section updated")
