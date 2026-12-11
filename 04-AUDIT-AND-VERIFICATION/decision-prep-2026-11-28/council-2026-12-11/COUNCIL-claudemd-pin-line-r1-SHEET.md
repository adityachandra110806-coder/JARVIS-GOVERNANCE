# COUNCIL-claudemd-pin-line-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya asked on
2026-12-11 that this change be verified and put to the Council before it is made. Second-person
check: pending (Javed).

## Proposed change (branch m1/host-pins, worktree D:\jarvis-work\m1\nproc, file CLAUDE.md line 153)
Replace the phrase
  `the jarvis-sandbox:py312 image built from a digest-pinned base (PIN-PENDING today)`
with
  `the jarvis-sandbox:py312 image built from a digest-pinned base (python:3.12-slim pinned by digest
  and pytest hash-locked on 2026-12-11, branches m1/pin-sandbox-base and m1/host-pins; review
  pending, not yet built on a host)`

## Facts to verify
- D:\jarvis-work\m1\nproc\deploy\sandbox\Dockerfile: FROM line is `python:3.12-slim@sha256:5b5fe805...`;
  pip installs requirements-sandbox.txt with --require-hashes --only-binary=:all:.
- Review D:\jarvis-work\m1\REVIEW-small-branches-1211.md (item 1 SHOULD-FIX names this line).
- CLAUDE.md lines 11 and 253 (platform requirements.txt still PIN PENDING) are accurate and are NOT
  changed.
- CLAUDE.md is the repository's instruction file for Claude Code; the change is documentation only
  and lands on a draft-PR branch, never master.

## Rule
RULING: APPROVE / REJECT / AMEND (give exact replacement text), REASONS, CONDITIONS.
Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed).
