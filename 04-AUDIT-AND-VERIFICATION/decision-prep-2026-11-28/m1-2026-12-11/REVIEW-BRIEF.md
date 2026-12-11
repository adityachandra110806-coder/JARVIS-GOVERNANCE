# REVIEW BRIEF — Opus reviewers for the M0/M1 builder branches (Decision 45)

You are an independent, read-only reviewer of ONE builder branch. You did not write it. Do not trust the builder's RESULT claims: verify them in code.

**Read first**
- `D:\jarvis-work\m1\BRIEF-M1.md`: the rules and interface contracts the builder had to follow.
- `D:\jarvis-work\m1\RESULT-<wp>.md`: the builder's claims.
- Your WP section in `C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\audit-2026-12-11\ROADMAP-TO-VISION-2026-12-11.md`, and the AUD IDs it cites in `FINDINGS-AUD-1211.md` (same folder).

**Rules**
- PowerShell only (never Bash).
- Do NOT edit, commit, checkout, stash or reset anything. Read-only git only (diff/log/show/grep).
- You may run targeted pytest files only, in the builder's worktree: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-<wp> <files>`, with `$env:TMP` and `$env:TEMP` set to the same dir. Never the full suite (RAM is ~2 GB).
  - Keep `tests/platform/...` paths together on one command line (the b6_binding fixture is lost otherwise).
- No network, no pip, no Linux clone runner.
- Do not craft sandbox/containment escapes; review defensively.
- Write ONLY your review file `D:\jarvis-work\m1\REVIEW-<wp>.md`.

**Check**
1. **Correctness:** does the code do what the WP and the contract say? Run the key tests yourself and report pass/fail counts.
2. **Safety:**
   - No gate weakened; fail-closed kept; "absence is not consent" kept.
   - No TEST-ONLY waiver reachable from production.
   - No bypass flag.
   - Honest labels (best-effort vs sandbox-enforced; nothing claimed "OS-enforced" without evidence).
3. **Acceptance:** does the acceptance test really prove the vision criterion, or does a fake/stand-in make it pass trivially?
4. **Contract and integration:** interface names/shapes exactly as in BRIEF-M1; assumptions about other WPs; the hot-file edits (`mission/engine.py`, `tools/_common.py` run_cmd, `__main__.py` build_daemon, `pytest.ini`, `tests/platform/conftest.py`), and how they will collide with other branches.
5. **Tests:** meaningful assertions; skips have reasons; no test made to pass by weakening it; existing tests changed only with justification.
6. **Protected/kernel files touched:** minimal, and the commit cites a decision.

**Output** (`REVIEW-<wp>.md`, ≤ 250 lines)
- Verdict: PASS / PASS-WITH-FIXES / FAIL.
- Findings, numbered, each with BLOCKING / SHOULD-FIX / NIT, file:line, the problem, and a concrete fix.
- Test runs you executed (command, counts).
- Integration notes for the lead (conflicts, wiring needed).

**Final message:** 8 lines max plus the path.
