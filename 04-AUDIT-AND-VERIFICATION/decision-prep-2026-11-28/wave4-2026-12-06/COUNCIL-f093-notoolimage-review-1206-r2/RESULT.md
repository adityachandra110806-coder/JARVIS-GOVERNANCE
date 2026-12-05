# COUNCIL RULING: F-093/F-094 "no tool-image launch" (NTI) proposal, r2 (FINAL ROUND)

VERDICT: **ACCEPT WITH REQUIRED EDITS** (E1-E7 below, all small and mechanical; no further Council round is needed once they are applied and checked by the Director)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). This was a fresh, read-only review of `wave4-2026-12-06/W-f093-notoolimage-proposal-1206-r2/RESULT.md` against the r1 ruling (`COUNCIL-f093-notoolimage-review-1206-r1`). Code was checked at `aec1c87` with `git show`. No tests, experiments or external source fetches were run. **This ruling authorizes no implementation and closes no finding.** Aditya may overrule it. The second-person check is pending (Javed).

## PC table

| PC | Result | Reason |
|---|---|---|
| PC1 | PASS | Conditions (2)-(5) are in §4.1-§4.5. Each has a mechanism, files and an experiment (X2-X4). |
| PC2 | PASS | §2.3: the registry and the checks are unchanged. §2.4: the non-owner read path only adds fail-closed outcomes. The journal-mode switch accepts exactly `WAL` (the default) or `DELETE`, and any other value fails closed. The halt sink is monotone (§3). The workspace stays unchanged. |
| PC3 | PASS, subject to E1 | The substance is present: D1 and D3 are in §4.1, D2 and D4 in §4.2, D5 in §4.4, the receipt in §2.3, same-UID peers in §4.2, `trip()` in §3. But r2 dropped r1's §4 trace table and §3.3, "Required writes preserved". |
| PC4 | PASS | The source arguments name specific files and functions: systemd v255 `src/core/exec-invoke.c` `exec_invoke()` (`aa_change_onexec`, then NNP, then seccomp, then `fexecve_or_execve`); Linux v6.8 `fs/exec.c` (`bprm_execve`, `security_bprm_creds_for_exec`, `search_binary_handler`, `begin_new_exec`/`point_of_no_return`) and `security/apparmor/domain.c` (`apparmor_bprm_creds_for_exec`, `profile_transition`, `aa_str_perms`). These match the upstream structure as Council knows it; Council did not re-fetch the sources. The scope is honest: enforce mode is required, complain mode lets the exec proceed, and a missing DENIED record proves nothing. Each SUSPECTED item has its own deciding experiment: Ubuntu systemd patches (X1-a), the Ubuntu kernel AppArmor delta (X1-b), the stdlib closure (X1-c), the audit transport (X1-d). |
| PC5 | PASS, subject to E3/E4 | Spot-checked citations match `aec1c87`: `safety.py:99-106,127-152,176-196`; `autonomy.py:77-98,102-151`; `audit_log.py:150-151,174-186,236,293,355,394,501,554,569-577`; `reconciliation_sweep.py:129-131,166-170,182-186`; `bootstrap.py:48-50,63-74,104-145,190-204`; `persistent_guards.py:127-129,465-480`; `scope_guard.py:160-173,282-312`; `mission_runner.py:1658,1832`; RUNBOOK:980-1000,1435-1453. Two inaccuracies remain: `rt.preflight(role=...)` does not exist at the pin (`bootstrap.py:88` takes no arguments), and the import-closure list is incomplete. |
| PC6 | PASS | §0 states plainly that NTI is diagnostic-only and "does not justify closing F-093 or F-094". §1.5 and §5.3 list the residuals. |
| PC7 | PASS | §7 names the existing protected files and the new protected entries, and lists the exclusions. |

## B1-B6

| Defect | Resolved? | Basis |
|---|---|---|
| B1 | Yes | Every reader at the pin is listed (`status():142`, `current():91`, `pending_requests:145`, `_conn:184-186`, the lock `:355`). `immutable=1` and `nolock=1` are forbidden. The DELETE-mode SHARED-lock argument (§2.5) is sound for local POSIX locks. X5 races the reads against commits. |
| B2 | Yes | A root, socket-activated, monotone sink writes the existing HALT-file source before it ACKs. No verb clears a halt. Without an ACK, `trip()` keeps its latch. |
| B3 | Yes | §7.2 adds the writer, the observe mode, `deploy/nti/**` file by file, and the installed artifacts. E6 is a small gap. |
| B4 | Yes | The heartbeat time is the publisher's `time.time()`, bounded by PID 1's `ExecMainExitTimestamp`; the image carries no time. Exit codes 0/2/1 are defined against `main():182-186`. See E3. |
| B5 | Yes | D-1(b) is chosen: the real binary, `r` only, no `x` or `m`. The stub is withdrawn. |
| B6 | Yes | See PC4. Import closure: `mission_runner` imports `f108_supervision` lazily (`:1401`), so `route_entrypoint`, `codex_cli_dispatcher` and `recovery_executor` stay out of the closure at the pin. |

## Question 4: halt socket

The socket adds no new weakening: it can only add a halt or lower autonomy, and Council found no clear path. It does add a small new root attack surface: a root parser for 256-byte datagrams from group `jarvis`, one root instance per connection (`Accept=yes`), and an append-only root log. A flood is fail-safe: refused connections get no ACK, so the latch is kept. But the log can grow without bound. See E5.

## Required edits

- **E1.** Restore r1's §4 PC3 trace table and §3.3 "Required writes preserved" into the empty §6, with references updated (the `trip()` row now points to §3). This replaces the leftover placeholder heading "§6 (reserved: merged into §0)".
- **E2.** Fix the mojibake throughout (`Â§` should read `§`, `â†’` should read `→`, `â‰¤` should read `≤`).
- **E3.** In §4.2 and §4.3, state that the role-aware preflight (`role="reconciliation_sweep"`) is P1's future API and is absent at `aec1c87`. Until P1 lands, the observe unit (with no workspace write access) can only exit 2. Stage 15 under NTI therefore depends on P1, which is held behind F-090 and F-092.
- **E4.** Complete the §1.3(c) closure list: `core.idempotency`, `identity`, `plan_safety`, `tool_registry`, `campaign_state`, `f108_errors`. Note that `f108_supervision` is a lazy import (`mission_runner.py:1401`).
- **E5.** For the §3 sink, specify a size cap or rotation for `halt.log` (writing HALT still takes priority over logging), the `MaxConnections=` setting, and that `LOWER` drops to `jarvis-state` (for example with `setpriv`), never opening the DB as root. In §5.3, disclose that a self-halt lands in the operator HALT-file source, so the operator procedure that clears HALT also clears it; `halt.log` is its record.
- **E6.** Add `/run/jarvis-nti/epoch` and the transaction records to `INSTALLED_ARTIFACTS`, or state why they are excluded.
- **E7.** §4.3: state that observe mode reads the claim store read-only. The publisher's owner-side recheck of the real store is the authority.

## What an ACCEPT means and does not mean

**It means** the design is accepted at G0 as a paper building block. R1 (the account split), R2 (the authenticated preflight transaction) and R3 (the monotone halt channel) may be carried into a later operational route, which still owes the image-start cutoff.

**It does not mean** any of the following:
- implementation, protected-file scope, installation or experiments are authorized;
- F-093 or F-094 is closed (at most a finding could be recorded as "resolved for NTI profile only" after the experiments pass);
- any hold is lifted.

The G1 review, the Director's verification and owner approval are still required. Aditya may overrule this ruling.

## What Aditya would decide next

1. Whether to accept diagnostic-only production scope, or to keep NTI as a paper building block only.
2. Whether to accept the `jarvis-state` principal and the read-confidentiality cost.
3. Whether to accept the halt sink as a new root component.
4. Whether to confirm D-1(b).
5. Whether to grant the §7 protected-file scope, which is serialized with P1.
6. Whether to authorize X1-a to X5b on a VM clone.
7. Whether to accept the P1 dependency (E3) and its order relative to F-090 and F-092.
8. How the findings would be recorded ("resolved for NTI profile only"; never closed).
