### CQ-1 — Safety store mode

**RULING — APPROVE `root:jarvis-state 01771` for layout v2.**

**REASONS** — The review correctly identifies why the existing `pin_directory()` and `Directory.verify()` fail for a traverse-only reader. The reconciled K-2 design avoids both calls on the reader’s store path. The reader pins `/etc/jarvis`, uses `stat` and writability checks for the store, and gets DB and witness status from the writer. [Contract §§1.4 and 3.6](/D:/jarvis-work/blockers/CONTRACT-B6-R1.md:98) · [Directory implementation](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/core/safety_binding.py:261)

**CONDITIONS** — Prove reader `stat` succeeds on the DB, witness and any live sidecars, while directory listing and file reads fail. Prove writer pinning succeeds and ScopeGuard passes without weakening its checks. Record that local users can stat known names.

### CQ-2 — Writer authentication

**RULING — AMEND §3.2 and its proof references.**

**REASONS** — Per-reply `SCM_CREDENTIALS` identifies the sending process’s credentials under socket activation. The socket-path checks establish filesystem custody. §3.2 currently specifies pathname `lstat` checks where §0 promises a pinned check. [Linux UNIX sockets] (https://man7.org/linux/man-pages/man7/unix.7.html)

**CONDITIONS — Exact text**

> Pin and verify `/run/jarvis-state` through a no-follow directory descriptor. Require `root:root 0755`. Check the socket entry relative to that descriptor without following symlinks and require a socket owned by `jarvis-state:jarvis` with mode `0660`. Set `SO_PASSCRED` before connecting. Require one complete kernel-validated `SCM_CREDENTIALS` record per reply with the manifest writer UID and store GID. Refuse missing, duplicate, malformed, truncated or mismatched credentials. Preserve request correlation and status freshness checks. A16 must show reply credentials matching the active writer’s `MainPID` under real systemd socket activation. C-T9 must cover refusal of an impostor. Record authentication as UNVERIFIED on each target until proven there.

### CQ-3 — Sweep authorization and heartbeat

**RULING — AMEND. Approve fail-closed refusal when `SO_PEERPIDFD` is unavailable.**

**REASONS** — The specified signal-0 probe checks signal permission. The capability-free `jarvis-state` writer and `jarvis` sweep run under different UIDs, so the proposed check would reject the legitimate sweep. Cgroup membership establishes where the peer runs. The reviewed entry point and its isolation establish that the peer passed preflight. Forking a Python/SQLite status child from the two-thread writer can inherit locked state. [Signal permissions] (https://man7.org/linux/man-pages/man2/kill.2.html) · [Pidfd polling] (https://man7.org/linux/man-pages/man2/pidfd_open.2.html) · [Python fork behavior] (https://docs.python.org/3.12/library/os.html#os.fork)

**CONDITIONS — Exact text**

> Keep the socket-derived peer pidfd open through admission. Match its live PID to the per-message credentials. Check pidfd liveness by nonblocking poll before and after reading the exact cgroup, and confirm the pidfd still identifies the same PID. Refuse on exit, mismatch, unreadable cgroup or unavailable pidfd support. Keep the writer capability set empty. Admit one pass per process and space accepted passes at least 150 seconds apart on the writer’s monotonic clock.
>
> The root-controlled sweep entry point sends only after literal-role preflight GO. The report hash is diagnostic. Prove that an unrelated `jarvis` process cannot enter the unit or control its sweep process, including through same-UID process access. Run each status check in a fresh, bounded child started from a single-threaded supervisor created before the writer threads and SQLite connections. At publication, order the final live latch check and heartbeat commit against concurrent TRIP, and recheck protected HALT immediately before committing the heartbeat. A HALT or TRIP observed before publication denies heartbeat credit. Any future consumer must independently verify live safety. Test the cross-UID positive path, same-UID negative path, unsupported pidfd, child timeout and publication races.

### CQ-4 — V9 release

**RULING — APPROVE.**

**REASONS** — Decision 50 permits HALT removal for V9 on one named disposable clone. `RESTART_BLOCK=PRESENT` is compatible with preflight GO when binding verification succeeds. An authorized writer restart gives V9 a fresh process without changing latch semantics. [Contract §7.3](/D:/jarvis-work/blockers/CONTRACT-B6-R1.md:957) · [Preflight gate](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/core/bootstrap.py:355)

**CONDITIONS** — Record the named clone and authorization. Verify `RESTART_BLOCK` stays present and unchanged. Restart the writer after HALT removal, authenticate the fresh writer, and confirm `writer_latched=false` before claiming GO. Reassert HALT on completion or failure, then delete the clone. Record restart-interlock service enforcement as **UNVERIFIED**. Clone A and WSL2 remain HALT-asserted.

### CQ-5 — Codex-disabled binding

**RULING — AMEND. Approve the exact sentinel and protect `security/exec_verify.py` in this build.**

**REASONS** — Decision 49 authorizes explicit disabled mode. `exec_verify.py` supplies the executable verification that preflight trusts and will also supply the disabled dispatch refusal. Both belong under ScopeGuard’s protected-source checks. [Executable verification](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/security/exec_verify.py:31)

**CONDITIONS — Exact text**

> Select disabled mode only for the exact literal `JARVIS_CODEX_BIN=disabled`. Every Codex dispatch path must refuse before launch. Preserve F-105 override-refusal precedence and full binding of the real `/usr/bin/systemctl`. Mark `security/exec_verify.py` as protected in WP-X and add it in lockstep to `FORBIDDEN_RELATIVE` and `SOURCE_ARTIFACTS` in WP-C. Require lockstep and writability coverage in the integrated review.

### CQ-6 — Actor attribution

**RULING — APPROVE.**

**REASONS** — The writer-added `jarvis-peer:` prefix marks the authenticated account class. The suffix remains the caller’s claim.

**CONDITIONS** — Apply the prefix server-side to every R1 writer audit actor and trip `updated_by` value. Preserve it in reports and verify audit-chain integrity. Never use the suffix as evidence of operator identity or authorization.

### CQ-7 — NTI deviations

**RULING — APPROVE within Decision 47, subject to CQ-3.**

**REASONS** — The typed writer preserves the NTI account split and removes the non-owner SQLite opens that motivated the journal switch. Keeping the B6 store at `/srv/jarvis/safety` preserves the enrolled path. Refusing recovery and F-108 closes those entry points until reviewed writer support exists. [Contract §§1–3](/D:/jarvis-work/blockers/CONTRACT-B6-R1.md:48)

**CONDITIONS** — List all five deviations in the draft PR. Retain private file modes, the legacy-default presence refusal, the closed verb set, Stage 9b confinement and target-host proof requirements. Keep R2/R3 deferred.

### CQ-8 — Local integration branch

**RULING — AMEND §6. Approve the local branch and disallow the proposed `--no-ff` merges.**

**REASONS** — A local proof branch serves the review. Decision 47’s prohibition on merging applies to the proposed merge commits.

**CONDITIONS — Exact text**

> Keep `b6r1/integration` local and unpushed. Stack approved work-package commits linearly in the order A → P1 → X → D → B → C → E using rebase or cherry-pick. Re-review any content changed during stacking. Record the exact integrated commit used for review and VM proof. Remote work ends at draft PRs. No merges and no changes to master.

### CQ-9 — Objection log

**RULING — AMEND. Permit the objection log to stay outside the R1 writer for this build.**

**REASONS** — Production constructs the log under `data/objections`. The hook records diagnostic evidence and has no authorization or admission role. The registry’s “constructed nowhere” rationale is stale. [Production wiring](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/__main__.py:66) · [Objection hook](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/mission/objection_hook.py:1)

**CONDITIONS — Exact text**

> Keep `objection_log_checkpoint` classified UNRESOLVED and record its production binding at `$JARVIS_DATA/objections`. Its database, checkpoint, lock and pending records remain outside the R1 writer and outside the protected-state claim. Disclose that processes running as `jarvis` can alter this evidence. Carry its classification and protection decision forward under F-002. Any use of this log as a gate or trusted audit source requires prior review.

### CQ-10 — Overall disposition

**RULING — AMEND. Proceed after the amended contract passes independent Opus review.**

**REASONS** — The package order is viable as a linear stack. The proof instructions still contradict the off-host custody ruling, overstate A12’s DAC result, and skip provisioning the interpreter used by the real V9 sweep unit. [Contract §7](/D:/jarvis-work/blockers/CONTRACT-B6-R1.md:898)

**CONDITIONS — Exact text**

> Apply CQ-1 through CQ-9 and obtain a PASS from the parallel independent Opus contract review before building. Use A → P1 → X → D → B → C → E as the stacking order. Stream enrollment evidence to the off-host controller in A8, A10 and Stage 5b. Record custodian confirmation before commit. In A12 and Stage 5b, report that `jarvis` cannot read or write the protected store and both service accounts are denied writes to the protected anchor and flags. Verify that `jarvis-state` retains its intended store writes. Provision the exact interpreter and dependencies used by the real sweep unit and proof suites within the authorized resource limits. Resolve the SQLite sidecar and interruption checks on the reviewed clone without a weaker verification fallback. Review the exact integrated commit before clone proof, then validate WSL2 with HALT asserted under the existing authorization limits. Keep F-093/F-094 OPEN and retain the deployment STOPs, owner lift and Javed’s assigned checks.

### DISSENT / RISKS

The writer is a common trust dependency for DB and witness evidence. Its loss must halt admission, and its compromise can misreport both. Local HALT remains independent. Shared-UID peers can submit attributed claims and consume writer capacity. The independent filesystem HALT check and heartbeat commit cannot be made atomic by the proposed child checks. Heartbeat credit therefore depends on the publication rule and fresh safety checks at consumption.

The checkout is `45430f1` on `m1/host-pins`, ahead of the checkout hash cited in the contract. The named gate files checked are unchanged from `2be407b`. No files were changed, and no tests, VM proofs or host probes were run.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).