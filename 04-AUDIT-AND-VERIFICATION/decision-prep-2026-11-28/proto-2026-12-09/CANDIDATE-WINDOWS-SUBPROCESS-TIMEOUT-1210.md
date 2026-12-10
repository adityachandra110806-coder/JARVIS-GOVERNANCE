# Candidate finding (NOT registered): Windows subprocess timeout not honoured through a .cmd shim

- **Found by:** F-102 S1 independent review B, 2026-12-10 (F102-S1-REVIEW-B.md). **Status:** CANDIDATE. Aditya decides whether to register it.
- **Where:** core/codex_cli_dispatcher.py, which uses subprocess.run(timeout=...). The docstring at about lines 45-54 understates the risk.
- **What:** on Windows, when the dispatcher times out, subprocess.run kills only the direct child (cmd.exe running the .cmd shim) and then calls communicate() with no time limit. The python grandchild still holds the output pipes, so the call blocks until the grandchild exits. A grandchild that never exits hangs the caller forever. This explains the earlier hang of test_real_subprocess_timeout_raises_timeout_expired_not_generic_error, which takes about 30 s with timeout_seconds=1.0 on both master aec1c87 and the F-102 head.
- **Impact:** a real codex .cmd shim on Windows would ignore timeout_seconds. Linux is expected to be prompt (not verified).
- **Not caused by F-102 S1:** it is pre-existing on master.
- **Suggested fix (kernel; needs the Council -> review process):** kill the whole process tree on Windows (Job Object or taskkill /T), drain with a time limit, and assert the elapsed time in the test.
- **Severity suggestion:** Medium (an availability/hang risk in the dispatch path; it fails closed, but it does not return).
