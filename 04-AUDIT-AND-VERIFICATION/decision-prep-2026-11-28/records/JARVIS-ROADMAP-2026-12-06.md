# JARVIS roadmap: what is left and what each step waits on (2026-12-06)

**Where we are:** Gate B passed on an Ubuntu 24.04 VM (official since 2026-12-04). There are 19 open PRs (#31–#34, #36–#50) on master aec1c87, and they combine cleanly in the documented order, checked locally on 2026-12-06. JARVIS **cannot be deployed yet**: no daemon entry point exists, and F-093/F-094 still block startup on any machine. Both are parked.

**The main bottleneck now is Javed:** merges, security reviews, the F-107 verdict, answers, and second-person checks. Codex credits come second.

| # | Step | What it is | Waiting on | Status |
|---|---|---|---|---|
| 0 | Merge the open PR stack | 19 PRs, in the order in `JARVIS-MERGE-ORDER-2026-12-04.md`. #49/#50 (B6) go last and are drafts. | Javed | Ready |
| 1 | **F-093 / F-094 remedies** | ScopeGuard is advisory, and the confined sweep fails preflight. Both block startup. | A new design route. The B1/C1 fixture experiments were parked after their kit failed its final review. | Parked |
| 2 | Daemon entry point (G5) | The runbook starts `python -m main`, which doesn't exist. | Step 1 accepted | Not started |
| 3 | B6 KillSwitch (F-098/F-099) | Draft PR #49 plus follow-up #50. Both reviews passed; Windows and Linux test suites done. | Javed's security review. The systemd proofs on a disposable VM are parked: the kit failed three safety reviews (see the decision briefs). | Under review |
| 4 | High findings | **F-109, F-103 and F-096 designs accepted at G0** (no implementation yet). F-107 packet VERIFIED. Others: F-102/F-118, F-105, F-132. | Javed (F-107 verdict, F-109 review, F-132 answers); Council approval for the protected bootstrap edit (F-109) | Designs done; implementation not authorized |
| 5 | F-092 closure | Gate B credited. A5 timing stays a provisional test-timing note. | Javed's PR #1 review plus an independent security review | Waiting |
| 6 | Real host (B4) | Choose the server; F-135 clock evidence; F-006 on that host | Steps 1–2 (deferred by owner decision) | Deferred |
| 7 | Live validation (Stage 13B/C) | Kill switch live, autonomy limits, audit persistence, confinement, recovery approval | Steps 1, 2, 6 | Blocked |
| 8 | Arming (Stage 15) | Switch JARVIS on at OBSERVE first | Step 7 | Blocked |
| 9 | Certification (B8) | Frozen until the above passes | Step 8 + owner decision | Frozen |

**Owner actions now:** see `JARVIS-DECISION-BRIEFS-2026-12-06.md`.
- Send Javed `JARVIS-MESSAGE-TO-JAVED-2026-12-06.md` and the F-107 packet.
- Write the Decision sections on #49 and #50.
- Choose the next step for the B6 systemd proofs.
- Delete or keep the trace clone.
- Restore the laptop sleep setting.
- Earlier items: A5 signing key, A8 VeraCrypt, A9/I3, H3, I2, I4.

**Fastest path forward:** Javed merges and reviews; then a new F-093/F-094 design route; then the daemon entry point; then the B6 systemd proofs and integration; then the host, live tests and arming.

Sources: `JARVIS-OPEN-DECISIONS-2026-11-27.md`, `followups\wave3-2026-12-04\WAVE3-TRACKER.md`, `FINDINGS.md` (#39/#48), `HARDWARE_RUNBOOK.md`.
