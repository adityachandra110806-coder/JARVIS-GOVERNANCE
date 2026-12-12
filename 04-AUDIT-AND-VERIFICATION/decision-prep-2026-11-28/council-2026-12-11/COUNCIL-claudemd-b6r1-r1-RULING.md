### P1 — RULING: APPROVE

Append to the **Bootstrap** bullet in `CLAUDE.md` line 115:

> `Runtime.preflight(*, role="full")` is role-scoped (F-094/P1): only `core/reconciliation_sweep.py` passes the literal `"reconciliation_sweep"` role, which reports but does not require workspace writability; unknown roles are refused; every other check is identical.

The integrated code confirms that data writability and every other blocker still apply to the sweep. [Preflight implementation](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/bootstrap.py:322), [Production caller](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/reconciliation_sweep.py:143)

### WP-X — RULING: AMEND

Replace the executable-binding bullet in **Environment**, `CLAUDE.md` line 194:

> - **`JARVIS_CODEX_BIN` and `JARVIS_SYSTEMCTL_BIN` configure preflight executable checks.** `JARVIS_SYSTEMCTL_BIN` requires an absolute path that passes `security/exec_verify.py` binding checks. `JARVIS_CODEX_BIN` accepts a path subject to the same checks or the exact literal `disabled` (Owner Decision 49). Path binding on supported POSIX hosts requires a root-owned regular executable reached through root-owned directories. The file and directories must have group and other write permissions clear. Unset or malformed paths fail binding with `INVALID_EXECUTABLE_CONFIG` where FD binding is supported. Preflight reports binding failures as `executable configuration: <code>`.
> - **Codex-disabled mode** sets `executable_security.codex` to `DISABLED` and removes the Codex binding blocker. All Codex execution paths refuse, and systemctl binding still applies. For non-service steps that reach the disabled-mode check, direct `run_one_step` returns `refused: CODEX_DISABLED` and F-108 supervision returns `code: F108_CODEX_DISABLED` with `refused: CODEX_DISABLED`.

The direct step runner and F-108 supervisor reach their refusal checks at different points. Both execution paths also use the disabled binding, which refuses to open or run Codex. [Direct step runner](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/route_entrypoint.py:511), [F-108 supervisor](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/f108_supervision.py:279), [Executable binding](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/security/exec_verify.py:33)

### WP-E Environment — RULING: AMEND

Replace line 190 in the **Environment** variable block with:

```text
JARVIS_STATE, JARVIS_CODEX_BIN, JARVIS_SYSTEMCTL_BIN
```

Insert after the WP-X replacement:

> - **The R1 Stage 5 environment template** sets `JARVIS_STATE=/srv/jarvis/state`, `JARVIS_AUDIT_DB=/srv/jarvis/state/jarvis_audit.db`, `JARVIS_AUTONOMY_DB=/srv/jarvis/state/jarvis_autonomy.db`, `JARVIS_CODEX_BIN=disabled`, and `JARVIS_SYSTEMCTL_BIN=/usr/bin/systemctl`.

In the **Environment** database paragraph, replace only the opening of the second sentence, through the semicolon after `jarvis_*.db`, with:

> In the legacy layout, the audit and autonomy DBs are at `/srv/jarvis/data/jarvis_*.db`;

The Stage 5 block and deployment template specify these values. [Runbook Stage 5](D:/jarvis-work/b6r1/e/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:505), [Deployment template](D:/jarvis-work/b6r1/e/01-CORE-ENGINE/deploy/env/jarvis.env.template:16)

### WP-E `JARVIS_STATE` runtime semantics — RULING: DEFER

Exact `CLAUDE.md` text authorized for the runtime claim: **none**. Re-submit after WP-C lands. The in-progress client also treats a protocol-2 safety manifest as requiring R1 and refuses startup if `JARVIS_STATE` is missing. The proposed sentence omits that case. Verify the final selection, refusal and database path rules against the landed code. [WP-C mode selection](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/state_client.py:91), [WP-C bootstrap](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/bootstrap.py:232)

### WP-E deployment status — RULING: AMEND

Replace the first three bullets under **What still stops a real start**, `CLAUDE.md` lines 251–253:

> - The R1 remedy is built on branches and awaits integration and verification. `HARDWARE_RUNBOOK.md` documents the R1 ownership layout in Stage 2, B6 enrollment with safety manifest protocol 2 in Stage 5b, and the state writer, AppArmor tripwire and stop verifier in Stage 5c. The R1 build has yet to run on Linux or a provisioned host. F-093 and F-094 remain OPEN. Deployment remains blocked, and installation, enablement and startup of JARVIS units remain unauthorized for deployment.
> - No host is provisioned. WSL2 is the decided runtime host and is not yet enabled. Stage 5b enrollment has never been done on a real host.

Stage 5b’s protocol number refers to the safety manifest. The state-writer wire protocol is version 1. [Protocol-2 enrollment code](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1245), [State-writer wire version](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/state_protocol.py:34), [Stage 5c deployment hold](D:/jarvis-work/b6r1/e/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:716)

### WP-E runbook count — RULING: AMEND

Replace the deployment-sequence parenthetical in **Status and Known Gaps**, `CLAUDE.md` lines 262–263:

> (Stage 0 through Stage 15, plus Stage 5b — B6 Safety Enrollment, Stage 5c — State Writer, and Stage 9b — Reconciliation Sweep Timer, 19 sections total)

The current `CLAUDE.md` already counts Stage 5b and Stage 9b in its 18 sections. The WP-E runbook has 19 `## STAGE` headings. [Current CLAUDE.md](D:/jarvis-work/b6r1/e/CLAUDE.md:262), [Runbook](D:/jarvis-work/b6r1/e/02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:57)

### DISSENT / RISKS

- In the inspected WP-X code, a Codex-disabled step refusal can produce the continuous-cycle message `preflight refused inside run_one_step mid-mission`. The direct refusal occurs after preflight and before an audit or ledger row is written. [Continuous cycle](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/continuous_cycle.py:451), [Direct refusal](D:/jarvis-work/b6r1/integ-dry/01-CORE-ENGINE/core/route_entrypoint.py:519)
- This was a read-only source review. No files changed and no tests ran. Linux and host verification of the R1 build remain pending, and F-093/F-094 remain OPEN.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).