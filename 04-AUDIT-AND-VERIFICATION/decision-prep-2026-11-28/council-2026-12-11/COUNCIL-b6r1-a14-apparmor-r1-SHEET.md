# COUNCIL-b6r1-a14-apparmor-r1 — question sheet (prepared by Claude, 2026-12-12 ~03:00)

You are the JARVIS Council: independent and READ-ONLY. Change no file. The owner asked that questions go to the
Council (G-3). Second-person check: pending (Javed).

Clone A proof run 5 (D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-a-261212-20261211T211231Z\out; extracted guest
logs D:\jarvis-work\b6r1\pt\run5logs\b6r1proof\journal-boot.txt) on reviewed candidate b6r1/integration-final 9025f87
passed A0-A13 (A7 207 passed as root; real enrollment prepare/commit/verify; owner custodian on USB). It STOPPED at
A14-A16: Stage 5c installed the units and profile and started the socket; every start of jarvis-state-writer.service
died at interpreter init:
  Fatal Python error: init_fs_encoding ... ModuleNotFoundError: No module named 'encodings'
AppArmor DENIED (profile jarvis-state, fsuid 996), unique set:
  /usr/lib/python3.12/ r   (directory entry; profile grants only /usr/lib/python3.12/** r)
  /usr/lib/locale/locale-archive r ; /usr/lib/locale/C.utf8/LC_CTYPE r ; /etc/locale.alias r
  /usr/share/zoneinfo/Etc/UTC r
Only the first is fatal at init; the others are what was reached before the exit, so further denials may follow once
the interpreter starts (imports of app packages need directory reads too; /srv/jarvis/app/ is granted with ** r).
This is a real product defect in deploy/apparmor/jarvis-state (engine path; contract §8 Stage 5c rules, B-T22 static
test), not a kit defect. No earlier run reached A14. Writer service unit: deploy/state/jarvis-state-writer.service.
Code: worktree D:\jarvis-work\b6r1\final; contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md r2.8 (lines ~1155, 1186,
1448, 1459, 1745).

Proposed method (Claude): a fixer, on a fresh linked disposable clone of jarvis-cleanbase (HALT never touched; no
enrollment beyond what the writer needs to reach its serving loop, or the full kit up to A14), loads the profile in
COMPLAIN mode, runs the writer through start + PING + SAFETY_STATUS + the A15/A16 probes, collects every ALLOWED-by-
complain access, then adds ONLY minimal READ rules (no x, no write, no network, no abstractions include, B-T22 kept),
e.g. `/usr/lib/python3.12/ r,`, locale and zoneinfo reads; re-tests in ENFORCE mode with zero DENIED; updates the
static test with the new allowed set; independent review; then a fresh Clone A run (owner custodian again).

Questions: (1) Approve this method, or rule another (e.g. allow `include <abstractions/base>`/`python`? — B-T22 forbids
abstractions today)? (2) Exact contract text to amend (§8 Stage 5c rules list and/or §6 B-T22). (3) Must the fresh
Clone A run start from A0 (new clone, new enrollment, owner custodian again) — yes/no and why. (4) Anything else the
A14-A27 steps should be pre-checked for before re-running, to avoid another stop.
Output: RULING, REASONS, CONDITIONS (exact text), DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
