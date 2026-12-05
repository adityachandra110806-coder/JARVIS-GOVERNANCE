# Merge order for Javed (2026-12-04)

Written by Claude for Aditya to pass on. Claude merges nothing; Javed merges. Master is `aec1c87`.

**Tested result:** master + every PR below merged together (a throwaway copy, never pushed) passed with
**0 failures**: Ubuntu 24.04 on the Gate B VM, 1,988 passed; Windows, 2,044 passed. F-092 tests 5/5,
the HALT refusal test (test 1), and test 4 passed on the VM. Owner decision 2026-12-04: the VM Gate B is official.
**Re-run after the wave3 fixes (combined copy b04d8be, VM, runs r4 and r5):** 1,990 passed and 1 failed in each run. Each failure was an intermittent timing test in sync-server code that no PR touches (the F-092 A5 deadline test; the F-010 stalled-request test). The A5 one is a new candidate, disclosed on PR #1.

| Step | PR(s) | Why this order |
|---|---|---|
| 1 | **#37**, **#38** | Master currently fails one F-122 test (strict xfail that now passes). These two make master pass on Windows (#37) and Linux (#38). |
| 2 | **#45**, then **#46**, then **#47** | Owner decision 2026-12-04: APPROVE all three. #45 fixes a test that breaks on pytest 9.2 and marks the smart-home network test `live` (F-140); #47 pins pytest 9.2.0 and must come after #45. |
| 3 | **#31**, then **#32** together with **#33** | Updated 2026-12-04: each now carries its own xfail-marker fix, so each passes on its own. #33 also carries the Council exit contract for `interpreter_trace` (0 clean, 1 any CRITICAL, 2 usage, 3 incomplete without CRITICAL). #33 is stacked on #31; after #31 merges, set #33's base to master. |
| 4 | **#36** | Independent. (#32 moved to step 3: it is #33's companion runbook change and must land before or with #33, per the Codex docs cross-check 2026-12-04.) |
| 5 | **#34**, then **#39** | **Conflict:** both edit the F-134 row in `FINDINGS.md` (and one other line). Whichever merges second needs a hand merge; keep both changes. |
| 6 | **#40**–**#44** | Documentation only; any order. |
| 7 | **#48** | Register closures ruled by Council (F-092, F-017 dispositions; F-138/F-139/F-140 rows). Stacked on #39: merge after #39, then set its base to master. |

| 8 | **#49**, then **#50** | B6 KillSwitch (DRAFT) and its follow-up (DRAFT, stacked on #49). Merge only after Javed's security review and Aditya's Decision sections; #49 still has an open gate (disposable-VM systemd proofs, parked). |

19 open PRs in total: #31–#34 and #36–#50 (updated 2026-12-06).

**Combined check 2026-12-06:** all 19 merged in this order onto aec1c87 in a throwaway local copy (never pushed). Only conflict: the expected #34/#39 F-134 hunks, resolved by keeping #39's side (it already carries #34's wording; one finding row + one summary row; the 2026-11-28 F-134 changelog entry appears once). Windows full-suite result (all 19 PRs combined, laptop kept awake): **0 failed, 2108 passed, 17 skipped, 22 deselected, 22 xfailed** (exit 0; the two F-122 baseline failures are fixed by #37 in this combination). No VM rerun (owner hold).

Notes:
- If a test named `test_parent_deadline_with_independent_blocked_process` fails once on a slow machine, rerun it; it is a load-timing test already on master (passed 10/10 alone on the VM).
- Evidence: `D:\jarvis-vm\evidence-2026-12-04\` on Aditya's laptop, also on branch `records/decision-prep-2026-11-28` in the JARVIS-GOVERNANCE repository.
