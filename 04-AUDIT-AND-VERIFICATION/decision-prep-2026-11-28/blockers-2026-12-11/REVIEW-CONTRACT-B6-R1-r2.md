# REVIEW (delta, r1 -> r2): CONTRACT-B6-R1.md revision 2

Reviewer: independent, read-only Opus delta reviewer, 2026-12-11. I wrote neither r1 nor r2, the r1 review, or the
Council ruling. This file is my only output. I made no repo edits, ran no git writes, ran no tests and took no VM
actions. I used only read-only `git status`/`git diff`/`git log` and file reads.

Inputs:
- r1 `D:\jarvis-work\blockers\CONTRACT-B6-R1.r1.md`
- r2 `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` (1866 lines)
- r1 review `REVIEW-CONTRACT-B6-R1.md`
- Council `COUNCIL-b6r1-contract-r1-RULING.md`
- code at `D:\jarvis-work\m1\nproc` (`m1/host-pins` `45430f1`, under `01-CORE-ENGINE`)
- builder RESULT files and the uncommitted `b1/codex-disabled` diff

Paths are engine-relative unless stated otherwise. "r2:N" means a line in the r2 contract.

Completeness check (mechanical): every test/step ID in r1 is still in r2. r2 adds A20b, A20c, A-T14, B-T3b, B-T12b,
B-T26..B-T29, C-T29..C-T36, D-T27, D-T28, E-T9..E-T11, V9-pre and X-T16. The writer unit text is byte-identical to
r1. The AppArmor profile only adds the `ptrace_scope` read, `@{PROC}/@{pid}/stat r` and the two `signal ... set=(kill)
peer=jarvis-state` rules. No STOP box, `NOT AUTHORIZED` banner or refusal was removed.

## VERDICT: PASS-WITH-FIXES

r2 resolves both r1 BLOCKING items (B-1 and B-2), all twelve SHOULD-FIX items and all NITs. Every Council CQ-1..CQ-9
condition has a home in the text. Five of the six Council exact-text blocks are present verbatim. The CQ-10 block is
not (F-1).

r2 introduces no BLOCKING safety defect. Nothing weakens a check, exempts protected state, widens workspace access,
bypasses preflight, or removes HALT outside the Decision 50 V9 clone.

The fixes below are contract-text changes, each confined to one work package. Building may start now under the
per-WP rules at the end. Each fix must be in the contract before the WP it names is reviewed. F-2 and F-3 must be in
before WP-B code is written.

---

## 1. Resolution table

### 1a. r1 review items

| Item | Where r2 resolves it | Adequate |
|---|---|---|
| B-1 pidfd signal probe | 3.2(3) r2:270-282 (poll + fdinfo re-read, no signal probe); B-T12 AST "no `pidfd_send_signal`", B-T12b; A20b r2:1277; "no AppArmor `signal (send)` rule" r2:282, r2:1688 | **yes.** Linux semantics are right (section 2.1). Side issue: F-2 (new socketpair) |
| B-2 caps / ASCII | 3.3 r2:308-313 (ASCII = wire bytes); caps r2:248, r2:335-338; 3.4a r2:342-358; C-T32..C-T34; B-T3, B-T3b, B-T29 | **yes for writes** (envelope rule pending CQ-12). New: read-reply overflow (F-4); ledger-hash claim (F-9) |
| S-1 fork deadlock | 3.10 r2:467-479 (supervisor forked pre-threads, SIGKILL + waitpid, `os._exit`); B-T26 | **yes for the deadlock.** New: AppArmor `create` for the socketpair (F-2); child-crash verdict unspecified (F-8) |
| S-2 `db_path` attrs, `state_client` | WP-C r2:1053-1055, r2:1066, r2:1070; C-T30 | yes |
| S-3 base / branch names | header r2:15-22; 6 r2:789-791; WP-E r2:1171-1174 | yes |
| S-4 `tests/test_bootstrap.py` in P1 | WP-P1 r2:879-880 | yes |
| S-5 Night Shift group check | WP-E r2:1165-1170; E-T10 | yes |
| S-6 `r1_required()` | R-16; W22; WP-C r2:1057-1064, r2:1069; C-T31 | **yes as a gate.** New: hermetic-suite host dependency (F-5) |
| S-7 `ptrace_scope` | 3.2(3)(g); B-T14; preflight blocker r2:1070-1072; C-T35; Stage 2 r2:1409-1411; A0; AppArmor r2:1679; enrollment D-T24 | yes (the preflight blocker goes beyond the ask: N-r2-3) |
| S-8 cp0708 interlock W21 | R-17; W21 r2:214; WP-D README paragraph r2:942-947; D-T27; C8 | yes |
| S-9 reader never touches store | 1.4 normative r2:172-176; C-T29 | yes |
| S-10 wire encoding | 3.4b r2:360-376 (fields match `idempotency.py:60-124`: enums, `IntentRecord`, `ClaimResult` checked); local defaults; normalization | yes |
| S-11 Night Shift write proof | A19(i) r2:1275; E-T11 | yes (N-r2-5: `/var/lib/jarvis-interlock` must exist) |
| S-12 sandbox mounts | E-T9 r2:1206; risk 3 | yes |
| N-1 .. N-12 | change log r2:63-72, at the cited sections | yes |

### 1b. Council conditions

| Item | Where r2 resolves it | Adequate |
|---|---|---|
| CQ-1 conditions | A12 r2:1268; D-T28; A17 (ScopeGuard unweakened); risk 4 | yes |
| CQ-2 | 3.2 client r2:284-301; A16 r2:1272; C-T9 (impostor); 7.4 | yes |
| CQ-3 | 3.2(3), 3.8, 3.10; B-T12, B-T12b, B-T26, B-T27, B-T28; A20b, A20c | yes, with F-2, F-3, F-8 |
| CQ-4 | 7.3 V9-pre..V9-9 r2:1296-1306 (named clone, R0 unchanged, writer restart, authenticated `writer_latched false` before V9-4, trap re-assert, interlock UNVERIFIED, delete) | yes |
| CQ-5 | 5.2 r2:734-777; WP-X marks protected; WP-C lockstep; C-T23, C-T36 | yes |
| CQ-6 | R-10; 3.4 r2:338-340; B-T6, B-T11 | yes |
| CQ-7 | 6 preamble r2:803-806 (five deviations in each draft PR) | yes |
| CQ-8 | 6 r2:793-807 (`git log --merges` empty) | yes |
| CQ-9 | 2 r2:221-227; WP-C rationale text only | yes |
| CQ-10 conditions | 4.5/4.6 streaming + custodian r2:594-609, r2:1492-1502; A8/A10; A12 + Step 5 wording r2:1516-1539; 7 intro provisioning r2:1220-1232; 4.7 resolution rule r2:692-695; integrated commit r2:1215-1217; 7.4 | **yes in substance, but the exact text is missing (F-1).** Sidecar/interruption resolution depends on CQ-11 |

### 1c. Exact-text blocks (checked mechanically: whitespace-normalized substring of r2)

| Block | Verbatim? |
|---|---|
| CQ-2 | **yes.** Only difference: the Council's typographic apostrophe in "writer’s" is an ASCII `'` in r2 |
| CQ-3 paragraph 1 (admission) | **yes** (same apostrophe-only difference) |
| CQ-3 paragraph 2 (publication) | **yes**, byte-exact |
| CQ-5 | **yes**, byte-exact |
| CQ-8 | **yes**, byte-exact |
| CQ-9 | **yes**, byte-exact (inline, not quoted) |
| CQ-10 | **NO.** Absent. Not even its first sentence ("Apply CQ-1 through CQ-9 and obtain a PASS ...") appears. See F-1 |

### 1d. Builder deviations: does r2 accept or reject each one explicitly?

| Builder | Deviation | r2 decision |
|---|---|---|
| P1 | runbook Stage 9b not edited | accepted (BF-c i) |
| P1 | `tests/test_bootstrap.py` double | accepted, listed |
| P1 | HALT wording parity uses a status double | accepted on condition (r2:883-885) |
| P1 | CLAUDE.md "Bootstrap" text suggestion | **not addressed** (N-r2-1; instruction file, outside the build) |
| X | no audit row on refusal | accepted |
| X | F-108 refuses non-service steps only | accepted |
| X | branch name | accepted |
| X | `continuous_cycle` mislabel | accepted, disclosed |
| X | `test_cp13_proposal.py` | accepted |
| X | docs/env not edited | implicit (E owns them). Fine |
| X | **layer 1 placed before `validate(mission_id)`** | **CONFLICT, not decided (F-6).** In `D:\jarvis-work\b1\codex-disabled`, uncommitted `core/route_entrypoint.py`, the refusal sits before `mission_id = payload["mission_id"]`. r2 5.2 N-6 (r2:764-766) orders `validate(mission_id)` first |
| X | **refusing stand-in dispatcher `_codex_disabled_dispatcher`** for service steps (needed because layer 2 makes `build_dispatcher` raise) | **not mentioned (F-6).** r2 accepts only `_codex_executable` and `CODEX_DISABLED_VALUE` |
| A | protocol-1 `store()` without `store_mode` | accepted (BF-f) |
| A | A-T10 in the new file | accepted |
| A | `load_binding`: an unknown `protocol_version` falls back to the protocol-1 field set, then refuses | **not mentioned** (N-r2-2). Equivalent fail-closed; should be explicitly accepted |
| A | `MappingProxyType`, `store_mode_for()`, mode validated before the platform check | not mentioned (N-r2-2). Additive; accept |
| A | death-check open item | resolved via W21/WP-D |

---

## 2. New problems introduced by r2

### 2.1 B-1 pidfd `poll()` liveness: Linux semantics check (no defect in the core design)

- `poll` on a non-`PIDFD_THREAD` pidfd reports `POLLIN` once the thread group has exited. This includes the zombie state,
  and a pidfd for a non-child works without permission. Kernels with pidfs (6.9+) also report `POLLHUP` after reaping.
  r2 refuses on any `POLLIN/POLLHUP/POLLERR/POLLNVAL`, which is correct.
- fdinfo `Pid:` stays positive while a zombie is unreaped and becomes `-1` once reaped. It is `0` if the pid is not in
  the reader's procfs pid namespace; `pid1 > 0` covers that case.
- Because the pidfd pins `struct pid` and exit is sticky, the sequence poll → cgroup/starttime read → poll → `Pid:`
  re-read closes the pid-reuse window.
- `SCM_CREDENTIALS.pid` is the sender's tgid and is kernel-validated, so a passed or stolen fd (sender ≠ connector) gives
  a mismatch. `pidfd_getfd` and `/proc/<pid>/mem` need `PTRACE_MODE_ATTACH`, which YAMA ≥ 1 denies.
- The writer unit has no `ProtectProc=`. `/proc/<pid>/cgroup` and `stat` are 0444, so cross-uid reads work. The
  `do_task_stat` ptrace check is `NOAUDIT` and does not mask `starttime`.
- Kernel needs:
  - `SO_PEERPIDFD` needs ≥ 6.5.
  - pidfd poll needs ≥ 5.3.
  - fdinfo `Pid:` needs ≥ 5.4.
  - The Ubuntu 24.04 6.8 VM satisfies all of these. WSL2 6.6 should, and r2 correctly marks it UNVERIFIED.
- On 6.5-6.8, an already-exited peer makes `getsockopt(SO_PEERPIDFD)` fail with `ESRCH`, not `ENOPROTOOPT`. "Any failure
  → `ERR_SWEEP_PEER`" (r2:281) covers it.
- NIT: parse `/proc/<pid>/stat` field 22 after the last `)` (comm may contain spaces or parentheses).

### F-2 (SHOULD-FIX, WP-B, before WP-B code). The status supervisor's `socketpair` is not allowed by the r2 AppArmor profile

**Where.** 3.10 r2:471 says the supervisor keeps "its `socketpair` end". The profile's only unix rule is r2:1653:
`unix (receive, send, accept, getattr, getopt, setopt, shutdown) type=seqpacket`.

**Problem.**
- `socketpair()` needs AppArmor unix `create`, and the socket type is unspecified. A stream pair would also miss
  `type=seqpacket`.
- In enforce mode the supervisor cannot be set up, so the writer exits at startup on clone A. This fails closed, but it
  breaks A14-A27. It also forces the complain-mode census toward widening the profile with `create`.

**Fix.**
- Specify two `os.pipe()` pairs for supervisor requests and replies. Pipes are not unix-socket mediated, and the status
  child already uses a pipe.
- Alternatively add exactly `unix (create, send, receive) type=seqpacket peer=(label=jarvis-state),` and say which.
- Extend B-T22 so it covers the chosen form.

### F-3 (SHOULD-FIX, WP-B). Publication holds `_LATCH_LOCK` for an unbounded time

**Where.** 3.8(g) r2:443-448; residual 15 r2:1840-1841.

**Problem.**
- `_LATCH_LOCK` is an `RLock` (`safety.py:56`), so re-entrant `process_latch_reason()` does not deadlock.
- But only the *acquisition* has a 2 s timeout. `write_heartbeat()` commits under the lock with whatever busy timeout the
  campaign-state connection has, so nothing bounds the hold.
- During the hold, TRIP is blocked: `KillSwitch.trip` takes the same lock (`safety.py:425`). `SAFETY_STATUS` is blocked
  too (WP-A makes `process_latch_reason` take `_LATCH_LOCK`). Readers have a 2.0 s freshness limit, so they go
  `fail_closed` (safe but flaky).
- Residual 15's "B-T27 bounds it at 2 s" is therefore not guaranteed by the design.

**Fix.**
- Bound the heartbeat commit under the lock: busy timeout ≤ 0.5 s on that connection, and on timeout roll back and reply
  `HALTED_DURING_PASS`.
- B-T27(d): a locked campaign DB during publication. Expect TRIP ≤ 2 s and no heartbeat.

### F-4 (SHOULD-FIX, WP-B + WP-C). Read replies can exceed the 196608-byte reply cap after B-2 raised the payload caps

**Where.** `AUDIT_READ_BY_CORRELATION` r2:325 returns `payload_json` for ≤ 50 ids. The reply cap is r2:248. B-T3 defines
`ERR_REPLY_TOO_LARGE` only.

**Problem.**
- One correlation can hold an INTENT payload of 131072 bytes plus an OUTCOME result of 131072 bytes. Its rows alone
  exceed the reply cap, so the morning report (`morning.py:165-178`) can never read that mission.
- A batch of 50 ids fails whole. Today's code skips per id.
- This fails closed but loses display for exactly the large missions.

**Fix.** Define read-side budgeting:
- the client requests one id per call;
- the writer truncates `payload_json` in **read replies only** to a fixed budget, with
  `{"payload_truncated":true,"bytes":n,"sha256":...}`;
- the stored row is untouched;
- add a B/C test.

### F-5 (SHOULD-FIX, WP-C). `r1_required()` makes the hermetic suite depend on the real `/etc/jarvis`

**Where.** WP-C r2:1057-1064.

**Problem.**
- On any Linux host with an enrolled protocol-2 manifest (clone A after A10, the A28 "hermetic suite as an unprivileged
  user", and every future real host where CLAUDE.md requires the hermetic baseline to pass before daemon start), every
  legacy-mode test that builds `Runtime`, intake or the morning report without `JARVIS_STATE` gets `R1_STATE_MISSING`.
  The suite then goes red for host reasons.
- Separately, on hosts with no manifest, `load_binding()` still pins `/` and `/etc` (owner, mount and ACL checks). In
  user-namespace containers or unusual mounts that raises `BindingError` → `R1Undetermined`, so legacy Linux
  environments refuse everything.

**Fix.**
1. In `r1_required()`, first `os.lstat("/etc/jarvis/safety-manifest.json")`:
   - `FileNotFoundError` (file or parent missing) → False;
   - present → `load_binding()`;
   - any error → `R1Undetermined`.
   This is the same gate with fewer host-specific failures.
2. Specify the test isolation: an autouse conftest seam that points the manifest probe at a tmp anchor unless a test
   opts in. Add a C-T31 case running a legacy test with a real-looking protocol-2 anchor present, and note it for A28.
   This must not change production behaviour (the seam is test-only, like the existing `binding.ANCHOR` patching).

### F-6 (SHOULD-FIX, WP-X, before the X commit). Refusal order conflicts with the builder's code; the stand-in dispatcher is not decided

**Where.** 5.2 r2:753-768 vs `D:\jarvis-work\b1\codex-disabled` uncommitted `core/route_entrypoint.py`.

**Problem.**
- In that diff, the `CODEX_DISABLED` return precedes `mission_id = payload["mission_id"]` / `validate(...)`.
- r2's N-6 order puts `validate(mission_id, IdMode.STRICT)` before it. Both orders refuse, so this is not a safety issue,
  but the contract and the code disagree and no X-T pins the order.
- The builder also added `_codex_disabled_dispatcher` (a refusing stand-in passed to `MissionRunner` for service steps),
  `codex_disabled(rt)` and `_is_service_step()`. Without the stand-in, layer 2 (`build_dispatcher` raises) would break
  X-T11. r2 neither requires nor accepts it.

**Fix.**
- Either require the move (layer 1 after `validate`) and add X-T17 (invalid mission id + disabled → the ID refusal, not
  `CODEX_DISABLED`), or explicitly accept the pre-validate order and amend N-6 to match.
- Explicitly accept the stand-in dispatcher, plus an X-T asserting that it is never called and that it refuses if it is.

### F-7 (NIT, proof plan). Transient-unit name reuse in A20b/A20c

If the A20b client exits non-zero (for example it raises on `refused`), the transient
`jarvis-reconciliation-sweep.service` stays loaded as failed. A20c's `systemd-run --unit=` with the same name then fails,
and so does the A18 install.

Fix: add `--collect` to both `systemd-run` calls and `systemctl reset-failed jarvis-reconciliation-sweep.service` before
A18.

### F-8 (SHOULD-FIX, WP-B). Status-child verdict on crash is unspecified

**Where.** 3.10 r2:472-474. Only the timeout case maps to `1`.

**Fix.** State that "armed" requires exactly the byte `0` **and** child exit status 0. EOF, a short read, any other byte,
a non-zero exit or a signal → `1` (halted). The supervisor exits on EOF from the writer. Add to B-T26.

### F-9 (NIT, WP-C, CQ-12 text). The ledger hash under the envelope rule is mis-described

**Where.** r2:352-353 says "the ledger stores only `payload_hash(result)` anyway".

**Problem.** With the client substituting the envelope, the writer stores `payload_hash(envelope)`, not
`payload_hash(result)`. It is display-only (`mission_runner.py:1253,1349`), so this is harmless, but the claim is wrong.

**Fix.**
- Correct the text.
- C-T34 asserts both of these:
  - stored `result_hash == payload_hash(envelope)`;
  - `envelope.sha256 == payload_hash(normalized result)`.
- State that the size is measured after normalization. `ensure_ascii` expands non-ASCII text up to 6×, so about 21k
  Devanagari characters reach the cap. Disclose this: large non-English INTENT payloads are refused pre-dispatch.

### F-10 (NIT, WP-C). A pre-dispatch overflow after INTENT leaves an `UNKNOWN`

AUTHORIZATION is recorded right after INTENT (`mission_runner.py:1380,1383`). A `reason` over 16384 characters there
refuses the step but leaves an INTENT without an OUTCOME, which reads as "crashed mid-action".

Fix: truncate `reason` with a visible suffix like `error`, or disclose it as a residual and include it in CQ-12's scope.

### 2.2 S-1 supervisor design: otherwise sound

- The fork happens after the startup checks (no SQLite) and before the threads, as CQ-3 requires.
- Grandchildren come from a single-threaded process, so the `_SQLITE_LOCK` inheritance problem is gone.
- SIGKILL + `waitpid` is specified.
- `TasksMax` arithmetic is fine.
- The AppArmor self-kill rules are scoped to `peer=jarvis-state`.

Remaining: F-2, F-8.

### 2.3 S-6, S-7, S-10: otherwise sound

- S-6 refusal sites cover W22. On an unreadable manifest, callers refuse.
- S-7: the writer gate is what CQ-3 needs. Enrollment (D-T24), Stage 2 and the R1 preflight blocker add strictness.
- S-10 wire table matches the code exactly. The `LeaseOwnedByClaimError` path is only in `begin()`, which is not exposed.
- NIT: the normalization `json.dumps(..., sort_keys=True)` raises `TypeError` on mixed-type keys. The client must turn
  that into a pre-dispatch `StateWriterRefused`.

### 2.4 B-2 caps/envelope and pending CQ-12

- The envelope is a disclosed reduction of audit content: a hash instead of the value, in R1 only. Error truncation is
  visible.
- The fallback (refuse → `UNKNOWN` → `ESCALATE`) is defined, with one switch, and C-T34 covers both.
- This is properly a Council question. I see no defect beyond F-9 and F-10.

---

## 3. Work-package ownership and stacking (A → P1 → X → D → B → C → E)

- File sets re-checked against r2:813-822 and the live worktrees:
  - P1 touches `core/bootstrap.py`, `core/reconciliation_sweep.py` and four test files.
  - X touches `security/exec_verify.py`, `core/bootstrap.py`, `core/route_entrypoint.py`, `core/f108_supervision.py`,
    `tests/test_codex_disabled.py`, plus `tests/test_cp13_proposal.py` (pending).
  - A has only its new test file so far.
  - They do not overlap except in `bootstrap.py preflight()` (P1/X adjacent hunks, re-review rule r2:800-802).
  - D and B are disjoint (`deploy/cp0708/*` vs `core/state_*`, `deploy/state/*`, `deploy/apparmor/*`).
  - C is the only editor of `scope_guard.py` and the registry.
  - E owns the runbook, units, env and nightshift/wsl/sandbox files. It mirrors B's unit files without editing them.
- Name-only dependencies, no collision:
  - D's B0 inventory names writer and tripwire units that B and E create later. The names are fixed in 8.4 and 8.x, so
    D can hard-code them; B-T23 and E-T1 tie the texts.
  - A's `tests/_cp0708_service_worker.py` must already contain the protocol-2 daemon **and** reader fixtures, because B, C
    and D may not edit it. r2 says so (r2:847-849).
- Hidden dependencies left:
  1. The X/N-6 order conflict (F-6).
  2. C needs the CQ-12 ruling before its review PASS (C-T34 final form).
  3. The VM proof A7/A28 needs CQ-11.
- No WP needs a file owned by a later WP.
- Recommendation: the integration branch records the P1+X `bootstrap.py` conflict resolution as its own re-reviewed
  delta, as r2 already requires.

## 4. Weakening, exemption, widening, preflight bypass, HALT

- **Checks weakened:** none outside the owner-authorized ones:
  - P1 sweep-role workspace blocker (Decision 48);
  - the Codex blocker under the exact sentinel (Decision 49; A17's `executable_identity_bound = True` while disabled is
    disclosed, N-8);
  - store-mode generalization, which is exact-set membership.
  ScopeGuard and the registry get additions only.
- **Protected state exempted:** none.
  - R-12 is a relocation plus a new presence blocker.
  - The objection log stays outside per the CQ-9 ruling (disclosed).
  - The CQ-12 envelope reduces audit *content* for oversize results, R1 only, and is pending the Council.
- **Workspace or other access widened:**
  - The units narrow (Night Shift loses `/srv/jarvis/safety`).
  - The Night Shift group check admits exactly `jarvis-stateread`.
  - AppArmor gains read access to any process's `cgroup`/`stat` (info only) and a self-scoped SIGKILL.
  - F-2 must not be "fixed" by a broad `unix create` rule.
- **Preflight bypassed:** none.
  - The writer runs no preflight by Council design.
  - `SWEEP_PASS` rests on the root-owned entry point + cgroup + YAMA. A20c proves the cgroup, ptrace, `/proc/<pid>/mem`
    and `systemctl` vectors.
  - Suggested NIT (N-r2-4): A20c(5) checks statically that the sweep unit's working directory and every `sys.path`
    entry are root-owned and not group- or other-writable (file-plant vector; currently safe: `WorkingDirectory=/srv/jarvis/app`,
    root venv, `ProtectHome`).
  - `r1_required()` → False only when the manifest is absent, and only root can remove it.
- **HALT:** the only removal is V9-3 on clone B (r2:1300). It has a trap re-assert, a named-clone check and deletion.
  - Clone A asserts HALT throughout (A25 checks H0).
  - Hermetic tests use tmp anchors.
  - verify-stopped and the tripwire only create HALT.
  - Grep confirms no other `rm`/unlink of HALT.

## 5. NITs introduced or left by r2

- **N-r2-1.** P1's suggested CLAUDE.md text: record it as deferred (instruction file, owner's call).
- **N-r2-2.** Explicitly accept A's protocol-fallback and additive helpers (1d).
- **N-r2-3.** The R1 preflight `ptrace_scope` blocker blocks GO on any host without YAMA, although only the sweep needs
  it. It is acceptable as a strengthening, but disclose it in 9.2 (it can make WSL2 permanently no-GO).
- **N-r2-4.** A20c(5) static import-path check (section 4).
- **N-r2-5.** A19(i) and A17 `ReadWritePaths` include `/var/lib/jarvis-interlock`. `systemd-run` fails if it is absent,
  so create it or prefix it with `-`.
- **N-r2-6.** Proof wheels: zip-import of pytest wheels via `PYTHONPATH` is fragile (plugin metadata, assertion
  rewriting). Prefer extracting with stdlib `python -m zipfile -e` into `/srv/jarvis/prooftools/site` (still no install).
  Add `-p no:cacheprovider` so a root A7 run does not create `/srv/jarvis/app/.pytest_cache`.

## 6. Council items CQ-11 and CQ-12: does any WP have to wait?

- **CQ-11:** no WP waits. Only VM steps A7 and A28 (and so the sidecar/interruption claims) wait.
- **CQ-12:**
  - WP-C may build both rules behind the specified switch, but its review PASS and its stacking wait for the ruling.
  - WP-B does not wait (server-side caps are rule-independent), unless the Council asks for writer-side handling.
  - No other WP depends on it.

---

## END

File: `D:\jarvis-work\blockers\REVIEW-CONTRACT-B6-R1-r2.md`

**VERDICT: PASS-WITH-FIXES** (complete, not PARTIAL).

**BLOCKING:** none in the safety design. Required before any draft PR or integrated review: **F-1**, which is the
CQ-10 exact-text block. Insert the Council's CQ-10 "CONDITIONS — Exact text" paragraph verbatim, for example at the
start of section 7 or in 9.1.

**SHOULD-FIX** (apply in the named WP before that WP's review):
- F-2 (WP-B, before coding): pipes or an exact AppArmor rule for the supervisor;
- F-3 (WP-B): bound the publication lock hold;
- F-4 (WP-B, WP-C): read-reply budgeting;
- F-5 (WP-C): `r1_required()` lstat-first plus a hermetic test seam;
- F-6 (WP-X, before commit): decide the N-6 order vs builder code, and accept the stand-in dispatcher;
- F-8 (WP-B): status-child verdict rule.

**NIT:** F-7, F-9, F-10, N-r2-1..N-r2-6.

**May start:**
- WP-A: **yes**.
- WP-P1: **yes**.
- WP-X: **yes** (resume; resolve F-6 before commit).
- WP-D: **yes**.
- WP-B: **yes, after the F-2/F-3/F-8 text is added** (contract text only).
- WP-C: **yes** (wave 3, after A, P1, X, D and B; apply F-4/F-5); its review PASS waits for the CQ-12 ruling.
- WP-E: **yes** (wave 4; may draft now).

VM proof: A7/A28 wait for CQ-11. Everything else waits for the integrated-commit review.
