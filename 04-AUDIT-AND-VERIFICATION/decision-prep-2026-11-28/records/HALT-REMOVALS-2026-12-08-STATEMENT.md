# HALT removals on 2026-12-08 (statement, 2026-12-15)

Added under Council ruling COUNCIL-fix1215-w5 item 14 (family Codex/GPT; findings JV-GOV-2160, JV-GOV-2161, JV-GOV-2351). This statement is the public record of the events; it names no machine and no person.

## What happened

- During two manual-checklist proof runs on 2026-12-08 (the first and third runs of that checklist), the checklist driver's HALT-removal step removed the HALT file on two disposable VM clones. A Claude agent was the operator.
- The two disposable-clone runs had general owner authorization. No HALT-specific, per-run authorization is recorded for either run. No rule required one at the time.
- After each removal HALT was restored, and the run evidence records the restored file as byte-equal to the original.
- Both targets were disposable clones. No production host and no real host was affected.
- These two removals are recorded as done without per-run human authorization.

## The parked proof kit

A parked proof kit on this branch also contains a HALT-removal step. No run of the parked kit was found (this rests on the absence of run evidence, not on a positive record).

## The later approval record (finding JV-GOV-2351)

A later proof flow gates its HALT-release step on an approval record file. That record is agent-writable: it fails to establish owner authorization. Its ID pattern was also widened without independent review (findings JV-GOV-2140, JV-GOV-2180).

## What follows

- A HALT-removal rule was ruled by the Council (COUNCIL-fix1215-w5 item 14) and adopted on 2026-12-15 by the Council under the owner's delegation (COUNCIL-fix1215-w7); the owner may overrule. Its text is in the code repository (`02-DOCUMENTATION/03-governance/HALT-REMOVAL-RULE-2026-12-15.md`, docs branch stacked on PR #94). The adoption grants no per-run authorization.
- See `HALT-PATH-RETIREMENT-NOTICE-2026-12-15.md` in this folder.

Prepared by: a Claude agent (fix1215 wave W5). Ruled by: the Council under the owner's delegation (COUNCIL-fix1215-w5, family Codex/GPT). Second-person check: pending (the second-person reviewer).
