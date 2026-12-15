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
## Decision 39 (2026-12-10): build roadmap M0 + M1 (now-buildable) with Fable 5 agents
Implement ROADMAP-TO-VISION-2026-12-11.md M0 (WP-00a containment Linux fix, WP-00b clean-Linux test parity + timing-test hardening, WP-00c docs + quick wins) and every M1 work package that does not need the Linux host (WP-02 task intake, WP-03 repo isolation, WP-04 container runner code, WP-05 halt watcher/process-tree kill, WP-06 BudgetGuard + usage capture, WP-07 evidence capture, WP-08 Morning Report, WP-09 sandboxed test-run class). Builders = Fable 5 agents (max 12); all later checking/review = Opus agents only (Fable too costly). Branches only, never master. Not in scope: WP-01 host provisioning, WP-10 live key, WP-11 nights, M2-M5.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 40 (2026-12-10): D-A/D-B runtime host and container tool
Kernel runs in a WSL2 distro on the laptop (confirms Decisions 33/34); the sandbox targets Docker Engine (or Podman) inside WSL2. Owner still has to enable virtualization before it can run.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 41 (2026-12-10): D-C sandboxed unattended test runs
APPROVE a narrow pre-authorized class: allowlisted test commands (e.g. python -m pytest) may run unattended ONLY inside the no-network container sandbox; the same command outside the sandbox stays tier 3 and DENIED, with a test proving it. Every PR touching this carries this decision record.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 42 (2026-12-10): D-D freeze + D-F push
Record the roadmap section 5 freeze list (voice, smart home, messaging, sync/phone/ambient/desktop app, multi-agent, app builder, infra/CTO/learning, Redis/Postgres/compose, A1-A5 cycle, Codex/F-108 off the product path, capabilities MMI deprecated). Each branch that is green and Opus-reviewed is pushed and opened as a DRAFT PR (never master), including the #84 fixes once the Linux containment fix passes.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 43 (2026-12-10): sandbox_test_run tier
APPROVE WP-09 as built: the sandbox-only test action `sandbox_test_run` is registered at tier 1 (unattended at APPROVE_TO_ACT) and the scope `proc.spawn.sandbox_test` is added to DAEMON_SCOPES. No kernel change. Its safety rests on the sandbox being real (no network, worktree mount only); the tool refuses when no sandbox runner exists.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 44 (2026-12-10): unit of record (accepted with the approved execution plan)
The root `deploy/systemd/jarvis-platform.service` is the unit of record, with `RestartPreventExitStatus=2 3` (no restart after a refusal or halt). The runbook points at it; `jarvis.service` is marked legacy.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 45 (2026-12-10): PR shape + finish run (accepted with the approved execution plan)
Push the #84 fixes to PR #84 and open one stacked DRAFT PR "M1 Night Shift" (merges after #84). Finish M0+M1 in one run: Opus reviews, Fable fixes, integration, wiring, leftovers, ready-to-run host scripts, full Windows + Linux verification. Builders/fixers = Fable 5; reviews/checks = Opus. No merges, never master.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

## Decision 46 (2026-12-11): JARVIS units on the permanent recovery deny list
APPROVE fixing the confirmed gap in core/recovery_authorization.py: any unit named `jarvis` or `jarvis-*` (incl. templated `jarvis-*@*`) is permanently denied for auto-recovery, regardless of JARVIS_AUTORECOVER_SERVICES, with tests (jarvis-platform.service and jarvis-interlock.service currently come back AUTO_APPROVED if pre-authorized). Protected-file change; PR carries this record.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

## Decision 47 (2026-12-11): build the B6 enrollment command and the F-093/F-094 remedy now
APPROVE (chat answer to the blockers question, 2026-12-11): build both blockers' real fixes now, on branches only: (1) a reviewed B6 enrollment command (B0-B3 ceremony) so runbook Stage 5b can be lifted after review; (2) the F-093/F-094 remedy following the NTI design (Council r1 + r2 addendum, NTI runs 1-3). Opus design, build and independent review; proof on a disposable VM clone, then the WSL2 jarvis-kernel host; draft PRs only. Reverses Decision 20 (STOP) and Decision 32 / Council r2 rec 13 (DEFER) for implementation only. NOT authorized: weakening checks, exempting protected state, removing HALT, merging, master. Protected-file changes; each PR carries this record. F-093/F-094 stay OPEN until reviewed, merged and verified.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

## Decision 48 (2026-12-11): release the P1 hold
APPROVE releasing P1's implementation hold behind the F-090 review/Council/commit sequence and the F-092 review (COUNCIL-f093-remedy-design-r1 O-2b asked for an explicit owner decision). P1 (role-scoped preflight for the F-094 sweep) may be built now on a branch with independent Opus review: literal sweep role only may proceed with a read-only workspace; full-profile default, unknown-role refusal, every other gate and Stage 9b confinement preserved. F-090/F-092 records stay open; no merge.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

## Decision 49 (2026-12-11): reviewed Codex 'disabled' binding mode
APPROVE building a reviewed, explicit Codex-disabled mode (COUNCIL-f093-remedy-design-r1 O-4) instead of binding a real Codex binary (Decision 42 freeze stays): protected-code change; every Codex dispatch path refuses when disabled; JARVIS_SYSTEMCTL_BIN keeps the full binding checks (real /usr/bin/systemctl); caller-supplied binary overrides still fail (F-105); tests prove each. Branch only, Opus review.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

## Decision 50 (2026-12-11): one-time HALT exception for one disposable VM clone (V9)
APPROVE, as a narrow exception to Decision 47's HALT rule: on ONE named, disposable linked clone of jarvis-cleanbase (never jarvis-gateb2, cleanbase itself, or the jarvis-kernel host), HALT may be removed by the proof script to run V9 (real preflight GO + sweep heartbeat), following the release procedure incl. any restart interlock; the clone is then deleted. Everywhere else HALT stays asserted; on the real host the owner removes HALT himself.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

## Decision 51 (2026-12-11): HP authorizations for the B6/R1 VM proofs
APPROVE as worded: HP-AUTH-B6R1-V9-261212 (Decision 50 HALT removal only on clone jarvis-b6r1-v9-261212, V9 proof only, HALT re-asserted, clone deleted) and HP-AUTH-B6R1-A-261212 (Decision 47 enrollment + proof steps on disposable jarvis-b6r1-a-<date> clones, HALT asserted throughout). Records: D:\jarvis-work\b6r1\vmproof\hp-records\. If the V9 run happens on another date, a new authorization is required.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)


## Decision 52 - 2026-12-12 ~03:20 - custody handling for tonight's VM proofs
Aditya (owner) approved in chat: (1) for the DIAGNOSTIC clone jarvis-b6r1-diag-261212 only (rehearsal, not proof), Claude may copy prepare.out to the owner's USB drive and SHA-256-verify it, labelled 'diagnostic only, NOT a custodian confirmation' - subject to COUNCIL-b6r1-diag-custody-r1; formal Clone A and Clone B keep the human custodian confirmation. (2) formal runs may wait up to 600 minutes for the custodian (-CustodianWaitMinutes 600). Claude declined the owner's offer to self-approve the formal custodian step (contract CQ-10; human custodian rule).
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 53 - 2026-12-12 ~03:40 - OWNER OVERRULE: AI-attested custody for tonight's B6/R1 VM proofs
Aditya (owner), in chat, after being told the consequences ('I don't care. I trust in you... Let's do this.'), overrules contract CQ-10 (human custodian confirmation before commit) and COUNCIL-b6r1-diag-custody-r1 for three runs only: the diagnostic clone jarvis-b6r1-diag-261212, formal Clone A, and Clone B V9 (jarvis-b6r1-v9-261212). For these, Claude copies prepare.out to the owner's USB drive (E:), verifies the copy's SHA-256, and writes custodian-confirmation.txt stating plainly that Claude (AI) did so under this decision and that no independent human custodian attested. Every affected result and the blocker PR are labelled 'custody: AI-attested, not independent (owner overrule, Decision 53)'. Reviewers may treat this evidence as weaker and may require a re-run with a human custodian. Nothing else changes: HALT stays asserted except V9-3 under Decision 50; no other rule is waived.
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 54 - 2026-12-12 ~03:45 - overnight operation
(a) Laptop kept awake on AC (standby/hibernate AC = never; prior settings saved in D:\jarvis-work\scripts\powercfg-before-1212.txt, restore when done) and Windows Update paused 1 day. (b) Blocker draft PR Decision section APPROVED as written: 'Decided by: Aditya (owner) 2026-12-11/12: build and propose under Decisions 47-53 (incl. Decision 53 AI-attested custody for the VM proofs). Second-person check: pending (Javed).' (c) Further real defects found overnight: fixer + independent review + Council ruling per fix, then continue (product code included).
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 55 - 2026-12-12 ~09:30 - HP-AUTH-B6R1-V9B-261212 APPROVED
Aditya (owner) approved as worded in chat: one further one-time HALT removal on a new disposable linked clone jarvis-b6r1-v9-261212, only to re-run the V9 proof with the reviewed r8 kit fix; HALT re-asserted on completion or failure; clone deleted. Record D:\jarvis-work\b6r1\vmproof\hp-records\HP-AUTH-B6R1-V9B-261212.txt (sha256 8823a23b8fb012c9dab30aeac182d9888c631939d879e37fc7ce6f3ce529cf0a).
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 56 - 2026-12-12 - HP-AUTH-B6R1-V9C-261212 APPROVED
Aditya (owner) approved as worded in chat: one further one-time HALT removal on a new disposable linked clone jarvis-b6r1-v9-261212, only to re-run the V9 proof with the live-tested r10 kit fix, started only after the r10 independent review passed (REVIEW-r10-v9 PASS). Record D:\jarvis-work\b6r1\vmproof\hp-records\HP-AUTH-B6R1-V9C-261212.txt (sha256 4d5704b39c6c4f23d445a32abcde3ecbd6aa3f9f86875617d191de7b91cff7a0).
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 57 - 2026-12-12 ~10:25
(a) If Clone B run 3 fails in V9-6..V9-8 on a kit-only problem: fix the kit, test it live on a throwaway clone, get it independently reviewed, then ask the owner for another one-time HALT authorization before a run 4. (b) When finished, restore the saved sleep settings and remove the Windows Update pause before the reboot.
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 58 - 2026-12-12 ~11:00 - close PR #94 open items (plan approved)
Aditya (owner) approved the plan C:\Users\DELL\.claude\plans\pasted-content-id-8d4e-no-it-eager-teapot-of-38bd47b4-f929-4046-b233-f3391383a183.md: (1) full restart-interlock redesign for layout v2 before the reboot; the Council rules on every design question including G5 (which unit the interlock guards) under G-3, owner may overrule. (2) HP-AUTH-B6R1-V9D-261212 (and V9E once, only for a kit-only failure after fix + live test + review): one-time HALT removal on a new disposable clone jarvis-b6r1-v9-261212, V9 proof only, via v9-03-release.sh under its trap, HALT re-asserted, clone deleted. (3) Custody stays AI-attested (Decision 53): the owner declined human-custodian steps ('I gave you permission, don't need [me] for anything'); the human-custody item stays open and disclosed. (4) Fix the cp0708 LF .gitattributes and the A28 kit gap. (5) WSL2: read-only probes only.
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 59 - 2026-12-12 - interlock crash-restart rule (design Q-12) and Q-6
Aditya (owner): follow the Council's recommendation on whether a daemon crash is auto-restarted once the interlock is installed (Restart=no vs Decision 44's restart-on-crash), and on Q-6; the owner may overrule later.
Decided by: Aditya (owner) 2026-12-12. Second-person check: pending (Javed).

## Decision 59 outcome - 2026-12-12 - per COUNCIL-b6r1-interlock-v2-r1 recommendation (owner: follow the Council)
Q-12: For `jarvis-platform.service` with the reviewed cp0708 layout-v2 interlock installed, an abnormal exit requires HP recovery and the manager shall not automatically restart the service (Restart=no while the drop-in is installed; supersedes Decision 44's exit-1 restart for that case only). Q-6: approve exit 1 and one correlated writer TRIP attempt after a run that observed a halt; withhold a clean receipt, assert or verify both flags, require a fresh HP release; record the repeated attempt against the same incident.
Decided by: Aditya (owner) 2026-12-12 via Decision 59 (follow the Council). Second-person check: pending (Javed).

## Decision 60 - 2026-12-14 ~23:35 - pace and agent limit for the pre-reboot interlock proofs
Aditya (owner), in chat: finish the approved pre-reboot plan as fast as possible (target 2 hours) WITHOUT cutting any corners; up to 12 Opus agents at once (raised from 6) and any resources needed. Every review, Council ruling, live test, diag rehearsal, full suite and formal proof in the plan still applies; HALT rules and one-time authorizations unchanged.
Decided by: Aditya (owner) 2026-12-14. Second-person check: pending (Javed).

## Decision 61 - 2026-12-14 23:34 - HP-AUTH-B6R1-V9D-261214 APPROVED
Aditya (owner) approved as worded in chat (pasted the exact text): one further one-time HALT removal on a new disposable linked clone jarvis-b6r1-v9-261214, only for the V9 proof incl. V9-1i and V9-3-interlock on the reviewed interlock v2 candidate, valid only 2026-12-14/15 and only after kit review, live kit test, diag rehearsal, Linux + Windows full suites and formal Clone A pass; HALT re-asserted on completion or failure; clone deleted. Supersedes the unused HP-AUTH-B6R1-V9D-261212 draft. Record D:\jarvis-work\b6r1\vmproof\hp-records\HP-AUTH-B6R1-V9D-261214.txt (sha256 a6f9a979b2b592273b0865852caaacffadebe30be6a24b3bbf8bf4c344fb1fcd).
Decided by: Aditya (owner) 2026-12-14. Second-person check: pending (Javed).
Decision 61 correction (23:34): the record's first line was reformatted to the bare id (kit V9-pre check) and the re-dating note moved to line 4; authorization text unchanged. Final sha256 d87c082e65bc566c87d5d4b5f18c7c079e4de987a46c410832455c38ce7ee310.

## Decision 62 - 2026-12-14 23:35 - standing permissions for the pre-reboot interlock plan
Aditya (owner), chat answers: (1) YES: commit locally on b6r1/integration-final, push those commits to backup branch b6r1/interlock-v2-wip as they land, sync records to JARVIS-GOVERNANCE records/decision-prep-2026-11-28 (secret scan), and once every proof passes fast-forward PR #94's branch (never force) and update its body; master untouched, Javed merges. (2) If strace is absent on the base image: the kit installs a pinned, sha256-checked Ubuntu strace .deb inside each disposable clone (kit change live-tested and reviewed first); the base VM is not changed. (3) PRE-APPROVED HP-AUTH-B6R1-V9E-261214: one further one-time HALT removal on disposable clone jarvis-b6r1-v9-261214, same limits as V9D-261214, usable ONLY if the V9D run fails for a kit-only reason and only after the kit fix is live-tested on a throwaway clone and independently reviewed; never for a product failure. (4) A real product defect found by a proof: fixer + independent review + Council ruling, then continue (Decision 54(c)); protected-file changes disclosed in PR #94.
Decided by: Aditya (owner) 2026-12-14. Second-person check: pending (Javed).

## Decision 63 - 2026-12-15 00:06 - PR #94 v4 Decision line and size split
Aditya (owner) approved in chat: (a) PR #94 Decision line as worded: 'Decided by: Aditya (owner) 2026-12-11/12/14: build and propose under Decisions 47-62 (incl. Decision 53 AI-attested custody for the VM proofs, kept by Decision 58(3); Decision 59 Restart=no for the interlock-guarded jarvis-platform.service). Second-person check: pending (Javed).' (b) body over GitHub's 65,536-char limit: move 'VM proof history', 'Deviations accepted' and 'Council rulings applied' into one companion PR comment linked from the body; Decision 47's record stays in the body.
Decided by: Aditya (owner) 2026-12-15. Second-person check: pending (Javed).

## Decision 64 - 2026-12-15 00:10 - AI-attested custody extended to today's runs
Aditya (owner) approved in chat: extend Decision 53 AI-attested custody (Claude copies prepare.out to the owner's USB E:, verifies its sha256, writes the labelled 'AI-attested, not independent' custodian confirmation; disclosed in PR #94) to the diag clone jarvis-b6r1-diag-261215, formal Clone A jarvis-b6r1-a-261215 and Clone B jarvis-b6r1-v9-261214 (plus V9E if used). Same terms as Decisions 53 and 58(3); no other rule waived.
Decided by: Aditya (owner) 2026-12-15. Second-person check: pending (Javed).

## Decision 65 - 2026-12-15 02:43 - continue through the interlock admission product defect
Aditya (owner), in chat, after being told the diag2 rehearsal found a product defect in the unproven interlock code (platform can never be admitted: marker/record dirs become two mounts; BindingError unexpected file mount; fail-closed) and that the fix is a design change taking 5-7+ hours: keep going all night. Process per Decision 62(4)/54(c): Council ruling on the design, fixer, independent review, then the full proof sequence. PR #94 stays at the proven 3dd8b5b until every proof passes.
Decided by: Aditya (owner) 2026-12-15. Second-person check: pending (Javed).

## Decision 66 - 2026-12-15 02:48 - overnight permissions (owner going to sleep)
Aditya (owner), chat answers: (1) keep the laptop awake: AC sleep/hibernate never + Windows Update paused 1 day (prior settings saved in D:\jarvis-work\scripts\powercfg-before-1215.txt), restore when done. (2) Protected / unit-of-record files may be changed tonight exactly as the Council rules for the admission defect (fixer + independent review + Council ruling, disclosed in PR #94). (3) If the Council says a question needs the owner, the Council decides it tonight on the owner's behalf (owner may overrule); anything irreversible or outside a disposable VM is parked for the owner. (4) If all proofs pass: fast-forward PR #94 + update body (Decisions 62/63), write a morning summary C:\Users\DELL\Downloads\JARVIS-MORNING-2026-12-15.md, do the reboot checklist and restore sleep settings; Claude never reboots the laptop.
Decided by: Aditya (owner) 2026-12-15. Second-person check: pending (Javed).
