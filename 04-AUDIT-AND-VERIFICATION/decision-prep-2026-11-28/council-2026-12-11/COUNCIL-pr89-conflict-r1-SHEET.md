# COUNCIL-pr89-conflict-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner delegated rulings (G-3).
Second-person check: pending (Javed). Rules in force: never push/merge to master; no force-push; draft PRs only;
Javed merges in order (#82, #86, #81, #87, #85, #80, #83, #84, then the M1 stack); Decision 45 PR shape.

Facts (D:\jarvis-work\prs\RESULT-push-m1.md): PR #84 head bundle/platform = c3ad34b (updated today, fast-forward).
New stacked draft PRs: #89 integrate/m1-night-shift ec1c093 (base bundle/platform), #90 m1/pin-sandbox-base
(base #89's branch), #91 m1/nproc-linux-fix, #92 m1/host-pins, #93 m1/review-fixes 5d5a40d. #90-#93 are
MERGEABLE onto their bases. #89 shows CONFLICTING (mergeStateStatus DIRTY) on GitHub although local
`git merge-tree origin/bundle/platform integrate/m1-night-shift` is clean; integrate/m1-night-shift contains the
old #84 head 3b2c206 but not c3ad34b; there are 3 merge bases (4df8364, d795003, ed1e487). The tree difference
between c3ad34b and 3b2c206 is the #84 fix merges (identical content already inside the M1 branch via
integrate/m1-base-1210 / the 4 fix branches) plus a conftest docstring change made byte-identical to the M1 file.

Options: (a) leave as is; Javed resolves at merge time (disclosed in #89's body); (b) add ONE merge commit
"merge bundle/platform c3ad34b into integrate/m1-night-shift" on that branch (feature branch, not master; normal
push, no force), then #90 is rebased? (no: #90-#93 would then not contain it — say how GitHub shows them);
(c) cherry-pick-free alternative you prefer. Consider the no-force rule, the stacked PRs' mergeability, reviewer
clarity, and that the b6r1 blocker PR will later stack on #93.

Rule: which option, with exact steps and conditions. Output: RULING, REASONS, CONDITIONS; DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
