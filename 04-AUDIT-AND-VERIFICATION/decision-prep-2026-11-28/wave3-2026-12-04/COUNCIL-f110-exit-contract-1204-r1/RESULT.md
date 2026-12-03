RULING: Adopt option (c) for F-110 and require PR #33 to preserve exit `1` for every CRITICAL finding, reserve `2` for invocation errors, and use `3` for incomplete scans without CRITICAL findings.

| Exit | Exact condition |
|---:|---|
| `0` | The scan completed for all selected Python files and reported no CRITICAL findings. A successful `--help` invocation also exits `0` without scanning. |
| `1` | The scan reported at least one CRITICAL finding, including when a selected file failed to read, decode, or parse. |
| `2` | `argparse` rejected the arguments or the CLI rejected the root as an invalid directory. |
| `3` | At least one selected Python file failed to read, decode, or parse, and the scan reported no CRITICAL findings. |

Ruled by: Council (delegated by Aditya, G-3). Second-person check pending with Javed. Aditya may overrule. [Owner decision log](</C:/Users/DELL/Downloads/JARVIS-OPEN-DECISIONS-2026-11-27.md:157>)

## REASONS

- **CONFIRMED.** The original ruling gave CRITICAL precedence and assigned incomplete-only scans exit `2`. Master already uses `2` for invalid roots, alongside `argparse` usage errors. PR #33 preserves that distinction but returns `3` in the mixed case. This ruling supersedes the original incomplete-only assignment and the earlier APPROVE as it applies to #33’s exit contract. `RULING-COUNCIL-batchH-medium-r2.md:319–331`, `aec1c87:01-CORE-ENGINE/tools/interpreter_trace.py:580–585,613`, `7c199fe:01-CORE-ENGINE/tools/interpreter_trace.py:634–647,679–683`, `R-crosscheck-code-prs-1204-r1/RESULT.md:29–34`.
- **CONFIRMED.** Master’s Stage 7 only stops on `1`. PR #32’s stop on every nonzero exit blocks incomplete scans and invocation failures as well. Giving `1` precedence also preserves the signal for callers that route CRITICAL findings by status. Callers that need both facts must read the report as well as the exit code. `aec1c87:02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:463–473`, `2bf3e5b:02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:463–479`, `02-DOCUMENTATION/03-governance/VERIFICATION_2.md:252–257,346–351`.

## CONDITIONS

- **PR #33 CLI and tests.** Emit `INCOMPLETE SCAN` even when the exit is `1`. Keep the findings array on JSON stdout and the incomplete summary on stderr. In text mode, keep both the CRITICAL findings and the incomplete summary visible. Align the module docstring, `--help`, and `test_interpreter_trace_exit_status.py`. Javed must check clean, CRITICAL-only, mixed, read, decode, syntax, invalid-root, and malformed-argument cases. Retain the peripheral CLI and BOM regressions. `7c199fe:01-CORE-ENGINE/tools/interpreter_trace.py:18–28,634–683`, `7c199fe:01-CORE-ENGINE/tests/test_interpreter_trace_exit_status.py:18–72`, `7c199fe:01-CORE-ENGINE/tests/test_fable_periph_interpreter_trace.py:320–349,486–490`.
- **Operator docs.** Correct PR #32’s precedence text and land its nonzero stop rule before or with #33. Align the runbook’s Stage 7 and “Five Commands” entry, the `CLAUDE.md` Commands entry, and both `VERIFICATION_2.md` invocations. Each should state the rule or point to Stage 7. `2bf3e5b:02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:463–479,1477–1488`, `CLAUDE.md:52–54`, `02-DOCUMENTATION/03-governance/VERIFICATION_2.md:252–257,346–351`.
- **Subprocess wrapper.** Document that `run_interpreter_trace()` exposes stdout only. Any caller using it as a gate must receive the subprocess status and diagnostics, with an integration test covering that path. The current integration test checks report content. `01-CORE-ENGINE/capabilities/security_assistant.py:84–92`, `01-CORE-ENGINE/capabilities/tests/test_security_assistant.py:25–35`.

## DISSENT

- **SUSPECTED.** External scripts may still stop only on `1`, or may have adopted #33’s proposed mixed-case `3`. This read-only review verified the repository refs and governance records. External callers and test execution remain unverified. `RULING-COUNCIL-batchH-medium-r2.md:329–331`, `R-crosscheck-code-prs-1204-r1/RESULT.md:33–34`.