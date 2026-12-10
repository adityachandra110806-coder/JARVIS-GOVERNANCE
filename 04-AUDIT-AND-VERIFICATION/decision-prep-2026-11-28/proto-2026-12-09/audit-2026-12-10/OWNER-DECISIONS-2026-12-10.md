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
## Decision 20 (2026-12-10): #83 runbook Stage 5b
Stage 5b becomes a STOP ("needs a reviewed enrollment command"); the working steps stay below it as reference for a disposable VM only.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 21 (2026-12-10): preflight cannot reach GO with B6 (ScopeGuard flags daemon-writable safety DB/witness/store)
Record as F-093 evidence (F-093 records + #83 PR body known gap). No code change now; the fix belongs to the F-093/NTI design (account split), which waits for Javed.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 22 (2026-12-10): who runs #83 P1-P4 VM proofs
Javed runs P1-P4 (from the reviewed checklist on #49). Merge guide lists them under Javed-only.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 23 (2026-12-10): cleanup
Delete the SAFE-TO-DELETE items in CLEANUP-LIST-1210.md (51 worktrees + 32 unreferenced audit tmp items), re-checking each just before deletion (no --force); keep everything with local-only work, cited evidence or active use.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 24 (2026-12-10): #83 vs #84 deploy-file coupling (amends Decision 1 for deploy files only)
#84 may update its own deploy/env/jarvis.env.template, deploy/systemd/jarvis.service and the runbook-sync test blocks to match #83's runbook (JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db; /srv/jarvis/safety in ReadWritePaths); keep 10a7838. Merge order: #83 before #84.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 25 (2026-12-10): #83 approvals
APPROVE (a) the B6 runbook enrollment steps (Stage 2/5/6; Stage 5b STOP), conditional on the REVIEW-B6-RUNBOOK-1210 fixes and the Linux test issue being resolved before push; APPROVE (b) the wording-only preflight change in core/bootstrap.py (074eaab).
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 26 (2026-12-10): #80 register change from old PR #48
APPROVE: Gate B credited on F-092; F-017 partially closed (previously Council-only).
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 27 (2026-12-10): #85 Council-only items
APPROVE #31 (F-127), #32 (runbook Stage 7 scanner line), #33 (F-110).
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 28 (2026-12-10): phone LAN bind
Adopt as owner decision: LAN bind off until HTTPS (previously delegated "whatever you think is best").
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 29 (2026-12-10): 2026-12-03 "work round authorized"
Counts as the owner's decision on the content of old PRs #36, #37, #39-#44 (now inside the combined PRs).
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 30 (2026-12-10): #80 timing
Drop "#80 together with #84": #80 merges in normal order (after #82 and #86); #84 carries its own template fix when eventually merged.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 31 (2026-12-10): OS-level sandbox
OS-SANDBOX-DESIGN-1210.md stays a design note (recommendation: AppContainer + Job Object on the laptop); build after Javed's merges.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 32 (2026-12-10): NTI Council r2 addendum (COUNCIL-f093-nti-design-1210-r2-addendum.md)
Accept all 14 as recommended: APPROVE 1, 2, 4-11, 14 (run 2 accepted as evidence; add 'signal (receive) peer=unconfined,' and require it in the X0 check; stop/HALT check verifies empty cgroup + no labelled survivor, never trusts systemd; paper r3 lists all non-file rule types with reasons; 'audit deny /** x,'; tripwire limited to security-relevant denials with explicit noise allowlist; two-state mask attestation; openssl.cnf read with hash; unit=unknown accepted as disclosed gap; evidence-only run 3 on one disposable clone under decision 11 download limits; register candidate note, F-093/F-094 stay OPEN). DEFER 3 (narrower signal set), 12 (X1 source downloads), 13 (R1 protected-code proposal until Javed is back). No implementation authorized.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)
## Decision 33 (2026-12-10): Windows vs B6 kill switch (TRIAL2-1210: #84 fails with #83 merged on Windows)
Keep #83 strictly fail-closed. On the laptop the JARVIS daemon and safety kernel run inside WSL2 Ubuntu (B6 verifiable there); Windows apps talk to it. Owner to enable Hyper-V/WSL2. Meanwhile #84's tests and simulation get a TEST-ONLY verified-binding fixture (as #83's own tests do) so they run on Windows; no production bypass.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 34 (2026-12-10): WSL2 kernel plan (WSL2-KERNEL-DESIGN-1210.md)
Accept all as recommended: APPROVE W1 (dedicated distro; Windows app via 127.0.0.1:8765 + token; no LAN until HTTPS), W2 (hypervisor via a second boot entry), W3 (new distro jarvis-kernel on D:\wsl\jarvis-kernel; one Ubuntu 24.04 image download = exception to Decision 10), W4 (hardened wsl.conf; 'wsl -u root' gap disclosed), W5 (laptop = real host; Stage 5b STOP; kernel stays halted), W7 (read-only B6 compatibility probe), W8 (fix #84 WSL deploy gaps incl. jarvis-platform.service ReadWritePaths, with independent review; PR stays draft) - this also answers owner item 9, W9 (keep ExecStartPre HALT refusal; app shows 'daemon not running: check HALT on the host'), W11 (section 5 pitch wording). DEFER W6, W10, W12, W13 until Javed is back. W2/W3/W7 need the owner to switch the hypervisor boot entry first.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 35 (2026-12-10): implement F-006 and F-002 Track 2B
Start both now per the FINAL Council scope COUNCIL-f002-f006-scope-1209-r1, on local branches only, each with 2 independent reviews and a Linux run. Pushing needs a fresh owner OK.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 36 (2026-12-10): locked leftover folders
Reset permissions (takeown/icacls) on exactly D:\jarvis-work\b6 and the 6 September 'Users*' temp folders in the repo root, then delete them; log every command.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 37 (2026-12-10): new draft PRs
When F-102 S3 (with S1-S2), F-006 and F-002 Track 2B are each green, have passed 2 reviews and a Linux run: push and open each as a new DRAFT PR with Decision section and evidence. No merges.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 38 (2026-12-10): F-093/F-094 register note
Add the evidence note (3 VM runs 2026-12-10; status stays OPEN; not closed) to the F-093/F-094 rows in FINDINGS.md on the #80 branch and push.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)