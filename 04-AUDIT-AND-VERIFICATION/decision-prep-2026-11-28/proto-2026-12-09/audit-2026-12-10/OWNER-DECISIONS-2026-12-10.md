# Owner decisions: platform-audit fixes, 2026-12-10

Decided by: Aditya (owner), 2026-12-10, in chat: "go — approve all 5 as suggested". Second-person check: pending (Javed).

1. **Planner setting in the runbook.** The template must match HARDWARE_RUNBOOK.md byte for byte, so the template and runbook are NOT edited in the platform PR. A separate platform settings file (root `deploy\env\jarvis-platform.env.example`, `JARVIS_PLANNER_PROVIDER=fake`) is loaded after jarvis.env. A one-line runbook fix goes to docs PR #80 later, for Javed to review: `deterministic` -> `fake`, with a comment that the real setting is `claude` once an API key exists.
2. **Simulation edits.** Approved. Sim scenarios may be updated where behaviour became correct (F10, F12, S01, S05, F17 and others). Every change needs a written reason; nothing is changed only to turn a test green. Results stay labelled SIMULATED.
3. **Tool scopes.** The principal and its scopes are bound when the dispatcher is constructed and are never taken from a planner step. The daemon holds an explicit list of today's 29 scopes, and any new scope is refused until it is added. Reviewing which of the 29 the daemon really needs is deferred until after 2026-12-21.
4. **Smart home.** Tier 2 (unattended) covers only light, switch, fan, media_player and input_boolean. Everything else (including climate and vacuum, area/device targets, generic services and unknown domains) is tier 3 and needs approval. A call with no target is refused.
5. **WhatsApp.** An UNCONFIRMED send counts as not sent (ok false). The error tells the user to check the chat before retrying, to avoid a double send.

6. **Objection log** ('disagree loudly', core/objection.py), decided after the first 5. ON by default in the platform daemon (data\objections), with an on/off setting so it can be turned off later. It records only and never blocks an action. If the log cannot be opened, the failure must be VISIBLE: status and the app show 'objection log: OFF (reason)' and an AuditLog row is written; no silent fallback. Decided by: Aditya (owner), 2026-12-10. Second-person check: pending (Javed, via PR #84).

7. **Audit issues in the register.** Register only the still-open audit HIGHs. Claude drafts the entries into a candidates file, and Aditya approves the list before anything is registered. Fixed issues are recorded as fixed in the audit records, not registered. Decided by: Aditya (owner), 2026-12-10. Second-person check: pending (Javed).
8. **Old capabilities/ duplicates.** Mark the duplicated old capabilities/ modules (voice, scheduling, sync, vision, smart home) DEPRECATED. Keep the files, add a clear notice, and make sure nothing in production imports them. Deletion is a later decision. Decided by: Aditya (owner), 2026-12-10. Second-person check: pending (Javed).
9. **Computer control.** Build screenshot/click/type with Windows built-ins only (ctypes; no downloads). Every action is tier 3, with a kill-switch check before each action, so it stays blocked until an approver exists. Decided by: Aditya (owner), 2026-12-10. Second-person check: pending (Javed).
10. **Resources.** Work only with what is on the laptop now (no Docker, API keys, FIDO2 key, Codex, downloads, paid services or new hardware). Things that need resources are listed as honest gaps, never faked. Decided by: Aditya (owner), 2026-12-10.

**Correction to decision 3 (Claude, 2026-12-10):** the count was wrong. The daemon held 31 scopes after the P1 fix, not 29; decision 9's computer control adds desktop.control, making 32. The decision itself (an explicit list bound at construction; review deferred) is unchanged. SCOPE-REVIEW-31.md has the per-scope table for Aditya.

## Decision 11 (2026-12-10, later session): NTI run downloads
The disposable NTI VM clone may download ONLY sqlite3, apparmor-utils and dpkg-dev from the Ubuntu archive. The X1 source-download halves (apt-get source systemd; kernel source curl) are NOT run and are reported as GAP. Never on jarvis-gateb2 or jarvis-cleanbase itself.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 12 (2026-12-10, later session): leftover VM
Delete the leftover VirtualBox VM jarvis-nti-1210 (powered-off linked clone of cleanbase from the interrupted 03:50 NTI attempt).
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 13 (2026-12-10, later session): #83 + #87 symlinked HALT / anchor rule (B6-REBASE section 3.4)
APPROVE the stricter rule: a symlinked HALT file or a symlinked HALT anchor directory (/etc/jarvis) halts with source FAIL_CLOSED, never armed. This supersedes the two Council-ruled F-146 control expectations (test_halt_symlink_to_file_is_halt_file_source, test_symlinked_parent_to_real_dir_is_armed); rename those tests and add a runbook line that /etc/jarvis and HALT must not be symlinks.
Basis: two independent reviews, both PASS-WITH-FIXES and both ACCEPT (REVIEW-B6-REBASE-1210-A.md, -B.md).
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 14 (2026-12-10, later session): platform code sandbox direction (REVIEW-FIX-P4-a4763ac FAIL)
Patch the confirmed holes now (ctypes native calls, policy rewrite via traceback frames as far as possible, O_TEMPORARY delete-on-close counted as a write, deny-by-default for unknown audit events, no native-module loads from writable folders). RELABEL the Python audit hook everywhere (code, docs, PR #84, pitch) as defence-in-depth, NOT a security boundary. Plan the real boundary at OS level (restricted Windows token / AppContainer now, or WSL2/Docker once installed); a design note only, no implementation yet.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 15 (2026-12-10): voice.turn from plan steps (REVIEW-P4-1210 #3)
Option (c): voice.turn is refused when called from a planner-generated mission step; it works only from the real microphone loop.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 16 (2026-12-10): F-102 S2 empty decision id
An opted-in (accepts_context) approver that approves WITHOUT a decision id is DENIED (fail closed); the step is BLOCKED. This overrules the narrower wording of COUNCIL-f102-impl-scope-1209-r1 ("when the approver returns them").
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 17 (2026-12-10): pushes while the owner is away
Push to the EXISTING PR branches #80 (bundle/docs), #83 (bundle/killswitch-b6, from fix/b6-rebase-1210) and #84 (bundle/platform, with feat/p4-integrate) only when full tests are green and the reviews have passed; PRs stay draft; no merges; master never touched; post a test-evidence comment on each.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 18 (2026-12-10): #83 runbook enrollment steps
An agent drafts the missing HARDWARE_RUNBOOK steps for B6 safety enrollment (safety manifest, root-owned store, HALT root:root 0644, per deploy/cp0708/README.md); a second agent reviews; it goes on the #83 branch as docs. Owner OK still needed before merge.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 19 (2026-12-10): NTI Council recommendations (COUNCIL-f093-nti-design-1210-r1.md)
Accept all 13 as recommended: APPROVE 1-9 and 13 (run accepted as evidence with downgrades; profile without abstractions/base + deny /** x + ProtectHome=yes; FD_EXEC_UNAVAILABLE recorded as a kit-profile gap; Q1 epoch 0640 group jarvis-state, dir 0750; Q2 units under /usr/local/lib/systemd/system; Q3 JARVIS_SQLITE_JOURNAL switch as design direction only; Q4 pin standard 24.04 6.8 kernel line; DENIED records are a one-way tripwire; evidence-only re-run on one disposable clone with downloads limited as decision 11; register note F-093/F-094 stay OPEN via the candidates process). DEFER 10 (X1 source downloads) and 12 (account-split R1 proposal until Javed is back). REJECT 11 (separate AppArmor .7 re-run). No implementation authorized.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)