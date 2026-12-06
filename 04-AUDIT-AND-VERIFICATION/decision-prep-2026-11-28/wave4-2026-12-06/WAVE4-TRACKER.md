# Wave4 tracker (2026-12-06): Claude-only work

Plan: C:\Users\DELL\.claude\plans\pasted-content-id-563f-jarvis-graceful-gray-of-b10e5d28-c7c3-4f24-b7a8-29adc7c5f8c8.md
Owner approval: Aditya approved the plan in chat on 2026-12-06. Q&A answers:
- worktrees: "remove safe ones"
- CI: "add as a draft PR"
- scope: WP4, WP5 and WP6 included

Approving the plan was the fresh OK for the listed commits and pushes only. No Codex was used. Reviews and Council work were done by fresh read-only Claude agents (G-3 EDIT 12-04). Scratch is in D:\jarvis-work\wave4-2026-12-06.

| WP | Item | Branch / location | Review | State |
|---|---|---|---|---|
| WP1 | fast-forward local master; f010 check; remove safe worktrees | housekeeping-log.md (D:) | n/a | DONE: ff to aec1c87; f010 9410ac7 already on master (cherry '-'); 30 removed (5 left as folders because of permission-denied pytest temp, de-registered) |
| WP2 | cross-drive test_is_within_filesystem_root | fix/test-fsroot-cross-drive | PASS | full suite pending, then commit/push/PR |
| WP3 | FINDINGS dedupe F-100/F-112..F-116, F-131/F-132 order, F-093/F-094 refs | docs/findings-register-dedupe-1206 (stacked on #48) | pending | edit done; census: 130 unique rows, dispositions identical |
| WP4 | interpreter_trace blind spots | fix/interpreter-trace-blind-spots | pending | worker running |
| WP5 | F-093 paper-only no-tool-image proposal | W-f093-notoolimage-proposal-1206-r1\ | pending | worker running |
| WP6 | records + CLAUDE.md | Downloads OPEN-DECISIONS / ROADMAP appended; docs/claude-md-state-1206 | CLAUDE.md review pending | records DONE |
| WP7 | CI workflow | ci/hermetic-tests | pending | file written |

Not fixed, noted for Council/Aditya:
- F-038 row order (after F-040).
- F-092, F-114 and F-130 are still OPEN although their fixes are merged.
- Disposition values outside the register's vocabulary (PARTIALLY FIXED/CLOSED/ADDRESSED, CLOSED, ACKNOWLEDGED, DOCUMENTED).

## Status update (2026-12-06 evening, and after the usage-limit reset)
- WP2: PR #52 (7d45620, signed). Review PASS. Suite: 2023 passed, 2 failed (F-122 pair).
- WP3: PR #53 (3a5530a, signed), stacked on #48. Review PASS. Decision pending (Aditya).
- WP6: PR #54 (80742f0, signed), CLAUDE.md. Review PASS WITH EDITS, edits applied. The Downloads records got appended corrections.
- WP4: draft PR #55. Two reviews, PASS WITH EDITS. The shared .open(name, mode) regression is fixed with 3 tests added. Suite: 2078 passed, 2 failed (F-122 pair). Repo scan unchanged at 0C/10H. Decision pending (Aditya).
- WP7: commit 89c125e (signed), local only on ci/hermetic-tests. **Push refused: the gh token lacks the `workflow` scope.** Aditya must run `gh auth refresh -h github.com -s workflow`. Review PASS WITH EDITS, edit applied.
- WP5: COUNCIL-f093-notoolimage-review-1206-r1 = **REVISE**: B1-B6 blocking; PC2 and PC4 FAIL. Council says NTI is diagnostic-only and cannot by itself close F-093/F-094. r2 is being written: W-f093-notoolimage-proposal-1206-r2. One more round is allowed.
- The usage limit hit 3 reviewers mid-run. They were resumed after the reset and none of their work was lost.- WP5 FINAL:
  - r2 was reviewed by a fresh Council agent (COUNCIL-f093-notoolimage-review-1206-r2): **ACCEPT WITH REQUIRED EDITS E1-E7**, all PC1-PC7 PASS (PC3/PC5 conditional on the edits).
  - E1-E7 applied in W-f093-notoolimage-proposal-1206-r2a. The Director verified each edit; the file is UTF-8 without BOM and has no personal data.
  - Accepted at G0 as reusable design pieces only: the account split, the authenticated preflight transaction and the halt channel.
  - It authorizes no implementation, scope, install or experiment. It closes no finding and lifts no hold. NTI is diagnostic-only.
  - Aditya decides next:
    - diagnostic-only scope, or keep it as paper only
    - the jarvis-state account
    - the halt sink as a new root component
    - confirming D-1(b)
    - protected-file scope, in order with P1
    - experiments X1-X5b on a VM clone
    - the P1 dependency
    - how to record the findings ("resolved for NTI profile only", never closed)
## 2026-12-06 later
- WP7: draft PR #56 is open. First CI run: Windows 6 failed / 2028 passed; Ubuntu 3 failed / 1966 passed.
  - All failures are either known (fixed by #37/#38, #45, #52) or caused by the CI environment:
    - test_h0 8.3 short-path test bug
    - f108 non-root Python, refused by exec_verify by design
  - Findings were posted on #56.
- #55: Aditya APPROVE, recorded in the PR; marked ready.
- B6 proofs:
  - Aditya EDIT: Javed runs them; scope extended to P1-P4 (all 74 rows).
  - The conflicting (b)/(c) messages were resolved by a direct question; the answer was (a).
  - Manual checklist W-b6-manual-checklist-1206-r1. Council COUNCIL-b6-manual-checklist-1206-r1: POSTABLE WITH REQUIRED EDITS. Both edits applied (fusectl, alerts/journal), plus 3 recommended ones. Driver hash d5850b1c... re-verified.
  - Published at JARVIS-GOVERNANCE c119376. File sha256 22c5995e... verified against the raw download.
  - Posted on #49 and issue #51. #49/#50 stay draft.