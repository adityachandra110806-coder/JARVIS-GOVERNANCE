# COUNCIL RULING: F-093/F-094 "no tool-image launch" (NTI) proposal, r1

VERDICT: **REVISE**

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). This was a fresh, read-only review: source and records only, with no tests or experiments run. Code was checked at `aec1c87`. **This ruling authorizes no implementation**, no protected-file edit, no privileged install, no experiment and no finding closure. Aditya may overrule it. The second-person check is pending (Javed).

Under review: `wave4-2026-12-06/W-f093-notoolimage-proposal-1206-r1/RESULT.md` ("the paper"). Authority: `wave3-2026-12-04/COUNCIL-f093-feasibility-review-1204-r1` ("Different architecture" condition), conditions (2) to (5) of `COUNCIL-f093-o2v3-disposition-1204-r1`, and `COUNCIL-f094-design-auth-1204-r1`.

## Per-criterion table

| PC | Result | Reason |
|---|---|---|
| PC1 | PASS | Conditions (2) to (5) each have a mechanism, files and an X-experiment. Condition 2's cutoff sits at the remaining commit boundary. The three operational preflight sites are carried forward, not claimed. |
| PC2 | **FAIL** | Moving protected state to `jarvis-state` is not an exemption in itself. But the read path in the gate modules can return stale results in the unsafe direction, `jarvis` loses its only durable way to halt itself, the new protected-state writer would not be protected, and option D-1(a) passes a check against a decoy. |
| PC3 | PASS | D1 to D5 of the v3 G1 review, the receipt dependency, same-UID peers, `trip()` and the SUSPECTED items are each traced to a mechanism, an experiment or an explicit carry-forward. |
| PC4 | **FAIL** | The kernel hook ordering is argued from mainline code, not from the Ubuntu 24.04 kernel source, and the paper itself labels it SUSPECTED. It does not argue at source level that systemd applies the profile before `ExecStart`, or that the libraries make no exec attempts. Both are only deferred to X1. |
| PC5 | PASS | About 30 citations checked against `aec1c87` were accurate. They include `bootstrap.py:63-74,104-145,190-204`, `scope_guard.py:70-92,282-312`, `safety.py:99-102,176-196`, `audit_log.py:355,573`, `exec_verify.py:13-24,101-110`, `codex_cli_dispatcher.py:242-255`, `f108_output.py:23-28`, `f108_launcher.py:139-146`, `observation_sources.py:220-228`, `reconciliation_sweep.py:96-101,129-170`, `persistent_guards.py:127-129,465-480`, `registry:153-188,227-245`, and RUNBOOK:72-77, 425-426, 533, 543 and 624-637. The exec census matches a repo-wide grep: every non-test `capabilities/` site is listed, and the other `core/` hits are only docstrings. |
| PC6 | PASS | The lost capability and the residual risks are stated candidly, including the confidentiality cost and the possibility of a commit landing after HALT. See the plain statement below. |
| PC7 | PASS | The scope is bounded, the existing protected files are named, and the exclusions are listed. The new writer's protection status is handled under PC2. |

## Ruling on the PC2 questions

- **Moving state to `jarvis-state`: not an exemption.** Every entry stays registered in `forbidden_absolute`. ScopeGuard runs unchanged, and its own verdict text (`scope_guard.py:310`) names exactly this remedy: chown the protected paths to an account JARVIS does not run as.
- **The separate publisher: not an exemption in principle, only under conditions.** It may write protected state outside ScopeGuard only as a fixed, operator-domain component that no model can influence. The `jarvis` principal must not be able to influence the publisher's decision or the data it writes, beyond the bounded checks the paper already lists.
- **The read-only paths in the gate modules: not a weakening if they only add fail-closed outcomes.** As written they do not meet that condition (defects B1 and B2 below).

## Blocking defects

- **B1. The gate read path is incomplete and can fail open.** The paper changes only the constructors (`safety.py:99-102`, `autonomy.py:78-80`, `audit_log.py:150-151,176`). But `KillSwitch.status()` opens its own read connection on every call (`safety.py:142`), and the readers in `autonomy` and `audit_log` do the same. These calls would fail closed (adding an extra Stage 6 blocker) or, under `immutable=1`, could ignore a later WAL commit, such as a TRIPPED written by state-admin. A stale "armed" or "not tripped" result is the unsafe direction. **Required:** list every read site; check `-wal` on every read, not only at open; and either drop `immutable=1` or prove that no writer can run while any reader is live. Extend X5 to cover this.
- **B2. The durable self-halt is removed without a replacement.** `jarvis` can no longer persist `trip()` or lower autonomy. That breaks the KillSwitch's documented property that the system may always stop itself. **Required:** a durable halt channel that `jarvis` can write and that can only add a halt, never clear one, promoted by the root helper or boot guard. Alternatively, an explicit owner decision recorded as accepting the loss.
- **B3. The new writer would not be protected.** `core/state_publish.py`, `deploy/nti/**` (including the AppArmor profile and units) and `jarvis-nti-verify` must be added to the protected list and to the PROTECTED scope.
- **B4. The publisher's inputs are not pinned down.** The paper must state which timestamp `write_heartbeat` receives: the publisher's own clock, bounded by the PID 1 timestamps, never a value from the image `jarvis` writes. It must also state that the observe unit exits 0 only when preflight returned go and the observation completed. Today `main()` returns 0 only when `swept` is true (`reconciliation_sweep.py:186`), and the split changes that.
- **B5. D-1 is unresolved, and option (a) is a decoy.** Binding `JARVIS_CODEX_BIN` to an inert stub makes `executable_identity_bound` pass for a file it was never meant to accept. Choose (b), the real binary with the exec denied, or propose an honest check variant under its own protected-file scope.
- **B6. PC4 lacks source-level arguments for the pinned platform.** Cite the pinned Ubuntu 24.04 kernel source for the exec path and the AppArmor exec check. Cite the source of the systemd version shipped in 24.04 showing the profile is applied before `ExecStart` runs. Give an import-closure argument that preflight and sweep make no exec calls, keeping X1's complain-mode run as confirmation. The paper must also specify how the helper receives AppArmor DENIED records.

## Non-blocking notes

- The "every epoch was NTI" witness proves only what was true at each authorization. State how a component installed between authorizations would be detected.
- P1's B2 expectation (that the sweep itself writes audit lock/checkpoint state) must be re-stated, as the paper already discloses.

## Lost capability, stated plainly

Under NTI, JARVIS dispatches nothing, recovers nothing and probes nothing. It produces a heartbeat that nothing consumes. **As a remedy that lets JARVIS do its job, NTI is pointless.** It clears the F-093 and F-094 startup blockers only in a profile where their consequences no longer matter. Its real value is the reusable principal split (section 2) and the authenticated preflight transaction (section 3.2). F-093 and F-094 must not be closed on the strength of NTI alone. At most they could be recorded as "resolved for the NTI profile". The tool-start cutoff problem remains open for any operational profile.

## What Aditya would decide if a revised paper is accepted

1. Whether to accept a production scope that is diagnostic-only, with no recovery or dispatch.
2. Whether to accept the new `jarvis-state` principal and the confidentiality cost of `jarvis` being able to read protected state.
3. Whether to authorize protected-file scope for the registry, `bootstrap`, `safety`, `autonomy`, `audit_log` and `mission_runner`, plus the new protected NTI assets.
4. Which D-1 option to take.
5. Whether to authorize experiments X1 to X5 on a VM clone.
6. How NTI-scoped findings are recorded, without closing them.
