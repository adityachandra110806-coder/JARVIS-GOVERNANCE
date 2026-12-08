# COUNCIL review: F-115 clock-only G0 design r1 (W-f115-clock-design-1208-r1)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only; code read at aec1c87 and origin/fix/f109-blank-audit-path. No Codex.

## VERDICT: ACCEPT WITH REQUIRED EDITS (at G0)

| PC | Result | Note |
|---|---|---|
| PC1 threat | PASS | :253 (sqlite3.Error caught, no write), launcher :130/:153/:162 (timeout computed once; Popen.wait runs on monotonic), worker :56, supervision :182 all verified. Cases (a)-(d) correct. |
| PC2 clock + boot_id | PASS w/ edit | CLOCK_BOOTTIME + boot_id sound. Time-namespace ID: KEEP (namespaces offset BOOTTIME with the same boot_id; missing /proc/self/ns/time must raise ClockUnavailable). Windows sentinel acceptable: launcher :133-138 never spawns on nt. |
| PC3 fail-closed | PASS | R1-R9 all refusals; exceptions = False; latch on decrease. |
| PC4 migration | PASS | Verified old code refuses deadline_wall 0.0: :130/:153 `time.time() >= 0.0` true -> uncertain; worker :56 loop never enters -> return 2; :182 raises. 0.0 is the earliest possible value, so no later deadline anywhere. Old parent on fresh v2 store fails NOT NULL -> uncertain. |
| PC5 no weaker | PASS | R9 = today's test with today's :220 expression; new_open => old_open. |
| PC6 files | PASS | mission_runner.py (scope_guard :89) untouched, zero-arg assert_release kept (:1400-1402); registry :155-167/:289 already covers store. #60 hunk is :202-209 only; compatible (clock sample precedes the F-109 refusal; state this order). |
| PC7 tests | PASS | T1/T3 red-first, Linux evidence a-e appropriate. |
| PC8 open | PASS w/ edit | see edit 4. |
| PC9 citations | PASS | 25+ checked (above plus FINDINGS :270/:296/:298-305, r5 :13/:35/:39/:46, recovery test :97/:107, Council :84-92); no errors. |

## Required edits
1. Windows contradiction: §2.4 puts the boot check at pre-spawn (:124-132), BEFORE the nt branch (:133), so Windows rows end `uncertain`, not `not_dispatched` as §2.1 and §6 claim. Either keep the nt branch first or restate the outcome and test.
2. Cite the owner record itself (JARVIS-OPEN-DECISIONS-2026-11-27.md:406: clock-only, code only after a later Decision, quorum/key stays deferred), not only the tracker.
3. PRAGMA user_version is transactional (header write inside the transaction); state it and keep T10 as proof rather than "to be tested".
4. Add residuals to §7: launcher proc.wait uses CLOCK_MONOTONIC (excludes suspend), so the kill bound can lag the boot deadline by suspend time (same as today; a re-checking poll loop is optional); namespace-inode reuse.
5. Launcher wait: compute in seconds from integer ticks rounded down (not whole-second `// TPS`), or say the early kill is intended.

## Status
Acceptance authorizes no code, branch or PR; a later owner Decision plus a scope is required. F-115 stays OPEN. Aditya may overrule.
