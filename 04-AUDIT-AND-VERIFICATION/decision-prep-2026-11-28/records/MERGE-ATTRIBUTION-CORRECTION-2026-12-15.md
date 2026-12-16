# Merge attribution correction (2026-12-15)

Added under Council ruling COUNCIL-fix1215-w5 item 13 (findings JV-GOV-1901 and JV-GOV-2221; family Codex/GPT). This is an additive correction. The historical records it refers to are unchanged except for one pointer line added after each affected passage.

## What the historical records say

Two records in this folder say that the second-person reviewer merged PR #1 and PR #11 on 2026-11-28:

- the progress log dated 2026-11-28 (one passage);
- the second resume record dated 2026-11-28 (two passages).

## What git records

Git records the owner account as the author of both merge commits: `b592535` (PR #1) and `0e4e50a` (PR #11). The committer field is the hosting service. The author email on merge commits `b592535` and `0e4e50a` matches the address used on the second-person reviewer’s own commits, leaving the merger identity unresolved in Git and pending the owner’s check of the GitHub records.

## What is not verified

- The GitHub merger identity for PR #1 and PR #11 is unverified. Checking it is an owner item.
- Whether either merge had a second-person approval is unverified, pending the same owner check.
- Until the owner's check is recorded, these two merges should not be cited as carrying a second-person check.

## Owner-only items (not done here)

Check the GitHub merger and review records for PRs #1, #11 and #18; require at least one approving review on `master`; use distinct commit emails per person; create an owner-controlled signing key; commission the retrospective review of the kernel-file commits that reached `master` without a PR.

Prepared by: a Claude agent (fix1215 wave W5). Ruled by: the Council under the owner's delegation (COUNCIL-fix1215-w5 and COUNCIL-fix1215-w7, family Codex/GPT). Second-person check: pending (the second-person reviewer).
