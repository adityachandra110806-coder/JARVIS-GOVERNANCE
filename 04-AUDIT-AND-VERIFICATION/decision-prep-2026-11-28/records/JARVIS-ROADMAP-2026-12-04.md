# JARVIS roadmap: what is left and what each step waits on (2026-12-04)

**Where we are:** the code-on-Linux evidence is done. Gate B passed on an Ubuntu 24.04 VM (owner decision 2026-12-04), and master plus the open PRs passed with 0 failures on Ubuntu and on Windows (later re-runs: 1 intermittent timing failure each, in untouched sync-server tests). JARVIS **cannot be deployed yet**: no daemon entry point exists, and F-093/F-094 block startup on any machine.

**The two main bottlenecks:** Codex credits (designs, reviews, Council rulings) and Javed (merges, reviews, answers, second-person checks).

| # | Step | What it is | Waiting on | Status |
|---|---|---|---|---|
| 0 | Merge the open PR stack | 17 PRs (#31-#34, #36-#48), in the order in `JARVIS-MERGE-ORDER-2026-12-04.md` | Javed | Ready; all decisions recorded |
| 1 | **F-093 / F-094 remedies** | F-093: ScopeGuard is advisory (not OS-enforced). F-094: the confined sweep fails preflight's workspace check. Both block startup. | Codex credits → Council disposition of O2 v3 (failed G1) → new design + review | Blocked |
| 2 | Daemon entry point (G5) | The runbook starts `python -m main`, which does not exist: design + build the real entry point and shutdown hook | Step 1 accepted (or B6 reaching its integration gate) | Not started |
| 3 | B6 KillSwitch (CP-07/08, F-098/F-099) | Approved scope; WIP commit e451a91 is broken, no PR | Codex credits; then Linux proofs on the VM; Javed's security review | Blocked |
| 4 | High findings | F-096, F-102/F-118, F-103, F-105, F-107, F-109, F-132 (plus ~45 Medium/Low with rulings) | Codex credits (designs/reviews); Javed (F-107 review, F-132 answers) | Each ruled; most need design → fix → review → PR |
| 5 | Javed's reviews | F-107 AuditLog (B3), Trusted Controller (B1, SS183), later B6 | Javed accepting his roles; B3 review bundle (Claude can build now) | Waiting |
| 6 | Real host (B4) | Choose the server (earlier plan: Hetzner VPS, separate admin email, 2FA); then F-135 clock evidence, F-006 on that host, real network isolation | Steps 1-2 (owner decision 2026-12-04: defer until F-093/F-094 remedies) | Deferred |
| 7 | Live validation (Stage 13B/C) | Tests 2, 3, 6-9, 11-14: kill switch live, autonomy limits, audit persistence, concurrency, confinement, recovery approval, blast radius, resource limits | Steps 1, 2, 6 (13C also needs an owner decision for APPROVE_TO_ACT) | Blocked |
| 8 | Arming (Stage 15) | Switch JARVIS on, at OBSERVE first, raising autonomy step by step | Step 7 | Blocked |
| 9 | Certification (B8) | H0 certification is frozen; reopened only after the above passes | Step 8 + owner decision | Frozen |
| 10 | Later product decisions | A5 pipeline activation (B9); objection log going live (B10, needs the F-015 fix first); capability modules to production (G1) | Separate owner decisions | Deferred |

**Owner actions available now:** send Javed the update; refill Codex credits; create the commit-signing key (A5); set up the encrypted VeraCrypt backup on E: and copy the T1A hash on paper (A8/A9/I3); say "go" for branch protection (H3), the B3 review bundle, and the approved scratch cleanup (I4); give the reviewer-letter recipient or drop it (I2).

**Fastest path forward:** Codex credits → F-093/F-094 designs → daemon entry point → B6 → host → live tests → arming.

Sources: `JARVIS-OPEN-DECISIONS-2026-11-27.md` (decision log), `FINDINGS.md`, `HARDWARE_RUNBOOK.md` Stages 9-15, `GATE-B-VM-SUMMARY.md`.
