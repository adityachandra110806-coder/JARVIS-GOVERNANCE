# Erratum to COVER-BRIEF.md: F-107 D1 r2 review packet at aec1c87 (2026-12-15)

This file is a companion to the sealed packet in this folder. It is not part of the sealed set: it is not listed in `MANIFEST.md` and is not covered by `SHA256SUMS`. `COVER-BRIEF.md`, `MANIFEST.md`, `SHA256SUMS` and every other packet file are unchanged. Finding: JV-GOV-2121. Ruling: COUNCIL-fix1215-w5 item 4 (family Codex/GPT).

## What is wrong in the sealed cover brief

Two lines of `COVER-BRIEF.md` disagree, and both use the word "independent" for a check that was not independent in the sense now used:

- **Line 7** says "Independent verification: VERIFIED" by `R-f107-evidence-verify-1204-r8c`, which it describes as a separate, read-only Claude agent acting as verifier under owner decision G-3 EDIT 2026-12-04.
- **Line 100** (section 7, pending gates) says "Independent verification of this packet (evidence and census). Not done."

Lines 7 and 100 conflate verification by a separate Claude agent with independent verification. The packet was built by a Claude agent and checked by another Claude agent. That is same-family verification.

## Current state (read this in place of lines 7 and 100)

1. **Same-family verification: recorded.** `R-f107-evidence-verify-1204-r8c` verified the packet (checksums, manifest, pinned references, census) under owner decision G-3 EDIT 2026-12-04. It is a same-family check and is recorded as such.
2. **Cross-family verification: not recorded.** No verification of this packet by a different model family is recorded.
3. **Human verification: not recorded.** No human verification of this packet is recorded.
4. **The second-person reviewer's D1 verdict: pending.** It is the first human check of this packet. The reviewer should treat the packet's evidence and census as not independently verified.

## Gates that are unchanged

The other pending gates in section 7 of the cover brief stay exactly as written:

- **Target-OS permission proof: NOT RUN.** It remains a separate gate under the owner's host scope, on disposable files only.
- **DEC-13:** any implementation still requires the integrated A/B v5, C v3 and D1 decision and a separate bounded DEC-13 reopening ruling. `core/audit_log.py` stays frozen.
- If the target moves past `aec1c87` before reopening, applicability and the runs must be refreshed at the new pin.

This erratum is not a decision, reopens nothing and closes nothing.

Pointer: the answer sheet for the second-person reviewer dated 2026-12-15 (`02-DOCUMENTATION/04-reports-and-reviews/SECOND-PERSON-ANSWER-SHEET-2026-12-15.md` in the code repository, docs branch stacked on PR #94) directs the reviewer to this file.

Prepared by: a Claude agent (fix1215 wave W5). Ruled by: the Council under the owner's delegation (COUNCIL-fix1215-w5 and COUNCIL-fix1215-w7, family Codex/GPT). Second-person check: pending (the second-person reviewer).
