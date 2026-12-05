# Decision briefs for Aditya (2026-12-06)

Prepared by Claude. These are facts and options only. The decisions are yours, recorded in the PR Decision sections or in chat, and Javed does the second-person check. Where I give a recommendation it is labelled as one.

---

## 1. PR #49: B6 KillSwitch CP-07/08 (draft)

**What it does**
- KillSwitch admits work only with a verified manifest, an ARMED safety-DB row and a matching ARMED witness, checked independently against HALT.
- A bare install refuses. There is no arm(); trip() latches first and writes both sinks independently.
- The latch is process-wide.
- Bootstrap opens no database when the safety binding is missing or store separation can't be proven.

**Authority:** Council B6 scope (re-pinned 12-03), amended 12-04 (seven extra paths, each limited to named functions). Your 12-03 decision allowed coding, with the PR kept as a draft.

**Evidence at the branch head (9a65035)**
| Check | Result |
|---|---|
| Codex review (R-b6-impl-1205-r2) | PASS |
| Independent Claude review | PASS. Mutation-checked: putting the old code back makes the new tests fail. |
| Windows full suite | Only the 2 known F-122 failures, which fail on the base commit too. |
| Linux, Gate B VM | B6 tests pass. The Linux-only database-file test passes. The full suite's other 3 failures are the known baselines that #38 and #45 fix. |

**Open gaps (already listed in the PR)**
- **Systemd enforcement proofs:** you approved running them on a disposable VM. The proof kit failed three safety reviews, so it is parked and nothing ran (see brief 3).
- **H3/L3:** the database-file identity check can't be tied to SQLite's own connection using the standard library. Proving it needs the VM run.
- **M1:** real directory ownership, ACL and mode enforcement have only been exercised in emulation.
- **M2:** the demo harness now imports the tests package (Class S coupling).

**What your Decision section needs to say**
- What you decide: for example, "approve for Javed's security review; keep draft until the systemd proofs exist", or "hold".
- Why.
- That the second-person check and the merge are Javed's.

## 2. PR #50: B6 follow-up (draft, stacked on #49)

**What it does**
- Two test harnesses refuse cleanly, instead of crashing, when startup is blocked. Nothing is dispatched in either case.
- Two comment-only fixes.

**Authority:** Council COUNCIL-b6-harness-scope-1205-r1, which put these edits in a separate PR.

**Evidence:** Windows full suite has only the 2 known F-122 failures. The new tests fail on the old code.

**Gaps:** none of its own. It depends on #49 and merges after it.

## 3. B6 systemd proofs: what next?

**Status:** parked. Three kit reviews failed (r1, r2, and the final r3 under Council ruling (a)). The defects were in the kit, not in B6. No clone was ever created.

**Options**
- **(a) Leave parked.** #49 stays draft; Javed reviews the code without the proofs; we revisit later. No cost now.
- **(b) Ask Council for a new ruling on a much smaller kit,** for example P1 (real ownership and permission checks) plus P3 (exit-78 restart suppression). Smaller means fewer places for a safety gap. It costs Codex and Claude rounds, with no guarantee the kit passes.
- **(c) Run selected proofs by hand, together.** I prepare each command; you watch it run on a fresh clone; every output is recorded. This avoids the automated-kit problem, but it takes your time and the evidence is less mechanical.

**My recommendation (labelled as such):** (a) now, so Javed's code review isn't blocked, then (c) for P1 and P3 when you have an hour. Hand-run evidence for those two settles the most important open gaps (M1 and exit-78) with the least machinery.

## 4. A5 trace clone `jarvis-a5trace`

**What it is:** a powered-off linked clone of the Gate B VM, used for the A5 timing trace.

**Evidence:** off the VM already, both on your laptop (D:\jarvis-vm\evidence-2026-12-04\a5-trace and D:\jarvis-vm\evidence-2026-12-05\a5-repeat) and in JARVIS-GOVERNANCE. Council asked that the 20 individual repeat test logs also be exported before deletion; I'm doing that now.

**Options:** keep it (it uses disk space on D:) or delete it. Deleting removes only the clone and its own differencing disk. The official VM jarvis-gateb2 and its snapshots stay. Deletion can't be undone.

## 5. Small items
- **Laptop sleep:** "sleep when plugged in" is set to Never (I set it during a long test run). Tell me the minutes to restore, or change it in Power settings.
- **Official Gate B VM:** powered off, with offline snapshot pre-a5-trace-1204. Turn it on only if you want it running.
