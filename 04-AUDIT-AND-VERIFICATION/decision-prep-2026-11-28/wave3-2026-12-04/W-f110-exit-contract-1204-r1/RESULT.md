Implemented the Council’s exit contract. A CRITICAL finding now returns `1` even when the scan is incomplete. Mixed scans still print `INCOMPLETE SCAN`. JSON mode writes findings to stdout and the summary to stderr. Text mode writes both to stdout.

| Exit | Condition |
|---|---|
| `0` | Scan completed with no CRITICAL findings, or `--help` succeeded |
| `1` | At least one CRITICAL finding, including during an incomplete scan |
| `2` | Malformed arguments or an invalid root |
| `3` | At least one selected Python file failed to read, decode, or parse, with no CRITICAL findings |

**Changes**

- Updated the module docstring, `--help`, and exit handling. [interpreter_trace.py:21](/D:/jarvis-work/f110-fix/01-CORE-ENGINE/tools/interpreter_trace.py:21) · [CLI:635](/D:/jarvis-work/f110-fix/01-CORE-ENGINE/tools/interpreter_trace.py:635) · [exit handling:683](/D:/jarvis-work/f110-fix/01-CORE-ENGINE/tools/interpreter_trace.py:683)
- Covered all eight Council cases, including the mixed result in JSON and text and the existing BOM fixture. [test_interpreter_trace_exit_status.py:17](/D:/jarvis-work/f110-fix/01-CORE-ENGINE/tests/test_interpreter_trace_exit_status.py:17)
- Documented the stdout-only wrapper as a reporting API. Added an integration test for callers that invoke the CLI directly and inspect the exit status and stderr. [security_assistant.py:84](/D:/jarvis-work/f110-fix/01-CORE-ENGINE/capabilities/security_assistant.py:84) · [test_security_assistant.py:44](/D:/jarvis-work/f110-fix/01-CORE-ENGINE/capabilities/tests/test_security_assistant.py:44)

**Verification and deviations**

- Targeted pytest reported **45 passed, 17 xfailed, 48 errors**. Full pytest reported **989 passed, 14 skipped, 21 deselected, 24 xfailed, 1,055 errors**. Both exited `1`. Windows denied creation of the requested basetemp directories, so the fixture-dependent regressions, including the peripheral BOM test and the new integration test, remain unverified by pytest.
- Read-only checks passed all eight Council cases, including BOM handling, both mixed output modes, and `--help`. A real JSON CLI scan of `01-CORE-ENGINE` returned `0`.
- PR #32’s operator documentation and landing order remain outside this worktree’s edit scope.

`git diff --check` passed. HEAD remains `833f6c7`. The diff stat reports **4 files changed, 69 insertions, 21 deletions**. Every path in `git status --short` is allowed.

```text
 M 01-CORE-ENGINE/capabilities/security_assistant.py
 M 01-CORE-ENGINE/capabilities/tests/test_security_assistant.py
 M 01-CORE-ENGINE/tests/test_interpreter_trace_exit_status.py
 M 01-CORE-ENGINE/tools/interpreter_trace.py
```