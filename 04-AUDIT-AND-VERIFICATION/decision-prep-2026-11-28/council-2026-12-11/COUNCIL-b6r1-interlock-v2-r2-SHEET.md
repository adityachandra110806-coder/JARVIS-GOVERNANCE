# COUNCIL-b6r1-interlock-v2-r2 - question sheet (prepared by Claude, 2026-12-12)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decision 58 delegates every interlock design
question to you under G-3 (owner may overrule). The owner wants NO corners cut. Second-person check: pending (Javed).

Your r1 ruling: D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r1-RULING.md. Since then, built on
b6r1/integration-final (worktree D:\jarvis-work\b6r1\final): contract r3.0 + runbook (8de21fb, 8853ff1), code
(681814b, f2060f0, 07282b1). Records: D:\jarvis-work\b6r1\RESULT-interlock-code.md, RESULT-interlock-contract.md,
RESULT-interlock-kit.md, the independent review D:\jarvis-work\b6r1\REVIEW-interlock-code.md (PASS-WITH-FIXES),
live evidence on throwaway clones with systemd 255: kit harness (D:\jarvis-work\scripts\interlockkit-1212\,
all PASS) and the systemd probe (D:\jarvis-work\b6r1\RESULT-sdprobe.md + D:\jarvis-work\b6r1\pt\sdprobe\result.txt,
sdprobe-evidence.txt). Contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md r3.0.

Rule on each (exact replacement text where contract/runbook/unit/kit change):
1. REVIEW B1 (blocking): your Condition 4 sandbox for jarvis-halt-alert@ (ProtectSystem=strict + ReadWritePaths=/etc/jarvis
   /var/lib/jarvis-interlock) makes /etc/jarvis a separate mount inside the handler; protected core/safety_binding.py
   opens /etc/jarvis with same-as-root (MountWalk.admit ~221-225, load_binding ~579) and refuses -> every alert callback
   ends HANDLER_UNAVAILABLE (no incident, no TRIP, no alert). Reviewer proposes dropping ProtectSystem=strict and
   ReadWritePaths from the alert unit, keeping the rest of the hardening, plus a Linux-root test running the handler and
   TRIP child under systemd-run with the unit's exact properties. Amend Condition 4? Alternative designs?
2. REVIEW B2: .lock and .handler.lock in /var/lib/jarvis-interlock (created on first use) vs Stage 9i "empty" and the
   "record directory unchanged" proof checks. Define the inventory (exclude both root:root 0600 lock files, or pre-create
   in Stage 9i)?
3. After=jarvis-state-writer.service (fixer extra line, reviewer ACCEPT): the live probe (5a) shows that with the
   drop-in After= in place, `systemctl stop wr pl` sent SIGTERM to the writer stand-in ~3.5 s BEFORE the platform's
   ExecStopPost finished (no ordering), while 5b/5c/5d controls behaved as expected. Read the probe script and evidence:
   is the probe flawed, or does After= not give the needed stop ordering? What is the correct mechanism so an orderly
   shutdown/stop of both units does not open an incident (or is opening one acceptable), with exact unit text?
4. KIT B-1 (blocking for formal Clone A): jarvis-death-check refuses any start while HALT or RESTART_BLOCK is present
   (status 3) before reading the record; Clone A and the diag clone hold HALT throughout, so A27i-3a/3b and A27i-4..8
   (admission, start-gate incident, post-stop, alert/TRIP legs) cannot run as ruled. Options: a reviewed proof-only
   admission variant; run those rows on a separately authorized clone with HALT absent (only Clone B / V9 removes HALT,
   under a one-time owner authorization; V9D is authorized by Decision 58 for the V9 proof); amend the A27i rows. Rule
   exactly which rows run where, with what evidence.
5. KIT F-3: the code logs and persists the incident before the HALT leg, while your Condition 3 says "Attempt durable HALT
   first". Conform the code, or accept with text?
6. KIT F-4 (interrupted-claim case interrupts at the lock, not between claim and publication; the gap rests on hermetic
   I2-T22) and the kit's choice of a proof-only drop-in (20-b6r1-probe.conf) on jarvis-platform.service instead of a
   line-48 death-check variant: accept?
7. Review non-blocking items worth requiring now: Stage 12 restore likely opens an incident under Q-6 (document);
   restart-block-check should require real uid 0; non-unique journal wording on the late-flag path; shared alert
   instance name merging callbacks.
8. The 12 Linux (L) and 3 Linux-root (LR) interlock tests have never run: where must they run before formal proof
   (Linux full suite on a clone; LR in Clone A A7 as root, or a diag clone)?
Output: RULING, REASONS, CONDITIONS (numbered, exact text), DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3, Decision 58). Second-person check: pending (Javed).
