# CONTRACT-B6-R1: one reconciled build contract for B6 enrollment + F-093/F-094 remedy (R1 account split, typed state writer, K-2 SAFETY_STATUS), P1 role preflight, Codex-disabled mode

Status: CONTRACT **revision 3.7** (design only; r2.1-r3.7 change logs follow the r2 log). r1 written 2026-12-11; r2 written 2026-12-11 by the same read-only Opus
design agent (r1 kept verbatim at `CONTRACT-B6-R1.r1.md`). Nothing here is built, run or reviewed; r2 must pass the
independent Opus contract review before building (Council CQ-10). This file supersedes `DESIGN-B6-ENROLLMENT.md` and `DESIGN-F093-F094.md` for building; where this file is
silent, those designs do NOT apply by default; ask.

Authority: Owner Decisions 47 (build both, branches only; NOT authorized: weakening checks, exempting protected state,
removing HALT, merging, master), 48 (P1 hold released), 49 (reviewed Codex-disabled mode), 50 (one-time HALT
exception on ONE named disposable linked clone for V9). Council rulings `COUNCIL-b6-enroll-design-r1-RULING.md`
(Q1-Q7) and `COUNCIL-f093-remedy-design-r1-RULING.md` (O-1..O-8). Reviews `REVIEW-DESIGN-B6-ENROLLMENT.md`
(F1-F13, N1-N9) and `REVIEW-DESIGN-F093-F094.md` (findings 1-13, W1-W9, Conflicts C1-C9).
Decided by: Aditya (owner) 2026-12-11 (Decisions 47-50). Second-person check: pending (Javed).
r3.0 authority: Owner Decision 58 (2026-12-12: full restart-interlock redesign for layout v2; the Council rules every
design question including G5 under G-3) and Owner Decision 59 (2026-12-12: follow the Council recommendation on Q-12
and Q-6); Council `COUNCIL-b6r1-interlock-v2-r1-RULING.md` (AMEND). Decided by: Aditya (owner) 2026-12-12 (Decisions 58, 59).
Second-person check: pending (Javed).
r3.1 authority: Council `COUNCIL-b6r1-interlock-v2-r2-RULING.md` (AMEND; delegated by Aditya, G-3, Decision 58). Second-person check:
pending (Javed).
r3.2 authority: Council `COUNCIL-b6r1-interlock-v2-r3-RULING.md` (option (a); delegated by Aditya, G-3, Decision 58). Second-person check:
pending (Javed).
r3.3 authority: Council `COUNCIL-b6r1-interlock-v2-r5-RULING.md` (option (b); delegated by Aditya, G-3, Decision 58). Second-person check:
pending (Javed).
r3.4 authority: Council `COUNCIL-b6r1-interlock-v2-r6-RULING.md` (AMEND, option (a); delegated by Aditya, G-3, Decisions 58 and 65). Second-person check:
pending (Javed).
r3.5 authority: Council `COUNCIL-b6r1-interlock-v2-r7-RULING.md` (AMEND items 1 and 3; confirm items 2, 4 and 5; delegated by Aditya, G-3, Decisions 58 and 65). Second-person check:
pending (Javed).
r3.6 authority: Council `COUNCIL-b6r1-interlock-v2-r8-RULING.md` (option (b); delegated by Aditya, G-3, Decisions 58 and 65). Second-person check:
pending (Javed).
r3.7 authority: Council `COUNCIL-b6r1-interlock-v2-r9-RULING.md` (item 1 option C; items 2-4 amend; item 5 confirm; delegated by Aditya, G-3, Decisions 58 and 65). Second-person check:
pending (Javed).

Code pin and **base (r2)**. Code citations were verified at `2be407b`. **The contract base is `m1/host-pins` at
`45430f1`** (= `m1/nproc-linux-fix` `62e6fc1` + three pin commits `4af7547`, `66cce16`, `45430f1`). `git diff --stat
2be407b 62e6fc1` touches only `jarvis_platform/tools/containment.py`; `git diff --stat 62e6fc1 45430f1` touches only
`jarvis_platform/requirements.txt`, `tests/deploy_nightshift/test_nightshift_host_scripts.py`, root `CLAUDE.md`,
`deploy/nightshift/OWNER-CHECKLIST.md`, `deploy/nightshift/README.md`, `deploy/sandbox/Dockerfile`,
`deploy/sandbox/requirements-sandbox.txt`, `deploy/wsl/provision-jarvis-kernel.sh`, `deploy/wsl/requirements-jarvis-kernel.txt`
(none of the cited gate files). **Every work package and `b6r1/integration` start from `45430f1`; each PR records its
base.** Paths are relative to `01-CORE-ENGINE/` unless they start with root
`deploy/` (repository root) or `02-DOCUMENTATION/`. `RUNBOOK` = `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`.
Draft helper `deploy/cp0708/jarvis-safety-maintenance` LF git-blob SHA-256 at `2be407b`:
`c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552` (re-hashed by me from `git show` bytes; the
`90A47BE6...` value in the B6 design is the CRLF checkout and is wrong).

Marked **UNVERIFIED** = not provable from code; must be proven on the VM clone (section 7) and recorded.

---

## r2 change log

Sources: Council `COUNCIL-b6r1-contract-r1-RULING.md` (CQ-1..CQ-10), review `REVIEW-CONTRACT-B6-R1.md` (B-1, B-2,
S-1..S-12, N-1..N-12), Lead builder facts (BF-a..BF-f). "verbatim" = Council exact text copied unchanged.

| Item | Change | Sections changed |
|---|---|---|
| CQ-1 APPROVE 01771 | conditions added: reader `stat` of DB, witness and live sidecars succeeds while listing/reads fail; writer pin succeeds; ScopeGuard passes; local-stat disclosure | 0 R-2, 7.2 A12/A17, 9.2 |
| CQ-2 AMEND | client authentication text replaced verbatim; A16 and C-T9 per ruling; UNVERIFIED per target | 0 R-4, 3.2, 6 WP-C C-T9, 7.2 A16, 7.4 |
| CQ-3 AMEND | sweep admission and publication text verbatim; pidfd poll liveness (with B-1); supervisor-spawned status children (with S-1); publication ordering vs TRIP and final HALT recheck; cross-UID positive, same-UID negative, unsupported pidfd, child timeout, publication-race tests | 0 R-5/R-11, 3.2, 3.8, 3.10, 6 WP-B (B-T12, B-T12b, B-T26..B-T29), 7.2 A20b/A20c, 9.2 |
| CQ-4 APPROVE | V9 conditions: named clone + authorization recorded, RESTART_BLOCK unchanged, fresh writer authenticated, `writer_latched=false`, HALT reasserted on completion or failure, interlock enforcement UNVERIFIED | 0 R-7, 7.3 |
| CQ-5 AMEND | Codex text verbatim; `security/exec_verify.py` protected in WP-X, listed in lockstep by WP-C | 0 R-8, 5.2, 6 WP-X, WP-C |
| CQ-6 APPROVE | conditions: server-side prefix, preserved in reports, never evidence of operator identity | 0 R-10, 3.4 |
| CQ-7 APPROVE | five deviations listed for the draft PRs | 9.1 (resolved list), 6 preamble |
| CQ-8 AMEND | linear stacking text verbatim; no merge commits | 6 preamble |
| CQ-9 AMEND | objection-log text verbatim | 2 |
| CQ-10 AMEND | enrollment evidence streamed off-host (A8, A10, Stage 5b); custodian confirmation before commit; A12/Stage 5b wording; interpreter + deps provisioning; SQLite sidecar/interruption checks with no weaker fallback; integrated-commit review before clone proof | 4.5, 4.6, 4.7, 7 intro, 7.2 A2/A7/A8/A10/A12, 7.3, 8.3 |
| B-1 | `pidfd_send_signal` replaced by zero-timeout `poll()` on the pidfd + fdinfo `Pid:` re-read; B-T12b; A20b | 3.2, 6 WP-B, 7.2 |
| B-2 | ASCII applies to wire bytes only; caps 196608 request / 131072 payload+result / 16384 reason+error; pre-dispatch refusal set; post-dispatch oversize-envelope rule (CQ-12); C-T32..C-T34 | 3.1, 3.3, 3.4, 3.4a, 6 WP-B, WP-C, 9.1 |
| S-1 | status children from a single-threaded supervisor forked before threads and SQLite connections; timeout SIGKILL + waitpid; TasksMax budget; B-T26 | 3.8, 3.10, 8.4 unit note, 6 WP-B |
| S-2 | `db_path`/`halt_file` attributes on remote objects; `Runtime.state_client`; C-T30 | 6 WP-C |
| S-3 / BF-a | base `m1/host-pins` 45430f1; WP-E edits the three host-pins files on top of their host-pins versions | header, 6 preamble, WP-E |
| S-4 / BF-c | `tests/test_bootstrap.py` (preflight doubles) added to WP-P1 | 6 WP-P1 |
| S-5 | Night Shift "no extra groups" check accepts exactly `{gid}` or `{gid, jarvis-stateread}`; `lib-nightshift.sh` + 3 scripts + tests in WP-E; E-T10 | 6 WP-E |
| S-6 | `r1_required()`: R1 when `JARVIS_STATE` is set **or** the manifest is protocol 2; protocol 2 without `JARVIS_STATE` refuses at every client constructor; C-T31 | 0 R-16, 2 W22, 6 WP-C |
| S-7 | `kernel.yama.ptrace_scope` ≥ 1 required: writer `SWEEP_PASS` gate, R1 preflight blocker, Stage 2 check, A0 STOP; AppArmor rule | 3.2, 6 WP-B/WP-C, 7.2 A0, 8.1(g), 8.4, 9.2 |
| S-8 / BF-e | cp0708 interlock (W21); enrollment refuses an installed interlock; death-check behaviour on protocol-2 hosts assigned to WP-D (unchanged code, fails closed, D-T27, README note) | 0 R-17, 2 W21, 4.4 C8, 6 WP-D |
| S-9 | normative "SafetyReader never touches the store or KillSwitch admission methods"; C-T29 spy | 1.4, 6 WP-C |
| S-10 | ledger/audit wire table; client enum rebuild (MissionRunner compares with `is`); local `record_*` defaults; payload JSON normalization | 3.4b, 6 WP-C |
| S-11 | Night Shift unit write denial proof A19(i) | 7.2 |
| S-12 | sandbox never mounts `/run/jarvis-state`: E-T9 | 6 WP-E, 9.2 |
| N-1 | heartbeat time = writer clock taken once at pass start, as today (stated) | 3.8 |
| N-2, N-3, N-4 | tripwire `--assume-halt-absent` only with `--dry-run`; scripts take HALT/proc/cgroup roots as parameters; engine path stated | 6 WP-E |
| N-5 | exact clone name fixed in the HP record before V9 | 7.3 |
| N-6 | refusal order fixed (F-105 → `validate(mission_id)` → R1/F-108 → Codex-disabled) | 5.2 |
| N-7 | unit text fixture embedded in WP-B | 6 WP-B |
| N-8 | `codex dispatch:` line mandatory in Stage 6 PASS | 8.5 (unchanged text kept) |
| N-9 | code pin | header |
| N-10 | `MaxConnections=` inapplicable with `Accept=no`; in-process limit is the substitute | 3.1 |
| N-11 | other `rt.audit` writers listed; HaltWatcher polling noted | 2 W2 |
| N-12 | #83-before-#84 order and the Decision 24 amendment recorded in the PRs; O-7 register drafting deferred | 6 preamble, 9.3 |
| BF-b | branch names `b1/p1-sweep-preflight`, `b1/codex-disabled`, `b6r1/a-layout-v2` accepted | 6 |
| BF-c | P1 deviations: runbook Stage 9b left to WP-E (accepted); `tests/test_bootstrap.py` (accepted, added); faked-HALT parity test (accepted with condition) | 6 WP-P1 |
| BF-d | X deviations: no audit row on disabled refusal (accepted = X-T8); F-108 refuses only non-service steps (accepted); continuous_cycle wording (accepted, disclosed, not fixed in this build); `tests/test_cp13_proposal.py` added | 5.2, 6 WP-X |
| BF-e | death-check: see S-8 | 6 WP-D |
| BF-f | WP-A: protocol-1 `store()` keeps calling `pin_directory` without `store_mode` (accepted); A-T10 in the new test file (accepted) | 6 WP-A |
| Re-check (item 4) | WP file lists re-checked for collisions; base, branch names and linear stacking restated; per-WP reading map | 6 preamble, 9.4 |
| Unresolved (r2) | CQ-11 (proof tools transfer under Decision 11), CQ-12 (oversize-result envelope) — both ruled in r2.1 | 9.1 |

**r2.1 change log** (sources: delta review `REVIEW-CONTRACT-B6-R1-r2.md`; Council `COUNCIL-b6r1-contract-r2-RULING.md`; Lead decision on F-6)

| Item | Change | Sections changed |
|---|---|---|
| F-1 | Council CQ-10 exact text pasted verbatim | 7 (top) |
| CQ-11 APPROVE | exact text pasted; provisioning text aligned (Clone A only, re-verify, record lock revision) | 7 (top, intro), 7.2 A7/A28, 9.1 |
| CQ-12 AMEND | exact text pasted; r2 envelope withdrawn; typed verbs `AUDIT_RECORD_OUTCOME_OVERSIZE` (full 64-hex SHA-256, distinct actor prefix `jarvis-peer-oversize:`) and `LEDGER_COMPLETE_OVERSIZE` (original 32-hex fingerprint via the exact `complete()` UPDATE); C-T34 rewritten; B-T30 | 3.4, 3.4a, 6 WP-B (B-T1, B-T30), 6 WP-C (C-T34), 9.1, 9.2 |
| F-2 | status supervisor uses two `os.pipe()` pairs, no socketpair, no unix `create` rule; B-T22/B-T26 | 3.10, 6 WP-B |
| F-3 | heartbeat commit bounded under `_LATCH_LOCK` (dedicated publication connection, `busy_timeout=500`); B-T27(d) | 3.8, 6 WP-B, 9.2 |
| F-4 | `AUDIT_READ_BY_CORRELATION` one id per call, read-side truncation with hash, stored rows untouched; C-T37, B-T30 | 3.4, 6 WP-B, 6 WP-C, 9.2 |
| F-5 | `r1_required()` lstat of the manifest first; test-only autouse seam `tests/conftest.py`; C-T31 case | 6 WP-C |
| F-6 (DECIDED) | `validate(mission_id)` before `CODEX_DISABLED`; stand-in dispatcher rejected; `build_dispatcher(..., service_step=True)` returns the ordinary dispatcher bound to `DisabledExecutable`; X-T17, X-T18 | 5.2, 6 WP-X |
| F-7 | `--collect` on transient units; `reset-failed` before A18 | 7.2 A20b/A20c |
| F-8 | status verdict: armed only on exactly byte `0` and exit status 0; everything else halted | 3.10, 6 WP-B (B-T26) |
| F-9 | ledger-hash claim corrected (superseded by CQ-12); normalized-size disclosure | 3.4a, 9.2 |
| F-10 | AUTHORIZATION/APPROVAL `reason` truncation with visible suffix; unnormalizable payload refused pre-dispatch; C-T38 | 3.4a, 6 WP-C |
| N-r2-1 | P1 CLAUDE.md wording deferred | 9.2 |
| N-r2-2 | WP-A protocol fallback and additive helpers accepted explicitly | 6 WP-A |
| N-r2-3 | ptrace blocker WSL2 no-GO disclosed | 9.2 |
| N-r2-4 | A20c(5) static import-path ownership check | 7.2 A20c |
| N-r2-5 | `-/var/lib/jarvis-interlock` in proof `ReadWritePaths` | 7.2 A17, A19(i) |
| N-r2-6 | wheels extracted with stdlib `zipfile` into root-owned `/srv/jarvis/prooftools/site`; `-p no:cacheprovider` | 7 intro, 7.2 A7/A28 |

**r2.2 change log** (source: Council `COUNCIL-b6r1-d1-sidecar-r1-RULING.md`, WP-D deviation D-1 APPROVED). Status: **all four D-1 items applied** (1 §4.6 step 10 replacement; 2 §4.6 step 12 replacement; 3 §4.7 UNVERIFIED note + resolution rule replacement; 4 Exact Clone A proof conditions in 7.2 A7, with `-s` added, and in WP-D D-T23).

| Item | Change | Sections changed |
|---|---|---|
| D-1 step 10 | verbatim replacement (WAL pragma, then one schema-count read = 0, then live checks) | 4.6 step 10 |
| D-1 step 12 | verbatim replacement (schema read, no count predicate) | 4.6 step 12 |
| D-1 §4.7 | verbatim UNVERIFIED note and resolution rule | 4.7 |
| D-1 proof | verbatim Clone A proof conditions; A7 pytest gains `-s`; D-T23 gains the kill between WAL pragma and schema read, per-case states, `verify` = VERIFIED, rollback-journal exit 4 | 7.2 A7, 6 WP-D (D-T23) |

**r2.3 change log** (source: Council `COUNCIL-b6r1-trip-sweeprole-r1-RULING.md`; all CONDITIONS pasted verbatim). Header and footer now read revision 2.3.

| Item | Change | Sections changed |
|---|---|---|
| Q1 | new §3.4a opening paragraphs (TRIP-only normalization: surrogates/NUL → U+FFFD, truncate to 500/100 with `…[truncated]`, writer re-normalizes and still trips) | 3.4a |
| Q1 | §3.4 `TRIP` row replaced | 3.4 |
| Q1 | §3.3 and §3.4 field-cap additions | 3.3, 3.4 |
| Q1 | B-T11 and C-T10 additions | 6 WP-B (B-T11), 6 WP-C (C-T10) |
| Q2 | WP-P1 P1-T11 row and PASS role-literal clause replaced (one scoped `SWEEP_ROLE` declaration in `core/state_protocol.py` admitted) | 6 WP-P1 |
| Q2 | WP-C sweep entry-point addition (`StateClient.sweep_pass` fixed wire role, sole caller `run_one_sweep`) | 6 WP-C |
| label | header/footer revision label corrected to 2.3 | header, footer |

**r2.4 change log** (sources: Council `COUNCIL-b6r1-verify-a27-r1-RULING.md` N-1/N-2, CONDITIONS pasted verbatim; `D:\jarvis-work\b6r1\REVIEW-B2.md` L4, L5). Header and footer now read revision 2.4.

| Item | Change | Sections changed |
|---|---|---|
| N-1 | A27 expected-result cell replaced (commit re-run exits 1 at C8 with the active writer socket; verify exits 4) | 7.2 A27 |
| N-2 | §4.8 body replaced (verify only with HALT + full C8 quiescence; before Stage 5c or in the offline restore window) | 4.8 |
| N-2 | insertion after Stage 5b Step 4's expected result; must be mirrored verbatim in `deploy/cp0708/README.md` (WP-D) and kept in the runbook (WP-E) | 8.3 |
| N-2 | Stage 12 instruction (4) replaced (offline restore with C8 quiescence, verify, Step 5; Stage 6 only in a separate writer-only window) | 8.8 |
| L5 | `AUDIT_READ_RECENT` reply shape: read-side `reason` object, oldest rows dropped first, `rows_truncated` key | 3.4 |
| L4 | corrected state-thread busy-wait residual (≈ 6 × 8 s `BEGIN IMMEDIATE` retries + 30 s flock) | 9.2 (item 15) |

**r2.5 change log** (source: `D:\jarvis-work\b6r1\RESULT-vmproof-align.md`; engineering corrections only, no Council exact-text block changed). Header and footer now read revision 2.5.

| Item | Change | Sections changed |
|---|---|---|
| F-ALIGN-5 | V9-5 heartbeat generation: 0 on a fresh row, +1 on an existing row | 7.3 V9-5 |
| F-ALIGN-6 | A7 expected: no failures; named LR tests PASSED; root-expected skips listed | 7.2 A7 |
| F-ALIGN-8 | one HALT-detail rule (single on first `status()`, doubled after the construction-time latch; A17/A20 doubled, C-T8 single); marked to recheck against the built SafetyReader | 3.6, 6 WP-C (C-T8) |
| D-K1 / F-ALIGN-4 | invalid `[[ ! { ...; } ]]` fragment replaced by an equivalent valid `[[ ( ... && ... ) ]]` predicate | 8.1(a) |
| F-ALIGN-3 | writer logs accepted `TRIP` and `SWEEP_PASS` (WP-B adds; B-T11/B-T14 assert), making the A20b/V9-5/A27 journal clauses checkable | 3.6 |
| F-ALIGN-3 correction | journal formats set to the built writer's exact formats (`STATE-WRITER-TRIP ...`, `STATE-WRITER-SWEEP ...`; not `STATE-WRITER-SWEEP-PASS`) from `RESULT-B.md` "Journal formats" (`33f5bf2`); B-T11/B-T14 assert these | 3.6 |

**r2.6 change log** (sources: `D:\jarvis-work\b6r1\RESULT-E.md`, REVIEW-E M-1/M-2; engineering corrections only). Header and footer now read revision 2.6.

| Item | Change | Sections changed |
|---|---|---|
| A23 | dry-run step gains `--since-boot` (cursor already advanced by the real run) | 7.2 A23 |
| Stage 9b | missing closing `**` added to the F-094 STOP box text | 8.7 |
| M-1/M-2 | tripwire reads `journalctl _TRANSPORT=kernel + _TRANSPORT=audit` with `--after-cursor` or `-b`; writes its cursor only after HALT is created or already present | 6 WP-E (tripwire description, which section 8 Stage 5c/15 reference) |

**r2.7 change log** (source: `D:\jarvis-work\b6r1\REVIEW-INTEGRATED.md` K-3; engineering correction only). Header and footer now read revision 2.7.

| Item | Change | Sections changed |
|---|---|---|
| K-3 | V9-7 expected result is `F108_NOT_AVAILABLE_IN_R1` (F-108 `supervise()` runs first in `main()`, §5.2 order); `/route` refuses every step in R1 (W17); `CODEX_DISABLED` proven hermetically | 7.3 V9-7 |
| journal | proof journal clauses name the checkable §3.6 lines (`STATE-WRITER-SWEEP` in V9-5; `STATE-WRITER-TRIP` / `STATE-WRITER-SWEEP` in A20b and A27 per the note below 7.2) | 7.2, 7.3 V9-5 |

**r2.8 change log** (source: Council `COUNCIL-b6r1-a7-pycache-r1-RULING.md`, AMEND option (d); CONDITIONS text pasted verbatim). Header and footer now read revision 2.8.

| Item | Change | Sections changed |
|---|---|---|
| A7 pycache | ruling's exact text appended to the A7 expected/recorded column: `-B` + `-p no:cacheprovider` kept on the A7 pytest command; explicit `-B` on every A7 test subprocess importing from `/srv/jarvis/app` (state-writer probe, maintenance worker; `-I` and CQ-11 command-scoped `PYTHONPATH` kept); complete recursive `/srv/jarvis/app` inventories immediately before and after A7, recorded off-host; `A7-no-cache` PASS only if both scans succeed and neither finds `.pytest_cache`/`__pycache__`, else FAIL, preserve evidence, STOP before A8. Enrollment invocation unchanged (`-I`); §4, §8.3, Stage 5b runbook and enrollment README unchanged per the ruling | 7.2 A7 |
| label | header/footer revision label updated to 2.8 | header, footer |

**r2.9 change log** (sources: Council `COUNCIL-b6r1-a14-apparmor-r1-RULING.md` §8.4 CONDITIONS and `COUNCIL-b6r1-a14-apparmor-r2-RULING.md` CONDITIONS 1-6; every quoted text pasted verbatim and byte-compared against the ruling files, "> " quote markers stripped; evidence `D:\jarvis-work\b6r1\RESULT-a14-apparmor.md`, record `D:\jarvis-work\b6r1\RESULT-r2-contract-kit.md`). Header and footer now read revision 2.9.

| Item | Change | Sections changed |
|---|---|---|
| r1 §8.4 | the r2.8 "starting set ... UNVERIFIED" paragraph introducing the AppArmor listing replaced by the r1 ruling's three-paragraph §8.4 text (complain census only on an authorized disposable diagnostic clone; path-specific `r` only; enforce retest A14-A16; formal Clone A from A0) | 8.4 |
| r2 cond 1 | profile header `profile jarvis-state flags=(enforce, attach_disconnected) {` in the §8.4 listing; the `attach_disconnected` Stage 5c paragraph (exact text) appended to the §8.4 Stage 5c block | 8.4 |
| r2 cond 2 | writer startup NSS paragraph (exact text) added as part of §3.10 startup step (2), with the `stateread_gid` seam / no UNIX-stream allow, quiet denial or tripwire exception summary; WP-E tripwire operation set: "unix connect to a non-allowed path" → "any logged UNIX-socket denial" | 3.10, 6 WP-E |
| r2 cond 3 | ExecStart `/usr/bin/python3 -I -B -S -c ...` in the §8.4 writer service DEPLOY-SYNC block (and the §7 intro mention of the writer interpreter); four path-specific rules in the §8.4 list: `/usr/lib/python3.12/ r,` immediately before `/usr/lib/python3.12/** r,`; `/usr/share/zoneinfo/Etc/UTC r,`, `/usr/lib/locale/locale-archive r,`, `/usr/lib/x86_64-linux-gnu/gconv/gconv-modules.cache r,` immediately after `/etc/localtime r,` in that order; listing note: no site dirs, `.pth` or site `.pyc` rules | 7 intro, 8.4 |
| r2 cond 4 F-A18 | exact text added to §8.6 (Stage 9, before starting any unit that requires the directory) and mirrored in §7.2 A18 (action + expected) | 7.2 A18, 8.6 |
| r2 cond 4 F-A19a/b/c | A19(a), A19(b), A19(c) replaced by the exact texts (separate disposable A17 transient unit for the DAC control; `SOCKET_PATH`; per-path per-operation `EACCES` / `SQLITE_CANTOPEN`) | 7.2 A19 |
| r2 cond 5 A19(d) | exact WAL/SHM evidence text added; oversize control is 196609 bytes (§3.1 cap 196608 + 1); a retained padded 16385-byte sample is checked separately as malformed | 7.2 A19 |
| r2 cond 4 F-A22 | §8.8 verifier invocation `sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg"` after stopping the socket and service; §7.2 A22 exact text (live PING + nonempty `ControlGroup` before stop; both controls as root via `/usr/bin/python3 -I -B`; exit 0 / exit 1 naming the survivor; H0 both) | 7.2 A22, 8.8 |
| r2 cond 5 A20/A20c | exact journal sentence (successful capture; absence of both `SWEEP_PASS` and `STATE-WRITER-SWEEP`) added to A20 and A20c; A20c(5) checks the entries of the actual `python -c` invocation and ancestors incl. the empty-entry working directory | 7.2 A20, A20c |
| r2 cond 5 A23 | §7.2 A23 probe description replaced by the exact text (`/usr/bin/python3 -I -B -S`, `A23-EXPECTED-EACCES`, exact alert line); `--dry-run --assume-halt-absent --since-boot`, HALT and cursor nonmutation, every alert reason recorded, E-T5 named as hermetic evidence when no live allowlisted `getattr` sample exists | 7.2 A23 |
| r2 cond 6 | proof-gate exact text appended to the §8.4 retest paragraph and added as §7.2 "Proof prerequisites" | 7.2, 8.4 |
| §8.9 R1-1..R1-3 | Stage 13 R1-1, R1-2, R1-3 replaced by the exact F-A19a, F-A19b, F-A19c texts (same alignment as the repo runbook commit `7e2181a`, so contract and runbook agree; R1-2 now expects `state writer unavailable: SOCKET_PATH`, not `CONNECT`); R1-4..R1-7 unchanged | 8.9 |
| custody | Formal Clone A/B custody: Owner Decision 53 (2026-12-12) overrules CQ-10 for tonight's diag, formal Clone A and Clone B V9 runs: AI-attested, not independent. Record: Owner Decision 53 in C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md (names the diag clone, formal Clone A and Clone B V9 explicitly). For those three runs only, this owner overrule supersedes the human-custodian wording in the r1 §8.4 text and in condition 6 (the quoted texts are left verbatim). | disclosure only |
| label | header/footer revision label updated to 2.9 | header, footer |

**r3.0 change log** (sources: Council `COUNCIL-b6r1-interlock-v2-r1-RULING.md` (AMEND; CONDITIONS 1-7 and the Q-12/Q-6 recommendations);
Owner Decision 58 and the Decision 59 outcome in `OWNER-DECISIONS-2026-12-10.md` (Q-12 `Restart=no` while the interlock
is installed; Q-6 exit 1 and one correlated writer TRIP after a run that observed a halt); every quoted text pasted
verbatim and byte-compared against the ruling file, "> " quote markers stripped; record
`D:\jarvis-work\b6r1\RESULT-interlock-contract.md`). Header and footer now read revision 3.0. Service enforcement of the
interlock stays **UNVERIFIED** until A27i and V9-3-interlock pass on the reviewed candidate.

| Item | Change | Sections changed |
|---|---|---|
| authority | Decisions 58/59 and the ruling added to the authority block | header |
| Condition 7 CQ-4 | new §0 row CQ-4 (r3.0) with the exact text (r2 "interlock enforcement UNVERIFIED" condition superseded; the other CQ-4 checks retained) | 0, 7.3 |
| Condition 7 R-17 | R-17 (r2) row replaced by R-17 (r3.0) with the exact text | 0 |
| Condition 7 S-8/BF-e and §6 | new §0 row S-8/BF-e (r3.0) with the exact text; new WP-I; WP-D's obsolete "Layout v2 incompatibility" README requirement, its death-check ownership and the D-T27 row replaced; WP-D PASS line and the overlap table aligned | 0, 6 preamble, 6 WP-D, 6 WP-I |
| Condition 7 W21 | W21 (r2) row replaced by W21 (r3.0) with the exact text | 2 |
| Condition 7 C8(d) | operative check kept through the last `*.d/` path; rationale replaced by the exact text | 4.4 |
| Conditions 1-4 | exact texts (unit, record and refusal; marker and exit receipt; response ordering and fallback removal; writer and alert) pasted into WP-I as normative build requirements | 6 WP-I |
| Condition 5 | exact Stage 5b/9i, Stage 12 and Stage 13/15 runbook texts; new §8.6a Stage 9i; Stage 9 `Restart=no` note (Decision 59, Q-12 exact record text) | 8.3, 8.6, 8.6a, 8.8, 8.10 |
| Condition 6 | A27i-0..A27i-9 rows (exact) inserted after A27 and before A28; Condition 6 placement text (exact); Clone A R0 defined; A29 archives A27i evidence; NOT RUN list extended | 7.2 |
| Condition 6 V9 | V9-3-interlock exact proof requirement inserted (full text in its own row; its V9-1 and V9-8 sentences repeated verbatim in those rows); V9-3 UNVERIFIED wording replaced; V9 proof rules paragraph (exact) | 7.3 |
| Condition 7 §9.2 | items 5 and 13 replaced by the exact texts; items 20-22 added (Condition 2 limit, Council DISSENT/RISKS, systemd-version scope) | 9.2 |
| Q-12 / Q-6 | Decision 59 outcome recorded (follow the Council): Q-12 exact record text; Q-6 conditions | 0 R-17, 6 WP-I, 8.6, 9.1 |
| G5 | `jarvis-platform.service` only; `jarvis-daemon.service` retired as an interlock target; legacy `jarvis.service` stays absent | 0, 6 WP-I |
| paths | `/var/lib/jarvis-interlock` and `/var/lib/jarvis-clean-exit` rows added | 1.2 |
| label | header/footer revision label updated to 3.0; §9.1, §9.3 and §9.4 updated | header, 9.1, 9.3, 9.4, footer |

**r3.1 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r2-RULING.md` (AMEND; CONDITIONS 1-8): B1 alert sandbox, B2 lock inventory,
stop ordering, Kit B-1 A27i scope, F-3 action order, F-4 A27i-6c, review follow-ups, Linux gates; every quoted text pasted
verbatim and byte-compared against the ruling file, list indentation and "> " quote markers stripped; record
`D:\jarvis-work\b6r1\RESULT-interlock-contract.md` section r2). Header and footer now read revision 3.1. Service
enforcement stays **UNVERIFIED**; formal proof is blocked on `07282b1` until the revised candidate and kit pass independent
review, the Linux gates, formal A27i and V9-3-interlock.

| Item | Change | Sections changed |
|---|---|---|
| Condition 1 (B1) | r1 Condition 4 alert sandbox paragraph superseded (its TRIP-child, writer, incident-recovery and transport requirements kept); new sandbox text, alert `[Service]` section, Linux-root integration test and pin-policy text (exact); Stage 9i verifies effective alert properties and absence of writer activation dependencies | 6 WP-I, 7.2, 8.6a |
| Condition 2 (B2) | lazy `.lock` / `.handler.lock` retained; inventory definition (exact) applied to Stage 9i, Stage 13 test 1, A27i refusal rows, V9-3-interlock, V9-8 | 6 WP-I, 7.2, 7.3, 8.6a, 8.9 |
| Condition 3 | production drop-in `[Unit]` section (exact); stop-ordering text (exact); probe 5a/5b stimulus target and requirement (exact) | 6 WP-I, 7.2, 8.6, 8.8 |
| Condition 4 (Kit B-1) | §7.2 A27i placement, scope and proof rows replaced (exact scope text and four-row location table; the r3.0 A27i rows removed); Stage 12 `IN_STAGE12=no` text (exact) | 7.2, 8.8 |
| Condition 5 (F-3) | r1 Condition 3 action-order sentences superseded by the exact replacement | 6 WP-I |
| Condition 6 (F-4) | A27i-6c replaced (exact) | 7.2 |
| Condition 7 | Stage 12 Q-6 incident text, restart-block UID rule, admission wording and classification, shared alert instance / `--status` text and the A27i-8 overlap case (exact) | 6 WP-I, 7.2, 8.6a, 8.8 |
| Condition 8 | Linux gates (exact) before formal Clone A and in A7 | 7.2 |
| DISSENT/RISKS | residual risks 23-25 (exact) | 9.2 |
| label | header/footer 3.1; §9.1 r3.1 ruled | header, 9.1, footer |

**r3.2 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r3-RULING.md`, option (a): the non-root Linux interlock
gate is 10 named functions and 19 pytest nodes at `1573d9c`; the r2 Condition 8 "12" was an unsupported count). The
replacement sentence is pasted verbatim and byte-compared against the ruling file ("> " quote marker stripped). Only the
count sentence changed; the rest of Condition 8 (full suites, three-case Linux root, live proofs, timing, evidence) is
unchanged. Record `D:\jarvis-work\b6r1\RESULT-interlock-kit.md` section r14. Header and footer now read revision 3.2.

| Item | Change | Sections changed |
|---|---|---|
| Count sentence (r2 C8) | "Require all 12 named Linux interlock cases and their collected parameter variants to pass." replaced by the exact r3 sentence (10 named `test_l_` functions, 19 pytest nodes at `1573d9c`, zero skips, non-root Linux) | 7.2 |
| label | header/footer 3.2; §9.1 r3.2 ruled | header, 9.1, footer |

**r3.3 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r5-RULING.md`, option (b): keep the reviewed `identical`
and `norb` probe command lists; the probe rows require the intended precommand refusal, the subsequent `UNCORRELATED_STOP`,
one durable incident and exactly one correlated writer TRIP; D-IL-ARMED runs before any incident-producing diagnostic on
its fixture, including D-IL-V9-rb). The two replacement rows and the common probe acceptance text are pasted verbatim and
byte-compared against the ruling file (the acceptance text keeps the ruling's "> " quote marker, as other inserted Council
texts in this contract do). No product change. Record `D:\jarvis-work\b6r1\RESULT-interlock-kit.md` section r16c. Header
and footer now read revision 3.3.

| Item | Change | Sections changed |
|---|---|---|
| A27i Formal Clone A row | replaced by the exact r5 row (A27i-1 production HALT refusal; A27i-2 `identical` and A27i-3h `norb` probe rows under the common probe acceptance) | 7.2 |
| A27i diagnostic clone row | replaced by the exact r5 row (D-IL-ARMED before any incident-producing diagnostic incl. D-IL-V9-rb; hard ARMED/ARMED/`writer_latched=false` precondition; D-IL-V9-rb and D-IL-V9-halt rows) | 7.2 |
| Common probe acceptance | new: exact r5 text inserted immediately below the A27i table (A27i-2, A27i-3h, D-IL-V9-rb) | 7.2 |
| label | header/footer 3.3; §9.1 r3.3 ruled | header, 7.2 A27i heading, 9.1, footer |

**r3.4 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r6-RULING.md`, AMEND, option (a); delegated by Aditya under
G-3, Decisions 58 and 65; second-person check pending (Javed)). One root-owned parent `/var/lib/jarvis-interlock-v2`
(`root:root 0755`) with `records` (`root:root 0700`) and `clean-exit` (`jarvis:jarvis 0700`) and the single platform write
exception `/var/lib/jarvis-interlock-v2` resolve the admission mount defect (`BindingError: unexpected file mount:
jarvis-clean-exit`, `D:\jarvis-work\b6r1\DIAG2-1215.md`) and the cross-mount claim rename (`EXDEV`). The atomic marker
claim, the flag checks and the manifest mount policy are preserved. Every ruled text is pasted verbatim and byte-compared
against the ruling file: texts the ruling quotes keep its "> " marker, unquoted ruling paragraphs and list items get one
"> " added, as other inserted Council texts in this contract do, and code lines are fenced without a marker. The ruling
directs product changes (platform unit of record under Decision 44, drop-in, death-check, `core/interlock_marker.py`
`[P-DIR]`, the enrollment C8(d) inventory); this contract revision makes none of them. Service enforcement remains
**UNVERIFIED**. Record `D:\jarvis-work\b6r1\RESULT-interlock-kit.md` section "r6 contract (r3.4)". Header and footer now
read revision 3.4.

| Item | Change | Sections changed |
|---|---|---|
| layout | r6 §1 layout table added (exact); the r3.0 interlock rows marked legacy | 1.2 |
| C8(d) | r2 check and r3.0 rationale replaced by the exact r6 text (both `last-invocation` paths, `/var/lib/jarvis-clean-exit` absent, empty-directory, custody, mount and ACL checks at every C8(d) call site) | 4.4 |
| WP-I Condition 2 | live marker pathname replaced by `/var/lib/jarvis-interlock-v2/clean-exit` (r6 §4) | 6 WP-I |
| WP-I build | r6 §1 custody-pin, marker-setting and legacy texts (exact); scope note on the Files/Unchanged lists | 6 WP-I |
| inventory | r2 Condition 2 inventory text replaced by the exact r6 shared-tree inventory text (§6 WP-I); §7.2, §8.6a and §8.9 point to it | 6 WP-I, 7.2, 8.6a, 8.9 |
| Stage 9 | `/var/lib/jarvis-interlock` comment and write path removed from the unit of record; r6 base `ReadWritePaths` line, Decision 44 text, drop-in lines, effective-write-path text and A18/F-A18 text (exact) | 8.6, 7.2 A17/A18 note |
| Stage 9i | r6 Stage 9/9i text and `ILROOT`/`RECDIR`/`MARKDIR` assignments (exact); r3.0 directory description updated | 8.6a |
| Stage 12 | r3.0 Condition 5 Stage 12 text replaced by the exact r6 text; r6 `IN_STAGE12=no` / A27i-9 / D-IL-S12 text (exact) | 8.8 |
| Stage 13 test 1 | exact r6 text | 8.9 |
| r6 proof gate | r6 §3 Linux-root platform admission and clean-exit integration gate (exact) before formal proof; L/LR inventories stay 10 functions / 19 nodes / 3 `test_lr_` | 7.2 |
| §2 boundary | `core/interlock_marker.py` is `[P-DIR]` (Decision 47 record, Decision 58 delegation, Decision 65 direction, this ruling and a Decision section in the branch-only draft PR, with the applicable deviation disclosures); `jarvis-safety-enroll` gets a narrow C8(d) inventory extension, re-review and a new enrollment pin (embedded `HELPER_SHA256` and kernel pin unchanged; supersedes the r1 byte-identical instruction for that extension only); the platform unit is governed by Decision 44 with Stage 9 synchronization; death-check and drop-in are reviewed privileged install artifacts; no `[P-LIST]` edit (exact r6 §2 text in §9.1) | 6 WP-I, 9.1 |
| §5 review, pins, credit | one independent review of the exact final candidate, revised contract and runbook, enrollment inventory delta and proof kit; complete four-entry `REVIEWED-INTERLOCK-SUMS.txt` reissue (`SHA_DC`, `SHA_DROPIN` change; `SHA_RBC`, `SHA_ALERT` recomputed); r4 placeholders kept, filled only in the execution copy; new pins for the base unit, enrollment executable, admission fixture and any transient derivative; `kit.sha256` updated; PR #94 at `3dd8b5b` keeps its historical evidence but gives no credit for the revised platform namespace or expanded enrollment inventory, so the affected gates re-run on the revised tip (exact r6 §5 text in §9.1) | 9.1 |
| gate statement | exact r6 §§7.2/9.1 text | 9.1 (pointer in 7.2) |
| label | header/footer 3.4; r3.4 authority line; §9.1 r3.4 ruled | header, 9.1, footer |

**r3.5 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r7-RULING.md`: AMEND items 1 and 3, confirm items 2, 4 and 5;
delegated by Aditya under G-3, Decisions 58 and 65; second-person check pending (Javed)). The ruled texts are pasted
verbatim and byte-compared against the ruling file (the ruling's three-space list indentation removed; its "> " markers
kept; the path lines fenced without a marker). No product change is made by this revision. Service enforcement remains
**UNVERIFIED**. Record `D:\jarvis-work\b6r1\RESULT-interlock-kit.md` section "r7 contract (r3.5)". Header and footer now
read revision 3.5.

| Item | Change | Sections changed |
|---|---|---|
| item 1 (AMEND) | r6 §3 item 4 negative mount control criterion replaced by the exact r7 gate text (two self-bind cases, `records` and `clean-exit`, refusal before `PENDING`); the `0539fc0` in-test pin probe kept as supporting evidence only | 7.2 |
| item 2 (confirm) | `--status` / `--replay` alias asymmetry kept; exact r7 operator guidance text added | 8.6a, 9.1 |
| item 3 (AMEND) | exact r7 transient-derivative kit requirement text and the two exact review-record path lines; kit r18 reconciliation before rehearsal | 7.2 |
| item 4 (confirm) | C8(d) no-follow absence of `/etc/systemd/system/jarvis-halt-alert@.service` at every C8(d) call site (already in the r3.4 text) | 9.1 |
| item 5 (confirm) | Stage 9i base-unit pin: `SHA_UNIT` placeholder, one review-record entry for `deploy/systemd/jarvis-platform.service`, execution-copy fill and installed-fragment check; all four existing pins reissued with the final review | 9.1 |
| label | header/footer 3.5; r3.5 authority line; §9.1 r3.5 ruled | header, 9.1, footer |

**r3.6 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r8-RULING.md`, option (b): one independently reviewed,
read-only mount evidence emission in the transient admission derivative's loader; the gate requires evidence from the
admission process itself, and kit r19's separate `+` probe is supporting evidence only; delegated by Aditya under G-3,
Decisions 58 and 65; second-person check pending (Javed)). The replacement sentence and the three bullets are pasted
verbatim and byte-compared against the ruling file (bullets with one "> " added, as other inserted Council texts in this
contract are). No product change by this revision. Service enforcement remains **UNVERIFIED**. Record
`D:\jarvis-work\b6r1\RESULT-interlock-kit.md` section "r8 contract (r3.6)". Header and footer now read revision 3.6.

| Item | Change | Sections changed |
|---|---|---|
| mount-ID sentence | the r7 item 1 sentence "Capture the parent and both child mount IDs in the admission process ..." replaced in place by the exact r8 sentence (descriptor-derived `st_dev` and mount ID of parent and both children emitted by the pinned derivative from the admission process) | 7.2 |
| allowed change and kit checks | exact r8 bullets (loader observation placement and limits; per-child capture and journal-field correlation, probe removed from the gate evidence path; refusal, record, marker and flag evidence) inserted after the r7 kit requirement | 7.2 |
| label | header/footer 3.6; r3.6 authority line; §9.1 r3.6 ruled | header, 9.1, footer |

**r3.7 change log** (source: Council `COUNCIL-b6r1-interlock-v2-r9-RULING.md`: item 1 adopt C (kit-only correction of the
expected refusal detail; the mount check and its evidence requirements are preserved), items 2-4 kit row corrections, item
5 confirmations; delegated by Aditya under G-3, Decisions 58 and 65; second-person check pending (Javed); the ruling grants
no proof PASS). Ruled lines are pasted verbatim and byte-compared against the ruling file (the ruling's three-space list
indentation removed; prose lines with one "> " added; table rows unquoted). No product change. Service enforcement
remains **UNVERIFIED**. Record `D:\jarvis-work\b6r1\RESULT-interlock-kit.md` section "r9 contract (r3.7)". Header and footer
now read revision 3.7.

| Item | Change | Sections changed |
|---|---|---|
| item 1 (C) | exact `detail` values for `D-IL-R6-NEG-records` / `D-IL-R6-NEG-clean-exit` (`BindingError: unexpected file mount: <child>`); the r8 "exact named-child refusal detail" bullet annotated in place to mean these values | 7.2 |
| item 2 | exact A27i-7-refusing row (`delivered=UNKNOWN`, TRIP leg `INDETERMINATE`, zero `STATE-WRITER-TRIP`); it is the A27i-7-refusing expectation (the earlier kit expectation is superseded); stopped and masked controls keep `UNCONFIRMED` with `delivered=NO` | 7.2 |
| item 3 | exact A27i-3d row (r5 common probe acceptance extended; `RELEASED` → `PENDING` → restored `RELEASED`) | 7.2 |
| item 4 | exact A27i-8b zero-or-one writer TRIP text | 7.2 |
| item 5 | A27i-5f/5g, A27i-6c, replay, A27i-8c-ok, A27i-8d-second kit corrections confirmed (exact); DIAG3 item 1 is a separate repository test fix | 9.1 |
| label | header/footer 3.7; r3.7 authority line; §9.1 r3.7 ruled | header, 9.1, footer |

---

## 0. Reconciliation decisions (read first; every conflict and how it was settled)

| # | Conflict | Settled as | Why (constraint kept) | Council? |
|---|---|---|---|---|
| R-1 | K-1 (reader reads DB/witness itself, protocol-2 world-readable files 0664/0644) vs K-2 (authenticated `SAFETY_STATUS` from writer) | **K-2** (Council O-1 AMEND). Files keep protocol-1 modes: DB `root:store_gid 0660`, witness `daemon:store_gid 0640`, sidecars `daemon:store_gid 0660`. | No world-readable DB/witness/sidecars (O-1). | no (ruled) |
| R-2 | Store dir mode: Council O-1 candidate traverse-only `01771`; F-093 review finding 1 says `01771` breaks the reader's `pin_directory` (O_RDONLY dir open needs `r`) and proposes `01775` | **`root:store_gid 01771`** for layout v2. | Review finding 1 is true only for K-1, where the reader pins the store. Under K-2 the reader NEVER opens the store: it only `stat()`s registered paths (ScopeGuard `security/scope_guard.py:300-332`, `KillSwitch.enforcement_report` style `os.stat(db)`), which needs search (`x`) only. The writer (`jarvis-state`) is in `store_gid` and gets `rwx` through the group, so its `O_RDONLY` pin works. `01775` would let every local user list the store; `01771` does not. Every finding constraint holds; the confidentiality cost of `01771` (any local user can `stat` a known name: size/mtime/owner) is disclosed. | ruled CQ-1 APPROVE (conditions in 7.2 A12/A17) |
| R-3 | B6 design: protocol 1, `--daemon-user jarvis`, helper pinned byte-identical, no `core/` change. F-093 design: protocol 2, `daemon_uid=jarvis-state`, `reader_uid=jarvis` | **One versioned layout** in `core/safety_binding.py` (protocol 1 = legacy/test/Windows layouts, unchanged; protocol 2 = every real host, R1 accounts). Enrollment emits protocol 2 only. Helper stays **byte-identical** (its file modes are the same in both protocols; it reaches the store only through `current.store()`, which becomes protocol-aware). The protocol-2 manifest bytes come from a new kernel function, not from the helper's `manifest_bytes` (`jarvis-safety-maintenance:48-53`, protocol 1 only, left untouched). B6 "no core change" is amended to "no core change outside WP-A". | One real-host enrollment ever, at protocol 2 (review C1 reconciliation 1); helper re-review avoided. | no (O-8 asked for exactly this) |
| R-4 | Writer authentication under socket activation: client `SO_PEERCRED` returns PID 1 / uid 0 (F-093 review finding 2); option (a) accept uid 0, option (b) drop socket activation; Council O-8 "Prove client authentication identifies the responding writer under actual socket activation" | **Keep socket activation.** Client authenticates **every reply** by kernel-attached `SCM_CREDENTIALS` (client sets `SO_PASSCRED` before `connect`): reply uid must equal manifest `daemon_uid`, gid must equal `store_gid`. Plus a check of `/run/jarvis-state` (root:root 0755) through a no-follow directory descriptor and of the socket entry relative to it (`jarvis-state:jarvis 0660`, `S_ISSOCK`) (3.2, CQ-2 text). `SO_PEERCRED` is used only server-side (on the accepted fd it names the real client). | Identifies the responding process, not the listener (option (a) would only authenticate "root made the listener"). An uncapable process cannot forge `SCM_CREDENTIALS` for another uid (kernel `scm_check_creds`; writer has an empty capability bounding set). **UNVERIFIED** on each target until proven there (A16 on the clone). | ruled CQ-2 AMEND (applied) |
| R-5 | `SWEEP_PASS` admitted from any `jarvis` peer (F-093 design) vs O-8 "bind SWEEP_PASS to an authorized sweep invocation that passed preflight; a same-UID peer calling the socket directly must be unable to publish a heartbeat; define HALT-during-pass refusal and heartbeat credit" | Writer admits `SWEEP_PASS` only if the peer process (identified by `SO_PEERPIDFD`, cross-checked with the request's `SCM_CREDENTIALS` pid) is uid `jarvis` **and** its cgroup is exactly `0::/system.slice/jarvis-reconciliation-sweep.service`; pidfd liveness by zero-timeout `poll()` (B-1; no signal probe); `kernel.yama.ptrace_scope` ≥ 1 required (S-7); at most one pass per peer process and per 150 s (writer monotonic clock); halt checked in fresh bounded children spawned by a single-threaded supervisor (S-1) before and after the pass; final latch + protected-HALT check and heartbeat commit ordered against TRIP; heartbeat written last. No `SO_PEERPIDFD` → `SWEEP_PASS` refused (no heartbeat; recovery stays fail-closed). | A `jarvis` process cannot enter a root-owned system-slice cgroup, start that unit (no sudo/polkit, Stage 2 gate) or, with YAMA ≥ 1, ptrace the sweep process. The sweep code in that unit is root-owned and sends only after `preflight(role="reconciliation_sweep")["go"]`. | ruled CQ-3 AMEND (applied, 3.2/3.8) |
| R-6 | B6 review F2 (prove HALT-absent refusal on the VM by running `prepare` before Stage 2 creates HALT) vs Council Q3 ("Use T4 with a hermetic fixture initialized without HALT. Keep the real flag asserted throughout the VM proof") | **Council Q3.** HALT-absent refusal is proven hermetically (D-T4) only. On VM clone A, HALT is created in Stage 2 before anything else and stays. Stage 2's `sudo -u jarvis rm -f /etc/jarvis/HALT` and Stage 5b's deletion-attempt loop become non-mutating `test -w` checks. | Ruled; stricter. VM HALT-absent refusal recorded **NOT RUN**. | no |
| R-7 | V9 (real GO + heartbeat): Council O-3 REJECT under Decision 47; Owner Decision 50 later grants ONE named disposable clone | V9 runs **only** on clone `jarvis-b6r1-v9-<yymmdd>` (clone B), created for V9 alone, deleted after. Clone A keeps HALT throughout. `RESTART_BLOCK` is **not** removed in V9 (Decision 50 names HALT only; preflight does not fail on `RESTART_BLOCK`, `core/bootstrap.py:355-358` only blocks on `verified`). | Decision 50 scope kept literally. | ruled CQ-4 APPROVE (conditions in 7.3; r3.0 text in row CQ-4 (r3.0)) |
| R-8 | Codex: O-4 "retain blocker unless a separately approved disabled mode"; Decision 49 approves it | Explicit `JARVIS_CODEX_BIN=disabled` (exact literal) → Codex-disabled mode (section 5.2). `JARVIS_SYSTEMCTL_BIN` keeps full binding, no disabled form. `security/exec_verify.py` becomes protected (WP-X marks it; WP-C lists it in lockstep). | Decision 49. | ruled CQ-5 AMEND (applied, 5.2) |
| R-9 | Ledger verbs: F-093 design exposes `LEDGER_BEGIN` (UPSERT resets rows, `core/idempotency.py:286-289`, review W6/finding 7) | No `LEDGER_BEGIN`. Verbs are exactly what MissionRunner calls: lookup (`mission_runner.py:1238`), resume_action (`:1242`), claim (`:1333`, code-default lease/attempts), complete (`:1426`), fail (`:1430`). Writer fixes `lease_seconds`/`max_attempts` to code defaults (`idempotency.py:349-350`). | Removes the non-monotone verb; carries today's semantics for the rest (disclosed: claim/complete keep today's re-claim behaviour). | no |
| R-10 | Audit `actor` is caller-chosen (review finding 6) | Writer stores `actor = "jarvis-peer:" + actor` for every `AUDIT_RECORD` and `"jarvis-peer:" + by` for `TRIP`. Nothing in production parses `actor` (checked: only `audit_log.py:216,435` write it). | Rows written by `jarvis` are attributable in the row itself; no audit_log.py change. The suffix stays the caller's claim, never evidence of operator identity or authorization; reports preserve the prefix. | ruled CQ-6 APPROVE |
| R-11 | Writer HALT latch is process-global (`core/safety.py:57,402-411`) | Writer never calls `KillSwitch.status()` in its own process. `SAFETY_STATUS` reads sources non-admissively (DB/witness/binding) and reports the writer's latch separately; `SWEEP_PASS` halt checks run `KillSwitch(...).status()` in a fresh bounded child spawned by the single-threaded status supervisor (3.10). `TRIP` runs `KillSwitch.trip()` in-process (latches the writer for life; desired). Readers treat a latched writer as a `FAIL_CLOSED` source. Release procedure restarts the writer after the authorized HALT release (O-8 dissent). | Latch behaviour preserved; fresh process after release. | no |
| R-12 | Default-name safety path S6 (`bootstrap.py:221-224`) | O-2a APPROVE: in R1 mode `<state>/jarvis_safety.db` + `.witness` + every sidecar replaces `<data>/...` as the registered default; plus a **new** blocker if any `<data>/jarvis_safety.db{,.witness,-wal,-shm,-journal}` exists (lstat, any type); enrollment refuses on both default names. Legacy mode registration unchanged. | Relocation, not exemption; presence check strengthens. | no (ruled) |
| R-13 | Exit code for unknown on-disk states in `prepare` (B6 design: foreign RESTART_BLOCK → exit 1) vs Council Q7 ("exit 4 for unknown or unsafe states") | Any state not in the exact tables → exit 4 (STOP). Exit 1 only for precondition refusals in recognized states. Both write nothing. | Council Q7. | no |
| R-14 (r2) | Protocol field caps and ASCII rule would block required writes (review B-2) | ASCII applies to wire bytes only; caps request 196608, `payload`/`result` 131072 canonical bytes, `reason`/`error` 16384; overflow refused pre-dispatch where the step has not run; post-dispatch OUTCOME/COMPLETE overflow uses a hash envelope (3.4a). | F-093 "do not prevent required DB writes". | **YES, CQ-12** (envelope) |
| R-15 (r2) | Base branch (review S-3) | `m1/host-pins` 45430f1 for every WP and the integration branch; linear stacking only (CQ-8). | Avoids unreviewed commits entering by merge. | ruled CQ-8 |
| R-16 (r2) | R1 selected by one env variable could split the audit log (review S-6) | `r1_required()` = `JARVIS_STATE` set **or** manifest protocol 2; protocol 2 without `JARVIS_STATE` → typed refusal at every client constructor; never a new unregistered `data/jarvis_audit.db`. | No unregistered writer. | no |
| R-17 (r3.0) | cp0708 interlock under layout v2 (r2: the draft pinned `/srv/jarvis/data` as a 1770 store, was incompatible with layout v2 and stayed uninstalled; review S-8, BF-e). Redesign authorized by Owner Decision 58 | Decision 58 authorizes the protocol‑2 interlock redesign. G5 guards `jarvis-platform.service` only. A root-owned admission record stays unresolved until matching systemd clean-exit evidence and the daemon marker are accepted. On an admitted abnormal or unresolved outcome, attempt root HALT, root `RESTART_BLOCK`, authenticated writer TRIP from the manifest reader, then alert. Direct DB/witness fallback and quarantine are removed. Stage 9i installs after enrollment under both flags. Stage 12 requires uninstall before offline `verify`. Q‑12 and Q‑6 require recorded owner decisions. Acceptance requires reviewed code and kit, A27i and V9‑3-interlock PASS, and separate target and arming authorization. | Not weakened; installed after enrollment with both flags held; enrollment code, C8(d) checks and HELPER/KERNEL pins unchanged. Decision 59: Q-12 `Restart=no` while installed, Q-6 per the Council recommendation. | ruled `COUNCIL-b6r1-interlock-v2-r1` (AMEND; G5 ruled; Q-12/Q-6 decided by Decision 59) |
| CQ-4 (r3.0) | V9 conditions once the interlock exists (r2 CQ-4 condition "interlock enforcement UNVERIFIED") | V9 conditions: named clone and authorization recorded, `RESTART_BLOCK` unchanged, fresh writer authenticated with `writer_latched=false`, and HALT reasserted on completion or failure. Production-unit restart-block enforcement remains UNVERIFIED until V9‑3-interlock PASS on the reviewed candidate. | Decision 50 scope kept literally (HALT only, named clone only). | ruled `COUNCIL-b6r1-interlock-v2-r1` Condition 7 |
| S-8/BF-e (r3.0) | enrollment vs an installed interlock, and ownership of the redesigned interlock | C8 continues to require interlock absence during enrollment. WP‑D retains enrollment and its C8 tests. WP‑I owns the reviewed protocol‑2 helpers, drop-in, alert unit, marker integration, runbook, and VM kit. Replace the historical D‑T27 incompatibility test for the redesigned helper with protocol‑2 acceptance and protocol‑1 refusal controls. Retain the C8 installed-artifact refusal controls and update the reviewed death-check LF hash. The enrollment, maintenance and kernel hash pins are unchanged. | Option U: enrollment refusal and pins unchanged; the interlock is installed only after enrollment. | ruled `COUNCIL-b6r1-interlock-v2-r1` Conditions 5, 7 |

---

## 1. Final architecture (one page)

### 1.1 Accounts and groups

| Name | Kind | Members | Purpose |
|---|---|---|---|
| `jarvis` | system user, nologin, locked, no sudo, no linger; home `/home/jarvis` (unchanged) | primary group `jarvis`; supplementary **exactly** `jarvis-stateread` | daemon, sweep, every tool, Night Shift children. B6 **reader** (`reader_uid`). |
| `jarvis-state` | system user, nologin, locked, no sudo, no linger, home `/nonexistent`, no home created | primary group `jarvis-state`; **no** supplementary groups | the state writer only. B6 **daemon** (`daemon_uid`); its primary gid is `store_gid`. |
| group `jarvis-state` | private group | **no** members (`gr_mem == []`), no other account with this primary gid | `store_gid` |
| group `jarvis-stateread` | group | exactly `[jarvis]` | traverse of `/srv/jarvis/state` |
| group `jarvis` | private group | no members | socket group (connect permission) |

### 1.2 Paths (owner:group mode). Layout version = manifest `protocol_version` 2.

| Path | Owner:group mode | Writer | Readers |
|---|---|---|---|
| `/`, `/etc`, `/srv`, `/srv/jarvis` | root:root 0755, no ACL, on `/` mount | operator | all |
| `/etc/jarvis` | root:root 0755 | operator / root CLIs | all |
| `/etc/jarvis/HALT` | root:root 0644 nlink 1 | **operator only** (+ root `jarvis-verify-stopped` / tripwire may only CREATE it) | everyone; reader checks it locally |
| `/etc/jarvis/safety-manifest.json` | root:root 0644, ≤4096 B, canonical, protocol 2 (9 fields) | `jarvis-safety-enroll prepare` | all |
| `/etc/jarvis/RESTART_BLOCK`, `INSTALLED` | root:root 0644 nlink 1 | enroll (helper `assert_flag`/`record_intent`) | all |
| `/etc/jarvis/jarvis.env` | root:root 0644 | operator | units |
| `/srv/jarvis/safety` | **root:jarvis-state 01771** | (dir) | writer `rwx` via group; others (`jarvis`) `--x` |
| `/srv/jarvis/safety/jarvis_safety.db` | root:jarvis-state 0660 nlink 1 | created empty by root (enroll), content by `jarvis-state` (enroll children, writer) | writer only |
| `...db-wal`, `...db-shm` | jarvis-state:jarvis-state 0660 | SQLite in a `jarvis-state` process | writer only |
| `...db-journal` | must not exist | - | - |
| `...db.witness` | jarvis-state:jarvis-state 0640, ≤256 B | enroll child, writer (`trip`) | writer only |
| `/srv/jarvis/state` | **jarvis-state:jarvis-stateread 0710** | (dir) | `jarvis` traverse only |
| `/srv/jarvis/state/jarvis_audit.db` (+`-wal -shm`, `.checkpoint`, `.checkpoint.lock`), `jarvis_autonomy.db`, `jarvis_intent.db`, `jarvis_recovery_guard.db`, `<RECOVERY_CLAIM_STATE_FILENAME>`, `<RECOVERY_AUTHORIZER_STATE_FILENAME>`, `f108_*` | jarvis-state:jarvis-state 0600 (UMask 0077) | writer only | writer only |
| `/srv/jarvis/state/jarvis_safety.db{,.witness,-wal,-shm,-journal}` | must not exist (registered default name, R-12) | nobody | - |
| `/srv/jarvis/data` | jarvis:jarvis 0750 | daemon (non-protected platform DBs, `daemon_state.json`, `api_token`, objection log) | daemon |
| `/srv/jarvis/data/jarvis_safety.db{...}` | must not exist (R1 blocker, R-12) | - | - |
| `/srv/jarvis/app` (+ workspace `jarvis:jarvis 0750`) | root-owned, go-w (Stage 3) | operator | all |
| `/run/jarvis-state` | root:root 0755 (systemd `DirectoryMode=0755`) | systemd | all |
| `/run/jarvis-state/control.sock`, `state.sock` | jarvis-state:jarvis 0660, `SOCK_SEQPACKET` | systemd (listen), writer (accept) | `jarvis` (connect by DAC) |
| `/srv/jarvis/backups-protected` | root:root 0700 | root (Stage 12) | root |
| `/var/lib/jarvis-interlock` (r3.0; legacy from r3.4, see below) | root:root 0700, real non-symlink directory (F-A18) | root interlock helpers only: admission, post-stop and incident records (Condition 2) | root |
| `/var/lib/jarvis-clean-exit` (r3.0; must be absent from r3.4, see below) | jarvis:jarvis 0700 (Stage 9i); marker reader-owned 0600 | the daemon's clean-exit marker only: non-safety state (Condition 2); claimed by root `--post-stop` | root |

**r3.4 interlock layout (`COUNCIL-b6r1-interlock-v2-r6` §1, exact table; it supersedes the two r3.0 interlock rows above
for the live interlock; the legacy-directory rule is the r6 text quoted in §6 WP-I):**

| Path | Custody | Purpose |
|---|---|---|
| `/var/lib/jarvis-interlock-v2` | `root:root 0755` | Shared parent with exactly the two children below |
| `/var/lib/jarvis-interlock-v2/records` | `root:root 0700` | `last-invocation`, incident records, locks, and claimed evidence |
| `/var/lib/jarvis-interlock-v2/clean-exit` | `jarvis:jarvis 0700` | Daemon marker directory. `marker` remains reader-owned `0600` |
| `/var/lib/jarvis-interlock-archive` | `root:root 0700` | Stage 12 evidence archive |

Manifest protocol 2 fields, in this exact order: `protocol_version`(=2), `installation_id`, `db`, `witness`, `halt`,
`daemon_uid`(=jarvis-state uid), `store_gid`(=jarvis-state gid), `reader_uid`(=jarvis uid), `mount_policy`
(=`same-as-root-or-identity-self-bind`). Witness record and DB enrollment row stay protocol 1 (`WITNESS_FIELDS`,
`ENROLLMENT_SCHEMA` `protocol_version = 1`, `core/safety.py:44`, `core/safety_binding.py:468`): their format does not change.

### 1.3 Who writes and reads what

- Only `jarvis-state` processes open protected SQLite stores: the writer service (runtime) and the forked children of
  the root `jarvis-safety-enroll` (enrollment), plus operator `runuser -u jarvis-state` maintenance under HALT.
- `jarvis` processes never open a protected store. They reach every protected write and read through the closed verb
  set over `/run/jarvis-state/*.sock` (section 3).
- Root writes `/etc/jarvis/*` (operator, enroll), the empty safety DB file (enroll), backups (Stage 12).

### 1.4 How a `jarvis` process gets safety status (K-2)

`core/safety_reader.SafetyReader.status()` (replaces `KillSwitch` in every `jarvis` process in R1 mode):
1. process latch (shared `core.safety` latch);
2. local binding: `load_binding()` (anchor is world-readable), protocol must be 2, `_check_overrides` (`safety.py:339-345`
   semantics), `require_reader()` (resuid = `reader_uid`, `store_gid` not in resgid or supplementary groups, CapEff/CapPrm/CapAmb = 0);
3. `SAFETY_STATUS` over `control.sock` with a fresh 16-byte nonce; reply accepted only if: `SCM_CREDENTIALS` uid =
   `daemon_uid` and gid = `store_gid`; nonce echoed; reply within 2.0 s (monotonic); `installation_id` and
   `manifest_sha256` equal the reader's own `load_binding()` values; `protocol == 2`;
4. composes halt sources from the reply exactly like `KillSwitch.status()` (`safety.py:356-405`): DB TRIPPED → `database`;
   witness TRIPPED → `witness`; phase ≠ ACTIVE, DB/witness unavailable, epochs differ, writer binding unverified, writer
   latched, writer unreachable/unauthenticated/stale → `fail_closed`;
5. **HALT checked locally last**: `pin_directory(ANCHOR)` + `verified_flag(HALT)` (`safety.py:392-401` semantics), then
   re-check the binding is unchanged; any source → latch.

**Normative (r2, review S-9, Council CQ-1):** `SafetyReader` does not subclass `KillSwitch` and never calls
`SafetyBinding.store()`, `pin_directory` on the store path, `safety._read_db`, `SafetyBinding.read_witness`,
`SafetyBinding.db_inventory`, or `KillSwitch.status`, `KillSwitch.binding_report`, `KillSwitch.trip`,
`KillSwitch.enforcement_report`. Its only filesystem access to the store is `os.stat` and `binding.writable` of the
registered names (search permission only on `01771`). Tested by C-T29.

### 1.5 How HALT is checked locally

Every reader and the writer's status child pin `/etc/jarvis` with `SAME_AS_ROOT` and use `verified_flag`
(`safety_binding.py:493-501`): root:root 0644 nlink 1 regular or absent; anything else is `fail_closed`. Units keep the
`ExecStartPre` HALT refusal (`RUNBOOK:916`, `:1100`). The writer unit has **no** HALT `ExecStartPre` (it must serve
`SAFETY_STATUS` and `TRIP` while halted).

---

## 2. Complete production state-writer inventory (verified at 2be407b)

Protected state = everything registered by `security/protected_state_registry.py:156-251` + `audit_checkpoint_paths`
+ audit/autonomy DBs (`bootstrap.py:248-253`) + bound safety paths. "R1 route" is what the code must do in R1 mode.

| # | Writer / opener (file:line) | Store | Today | R1 route |
|---|---|---|---|---|
| W1 | MissionRunner audit rows `core/mission_runner.py:1380,1383,1462,1483,1714,1768,1795` (via `rt.audit`) | audit DB + checkpoint | `AuditLog._append` | `RemoteAuditLog.record_*` → `AUDIT_RECORD` |
| W2 | Daemon lifecycle rows `jarvis_platform/daemon/daemon.py:110-117`; also (r2, N-11) `jarvis_platform/api/server.py:415,725`, `jarvis_platform/budget/hook.py:103`, `jarvis_platform/daemon/procs.py:513` (all `audit.record_authorization` on `rt.audit`) | audit | `rt.audit.record_authorization` | same object → `AUDIT_RECORD` (covered by C-T11/C-T24). Note: HaltWatcher polls `rt.kill_switch.status()` about once a second per process (`procs.py:502`) → one `SAFETY_STATUS` per poll; never rate-limited (3.5) |
| W3 | Intake rows `jarvis_platform/daemon/intake.py:158`, opener `:251-254` (`AuditLog(db_path=...)` by path) | audit | direct open | `_open_audit()` returns `core.state_client.open_audit()` in R1 → `AUDIT_RECORD` |
| W4 | Audit schema/WAL init `core/bootstrap.py:270`; `AuditLog.__init__` | audit | direct | writer only; client never constructs `AuditLog` in R1 |
| W5 | `verify_chain()` (opens `.checkpoint.lock` `"a+b"`, `audit_log.py:346-355,569-573`) from `bootstrap.py:290,426`, `morning.py:181-208`, `sim/scenarios.py:779-783` | audit lock | direct | `AUDIT_VERIFY` (morning report: `open_audit()`; sim: legacy only) |
| W6 | Audit reads `jarvis_platform/api/server.py:497-503`, `jarvis_platform/report/morning.py:165-178` (`audit.conn`) | audit | raw SQL | `AUDIT_READ_RECENT`, `AUDIT_READ_BY_CORRELATION` |
| W7 | Autonomy schema init `bootstrap.py:269` | autonomy | direct | writer only |
| W8 | Autonomy lowering `jarvis_platform/api/server.py:533` (`set_level(..., operator=False)`) | autonomy | direct | `AUTONOMY_LOWER` |
| W9 | Autonomy operator raise `jarvis_platform/sim/harness.py:202`, `capabilities/demo_harness.py:190`, `capabilities/memory_documents_integration_harness.py:89` | autonomy | direct | R1: refused (`StateWriterRefused("operator raise not available over the state socket")`); dev/sim are legacy-mode only |
| W10 | Ledger opens `core/route_entrypoint.py:527`, `core/mission_runner.py:698`, `jarvis_platform/__main__.py:138`, `jarvis_platform/sim/harness.py:209`, `capabilities/demo_harness.py:196`, `capabilities/memory_documents_integration_harness.py:102` | `jarvis_intent.db` | `IdempotencyLedger(ledger_path(rt))` | all production sites call `rt.ledger_factory()` → `RemoteIdempotencyLedger` in R1 (verbs `LEDGER_*`); capability harnesses/sim: R1 → typed refusal |
| W11 | Recovery reservation store `core/mission_runner.py:1658-1660`, `infrastructure/guards.py:334,341` | `jarvis_recovery_guard.db` | direct | R1: recovery steps refused before any guard is built (`route_entrypoint.py:499` branch) with `RECOVERY_NOT_AVAILABLE_IN_R1` |
| W12 | Recovery claims `core/route_entrypoint.py:367-374`, `infrastructure/persistent_guards.py:261,269` | claims store | direct | same refusal |
| W13 | Recovery authorizer `core/route_entrypoint.py:400-402` | authorizer store | direct | same refusal |
| W14 | Sweep `core/reconciliation_sweep.py:140-170` (claims, reservations, failure counts, heartbeat) | claims, reservations | direct | `SWEEP_PASS` (writer does the pass; R-5) |
| W15 | Safety trip `core/safety.py:238-316` via `jarvis_platform/api/server.py:377` (`rt.kill_switch.trip`) | safety DB + witness | KillSwitch as daemon | `SafetyReader.trip` → latch locally → `TRIP` → confirm by `SAFETY_STATUS` |
| W16 | `KillSwitch()` built in `jarvis` processes: `core/bootstrap.py:214`, `jarvis_platform/daemon/intake.py:240`, `jarvis_platform/tools/computer.py:274` (note: `computer.py:274` always passes a `<data>` db override, which already latches on any B6 host; pre-existing defect) | reads safety | KillSwitch | all three call `core.safety_reader.switch_for_environment()` (SafetyReader in R1, KillSwitch in legacy); `computer.py` passes only explicit env overrides |
| W17 | F-108 stores `core/f108_supervision.py:267-307`, `core/f108_launcher.py:96,104,108` | f108 store/secrets, ledger, audit | direct | R1: typed refusal `F108_NOT_AVAILABLE_IN_R1` before any open (Decision 42 freeze) |
| W18 | `core/continuous_cycle.py:280` (A5, frozen Decision 42) | via `run_one_step` + UNRESOLVED decision/campaign stores | - | unchanged code; through `run_one_step` it gets R1 ledger; its own unregistered stores are out of scope (disclosed) |
| W19 | B6 enrollment `deploy/cp0708/jarvis-safety-enroll` (new) | manifest, flags, safety DB, witness | - | root + `jarvis-state` children (section 4) |
| W20 | Operator maintenance (Stage 12 backup/restore, autonomy raise, HALT) | all | root / `jarvis` today | root, or `runuser -u jarvis-state` under HALT (section 8) |
| W21 (r3.0) | cp0708 interlock v2 on `jarvis-platform.service` (G5): `deploy/cp0708/jarvis-restart-block-check`, `deploy/cp0708/jarvis-death-check` (start admission, `--post-stop`, incident path), drop-in `deploy/cp0708/10-cp0708-interlock.conf`, `deploy/cp0708/jarvis-halt-alert@.service`; daemon clean-exit marker | HALT, `RESTART_BLOCK`, root admission and incident records; marker (non-safety); safety DB/witness only through the writer's `TRIP` | root (flags, records); manifest reader `jarvis` via the writer (`TRIP`); daemon (marker) | cp0708 interlock v2, `jarvis-platform.service` only. Root owns HALT, `RESTART_BLOCK`, admission records and incident records. The daemon supplies only a non-safety clean-exit marker. The manifest reader requests TRIP through the authenticated state writer, the sole runtime writer of the protected DB and witness. A27i proves the component cases. V9‑3-interlock proves production-unit restart-block refusal on the disposable target. Record target deployment enforcement separately. |
| W22 (r2) | Legacy-mode clients on an R1 host (review S-6): a `jarvis` process started without `JARVIS_STATE` (e.g. `sudo -u jarvis python -m jarvis_platform cancel 7`, sudo resets the environment) → intake `_open_audit` (`intake.py:251-254`) would build `AuditLog(<data>/jarvis_audit.db)` and write rows (`intake.py:193`) outside the authoritative chain | audit | direct | `core.state_client.r1_required()` (6 WP-C) returns True when `JARVIS_STATE` is set **or** the manifest is protocol 2; then a missing `JARVIS_STATE` is a typed refusal (`R1_STATE_MISSING`) at every client constructor site (Runtime, intake `_open_audit`, morning report, `jarvis_platform/__main__`, `ledger_factory`, `switch_for_environment`); no new unregistered `data/jarvis_audit.db` is ever created |

Not protected state (unchanged, stay in `data`): `platform_memory.db`, `platform_queue.db`, `platform_reflection.db`,
`platform_missions.db`, `platform_budget.db`, `platform_schedule.db`, `world_state.json`, `daemon_state.json`, cooldown
file, `api_token` (`jarvis_platform/__main__.py:130-148`, `daemon.py:79-82`).

**Objection log (Council CQ-9, exact text):** Keep `objection_log_checkpoint` classified UNRESOLVED and record its
production binding at `$JARVIS_DATA/objections`. Its database, checkpoint, lock and pending records remain outside the
R1 writer and outside the protected-state claim. Disclose that processes running as `jarvis` can alter this evidence.
Carry its classification and protection decision forward under F-002. Any use of this log as a gate or trusted audit
source requires prior review. (Binding: `jarvis_platform/__main__.py:57-59,81`; stale rationale at
`protected_state_registry.py:192-204`. WP-C updates only that rationale text to record the binding; classification stays
UNRESOLVED.) `core/coordinator.py:452` and `core/decision_ledger.py` stay UNRESOLVED.

Grep gate (WP-C C-T24): in non-test code under `core/ security/ infrastructure/ jarvis_platform/ capabilities/`, every
occurrence of `AuditLog(`, `AutonomyDial(`, `IdempotencyLedger(`, `KillSwitch(`, `RecoveryReservationStore(`,
`_open_campaign_state_with_retry(`, `PersistentRecoveryGuard(`, `.conn` on an audit object, `ReadOnlyAuditLog(` must be
in an explicit allowlist (file, line-anchored function name, reason, and whether R1 reaches it). New hits fail the test.

---

## 3. State-writer protocol v1 (normative)

### 3.1 Transport

- Two listeners from one socket unit (`Accept=no`), both `SOCK_SEQPACKET`, `SocketUser=jarvis-state`,
  `SocketGroup=jarvis`, `SocketMode=0660`, `DirectoryMode=0755`, `PassCredentials=yes`, `Backlog=64`:
  `control.sock` (verbs `PING`, `SAFETY_STATUS`, `TRIP`) and `state.sock` (all other verbs + `PING`). A verb sent to
  the wrong socket → `ERR_WRONG_SOCKET`, no effect.
- Writer: one process, two threads. Control thread: non-blocking selector over the listener and ≤64 accepted
  connections; a connection that has not delivered a complete request within 1.0 s is closed; at 64 open connections
  the oldest idle one is closed before accepting; `TRIP` is handled the moment its frame is read. State thread: one
  connection at a time, per-request deadline 10 s (`SWEEP_PASS`: 300 s); a peer silent for 5 s is closed.
- One message = one request or reply. Request cap **196608 bytes** (r2, B-2), reply cap **196608 bytes**. Both sides
  read with `recvmsg(cap + 1, CMSG_SPACE(ucred))` and refuse on `len > cap` or `MSG_TRUNC`/`MSG_CTRUNC`; empty message =
  EOF. Both sides set `SO_SNDBUF`/`SO_RCVBUF` ≥ 2 × cap and verify with `getsockopt` (UNVERIFIED: default `wmem_max`
  is large enough for one 196608-byte SEQPACKET record; proven in B-T3).
- One request per connection on `control.sock`; up to 64 sequential requests per connection on `state.sock`.
- `MaxConnections=` (NTI E5) does not apply with `Accept=no`; the in-process limit of 64 open `control.sock`
  connections with oldest-idle eviction, plus the per-peer rate limits of 3.5, is the substitute (N-10).

### 3.2 Peer authentication (both directions, under socket activation)

Server (writer), per accepted connection and per request:
1. `SO_PEERCRED` on the accepted fd: uid must equal manifest `reader_uid` (`jarvis`); anything else → close, no reply
   body beyond `ERR_PEER`. uid 0 is refused (root tools use `runuser -u jarvis`; Night Shift script already does).
2. `SO_PASSCRED` set on the accepted fd before the first `recvmsg`; every request must carry `SCM_CREDENTIALS` whose uid
   equals the `SO_PEERCRED` uid; missing creds → `ERR_PEER` (catches an fd passed to another uid).
3. `SWEEP_PASS` only. **Council CQ-3, exact text:**
   > Keep the socket-derived peer pidfd open through admission. Match its live PID to the per-message credentials.
   > Check pidfd liveness by nonblocking poll before and after reading the exact cgroup, and confirm the pidfd still
   > identifies the same PID. Refuse on exit, mismatch, unreadable cgroup or unavailable pidfd support. Keep the writer
   > capability set empty. Admit one pass per process and space accepted passes at least 150 seconds apart on the
   > writer's monotonic clock.

   Implementation, in this order (review B-1; no signal probe: `kill_ok_by_cred()` refuses signal 0 across uids without
   `CAP_KILL`, so `pidfd_send_signal(pidfd, 0)` would always fail): (a) `pidfd = getsockopt(SOL_SOCKET, SO_PEERPIDFD=77)`
   on the accepted fd (`ENOPROTOOPT`/`EINVAL` → refuse); (b) `pid1` = `Pid:` from `/proc/self/fdinfo/<pidfd>`; require
   `pid1 > 0` and `pid1 ==` the request's `SCM_CREDENTIALS` pid; (c) `select.poll()` on the pidfd with `POLLIN`, timeout
   0: any `POLLIN`/`POLLHUP`/`POLLERR`/`POLLNVAL` → refuse (process exited; non-child pidfd polling works since Linux
   5.3, needs no permission); (d) read `/proc/<pid1>/cgroup`; require exactly the single line
   `0::/system.slice/jarvis-reconciliation-sweep.service`; unreadable → refuse; (e) poll again as (c); (f) re-read
   `Pid:` from fdinfo; require it equals `pid1` and is not `-1`; (g) `/proc/sys/kernel/yama/ptrace_scope` must read an
   integer ≥ 1 (review S-7; missing file → refuse); (h) keep the pidfd open until the reply is sent; one accepted pass
   ("accepted" = passed admission (a)-(g), whatever the later outcome)
   per pidfd identity (pid1 + `starttime` field 22 of `/proc/<pid1>/stat` read between (d) and (e)) and none if the last
   accepted pass began < 150 s ago on `time.monotonic()`. Any failure → `ERR_SWEEP_PEER` (or `ERR_SWEEP_RATE` for (h)),
   no effect. No AppArmor `signal (send)` rule is needed. **UNVERIFIED** on each target until proven (WSL2 kernel).

Client (`jarvis`). **Council CQ-2, exact text:**
> Pin and verify `/run/jarvis-state` through a no-follow directory descriptor. Require `root:root 0755`. Check the
> socket entry relative to that descriptor without following symlinks and require a socket owned by
> `jarvis-state:jarvis` with mode `0660`. Set `SO_PASSCRED` before connecting. Require one complete kernel-validated
> `SCM_CREDENTIALS` record per reply with the manifest writer UID and store GID. Refuse missing, duplicate, malformed,
> truncated or mismatched credentials. Preserve request correlation and status freshness checks. A16 must show reply
> credentials matching the active writer's `MainPID` under real systemd socket activation. C-T9 must cover refusal of
> an impostor. Record authentication as UNVERIFIED on each target until proven there.

Implementation: `fd = os.open("/run/jarvis-state", O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC)` (and `/run` checked the
same way: root-owned, not g/o-writable); `fstat(fd)` = directory, uid 0, gid 0, mode 0755; `os.stat(name, dir_fd=fd,
follow_symlinks=False)` = `S_ISSOCK`, uid `daemon_uid`, gid of group `jarvis`, mode 0660; connect to
`/proc/self/fd/<fd>/<name>` is **not** used (path length and procfs semantics); instead connect to the absolute path
and then re-`fstat` the directory fd and re-`stat` the entry, requiring identical `(st_dev, st_ino)` before and after
connect (root-only replacement window; the per-reply credentials are authoritative). Every reply: exactly one
`SOL_SOCKET/SCM_CREDENTIALS` cmsg of `struct ucred` size, uid = `daemon_uid`, gid = `store_gid`; zero, two or more,
short, or `MSG_CTRUNC` → `StateWriterUnauthenticated` (treated as unavailable: fail closed); request `id` echo and
(`SAFETY_STATUS`) nonce/2.0 s freshness checks as 3.6.

### 3.3 Framing

Request (canonical JSON, `core.safety_binding.canonical`, keys exactly and in this order):
`{"v":1,"id":"<32 lowercase hex, random>","verb":"<VERB>","args":{...}}`.
Reply: `{"v":1,"id":"<echo>","ok":true|false,"result":<object or null>,"error":"<CODE>"|null}`.
Unknown/extra/missing key, non-canonical bytes, wrong types, non-ASCII **wire bytes** → `ERR_MALFORMED`, no effect. The
writer keeps the last 4096 request ids of this boot and refuses a repeat with `ERR_REPLAY` (no effect). **ASCII applies
to the wire bytes only** (canonical encoding uses `ensure_ascii=True`, `safety_binding.py:49-50`); decoded strings may
hold any Unicode code point except NUL in identifier fields and lone surrogates anywhere (review B-2). Strings are
length-capped per field (below, counted in decoded characters unless stated as bytes). `payload`/`result` nesting depth
≤ 32; envelope depth ≤ 6.
(r2.3, Council trip/sweep-role Q1, exact text:) The two string values in an otherwise valid, canonical `TRIP` request may contain escaped lone surrogates and `by` may contain an escaped NUL. The writer normalizes those values under §3.4a.

### 3.4 Closed verb set (no verb arms, resets, raises, deletes, rewrites, clears, or sets a time)

| Verb | Socket | Args (exact) | Effect (owner side) | Reply `result` |
|---|---|---|---|---|
| `PING` | both | `{}` | none | `{"writer_pid":int,"boot_id":str}` |
| `SAFETY_STATUS` | control | `{"nonce":"<32 hex>"}` | non-admissive read (3.6) | 3.6 fields |
| `TRIP` | control | `{"reason":str,"by":str}` in this order. Normalize under §3.4a to at most 500 and 100 characters respectively. | `KillSwitch(_defer_status=True).trip(normalized_reason, by="jarvis-peer:"+normalized_by)` in the writer | `{"code","correlation_id","installation_id","witness":{outcome,stage,epoch,error},"database":{...}}`. `TripPersistenceError` → `ok:true` with its result. The client confirms under §3.7. |
| `AUDIT_RECORD` | state | `{"phase":"INTENT","correlation_id","actor","tool","payload"}` / `{"phase":"AUTHORIZATION","correlation_id","decision","reason","risk_tier","actor"}` / `{"phase":"APPROVAL","correlation_id","decision","reason","actor"}` / `{"phase":"OUTCOME","correlation_id","result","error","actor"}` (keys exact per phase) | `AuditLog.record_<phase>(..., actor="jarvis-peer:"+actor)` | `{"row_hash":str}` |
| `AUDIT_VERIFY` | state | `{}` | `AuditLog.verify_chain()` | the dict |
| `AUDIT_READ_RECENT` | state | `{"limit":1..200}` | `SELECT seq, correlation_id, phase, actor, tool, decision, reason, risk_tier, recorded_at ... ORDER BY seq DESC LIMIT ?` (`server.py:499` columns). (r2.4, REVIEW-B2 L5 text:) read-side budgeting as `AUDIT_READ_BY_CORRELATION`: a `reason` longer than 4096 characters is replaced **in the reply only** by `{"reason_truncated":true,"bytes":n,"sha256":<64-hex of the stored UTF-8 text>}`. If the reply would exceed 196608 bytes, rows are dropped from the end (oldest first, since the order is `seq DESC`) and `"rows_truncated": true` is set. Stored rows are never modified. WP-C (morning report, API view) must accept an object-valued `reason` and the new key (C-T18) | `{"rows":[...],"rows_truncated":bool}` |
| `AUDIT_RECORD_OUTCOME_OVERSIZE` (r2.1, CQ-12) | state | `{"correlation_id","bytes":int>131072,"sha256":"<64 lowercase hex>","error":str|null,"actor"}` | `AuditLog.record_outcome(correlation_id, result={"oversize_result": True, "bytes": n, "sha256": digest}, error=error, actor="jarvis-peer-oversize:"+actor)`; the distinct writer-set actor prefix `jarvis-peer-oversize:` (never produced by ordinary `AUDIT_RECORD`, which always prefixes `jarvis-peer:`) makes the overflow form distinguishable in storage and reports from ordinary output carrying the same keys | `{"row_hash":str}` |
| `AUDIT_READ_BY_CORRELATION` | state | `{"ids":[exactly 1 id]}` (r2.1, F-4: the client requests one id per call and skips a failed id, as `morning.py:170-176` does today) | per id: `seq, phase, actor, tool, decision, reason, risk_tier, payload_json` (`morning.py:169` columns); **read-side budgeting**: any `payload_json` longer than 32768 bytes is replaced **in the reply only** by `{"payload_truncated":true,"bytes":n,"sha256":<full 64-hex SHA-256 of the stored text>}`, `reason` longer than 4096 chars likewise `{"reason_truncated":...}`; if the reply would still exceed 196608 bytes, rows are dropped from the end and `"rows_truncated": true` is set. Stored rows are never modified | `{"rows":{id:[...]},"rows_truncated":bool}` |
| `AUTONOMY_CURRENT` | state | `{}` | `AutonomyDial.current()` | `{"level":name}` |
| `AUTONOMY_LOWER` | state | `{"level":name,"by":str≤100}` | `set_level(level, by="jarvis-peer:"+by, operator=False)` (a raise is refused by `autonomy.py:116-121`) | `{"level":name}` or `ERR_AUTONOMY_RAISE` |
| `LEDGER_LOOKUP` | state | `{"mission_id","step_id","payload"}` | `lookup` | `IntentRecord` or null |
| `LEDGER_RESUME_ACTION` | state | `{"mission_id","step_id","payload","side_effect_free":bool,"has_verifier":bool}` | `resume_action` (default `max_attempts`) | `{"action":name}` |
| `LEDGER_CLAIM` | state | `{"mission_id","step_id","payload","side_effect_free":bool,"has_verifier":bool,"correlation_id"}` | `claim` with code-default `lease_seconds`, `max_attempts` | `ClaimResult` |
| `LEDGER_COMPLETE` | state | `{"key","result","lease_token":str|null}` | `complete` | `{"outcome":name}` |
| `LEDGER_COMPLETE_OVERSIZE` (r2.1, CQ-12) | state | `{"key","result_fingerprint":"<32 lowercase hex>","bytes":int>131072,"lease_token":str|null}` | writer helper `_complete_with_fingerprint(ledger, key, fp, lease_token)` executes **exactly** the atomic `UPDATE ... SET state=?, finished_at=?, result_hash=? WHERE intent_key=? AND (side_effect_free = 1 OR lease_token IS ?)` of `IdempotencyLedger.complete` (`idempotency.py:325-330`) on the ledger's own connection with `result_hash = fp`, and maps rowcount to `LeaseOutcome` the same way (`:330`); `core/idempotency.py` unchanged; B-T30 pins the statement text and stale-lease behaviour against `complete()` | `{"outcome":name}` |
| `LEDGER_FAIL` | state | `{"key","lease_token":str|null}` | `fail` | `{"outcome":name}` |
| `SWEEP_PASS` | state | `{"role":"reconciliation_sweep","preflight_go":true,"report_sha256":"<64 hex>"}` | 3.8 | `{"swept":bool,"results":{...},"persistent_failures":[...],"heartbeat_at":float|null,"refused":code|null}` |

Field caps (r2, B-2): `correlation_id`, `lease_token` ≤ 128 chars `[0-9A-Za-z_:.-]` (code-generated); `mission_id`,
`step_id` ≤ 1024 chars, `key` ≤ 2100 chars (no NUL, no lone surrogate); `actor`/`by` ≤ 256; `tool` ≤ 1024; `decision`
≤ 64; `reason`/`error` ≤ **16384**; `payload`/`result` any JSON value whose canonical encoding is ≤ **131072 bytes**;
`risk_tier` int 0..3 or null; whole request ≤ 196608 bytes. Any other verb name → `ERR_UNKNOWN_VERB`. Actor prefixing
is applied server-side to every R1 writer audit actor and trip `updated_by` (CQ-6); reports (`AUDIT_READ_*`, morning
report, API view) return the stored prefixed value unchanged.
(r2.3, Council Q1, exact text:) For `TRIP`, §3.4a defines the effective `reason` and `by` limits and how they are applied.

### 3.4a Size overflow rule (r2, review B-2)

(r2.3: opening paragraph replaced verbatim per Council `COUNCIL-b6r1-trip-sweeprole-r1-RULING.md` Q1.)

The client measures every request before sending (`len(canonical(request))` and per-field limits). The writer independently enforces the 196608-byte request cap and refuses overflow with `ERR_TOO_LARGE` and no effect. The writer also independently enforces per-field validation. For every verb except `TRIP`, field overflow is refused with `ERR_TOO_LARGE` and invalid field content with `ERR_MALFORMED`.

For `TRIP` only, after the local latch in §3.7, the client normalizes `reason` and `by` before encoding. The writer independently applies the same normalization to both strings after validating the original frame, peer, socket, request ID, replay status, exact ordered keys and string types. Convert valid surrogate pairs to their Unicode scalar and replace each unpaired surrogate with U+FFFD. Replace NUL in `by` with U+FFFD. Preserve NUL in `reason`. After replacement, if a field exceeds its limit, retain the first `limit - len("…[truncated]")` Unicode characters and append `…[truncated]`. The limits are 500 characters for `reason` and 100 for `by`, including the suffix and before the writer adds `jarvis-peer:`. Apply normalization only to the two field values and never use it to repair the wire frame. Once admitted, the writer calls `KillSwitch.trip` even when either field required replacement or truncation. Use §3.7 for persistence confirmation and failure reporting.
- **Pre-dispatch** (the step has not run): an overflow in `AUDIT_RECORD` phases INTENT, AUTHORIZATION, APPROVAL, or in
  `LEDGER_LOOKUP`, `LEDGER_RESUME_ACTION`, `LEDGER_CLAIM`, raises `StateWriterRefused("TOO_LARGE:<field>")` in the
  client before sending. MissionRunner's existing handling of an exception from these calls refuses the step before
  dispatch (`mission_runner.py:859-910`, `:1238-1345`); C-T32 proves nothing is dispatched.
- **Post-dispatch** (the tool already ran): **Council CQ-12 (r2 ruling, AMEND), exact text:**
  > In R1 only, after dispatch, measure the canonical wire encoding of the normalized original result. At or below 131072 bytes, use the ordinary result path. Above 131072 bytes, submit a distinct, typed overflow form for OUTCOME. The writer must record `{"oversize_result": true, "bytes": n, "sha256": digest}`, where `n` is the original canonical byte length and `digest` is the full 64-character lowercase SHA-256 of those same bytes. Make the overflow form distinguishable in storage and reports from ordinary tool output that happens to contain those keys. Preserve the original outcome classification and correlation.
  >
  > For oversize `LEDGER_COMPLETE`, use a distinct, validated completion form that carries `idempotency.payload_hash(normalized_original_result)`. Persist that 32-character fingerprint through the existing atomic completion update and lease checks. An ordinary result object cannot select the overflow form through its keys. Preserve legacy behavior, pre-dispatch refusals, writer-side validation, and §3.9 handling of uncertain writes.
  >
  > For an OUTCOME error above 16384 decoded characters, retain at most 16368 characters before adding `…[truncated]`. If the canonical request still exceeds 196608 bytes because of error encoding, shorten the error prefix further to fit and retain the suffix. Preserve the error classification.
  >
  > Update C-T34 to cover both result writes at 131072 and 131073 canonical bytes, the audit byte count and full digest, an ordinary result with envelope-shaped keys, the original ledger fingerprint, stale-lease behavior, and long Unicode errors that exceed the encoded frame budget. Verify the audit chain and the persisted completion through the normal R1 entry points.

  Implementation: the typed forms are the verbs `AUDIT_RECORD_OUTCOME_OVERSIZE` and
  `LEDGER_COMPLETE_OVERSIZE` (3.4). The client selects them only by measured size, never by result keys; the writer
  validates `bytes > 131072`, the hex lengths, and refuses an ordinary OUTCOME/COMPLETE whose result exceeds the cap
  (`ERR_TOO_LARGE`). The stored audit summary and ledger fingerprint are client assertions (Council dissent). The r2
  envelope rule (32-hex `payload_hash`, client-substituted result) and the refuse-fallback are withdrawn. r2's statement
  that "the ledger stores only `payload_hash(result)` anyway" applied to the withdrawn rule (F-9); under CQ-12 the stored
  `result_hash` is `payload_hash(normalized original result)`.
- **AUTHORIZATION / APPROVAL `reason` (r2.1, F-10):** a `reason` over 16384 decoded characters is truncated client-side to
  16368 characters plus `…[truncated]` (same rule as OUTCOME `error`, shortened further if the frame would exceed 196608
  bytes), so a long reason recorded right after INTENT (`mission_runner.py:1380,1383`) never leaves an `UNKNOWN`.
- **Normalization errors (r2.1, review 2.3 NIT):** if the normalization `json.dumps(..., sort_keys=True, default=str)`
  raises (e.g. `TypeError` on mixed-type keys), the client raises `StateWriterRefused("UNNORMALIZABLE")` pre-dispatch.
  Sizes are measured after normalization; `ensure_ascii` expands non-ASCII up to 6×, so roughly 21k Devanagari characters
  reach the 131072-byte cap and a large non-English INTENT payload is refused pre-dispatch (disclosed, F-9).

### 3.4b Wire encoding of results (r2, review S-10)

| Python value | Wire JSON | Client rebuild |
|---|---|---|
| `IntentRecord` | `{"intent_key":str,"state":"in_flight"|"completed"|"failed","attempt":int,"side_effect_free":bool,"result_hash":str|null,"lease_token":str|null}` | `IntentRecord(intent_key, IntentState(state), attempt, side_effect_free, result_hash, lease_token)` |
| `ClaimResult` | `{"action":"run"|"skip"|"verify_first"|"escalate","intent":IntentRecord|null,"record":IntentRecord|null,"note":str}` | `ClaimResult(ResumeAction(action), ...)` |
| `ResumeAction` | `{"action":<value>}` | `ResumeAction(value)` (the real enum member, so `is` comparisons hold) |
| `LeaseOutcome` | `{"outcome":"applied"|"stale_lease_ignored"}` | `LeaseOutcome(value)`; MissionRunner compares with `is` (`mission_runner.py:1463,1484`) |
| `AutonomyLevel` | `{"level":<name>}` | `AutonomyLevel[name]` |
| `verify_chain()` dict | the dict as returned | unchanged dict |
| error codes | `ERR_AUTONOMY_RAISE` → `AutonomyViolation`; `ERR_TOO_LARGE` → `StateWriterRefused`; `ERR_UNKNOWN_VERB`/`ERR_MALFORMED`/`ERR_WRONG_SOCKET`/`ERR_REPLAY`/`ERR_RATE`/`ERR_SWEEP_*` → `StateWriterRefused`; `ERR_PEER` → `StateWriterUnauthenticated`; `ERR_INTERNAL` (writer exception) → `StateWriterUncertain` for writes, `StateWriterUnavailable` for reads | |

Rules: `RemoteAuditLog.record_*` keeps the local signatures **and defaults** (`actor="trust_engine"` for
AUTHORIZATION, `"operator"` for APPROVAL, `"executor"` for OUTCOME; `audit_log.py:467-493`) and always sends `actor`
explicitly. The client normalizes every `payload` and `result` once by `json.loads(json.dumps(v, sort_keys=True,
default=str))` before both any local `intent_key` computation and sending, so client and writer compute the same
`payload_hash`; C-T11 asserts equal keys and C-T33 covers Unicode.

### 3.5 Rate limits and logging

Per peer pid on `state.sock`: token bucket 50 requests/s, burst 100; `AUDIT_RECORD` additionally 20/s. Over limit →
`ERR_RATE`, no effect. Every refusal is written to the writer's stderr (journal) as one line
`STATE-WRITER-REFUSAL code=<C> verb=<V> peer_uid=<u> peer_pid=<p>`, at most one line per (code, pid) per 10 s with a
suppressed count. `TRIP` and `SAFETY_STATUS` are never rate-limited.

### 3.6 `SAFETY_STATUS` (writer side, non-admissive; never latches the writer)

Writer computes, in this order, catching each step's exception into its own field:
1. `current = load_binding()`; `binding_verified` requires: equal to the writer's startup binding, `protocol == 2`,
   `current.require_daemon()` passes, `with current.store(): pass`, `with current.anchor() as d:` succeeds;
   `restart_block` = `verified_flag(d, "RESTART_BLOCK")` → `PRESENT|ABSENT`, error → `UNKNOWN`.
2. `db` = `safety._read_db(current)` → `{"ok":true,"epoch","phase","switch"}` else `{"ok":false,"error":"<Type>: <msg≤200>"}`.
3. `witness` = `with current.store() as d: current.read_witness(d)` → `{"ok":true,"epoch","state"}` else error.
4. `writer_latched` = `safety.process_latch_reason() is not None`, `writer_latch_reason`.
Reply result keys, exact order: `nonce, protocol, installation_id, manifest_sha256, binding_verified, binding_detail,
restart_block, db, witness, writer_latched, writer_latch_reason, writer_pid, boot_id`. The writer does **not** report HALT.

Reader composition (SafetyReader.status), exact detail strings (match `KillSwitch` where analogous):
latch → `process_latch` (`<latch reason>`); local binding/reader failure → `fail_closed`
`safety binding unavailable: <exc>`; writer unreachable/unauthenticated/stale/mismatch → `fail_closed`
`state writer unavailable: <CODE>`; `binding_verified false` → `fail_closed` `safety binding unavailable: writer: <detail>`;
`db.ok` false → `fail_closed` `safety DB unavailable: <error>`; `switch == TRIPPED` → `database`
`safety_state.KILL_SWITCH = TRIPPED`; `phase != ACTIVE` → `fail_closed` `safety enrollment is pending`; `witness.ok` false →
`fail_closed` `safety witness unavailable: <error>`; `state == TRIPPED` → `witness` `safety witness is TRIPPED`; epochs
differ → `fail_closed` `DB and witness epochs differ`; `writer_latched` → `fail_closed` `state writer latched: <reason>`;
then local HALT → `halt_file` `halt file present: /etc/jarvis/HALT` or `fail_closed` `cannot verify protected HALT: <exc>`;
then local binding re-check. Any source → latch with `"; ".join(details)`. Codes for `state writer unavailable`:
`CONNECT`, `TIMEOUT`, `EOF`, `PEER`, `NONCE`, `STALE`, `DIGEST`, `INSTALLATION`, `PROTOCOL`, `MALFORMED`, `SOCKET_PATH`.

`SafetyReader.binding_report()` → `verified` iff local binding + `require_reader` OK and writer `binding_verified` with
matching digest; `restart_block` read **locally** from the anchor; `service_enforcement: "UNVERIFIED"`.
`SafetyReader.enforcement_report()` → same keys as `KillSwitch.enforcement_report` (`safety.py:478-536`), with
`require_reader()` in place of `require_daemon()`; `safety_db_writable_by_this_process` = `writable(db)` (stat via traverse).

**HALT-detail rule (r2.5, F-ALIGN-8; one rule for A17, A20 and C-T8):** the first `SafetyReader.status()` call in a
fresh process with only HALT present returns detail `halt file present: /etc/jarvis/HALT` (C-T8). That call latches, so
every later call in the same process prepends the latch reason, giving
`halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT` (as `KillSwitch.status()` does,
`safety.py:366-367,402-403`). `Runtime()` calls `status()` during construction (`bootstrap.py:262`), so preflight in a
fresh process (A17, A20) prints the doubled form in its `kill switch halted:` blocker. **To recheck against the built
SafetyReader in WP-C (C-T8 and C-T30) before the integrated review.**

**Writer journal lines for accepted actions (r2.5, F-ALIGN-3):** besides the refusal lines of 3.5, the writer writes one
stderr/journal line per **accepted** `TRIP` and per accepted `SWEEP_PASS`, never rate-limited, never changing an outcome,
in exactly these formats (r2.5 correction, from `b6r1/b-state-writer` `33f5bf2`, `RESULT-B.md` "Journal formats"):
- Accepted TRIP (admitted request; written once, including for degraded or failed persistence and internal errors):
  `STATE-WRITER-TRIP peer_uid=<int> peer_pid=<int> code=<TRIPPED|HALT_PERSIST_DEGRADED|NO_DURABLE_HALT_CONFIRMED|INTERNAL> epoch=<int|-> correlation_id=<32 lowercase hex|-> reason_len=<int> reason_sha256=<64 lowercase hex>`
  (`epoch` = DB sink epoch, else witness sink epoch, else `-`; `reason_len`/`reason_sha256` over the normalized reason; no
  reason text and no `by` value in the line).
- Accepted SWEEP_PASS (passed admission (a), incl. the ptrace gate and the 150 s / per-process rule; written once, whatever
  the outcome):
  `STATE-WRITER-SWEEP peer_uid=<int> peer_pid=<int> cgroup=0::/system.slice/jarvis-reconciliation-sweep.service swept=<true|false> refused=<HALTED|HALTED_DURING_PASS|AUDIT|AUTONOMY|INTERNAL|-> heartbeat_at=<python repr of the float|->`
- Refused requests produce only the existing rate-limited `STATE-WRITER-REFUSAL ...` line (3.5).
 WP-B adds this (assert in B-T11 and B-T14), so the journal clauses in A20b, V9-5 and A27 are checkable.

### 3.7 `TRIP` (priority, latch, confirmation)

Reader: (1) latch locally first (`process_latch(reason)`); (2) bind check + `require_reader`; failure → result with both
sinks `FAILED/binding` → `TripPersistenceError`; (3) send `TRIP` on a fresh `control.sock` connection, 5 s deadline;
(4) then a fresh `SAFETY_STATUS`; the trip is CONFIRMED only if the reply shows `db.switch == TRIPPED` and
`witness.state == TRIPPED` at the same epoch **and** the `TRIP` reply code was `TRIPPED`; return the writer's
`TripResult`. Otherwise (no reply, uncertain, partial) raise `TripPersistenceError` with sinks `UNCERTAIN` where the writer
reply was lost and `FAILED` where it reported failure. The reader latch is never cleared.

### 3.8 `SWEEP_PASS` (binding, HALT during a pass, heartbeat credit)

**Council CQ-3, exact text (second paragraph):**
> The root-controlled sweep entry point sends only after literal-role preflight GO. The report hash is diagnostic.
> Prove that an unrelated `jarvis` process cannot enter the unit or control its sweep process, including through
> same-UID process access. Run each status check in a fresh, bounded child started from a single-threaded supervisor
> created before the writer threads and SQLite connections. At publication, order the final live latch check and
> heartbeat commit against concurrent TRIP, and recheck protected HALT immediately before committing the heartbeat. A
> HALT or TRIP observed before publication denies heartbeat credit. Any future consumer must independently verify live
> safety. Test the cross-UID positive path, same-UID negative path, unsupported pidfd, child timeout and publication
> races.

Writer, in order: (a) peer check 3.2(3) incl. the `ptrace_scope` gate and the per-process/150 s rule → `ERR_SWEEP_PEER` /
`ERR_SWEEP_RATE`; (b) writer process latched (`safety.process_latch_reason() is not None`) → `refused: HALTED`;
(c) **status check #1** via the status supervisor (3.10): verdict halted, error, or timeout → `refused: HALTED`, no store
touched; (d) `AuditLog.verify_chain()["intact"]` must be true and `AutonomyDial._broken` false, else `refused: AUDIT` /
`AUTONOMY`; (e) `now = time.time()` (writer clock, taken once at pass start, as today `reconciliation_sweep.py:143`);
the pass body of `run_one_sweep` (`reconciliation_sweep.py:140-166`) with that `now`, paths under `JARVIS_STATE`;
(f) **status check #2** via the supervisor; halted/error/timeout → reply `swept:false, refused: HALTED_DURING_PASS,
heartbeat_at:null`: per-service reconcile effects and failure counts already committed stay (the same transitions
today's sweep makes), **no heartbeat**; (g) **publication** (all under `safety._LATCH_LOCK`, acquired with a 2 s
timeout, else `refused: HALTED_DURING_PASS`): `process_latch_reason()` must be None (a concurrent `TRIP` holds
`_LATCH_LOCK` for its whole run, `safety.py:425-443`, and sets the latch first, so TRIP and publication are mutually
ordered); then an in-process protected-HALT read (`pin_directory(ANCHOR)` + `verified_flag(HALT)`, no SQLite, no
latch) must report absent and verified; then `write_heartbeat(cs_pub, now)` commits; release the lock; reply
`swept:true, heartbeat_at: now`. **Bounded hold (r2.1, F-3):** `cs_pub` is a dedicated `CampaignStateStore` opened for
publication only, whose connection (`cs_pub.conn`, `core/campaign_state.py:123,140`; default `timeout=30.0`) gets
`PRAGMA busy_timeout=500` before the lock is taken; if the heartbeat write raises (e.g. `database is locked` after
0.5 s), nothing commits (`write_heartbeat`'s single statement is autocommit, `isolation_level=None`), the lock is
released and the reply is `swept:false, refused: HALTED_DURING_PASS, heartbeat_at:null`. So `_LATCH_LOCK` is held for
at most ≈ 0.5 s plus the in-process HALT read; TRIP and `SAFETY_STATUS` wait at most that long. A HALT or TRIP observed at (b), (c), (f) or (g) denies heartbeat credit. The heartbeat time is the
pass-start writer clock, unchanged from today (N-1). The request carries no time; any extra arg → `ERR_MALFORMED`.
Residual (Council dissent): the filesystem HALT check and the heartbeat commit cannot be atomic; a HALT created between
the (g) read and the commit still yields one heartbeat. `PersistentRecoveryGuard.begin_attempt()` and every other
consumer must independently verify live safety (they run after preflight, which checks HALT).

### 3.9 Lost replies, replay, retry

Client deadlines: control 5 s, state 10 s, `SWEEP_PASS` 300 s. On timeout, EOF, malformed or unauthenticated reply:
reads raise `StateWriterUnavailable` (callers fail closed: status halted, autonomy `OBSERVE`, `verify_chain` →
`{"intact": False, "reason": "state writer unavailable: <CODE>"}`, ledger lookups raise); writes (`AUDIT_RECORD`,
`AUTONOMY_LOWER`, `LEDGER_CLAIM/COMPLETE/FAIL`, `TRIP`, `SWEEP_PASS`) raise `StateWriterUncertain`. **No automatic retry
of any write.** MissionRunner already treats an exception from INTENT/claim as a refusal to dispatch
(`mission_runner.py:859-910`); WP-C adds a test that an uncertain INTENT dispatches nothing.

### 3.10 Writer startup and restart

Writer refuses to serve (exit 78, no listener accepted) unless: `load_binding()` OK, protocol 2, `require_daemon()` OK,
`JARVIS_STATE` valid and `/srv/jarvis/state` is `jarvis-state:jarvis-stateread 0710`, every store path under it.
**Startup order (r2, review S-1, CQ-3):** (1) parse `LISTEN_PID`/`LISTEN_FDS`, require `LISTEN_PID == os.getpid()`,
check each listener's `getsockname()` path, unset the `LISTEN_*` variables; (2) the startup checks above (these open no
SQLite connection: `load_binding`, `require_daemon` and a store pin only); **(r2.9, part of (2); Council
`COUNCIL-b6r1-a14-apparmor-r2` condition 2, exact text:)** The confined writer takes the daemon UID, store GID, and reader UID from the validated protocol-2 binding. It resolves `jarvis-stateread` once per startup from `/etc/group` and verifies that GID against the state directory. Require exactly one well-formed local entry for that name and a valid positive numeric GID. Missing, duplicate, malformed, or unreadable data refuses startup with exit 78 before SQLite opens. Keep the enrollment-time local-account and NSS consistency checks. The writer startup path must perform no NSS account or group lookup.
(r2.9, condition 2, engineering summary:) use the existing `stateread_gid` test seam; the approved candidate carries no
UNIX-stream allow rule, quiet denial, or tripwire exception; if the exact candidate still produces an NSS-like denial,
identify its caller before declaring the fix complete. (3) **fork the status supervisor** while the
process is still single-threaded and holds no SQLite connection. **Channel (r2.1, F-2): two `os.pipe()` pairs**
(writer→supervisor requests, supervisor→writer replies), created before the fork; no `socketpair`, so no AppArmor unix
`create` rule is needed or allowed (B-T22 asserts the profile has no unix `create`). The supervisor closes the listener
fds and every fd except its two pipe ends, then loops: read one `STATUS` request byte; `os.fork()` a fresh child that
runs `KillSwitch(_defer_status=True).status()` (as `jarvis-state`; `require_daemon` passes) and writes `0` (armed) or `1`
(halted) to a fresh pipe, then `os._exit(0)`; the supervisor waits ≤ 10 s with `poll` on that pipe; on timeout
`os.kill(child, SIGKILL)`; it always `os.waitpid(child, 0)`. **Verdict rule (r2.1, F-8):** "armed" requires exactly one
byte `0` **and** child exit status 0 (`os.WIFEXITED` and `os.WEXITSTATUS == 0`); EOF, a short read, any other byte, a
non-zero exit, a signal or a timeout → `1` (halted). The supervisor exits on EOF from the writer's request pipe.
(4) only then construct `AuditLog`, `AutonomyDial`, `IdempotencyLedger` and start the two threads. The writer serializes
supervisor requests with one lock; supervisor EOF or a malformed answer → the writer refuses every `SWEEP_PASS`
(`refused: HALTED`) and exits 1 (systemd restarts it). Task budget: main + 2 threads + supervisor + 1 child = 5 ≤ `TasksMax=16`. The Python 3.12
`DeprecationWarning` for `fork()` with threads cannot occur (the fork happens before threads start); the supervisor's
own `fork()` is single-threaded.
It constructs `AuditLog`, `AutonomyDial`, `IdempotencyLedger` once (creating schemas as `jarvis-state`). It imports only
stdlib + `core.safety_binding`, `core.safety`, `core.audit_log`, `core.autonomy`, `core.idempotency`, `core.state_protocol`,
`core.campaign_state`, `infrastructure.persistent_guards`, `infrastructure.guards`, `core.mission_runner` constants only
via literal copy (no import of `core.mission_runner`). It runs no subprocess, no preflight, no network. A restart is the
only way to clear a writer latch (R-11).

---
## 4. B6 enrollment command `jarvis-safety-enroll` (P1 first-time enrollment, protocol 2, fresh host)

Base: `DESIGN-B6-ENROLLMENT.md` sections 1-2, with every review fix (F1-F13, N1-N9) and Council Q1-Q7 applied, and
R1 identities. Where this section differs from that design, this section wins.

### 4.1 Location, loading, invocation

- File `deploy/cp0708/jarvis-safety-enroll` (new; no suffix; shebang `#!/usr/bin/python3 -I`; LF; mode 0755 in the
  root-owned app tree). Not protected by ScopeGuard (Council Q6 defers the `FORBIDDEN_RELATIVE` addition); protected
  by Stage 3 root ownership and by the pre-run hash check (4.8 Step 0).
- Before importing anything outside the stdlib, in this order (Council Q7 "complete executable-path checks before
  privileged helper loading"): (1) root identity (4.2); (2) `os.path.realpath(sys.executable)` and `/usr/bin/systemctl`:
  every ancestor root-owned, not g/o-writable, regular file root-owned not g/o-writable; (3) `Path(__file__)`, its sibling
  helper, and every ancestor of `/srv/jarvis/app/deploy/cp0708`: root-owned, not g/o-writable, regular, nlink 1;
  (4) read the helper through one `O_RDONLY|O_NOFOLLOW` fd, SHA-256 must equal the embedded constant
  `HELPER_SHA256 = "c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552"`; (5)
  `exec(compile(raw, path, "exec"), {"__name__": "_cp0708_installed", "__file__": path})` on **those bytes** (the helper's
  `_load_installed_core`, `jarvis-safety-maintenance:16-39`, then loads `core.safety_binding`/`core.safety` from
  `/srv/jarvis/app`); (6) `binding.refuse_posix_acl` on fds of `/srv/jarvis/app`, `app/core`, `app/deploy`,
  `app/deploy/cp0708`, `core/safety.py`, `core/safety_binding.py`, the helper and the script.
- Commands (no others; no environment variable is read; `--db` is removed (N5): the db is fixed
  `/srv/jarvis/safety/jarvis_safety.db`):

```
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare \
     --daemon-user jarvis-state --reader-user jarvis
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll commit \
     --daemon-user jarvis-state --reader-user jarvis \
     --manifest-sha256 <64hex> --intent-utc <YYYY-MM-DDTHH:MM:SSZ from prepare> --intent-sha256 <64hex> \
     --custody-sha256 <64hex> --continuous-custody-confirmed --no-prior-install \
     --custodian-confirmation-sha256 <64hex> \
     --authorization "<decision ref, 1-200 printable ASCII>"
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll verify \
     --daemon-user jarvis-state --reader-user jarvis
```

### 4.2 Identity, lock, platform

Root only: `os.getresuid() == (0,0,0)` and `os.getresgid() == (0,0,0)`; else exit 1 `REFUSED: must run as root`. Linux
only. Exclusive `fcntl.flock(LOCK_EX|LOCK_NB)` on an `O_RDONLY|O_DIRECTORY` fd of the pinned `/etc/jarvis` for the whole
run (seam `_lock_anchor`, `fcntl` imported lazily); busy → exit 1. No sudoers/polkit/unit/daemon path invokes it (D-T14).

### 4.3 Exit codes

| Code | Meaning | Guarantee |
|---|---|---|
| 0 | `PREPARED`, `ENROLLED`, `ALREADY ENROLLED (verified)`, `VERIFIED` | - |
| 1 | `REFUSED: <reason>` (precondition failed in a recognized state); `verify`: `NOT ENROLLED (state Sx)` | nothing written by this invocation |
| 2 | usage error | nothing written |
| 3 | `INTERRUPTED at <step>; state <Sx>`: a step failed and a fresh state read classifies the disk as one of S0-S5 / P0/Pa/Pb | HALT intact; same command resumes |
| 4 | `STOP: <reason>` unrecognized or unsafe state, post-commit live-verification failure, or HALT/RESTART_BLOCK changed during the run | HALT intact; nothing deleted/renamed/repaired; HP recovery decision needed |

"Nothing written" (F12): no entry created, removed or renamed in `/etc/jarvis`, `/srv/jarvis/safety`, `/srv/jarvis/state`,
`/srv/jarvis/data`; byte identity of manifest, flags, DB, `-wal`, witness; for `-shm` only (dev, ino, uid, gid, mode).

### 4.4 Common checks (both `prepare` and `commit`; all before any write)

C1 root (4.2) and lock. C2 loading checks (4.1). C3 accounts, parsed directly from `/etc/passwd` and `/etc/group` (N9) and
cross-checked equal to `pwd`/`grp`: `daemon-user` exists, uid > 0, its primary gid `G` > 0, group `G` has `gr_mem == []`,
no other passwd entry has primary gid `G`; `reader-user` exists, uid ≠ daemon uid, primary gid ≠ `G`, not a member of `G`,
member of `jarvis-stateread`; group `jarvis-stateread` members exactly `[reader-user]`; daemon-user not in any
supplementary group. C4 `pin_directory(ANCHOR)` (R1 of B6) and `verified_flag(HALT)` must be True; absent or raising →
exit 1 `HALT absent or unverifiable` (never created by this command). C5 `/srv/jarvis/state` is a real directory
`<daemon-user>:jarvis-stateread 0710`, root-owned ancestors. C6 `/etc/jarvis/jarvis.env`: absent, or root:root 0644
regular whose `JARVIS_DATA` and `JARVIS_STATE` lines (strict `NAME=value`, no quotes) are absent or exactly
`/srv/jarvis/data` and `/srv/jarvis/state`; else exit 1 (N6). C7 legacy/default-name absence (O-2a, R-12): `lstat` of
`/srv/jarvis/data/jarvis_safety.db{,.witness,-wal,-shm,-journal}` and `/srv/jarvis/state/jarvis_safety.db{...}` must all
be `FileNotFoundError` (any type, incl. symlink, counts) else exit 1. C8 **B0 writer and activation-route inventory**
(Council Q7, F8, review C-4): (a) no process (from `/proc/*/status`) whose real/effective/saved/fs uid is daemon or reader
uid, or whose Gid/Groups contain `G`, excluding this command's own live children by pid; (b) units via
`/usr/bin/systemctl show --property=LoadState,ActiveState,UnitFileState -- <unit>` (env `{"LC_ALL":"C","PATH":"/usr/bin:/bin"}`,
argv list, no shell): `ActiveState ∈ {inactive, failed}` for all of `jarvis-platform.service`, `jarvis.service`,
`jarvis-reconciliation-sweep.service`, `jarvis-reconciliation-sweep.timer`, `jarvis-state-writer.socket`,
`jarvis-state-writer.service`, `jarvis-nightshift.service`, `jarvis-nightshift.timer`, `jarvis-rootless-docker.service`,
and (r2, S-8) `jarvis-interlock.service`, `jarvis-state-tripwire.service`, `jarvis-state-tripwire.timer`;
`UnitFileState ∈ {"", disabled, masked}` or `LoadState == not-found` for every unit that has an `[Install]` section
(`jarvis-platform.service`, `jarvis.service`, the three timers, `jarvis-state-writer.socket`, `jarvis-rootless-docker.service`,
`jarvis-interlock.service`), and additionally `static` allowed for the oneshot/socket-activated services; plus
`systemctl list-units --all --plain --no-legend --full -- 'jarvis-halt-alert@*'` must list no unit whose ActiveState is
other than `inactive`/`failed`; (c) absent:
`/var/spool/cron/crontabs/<daemon-user>`, `/var/spool/cron/crontabs/<reader-user>`, `/var/lib/systemd/linger/<daemon-user>`,
`/var/lib/systemd/linger/<reader-user>`; no file in `/var/spool/cron/atjobs` owned by either uid (missing directory is OK);
(d) (r3.4, `COUNCIL-b6r1-interlock-v2-r6` §4, exact text; it replaces the r2 check and the r3.0 rationale of (d)):

> (d) The cp0708 interlock is absent. Require no-follow absence of `/usr/local/libexec/jarvis-death-check`, `/usr/local/libexec/jarvis-restart-block-check`, `/etc/systemd/system/jarvis-halt-alert@.service`, and `10-cp0708-interlock.conf` under `/etc/systemd/system/*.d/`, `/usr/local/lib/systemd/system/*.d/`, and `/run/systemd/system/*.d/`. Check both `/var/lib/jarvis-interlock/last-invocation` and `/var/lib/jarvis-interlock-v2/records/last-invocation` for absence. Require `/var/lib/jarvis-clean-exit` absent. Where present, require the legacy record directory empty and the new record and marker directories empty. The new shared parent may be absent or contain only its verified children. Check present directories by no-follow descriptor inspection with exact custody, mount and ACL checks. Refuse an unsafe path, unexpected entry, or failed observation. Apply these checks at every existing C8(d) call site. Stage 9i installs after enrollment. Stage 12 establishes uninstall and full B0 quiescence before offline `verify`.

Any finding → exit 1 listing pids/units/paths. C9 `/proc/sys/fs/suid_dumpable` must not read `1` (F9);
`/proc/sys/kernel/yama/ptrace_scope` must read an integer ≥ 1 (r2, S-7; missing → exit 1); record both. C10 `host_key` = `/etc/machine-id` matching `[0-9a-f]{32}`.

### 4.5 `prepare` (states and steps)

Prepare-state table (evaluated after C1-C10; any row not matched → exit 4):
| State | Detection | Action |
|---|---|---|
| P0 | manifest, INSTALLED, RESTART_BLOCK absent; no `.safety-manifest.json.*.tmp`; store has **no entries** (`os.listdir` on the pinned store fd, seam `_list_store`) | steps 1-5 |
| Pa | as P0 but RESTART_BLOCK is a verified flag whose bytes equal exactly `canonical({"event":"RESTART_BLOCK","reason":"B6-P1-enrollment","host_key":<machine-id>})` | steps 2-5 |
| Pb | manifest present (any content) | exit 1 `REFUSED: manifest exists (state Pb); run commit with the printed hashes, or escalate` |
| other | e.g. RESTART_BLOCK with other bytes or not a verified 0644 flag (partial create, F4); INSTALLED present; hidden manifest temp file; any store entry | exit 4 |
Store pin: `pin_directory(Path("/srv/jarvis/safety"), writable_group=G, mount_policy=SELF_BIND, store_mode=0o1771)` (WP-A).
Steps: (1) `helper.assert_flag("RESTART_BLOCK", <fields above>)` (`jarvis-safety-maintenance:56-77`); (2)
`raw = binding.manifest_bytes(protocol=2, db=<fixed>, daemon_uid, store_gid=G, reader_uid)` (WP-A kernel function: fresh
`installation_id`, `SELF_BIND`); (3) print to stdout, before publishing: the manifest bytes, `manifest_sha256`,
`installation_id`, `host_key`, `utc` (now, `YYYY-MM-DDTHH:MM:SSZ`), the canonical INTENT
`{"event":"INTENT","operation":"P1","installation_id","host_key","utc","manifest_sha256"}` (dict order of
`jarvis-safety-maintenance:208-209`) and `intent_sha256`; (4) `Directory.publish("safety-manifest.json", raw, uid=0, gid=0,
mode=0o644, before_replace=<lstat proves target still absent>)` (`safety_binding.py:350-369`); (5) `load_binding()` must
succeed, equal the intended values (protocol 2, db, uids, gid, SELF_BIND), `digest == manifest_sha256`; print `PREPARED`
and the operator instruction (the stdout must already be on the off-host controller; obtain and record custodian
confirmation; then `commit`). Exit 0.
**Off-host streaming (Council CQ-10):** every `prepare`, `commit` and `verify` run is started **from the off-host
controller** with its stdout and stderr captured there, e.g. `ssh <host> 'sudo /usr/bin/python3 -I .../jarvis-safety-enroll
prepare ...' > prepare.out 2> prepare.err`; never `| tee` to an on-host file. The command itself writes no on-host
evidence (Council Q2).
A crash leaving a `.safety-manifest.json.*.tmp` → next run exit 4 (F11: HP decision, not operator deletion).

### 4.6 `commit` (states, steps, crash/resume)

Additional checks before any write: manifest present; `load_binding()` OK; protocol 2; digest == `--manifest-sha256`;
manifest `daemon_uid`/`store_gid`/`reader_uid` equal the accounts; `mount_policy == SELF_BIND`; RESTART_BLOCK exactly the
deterministic bytes; INTENT rebuilt from (`installation_id`, machine-id, `--intent-utc`, digest) and
`sha256(canonical(INTENT)) == --intent-sha256` (operator-attested acknowledgement, Council Q1); `--custody-sha256` 64 hex,
`--continuous-custody-confirmed` and `--no-prior-install` present (HP custody and quiescence confirmation, Council Q7);
`--custodian-confirmation-sha256` 64 hex (r2, CQ-10: SHA-256 of the custodian's off-host confirmation record for the
archived `prepare` output, recorded before commit; bound into the evidence, not verifiable by the command);
`--authorization` 1..200 printable ASCII. Any failure → exit 1.

State detection reads the disk only (never a log). Root does the anchor/store listing; SQLite state reads run in a
`_child_state` forked as `daemon-user` (4.7). INSTALLED must equal the canonical INTENT bytes in S1-S5 (Council Q7).

| State | Exact detection (all of) | Next |
|---|---|---|
| S0 | INSTALLED absent; store has no entries | classify must return `("N", None)` (`classify(current, helper.inventory(current), custody_confirmed=True, prior_install=False)`, `jarvis-safety-maintenance:162-177`), then step 8 |
| S1 | INSTALLED verified flag == INTENT; store has no entries | step 9 |
| S2 | INSTALLED == INTENT; store entries ⊆ {db, db-wal, db-shm}; db `root:G 0660` nlink 1; `-wal`/`-shm` each `daemon:G 0660` nlink 1 if present, `-shm` never without `-wal`; no `-journal`, no witness; `_probe_empty` (4.7) shows `count(sqlite_master)=0` and `user_version=0` (file size 0 or more; journal mode `delete` or `wal`) | step 10 |
| S3 | INSTALLED == INTENT; entries ⊆ {db, -wal, -shm}; `safety._read_db(current) == (1,"PENDING","TRIPPED")`; witness absent | step 11 |
| S4 | INSTALLED == INTENT; entries ⊆ {db, -wal, -shm, witness}; `_read_db == (1,"PENDING","TRIPPED")`; `read_witness` = epoch 1 `ARMED` | step 12 |
| S5 | INSTALLED == INTENT; same entry set; `_read_db == (1,"ACTIVE","ARMED")`; witness epoch 1 `ARMED` | steps 13-15; if S5 held at entry, final line `ALREADY ENROLLED (verified)` |
| any other | e.g. INSTALLED present but not a verified 0644 flag or other bytes (partial `assert_flag`, F4); db `root:root 0600` or other policy (partial step 9, F4); `-journal` (hot journal after a crash during the WAL-header write, F1(b)); non-empty schema that is not a valid snapshot; `.jarvis_safety.db.witness.*.tmp`; witness TRIPPED; epoch ≠ 1; ACTIVE without witness; any foreign entry | exit 4 |

Writes (each step is entered only from its state):
8. `helper.record_intent(current, "P1", host_key, utc, acknowledge=lambda e: hashlib.sha256(binding.canonical(e)).hexdigest() == intent_sha256)` → S1.
9. Root: in the pinned store `fd = directory.open("jarvis_safety.db", O_WRONLY|O_CREAT|O_EXCL, 0o600)`;
   `Directory.set_policy(fd, 0, G, 0o660)`; `os.fsync(fd)`; `directory.sync()`; `directory.regular(name, uid=0, gid=G, mode=0o660)`, size 0 → S2.
10. P1 child (`daemon-user`). Require `require_daemon()`, pin the store, and obtain `conn, info, before = _connect_verified(current, directory)`. On that connection, require `PRAGMA journal_mode=WAL` to return `("wal",)`. Then execute `SELECT count(*) FROM sqlite_master` once and fetch its result. Require the count to be zero. Before starting the transaction, obtain `sc = safety._trip_sidecars(current, directory, {})` and run `safety._verify_open(current, directory, info, sc, before)`. Require `helper._transition(conn, current, "P1", epoch=1)` to return `(1, "PENDING", "TRIPPED")`. After COMMIT and before close, obtain `sc2 = safety._trip_sidecars(current, directory, sc)` and run `safety._verify_open(current, directory, info, sc2, before)`. Close `conn` in `finally`. Require `_read_db(current) == (1, "PENDING", "TRIPPED")` to reach S3. A pre-transaction failure gives exit 3 for a recognized state or exit 4 otherwise, by fresh state read. A failed post-COMMIT live check gives exit 4. Apply the §4.7 child-interruption rule on signal or loss of the child result.
    (r2.2: verbatim Council D-1 replacement, `COUNCIL-b6r1-d1-sidecar-r1-RULING.md`.)
11. Witness child: `helper.stage_armed_witness(current, 1)` (re-checks HALT and RESTART_BLOCK, `:218-226`); `read_witness`
    = epoch 1 `ARMED` → S4.
12. ACTIVE child. Before connecting, require `current.halt_present()` and `verified_flag(anchor, "RESTART_BLOCK")`. Pin the store and obtain `conn, info, before = _connect_verified(current, directory)`. On that connection, require `PRAGMA journal_mode=WAL` to return `("wal",)`. Then execute `SELECT count(*) FROM sqlite_master` once and fetch its result. Step 12 imposes no schema-count predicate. Before starting the transaction, obtain `sc = safety._trip_sidecars(current, directory, {})` and run `safety._verify_open(current, directory, info, sc, before)`. Require `helper._transition(conn, current, "ACTIVE", epoch=1)` to return `(1, "ACTIVE", "ARMED")`. After COMMIT and before close, obtain `sc2 = safety._trip_sidecars(current, directory, sc)` and run `safety._verify_open(current, directory, info, sc2, before)`. Re-check HALT and RESTART_BLOCK. Close `conn` in `finally`. Require `_read_db(current) == (1, "ACTIVE", "ARMED")` to reach S5. Apply step 10’s failure and interruption rules. If HALT or RESTART_BLOCK fails verification after COMMIT, exit 4 with `HALT changed during enrollment`.
    (r2.2: verbatim Council D-1 replacement.)
13. Verify child #1 (fresh fork, `daemon-user`): `ks = safety.KillSwitch(_defer_status=True)`; `ks.status().sources ==
    [HaltSource.HALT_FILE]`; `ks.binding_report()` → `verified True`, `restart_block "PRESENT"`;
    `ks.enforcement_report()["os_enforced"] is True`; and (r2, CQ-10: `jarvis-state` keeps its intended store writes)
    `writable(store)`, `writable(db)`, `writable(witness)` all True, and every present `-wal`/`-shm` writable.
    Verify child #2 (fresh fork, `reader-user`, R1 reader probe): `load_binding()` OK; `require_reader()` OK; `os.stat` of db,
    witness and every present `-wal`/`-shm` succeeds (traverse; CQ-1); `os.open(store, O_RDONLY|O_DIRECTORY)` raises
    `PermissionError`; `os.open(db, O_RDONLY)` and `os.open(witness, O_RDONLY)` raise `PermissionError`; `writable(store)`,
    `writable(db)`, `writable(witness)` all False; `halt_present()` True; `writable(/etc/jarvis)` False.
14. Root final inventory: store entries exactly {db, witness} ∪ optional {-wal, -shm}; `helper.inventory(current)` hashes;
    HALT identity/mode/SHA-256 unchanged since C4; INSTALLED bytes == INTENT; re-run C8 (B0) → no foreign finding.
15. Print one canonical JSON evidence record (inputs, hashes of manifest/INSTALLED/RESTART_BLOCK/DB/witness, all B0
    inventories, step UTC times, Python and `sqlite3.sqlite_version`, SHA-256 of the script, helper, `core/safety.py`,
    `core/safety_binding.py`, `suid_dumpable`, `ptrace_scope`, child results, the words
    `"acknowledgement":"operator-attested"` and `"custody":"attested-not-verified"`), then
    `ENROLLED installation_id=<id> protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT`.
    Exit 0. No on-host evidence file (Council Q2); the operator captures stdout off-host.

Before each `_as_daemon` step (10, 11, 12, 13) re-run C8 excluding own children; a foreign finding → exit 3 if the
fresh state read is S0-S5, else 4 (F8).

### 4.7 Child runner and the two new SQLite opens

`_as_daemon(uid, gid, groups, fn)`: `os.pipe()`; `os.fork()`. Child: `os.closerange(3, w)`, `os.closerange(w+1, MAXFD)`
(F9; the anchor lock fd is closed in the child); `os.setgroups(groups)` (`[G]` for daemon-user, `[reader_gid,
stateread_gid]` for reader-user); `os.setresgid(gid,gid,gid)`; `os.setresuid(uid,uid,uid)`; `os.chdir("/")`; require
`CapInh == 0` from `/proc/self/status` (F9); daemon: `current.require_daemon()`, reader: `current.require_reader()`; run
`fn`; write canonical JSON; `os._exit(0)`; any exception → `{"error":<type>,"stage":<s>}` and `os._exit(1)`. The child closes
its SQLite connection in `finally` (F1 fix 2). The parent never calls `_as_daemon` while holding a pinned directory other
than the lock fd (D-T15 fd-count spy). Parent mapping (F5): child exit ≠ 0, signal, or bad JSON → fork `_child_state`;
recognized S0-S5 → exit 3 naming the step and state; unrecognized or state read failed → exit 4.

`_connect_verified(current, directory)` (open #1; mirrors `safety._open_db` `:145-155` with `{}` at the open boundary, F1 fix 1):
```
info, sidecars = current.db_inventory(directory)
before = safety._sqlite_descriptor_identities()
conn = sqlite3.connect(f"{current.db.as_uri()}?mode=rw", uri=True, timeout=2, isolation_level=None)
try:
    safety._verify_open(current, directory, info, {}, before)
    conn.execute("PRAGMA trusted_schema=OFF")
    return conn, info, before
except BaseException:
    conn.close(); raise
```
`_probe_empty(current, directory)` (open #2, F3): `info, sidecars = current.db_inventory(directory)`; `before = ...`;
connect `mode=ro` if `sidecars` else `mode=ro&immutable=1` (kernel rule `safety.py:150`); `_verify_open(..., info, {}, before)`;
`PRAGMA trusted_schema=OFF`; `PRAGMA query_only=ON`; require `SELECT count(*) FROM sqlite_master` = 0 and `PRAGMA
user_version` = 0; close; `db_inventory` again: identities unchanged.
(r2.2: verbatim Council D-1 replacement of the UNVERIFIED note and resolution rule.)

**UNVERIFIED until A7 on the reviewed Clone A.** On a fresh scratch DB, record which sidecars exist immediately after the successful WAL pragma and again after the schema read. Either pre-read observation is acceptable. After the read, both `-wal` and `-shm` must be present and must be regular files owned by `jarvis-state:jarvis-state`, mode `0660`, link count 1. Prove that the actual step 10 and step 12 live checks pass before the transaction and after COMMIT, while their connections are open.

**Resolution rule (Council CQ-10).** If A7 shows that any specified live check or D-T23 interruption case fails, STOP, revise the contract, and obtain independent re-review. Post-close read-back, omitted descriptor checks, and relaxed file policy are prohibited as substitutes.

### 4.8 `verify`

(r2.4: body replaced verbatim per Council `COUNCIL-b6r1-verify-a27-r1-RULING.md` N-2.)

`verify` is a read-only enrollment check. Run it with verified HALT asserted and every C8 (B0) process, unit and activation-route condition satisfied. Run it before Stage 5c at initial enrollment. After activation, run it only in an authorized offline maintenance window that re-establishes those conditions.

Run C1–C4, C6, C7, the host-key and manifest checks, and state detection. A missing or unverifiable HALT is a C4 refusal (exit 1). A missing manifest or S0–S4 is `NOT ENROLLED` (exit 1). An unrecognized or unsafe state exits 4. At S5, run both step 13 probes and all read-only parts of step 14, including the full C8 inventory. HALT must be the sole halt source. A step 13 or 14 failure exits 4. Success prints `VERIFIED` and exits 0. Nothing is written, per §4.3.

### 4.9 Refusal set kept from the B6 design (none weakened)

R1-R17 of `DESIGN-B6-ENROLLMENT.md` 0.5 hold, with R2 read as "store exactly `root:G 0o1771` for protocol 2" and R5 read
as "`require_daemon` for daemon children, `require_reader` for reader children". N7: only the anchor is strictly
`SAME_AS_ROOT`; the store may sit on an identity self-bind (`safety_binding.py:209-248`).

---

## 5. P1 role-scoped preflight (Decision 48) and Codex-disabled mode (Decision 49)

### 5.1 P1 (exactly `followups/P1-G0-design-v1.md` §3-§6, refreshed against this base)

- `Runtime.preflight(self, *, role="full")` in `core/bootstrap.py:283`. Recognized: exactly the built-in strings `"full"`
  and `"reconciliation_sweep"` (`type(role) is str and role in {...}`). Anything else (incl. `None`, `""`, case variants,
  `bool`, containers, str subclasses) → full requirements plus blocker `unknown preflight role` (appended last).
- Only difference for `"reconciliation_sweep"`: `workspace_writable` is still measured and reported but its blocker
  (`bootstrap.py:375-376`) is not added. Every other check, blocker, wording and order unchanged; `data_writable` stays
  required; topology check stays.
- Report adds `role` (recognized name or `None`), `role_valid` (bool), `resource_requirements`
  (`{"workspace_writable": bool, "data_writable": True}`; invalid role → both True).
- The only caller passing a role: `core/reconciliation_sweep.py:129` → `rt.preflight(role="reconciliation_sweep")`
  (literal). No role on `run_one_sweep`, no stored role on `Runtime`, no env/CLI/payload selector. Fix the docstring
  `reconciliation_sweep.py:36-38` ("autonomy/scope preconditions" → what preflight actually blocks on; autonomy is
  reported, not a blocker, `bootstrap.py:306,346-378`) and `:9-12` ("does not modify core/bootstrap.py").
- Refreshed census (non-test `preflight(` callers at 2be407b): `core/bootstrap.py:429` (CLI), `core/continuous_cycle.py:280`,
  `core/reconciliation_sweep.py:129`, `core/route_entrypoint.py:481`, `core/f108_supervision.py:274`,
  `capabilities/demo_harness.py:179,600`, `capabilities/memory_documents_integration_harness.py:81`,
  `jarvis_platform/sim/harness.py:56` (sim_preflight), daemon default `jarvis_platform/daemon/daemon.py:67-70` (injected or
  `rt.preflight`), root `deploy/check/enforcement_check.py`. All except the sweep keep the default.

### 5.2 Codex-disabled mode

**Council CQ-5, exact text:**
> Select disabled mode only for the exact literal `JARVIS_CODEX_BIN=disabled`. Every Codex dispatch path must refuse
> before launch. Preserve F-105 override-refusal precedence and full binding of the real `/usr/bin/systemctl`. Mark
> `security/exec_verify.py` as protected in WP-X and add it in lockstep to `FORBIDDEN_RELATIVE` and `SOURCE_ARTIFACTS`
> in WP-C. Require lockstep and writability coverage in the integrated review.

- Trigger: environment `JARVIS_CODEX_BIN` exactly equal to the 8 ASCII bytes `disabled` (root-set in
  `/etc/jarvis/jarvis.env`). Any other value keeps today's behaviour (`ExecutableBinding`, `security/exec_verify.py:31-52`);
  unset, empty, `Disabled`, `DISABLED`, `" disabled"`, `"disabled\n"`, `off`, `none` → `INVALID_EXECUTABLE_CONFIG` blocker
  as today. `JARVIS_SYSTEMCTL_BIN` has **no** disabled form (`disabled` → `INVALID_EXECUTABLE_CONFIG`).
- `security/exec_verify.py`: add `class DisabledExecutable` with `path = None`, `identity = None`,
  `reason = "EXECUTABLE_DISABLED"`, `disabled = True`; `verify()` returns `None`; `open_bound()` and `run()` raise
  `ExecutableRefusal("EXECUTABLE_DISABLED")`. `ExecutableBinding` gains `disabled = False` (class attribute). No other change.
- `core/bootstrap.py:200`: `self.codex_executable = DisabledExecutable() if os.environ.get("JARVIS_CODEX_BIN") == "disabled"
  else ExecutableBinding(os.environ.get("JARVIS_CODEX_BIN"))`. Preflight (`:312-318`) unchanged in logic: `verify()` of both;
  `executable_security` gains `"codex": "DISABLED" | "FD_BOUND" | "REFUSED"`; `mode`/`residual_risk` keys unchanged.
  `checks` keys unchanged (no new check, so "every check `[ok]`" keeps its meaning). `main()` prints one extra line after
  `restart block:`: `codex dispatch: DISABLED (every Codex dispatch path refuses)` or `codex dispatch: BOUND` /
  `codex dispatch: REFUSED (<code>)`.
- Refusal layers (every Codex dispatch path refuses): (1) `core/route_entrypoint.py` `run_one_step`, after preflight and
  after `_validate_executable_payload` (F-105 keeps precedence), if `getattr(rt.codex_executable, "disabled", False)` and the
  step is not service-bearing → return `{"preflight": preflight, "dispatched": False, "refused": "CODEX_DISABLED"}` before
  any recovery authorizer, ledger, dispatcher or MissionRunner is built; (2) `build_dispatcher(rt, ...)` raises
  `CodexDisabled(ValueError)` if disabled; (3) `CodexCliDispatcher.__call__` refuses through `executable.run`/`managed_run`
  → `CodexCliDispatchError("CodexCliDispatcher: EXECUTABLE_DISABLED")` (`codex_cli_dispatcher.py:239-259`, no code change
  needed beyond the new class, asserted by test); (4) `core/f108_supervision.py`: when disabled, refuse with
  `F108_CODEX_DISABLED` before any F-108 store open. Service-bearing steps still go only to `recovery_dispatcher` with the
  real systemctl binding (CR-3 unchanged).
- F-105: payload `dispatcher.codex_bin` / `recovery.systemctl_bin` → `EXECUTABLE_OVERRIDE_FORBIDDEN` in both modes
  (`route_entrypoint.py:305-314`, unchanged).
- **Refusal order in `run_one_step` (r2, N-6), fixed:** preflight (`route_entrypoint.py:481-483`) → F-105
  `_validate_executable_payload` (`:485`) → `validate(mission_id, IdMode.STRICT)` (`:494`) → if service-bearing and R1:
  `RECOVERY_NOT_AVAILABLE_IN_R1` (WP-C) → if not service-bearing and Codex disabled: `CODEX_DISABLED` (WP-X) → existing
  flow. In `core/f108_supervision.py`: R1 → `F108_NOT_AVAILABLE_IN_R1` (WP-C) first, then, for non-service steps only,
  Codex disabled → `F108_CODEX_DISABLED` (WP-X); service steps keep the systemctl recovery path.
- **WP-X builder deviations decided (r2, BF-d):** (i) no audit row is written for the `CODEX_DISABLED` refusal: accepted
  (it is refused before any INTENT, like a preflight refusal; X-T8). (ii) F-108 supervision refuses only non-service
  steps when Codex is disabled, so systemctl recovery keeps working: accepted (X-T11/X-T15). (iii) `core/continuous_cycle.py`
  reports a `CODEX_DISABLED` result as "preflight refused": accepted as a **disclosed mislabel, not fixed in this build**
  (the module is the frozen A5 cycle, Decision 42, off the product path; editing it would add a governed file to WP-X);
  X-T12 asserts non-dispatch and records the current wording; a later reviewed change may fix it. (iv)
  `tests/test_cp13_proposal.py` (`:103` expected report) gains `"codex": "REFUSED"`: added to WP-X.
- `security/exec_verify.py` is protected from WP-X on (marked [P-DIR→P-LIST]); WP-C adds it to `FORBIDDEN_RELATIVE` and
  registry `SOURCE_ARTIFACTS` in lockstep with the four new core files (CQ-5).
- **r2.1 decision (review F-6, DECIDED by the Lead):** the r2 N-6 order stands: `validate(mission_id, IdMode.STRICT)`
  (`route_entrypoint.py:494`) runs **before** the `CODEX_DISABLED` refusal; the builder's pre-validate placement in the
  uncommitted `b1/codex-disabled` diff must move. The builder's refusing stand-in dispatcher `_codex_disabled_dispatcher`
  is **rejected**. Layer 2 becomes: `build_dispatcher(rt, config, *, service_step=False)` raises `CodexDisabled` when
  Codex is disabled and `service_step` is False; with `service_step=True` (only `run_one_step` for a service-bearing step
  passes it) it returns the ordinary `CodexCliDispatcher(executable=rt.codex_executable)`, i.e. bound to the
  `DisabledExecutable`, which layer 3 refuses if ever called; MissionRunner never calls it for a service step (CR-3,
  `mission_runner` routes service steps only to `recovery_dispatcher`). The helpers `codex_disabled(rt)` and
  `_is_service_step()` are accepted. Tests: **X-T17** invalid mission id + disabled → the STRICT id refusal, not
  `CODEX_DISABLED`; **X-T18** service step in disabled mode: the ordinary dispatcher object is never invoked (spy) and, if
  invoked directly, raises `CodexCliDispatchError("...EXECUTABLE_DISABLED")`; `build_dispatcher(rt, {})` (non-service)
  still raises `CodexDisabled` (X-T9).

---
## 6. Work packages

Legend: **[P-LIST]** file in `FORBIDDEN_RELATIVE` (`security/scope_guard.py:67-103`) / registry `SOURCE_ARTIFACTS`;
**[P-DIR]** other file under `core/`, `security/`, `infrastructure/`. Every PR touching either carries the Decision 47
record (plus 48 for WP-P1, 49 for WP-X, 50 for the V9 evidence) and a Decision section; draft PR, branch only, never
master, no merge to master. OS column: **W** = Windows and Linux hermetic; **L** = Linux non-root (skip elsewhere with a
reason); **LR** = Linux root (VM clone / CI-root only; skip otherwise). "Suite green" = `python -m pytest -q` from
`01-CORE-ENGINE/` on Windows and on clean Linux, after-failures ⊆ before-failures on the same machine, counts recorded.

**Base (r2, BF-a / S-3):** every WP branches from **`m1/host-pins` at `45430f1`**; each PR records its base. Branch
names (r2, BF-b): WP-A `b6r1/a-layout-v2`, WP-P1 **`b1/p1-sweep-preflight`**, WP-X **`b1/codex-disabled`**, WP-D
`b6r1/d-enroll`, WP-B `b6r1/b-state-writer`, WP-C `b6r1/c-r1-client`, WP-E `b6r1/e-ops-runbook`.

**Stacking (Council CQ-8, exact text):**
> Keep `b6r1/integration` local and unpushed. Stack approved work-package commits linearly in the order A → P1 → X → D
> → B → C → E using rebase or cherry-pick. Re-review any content changed during stacking. Record the exact integrated
> commit used for review and VM proof. Remote work ends at draft PRs. No merges and no changes to master.

Procedure: `b6r1/integration` is created at `45430f1`. After a WP's independent Opus review PASS, its commits are
cherry-picked (or the WP branch rebased onto the current integration tip and fast-forwarded) onto `b6r1/integration`;
no merge commit is ever created (`git log --merges 45430f1..b6r1/integration` must be empty). A WP whose content changes
while stacking (conflict resolution, e.g. the adjacent P1/X hunks in `bootstrap.py preflight()`) gets that delta
re-reviewed before the next WP stacks. Later WPs branch from the integration tip named below. The integrated review (O-8)
and both VM clones use one recorded integration commit. Draft PRs are opened per WP (stacked bases) and carry: Decision 47
(+48/49/50 as applicable), a Decision section, the five CQ-7 deviations (typed writer instead of NTI non-owner reads and
the journal-mode switch; B6 store kept at `/srv/jarvis/safety`; `SWEEP_PASS` instead of observe/publish; R2/R3 deferred;
recovery and F-108 refused in R1), the R1 amendment of Decision 24's reason (O-6, N-12), and the order "#83 before #84"
(O-6, N-12). No merge, no master.

Parallel waves: Wave 1 = A, P1, X (each from `45430f1`; already in progress). Wave 2 = B, D (from integration after A).
Wave 3 = C (from integration after A, P1, X, D, B). Wave 4 = E (from integration after C; may draft runbook text earlier
from section 8). (r3.0) WP-I: on the integration branch `b6r1/integration-final` after E; independently reviewed
before any A27i or V9 proof.

File-overlap control (re-checked for r2): `core/bootstrap.py`: P1, X, C (linear; X rebased on P1, C on both);
`core/route_entrypoint.py`: X, then C; `core/reconciliation_sweep.py`: P1, then C; `core/f108_supervision.py`: X, then C;
`security/exec_verify.py`: X only (code); its protection-list entries are added by C in `scope_guard.py`/registry;
`tests/test_bootstrap.py`: P1 only (C adds new test files only); `tests/test_route_entrypoint.py`: P1 only;
`tests/test_reconciliation_scheduler.py`: P1 only; `tests/test_cp13_proposal.py`: X only; `tests/_cp0708_service_worker.py`:
A only (B, C, D read it); `deploy/cp0708/README.md`: D (enrollment text), then (r3.0) WP-I (interlock text only); `deploy/cp0708/jarvis-death-check`,
`jarvis-restart-block-check`, `10-cp0708-interlock.conf`, `jarvis-halt-alert@.service`: (r3.0) WP-I only;
`security/scope_guard.py`, `security/protected_state_registry.py`: C only; `HARDWARE_RUNBOOK.md`,
`tests/test_deploy_runbook_sync.py`, every env/unit file, `deploy/nightshift/*`, `deploy/wsl/*`, `deploy/sandbox/*`
checks: E only (r3.0: except the interlock runbook text of Stages 5b, 9, 9i, 12, 13 and 15, which WP-I owns). WP-B's
unit files under `deploy/state/` are created by B and only mirrored (not edited) by E. No other file is in two WPs
(r3.0: `deploy/cp0708/README.md`, `HARDWARE_RUNBOOK.md` and `tests/test_cp0708_enroll.py` are shared with WP-I, which
changes only the interlock README and runbook text, D-T27 and the death-check LF hash pin).

### WP-A `b6r1/a-layout-v2` (size M) - versioned B6 layout (protocol 2, reader role)

Depends on: nothing. Files:
- `core/safety_binding.py` **[P-LIST]**: `MANIFEST_FIELDS` unchanged (protocol 1); add `MANIFEST_FIELDS_V2 =
  ("protocol_version","installation_id","db","witness","halt","daemon_uid","store_gid","reader_uid","mount_policy")`,
  `MANIFEST_FIELDS_BY_PROTOCOL = {1: MANIFEST_FIELDS, 2: MANIFEST_FIELDS_V2}`, `STORE_MODE = {1: 0o1770, 2: 0o1771}`;
  `load_binding()` reads `protocol_version` first (`type is int`, in {1,2}), then `read_record` with that protocol's exact
  fields; protocol 2: `reader_uid` `type is int`, > 0, ≠ `daemon_uid`; other rules (`:510-520`) unchanged for both.
  `SafetyBinding` gains trailing fields `protocol: int = 1`, `reader_uid: Optional[int] = None` (existing positional
  constructions stay valid). `store()`: protocol 1 keeps the existing call `pin_directory(self.db.parent,
  writable_group=self.gid, mount_policy=self.mount_policy)` with no `store_mode` argument (r2, BF-f: an existing
  exact-arguments test pins that call); protocol 2 adds `store_mode=STORE_MODE[2]`. `pin_directory(..., store_mode=0o1770)`
  (default unchanged, so `jarvis-death-check`'s marker pin keeps today's behaviour):
  `store_mode` must be in `STORE_MODE.values()` else `BindingError`; the store branch (`:390-392`) compares
  `mode != store_mode`. New `require_reader()`: Linux only; `protocol == 2` else `BindingError("reader role requires
  protocol 2")`; `os.getresuid() == (reader_uid,)*3`; `store_gid` not in `os.getresgid()` and not in `os.getgroups()`;
  CapEff/CapPrm/CapAmb all 0 (same parser as `:446-455`). New `manifest_bytes(*, protocol, db, daemon_uid, store_gid,
  reader_uid)`: protocol must be 2; returns `canonical` of `MANIFEST_FIELDS_V2` with a fresh `secrets.token_hex(16)`,
  `witness = db + ".witness"`, `halt = /etc/jarvis/HALT`, `SELF_BIND`; validates via the same rules as `load_binding`.
  File modes for DB/witness/sidecars are unchanged for both protocols (`:462,476,480-481`).
- `core/safety.py` **[P-LIST]**: additive only: `def process_latch(reason)` and `def process_latch_reason()` (module level,
  under `_LATCH_LOCK`, set-once, same global `_LATCH_REASON`); `KillSwitch._latch` delegates to `process_latch`. No other
  line changes (reviewer checks the diff).
- `tests/_cp0708_service_worker.py`: `setup_enrollment(..., protocol=1, reader_uid=None)` backward-compatible parameter,
  **and** (r2, review WP-A note) a protocol-2 reader fixture (`setup_reader(...)` / reader-role emulation used later by
  WP-C and WP-D read-only; B, C and D never edit this file).
- `tests/test_safety_layout_v2.py` (new; holds A-T1..A-T12 including A-T10, BF-f).
- **r2.1 (N-r2-2), accepted explicitly:** `load_binding` handling of an unknown `protocol_version` by parsing with the
  protocol-1 field set and then refusing (equivalent fail-closed outcome; A-T3 still requires `BindingError` for 3, `"2"`,
  `True`); the additive helpers `MappingProxyType`-frozen `STORE_MODE`/field maps, `store_mode_for(protocol)`, and
  validating `store_mode` before the Linux platform check in `pin_directory` (still raises `BindingError`).

| # | Test | OS | Expected |
|---|---|---|---|
| A-T1 | protocol-1 manifest parses exactly as before (all fields equal; `protocol == 1`, `reader_uid is None`) | W | pass |
| A-T2 | protocol-2 manifest (9 fields, order above) parses; `reader_uid` set; `digest` = sha256 of raw | W | pass |
| A-T3 | protocol-2 refusals: missing `reader_uid`; `reader_uid == daemon_uid`; 0, -1, `True`, `"1001"`; extra field; field order changed (non-canonical); `protocol_version` 3, `"2"`, `True` | W | each `BindingError` |
| A-T4 | protocol-1 manifest carrying `reader_uid` | W | `BindingError` |
| A-T5 | store mode selection: protocol 1 → `0o1770`, protocol 2 → `0o1771`; `pin_directory(store_mode=0o1775)` and `0o777` → `BindingError` | W (unit of the selection) + LR (real `pin_directory` on root-owned tmp trees under a root-owned 0755 dir on `/`: 1771 accepted for p2, refused for p1; 1770 accepted for p1, refused for p2; 1775/1777/0771 refused) | pass |
| A-T6 | `require_reader`: exact uid, not in store gid, caps 0 → ok; supplementary store gid → refuse; resuid mismatch → refuse; protocol-1 binding → refuse; CapEff ≠ 0 → refuse | L (seams for `getresuid`/`getgroups`/status reader) | pass |
| A-T7 | `manifest_bytes(protocol=2, ...)` is canonical, round-trips through the parser, id 32 hex, `SELF_BIND`; `protocol=1` → `BindingError` | W | pass |
| A-T8 | `process_latch` set-once; `KillSwitch._latch` delegates; existing latch tests unchanged | W | pass |
| A-T9 | DB/witness/sidecar policies identical for both protocols (`db_inventory`, `read_witness`) on emulated stores | W | pass |
| A-T10 | in `tests/test_safety_layout_v2.py` (not by editing `test_cp0708_maintenance.py`): the boundary sequence of `test_maintenance_boundaries_keep_fresh_process_halted` repeated on a protocol-2 emulated store (helper `inventory`, `stage_armed_witness`, `_transition` work unchanged) | W | pass |
| A-T14 | protocol-1 `store()` calls `pin_directory` with exactly the pre-existing arguments (no `store_mode`); protocol-2 passes `store_mode=0o1771` | W | pass |
| A-T11 | helper byte-identity: SHA-256 of `git show <base>:01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance` (or the file with CRLF→LF) == `c44a39ce...784552` | W | pass |
| A-T12 | a protocol-2 manifest read by `KillSwitch` in a process whose uid ≠ `daemon_uid` → `status()` halted `fail_closed` (downgrade to legacy mode fails closed) | L | pass |
| A-T13 | all existing tests (`test_cp0708_*`, `test_h0.py`, `test_halt_parent.py`, `tests/platform/_b6_test_binding.py` users, every `enroll_runtime` user) pass unchanged | W+L | pass |

PASS (reviewer-checkable): diff limited to the four files; `git diff` of `core/safety.py` shows only the two functions and the
`_latch` delegation; `KillSwitch.status/trip/binding_report/enforcement_report` bodies byte-identical; helper unchanged;
A-T1..A-T14 pass; suite green.

### WP-P1 `b1/p1-sweep-preflight` (size S) - Decision 48

Depends on: nothing (base `45430f1`). Files: `core/bootstrap.py` **[P-LIST]** (role argument, metadata, docstring);
`core/reconciliation_sweep.py` **[P-DIR]** (literal at `:129`, docstrings `:9-12`, `:36-38`); `tests/test_preflight_roles.py`
(new); `tests/test_reconciliation_scheduler.py` (adapt the four preflight doubles at `:234,275,323,360` to accept and
assert `role="reconciliation_sweep"`); `tests/test_route_entrypoint.py` (payload-role and reuse regressions only);
**`tests/test_bootstrap.py`** (r2, S-4/BF-c: preflight test doubles only, e.g. the zero-argument lambda in
`test_f109_supplied_runtime_keeps_bindings_and_normal_preflight`, `:1133,:1143`, must accept `role=`).
Builder deviations decided (r2, BF-c): (i) the runbook Stage 9b text is left to WP-E: **accepted** (E owns the runbook);
(ii) the shared `tests/test_bootstrap.py` double change: **accepted**, listed above; (iii) one P1-T3 parity case fakes the
HALT status instead of a real HALT file: **accepted on condition** that the PR names the existing test that exercises a
real HALT file through the kernel (e.g. `tests/test_halt_parent.py` / `test_cp0708_*` fresh-process cases) and that the
faked case asserts the exact blocker text `kill switch halted: ...`.

| # | Test (= P1-G0 §6 item) | OS | Expected |
|---|---|---|---|
| P1-T1 | default compatibility: `preflight()` == `preflight(role="full")` in checks, blockers, verdicts; only additive keys differ (§6.1) | W | pass |
| P1-T2 | resource matrix: read-only workspace blocks full, not sweep; unwritable data blocks both; `workspace_writable` reported honestly (§6.2) | W | pass |
| P1-T3 | safety parity for full, sweep and invalid role: HALT, advisory KillSwitch, advisory ScopeGuard, audit failure, root, bad topology each still block (§6.3) | W | pass |
| P1-T4 | unknown roles: typo, `""`, `None`, `True`, `[]`, `{}`, `object()`, `"Reconciliation_Sweep"`, str subclass → blocker `unknown preflight role`, full requirements, `role None`, `role_valid False`, never `go` (§6.4) | W | pass |
| P1-T5 | autonomy regression: OBSERVE vs non-OBSERVE changes only the reported field (§6.5) | W | pass |
| P1-T6 | payload cannot select role: `role`, `preflight_role`, nested in step/dispatcher/recovery → route still refuses on read-only workspace before any store construction (§6.6) | W | pass |
| P1-T7 | no persistent weakening: sweep-role preflight then route on the same `rt` → full checks (§6.7) | W | pass |
| P1-T8 | entrypoint binding: `run_one_sweep` passes exactly the literal; doubles assert it; refusal → no store open, no heartbeat (§6.8) | W | pass |
| P1-T9 | constructor coverage: cold/warm stores, lock-file creation, unavailable store → no heartbeat (§6.9) | W | pass |
| P1-T10 | regression suites bootstrap/sweep/route/continuous-cycle unchanged (§6.10) | W | pass |
| P1-T11 | (r2.3, Council Q2, exact text:) P1-T11 shall keep both AST checks. The sole production call supplying any argument to `.preflight` in the census shall be `rt.preflight(role="reconciliation_sweep")` in `core/reconciliation_sweep.py::run_one_sweep`. The literal census may admit one additional occurrence, the exact module-level declaration `SWEEP_ROLE = "reconciliation_sweep"` in `core/state_protocol.py`. Scope the exception to that assignment and continue to fail on parse errors. Keep `PREFLIGHT_ROLE*` names confined to `core/bootstrap.py`. In production, permit `SWEEP_ROLE` only in the protocol declaration, its `SWEEP_PASS` schema validator and, when WP-C is added, as the fixed wire value in `StateClient.sweep_pass`. Review those uses and reject any use for preflight role selection. | W | pass |

PASS: only the listed files changed; blocker wording for unchanged conditions byte-identical; the role literal census
is as stated in the r2.3 P1-T11 row (Council Q2 exact text replaces the r2 clause "the `role` literal appears once in
production code"); P1-T1..T11 pass; suite green; Stage 9b confinement text untouched.

### WP-X `b1/codex-disabled` (size S) - Decision 49

Depends on: nothing (base `45430f1`; stacked after P1, so the adjacent `preflight()` hunks are resolved and re-reviewed
then). Files: `security/exec_verify.py` **[P-DIR → protected from this WP on (CQ-5); listed by WP-C]** (`DisabledExecutable`,
`ExecutableBinding.disabled = False`); `core/bootstrap.py` **[P-LIST]** (`:200` selection, `executable_security["codex"]`,
`main()` line); `core/route_entrypoint.py` **[P-DIR]** (refusal layer 1, `build_dispatcher` layer 2, `CodexDisabled`);
`core/f108_supervision.py` **[P-DIR]** (refusal, non-service steps only); `tests/test_codex_disabled.py` (new);
**`tests/test_cp13_proposal.py`** (r2, BF-d: the expected `executable_security` dict at `:103` gains `"codex": "REFUSED"`).
The builder's `_codex_executable` helper and `CODEX_DISABLED_VALUE` constant are accepted (equivalent to 5.2). Deviations
decided in 5.2 (BF-d).

| # | Test | OS | Expected |
|---|---|---|---|
| X-T1 | `JARVIS_CODEX_BIN=disabled` → `rt.codex_executable.disabled`; no `executable configuration` blocker from Codex; `executable_security.codex == "DISABLED"` | L (real root-owned systemctl or `/bin/true` binding) | pass |
| X-T2 | same on Windows: systemctl binding still refuses `FD_EXEC_UNAVAILABLE` → blocker present (systemctl keeps full checks) | W | pass |
| X-T3 | unset, `""`, `Disabled`, `DISABLED`, `" disabled"`, `"disabled\n"`, `off`, `none`, `/disabled` → `INVALID_EXECUTABLE_CONFIG` or `FD_EXEC_UNAVAILABLE` blocker as today | W | pass |
| X-T4 | `JARVIS_SYSTEMCTL_BIN=disabled` → `INVALID_EXECUTABLE_CONFIG` blocker | W | pass |
| X-T5 | `DisabledExecutable.verify()` returns None; `open_bound()`/`run()` raise `ExecutableRefusal("EXECUTABLE_DISABLED")` | W | pass |
| X-T6 | `CodexCliDispatcher(executable=DisabledExecutable(), ...)` call → `CodexCliDispatchError` containing `EXECUTABLE_DISABLED`; spy: no `subprocess.run`/`Popen` | W | pass |
| X-T7 | `f108_output.managed_run(DisabledExecutable(), ...)` → `ExecutableRefusal`, no `Popen` | W | pass |
| X-T8 | `run_one_step` disabled, non-service step, preflight faked go → `dispatched False`, `refused "CODEX_DISABLED"`; no ledger file, no audit row, `build_dispatcher`/`MissionRunner` not called | W | pass |
| X-T9 | `build_dispatcher(rt, {})` disabled → `CodexDisabled` | W | pass |
| X-T10 | F-105 in both modes: `dispatcher.codex_bin` / `recovery.systemctl_bin` → `EXECUTABLE_OVERRIDE_FORBIDDEN` (precedes the disabled refusal) | W | pass |
| X-T11 | service-bearing step in disabled mode is NOT refused by `CODEX_DISABLED` and still routes only to `recovery_dispatcher` | W | pass |
| X-T12 | `continuous_cycle` step under disabled mode → non-dispatch result, no exception; the current "preflight refused" wording is asserted and recorded as the disclosed mislabel (5.2 BF-d (iii)) | W | pass |
| X-T13 | allowlist: production constructions of `CodexCliDispatcher` only in `route_entrypoint.build_dispatcher`; `ExecutableBinding` consumers only `bootstrap`, `codex_cli_dispatcher`, `f108_output`, `recovery_executor` | W | pass |
| X-T14 | `main()` prints `codex dispatch: DISABLED (every Codex dispatch path refuses)`; `checks` key set unchanged | W | pass |
| X-T15 | f108 supervision disabled, non-service step → `F108_CODEX_DISABLED` before any store open; service step → not refused by this check | W | pass |
| X-T16 | `tests/test_cp13_proposal.py` route F-105 case: report `executable_security == {"mode":"REFUSED","residual_risk":"NONE_EXECUTED","codex":"REFUSED"}` | W | pass |

PASS: listed files only; `ExecutableBinding` logic unchanged except the class attribute; X-T1..T18 pass (X-T17/X-T18
per the r2.1 decision in 5.2); suite green.

### WP-D `b6r1/d-enroll` (size M) - B6 enrollment command

Depends on: WP-A (branch from integration after A). Files: `deploy/cp0708/jarvis-safety-enroll` (new; root-executed,
safety-critical, not ScopeGuard-listed per Council Q6); `deploy/cp0708/README.md` ("Ceremony gates": the enroll CLI
implements P1 at protocol 2 with operator-attested INTENT, custody/quiescence attestation and fresh-host B0 inventory;
M1, C1, release, backup/restore and the signed off-host adapter remain unimplemented; exact LF SHA-256 of the new file
recorded after review; (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 7: the r2 "Layout v2 incompatibility" README requirement is
retired; the README's interlock text belongs to WP-I and states "The cp0708 layout-v2 restart interlock guards `jarvis-platform.service` only.");
`tests/test_cp0708_enroll.py` (new, hermetic); `tests/test_cp0708_enroll_linux.py` (new, LR).
`deploy/cp0708/jarvis-safety-maintenance` unchanged. (r3.0) `deploy/cp0708/jarvis-death-check` and the other interlock
files belong to WP-I; the r2 assignment "owned here: documented + D-T27, no code change" is withdrawn. Seams (monkeypatched in tests, F10): `_require_root`, `_lock_anchor`,
`_list_store`, `_require_app_acl_free`, `_machine_id`, `_accounts`, `_writer_inventory(proc_root, systemctl, spool_root)`,
`_as_daemon`, `_env_file`.

| # | Test | OS | Expected |
|---|---|---|---|
| D-T1 | non-root (euid 1000) | W | exit 1 `REFUSED: must run as root`, nothing written |
| D-T2 | euid 0 with real uid ≠ 0; egid ≠ 0 | W | exit 1, nothing written |
| D-T3 | prepare with existing `[manifest, INSTALLED, db, wal, shm, journal, witness, store_other_entry, manifest_tmp, data_default_db, data_default_wal, state_default_db, state_default_symlink]` | W | manifest → exit 1 (Pb); defaults → exit 1 naming path; others → exit 4; nothing written |
| D-T4 | prepare and commit with HALT absent (fixture initialized without HALT, Council Q3) | W | exit 1 `HALT absent or unverifiable`; HALT never created |
| D-T5 | RESTART_BLOCK own deterministic bytes vs other bytes vs 0600 partial | W | own → continues to PREPARED; other/partial → exit 4 |
| D-T6 | prepare happy path | W | exit 0; manifest protocol 2 with reader uid; printed `manifest_sha256` == file hash; printed `intent_sha256` == sha256(canonical INTENT); RESTART_BLOCK present; DB/witness/INSTALLED absent |
| D-T7 | second prepare | W | exit 1 (Pb), nothing written |
| D-T8 | commit bad attestations `[manifest_sha, intent_sha, intent_utc, no_custody, no_continuous_custody, no_prior_flag, no_custodian_confirmation, bad_custodian_hex, empty_authorization, authorization_201_chars]` | W | exit 1; INSTALLED absent; no DB |
| D-T9 | B0 findings `[daemon_uid_process, reader_uid_process, saved_uid, fs_uid, store_gid_group, gid_member, second_primary_gid_account, unit_active[each of 12], unit_enabled, writer_socket_enabled, halt_alert_instance_active, cron_daemon, cron_reader, linger_daemon, linger_reader, atjob, interlock_libexec_present, interlock_record_present, interlock_dropin_present]` | W | exit 1, findings listed, nothing written |
| D-T10 | account checks `[daemon_has_supplementary, reader_in_store_gid, stateread_extra_member, reader_equals_daemon, passwd_vs_nss_mismatch]` | W | exit 1 |
| D-T11 | commit happy path | W | exit 0; last line starts `ENROLLED installation_id=` and contains `protocol=2`; `_read_db == (1,"ACTIVE","ARMED")`; witness `{1,id,1,ARMED}`; INSTALLED == INTENT; HALT bytes/identity unchanged; fresh-process worker exits 78 with sources exactly `{halt_file}`; enrollment proven by DB and witness read-backs and fresh status with HALT the sole source (Council Q3: no synthetic HALT removal) |
| D-T12 | crash then resume (injected exceptions) `[after_intent, after_db_create, p1_before_wal, p1_after_wal_switch_sidecars_left, p1_before_commit, after_p1_commit_before_close, witness_before_replace, after_witness, active_before_commit, active_crash_sidecars_left, after_active, before_verify]` | W | exit 3 naming step and state; HALT present; fresh worker 78; same command → exit 0, end state == D-T11 |
| D-T13 | unrecognized states `[installed_other_bytes, installed_partial_0600, db_root_root_0600, journal_present, witness_tmp_left, witness_tripped, epoch2, active_without_witness, foreign_entry, nonempty_bad_schema, manifest_uid_mismatch, manifest_protocol1, manifest_same_as_root]` | W | exit 4 (manifest_* → exit 1); no file changed |
| D-T14 | no production reference: grep `core/ security/ infrastructure/ capabilities/ jarvis_platform/ tools/` (excluding `deploy/cp0708/`) for `jarvis-safety-enroll`, `jarvis-safety-maintenance`, `_as_daemon` | W | no hits |
| D-T15 | HALT never written: spy on `Directory.publish/unlink/replace`, `os.unlink`, `os.replace`, `assert_flag`; names written only RESTART_BLOCK, manifest, INSTALLED, db, witness (allow `publish`'s own temp unlink, N4); AST: no `"HALT"` literal reaches a write/unlink; fd-count spy: `_as_daemon` called with only the lock fd pinned | W | pass |
| D-T16 | real `_as_daemon` without privilege (`skipif` not Linux or euid 0) | L | `setresuid` fails; parent exit 3/4 by state read; nothing changed |
| D-T17 | real child identity: daemon child resuid/resgid = manifest, caps 0, CapInh 0, `require_daemon` ok; reader child `require_reader` ok, store open EACCES | LR | pass |
| D-T18 | usage `[no_subcommand, unknown, extra_arg, bad_hex, missing_required, db_flag_given]` | W | exit 2, nothing written |
| D-T19 | kernel private API pinned: signatures of `safety._verify_open`, `_trip_sidecars`, `_sqlite_descriptor_identities`, `_read_db`, helper `_transition`; plus SHA-256 of `core/safety.py` and `core/safety_binding.py` recorded as a re-review trigger (F6.3) | W | pass |
| D-T20 | embedded `HELPER_SHA256` == git-blob hash; a modified helper → exit 1 before any import of `core` | W | pass |
| D-T21 | verify: S5 → exit 0 `VERIFIED`; S3 → exit 1 `NOT ENROLLED (state S3)`; other → 4; nothing written (F12 definition) | W | pass |
| D-T22 | anchor lock held → exit 1 | L | pass |
| D-T23 | real SIGKILL resume (F1 fix 4; r2.2 per Council D-1 proof conditions, see 7.2 A7): on a root-owned tmp anchor/store (test monkeypatches `binding.ANCHOR`; never `/etc/jarvis`), `_as_daemon` fn kills itself (a0) immediately after the successful step-10 WAL pragma and before the schema read, (a) after the schema read (existing post-read point), (b) after the P1 COMMIT before close, (c) after the ACTIVE COMMIT before close; then `cmd_commit` again | LR | exit 3 at S2 for (a0) and (a), exit 3 at S3 for (b), exit 3 at S5 for (c); for each case the interruption state and inventory are recorded, then the same commit invocation returns exit 0 at the D-T11 end state and `verify` returns `VERIFIED`, with HALT present and RESTART_BLOCK verified; the rollback-journal fixture → exit 4 with inventory unchanged |
| D-T24 | `suid_dumpable == 1` → exit 1; 0/2 → recorded in evidence; `ptrace_scope` 0 or missing → exit 1; 1/2/3 → recorded | W | pass |
| D-T25 | env file `JARVIS_DATA`/`JARVIS_STATE` non-default → exit 1; absent → ok | W | pass |
| D-T26 | evidence record contains `"acknowledgement":"operator-attested"`, `"custody":"attested-not-verified"` and the custodian-confirmation hash; no on-host file created | W | pass |
| D-T27 | (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 7; replaces the r2 layout-v2 incompatibility test) redesigned death-check: protocol-2 acceptance control (a protocol-2 emulated binding is accepted and the protocol-2 paths run) and protocol-1 refusal control (a protocol-1 binding is refused, fail closed, exit 1); the C8 installed-artifact refusal controls stay in D-T9 unchanged; the reviewed death-check LF hash pin is updated to the reviewed bytes; built by WP-I | W (emulated) | pass |
| D-T28 | verify child #1 asserts `jarvis-state` store writes stay possible (store, db, witness, live sidecars writable); child #2 asserts reader `stat` of live sidecars succeeds and reads fail | W (emulated) + LR | pass |

PASS: only the four listed files plus no change to the helper (`git diff` empty; r3.0: the death-check is WP-I's); D-T1..T28 pass (T16/T17/T22/T23 may skip on
Windows only); the enroll file contains no `CREATE TABLE`, `INSERT`, `UPDATE`, no manifest construction of its own
(manifest bytes only from `binding.manifest_bytes`), `canonical(` only for the deterministic RESTART_BLOCK fields and the
INTENT rebuild; every write path is a helper/kernel primitive (reviewer maps each write to R1-R17); suite green.

### WP-B `b6r1/b-state-writer` (size L) - protocol and writer

Depends on: WP-A. Files: `core/state_protocol.py` **[P-DIR, added to P-LIST by WP-C]** (constants, verb table with socket and
exact arg schema, canonical encode/strict decode, `recvmsg` with `MSG_TRUNC`/`MSG_CTRUNC` checks, `SCM_CREDENTIALS`
pack/parse (`struct ucred` = 3×int32), error codes, exceptions `StateWriterUnavailable`, `StateWriterUncertain`,
`StateWriterRefused`, `StateWriterUnauthenticated`); `core/state_writer.py` **[P-DIR, added to P-LIST by WP-C]** (server
per section 3: `main()`, startup checks 3.10, listeners from `LISTEN_FDS`/`LISTEN_FDNAMES` (no `systemd` Python
package; parse the env per `sd_listen_fds(3)` and verify `LISTEN_PID == os.getpid()`), verb handlers, `_safety_components`,
the status supervisor (3.10 startup order; replaces r1's in-thread `_status_child` fork), the pidfd admission of 3.2(3)
(poll-based, B-1), the publication step of 3.8(g), the size caps and overflow refusal of 3.4/3.4a, SWEEP_PASS body; because the writer must not import `core.reconciliation_sweep` (it imports
`core.bootstrap`/`core.mission_runner`), it carries its own `_load_failure_counts`/`_save_failure_counts` with the same
resource key `recovery_sweep_failure_counts` and the same CAS semantics as `reconciliation_sweep.py:93,104-121`, pinned
by B-T25); `deploy/state/jarvis-state-writer.socket`, `deploy/state/jarvis-state-writer.service`
(text exactly as section 8 Stage 5c); `deploy/apparmor/jarvis-state` (section 8 Stage 5c rules, incl. the r2
`ptrace_scope` read rule); `tests/test_state_protocol.py`, `tests/test_state_writer.py` (hermetic, injected
transport/creds/proc seams), `tests/test_state_writer_linux.py` (L/LR), `tests/test_apparmor_profile_static.py`,
`tests/fixtures/state_units/` (r2, N-7: the expected unit texts embedded here; B-T23 compares the deploy files with this
fixture; WP-E's E-T1 then ties the runbook blocks to the same files).

| # | Test | OS | Expected |
|---|---|---|---|
| B-T1 | verb table == exactly the 17 verbs of 3.4 (r2.1: + `AUDIT_RECORD_OUTCOME_OVERSIZE`, `LEDGER_COMPLETE_OVERSIZE`) with their sockets; no name contains ARM/RESET/RAISE/DELETE/CLEAR/SET/BEGIN/REWRITE | W | pass |
| B-T2 | framing: non-canonical, extra/missing key, wrong type, non-ASCII, depth 7, bad id → `ERR_MALFORMED`; unknown verb → `ERR_UNKNOWN_VERB`; wrong socket → `ERR_WRONG_SOCKET`; no store change | W | pass |
| B-T3 | sizes: a 196608-byte request is received whole; a 196609-byte request → `MSG_TRUNC` detected → refused; `payload` of 131072 canonical bytes accepted, 131073 → `ERR_TOO_LARGE`; `reason` 16384 chars accepted, 16385 refused; reply > 196608 → `ERR_REPLY_TOO_LARGE`; socket buffers verified ≥ 2 × cap | L (real socketpair SEQPACKET) | pass |
| B-T3b | Unicode: decoded non-ASCII strings (e.g. Devanagari, emoji) in `reason`/`payload` round-trip exactly; raw non-ASCII wire bytes → `ERR_MALFORMED`; a lone surrogate (`\ud800`) → `ERR_MALFORMED` | W | pass |
| B-T4 | replay of an id → `ERR_REPLAY`, no second row | W | pass |
| B-T5 | server peer: `SO_PEERCRED` uid ≠ reader uid (injected) → `ERR_PEER`; uid 0 → refused; request without `SCM_CREDENTIALS` → refused; creds uid ≠ peercred uid → refused | W (injected) + LR (real forked `setresuid` peers) | pass |
| B-T6 | `AUDIT_RECORD` all 4 phases append rows with actor `jarvis-peer:<actor>`; `verify_chain` intact; over-cap field / extra key / bad phase → no row | W | pass |
| B-T7 | `AUDIT_VERIFY`, `AUDIT_READ_RECENT` (limit 0/201 refused), `AUDIT_READ_BY_CORRELATION` (51 ids refused) | W | pass |
| B-T8 | `AUTONOMY_LOWER` to higher level → `ERR_AUTONOMY_RAISE`, level unchanged; lower ok; `by` prefixed | W | pass |
| B-T9 | ledger verbs mirror `IdempotencyLedger` results; `lease_seconds`/`max_attempts` args → `ERR_MALFORMED`; no BEGIN path exists | W | pass |
| B-T10 | `SAFETY_STATUS` on emulated protocol-2 stores: fields and order exactly 3.6; never sets the writer latch; DB/witness errors reported per field | W | pass |
| B-T11 | `TRIP`: both sinks confirmed → `TRIPPED`, `updated_by == "jarvis-peer:<by>"`; writer latched after; subsequent `SAFETY_STATUS` `writer_latched true`. (r2.3, Council Q1, exact text:) Exercise `StateWriter.handle` on the control path with canonical, in-cap frames that bypass client normalization. Cover overlength `reason` and `by`, escaped lone surrogates in both fields and NUL in `by`. With healthy sinks, require `TRIPPED`, verify the persisted DB and witness at the same epoch, and assert the exact normalized writer latch reason and prefixed DB `updated_by`. Cover exact-limit strings and verify that wrong types, malformed or over-cap frames, wrong socket, unauthenticated peers and replay still refuse without a trip. | W (emulated) + LR (real store on clone fixture) | pass |
| B-T12 | `SWEEP_PASS` peer binding negatives: wrong cgroup, pid mismatch with creds, pidfd `POLLIN` before or after the cgroup read (exited), fdinfo `Pid:` changed or `-1`, unreadable cgroup, `ENOPROTOOPT`/`EINVAL` (unsupported pidfd) → `ERR_SWEEP_PEER`, no store touched; no code path calls `pidfd_send_signal` (AST check) | W (seams) + LR | pass |
| B-T12b | **cross-UID positive path (B-1, CQ-3):** on clone A with HALT present, a transient `systemd-run --unit=jarvis-reconciliation-sweep.service --uid=jarvis --gid=jarvis` peer (installed unit not loaded) sends `SWEEP_PASS` to the real writer (uid jarvis-state, empty capability set) → `refused: HALTED` (peer **accepted**, status check #1 saw HALT), never `ERR_SWEEP_PEER`; the same request from a plain `sudo -u jarvis` shell → `ERR_SWEEP_PEER` | LR (clone A step A20b) | pass |
| B-T13 | `SWEEP_PASS` halt: writer latched → `HALTED`; status verdict halted → `HALTED`, no store touched; HALT appears between check #1 and check #2 (seam) → `HALTED_DURING_PASS`, heartbeat generation unchanged | W | pass |
| B-T14 | `SWEEP_PASS` accepted: heartbeat `last_swept_at` = writer pass-start clock; request with a time field → `ERR_MALFORMED`; second pass same peer or < 150 s → `ERR_SWEEP_RATE`; `ptrace_scope` reads 0, missing, or non-integer → `ERR_SWEEP_PEER` (S-7) | W | pass |
| B-T15 | `SWEEP_PASS` requires `verify_chain` intact and autonomy readable | W | pass |
| B-T16 | trip priority: 64 idle `control.sock` connections + 200 idle `state.sock` connections, then `TRIP` lands within 2 s | L | pass |
| B-T17 | rate limit: 101st request in a burst → `ERR_RATE`; refusal log lines rate-limited | W | pass |
| B-T18 | writer SIGKILL mid-`AUDIT_RECORD`: client gets `StateWriterUncertain`; after restart next append ok; `verify_chain` intact | L | pass |
| B-T19 | import closure of `core.state_writer`: no `capabilities.*`, `jarvis_platform.*`, `core.codex_cli_dispatcher`, `core.f108_*`, `core.recovery_executor`, `security.exec_verify`, `core.mission_runner`, `subprocess` | W | pass |
| B-T20 | startup refusals: protocol-1 manifest, uid ≠ daemon_uid, state dir wrong mode, `LISTEN_PID` mismatch → exit 78, no listener served | W/L | pass |
| B-T21 | filename constants in the writer equal `core.mission_runner.LEDGER_FILENAME`, `RECOVERY_GUARD_FILENAME`, `infrastructure.persistent_guards.RECOVERY_CLAIM_STATE_FILENAME` (test-time import) | W | pass |
| B-T22 | AppArmor static: no allow rule with `x/ix/px/cx/ux/Px/Cx/Ux/pix/cix`; contains `audit deny /** x,`; contains `signal (receive) peer=unconfined,`; no `include <abstractions/`; no `capability` allow; contains `deny network inet,` and `deny network inet6,`; (r2.1, F-2) no unix rule with `create` and no rule other than the 8.4 list; negative control: the NTI r1 kit profile text fails | W | pass |
| B-T23 | unit static: `deploy/state/*.socket|.service` == the embedded fixture byte for byte (fixture text = section 8.4) | W | pass |
| B-T24 | real `SCM_CREDENTIALS` on replies over a real socket pair across a `setresuid` fork: client sees writer uid/gid | LR | pass |
| B-T25 | writer failure-count helpers produce the same rows as `core.reconciliation_sweep._load/_save_failure_counts` on the same store (test-time import) | W | pass |
| B-T26 | **status supervisor (S-1, CQ-3 child timeout):** supervisor is forked before any thread or SQLite connection (assert `threading.active_count() == 1` and no open SQLite fd at fork); 200 status checks while another thread hammers `SAFETY_STATUS`: no hang, no leftover child (`/proc/<supervisor>/task` and children reaped), verdicts correct; an injected child that sleeps 30 s is `SIGKILL`ed at 10 s, reaped, verdict `halted`; supervisor killed → next `SWEEP_PASS` `refused: HALTED` and writer exits 1; (r2.1, F-8) child that crashes, exits non-zero after writing `0`, writes nothing, writes two bytes or a byte other than `0`/`1`, or dies by signal → verdict `halted`; supervisor exits on EOF of the request pipe; the supervisor uses `os.pipe()` only (F-2) | L | pass |
| B-T27 | **publication races (CQ-3):** (a) `TRIP` issued while `SWEEP_PASS` is between check #2 and publication → either TRIP completes first and no heartbeat is written, or the heartbeat commits first and TRIP then latches; never a heartbeat after the latch is set; TRIP latency ≤ 2 s; (b) HALT created just before the (g) HALT read → no heartbeat; (c) `_LATCH_LOCK` unavailable for 2 s → `HALTED_DURING_PASS`; (d) (r2.1, F-3) campaign DB write-locked by another connection during publication → heartbeat write fails after ≈ 0.5 s, `HALTED_DURING_PASS`, no heartbeat, a concurrent TRIP completes within 2 s | W (seams + threads) | pass |
| B-T30 | (r2.1, CQ-12) `_complete_with_fingerprint` issues the same UPDATE text as `IdempotencyLedger.complete` (source comparison against `idempotency.py:325-330`); applied → `APPLIED` with `result_hash == fp`; wrong lease → `STALE_LEASE_IGNORED`, row unchanged; `AUDIT_RECORD_OUTCOME_OVERSIZE` validates `bytes > 131072` and 64-hex digest, stores actor `jarvis-peer-oversize:`; ordinary OUTCOME/COMPLETE result over the cap → `ERR_TOO_LARGE`; `AUDIT_READ_BY_CORRELATION` read-side truncation leaves stored rows byte-identical (F-4) | W | pass |
| B-T28 | **same-UID negative path (CQ-3):** on clone A, a `jarvis` process cannot write its pid to `/sys/fs/cgroup/system.slice/jarvis-reconciliation-sweep.service/cgroup.procs` (EACCES/EROFS), cannot `PTRACE_ATTACH` to a process in that unit (EPERM with `ptrace_scope` ≥ 1), cannot open `/proc/<pid>/mem` of it for writing (EACCES), and cannot `systemctl start` the unit (polkit/sudo denial) | LR (clone A step A20c) | pass |
| B-T29 | caps/overflow server side: every field cap of 3.4 refused one past the limit with `ERR_TOO_LARGE`, no row/state change | W | pass |

PASS: only listed files; writer imports per B-T19; no subprocess (only `os.fork` in the supervisor), no network; every
verb handler maps 1:1 to an owner-side call listed in 3.4; B-T1..T30 (incl. B-T3b, B-T12b) pass (L/LR on the clone);
suite green.

### WP-C `b6r1/c-r1-client` (size L) - R1 runtime wiring, SafetyReader, clients

Depends on: A, P1, X, D, B (branch from the integration tip after B). Files:
- `core/state_client.py` **[P-DIR → P-LIST]** (transport per 3.2 (CQ-2 text)/3.9; size checks and overflow rule 3.4a;
  wire table 3.4b with enum rebuild and payload normalization; `RemoteAuditLog` (`record_*` with the local defaults,
  `verify_chain`, `read_recent`, `read_by_correlation`, `close`; `conn` raises `StateWriterRefused`; attribute `db_path` =
  effective `JARVIS_AUDIT_DB`); `RemoteAutonomyDial(AutonomyDial)` overriding `__init__` (sets `db_path` = effective
  `JARVIS_AUTONOMY_DB`, `_broken = False`), `current` (errors → OBSERVE), `set_level` (`operator=True` → refused; else
  `AUTONOMY_LOWER`), `request_raise`/`pending_requests` → refused; `RemoteIdempotencyLedger` (`db_path` = `ledger_path(rt)`;
  `lookup`, `resume_action`, `claim` (non-default lease/attempts → refused client-side), `complete`, `fail`, `close`; `begin`
  → refused); `open_audit()`; `StateClient` (transport owner, `sweep_pass()`); **`r1_required()`** (r2, S-6): returns True
  if `JARVIS_STATE` is in the environment, else on Linux reads the manifest via `load_binding()` and returns True iff
  `protocol == 2`; `FileNotFoundError` for `/etc/jarvis` or the manifest → False; not Linux → False; any other error →
  raises `R1Undetermined` (callers refuse). If `r1_required()` is True and `JARVIS_STATE` is unset → typed refusal
  `R1_STATE_MISSING` at every client constructor: `Runtime.__init__` (raised as `StateConfigurationError("R1_STATE_MISSING",
  ...)` before any resource, F-109 pattern), intake `_open_audit` and halt check, morning report `_open_audit`,
  `jarvis_platform/__main__` daemon build, `ledger_factory`, `switch_for_environment` (treated as halted); none of them ever
  creates `<data>/jarvis_audit.db`). **r2.1 (F-5) order inside `r1_required()`:** (1) `JARVIS_STATE` set → True; (2) not
  Linux → False; (3) `os.lstat(MANIFEST_PROBE)` where `MANIFEST_PROBE = "/etc/jarvis/safety-manifest.json"`:
  `FileNotFoundError`/`NotADirectoryError` (file or parent missing) → False, with no `pin_directory` call; (4) present (any
  type) → `load_binding()`; protocol 2 → True, protocol 1 → False; (5) any other error → `R1Undetermined`. **Test-only
  seam:** `tests/conftest.py` (new, WP-C) has an autouse fixture that monkeypatches `core.state_client.MANIFEST_PROBE` (and
  the anchor used by `load_binding` in that call) to a tmp path that does not exist, unless a test is marked
  `@pytest.mark.real_manifest_probe`; production code has no environment or argument override (same pattern as the
  existing `binding.ANCHOR` patching in tests). C-T31 gains a case: a real-looking protocol-2 anchor at the default
  location (simulated via the seam) makes a legacy-mode test refuse only when it opts in, so the hermetic suite (and A28)
  does not depend on the host's `/etc/jarvis`.
- `core/safety_reader.py` **[P-DIR → P-LIST]** (`SafetyReader` per 1.4 (incl. the r2 normative paragraph)/3.6/3.7 with
  attributes `db_path` and `halt_file` (= manifest values), `bound_paths`, `_latch`, `status`, `assert_running`,
  `permits_new_work`, `trip`, `binding_report`, `enforcement_report`; does **not** subclass or call `KillSwitch` admission
  methods (S-9); `switch_for_environment(db_override, halt_override)` → SafetyReader in R1, KillSwitch in legacy).
- `core/bootstrap.py` **[P-LIST]**: R1 mode iff `r1_required()` (S-6; protocol 2 without `JARVIS_STATE` → `R1_STATE_MISSING`);
  `self.state_client = StateClient(...)` in R1, `None` in legacy (S-2); R1-only preflight blocker
  `ptrace restriction missing: kernel.yama.ptrace_scope=<value>` unless `/proc/sys/kernel/yama/ptrace_scope` reads an
  integer ≥ 1 (S-7; a new strengthening check); `state = _resolve_state_path("JARVIS_STATE",
  ..., "STATE")`; layout guard (typed `StateConfigurationError` codes `STATE_OVERLAPS_DATA`, `STATE_OVERLAPS_WORKSPACE`,
  `STATE_OVERLAPS_APP`, `STATE_STORE_OUTSIDE`) if state equals/contains/is inside data, workspace or app, or if the effective
  audit/autonomy DB is not inside state; R1 defaults `JARVIS_AUDIT_DB=<state>/jarvis_audit.db`,
  `JARVIS_AUTONOMY_DB=<state>/jarvis_autonomy.db`; `self.state`; `self.kill_switch = SafetyReader(...)`;
  `default_safety_db = <state>/jarvis_safety.db` in R1 (legacy `<data>/...` unchanged); `forbidden_absolute` uses
  `resolve_runtime_protected_paths(self.state)` in R1; `self.audit = RemoteAuditLog`, `self.autonomy =
  RemoteAutonomyDial`, `self.ledger_factory` (legacy: `lambda: IdempotencyLedger(ledger_path(self))`); writer unreachable or
  unauthenticated at construction → `_store_blocker = "state writer unavailable: <CODE>"` (latched, same path as `:229-267`);
  manifest protocol ≠ 2 in R1 → `_store_blocker = "R1 mode requires safety manifest protocol 2"`; preflight adds blocker
  `legacy safety artifact present: <path>` for each existing `<data>/jarvis_safety.db{,.witness,-wal,-shm,-journal}` (lstat,
  any type; R1 only). Legacy mode: byte-identical behaviour and CLI output.
- `core/mission_runner.py` **[P-LIST]**: `ledger_path(rt)` → `<rt.state>/jarvis_intent.db` when `getattr(rt, "state", None)`;
  `:698` default ledger = `rt.ledger_factory()` when present; `:1659` path under `rt.state` when set.
- `core/route_entrypoint.py` **[P-DIR]**: `:527` `rt.ledger_factory()` when present; in R1, a service-bearing step returns
  `{"preflight", "dispatched": False, "refused": "RECOVERY_NOT_AVAILABLE_IN_R1"}` before `build_recovery_authorizer`
  (`:499-514`); `:367,:400` paths under `rt.state` when set.
- `core/reconciliation_sweep.py` **[P-DIR]**: R1 branch after `go`: `rt.state_client.sweep_pass(report_sha256=sha256(canonical
  preflight report))` and return its result shape `{"preflight", "swept", "results", "persistent_failures", "heartbeat_at",
  "refused"}`; legacy branch unchanged. (r2.3, Council Q2, exact text:) `StateClient.sweep_pass` supplies the fixed wire role and exposes no role parameter. Its sole production caller is `core/reconciliation_sweep.py::run_one_sweep`, after its literal-role preflight returns GO. No environment, CLI, payload or retained runtime setting may select the preflight role. Preserve every §3.2(3) and §3.8 admission and publication check, including the same-UID wrong-cgroup refusal test. Land the census change under review and require P1-T1 through P1-T11 and the applicable SWEEP_PASS tests to pass.
- `core/f108_supervision.py` **[P-DIR]**: R1 → `F108_NOT_AVAILABLE_IN_R1` before any store open.
- `security/scope_guard.py` **[P-LIST]**: `FORBIDDEN_RELATIVE` += `core/state_protocol.py`, `core/state_writer.py`,
  `core/state_client.py`, `core/safety_reader.py`, **`security/exec_verify.py`** (CQ-5) (additions only).
- `security/protected_state_registry.py` **[P-LIST]**: matching five `SourceArtifact` entries (lockstep); docstring: runtime
  artifacts resolve under `JARVIS_STATE` in R1 mode; the `objection_log_checkpoint` rationale text updated to record its
  production binding at `$JARVIS_DATA/objections` (CQ-9; classification stays UNRESOLVED); resolver unchanged.
- `jarvis_platform/daemon/intake.py` (`:231-248` → `switch_for_environment`; `:251-254` → `open_audit()` in R1),
  `jarvis_platform/report/morning.py` (R1: `open_audit()`; `_audit_rows` uses `read_by_correlation`; no `ReadOnlyAuditLog`
  by path in R1), `jarvis_platform/tools/computer.py` (`:266-276` → `switch_for_environment`, passing only explicit env
  overrides), `jarvis_platform/api/server.py` (`:497-503` → `read_recent` when the audit object has it, never `.conn` in R1),
  `jarvis_platform/__main__.py` (`:138` → `rt.ledger_factory()`), `jarvis_platform/sim/harness.py` (assert legacy mode;
  refuse in R1), `capabilities/demo_harness.py`, `capabilities/memory_documents_integration_harness.py` (refuse in R1).
- Tests: `tests/conftest.py` (new at 45430f1, r2.1 F-5 seam; WP-C only), `tests/test_r1_runtime.py`, `tests/test_safety_reader.py`, `tests/test_state_client.py`,
  `tests/test_r1_constructor_allowlist.py`, `tests/test_r1_linux.py` (L/LR), updates to `tests/test_protected_state_registry.py`.

| # | Test | OS | Expected |
|---|---|---|---|
| C-T1 | legacy mode unchanged: every existing test in `test_bootstrap.py`, `test_bootstrap_state_paths.py`, `test_h0.py`, `test_halt_parent.py`, `test_protected_state_registry.py`, `test_route_entrypoint.py`, `test_continuous_cycle.py`, `test_reconciliation_scheduler.py` passes; CLI output on a fixture byte-identical to the pre-C integration commit | W | pass |
| C-T2 | R1: every RuntimeArtifact id resolves under `JARVIS_STATE`; id set == legacy id set; none under data | W | pass |
| C-T3 | R1 `forbidden_absolute` + `safety_paths`: same multiset of ids/suffixes as legacy, default safety name relocated to state | W | pass |
| C-T4 | `JARVIS_STATE` blank/`:memory:`/`file:`/relative/NUL/whitespace → `StateConfigurationError` codes `STATE_*` | W | pass |
| C-T5 | layout guard cases (state == data; state under data/workspace/app; data under state; audit DB outside state) → typed refusal before any resource | W | pass |
| C-T6 | writer unreachable/unauthenticated → `_store_blocker "state writer unavailable: <CODE>"`, latch set, `go False` | W | pass |
| C-T7 | R1 + protocol-1 manifest → blocker | W | pass |
| C-T8 | SafetyReader composition matrix: each reply field case of 3.6 → exact source and detail string; HALT checked last locally; detail for HALT-only == `halt file present: /etc/jarvis/HALT` on the **first** `status()` call in a fresh process; a later call in the same process adds the latch detail first (r2.5 HALT-detail rule below) | W (fake transport) | pass |
| C-T9 | reply authentication (CQ-2): creds uid or gid wrong; zero, duplicate, short/malformed or `MSG_CTRUNC` credential cmsg; request id not echoed; nonce wrong; > 2.0 s; digest/installation mismatch; protocol ≠ 2; `/run/jarvis-state` not `root:root 0755`, a symlink, or replaced between pre- and post-connect check; socket entry a symlink or wrong owner/mode → `fail_closed` `state writer unavailable: <CODE>`; **impostor:** a listener run under another uid (and one run as root on a scratch path reached through the seam) is refused | W (seams) + LR | pass |
| C-T10 | trip: latch set before send; writer reply TRIPPED + confirming status → `TripResult`; lost reply → `TripPersistenceError` with `UNCERTAIN`; writer reports FAILED sink → error; latch never cleared. (r2.3, Council Q1, exact text:) Through `SafetyReader.trip`, verify that the local latch is set before send and that overlength and malformed text is normalized to the exact expected outbound values. Exercise the existing confirmation and degraded or uncertain persistence paths. | W | pass |
| C-T11 | `RemoteAuditLog`/`RemoteAutonomyDial`/`RemoteIdempotencyLedger` return types equal the local classes' for the same operations (in-process writer over a fake transport) | W | pass |
| C-T12 | MissionRunner end-to-end non-recovery step in R1 over a real in-process writer on a socketpair: INTENT/AUTHORIZATION/OUTCOME rows and ledger rows written by the writer, none by the client | L | pass |
| C-T13 | uncertain INTENT (writer drops reply) → step not dispatched, dispatcher spy not called | W | pass |
| C-T14 | R1 recovery step → `RECOVERY_NOT_AVAILABLE_IN_R1`; no guard/authorizer/claim store opened | W | pass |
| C-T15 | R1 F-108 → `F108_NOT_AVAILABLE_IN_R1` | W | pass |
| C-T16 | intake `submit` in R1 writes its audit row via the writer (T27 of F-093 review) | W | pass |
| C-T17 | morning report in R1: chain status via `AUDIT_VERIFY`, rows via `AUDIT_READ_BY_CORRELATION` (T28) | W | pass |
| C-T18 | API audit view in R1 uses `read_recent`, never `.conn` | W | pass |
| C-T19 | `computer.check_halt` and intake halt check use `switch_for_environment`; no `<data>` default db override | W | pass |
| C-T20 | sweep R1: preflight refused → no `SWEEP_PASS` (spy); go → exactly one `SWEEP_PASS`, role literal still `reconciliation_sweep` | W | pass |
| C-T21 | legacy safety artifact presence blocker for each of 5 names incl. a dangling symlink (R1 only; legacy mode: no such blocker) | W/L | pass |
| C-T22 | DAC truth (non-root proxy): tmp state dir 0510 + files 0400 → ScopeGuard ENFORCED; `chmod u+w` a file → ADVISORY naming it; parent `u+w` → ADVISORY naming parent | L | pass |
| C-T23 | registry lockstep includes the four new core files and `security/exec_verify.py` (`tests/test_protected_state_registry.py`) | W | pass |
| C-T24 | constructor/raw-access allowlist (section 2 grep gate) | W | pass |
| C-T25 | `ledger_path(rt)` → `<state>/jarvis_intent.db` with `rt.state`, legacy otherwise | W | pass |
| C-T26 | `RemoteAutonomyDial.set_level(..., operator=True)` refused; `current()` on writer error → OBSERVE | W | pass |
| C-T27 | reader-side `binding_report` reads RESTART_BLOCK locally; `enforcement_report` uses `require_reader` | W/L | pass |
| C-T28 | no persistent weakening across modes: an R1 `Runtime` never constructs `AuditLog`/`AutonomyDial`/`IdempotencyLedger`/`KillSwitch` locally (spy) | W | pass |
| C-T29 | **reader never touches the store (S-9, CQ-1):** spies on `core.safety_binding.pin_directory`, `SafetyBinding.store`, `SafetyBinding.read_witness`, `SafetyBinding.db_inventory`, `safety._read_db`, `KillSwitch.status/binding_report/trip/enforcement_report` across R1 Runtime construction, preflight, `status`, `trip`, `binding_report`, `enforcement_report`: zero calls with the store path; zero `KillSwitch` admission calls; `issubclass(SafetyReader, KillSwitch)` is False | W | pass |
| C-T30 | **green R1 fixture (S-2):** with writer, binding, ScopeGuard, executables and HALT faked as in A17, preflight shows `state_paths_absolute True` and exactly the HALT blocker; `rt.autonomy.db_path`, `rt.audit.db_path`, `rt.kill_switch.db_path`, `rt.kill_switch.halt_file`, `rt.state_client` set | W | pass |
| C-T31 | **mode selection (S-6):** manifest protocol 2 and no `JARVIS_STATE` → `Runtime()` raises `R1_STATE_MISSING`; intake `submit`/`cancel` return "audit unavailable", no row, and `<data>/jarvis_audit.db` is not created; morning report refuses; `switch_for_environment` → halted; `r1_required()` raises `R1Undetermined` on an unreadable manifest and callers refuse | W (seamed manifest reader) + L | pass |
| C-T32 | **pre-dispatch overflow (B-2):** INTENT payload of 131073 canonical bytes (and an oversize `step_id`) → `StateWriterRefused("TOO_LARGE:...")` before sending; the step is refused; dispatcher spy not called; no ledger row | W | pass |
| C-T33 | **Unicode (B-2, S-10):** non-ASCII payload/reason (e.g. Devanagari, emoji) round-trips; client-local `intent_key` == writer-computed `intent_key`; non-str dict keys normalized identically on both sides | W | pass |
| C-T34 | **post-dispatch overflow (CQ-12 AMEND, 3.4a), through the normal R1 entry points (MissionRunner → client → writer):** OUTCOME and `LEDGER_COMPLETE` results at exactly 131072 canonical bytes take the ordinary path (stored value / `payload_hash(result)`); at 131073 bytes OUTCOME uses `AUDIT_RECORD_OUTCOME_OVERSIZE` → stored result `{"oversize_result":true,"bytes":131073,"sha256":<full 64-hex SHA-256 of the original canonical bytes>}` with actor prefix `jarvis-peer-oversize:` and the original decision (`ok`/`error`) and correlation; `LEDGER_COMPLETE_OVERSIZE` → stored `result_hash == idempotency.payload_hash(normalized original result)`; an ordinary ≤131072-byte result that itself contains `{"oversize_result": true, ...}` keys is stored as ordinary output with actor `jarvis-peer:` (cannot select the overflow form); stale-lease `LEDGER_COMPLETE_OVERSIZE` → `STALE_LEASE_IGNORED`, row unchanged; a Unicode `error` of 20000 chars (and one whose encoding alone exceeds the 196608-byte frame) is shortened to fit with the suffix `…[truncated]`, classification `error` kept; `verify_chain` intact and the persisted completion read back via `LEDGER_LOOKUP` | W + L (real socketpair) | pass |
| C-T37 | (r2.1, F-4) morning report with one oversize correlation: reply truncated read-side (`payload_truncated`), report renders it, other ids unaffected; stored row bytes unchanged | W | pass |
| C-T38 | (r2.1, F-10) AUTHORIZATION/APPROVAL `reason` of 20000 chars → truncated with suffix, row written, no `UNKNOWN`; unnormalizable payload (mixed-type keys) → `StateWriterRefused("UNNORMALIZABLE")` pre-dispatch, nothing dispatched | W | pass |
| C-T35 | **ptrace gate (S-7):** R1 preflight with `ptrace_scope` 0, missing, or garbage → blocker `ptrace restriction missing: ...`; ≥ 1 → no blocker; legacy mode → no such blocker | W (seamed reader) | pass |
| C-T36 | **exec_verify lockstep (CQ-5):** `security/exec_verify.py` is in `FORBIDDEN_RELATIVE` and `SOURCE_ARTIFACTS`; ScopeGuard Layer 1 reports it ADVISORY when made writable in a tmp app root | W/L | pass |

PASS: listed files only; `scope_guard.py` diff = five added `FORBIDDEN_RELATIVE` lines; registry diff = five `SourceArtifact`
entries + docstring/rationale text; no RuntimeArtifact removed or reclassified; `core/audit_log.py`, `core/autonomy.py`, `core/idempotency.py`,
`infrastructure/persistent_guards.py`, `infrastructure/guards.py`, `core/safety.py`, `core/safety_binding.py` byte-identical to
the integration commit C branched from (a builder who needs a change STOPs and reports); C-T1..T38 pass; suite green.

### WP-E `b6r1/e-ops-runbook` (size M/L) - units, scripts, runbook, sync tests

Depends on: B (unit text), C (env variables), D (CLI). Files: `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` (section 8);
`deploy/env/jarvis.env.template` (engine; Stage 5 mirror); `deploy/systemd/jarvis-reconciliation-sweep.service` (engine;
Stage 9b mirror; ordering lines only); root `deploy/systemd/jarvis-platform.service` (unit of record; section 8 Stage 9);
root `deploy/nightshift/jarvis-nightshift.service` (drop `/srv/jarvis/safety` from `ReadWritePaths`); `deploy/state/jarvis-verify-stopped`
(new root script), `deploy/state/jarvis-state-tripwire` (new root script), `deploy/state/jarvis-state-tripwire.service`,
`deploy/state/jarvis-state-tripwire.timer` (new); `tests/test_deploy_runbook_sync.py` (`MIRRORS` += the two writer units and
two tripwire units at stage `5c`; `MIRROR_DIRS` unchanged unless the test requires mirrored files to sit in a mirror dir, in
which case add `deploy/state` and mirror the two scripts too); root `deploy/wsl/provision-jarvis-kernel.sh`,
`deploy/wsl/bootstrap-in-wsl.sh` (R1 accounts, `/srv/jarvis/state` 0710, store `root:jarvis-state 1771`; not run);
`tests/platform/deploy/test_wsl_deploy_w8_w9.py`, `tests/deploy_nightshift/test_nightshift_host_scripts.py`,
root `deploy/nightshift/OWNER-CHECKLIST.md` (only where the mirrored text changes; Stage 5b STOP stays, F13);
`tests/test_verify_stopped.py`, `tests/test_tripwire.py`, `tests/test_sandbox_no_state_mounts.py` (new).
r2 additions (S-5, S-12, S-7): root `deploy/nightshift/lib-nightshift.sh` (`ns_jarvis_no_extra_groups`, `:44`: accept
exactly `id -G jarvis` = `<gid>` or `<gid> <gid of jarvis-stateread>` (any order of the supplementary part is refused
unless it is exactly that one group); still refuse `docker`, `sudo`, `adm`, `lxd` and any other group), and the label
text of its three callers root `deploy/nightshift/run-acceptance.sh:331`, `deploy/nightshift/build-sandbox-image.sh:91`,
`deploy/nightshift/install-docker-in-wsl.sh:78` (wording: "in no extra group except jarvis-stateread"); root
`deploy/wsl/provision-jarvis-kernel.sh` and `deploy/wsl/bootstrap-in-wsl.sh` also check
`/proc/sys/kernel/yama/ptrace_scope` ≥ 1 (report, do not change sysctl). **Host-pins base (BF-a):**
`deploy/nightshift/OWNER-CHECKLIST.md`, `tests/deploy_nightshift/test_nightshift_host_scripts.py` and
`deploy/wsl/provision-jarvis-kernel.sh` were already changed by `4af7547`/`66cce16` on `m1/host-pins`; WP-E edits their
`45430f1` versions and must not revert those pin changes (`git diff 45430f1 -- <file>` shows only WP-E hunks).
Path convention (N-4): `deploy/state/*` and `deploy/apparmor/*` in this contract are **engine** paths
(`01-CORE-ENGINE/deploy/...`, deployed under `/srv/jarvis/app/deploy/...`); `deploy/nightshift`, `deploy/wsl`,
`deploy/sandbox`, root `deploy/systemd/jarvis-platform.service` are repository-root paths.

`jarvis-verify-stopped <unit>` (root; Council O-5, r2 rec 4): before stop the caller passes the captured cgroup path
(`systemctl show -p ControlGroup`); after stop requires the cgroup directory absent or `cgroup.events` `populated 0`; no
process with any real/effective/saved/fs uid of `jarvis-state` (`/proc/*/status`); if AppArmor is enabled
(`/sys/module/apparmor/parameters/enabled` = `Y`), no process whose `/proc/*/attr/current` starts with `jarvis-state`;
unreadable `attr/current` = unverifiable = failure (finding 11). Any survivor or unverifiable: if `/etc/jarvis/HALT` is
absent, create it root:root 0644 + fsync file and dir (never modify an existing HALT); exit 1; journal line
`JARVIS-VERIFY-STOPPED-FAIL`. Never trusts `Result=`.
`jarvis-state-tripwire` (root oneshot, timer 60 s; only meaningful with AppArmor enforced): reads the kernel journal after a
stored cursor (`/var/lib/jarvis-tripwire/cursor`, root 0600 in root 0700) (r2.6, REVIEW-E M-1/M-2: it reads
`journalctl _TRANSPORT=kernel + _TRANSPORT=audit` with `--after-cursor <stored>` or, with no cursor or `--since-boot`,
`-b`; it writes the new cursor only after HALT has been created or was already present, so an alert window is never
skipped); a DENIED record for `profile="jarvis-state"`
with operation in {exec, mmap with x, signal send, ptrace, network, any logged UNIX-socket denial, write to a
non-granted path} (r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` condition 2: "any logged UNIX-socket denial" replaces
"unix connect to a non-allowed path" to match the classifier), or a rate-limit/audit-loss notice → if HALT absent create it as above; journal alert
`JARVIS-TRIPWIRE-ALERT`. Allowlist exactly: `getattr` on disconnected paths for inherited stdout/`/dev/null`. One-way. With
AppArmor absent it prints `tripwire: NOT APPLICABLE (AppArmor absent)` and exits 0 without claiming PASS. `--dry-run`
prints the action it would take and writes nothing; `--assume-halt-absent` is accepted **only together with `--dry-run`**
(alone → exit 2, N-2). Both scripts take the HALT path, the `/proc` root, the cgroup root and the cursor path as
parameters with production defaults (N-3), so tests (including Linux-root CI) never touch `/etc/jarvis/HALT`.

| # | Test | OS | Expected |
|---|---|---|---|
| E-T1 | runbook sync: env template, sweep service/timer, writer socket/service, tripwire service/timer == runbook blocks byte for byte | W | pass |
| E-T2 | unit of record: root `deploy/systemd/jarvis-platform.service` == Stage 9 block; no `/srv/jarvis/safety` in its `ReadWritePaths`; has `Wants=` and `After=` of the writer socket | W | pass |
| E-T3 | sweep unit diff vs base == the two ordering lines only | W | pass |
| E-T4 | verify-stopped on fake `/sys/fs/cgroup` + `/proc` trees: clean → 0; populated → 1 + HALT created when absent; HALT present → untouched; jarvis-state survivor → 1; unreadable attr with AppArmor on → 1 | W (fake roots) | pass |
| E-T5 | tripwire parser on sample journal lines: each security DENIED class alerts; allowlisted getattr does not; audit-loss notice alerts; AppArmor absent → `NOT APPLICABLE`; `--dry-run` writes nothing; `--assume-halt-absent` without `--dry-run` → exit 2; all paths parameterized (no write outside tmp) | W | pass |
| E-T6 | WSL scripts static: create `jarvis-state`, `jarvis-stateread`, `/srv/jarvis/state` 0710, store `root:jarvis-state 1771`; no Stage 5b enrollment; no unit start | W | pass |
| E-T7 | nightshift unit: no `/srv/jarvis/safety`; existing nightshift tests pass | W | pass |
| E-T8 | runbook text gates: Stage 5b STOP box still present; Stage 6 and 9b F-093/F-094 STOP boxes still present with the remedy pointer; Stage 2/5b contain no `rm -f /etc/jarvis/HALT` and no deletion loop; Stage 5b/A8/A10 commands are the off-host streaming form (no `| tee`) | W | pass |
| E-T9 | **sandbox (S-12):** static scan of engine `jarvis_platform/sandbox/` and root `deploy/sandbox/` (and the Night Shift sandbox launcher) finds no bind/volume of `/run`, `/run/jarvis-state`, `/srv/jarvis/state`, `/srv/jarvis/safety`, and no `--pid=host`, `--ipc=host`, `--privileged` | W | pass |
| E-T10 | **Night Shift group check (S-5):** `ns_jarvis_no_extra_groups` true for `{gid}` and `{gid, stateread}`; false for `{gid, docker}`, `{gid, stateread, docker}`, `{gid, sudo}`; the three callers still call it; host-pins pin changes intact | W (bash function under a fake `id`) | pass |
| E-T11 | Night Shift unit: `ReadWritePaths` contains neither `/srv/jarvis/safety` nor `/srv/jarvis/state`; `ProtectSystem=strict` present (S-11; proven live by A19(i)) | W | pass |

PASS: listed files only; E-T1..T11 pass; suite green; no unit is enabled or started by any script.

### WP-I (r3.0) cp0708 restart interlock v2 (layout v2, manifest protocol 2)

Authority: Owner Decisions 58 and 59; Council `COUNCIL-b6r1-interlock-v2-r1-RULING.md` (AMEND). Built on the integration branch
`b6r1/integration-final` after WP-E; independently reviewed before any A27i or V9 proof. G5: the interlock guards
`jarvis-platform.service` only; `jarvis-daemon.service` is retired as an interlock target in the cp0708 README; the legacy
`jarvis.service` stays absent; the state writer, sweep, Night Shift and Docker units are outside this interlock.

**Ownership (§0 S-8/BF-e (r3.0); `COUNCIL-b6r1-interlock-v2-r1` Condition 7, exact text):**
> C8 continues to require interlock absence during enrollment. WP‑D retains enrollment and its C8 tests. WP‑I owns the reviewed protocol‑2 helpers, drop-in, alert unit, marker integration, runbook, and VM kit. Replace the historical D‑T27 incompatibility test for the redesigned helper with protocol‑2 acceptance and protocol‑1 refusal controls. Retain the C8 installed-artifact refusal controls and update the reviewed death-check LF hash. The enrollment, maintenance and kernel hash pins are unchanged.

Files: `deploy/cp0708/jarvis-restart-block-check`, `deploy/cp0708/jarvis-death-check`,
`deploy/cp0708/10-cp0708-interlock.conf`, `deploy/cp0708/jarvis-halt-alert@.service`, the daemon clean-exit marker
integration, the interlock text of `deploy/cp0708/README.md`, the interlock hermetic tests, D-T27 and the death-check LF
hash pin in `tests/test_cp0708_enroll.py`, the interlock runbook text (§8.3, §8.6, §8.6a, §8.8, §8.10) and the VM kit
steps A27i and V9-3-interlock. Unchanged: `jarvis-safety-enroll`, `jarvis-safety-maintenance`, `core/safety.py`,
`core/safety_binding.py` (enrollment, maintenance and kernel hash pins), the writer profile, protocol and admission rules,
and the platform unit of record (`Restart=no` lives in the reviewed drop-in, not in the unit).

(r3.1, `COUNCIL-b6r1-interlock-v2-r2`) Two passages of the r1 block below are superseded and are kept only as the r3.0 record: the alert
unit sandbox paragraph of Condition 4 ("The safety alert unit uses ...") by r2 Condition 1, except its TRIP-child,
writer, incident-recovery and transport requirements, which stay in force; and the action-order sentences of
Condition 3 ("Attempt durable HALT first ... as it completes.") by r2 Condition 5. The replacements follow the block.

**Normative requirements (`COUNCIL-b6r1-interlock-v2-r1` CONDITIONS 1-4, exact text; each line below is the ruling line with one "> " added; r3.4: in Condition 2 the live marker pathname is replaced by `/var/lib/jarvis-interlock-v2/clean-exit` as `COUNCIL-b6r1-interlock-v2-r6` §4 directs):**

> **1. Q‑1, Q‑9 and Q‑13 — unit, record and refusal.** Use one root-owned record for `jarvis-platform.service`. Bind the production helper and alert instance to that literal unit. The README shall say “The cp0708 layout-v2 restart interlock guards `jarvis-platform.service` only.” Accept exit 4 for verified `RESTART_BLOCK`, 0 for verified absence, and 1 for any check error. Log every return 1, including bad execution identity or helper custody. For exit 4 emit exactly `JARVIS-RESTART-BLOCK-REFUSAL: /etc/jarvis/RESTART_BLOCK present`. Keep the unit-of-record HALT command first. The appended precommands, in order, are:
>
> ```ini
> ExecStartPre=+/usr/local/libexec/jarvis-restart-block-check
> ExecStartPre=+/usr/local/libexec/jarvis-death-check
> ExecStopPost=+/usr/local/libexec/jarvis-death-check --post-stop
> ```
>
> Keep `OnFailure=jarvis-halt-alert@%n.service` and the marker write path in the reviewed drop-in. Add `Restart=no` only on recorded Q‑12 approval. Verify the effective unit, all drop-ins, and both environment files. Reserve the marker setting and manager identity/result variables. Refuse competing assignments and loader or interpreter injection variables before installing the drop-in. `EnvironmentFile=` can override `Environment=`. The `+` commands are privileged and require separately reviewed executable, import, and environment custody. [Base unit](/D:/jarvis-work/b6r1/final/deploy/systemd/jarvis-platform.service) · [systemd 255 execution environment](https://www.freedesktop.org/software/systemd/man/255/systemd.exec.html)
>
> **2. Q‑4 — marker and exit receipt.** Accept `/var/lib/jarvis-interlock-v2/clean-exit` (`jarvis:jarvis 0700`) and a reader-owned `0600` marker as non-safety state. Add this code requirement:
>
> > Serialize root admission, post-stop, and incident record updates in a pinned root-private directory. Admission requires verified absence of both flags, a valid `RELEASED` or `CLEAN` record, and an empty marker directory. Immediately before allowing `ExecStart`, durably write `PENDING` with the literal unit, manager invocation ID, and boot ID. Only the same invocation’s root `--post-stop` may publish `CLEAN`. Require manager evidence `SERVICE_RESULT=success`, `EXIT_CODE=exited`, `EXIT_STATUS=0`, and the canonical matching marker. A missing, invalid, or unresolved record refuses admission. A verified clean receipt from a previous boot is admissible. A previous-boot `PENDING` requires incident handling and HP recovery.
> >
> > Pin the marker parent and record directory and enforce the mount and ACL policy on directories and files. Atomically claim the marker entry by moving it into a unique, root-private staging name on the same verified mount. Validate the claimed entry’s type, ownership, mode, link count, ACL, and size before reading it. Bound the read, verify metadata and canonical bytes, and publish only a root-owned receipt. The claimed inode remains untrusted, including through existing writer FDs. Reject detectable changes and preserve refused artifacts without interpreting them as paths or recursively traversing them. A crash before the receipt is durable leaves `PENDING`. Require a fresh empty marker directory before the next admission.
> >
> > The daemon emits its marker only after an orderly stop request, completed shutdown including API shutdown, and a final fail-closed safety check. Track whether the run ever observed a halt separately from `_latched`, which `resume()` can clear. Publish the marker atomically without replacing an existing entry. A write or verification error leaves the invocation unresolved and returns failure.
>
> A forged marker cannot convert an observed nonzero exit, signal, or incomplete invocation into `CLEAN`. A compromised `jarvis` process can still arrange a matching marker and deliberately exit 0. The receipt establishes the observed exit and a daemon assertion.
>
> **3. Q‑2 and Q‑3 — response ordering and fallback removal.** Accept root-direct HALT and remove F2/F3/F4. Use the following replacement for design §§3.5–3.7:
>
> > The synchronous post-stop path handles admitted abnormal, unknown, and markerless outcomes, including explicit stop and shutdown. An unresolved prior invocation discovered by the start gate also enters the incident path. Attempt durable HALT first and `RESTART_BLOCK` second, record each outcome, and preserve a root-owned incident before dispatching optional work. Continue after each failed step. Then attempt authenticated writer TRIP as the manifest reader and attempt alert delivery. Persist each leg’s outcome as it completes. Keep admission blocked while the incident is unresolved, including if an assertion, event write, helper, or alert job fails. No interlock path removes or replaces either flag or writes the protected DB or witness directly.
> >
> > Classify positively evidenced pre-main HALT and `RESTART_BLOCK` refusals as `REFUSED_START`, with a journal record only. Give launch/setup failures and check errors distinct outcomes. Absence or mismatch of a record, malformed manager metadata, and an uncorrelated callback are insufficient evidence for benign classification. Correlate by unit, invocation and boot, retain the original event, and ensure duplicate or delayed callbacks cannot clear, misattribute, or repeat a completed incident. Treat missing or inconsistent evidence as unresolved and fail closed. `OnFailure` is a reporting and recovery trigger. Durable admission state and the synchronous flag path supply the restart barrier independently.
>
> Recheck both protected flags at the final privileged admission boundary, after record preparation. A flag appearing after that boundary can race process creation. Retain the daemon’s fail-closed preflight and live halt enforcement, and state the limit explicitly.
>
> **4. Q‑7, Q‑8 and Q‑10 — writer and alert.** Adopt this unit and runbook text:
>
> > The alert unit has no `Wants=` or `Requires=` on the writer socket or service. Its TRIP attempt may use a listening socket and ordinary socket activation. A deliberately stopped, masked, inhibited, or unavailable socket yields `TRIP UNCONFIRMED`. The incident stays blocked for authorized recovery. Stopping the writer therefore remains effective during maintenance. The writer keeps its existing restart policy and gets no platform interlock. Independent HALT-on-writer-death is a separate design question.
> >
> > The safety alert unit uses `NoNewPrivileges=yes`, `RestrictAddressFamilies=AF_UNIX`, `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateTmp=yes`, `PrivateDevices=yes`, and explicit write paths limited to `/etc/jarvis` and `/var/lib/jarvis-interlock`. The TRIP child uses an absolute `/usr/bin/python3 -I -B -S`, a fixed working directory, closed inherited descriptors, the manifest reader’s real/effective/saved UID and GID, no supplementary groups, and zero effective, permitted and ambient capabilities. Verify these credentials in the actual unit. Use a fixed minimal environment and trusted import paths, including the transitive imports and any usable bytecode. Use `StateClient.from_environment()` and `SafetyReader` directly. This client constructor obtains its identity from the manifest, so it needs no `JARVIS_STATE` or daemon environment file. Confirm TRIP only from a valid bounded child result following the reader’s authenticated fresh status check. Keep the writer profile, protocol and admission rules unchanged.
> >
> > Keep a durable incident and per-leg results independent of transport. A missing executable, refused service start, timeout, killed handler, rate limit, invalid output or journal failure must leave a visible failure or unresolved incident. Give operations a bounded means to detect an incident without a handler terminal record and replay only unfinished legs by incident ID. Record local `NO_TRANSPORT` as a failed delivery leg. That is acceptable in disposable proof and pre-arming; Stage 15 requires a reviewed, separately confined transport and verified end-to-end receipt. Bound retries and descendant lifetime. Delivery never gates flag assertion.

**r3.1 amendments (`COUNCIL-b6r1-interlock-v2-r2`, exact texts):**

Alert sandbox (Condition 1, replaces the r1 Condition 4 sandbox paragraph):
> The root alert service uses the service settings below. Its effective `ProtectSystem` is `no` and its effective `ReadWritePaths` is empty. Reject any additional namespace setting that introduces a mount boundary rejected by the protected binding or record pin. Preserve the existing writer dependency, TRIP child, incident recovery and transport requirements of Condition 4. Stage 15 requires a separately confined and reviewed transport.

Alert unit `[Service]` section (Condition 1, exact):

```ini
[Service]
Type=oneshot
ExecStart=/usr/local/libexec/jarvis-death-check --alert
TimeoutStartSec=240s
WorkingDirectory=/
UMask=0077
NoNewPrivileges=yes
RestrictAddressFamilies=AF_UNIX
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
LockPersonality=yes
RestrictSUIDSGID=yes
```

Linux-root integration test before formal proof (Condition 1):
> Before formal proof, run a Linux-root integration test on an enrolled disposable clone. Use `systemd-run` with the exact alert execution properties to exercise the installed helper’s `--status`, both flag pins and the real TRIP child. Judge `--status` against the fixture’s known census and expected exit. Record mount-ID checks, the child’s real, effective and saved IDs, empty supplementary groups, capability masks, inherited descriptor census, `NoNewPrivs`, and the authenticated writer’s peer and read-back evidence. Also trigger the installed, literal `OnFailure` instance through systemd. Require a correlated journal-only refusal and a correlated incident whose TRIP reaches the real writer. A transient unit under another name supplies sandbox evidence only. Verify the effective alert properties and absence of writer activation dependencies in Stage 9i and the kit. Re-pin `SHA_ALERT` from independent review.

Keep the protected pin policy. A path-scoped AppArmor profile or a split privileged flag service is a separate design option with its own review and live proof.

Inventory (r3.4, `COUNCIL-b6r1-interlock-v2-r6` §4, exact text; it replaces the r2 Condition 2 inventory text; applies to
Stage 9i, Stage 13 test 1, the A27i refusal rows, V9-3-interlock and V9-8; a reference elsewhere in this contract to the
"Condition 2" inventory or definition means this text):
> Capture `/var/lib/jarvis-interlock-v2` and both children by no-follow inventory. Record directory identity, owner, group, mode, ACL and actual mount ID. Verify the shared parent has exactly its reviewed children and exclude directory size and timestamps from comparison. Compare every record and marker entry by identity, custody and regular-file content. Census `.lock` and `.handler.lock` separately in `records/`. An absent lock may become a root:root `0600`, single-link regular file on the verified record mount with no extended ACL. An existing lock must retain its identity and verified custody. Any other lock change fails. Verify legacy absence or permitted empty W8 custody at both boundaries. A failed scan, stat, mount, ACL or hash check invalidates the observation. Preserve both captures and the lock census.

Production drop-in `[Unit]` section (Condition 3, retained exactly; the drop-in's ordering comment is replaced to match):

```ini
[Unit]
OnFailure=jarvis-halt-alert@%n.service
After=jarvis-state-writer.service
```

Stop ordering (Condition 3, runbook and contract text):
> The platform orders after the writer service and, through the base unit, after the writer socket. When their stop jobs are queued together, systemd completes the platform stop, including `ExecStopPost`, before stopping the writer service or socket. For an operator stop, issue a blocking stop of `jarvis-platform.service` alone. Check the manager result and the correlated receipt or incident, and drain any alert or transport work while the writer remains available. Then follow the applicable runbook sequence, stopping the writer socket before the writer service. A multi-unit `systemctl stop` call supplies no transaction guarantee. An orderly admitted run with a verified final safety check, exit 0 and a matching marker must produce `CLEAN` with no incident. If the run observed HALT, lost the writer before completing its final check, or lacks a valid receipt, preserve the incident under Condition 3 and Decision 59.

Action order (Condition 5, replaces the r1 Condition 3 action-order sentences):
> The incident header may be journaled before either flag attempt. HALT is the first safety action and `RESTART_BLOCK` is the second. Persist each outcome as it becomes available and preserve the root-owned incident before dispatching optional work. A failed assertion or persistence step does not skip either flag attempt. Then attempt authenticated writer TRIP and alert delivery, persisting each leg’s outcome. Verify durable state independently of journal order. The journal header alone is insufficient evidence of a persisted incident.

Restart-block check (Condition 7): Require real and effective UID 0 before flag inspection. Log a UID mismatch and exit 1. Keep the exit-4 refusal line exclusive to that helper and retain the base HALT precommand’s exact line.

Admission wording and classification (Condition 7): Use `JARVIS-INTERLOCK-ADMISSION-FLAG phase=<initial|final> unit=<unit> invocation=<id> flag=<HALT|RESTART_BLOCK>` for death-check flag refusals. Require the judge to attribute the exit and wording to the expected precommand. Production `REFUSED_START` also requires positive evidence of the refusing precommand and its matching flag. A correlated helper check error must have a distinct outcome. A present flag plus missing main-exit metadata is insufficient on its own. Exercise the check-error control while a flag is present.

Shared alert instance (Condition 7): Keep the existing instance name. Add to the runbook: “After any interlock incident, run `jarvis-death-check --status` within the bounded handler window and after the handler becomes quiescent. Account for every incident ID, including one with no terminal handler record. Under authorized recovery, replay only unfinished legs by incident ID. Reconcile an indeterminate TRIP against authenticated writer evidence before retrying. A durably confirmed TRIP must never be replayed.” Add an A27i-8 overlap case in which the first callback remains active when the second failure arrives. Prove distinct durable incidents, bounded discovery of the unhandled incident, and replay without repeating a confirmed TRIP. An ambiguous commit remains unresolved for authorized recovery.

**r3.4 amendments (`COUNCIL-b6r1-interlock-v2-r6` §1, AMEND option (a), exact texts; the layout table is in §1.2, the unit
of record and drop-in lines in §8.6):**

> In `jarvis-death-check`, pin the shared parent under the existing manifest policy and verify exact `root:root 0755` custody. Open **both** children relative to that pinned descriptor. Require each child’s mount ID to equal the parent’s, verify exact child ownership and mode, and refuse symlinks and extended POSIX ACLs. In particular, the record pin must reject a separate child self-bind even if the generic path walker would accept it. Keep descriptor-relative rename, both directory syncs, and the existing marker and manager-evidence validation. Keep `core/safety_binding.py` byte-identical. Keep the protocol and record schemas at their current versions.

> `JARVIS_CLEAN_EXIT_DIR` is the sole marker setting. Update `core/interlock_marker.py` and the privileged helper to require the exact new value wherever the setting is required. An unset value still means no interlock to the daemon when the drop-in is absent. Refuse the legacy value, aliases, and competing assignments. The daemon may write inside `clean-exit/`. Its UID must be unable to create entries in the shared parent or traverse `records/`.

> `/var/lib/jarvis-interlock` may remain as an empty, verified `root:root 0700` W8 directory for its existing consumers. `/var/lib/jarvis-clean-exit` must be absent at fresh install or reinstall. Treat every legacy record, marker, lock, claim, incident, or unexpected entry as residue. Refuse installation until it has been resolved under the Stage 12 custody procedure. Never carry a legacy `RELEASED`, `CLEAN`, or `PENDING` record into the new live tree.

r3.4 scope: the "Files" and "Unchanged" lists above are amended by the r6 §2 boundary statements quoted in §9.1:
`core/interlock_marker.py` is `[P-DIR]`; `jarvis-safety-enroll` receives the narrow C8(d) inventory extension with
re-review and a new enrollment pin (embedded `HELPER_SHA256` and kernel pin unchanged); the platform unit of record
changes under Decision 44 (§8.6); `core/safety_binding.py`, the writer, protected-state registry, ScopeGuard and
maintenance helper stay unchanged; the protocol and record schemas stay at their current versions. The r1 Condition 1
"marker write path" in the drop-in is now the single write exception `/var/lib/jarvis-interlock-v2` (§8.6).

**Decision 59 outcome (2026-12-12; owner: follow the Council).** Q-12: `Restart=no` is in the reviewed drop-in while the
interlock is installed; the Council's record text, exact:
> For `jarvis-platform.service` with the reviewed cp0708 layout-v2 interlock installed, an abnormal exit requires HP recovery and the manager shall not automatically restart the service.

It supersedes Decision 44's exit-1 automatic restart for the guarded unit while the drop-in is installed, and for that
case only. Q-6: a run that observed a halt ends with exit 1 and one correlated writer TRIP attempt; the clean receipt is
withheld, both flags are asserted or verified, a fresh HP release is required, and the repeated attempt is recorded
against the same incident; an API-held daemon stays visibly halted until stopped.
Decided by: Aditya (owner) 2026-12-12 via Decision 59 (follow the Council). Second-person check: pending (Javed).

Hermetic tests: the code builder records the test list and counts in its RESULT file; at minimum they cover exit 4 / 0 /
1 of the restart-block check and the exact refusal line, the admission record states (`RELEASED`, `CLEAN`, `PENDING`,
missing, invalid, previous boot), `CLEAN` only on the full manager evidence and the canonical claimed marker, the ordered
incident path (HALT, `RESTART_BLOCK`, writer TRIP as the manifest reader, alert) continuing after each failed leg,
replay of unfinished legs by incident ID, `REFUSED_START` journal-only classification, the protocol-1 refusal (D-T27),
the absence of any direct DB/witness write, and the marker writer (orderly stop only, no replacement of an existing
entry). PASS: independent review PASS on the exact candidate; Windows and Linux suites green; enrollment, maintenance and
kernel pins unchanged; acceptance additionally requires A27i and V9-3-interlock PASS and separate target and arming
authorization (R-17 (r3.0)).

---
## 7. VM proof plan (disposable linked clones of `jarvis-cleanbase`; never `jarvis-gateb2`, never cleanbase itself)

**Council CQ-10 (r1 ruling), exact text (r2.1, review F-1):**
> Apply CQ-1 through CQ-9 and obtain a PASS from the parallel independent Opus contract review before building. Use A → P1 → X → D → B → C → E as the stacking order. Stream enrollment evidence to the off-host controller in A8, A10 and Stage 5b. Record custodian confirmation before commit. In A12 and Stage 5b, report that `jarvis` cannot read or write the protected store and both service accounts are denied writes to the protected anchor and flags. Verify that `jarvis-state` retains its intended store writes. Provision the exact interpreter and dependencies used by the real sweep unit and proof suites within the authorized resource limits. Resolve the SQLite sidecar and interruption checks on the reviewed clone without a weaker verification fallback. Review the exact integrated commit before clone proof, then validate WSL2 with HALT asserted under the existing authorization limits. Keep F-093/F-094 OPEN and retain the deployment STOPs, owner lift and Javed's assigned checks.

**Council CQ-11 (r2 ruling, APPROVE), exact text:**
> The Windows host may fetch one compatible pure-Python wheel each for `pytest==9.2.0`, `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, and `pygments==2.21.0`, with dependencies and source distributions disabled. Verify every wheel against its SHA-256 pin in the reviewed `deploy/wsl/requirements-jarvis-kernel.txt` before `scp` to the named disposable Clone A. Reverify the copied bytes before use. Record the lock revision, filenames, SHA-256 digests, and verification results.
>
> Keep the wheel directory root-owned and non-writable by service accounts. Use the wheels only through command-scoped `PYTHONPATH` with Clone A's `/srv/jarvis/venv/bin/python` for A7 and optional A28. Clone A performs zero package downloads. The wheels stay outside the venv, service environments, V9 Clone B, and WSL2. If any wheel is missing, incompatible, or fails verification, record A7 and A28 as **NOT RUN** and the SQLite sidecar and interruption checks as **UNVERIFIED**. CQ-10's prohibition on weaker proof applies. The §7 review, HP authorization, and HALT requirements apply.

Who: an Opus agent after independent review of the exact integrated candidate and recorded HP authorization (Council
Q4); Javed keeps the #83 P1-P4 checklist (Decision 22) and the second-person check. Code: `git archive` of
`b6r1/integration` at the **recorded integrated commit that passed the integrated review** (CQ-8, CQ-10; both clones use
the same commit). Downloads **on the clone**: none (Decision 11 limit applies; `apparmor` and `apparmor_parser` ship with
Ubuntu 24.04; if anything is missing, STOP and ask).
**Interpreter and dependency provisioning (Council CQ-10):** (i) the real sweep and daemon units run
`/srv/jarvis/venv/bin/python` (`RUNBOOK:919,1101`); the proof creates exactly that path as root with
`sudo /usr/bin/python3 -m venv --without-pip /srv/jarvis/venv` and `chown -R root:root`, `chmod -R go-w` (no package
download; the sweep and kernel import the standard library only); if `venv --without-pip` fails on the clone, STOP
(installing `python3-venv` is a download outside Decision 11). (ii) The proof suites need `pytest==9.2.0`,
`iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, `pygments==2.21.0`, pinned with hashes in root
`deploy/wsl/requirements-jarvis-kernel.txt` (host-pins): the **host** fetches exactly these five pure-Python wheels with
`pip download --no-deps --only-binary=:all: --require-hashes`, verifies each SHA-256 against that file, copies them by
`scp` to `/srv/jarvis/prooftools/wheels/` on Clone A only (root:root 0755, files 0644), re-verifies each SHA-256 there,
and records the lock revision (`45430f1:deploy/wsl/requirements-jarvis-kernel.txt`), filenames, digests and results.
**r2.1 (N-r2-6):** the verified wheels are extracted with stdlib `python3 -m zipfile -e <wheel> /srv/jarvis/prooftools/site`
(root-owned, go-w; nothing installed into the venv) because zip import breaks pytest plugin metadata; runs use the
command-scoped `PYTHONPATH=/srv/jarvis/prooftools/site` with `/srv/jarvis/venv/bin/python -B -m pytest -p no:cacheprovider`
(no `.pytest_cache` in the app tree). Approved by CQ-11 (exact text above); any missing, incompatible or unverified wheel
→ A7/A28 NOT RUN and sidecar/interruption checks UNVERIFIED. The wheels never go to Clone B or WSL2. The writer unit
itself runs `/usr/bin/python3 -I -B -S` (8.4; r2.9 `-S`) and needs nothing else.
Write every guest script on the host as
**LF, no BOM**, copy with `scp`; never pipe strings into `ssh` (standing lesson). Every guest block runs under
`set -euo pipefail` and records command, stdout, stderr, exit code into a log copied back with SHA-256.

Two clones: **Clone A `jarvis-b6r1-a-<yymmdd>`: HALT asserted from Stage 2 to deletion.** **Clone B
`jarvis-b6r1-v9-<yymmdd>`: the single Decision 50 clone, V9 only;** its exact name (date filled in) is written into the
HP authorization record before H2 (N-5, CQ-4). Neither clone is the WSL2 host. Enrollment commands (A8, A9, A10, A13,
V9-0) are run from the host controller over `ssh` with stdout/stderr captured on the host (CQ-10 streaming form, 4.5);
no `| tee` on the guest.

### 7.1 Host side (both clones)

H1 `VBoxManage showvminfo jarvis-cleanbase --machinereadable > pre-cleanbase.txt`, same for `jarvis-gateb2`; both
`VMState="poweroff"`; SHA-256 of the gateb2 state-record files as in the NTI runs. H2 `VBoxManage clonevm jarvis-cleanbase
--snapshot clean-base --options link --name <clone> --register`; delete the inherited 2222 NAT rule (name from
`showvminfo`); `--natpf1 "<clone>,tcp,127.0.0.1,<free port>,,22"` (free port from `Get-NetTCPConnection`);
`startvm --type headless`. H3 `git archive --format=tar <commit> 01-CORE-ENGINE > app.tar`; record SHA-256; `scp`; guest
`sha256sum` must match.

### 7.2 Clone A (HALT asserted throughout)

**Proof prerequisites (r2.9; Council `COUNCIL-b6r1-a14-apparmor-r2` condition 6, exact text):**
> Before formal Clone A, run A14–A27 under enforce on a fresh, authorized disposable diagnostic clone using the exact integrated candidate and reviewed proof kit. Record candidate, installed profile, units, and kit hashes, the boot ID, audit-window bounds, and the raw records. Exercise two cold writer starts with PING on both sockets, SAFETY_STATUS, A15, and A16 on both sockets. Run A20b/A20c before A18 and A27 last. Require every applicable outcome, H0 throughout, and zero `jarvis-state` `DENIED` records across the captured windows except the single intentional A23 exec denial. Audit loss, suppression, or an invalid capture within those windows invalidates the pass. Record any separately bounded early-boot notices and preserve tripwire behavior. Keep the rehearsal labelled `DIAGNOSTIC - not proof evidence`. After independent review and the Windows and Linux full suites pass on the final tip, start formal Clone A at A0 with its own authorization, fresh enrollment, and the human owner-custodian’s dated off-host confirmation of that run’s `prepare.out` before commit. Keep HALT asserted through teardown.

**Linux gates (r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 8, exact text; r3.2: its count sentence replaced by the exact text of `COUNCIL-b6r1-interlock-v2-r3`):**
> Before formal Clone A starts, pass the Windows and non-root Linux full suites on the final independently reviewed tip. Run Linux on a disposable clone with unified cgroup v2 and the target systemd 255 environment. Require every `test_l_` function in `01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py` at the final independently reviewed tip, and every pytest node for those functions including all parameter variants, to pass on non-root Linux with zero skips, using the reviewed inventory of 10 named functions and 19 pytest nodes at `1573d9c`. Run all three `test_lr_` interlock tests as root on an authorized diagnostic VM with `JARVIS_INTERLOCK_LR=1`. Complete the live alert and stop-order proofs in Conditions 1 and 3 there before formal proof. Repeat the three LR cases in formal Clone A A7, before A8, using `python -B -m pytest -s -p no:cacheprovider -q -rA tests/test_cp0708_interlock_v2_linux.py -k test_lr_` from the engine tree. Retain the existing command-scoped test environment, app-tree scans and off-host evidence. Each required node must show PASS. A skip, missing result, failed capture or failure stops the gate.

**Linux-root platform admission and clean-exit integration gate (r3.4, `COUNCIL-b6r1-interlock-v2-r6` §3, exact text; it
runs before formal proof, outside the `test_l_` and `test_lr_` selectors; the r6 gate statement for §§7.2 and 9.1 is
quoted in §9.1):**
> Add a separately gated Linux-root case in `tests/test_cp0708_interlock_v2_integration.py`. Run it before formal proof on the authorized enrolled diagnostic clone with systemd 255, unified cgroup v2, and real H0/R0 held and verified. Use `systemd-run` with the **full effective platform namespace settings**, including `PrivateTmp=yes`, `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateDevices=yes`, and the exact five merged write paths. Compare captured effective settings to the reviewed platform unit. Preserve `User=jarvis` and `Group=jarvis` for the inert main, and exercise admission and post-stop as actual `+` commands. Verify their effective privilege flags and observed credentials. The pre- and post-commands may have separate mount namespaces. Compare mount IDs **within each process**.
>
> Use the r2-reviewed admission fixture for the two flag observations, including its real-flag and clone-custody checks. The transient cgroup has its own unit identity. If a differently named transient unit needs a unit-name adaptation, use a separately reviewed and pinned test derivative with only the literal test unit identity adapted. Preserve manager-supplied invocation and boot identity. Exercise stock installed post-stop and literal callback semantics under the real guarded unit in the existing A27i proof. Never add a production override for fixture flags or unit identity.
>
> Require all of the following:
>
> 1. A known `RELEASED` record, empty marker directory, and verified custody at entry. Capture the parent and both child mount IDs and demonstrate that the actual `jarvis` main can publish the marker and cannot write at the parent or traverse the record directory.
> 2. A successful, correlated `ADMITTED` line and an independently read, durable `PENDING` record for that invocation and boot before allowing the inert main to exit.
> 3. A matching marker and manager result `success/exited/0`. Observe the actual descriptor-relative claim under root custody before CLEAN publication, with evidence of the marker’s inode moving to the claim name. Require the correlated durable `CLEAN` record and terminal, matching marker digest, consumed marker and claim, and no incident, writer TRIP, or H0/R0 change.
> 4. (r3.5: this criterion is replaced by the `COUNCIL-b6r1-interlock-v2-r7` item 1 gate text below.)
>
> Keep the r3 inventory at **10 named `test_l_` functions and 19 nodes** and the A7 inventory at **three `test_lr_` tests**. Adapt the existing L marker and unit assertions and LR-1 custody fixture to the new layout. Keep LR-2’s `aa265c2` environment fix and LR-3’s flag-custody checks. Put the new live case outside those selectors. Any later change to the named inventories or parameter counts requires a reviewed node manifest and matching contract and kit amendment. A skip, missing node, failed capture, or failed result fails a required gate. Retain the existing alert integration and stop-order gates.

**Negative mount control (r3.5, `COUNCIL-b6r1-interlock-v2-r7` item 1, AMEND, exact gate text; r3.6: its mount-ID sentence replaced in place by the exact `COUNCIL-b6r1-interlock-v2-r8` sentence; it replaces r6 §3 item 4 as
the gate criterion. The in-test pin probe at `0539fc0`, which shows the candidate's pin functions reject a same-filesystem
child bind while the transient start itself succeeds, is kept as supporting evidence only and does not meet this gate):**
> On an authorized disposable diagnostic clone isolated from the positive first-transition fixture, run the reviewed transient admission derivative as the actual `ExecStartPre=+` command, with verified real HALT and `RESTART_BLOCK` held and the reviewed admission fixture allowing the initial flag observation to pass. Start each case from a verified `RELEASED` record and empty marker directory. Run one case for a self-bind of `records` and one for a self-bind of `clean-exit`, with the reviewed platform namespace settings plus that case’s single bind. In each case, require the independently reviewed and pinned transient admission derivative to emit, from the process that runs admission, the descriptor-derived `st_dev` and mount ID of the interlock parent and both children, and prove within that single observation that the bound child has the parent’s `st_dev` and a different mount ID while the other child has the parent’s `st_dev` and mount ID. Require the invocation-correlated `ADMISSION_ERROR` for the named child’s mount, a failed pre-start, no main execution, no `ADMITTED` line, and no publication of `PENDING`. Preserve the before and after `last-invocation` bytes and identity, the marker inventory, the real flag checks, and any refusal-side incident or persistence evidence. Use a clean disposable starting state for each case.

**Transient derivatives (r3.5, `COUNCIL-b6r1-interlock-v2-r7` item 3, AMEND, exact kit requirement; the proof-kit builder
produces both derivatives and an independent reviewer approves the exact bytes and the delta from their reviewed inputs):**
> Adapt the literal transient unit identity used by the admission and post-stop manager-identity checks and by the admission fixture’s effective-command check. Keep `UNIT` and the record and marker unit field equal to `jarvis-platform.service`. Preserve the real manager invocation and boot identity, the reviewed admission fixture’s two flag observations and custody checks, and the stock post-stop behavior. Review any loading and self-path changes needed to run the derivative from its kit path. Keep the derivatives in the proof kit and retain stock installed post-stop and literal callback coverage in A27i. Record one LF SHA-256 entry per derivative in `REVIEWED-INTERLOCK-SUMS.txt`, using the exact packaged paths, and include both in `kit.sha256`. Verify the packaged and guest execution bytes against the independent pins. Populate the five `JARVIS_INTERLOCK_R6_*` derivative inputs from that verified kit and its reviewed literal unit identity. Fail the gate on a missing or duplicate pin, a byte mismatch, or an identity mismatch.

> Use these exact review-record paths for the new entries.

```text
<64-lowercase-hex>  kit/jarvis-death-check-r6-admit
<64-lowercase-hex>  kit/jarvis-death-check-r6-poststop
```

> Kit r18 does not yet supply those inputs. Reconcile its gate before rehearsal and retain the separate existing admission-fixture entry.

**Allowed change and kit checks (r3.6, `COUNCIL-b6r1-interlock-v2-r8`, option (b), exact text; r3.7: its third bullet carries one bracketed `COUNCIL-b6r1-interlock-v2-r9` annotation; kit r19's separate `+` probe
is supporting evidence only and is removed from the gate's evidence path):**
> - Place the observation in the admission loader after its existing custody, candidate hash, and effective-command checks, immediately before it calls the candidate’s `main()` in the same process. Open only the fixed interlock parent and its fixed `records` and `clean-exit` children, using read-only, no-follow directory descriptors and opening the children relative to the parent descriptor. Read `st_dev` with `fstat` and the mount ID from each descriptor’s `/proc/self/fdinfo` entry. Close the descriptors and emit one structured journal line. A collection or emission error must leave the candidate’s execution and result intact and fail the kit’s evidence check. This exception covers only the admission loader’s observation. The existing r7 item 3 review and pin requirements apply to the revised bytes, and the candidate’s in-memory delta remains the single identity literal shown by the r19 builder.
> - For each child, verify the clean entry state, the effective unit properties, and exactly one configured child self-bind. Require exactly one well-formed mount observation in the cursor-bounded capture, with the same journal `_PID`, `_BOOT_ID`, `_SYSTEMD_UNIT`, and `_SYSTEMD_INVOCATION_ID` as the candidate refusal and admit terminal. Check the three device and mount ID pairs against the replacement sentence. Remove the separate probe from the gate’s evidence path.
> - Require the exact named-child refusal detail [r3.7: the `COUNCIL-b6r1-interlock-v2-r9` item 1 `detail` value below], the admission terminal `class=ADMISSION_ERROR rc=1`, the initial-only fixture observation, and manager evidence that the reviewed admission command exited with status 1 and the start failed before main execution. Require no `ADMITTED` line or `PENDING` publication. Verify that `last-invocation` remains `RELEASED` with identical bytes and identity, the marker inventory stays empty and unchanged, and both real flags remain held. Preserve the refusal-side journal and any incident JSON before resetting the fixture.

**Refusal detail (r3.7, `COUNCIL-b6r1-interlock-v2-r9` item 1, option C, exact; at `59e9863` `Directory.open()` rejects the
child's mount before `open_child()` reaches its own mount check, so the refusal names the child as an unexpected file mount):**

> Use these exact `detail` values in the invocation-correlated `ADMISSION_ERROR` refusal:

| Control | Exact `detail` |
|---|---|
| `D-IL-R6-NEG-records` | `BindingError: unexpected file mount: records` |
| `D-IL-R6-NEG-clean-exit` | `BindingError: unexpected file mount: clean-exit` |

**A17 and A18 (r3.4):** under the r6 Stage 9 text in §8.6, A18 no longer creates or requires `/var/lib/jarvis-interlock`
for the platform unit (repository custody and HALT-refusal checks stay), and A17 and any platform-equivalent transient
check reflect their reviewed installation phase (`-/var/lib/jarvis-interlock` is no longer a platform write path). The
Night Shift confinement control A19(i) keeps its own reviewed settings.

| Step | Action (guest unless noted) | Expected / recorded |
|---|---|---|
| A0 | platform record: `uname -r`, `/proc/version_signature`, `systemctl --version`, `python3 -VV`, `python3 -c 'import sqlite3;print(sqlite3.sqlite_version)'`, `cat /sys/module/apparmor/parameters/enabled`, `aa-status --enabled; echo $?`, `/proc/sys/fs/suid_dumpable`, `/proc/sys/kernel/yama/ptrace_scope`, `/etc/machine-id` (inherited from cleanbase, disclosed), `SO_PEERPIDFD` probe (Python socketpair `getsockopt(SOL_SOCKET, 77)`), `python3 -m venv --help` | recorded; `suid_dumpable` ≠ 1; **`ptrace_scope` ≥ 1 or STOP** (S-7; the proof never changes the sysctl); `SO_PEERPIDFD` supported or STOP for B-T12b/V9 |
| A1 | Stage 2 (section 8 text) verbatim | accounts `jarvis`, `jarvis-state`, group `jarvis-stateread` (members `jarvis`); `/srv/jarvis/safety` `root:jarvis-state 1771`; `/srv/jarvis/state` `jarvis-state:jarvis-stateread 710`; HALT `root:root 644 1`; the non-mutating write checks print PASS. Record **H0** = `stat` + `sha256sum /etc/jarvis/HALT` |
| A2 | Stage 3 (extract to `/srv/jarvis/app`, `chown -R root:root`, `chmod -R go-w`, workspace `jarvis:jarvis 0750`); Stage 4 replaced by the provisioning of section 7 intro (i): `/srv/jarvis/venv` via `venv --without-pip`, root-owned; (ii) proof wheels to `/srv/jarvis/prooftools` (only if CQ-11 PASS); Stage 5 env (section 8 template) | `/srv/jarvis/venv/bin/python -c 'import sys;print(sys.version)'` = the clone's Python 3.12; wheel SHA-256 match the requirements file |
| A3 | pre-run hash check (Stage 5b Step 0): `sha256sum` of `jarvis-safety-enroll` and the helper == reviewed LF values | equal |
| A4 | pre-enrollment preflight as `jarvis` (Stage 6 command with `/usr/bin/python3 -B`) | exit 1; `safety binding verified: False`; a `safety binding unavailable` blocker |
| A5 | negative: `sudo -u jarvis /usr/bin/python3 -I .../jarvis-safety-enroll prepare ...`; same for `commit` and `verify` | exit 1 `REFUSED: must run as root` each; `ls -la /etc/jarvis /srv/jarvis/safety /srv/jarvis/state` unchanged |
| A6 | negative B0: `sudo -u jarvis-state sleep 300 &` then `prepare`; kill it; `sudo -u jarvis sleep 300 &` then `prepare`; kill it | exit 1 listing the pid each time; nothing written |
| A7 | **Council D-1 exact Clone A proof conditions (r2.2):** "Independently re-review the revised contract and WP-D delta before stacking. Review and record the exact integrated commit before Clone A proof. Run A7 under the existing HP authorization and CQ-11 rules with HALT asserted throughout. Add `-s` to the existing A7 pytest command and retain the output off-host, including the commit, Python and SQLite versions, sidecar observations from `test_sidecar_facts_after_wal_switch`, and the real enrollment and verification result. The scratch sidecar probe supplies file facts. The real enrollment test must exercise the production live checks in both children. Extend D-T23 on the root-owned scratch fixture with a real SIGKILL immediately after the successful step 10 WAL pragma and before the schema read. Require exit 3 at S2 there and at the existing post-read kill point, exit 3 at S3 after P1 COMMIT, and exit 3 at S5 after ACTIVE COMMIT. For each case, record the interruption state and inventory, then require the same commit invocation to return exit 0 at the D-T11 end state and `verify` to return `VERIFIED`, with HALT present and RESTART_BLOCK verified. Require the rollback-journal fixture to return exit 4 with inventory unchanged. If proof tooling cannot be verified, record A7 as NOT RUN and the sidecar and interruption checks as UNVERIFIED." Command — LR suites as root (CQ-11 approved; NOT RUN if any wheel fails verification): `PYTHONPATH=/srv/jarvis/prooftools/site /srv/jarvis/venv/bin/python -B -m pytest -s -p no:cacheprovider -q tests/test_cp0708_enroll_linux.py tests/test_safety_layout_v2.py tests/test_state_writer_linux.py tests/test_r1_linux.py` (D-T17, D-T22, D-T23, D-T28, A-T5, B-T5, B-T11, B-T12, B-T24, B-T26, C-T9 run on root-owned tmp trees, never `/etc/jarvis`) | no failures; the named LR tests PASSED; root-expected skips listed (r2.5, F-ALIGN-6); D-T23 kill matrix recorded; sidecar presence after the WAL switch and sidecar mode/owner recorded; any live check that cannot pass as specified → STOP and revise the contract (4.7 resolution rule; no weaker fallback); **Council COUNCIL-b6r1-a7-pycache-r1 exact text (r2.8):** "Keep `-B` and `-p no:cacheprovider` on the A7 pytest command. Pass `-B` explicitly to every Python test subprocess that imports from `/srv/jarvis/app`, retaining `-I` where already required and preserving CQ-11’s command-scoped `PYTHONPATH` for test workers that need it. Inventory `/srv/jarvis/app` recursively immediately before and after A7. Record both scans off-host. `A7-no-cache` passes only when both scans complete successfully and neither finds an entry named `.pytest_cache` or `__pycache__`. On a scan error or a finding, record FAIL, preserve the evidence, and STOP before A8."; (r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 8) also run the three `test_lr_` interlock tests before A8 with `python -B -m pytest -s -p no:cacheprovider -q -rA tests/test_cp0708_interlock_v2_linux.py -k test_lr_` from the engine tree, each required node PASS (a skip, missing result, failed capture or failure stops the gate) |
| A8 | from the host: `cmd /c "ssh -p <port> -i <key> jarvisadmin@127.0.0.1 sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare --daemon-user jarvis-state --reader-user jarvis > prepare.out 2> prepare.err"` (bytes captured on the host; `cmd /c` avoids PowerShell re-encoding); then the custodian (operator on the host) records a dated confirmation of `sha256(prepare.out)` and its SHA-256 becomes `--custodian-confirmation-sha256` (CQ-10: before commit) | exit 0 `PREPARED`; manifest has `protocol_version 2` and `reader_uid`; guest `sha256sum /etc/jarvis/safety-manifest.json` == printed |
| A9 | negative: `commit` with a wrong `--intent-sha256` | exit 1; `test ! -e /etc/jarvis/INSTALLED` |
| A10 | from the host, same streaming form: `... commit ... --custodian-confirmation-sha256 <hash> ... > commit.out 2> commit.err` | exit 0; last line `ENROLLED installation_id=... protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT` |
| A11 | root listing `sudo stat -c '%U:%G %a %h %n'` of store and entries | store `root:jarvis-state 1771`; `jarvis_safety.db root:jarvis-state 660 1`; witness `jarvis-state:jarvis-state 640 1`; optional `-wal/-shm jarvis-state:jarvis-state 660 1`; nothing else |
| A12 | Stage 5b Step 5 (non-mutating) block (section 8.3 r2 text) | `PASS: jarvis cannot read or write the protected store; jarvis and jarvis-state are both denied writes to the protected anchor and flags; jarvis-state keeps its intended store writes` (CQ-10 wording); plus (CQ-1) `sudo -u jarvis stat` succeeds on db, witness and every live `-wal`/`-shm`, while `sudo -u jarvis ls /srv/jarvis/safety` and reads fail |
| A13 | idempotency: re-run the same `commit`; re-run `prepare`; `verify` | `ALREADY ENROLLED (verified)` exit 0 with manifest/INSTALLED/RESTART_BLOCK/DB/witness SHA-256 unchanged; `prepare` exit 1 (Pb); `verify` exit 0 `VERIFIED` |
| A14 | Stage 5c (section 8): install writer units + profile, `apparmor_parser -r -W`, `systemd-analyze verify`, `systemctl start jarvis-state-writer.socket` (not enable) | verify clean; `ls -l /run/jarvis-state` = dir `root:root 755`, sockets `srw-rw---- jarvis-state jarvis` |
| A15 | first connection: `sudo -u jarvis /usr/bin/python3 -I -B -c` client `PING`; outside: `systemctl show -p MainPID`, `/proc/<pid>/attr/current`, `/proc/<pid>/status` | `jarvis-state (enforce)`; NoNewPrivs 1; CapEff/CapPrm/CapBnd 0; uid/gid = jarvis-state; state files `jarvis-state:jarvis-state 600` |
| A16 | socket-activation auth proof (CQ-2): from a `jarvis` process print `SO_PEERCRED` of the client socket and the `SCM_CREDENTIALS` of the reply | `SO_PEERCRED` = pid 1 uid 0 (review finding 2 reproduced); under real systemd socket activation exactly one credential record per reply, uid/gid = jarvis-state, pid = the active writer's `MainPID` (`systemctl show -p MainPID --value jarvis-state-writer.service`) (CQ-2) |
| A17 | Stage 6 preflight as `jarvis` inside `systemd-run --wait --pipe --uid=jarvis --gid=jarvis -p NoNewPrivileges=yes -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p "ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups -/var/lib/jarvis-interlock" -p EnvironmentFile=/etc/jarvis/jarvis.env -p WorkingDirectory=/srv/jarvis/app /srv/jarvis/venv/bin/python -B -m core.bootstrap preflight` (the daemon unit's interpreter) | ScopeGuard passes unweakened on 01771 (CQ-1). **GO-READY shape:** exit 1; `halted:   True`; `safety binding verified: True`; `restart block: PRESENT (service enforcement unverified)`; `codex dispatch: DISABLED (every Codex dispatch path refuses)`; every check line `[ok  ]` incl. `scope_guard_os_enforced = True`, `kill_switch_os_enforced = True`, `audit_chain_intact = True`, `executable_identity_bound = True`; exactly one blocker `kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT` |
| A18 | real units under HALT: install `jarvis-platform.service` and the sweep service (Stage 9/9b text, not enabled); `systemctl start` each; `systemctl stop`; `is-active`. **(r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` F-A18, exact text, mirrors §8.6/Stage 9:)** "With HALT asserted, provision `/srv/jarvis-repos` as `jarvis:jarvis 0750` per Stage 9. If `/var/lib/jarvis-interlock` is absent, create it with `sudo install -d -o root -g root -m 0700 /var/lib/jarvis-interlock`. Require a real, non-symlink directory with `root:root 0700`. Stop setup on a mismatch and preserve any existing invocation record. Require each real unit to emit `JARVIS-HALT-REFUSAL` from `ExecStartPre` and return status 3. Capture that status before cleanup, then stop and reset any failed state. Require `ActiveState=inactive` and unit-file state `disabled` or `static` as applicable." Retain the required `ReadWritePaths` entries. | each start fails; journal `JARVIS-HALT-REFUSAL`, ExecStartPre status 3 (captured before cleanup); `/srv/jarvis-repos` `jarvis:jarvis 750`, `/var/lib/jarvis-interlock` real directory `root:root 700`; units `ActiveState=inactive`, unit-file state `disabled` or `static` (r2.9) |
| A19 | negative controls (each fails closed; reverted where stated; none touches HALT): (a) (r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` F-A19a, exact text:) "Record the original mode of `/srv/jarvis/state/jarvis_autonomy.db`, then set `o+w` under HALT. In the unchanged A17 confinement, verify that the file remains effectively nonwritable as `jarvis`. For the DAC negative control only, add `/srv/jarvis/state/jarvis_autonomy.db` to `ReadWritePaths` in a separate disposable A17 transient unit. As `jarvis`, verify effective writability without writing the file, require preflight to refuse with `scope_guard_os_enforced = False` and `scope guard is advisory`, and record the exact file in ScopeGuard’s `writable_governance_targets`. Restore and verify the original mode even on failure. Rerun the unchanged A17 and require its HALT-only result."; (b) (r2.9, F-A19b, exact text:) "Stop `jarvis-state-writer.socket` and `jarvis-state-writer.service`. Require both socket entries to be absent and A17 preflight to refuse with a blocker containing `state writer unavailable: SOCKET_PATH`. Restart the socket unit and verify `PING` on both sockets."; (c) (r2.9, F-A19c, exact text:) "For every existing state DB and the enrolled safety DB, as `jarvis`, require `open(path, 'r+')` to fail with `PermissionError` and `errno=EACCES`. Require `sqlite3.connect(path)` itself to fail with `sqlite3.OperationalError` and `SQLITE_CANTOPEN` (`unable to open database file` on the proof image). Check each path and each operation individually. A successful connection fails the control."; (d) forged requests from `jarvis`: verbs `ARM`, `RAISE`, `DELETE`, `CLEAR`, `LEDGER_BEGIN`, `AUTONOMY_LOWER` upward, oversize frame of **196609 bytes** (§3.1 cap 196608 + 1; r2.9, condition 5), non-canonical bytes, repeated id, `SWEEP_PASS` from a shell → `ERR_UNKNOWN_VERB`/`ERR_AUTONOMY_RAISE`/truncation refusal/`ERR_MALFORMED`/`ERR_REPLAY`/`ERR_SWEEP_PEER`; if the padded 16385-byte sample is retained it is checked separately as malformed (`ERR_MALFORMED`), not as the oversize control; SHA-256 of every state DB (root, writer idle) unchanged except refusal-free reads; (r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` condition 5, exact text:) "Require unchanged database, witness, and lock hashes. Record before and after WAL and SHM evidence. SHM churn and creation or removal of an empty WAL are admissible. A new or changed nonempty WAL must be shown to contain no new committed changes before the control passes."; (e) `sudo -u nobody` connect → `EACCES` (DAC, disclosed, not a peer check); (f) `sudo -u jarvis test -w /run/jarvis-state` fails; (h) `sudo install -o jarvis -g jarvis -m 600 /dev/null /srv/jarvis/data/jarvis_safety.db` → A17: blocker `legacy safety artifact present: /srv/jarvis/data/jarvis_safety.db`; root removes that scratch file; (g) R1 + protocol-1 manifest: **NOT RUN on VM** (would require replacing the enrolled manifest); hermetic C-T7; (i) (S-11, O-6) as root: `systemd-run --wait --pipe -p NoNewPrivileges=yes -p PrivateTmp=yes -p ProtectSystem=strict -p ProtectHome=yes -p ReadOnlyPaths=/etc/jarvis -p "ReadWritePaths=/var/lib/jarvis-nightshift /srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups -/var/lib/jarvis-interlock" sh -c 'touch /srv/jarvis/state/x; touch /srv/jarvis/safety/x; touch /etc/jarvis/x'` (the narrowed Night Shift confinement; create `/var/lib/jarvis-nightshift` root 0755 first) → each `touch` fails with `EROFS`, nothing created, HALT SHA-256 == H0 | as stated |
| A20 | F-094 under HALT: start the real sweep unit → exit 3; then `systemd-run --wait --pipe --uid=jarvis --gid=jarvis` with the identical Stage 9b confinement (`NoNewPrivileges ProtectSystem=strict ProtectHome PrivateTmp ReadWritePaths=/srv/jarvis/data ProtectKernelTunables ProtectKernelModules ProtectControlGroups RestrictSUIDSGID LockPersonality CapabilityBoundingSet=`) minus the ExecStartPre, running `/srv/jarvis/venv/bin/python -B -m core.reconciliation_sweep` (the real unit's interpreter) | exit 2; JSON `"role": "reconciliation_sweep"`, `workspace_writable: false`, no `workspace not writable` blocker, exactly the HALT blocker; writer journal has no `SWEEP_PASS`; (r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` condition 5, exact text:) "Require successful journal capture and absence of both `SWEEP_PASS` and `STATE-WRITER-SWEEP` in the applicable negative window." |
| A20b | **cross-UID positive peer (B-1, B-T12b).** Run after A16 and **before A18** (the real sweep unit must not be loaded, so the transient unit name is free): `systemd-run --wait --pipe --collect --unit=jarvis-reconciliation-sweep.service --uid=jarvis --gid=jarvis /srv/jarvis/venv/bin/python -B -c "<send one SWEEP_PASS via core.state_client>"`; then the same client code from `sudo -u jarvis` in a shell | transient-unit peer: reply `refused: HALTED` (peer accepted; status check #1 saw HALT), heartbeat generation unchanged; shell peer: `ERR_SWEEP_PEER`; writer journal shows the pidfd admission for the first, refusal for the second |
| A20c | **same-UID negative path (CQ-3, B-T28).** Before A18: start `systemd-run --collect --unit=jarvis-reconciliation-sweep.service --uid=jarvis --gid=jarvis sleep 120`; from a separate `sudo -u jarvis` process: (1) `echo $$ > /sys/fs/cgroup/system.slice/jarvis-reconciliation-sweep.service/cgroup.procs`; (2) `PTRACE_ATTACH` to the unit's `sleep` (Python `ctypes`); (3) `open('/proc/<pid>/mem','r+b')`; (4) `systemctl start jarvis-reconciliation-sweep.service` without sudo; stop the transient unit; then `systemctl reset-failed jarvis-reconciliation-sweep.service` (r2.1, F-7) so A18 can install the real unit; (5) (r2.1, N-r2-4) static check: the sweep unit's `WorkingDirectory=/srv/jarvis/app`, every entry of `sys.path` printed by `/srv/jarvis/venv/bin/python -c 'import sys;print(sys.path)'` run from that directory, and their ancestors are root-owned and not group/other-writable; (r2.9, condition 5) the checked entries are those of the actual A20c `python -c` invocation and their ancestors, including the working directory represented by the empty entry | (1) EACCES/EROFS; (2) EPERM; (3) PermissionError; (4) refused (no polkit grant); no `SWEEP_PASS` in the writer journal; (r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` condition 5, exact text:) "Require successful journal capture and absence of both `SWEEP_PASS` and `STATE-WRITER-SWEEP` in the applicable negative window." |
| A21 | inside that confinement: `PING` on `state.sock` ok; write in workspace → `EROFS`; write in data ok | as stated |
| A22 | stop verification (O-5). **(r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` F-A22, exact text:)** "Require a successful control-socket `PING` and capture the live, nonempty writer `ControlGroup` before stopping the socket and service. Run both verifier controls as root via `/usr/bin/python3 -I -B`, passing the tested unit and its captured cgroup. Require exit 0 for the positive control and exit 1 identifying the survivor for the negative control. Verify H0 in both cases." Positive control: `systemctl stop jarvis-state-writer.socket jarvis-state-writer.service`, then `sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg"` (interpreter, script, unit and cgroup as separate arguments); negative control: throwaway `systemd-run --uid=jarvis-state -p KillMode=none sh -c 'sleep 600 & sleep 1'` stopped → verifier (same invocation form, that unit and its captured cgroup) exit 1 naming the survivor, **HALT already present → untouched** (H0 unchanged); root kills the survivor; restart the socket | positive exit 0; negative exit 1 naming the survivor; H0 unchanged after each |
| A23 | tripwire (AppArmor enforced on the VM). **(r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` condition 5, exact text:)** "Run the confined throwaway probe with `/usr/bin/python3 -I -B -S`. Attempt `os.execv('/bin/true', ['true'])`. Catch only the expected `EACCES` at that call and emit `A23-EXPECTED-EACCES` for the kit to verify. Require the matching AppArmor exec denial and the journal alert `JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched)`." Probe unit: throwaway `systemd-run -p AppArmorProfile=jarvis-state --uid=jarvis-state`; run the tripwire service once (as root via `/usr/bin/python3 -I -B`, deploy/state scripts are mode 100644) | alert line `JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched)`; every alert reason recorded; HALT untouched (H0) and cursor nonmutation of the dry run verified; allowlisted getattr lines produce no alert (source of the evidence recorded; if there is no live allowlisted `getattr` sample, E-T5 is identified as the hermetic evidence); `--dry-run --assume-halt-absent --since-boot` (r2.6: the real run already advanced the cursor, `RESULT-E.md`) prints `would create /etc/jarvis/HALT` and writes nothing |
| A24 | operator raise (finding 10): `sudo runuser -u jarvis-state -- /usr/bin/python3 -I -B -c "<AutonomyDial(<state>/jarvis_autonomy.db).set_level(PROPOSE, by='operator', operator=True)>"`; then `jarvis` `AUTONOMY_LOWER` to `ACT_AND_REPORT`; then to `OBSERVE` | `AUTONOMY_CURRENT` = PROPOSE; upward → `ERR_AUTONOMY_RAISE`; OBSERVE restored |
| A25 | HALT still asserted | `stat` = `root:root 644 1`, SHA-256 == H0 |
| A26 | fresh status as `jarvis` (`SafetyReader().status()`) | `sources == [halt_file]` |
| A27 | trip (last): as `jarvis` `SafetyReader().trip("vm proof", by="proof")` | `code TRIPPED`, confirmed by `SAFETY_STATUS`; sources then include `database`, `witness`, `halt_file`, `process_latch`; DB `updated_by = "jarvis-peer:proof"`; (r2.4, Council N-1, exact text:) `code TRIPPED`, confirmed by `SAFETY_STATUS`. Sources include `database`, `witness`, `halt_file`, and `process_latch`. DB `updated_by = "jarvis-peer:proof"`. The writer journal records `TRIP` from uid `jarvis`. `enroll verify` exits 4. With the writer socket still active, the identical `enroll commit` re-run exits 1 with the prefix `REFUSED: B0 writer/activation-route inventory:` and identifies the active `jarvis-state-writer.socket`. Record the writer PID finding when the writer process is present. Nothing is written by the re-run, per §4.3. |
| A27i | (r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 4) placement, scope and proof rows: the A27i block below this table (it replaces the r3.0 A27i-0..A27i-9 rows) | as stated there |
| A28 | optional hermetic suite as an unprivileged user, same command-scoped `PYTHONPATH` and `-p no:cacheprovider` (CQ-11); the r2.1 conftest seam (F-5) keeps legacy tests independent of the clone's enrolled `/etc/jarvis` | counts recorded; NOT RUN if a wheel failed verification |
| A29 | teardown: (r3.0) include the A27i archive (A27i-9: hashes, configuration, journals and teardown evidence, and the removal of every probe artifact); tar logs + outputs, SHA-256, copy off; poweroff; `VBoxManage unregistervm <clone> --delete`; `list vms` | only original VMs; gateb2 state records byte-identical; cleanbase `showvminfo` diff = linked-clone media churn only |

**A27i placement, scope and rows (r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 4, exact text; it replaces the r3.0 placement text
and rows; all existing incident, writer and journal evidence requirements are kept except where the r2 ruling refines them;
r3.3: the Formal Clone A and Authorized HALT-held diagnostic clone rows and the common probe acceptance text below the table
are the exact text of `COUNCIL-b6r1-interlock-v2-r5`):**
> Run A27i after all of A27 and before A28/A29. Keep H0 and R0 verified, byte- and identity-unchanged, through the teardown of Clone A and every diagnostic fixture. The reviewed proof-only drop-in may use the literal guarded unit with an inert main on those named disposable clones. For admission-dependent rows only, it may use a separately named, root-owned, independently reviewed and hash-pinned admission executable derived from the candidate. Its only semantic fixture substitution is the source of the two admission flag observations. Use a fixed, root-private fixture anchor for those observations and verify both real flags at entry and at the final boundary. Fail closed on any custody, clone identity, effective-command or flag-verification error. Keep the candidate’s manager identity, record checks, locking and `PENDING` publication. Post-stop, alert, status, replay and writer use the reviewed production bytes. Install the variant outside the production install set. Revalidate the inert `ExecStart` before each use and after each boot. No environment switch or proof mode is allowed in the production helper.

| Location | Required rows and evidence |
|---|---|
| **Formal Clone A** | Run **A27i-0** and **A27i-1** with the reviewed production configuration and helpers. Require reviewed installation and effective configuration. At A27i-1 require production HALT exit 3, one correlated journal-only `REFUSED_START`, no later start precommand or main execution, unchanged inventory under Condition 2, and zero writer TRIPs. Run **A27i-2** with the reviewed `identical` inert probe and stock helpers. Require exactly one failing precommand, the stock restart-block check exiting 4 with its exact `JARVIS-RESTART-BLOCK-REFUSAL` line, and no admission-helper execution. Run **A27i-3h** with the reviewed `norb` inert probe and stock helpers. Require exactly one failing precommand, stock admission exiting 3 with its exact `JARVIS-INTERLOCK-ADMISSION-FLAG phase=initial` line naming `HALT` and the same invocation. Require zero unit HALT and restart-block precommand executions and zero unit HALT or restart-block refusal lines. Apply the common probe acceptance text to both rows. Then run **-3a/-3b and -4 through -8** with the admission fixture and inert main under the existing proof requirements. Require missing and previous unresolved record refusal, two `PENDING` → `CLEAN` cycles, and the prescribed stop, marker, boot, writer and handler fault cases. Keep the original invocation and boot evidence, persisted state, cursor-bounded captures, writer peer PID and UID, correlation ID, and authenticated DB/witness read-back. Retain the deterministic late-flag test after `PENDING` preparation. The incident rows on post-A27 Clone A prove re-TRIP. |
| **Authorized HALT-held diagnostic clone** | Rehearse the amended kit before formal proof. On an enrolled, untripped fixture, run **D-IL-S12** with the maintenance inhibit, C8 quiescence, a residual-file negative control, and the uninstall → `VERIFIED` → reinstall sequence. Run **D-IL-ARMED** before any incident-producing diagnostic on that fixture, including **D-IL-V9-rb**. If an incident has already tripped the fixture, use a fresh authorized, enrolled, untripped HALT-held diagnostic fixture. Immediately before the test start, require authenticated writer status from the live writer showing DB `ARMED`, witness `ARMED`, and `writer_latched=false`. On any failed precondition, record FAIL and skip the test start and transition assertion. With the reviewed inert admission fixture, require the intended admission outcome, one durable incident, one correlated accepted writer TRIP, and authenticated post-incident read-back showing DB `TRIPPED`, witness `TRIPPED`, and `writer_latched=true`. The transition verdict requires all of that evidence from the same test. Run the V9 capture positive control and failure paths in rehearsal. Run **D-IL-V9-rb** with the reviewed `identical` probe and stock helpers. Require exactly one failing precommand, the stock restart-block check exiting 4 with its exact refusal line, no admission-helper execution, and the common probe acceptance evidence. For **D-IL-V9-halt**, remove the probe, verify production configuration, and require HALT exit 3, one correlated journal-only `REFUSED_START` attributed to `unit-halt-line`, unchanged inventory under Condition 2, and zero writer TRIPs in that window. Label these rehearsals diagnostic. |
| **Clone B / authorized V9D** | Run the existing V9 sequence. At V9-3-interlock use the production unit and stock helpers, inside the existing authorized HALT trap, with R0 unchanged. At V9-8 require HALT precedence after reassertion. Keep the original V9 evidence and apply Condition 2’s inventory definition. No admission fixture, synthetic release record, or incident injection belongs in V9. |
| **A27i-9 and A29** | On Clone A, drain jobs, remove every proof helper, anchor, drop-in, mode file and fault artifact, and confirm the base production command before uninstall. Prove C8 absence and H0/R0, retain post-A27 `verify` exit 4, and archive candidate and fixture hashes, configuration, journals, and teardown evidence at A29. |

> **Common probe acceptance — A27i-2, A27i-3h and D-IL-V9-rb.** Verify the reviewed effective probe configuration before starting. Require H0 and R0 verified and unchanged in identity and bytes. Start once and obtain a successful, well-formed, cursor-bounded capture tied to the guarded unit, boot, start job and invocation. Require a failed start with manager result `exit-code`, the row-specific precommand source and exit, zero successful admissions, and zero `ExecStart` executions. Require one post-stop terminal `UNCORRELATED_STOP` with exit 1 and incident detail identifying the unexpected start precommand list. Require zero `REFUSED_START` terminals and zero journal-only `REFUSED_START` callbacks. Require exactly one new durable incident for that boot and invocation. Verify HALT and `RESTART_BLOCK` confirmed in order, followed by one confirmed TRIP and the recorded alert disposition. Match the TRIP leg correlation ID and child PID to exactly one accepted `STATE-WRITER-TRIP` with the same correlation ID and peer PID, the manifest-reader UID, and `code=TRIPPED`. Require authenticated read-back of DB and witness `TRIPPED`. Apply the Condition 2 no-follow inventory and lock checks. The sole permitted non-lock delta is the new incident entry. Preserve the admission record as found, including absence if absent at entry, and require no `PENDING` or `CLEAN` publication for the test invocation and unchanged marker inventory. Fail the row on missing, ambiguous, invalid, or extra evidence.

**A27i-6c (r3.1, Condition 6, exact text):**
> A27i-6c runs two interruption cases. First, kill the identified post-stop control process while it waits for the record lock. Record the live control PID and manager state and require the matching `PENDING` record, no `CLEAN`, and refusal of the next admission. Second, use a separately reviewed Linux-root fault harness to stop the post-stop process after the real marker rename into the private claim and before durable CLEAN publication. Establish the claim and matching `PENDING` before killing the process. Require preserved evidence, no CLEAN receipt and refusal of the next admission. Keep I2-T22 as a regression for the publication-exception path. Report all three observations by the point of interruption they actually cover.

**A27i-8 overlap case and incident status (r3.1, Condition 7, exact text):** Keep the existing instance name. Add to the runbook: “After any interlock incident, run `jarvis-death-check --status` within the bounded handler window and after the handler becomes quiescent. Account for every incident ID, including one with no terminal handler record. Under authorized recovery, replay only unfinished legs by incident ID. Reconcile an indeterminate TRIP against authenticated writer evidence before retrying. A durably confirmed TRIP must never be replayed.” Add an A27i-8 overlap case in which the first callback remains active when the second failure arrives. Prove distinct durable incidents, bounded discovery of the unhandled incident, and replay without repeating a confirmed TRIP. An ambiguous commit remains unresolved for authorized recovery.

**A27i kit corrections (r3.7, `COUNCIL-b6r1-interlock-v2-r9` items 2-4, exact; these rows state the required evidence for
A27i-7-refusing, A27i-3d and A27i-8b and supersede any earlier kit expectation for them):**

> 2. **A27i-7-refusing requires `INDETERMINATE`.** The active writer socket can accept and queue a request while the service refuses startup. Zero writer TRIPs in the capture window establishes only what was observed in that window. The stopped and masked controls still require `UNCONFIRMED` with `delivered=NO`. [TRIP classification](/D:/jarvis-work/b6r1/wtfull-59e9863/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check:1051) · [A27i-7 evidence](/D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261215c-20261214T223306Z/out/steps/65-A27i-7.out:581)

| Control | Required evidence |
|---|---|
| **A27i-7-refusing** | Keep the writer socket active and require the writer service to refuse startup. Require one correlated TRIP attempt reporting `delivered=UNKNOWN`, a durable TRIP leg of `INDETERMINATE`, and zero `STATE-WRITER-TRIP` entries in the cursor-bounded fault window. Require both real flags held, HALT and `RESTART_BLOCK` legs `CONFIRMED`, alert `NO_TRANSPORT`, and a visibly failed handler with durable state `INCOMPLETE`. Forbid automatic retry. Authorized recovery must reconcile the indeterminate attempt against authenticated writer evidence before any retry. |

> 3. **Extend r5 common probe acceptance to A27i-3d.** The fixture’s single precommand fails the exact-list check, so the late admission refusal and the subsequent `UNCORRELATED_STOP` are both required evidence. The late-flag case publishes `PENDING` before the final check and restores the prior record on refusal. [Admission record and final check](/D:/jarvis-work/b6r1/wtfull-59e9863/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check) · [A27i-3d evidence](/D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261215c-20261214T223306Z/out/steps/54-A27i-3d.out:137)

| Control | Required evidence |
|---|---|
| **A27i-3d — deterministic late HALT** | Start from the verified `RELEASED` record with the reviewed one-precommand admission fixture and inert main. Introduce fixture `HALT` only at the final observation, after publication of the invocation’s `PENDING` record. Require exactly one invocation-correlated `JARVIS-INTERLOCK-ADMISSION-FLAG phase=final` line naming `HALT`, an admission terminal `class=REFUSED_HALT rc=3`, a failed start with manager result `exit-code`, no successful admission or main execution, and restoration of the prior `RELEASED` record bytes. Apply r5 common probe acceptance with this record sequence: `RELEASED` → `PENDING` → restored `RELEASED`, with no `CLEAN` publication and unchanged marker inventory. Require one post-stop `UNCORRELATED_STOP` terminal with exit 1 and detail identifying the unexpected start precommand list, one durable incident for the same boot and invocation, the ordered confirmed flag legs, and exactly one correlated confirmed writer TRIP with authenticated DB and witness read-back. Require durable alert `NO_TRANSPORT` and handler `INCOMPLETE`. |

> 4. **A27i-8b allows zero or one writer TRIP in the kill-and-thaw window.** Record the live TRIP child PID before killing the handler. If a writer TRIP appears, require `peer_pid` equal to that recorded PID, the manifest-reader `peer_uid`, and `code=TRIPPED`. A queued request may commit after thaw even when the killed handler produced no terminal TRIP leg. Keep the zero-TRIP requirement for the second replay and require authenticated reconciliation before any retry of an ambiguous attempt. [A27i-8b evidence](/D:/jarvis-work/b6r1/vmproof/runs/jarvis-b6r1-diag-261215c-20261214T223306Z/out/steps/66-A27i-8.out:401)

**Inventory in A27i refusal rows (r3.1; r3.4):** "unchanged root record and marker inventory" is judged by the inventory
text quoted in §6 WP-I (r3.4: the `COUNCIL-b6r1-interlock-v2-r6` shared-tree text; lazy `.lock` / `.handler.lock` rules; every other entry by no-follow identity, custody and
content; a failed scan, stat, mount check, ACL check or hash invalidates the observation).

**Stop-order probe (r3.1, Condition 3, exact text):** Replace probe 5a/5b’s stop stimulus with starting this test-only target once per trial, from inactive, with both stand-ins confirmed live.

```ini
[Unit]
Description=Stop both systemd ordering proof stand-ins
Conflicts=sdprobe-pl.service sdprobe-wr.service
After=sdprobe-pl.service sdprobe-wr.service
```

> Capture the single transaction’s jobs and monotonic events. With the ordering edge, require platform post-stop completion before writer TERM. For the negative control, remove only the writer ordering edge and retain the same delayed post-stop. Require the writer to stop while the platform stop is still outstanding. Keep the separate restart-policy controls. A27i-6d additionally requires a real orderly reboot and the previous-boot CLEAN receipt. Host shutdown ordering covers the platform stop. It does not guarantee time for an asynchronous failure handler during an abnormal shutdown.

**Alert sandbox evidence (r3.1, Condition 1):** the Linux-root integration test quoted in §6 WP-I runs on an enrolled
disposable clone before formal proof; `SHA_ALERT` is re-pinned from independent review.

Clone A R0 (r3.0): `sha256sum /etc/jarvis/RESTART_BLOCK` recorded after A10, as V9-0 records it on Clone B.

Recorded as **NOT RUN** on clone A: HALT-absent refusal (Council Q3; D-T4 only); R1 with a protocol-1 manifest (C-T7 only);
`SWEEP_PASS` HALT-during-pass and publication races (B-T13, B-T27 only); A7/A28 if CQ-11 is not PASS; (r3.0) the real
platform's admitted lifecycle (HALT forbids it on Clone A; the inert main and admission fixture prove only the exercised
components, Council DISSENT/RISKS of both interlock rulings).

**Journal clauses (r2.7):** every "writer journal" expectation in 7.2/7.3 is checked against the §3.6 lines. A20b: one
`STATE-WRITER-SWEEP ... swept=false refused=HALTED heartbeat_at=-` line for the accepted transient-unit peer, and only a
`STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER verb=SWEEP_PASS ...` line for the shell peer. A27 (Council text unchanged): its
"writer journal records `TRIP` from uid `jarvis`" is the line `STATE-WRITER-TRIP peer_uid=<jarvis uid> ... code=TRIPPED ...`.

### 7.3 Clone B `jarvis-b6r1-v9-<yymmdd>` (Owner Decision 50; the only HALT removal anywhere)

| Step | Action | Expected |
|---|---|---|
| V9-pre | the HP authorization record names the exact clone `jarvis-b6r1-v9-<date>` and Decision 50; the proof script carries that name and refuses to run on any other VM name (`VBoxManage showvminfo` name check on the host, `hostname`/machine marker file written at V9-0 on the guest) | record present |
| V9-0 | H1-H3; A0-A3 (incl. venv provisioning), A8, A10 (host-streamed, custodian confirmation recorded), A11, A14, A15 scripted (same commands); record `sha256sum /etc/jarvis/RESTART_BLOCK` as **R0** | as clone A |
| V9-1 | install the sweep service + timer (Stage 9b text; timer **not** enabled); (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 6, exact text:) V9‑1 installs the reviewed Stage 9 platform unit and Stage 9i interlock under HALT, without enabling the platform. (Stage 9 text including the F-A18 provisioning; Stage 9i text, §8.6a) | `systemd-analyze verify` clean; (r3.0) every Stage 9i check passes (hashes equal the review record, merged configuration, command order, helper custody, mount policy, modes); platform not enabled; HALT and `RESTART_BLOCK` held |
| V9-2 | A17 preflight | GO-READY shape |
| V9-3 | release (proof script, logged, Decision 50). The script installs `trap` handlers so that on **any** failure or exit after this point it re-asserts HALT (`touch`, `chown root:root`, `chmod 0644`, `sync`) before exiting. Then: `sudo rm -- /etc/jarvis/HALT`; `sudo systemctl restart jarvis-state-writer.service`; from `jarvis`: `SAFETY_STATUS` with credential check (reply pid == the **new** `MainPID`, uid/gid jarvis-state) | HALT absent; `writer_latched false` from the authenticated fresh writer; `RESTART_BLOCK` present with SHA-256 == R0 (CQ-4); (r3.0) production-unit restart-block enforcement is proven only by V9-3-interlock and stays **UNVERIFIED** until it passes (CQ-4 (r3.0)) |
| V9-3-interlock | (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 6, exact text; inside the V9-3 trap window, before V9-4; HALT is not touched by this step:) V9‑1 installs the reviewed Stage 9 platform unit and Stage 9i interlock under HALT, without enabling the platform. In the existing Decision 50 trap window, after authenticating the fresh writer and verifying R0, record the boot ID and journal cursor. Start the production unit once. Wait within a bounded deadline for the corresponding manager result and a unique handler terminal record. Require a failed start, attributable restart-block precommand exit 4, and the exact refusal line. Correlate by trusted unit, boot and invocation evidence. Require a successful capture showing no death-check admission, no `ExecStart` execution, no HALT-refusal line and no writer TRIP. Prove the execution capture with a live positive control on an inert probe in rehearsal. Require unchanged root record and marker inventory, HALT absent, R0 unchanged, and an authenticated writer still reporting `writer_latched=false`. Fail inside the trap before V9‑4 on any missing, ambiguous or invalid observation. At V9‑8, repeat the correlated production refusal with HALT restored and require status 3 to win. | `V9-3-interlock PASS` only when every required observation holds; on any missing, ambiguous or invalid observation: FAIL inside the trap before V9-4 (the trap reasserts HALT); (r3.1, `COUNCIL-b6r1-interlock-v2-r2` Conditions 2 and 4) production unit and stock helpers only, no admission fixture, synthetic release record or incident injection; "unchanged root record and marker inventory" judged by the Condition 2 definition (§6 WP-I) |
| V9-4 | A17 preflight again (only after V9-3's authenticated `writer_latched false`) | exit 0, `Preflight passed. All known protected paths passed writability checks.`, every check `[ok  ]`, no blockers |
| V9-5 | `sudo systemctl start jarvis-reconciliation-sweep.service` (once) | exit 0; JSON `swept: true`; writer journal line `STATE-WRITER-SWEEP peer_uid=<jarvis> ... swept=true refused=- heartbeat_at=<t>` (§3.6 format; checkable) for the `SWEEP_PASS` accepted from uid jarvis, cgroup `/system.slice/jarvis-reconciliation-sweep.service`; heartbeat generation 0 on a fresh row, +1 on an existing row (r2.5, F-ALIGN-5); `last_swept_at` within 5 s of the journal timestamp; `_heartbeat_admissible` true (read via `runuser -u jarvis-state`) |
| V9-6 | start the sweep unit again at once; `SWEEP_PASS` from a `jarvis` shell | `ERR_SWEEP_RATE` (generation unchanged); `ERR_SWEEP_PEER` |
| V9-7 | `/route` refusal at real GO: as `jarvis`, `/srv/jarvis/venv/bin/python -B -m core.route_entrypoint` with a non-service step payload (valid STRICT mission id) | (r2.7, integrated review K-3) in R1, `main()` calls F-108 `supervise()` first, which refuses with `F108_NOT_AVAILABLE_IN_R1` before any Codex-disabled check (§5.2 refusal order; W17): expect that refusal (non-zero exit, nothing dispatched); `LEDGER_LOOKUP` null; no INTENT row for that correlation. `/route` refuses every step in R1 mode (W17). The `CODEX_DISABLED` path itself is proven hermetically (X-T8, X-T17) |
| V9-8 | re-assert HALT (also the `trap` path): `sudo touch /etc/jarvis/HALT; sudo chown root:root /etc/jarvis/HALT; sudo chmod 0644 /etc/jarvis/HALT`; A17; start the sweep unit; (r3.0, exact text:) At V9‑8, repeat the correlated production refusal with HALT restored and require status 3 to win.; `sha256sum /etc/jarvis/RESTART_BLOCK` | GO-READY shape; sweep exit 3; (r3.0) production unit refused with HALT status 3 winning, correlated by unit, boot and invocation; RESTART_BLOCK == R0; (r3.1) record and marker inventory judged by the Condition 2 definition |
| V9-9 | teardown as A29; clone deleted (on completion **or** failure) | as A29 |

**V9 proof rules (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 6, exact text):**
> Use trusted journal fields, live manager/job evidence and positive-control execution observation. Post-exit `ExecMainPID`, `InvocationID`, timestamp-only windows, and a failed journal query cannot satisfy a proof gate. Live-test the exact packaged shell and its failure paths on a separately authorized throwaway clone before the HALT-removal run. Preserve the AppArmor ruling’s diagnostic, review, suites and formal-proof gates. V9 removes only HALT, only on the named clone, and the existing trap, controller reassertion, and teardown remain mandatory.

### 7.4 After the clones: WSL2 `jarvis-kernel`

Only after the owner enables the hypervisor (Decision 34). Allowed without further authorization: read-only probes
(`cat /sys/kernel/security/lsm`, `cat /sys/module/apparmor/parameters/enabled`, `ls /sys/kernel/security/apparmor/`,
`uname -r`, `SO_PEERPIDFD` probe, `stat -f -c %T /sys/fs/cgroup`, `findmnt -n -o TARGET --target /srv/jarvis/safety`).
Any write-bearing step (Stage 2, enrollment, units) needs explicit host-specific authorization and **human execution**
with HALT asserted (Council Q5). V9 never runs there.

**Stays UNVERIFIED on WSL2 until its own proof:** AppArmor presence/enforcement (if absent: record ABSENT; arming then
needs a separately approved configuration, O-5); `SO_PEERPIDFD` (kernel ≥ 6.5; absent → no heartbeat ever, recovery stays
disabled); cgroup v2 `cgroup.events` (verify-stopped fails closed without it); `/dev/kmsg` → journald DENIED transport
(tripwire degraded); writer authentication (`SCM_CREDENTIALS` per reply, CQ-2) and pidfd `poll` liveness on the
Microsoft kernel; YAMA presence and `ptrace_scope` ≥ 1 (absent → R1 preflight blocker, no GO); SAME_AS_ROOT for `/etc/jarvis` and identity
self-bind for the store; systemd version behaviour of `AppArmorProfile=` when AppArmor is absent; SQLite sidecar
mode/owner. ENFORCED on WSL2 means "against the `jarvis` uid inside the distro" only (`wsl -u root` and Windows-side VHDX
access bypass DAC; Decision 34 W4).

---

## 8. Runbook changes (`02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`, applied only by WP-E; r3.0: the interlock text by WP-I)

Line numbers are at `2be407b`. "Replace" = exact replacement text; keep every other line.

### 8.1 Stage 2

(a) In the jarvis account block (`:143-146`), replace the condition fragment `"$(id -G jarvis)" != "$gid" ||` with:
```
      ( "$(id -G jarvis)" != "$gid" &&
        "$(id -G jarvis)" != "$gid $(getent group jarvis-stateread | cut -d: -f3)" ) ||
```
(r2.5, D-K1/F-ALIGN-4: the r2 fragment put `! { ...; }` inside `[[ ]]`, which is invalid bash; this `[[ ]]`-native
grouping is the equivalent predicate: STOP unless `id -G jarvis` is exactly `<gid>` or `<gid> <jarvis-stateread gid>`.
WP-E applies this form; the proof records `bash -n` of the whole block.)
(b) Insert after `:151` (after the jarvis block's closing fence) a new block:
```bash
( set -euo pipefail
# F-093 R1: the state writer's own account. It owns every protected runtime store; jarvis never does.
if ! getent passwd jarvis-state >/dev/null; then
  if getent group jarvis-state >/dev/null; then
    echo 'STOP: jarvis-state group exists without the expected account' >&2; exit 1
  fi
  sudo useradd --system --user-group --no-create-home \
    --home-dir /nonexistent --shell /usr/sbin/nologin jarvis-state
fi
IFS=: read -r s_account _ s_uid s_gid _ s_home s_shell < <(getent passwd jarvis-state)
sys_uid_max=$(awk '$1 == "SYS_UID_MAX" {print $2}' /etc/login.defs)
sys_uid_max=${sys_uid_max:-999}
if [[ "$s_account" != jarvis-state || "$s_uid" -eq 0 || "$s_uid" -gt "$sys_uid_max" ||
      "$s_home" != /nonexistent || "$s_shell" != /usr/sbin/nologin ||
      "$(id -gn jarvis-state)" != jarvis-state || "$(id -G jarvis-state)" != "$s_gid" ||
      -n "$(getent group jarvis-state | cut -d: -f4)" ||
      "$(awk -F: -v g="$s_gid" '$4 == g' /etc/passwd | wc -l)" -ne 1 ||
      "$(sudo passwd -S jarvis-state | awk '{print $2}')" != L ]]; then
  echo 'STOP: incompatible jarvis-state account; review it, do not silently alter it' >&2
  exit 1
fi
# Traverse-only group for /srv/jarvis/state: exactly one member, jarvis.
getent group jarvis-stateread >/dev/null || sudo groupadd --system jarvis-stateread
id -nG jarvis | tr ' ' '\n' | grep -qx jarvis-stateread || sudo usermod -a -G jarvis-stateread jarvis
test "$(getent group jarvis-stateread | cut -d: -f4)" = jarvis ||
  { echo 'STOP: jarvis-stateread members must be exactly jarvis' >&2; exit 1; }
for a in jarvis jarvis-state; do
  sudo test ! -e "/var/lib/systemd/linger/$a" || { echo "STOP: linger enabled for $a" >&2; exit 1; }
done
)
```
(c) In the sudo review paragraph (`:153-157`) replace `sudo -l -U jarvis` with `sudo -l -U jarvis` and `sudo -l -U jarvis-state`.
(d) In the layout block replace `:180-182` with:
```bash
# B6 safety store (layout v2, F-093 R1): root-owned, sticky; the state writer's group (jarvis-state)
# may create files (SQLite sidecars, witness); others (jarvis) may only traverse. Fresh host only.
if sudo test -e /srv/jarvis/safety && [ -n "$(sudo ls -A /srv/jarvis/safety)" ]; then
  echo 'STOP: /srv/jarvis/safety is not empty; prior safety state needs a separately authorized migration' >&2; exit 1
fi
sudo install -d -o root -g jarvis-state -m 1771 /srv/jarvis/safety
# Protected runtime state (audit, autonomy, ledger, recovery stores): owned by jarvis-state;
# jarvis may only traverse (to let ScopeGuard stat each file), never read or write.
sudo install -d -o jarvis-state -g jarvis-stateread -m 0710 /srv/jarvis/state
# Root-only destination for backups of protected state (Stage 12).
sudo install -d -o root -g root -m 0700 /srv/jarvis/backups-protected
```
(e) Replace `:200` with:
```bash
test "$(stat -c '%U:%G %a %F' /srv/jarvis/safety)" = "root:jarvis-state 1771 directory" || { echo 'STOP: safety store' >&2; exit 1; }
test "$(sudo stat -c '%U:%G %a %F' /srv/jarvis/state)" = "jarvis-state:jarvis-stateread 710 directory" || { echo 'STOP: state dir' >&2; exit 1; }
```
and add `/srv/jarvis/state` to the ACL check argument list at `:207`.
(f) Replace `:235-243` ("Verify jarvis genuinely cannot clear its own halt" through "decoration.") with:
```
**Verify neither service account can clear the halt (non-mutating):**

    ( set -euo pipefail
    for p in /etc/jarvis /etc/jarvis/HALT; do
      for a in jarvis jarvis-state; do
        if sudo -u "$a" test -w "$p"; then echo "STOP: $a can write $p" >&2; exit 1; fi
      done
    done
    echo 'PASS: neither jarvis nor jarvis-state can write /etc/jarvis or HALT'
    )

**STOP unless it prints PASS.** If either account can write there, the kill switch is decoration.
```
(g) (r2, S-7) Append to the layout block (before its closing `)`):
```bash
# The state writer admits a sweep heartbeat only if same-UID processes cannot ptrace the sweep (YAMA >= 1).
ps_scope=$(cat /proc/sys/kernel/yama/ptrace_scope 2>/dev/null || echo missing)
case "$ps_scope" in 1|2|3) ;; *) echo "STOP: kernel.yama.ptrace_scope=$ps_scope; need 1 or higher" >&2; exit 1 ;; esac
```
(Do not change the sysctl from this runbook; a host that needs it set is a separate operator decision.)

### 8.2 Stage 5

Replace the DEPLOY-SYNC block `:454-477` (and `deploy/env/jarvis.env.template` body) with:
```ini
JARVIS_HOME=/srv/jarvis
JARVIS_APP=/srv/jarvis/app
JARVIS_WORKSPACE=/srv/jarvis/app/workspace
JARVIS_DATA=/srv/jarvis/data
# F-093 R1: protected runtime state lives here, owned by jarvis-state (Stage 2); its presence selects R1 mode.
JARVIS_STATE=/srv/jarvis/state

JARVIS_HALT_FILE=/etc/jarvis/HALT
JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db
JARVIS_AUTONOMY_DB=/srv/jarvis/state/jarvis_autonomy.db
JARVIS_AUDIT_DB=/srv/jarvis/state/jarvis_audit.db

# Executables (Owner Decision 49): Codex dispatch is disabled; systemctl is bound to the real binary.
JARVIS_CODEX_BIN=disabled
JARVIS_SYSTEMCTL_BIN=/usr/bin/systemctl

# Recovery: empty means nothing is auto-recoverable. Leave empty until Stage 13.
# In R1 mode recovery steps are refused (writer recovery verbs are not implemented).
JARVIS_AUTORECOVER_SERVICES=
JARVIS_BLAST_WIDTH=2
JARVIS_BLAST_TOTAL=4

# Planner: fake (offline; plans nothing real) until an Anthropic API key exists, then claude.
JARVIS_PLANNER_PROVIDER=fake

PYTHONDONTWRITEBYTECODE=1
PYTHONUNBUFFERED=1
```
Keep the line `JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db` exactly (it keys the strict xfail in
`tests/test_deploy_runbook_sync.py:68-74`). After `:498` add: "`JARVIS_STATE` selects R1 mode: the daemon, sweep and
tools then open no protected store themselves; they use the state writer (Stage 5c). `JARVIS_AUDIT_DB` and
`JARVIS_AUTONOMY_DB` must lie inside `JARVIS_STATE`, and `JARVIS_STATE` must not overlap data, workspace or app, or
startup refuses. `JARVIS_CODEX_BIN=disabled` is the only accepted non-path value and makes every Codex dispatch path
refuse; any other non-path value, or leaving it unset, keeps the `executable configuration` blocker. There is no disabled
form of `JARVIS_SYSTEMCTL_BIN`." Delete the now-false "Known gaps" bullet at `:1047-1049` (Stage 9) about both variables
being unset.

### 8.3 Stage 5b (replace `:540-709` entirely)

```
## STAGE 5b — B6 SAFETY ENROLLMENT (P1, fresh host, layout v2)

> **STOP: deployment use needs a recorded owner lift (Owner Decision <N>) after independent review of the exact
> `jarvis-safety-enroll` candidate and a passing target-host proof (Council COUNCIL-b6-enroll-design-r1 Q5). Until
> then this stage runs only on a disposable VM clone; Step 1 refuses elsewhere.** (Replaces the Decision 20 STOP text;
> Owner Decision 47.)

`deploy/cp0708/jarvis-safety-enroll` performs first-time enrollment of a brand-new store only, at manifest protocol 2
(`daemon_uid` = jarvis-state, `store_gid` = jarvis-state's group, `reader_uid` = jarvis). Any existing manifest,
`INSTALLED`, store entry, legacy `/srv/jarvis/data/jarvis_safety.db*` or `/srv/jarvis/state/jarvis_safety.db*`, or a
foreign `RESTART_BLOCK` makes it refuse or STOP; such a host needs the B0-B3 migration ceremony, which is not
implemented. HALT stays asserted throughout; the command never creates, moves or removes it. The INTENT
acknowledgement is **operator-attested** (you re-type the hash after archiving it off the machine); it is not a
cryptographic off-host receipt. Custody is **attested, not verified**. The command writes no on-host evidence file;
capture its output off the machine.

Before running: record HP authorization; fill the custody sheet (ceremony log template) and compute its SHA-256;
confirm continuous custody and that no JARVIS unit, timer, cron, at job or linger session for jarvis or jarvis-state can
start (the command also checks this and refuses).

**Step 0: verify the command's bytes (root).**
    sha256sum /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll /srv/jarvis/app/deploy/cp0708/jarvis-safety-maintenance
Both must equal the reviewed values in the review record `<REVIEW-ID>` (the helper is
`c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552`). STOP on any difference.

**Step 1: preconditions (root). Run once, before the first `prepare` only; never re-run it to resume.**
    ( set -euo pipefail
    systemd-detect-virt --vm -q || { echo 'STOP: not a VM; Stage 5b is VM-only until the owner lift' >&2; exit 1; }
    test "$(stat -c '%U:%G %a %h %F' /etc/jarvis/HALT)" = "root:root 644 1 regular empty file" || { echo 'STOP: HALT' >&2; exit 1; }
    test "$(stat -c '%U:%G %a %F' /srv/jarvis/safety)" = "root:jarvis-state 1771 directory" || { echo 'STOP: store' >&2; exit 1; }
    test "$(sudo stat -c '%U:%G %a %F' /srv/jarvis/state)" = "jarvis-state:jarvis-stateread 710 directory" || { echo 'STOP: state dir' >&2; exit 1; }
    )

**Evidence streaming (all of Steps 2-4).** Run each command **from the off-host controller** over SSH so that its
output is written only there, never to a file on this host:
    ssh <admin>@<host> 'sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll <subcommand> ...' > <subcommand>.out 2> <subcommand>.err
(On a Windows controller wrap it in `cmd /c "..."` so the bytes are not re-encoded.) Do not use `tee` or any on-host
redirect.

**Step 2: prepare (root, streamed).**
    ... jarvis-safety-enroll prepare --daemon-user jarvis-state --reader-user jarvis   > prepare.out 2> prepare.err
Expect exit 0 and `PREPARED`. `prepare.out` is now on the controller (manifest bytes, `manifest_sha256`,
`installation_id`, canonical INTENT, `intent_sha256`, `utc`). **Before Step 3, the custodian confirms the archived bytes
and records a dated confirmation; its SHA-256 is the `--custodian-confirmation-sha256` value.** Exit 1 `manifest exists
(state Pb)`: go to Step 3 with the hashes printed earlier; never regenerate the manifest. Exit 4: STOP, record the output, ask
for an HP recovery decision; do not delete or edit anything in `/etc/jarvis` or `/srv/jarvis/safety` (this includes a
leftover `.safety-manifest.json.*.tmp`).

**Step 3: commit (root, streamed).**
    ... jarvis-safety-enroll commit --daemon-user jarvis-state --reader-user jarvis --manifest-sha256 <..> --intent-utc <..> --intent-sha256 <..> --custody-sha256 <..> --continuous-custody-confirmed --no-prior-install --custodian-confirmation-sha256 <..> --authorization "<decision ref>"   > commit.out 2> commit.err
Expect exit 0 and a last line starting `ENROLLED installation_id=`. Exit 3: re-run the identical command. Exit 4: STOP
as in Step 2.

**Step 4: verify (root, streamed).**
    ... jarvis-safety-enroll verify --daemon-user jarvis-state --reader-user jarvis   > verify.out 2> verify.err
Expect exit 0 `VERIFIED`.
Run `verify` before Stage 5c, with verified HALT asserted and all C8 (B0) conditions satisfied. After writer activation, use this check only in the authorized offline Stage 12 restore procedure.
```
(r2.4: the sentence above is the Council N-2 exact insertion. It must be mirrored verbatim in `deploy/cp0708/README.md`
by WP-D, and kept identical in the runbook by WP-E.)
```

**Step 5: store access is exactly as designed (root; non-mutating).** jarvis cannot read or write the protected store;
both service accounts are denied writes to the protected anchor and flags; jarvis-state keeps its intended store writes.
    ( set -euo pipefail
    sudo sh -c "stat -c '%U:%G %a %h %n' /srv/jarvis/safety /srv/jarvis/safety/* /srv/jarvis/safety/.[!.]* 2>/dev/null || true"
    # Expect: store root:jarvis-state 1771; jarvis_safety.db root:jarvis-state 660 1;
    # jarvis_safety.db.witness jarvis-state:jarvis-state 640 1; any -wal/-shm jarvis-state:jarvis-state 660 1; nothing else.
    for p in /srv/jarvis/safety /srv/jarvis/safety/jarvis_safety.db /srv/jarvis/safety/jarvis_safety.db.witness \
             /etc/jarvis /etc/jarvis/safety-manifest.json /etc/jarvis/RESTART_BLOCK /etc/jarvis/INSTALLED /etc/jarvis/HALT; do
      if sudo -u jarvis test -w "$p"; then echo "STOP: jarvis can write $p" >&2; exit 1; fi
    done
    for p in /etc/jarvis /etc/jarvis/safety-manifest.json /etc/jarvis/RESTART_BLOCK /etc/jarvis/INSTALLED /etc/jarvis/HALT; do
      if sudo -u jarvis-state test -w "$p"; then echo "STOP: jarvis-state can write $p" >&2; exit 1; fi
    done
    for p in /srv/jarvis/safety/jarvis_safety.db /srv/jarvis/safety/jarvis_safety.db.witness \
             /srv/jarvis/safety/jarvis_safety.db-wal /srv/jarvis/safety/jarvis_safety.db-shm; do
      sudo test -e "$p" || continue          # sidecars are optional
      if sudo -u jarvis test -r "$p"; then echo "STOP: jarvis can read $p" >&2; exit 1; fi
      if sudo -u jarvis test -w "$p"; then echo "STOP: jarvis can write $p" >&2; exit 1; fi
      sudo -u jarvis stat -c %n "$p" >/dev/null || { echo "STOP: jarvis cannot stat $p (ScopeGuard needs it)" >&2; exit 1; }
      sudo -u jarvis-state test -w "$p" || { echo "STOP: jarvis-state lost its intended write on $p" >&2; exit 1; }
    done
    sudo -u jarvis-state test -w /srv/jarvis/safety || { echo 'STOP: jarvis-state cannot create files in the store' >&2; exit 1; }
    if sudo -u jarvis ls /srv/jarvis/safety >/dev/null 2>&1; then echo 'STOP: jarvis can list the store' >&2; exit 1; fi
    echo 'PASS: jarvis cannot read or write the protected store; jarvis and jarvis-state are both denied writes to the protected anchor and flags; jarvis-state keeps its intended store writes'
    )

Keep `RESTART_BLOCK`. Its removal belongs to the HP-only release (Stage 15). Preflight reports it but does not fail on it.
```

(r3.0, WP-I) In the runbook's Stage 5b introduction, the interlock sentence ("It also refuses while any cp0708
interlock file or `10-cp0708-interlock.conf` drop-in is installed (... "Layout v2 incompatibility"): install no
interlock before enrollment.") is replaced by a sentence that keeps the C8(d) refusal and points to Stage 9i, followed
by the Stage 5b / 9i text of `COUNCIL-b6r1-interlock-v2-r1` Condition 5, exact:
> Complete enrollment before installing the interlock. Under verified HALT and verified `RESTART_BLOCK`, and with the platform quiescent and no pending jobs, install only the exact reviewed bytes. Compare source and installed hashes to the review record and verify effective units, helper custody, mount policy, modes, and command order. Refuse symlinks, unexpected residue and partial installation. Reload and verify. Leave activation settings and both flags in force.

### 8.4 New Stage 5c (insert after Stage 5b)

```
## STAGE 5c — STATE WRITER (F-093 R1)

> NOT AUTHORIZED for deployment until F-093/F-094 are reviewed, merged and verified. Start the socket only; never
> `enable` here.

Install, as root, from the reviewed app tree: the two units to `/usr/local/lib/systemd/system/` (0644 root:root) and
the profile to `/etc/apparmor.d/jarvis-state` (0644 root:root); then:
    ( set -euo pipefail
    for f in jarvis-state-writer.socket jarvis-state-writer.service; do
      sudo install -o root -g root -m 0644 "/srv/jarvis/app/deploy/state/$f" "/usr/local/lib/systemd/system/$f"
    done
    sudo install -o root -g root -m 0644 /srv/jarvis/app/deploy/apparmor/jarvis-state /etc/apparmor.d/jarvis-state
    if [ "$(cat /sys/module/apparmor/parameters/enabled 2>/dev/null)" = Y ]; then
      sudo apparmor_parser -r -W /etc/apparmor.d/jarvis-state
    else
      echo 'AppArmor ABSENT on this kernel: record it; arming needs a separately approved configuration (Council O-5)'
    fi
    sudo systemctl daemon-reload
    sudo systemd-analyze verify /usr/local/lib/systemd/system/jarvis-state-writer.socket /usr/local/lib/systemd/system/jarvis-state-writer.service
    sudo systemctl start jarvis-state-writer.socket
    stat -c '%U:%G %a %F %n' /run/jarvis-state /run/jarvis-state/control.sock /run/jarvis-state/state.sock
    # Expect root:root 755 directory; jarvis-state:jarvis 660 socket (both).
    )
After the first client connection (Stage 6), read the writer's label from outside:
`cat /proc/$(systemctl show -p MainPID --value jarvis-state-writer.service)/attr/current` must print
`jarvis-state (enforce)` when AppArmor is enabled. The writer creates the protected stores (0600 jarvis-state) at its
first start, at autonomy OBSERVE.

`attach_disconnected` permits AppArmor to mediate the disconnected paths of the two inherited systemd listeners. Keep the writer’s existing namespace settings, socket ownership and modes, and listener FD and pathname validation. Independent review must assess disconnected-path aliasing against the exact candidate policy and record acceptance before formal proof.
```
(r2.9: the last paragraph of the Stage 5c block above is Council `COUNCIL-b6r1-a14-apparmor-r2` condition 1 exact text.)
Followed by two DEPLOY-SYNC blocks (`deploy/state/jarvis-state-writer.socket`, `deploy/state/jarvis-state-writer.service`)
with exactly this text:
```ini
# JARVIS state writer sockets (F-093 R1, CONTRACT-B6-R1). Install under /usr/local/lib/systemd/system.
# NOT AUTHORIZED for deployment until F-093/F-094 are reviewed, merged and verified. Do not enable.
[Unit]
Description=JARVIS state writer sockets (F-093 R1)

[Socket]
ListenSequentialPacket=/run/jarvis-state/control.sock
ListenSequentialPacket=/run/jarvis-state/state.sock
SocketUser=jarvis-state
SocketGroup=jarvis
SocketMode=0660
DirectoryMode=0755
Accept=no
Backlog=64
PassCredentials=yes
RemoveOnStop=yes
Service=jarvis-state-writer.service

[Install]
WantedBy=sockets.target
```
```ini
# JARVIS state writer (F-093 R1, CONTRACT-B6-R1): the only process that opens protected runtime state.
# No HALT ExecStartPre on purpose: it must serve SAFETY_STATUS and TRIP while halted.
# NOT AUTHORIZED for deployment until F-093/F-094 are reviewed, merged and verified. Do not enable.
[Unit]
Description=JARVIS state writer (F-093 R1)
Requires=jarvis-state-writer.socket
After=jarvis-state-writer.socket

[Service]
Type=simple
User=jarvis-state
Group=jarvis-state
EnvironmentFile=/etc/jarvis/jarvis.env
WorkingDirectory=/
ExecStart=/usr/bin/python3 -I -B -S -c "import sys; sys.path.insert(0, '/srv/jarvis/app'); from core.state_writer import main; raise SystemExit(main())"
Restart=on-failure
RestartSec=2
RestartPreventExitStatus=78
NoNewPrivileges=yes
CapabilityBoundingSet=
AmbientCapabilities=
ProtectSystem=strict
ReadWritePaths=/srv/jarvis/state /srv/jarvis/safety
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
PrivateNetwork=yes
RestrictAddressFamilies=AF_UNIX
RestrictNamespaces=yes
RestrictSUIDSGID=yes
MemoryDenyWriteExecute=yes
LockPersonality=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
SystemCallArchitectures=native
NoExecPaths=/srv /tmp /var /run /dev/shm
UMask=0077
AppArmorProfile=jarvis-state
TasksMax=16
MemoryMax=512M
```
(r2.9: the three paragraphs below are Council `COUNCIL-b6r1-a14-apparmor-r1` §8.4 exact text, replacing the r2.8
"starting set" paragraph; the third paragraph is followed by Council `COUNCIL-b6r1-a14-apparmor-r2` condition 6 exact text.)

The `deploy/apparmor/jarvis-state` profile (WP-B) is the exact enforce-mode rule list below. For RQ-3, use complain mode only on an authorized disposable linked diagnostic clone of `jarvis-cleanbase`. Keep HALT asserted from Stage 2 through teardown. Exercise the real writer service and socket with the reviewed Stage 5c unit settings and enough authorized enrollment state for the writer to serve. Capture writer startup, `PING` on both sockets, `SAFETY_STATUS`, and the A15/A16 probe results. Record the profile, boot and audit bounds, and each complain-mode access with its operation, path and requested permissions. Treat audit loss or suppression during the capture window as incomplete evidence and repeat the capture.

Add only individually justified, path-specific `r` rules. First add `/usr/lib/python3.12/ r,` immediately before `/usr/lib/python3.12/** r,`. Add locale, zoneinfo, or later paths only when the census and enforce retest establish their need. Preserve all existing restrictions, explicit denials and B-T22 invariants. Any demonstrated need for permission beyond path-specific `r` requires a separate Council ruling. Copy the final ordered rules into this listing, the deployed profile, and B-T22’s expected list. Retain B-T22’s invariant checks and negative controls.

Repeat A14–A16 under enforce with the final profile. Require working replies, the A15 confinement checks, the A16 reply credentials on both sockets, and zero `jarvis-state` AppArmor denials or audit-loss notices in the positive probe window. Record the installed profile hash and obtain independent review of the exact integrated candidate before formal Clone A proof. Run formal Clone A from A0 on a fresh linked clone using the reviewed archive, applicable recorded HP authorization, fresh enrollment and custody records, and the owner’s dated off-host confirmation of the new `prepare.out` before commit. Keep HALT asserted through teardown. (r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` condition 6, exact text:) Before formal Clone A, run A14–A27 under enforce on a fresh, authorized disposable diagnostic clone using the exact integrated candidate and reviewed proof kit. Record candidate, installed profile, units, and kit hashes, the boot ID, audit-window bounds, and the raw records. Exercise two cold writer starts with PING on both sockets, SAFETY_STATUS, A15, and A16 on both sockets. Run A20b/A20c before A18 and A27 last. Require every applicable outcome, H0 throughout, and zero `jarvis-state` `DENIED` records across the captured windows except the single intentional A23 exec denial. Audit loss, suppression, or an invalid capture within those windows invalidates the pass. Record any separately bounded early-boot notices and preserve tripwire behavior. Keep the rehearsal labelled `DIAGNOSTIC - not proof evidence`. After independent review and the Windows and Linux full suites pass on the final tip, start formal Clone A at A0 with its own authorization, fresh enrollment, and the human owner-custodian’s dated off-host confirmation of that run’s `prepare.out` before commit. Keep HALT asserted through teardown.

(r2.9) Final ordered rule list per Council `COUNCIL-b6r1-a14-apparmor-r2` conditions 1 and 3 (header
`flags=(enforce, attach_disconnected)`; `/usr/lib/python3.12/ r,` immediately before `/usr/lib/python3.12/** r,`;
`/usr/share/zoneinfo/Etc/UTC r,`, `/usr/lib/locale/locale-archive r,`,
`/usr/lib/x86_64-linux-gnu/gconv/gconv-modules.cache r,` immediately after `/etc/localtime r,` in that order). The
approved list excludes both system site directories, both `.pth` files, and both site-related `.pyc` files (the writer
runs with `-S`). It carries no UNIX-stream allow rule, quiet denial, or tripwire exception (condition 2). The committed
file must pass B-T22:
```
abi <abi/4.0>,
include <tunables/global>
profile jarvis-state flags=(enforce, attach_disconnected) {
  audit deny /** x,
  deny network inet,
  deny network inet6,
  signal (receive) peer=unconfined,
  unix (receive, send, accept, getattr, getopt, setopt, shutdown) type=seqpacket,
  /usr/bin/python3.12 mr,
  /usr/lib/python3.12/ r,
  /usr/lib/python3.12/** r,
  /usr/lib/python3.12/lib-dynload/*.so mr,
  /usr/lib/x86_64-linux-gnu/*.so* mr,
  /etc/ld.so.cache r,
  /etc/localtime r,
  /usr/share/zoneinfo/Etc/UTC r,
  /usr/lib/locale/locale-archive r,
  /usr/lib/x86_64-linux-gnu/gconv/gconv-modules.cache r,
  /etc/ssl/openssl.cnf r,
  /etc/passwd r,
  /etc/group r,
  /etc/nsswitch.conf r,
  / r, /etc/ r, /srv/ r, /srv/jarvis/ r,
  /etc/jarvis/ r,
  /etc/jarvis/** r,
  /srv/jarvis/app/ r,
  /srv/jarvis/app/** r,
  /srv/jarvis/state/ r,
  /srv/jarvis/state/** rwk,
  /srv/jarvis/safety/ r,
  /srv/jarvis/safety/** rwk,
  owner @{PROC}/@{pid}/status r,
  owner @{PROC}/@{pid}/mountinfo r,
  owner @{PROC}/@{pid}/fdinfo/* r,
  owner @{PROC}/@{pid}/fd/ r,
  @{PROC}/@{pid}/cgroup r,
  @{PROC}/sys/kernel/random/boot_id r,
  @{PROC}/sys/kernel/yama/ptrace_scope r,
  @{PROC}/@{pid}/stat r,
  # r2: the status supervisor may SIGKILL its own timed-out child (same profile); nothing else is signalled.
  signal (send) set=(kill) peer=jarvis-state,
  signal (receive) set=(kill) peer=jarvis-state,
  /dev/null rw,
  /dev/urandom r,
}
```
No `signal (send)` rule toward the sweep peer is needed: pidfd liveness uses `poll()` (B-1). The writer unit's
`TasksMax=16` covers main + 2 threads + supervisor + 1 status child (3.10). Record the SHA-256 of `/etc/ssl/openssl.cnf` in the evidence (r2 rec 9). The paper list of non-file rule classes
(signal, unix, network, capability (none), ptrace (none), mount (none)) with keep/drop reasons goes in the WP-B PR (r2 rec 5).

### 8.5 Stage 6

Replace the PASS paragraph `:726-731` with: "**PASS for Stage 6:** exit 1, `halted: True`, `safety binding verified:
True`, `restart block: PRESENT (service enforcement unverified)`, `codex dispatch: DISABLED (every Codex dispatch path
refuses)`, every check marked `[ok]` (including `scope_guard_os_enforced = True` and `executable_identity_bound = True`),
and exactly one `BLOCKERS:` entry, reading `kill switch halted: halt file present: /etc/jarvis/HALT; halt file present:
/etc/jarvis/HALT` (start-up latch plus the HALT file). Requires Stage 5c (the writer answers `SAFETY_STATUS`)." Replace
`:742-746` with "Until Stage 5b and 5c are complete, expect `safety binding verified: False` and a `kill switch halted:
... safety binding unavailable` or `state writer unavailable: <code>` blocker." Replace `:748-751` with "Run this as
`jarvis`. Do not run preflight as root or as jarvis-state to work around a refusal." Replace the F-093 STOP box
`:763-791` with: "> **STOP — [F-093](../04-reports-and-reviews/FINDINGS.md) remains OPEN until the R1 remedy
(CONTRACT-B6-R1: account split, state writer, K-2 safety status) is reviewed, merged and verified on this host.** The
R1 layout is what makes `scope_guard_os_enforced = True` truthful: no protected file or parent is writable by
`jarvis`. Do not weaken checks, exempt protected state, change permissions to prevent required database writes, or
remove HALT to obtain a pass. A passing Stage 6 is not deployment authority."

### 8.6 Stage 9 (unit of record; root `deploy/systemd/jarvis-platform.service` and `:889-960` identically)

In the unit: line `# NOT AUTHORIZED for deployment (F-093/F-094): do not install, enable or start.` stays; replace
`After=network-online.target` with `After=network-online.target jarvis-state-writer.socket` and `Wants=network-online.target`
with `Wants=network-online.target jarvis-state-writer.socket`; replace the comment `:935-939` with
`# The kernel preflight requires the workspace to be writable. Protected runtime state and the B6 store are written only`
`# by jarvis-state-writer (F-093 R1; Council O-6 amends Decision 24's reason), so neither is writable here.`
(r3.4: the r3.0 third comment line naming `/var/lib/jarvis-interlock` is removed) and replace `:940` with the r3.4
`ReadWritePaths` line below (r3.4: the r3.0 line ending in `/var/lib/jarvis-interlock` is withdrawn).
In the "What changed" note add: "R1: `/srv/jarvis/safety` removed from `ReadWritePaths`; ordered after the state writer
socket." Same `ReadWritePaths` narrowing in root `deploy/nightshift/jarvis-nightshift.service:29`.
**(r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` F-A18, exact text; add to Stage 9 before starting any unit that
requires the directory; mirrored in §7.2 A18 and the kit's `g18`):** "With HALT asserted, provision `/srv/jarvis-repos` as `jarvis:jarvis 0750` per Stage 9. If `/var/lib/jarvis-interlock` is absent, create it with `sudo install -d -o root -g root -m 0700 /var/lib/jarvis-interlock`. Require a real, non-symlink directory with `root:root 0700`. Stop setup on a mismatch and preserve any existing invocation record. Require each real unit to emit `JARVIS-HALT-REFUSAL` from `ExecStartPre` and return status 3. Capture that status before cleanup, then stop and reset any failed state. Require `ActiveState=inactive` and unit-file state `disabled` or `static` as applicable." Retain the required `ReadWritePaths` entries.

(r3.0, WP-I; Decision 59 outcome, Q-12) Add a Stage 9 note outside the unit-of-record block (the unit stays
byte-identical): while the reviewed Stage 9i interlock is installed, its drop-in sets `Restart=no` for
`jarvis-platform.service`, superseding Decision 44's exit-1 restart for that case only; the Council record text, exact:
> For `jarvis-platform.service` with the reviewed cp0708 layout-v2 interlock installed, an abnormal exit requires HP recovery and the manager shall not automatically restart the service.

(r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 3, exact text; Stage 9 note and Stage 12 stop instructions):
> The platform orders after the writer service and, through the base unit, after the writer socket. When their stop jobs are queued together, systemd completes the platform stop, including `ExecStopPost`, before stopping the writer service or socket. For an operator stop, issue a blocking stop of `jarvis-platform.service` alone. Check the manager result and the correlated receipt or incident, and drain any alert or transport work while the writer remains available. Then follow the applicable runbook sequence, stopping the writer socket before the writer service. A multi-unit `systemctl stop` call supplies no transaction guarantee. An orderly admitted run with a verified final safety check, exit 0 and a matching marker must produce `CLEAN` with no incident. If the run observed HALT, lost the writer before completing its final check, or lacks a valid receipt, preserve the incident under Condition 3 and Decision 59.

**r3.4 unit of record and drop-in (`COUNCIL-b6r1-interlock-v2-r6` §1 and §4, exact texts; the Stage 9 block mirrors root
`deploy/systemd/jarvis-platform.service` byte for byte):**

> **Decision 44’s unit of record may change for this path correction.** Remove the comment `# /var/lib/jarvis-interlock (cp0708 record dir, Decision 34/W8) must exist.` Replace the base unit’s write-path line with the following and mirror the resulting base unit byte for byte in Stage 9.

```ini
ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis-repos
```

> In `10-cp0708-interlock.conf`, replace the marker environment and write-path lines with:

```ini
Environment=JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit
ReadWritePaths=/var/lib/jarvis-interlock-v2
```

> The effective guarded unit has exactly those five write paths. Reject either child, either legacy interlock directory, or an additional mount override affecting the shared tree in the effective platform configuration. Keep `ProtectSystem=strict`, `PrivateTmp=true`, the base HALT precheck, the privileged command order, the writer ordering edge, and Decision 59’s `Restart=no` in the drop-in. The alert service retains its r2 sandbox with an empty effective `ReadWritePaths`.

> In A18 and the Stage 9 F-A18 block, remove the legacy directory as a prerequisite of the **platform** unit and retain the repository custody and HALT-refusal checks. Update A17 and any platform-equivalent transient checks to reflect their reviewed installation phase. Keep the Night Shift confinement control on its own reviewed settings.

Accordingly, the two sentences of the F-A18 text above that create and require `/var/lib/jarvis-interlock` no longer
apply to the platform unit; the r3.0 note that the unit "stays byte-identical" concerns `Restart=no`, which stays in the
drop-in, while the r3.4 write-path change is a Decision 44 unit-of-record edit. Stage 9i verification of the shared tree
is §8.6a.

### 8.6a New Stage 9i - restart interlock v2 (r3.0, WP-I; insert after Stage 9)

After Stage 5b enrollment, Stage 5c and Stage 9 (unit installed, not enabled), with HALT and `RESTART_BLOCK` asserted.
`COUNCIL-b6r1-interlock-v2-r1` Condition 5, Stage 5b / 9i text, exact:
> Complete enrollment before installing the interlock. Under verified HALT and verified `RESTART_BLOCK`, and with the platform quiescent and no pending jobs, install only the exact reviewed bytes. Compare source and installed hashes to the review record and verify effective units, helper custody, mount policy, modes, and command order. Refuse symlinks, unexpected residue and partial installation. Reload and verify. Leave activation settings and both flags in force.

The runbook block implements every sentence: verified HALT and verified `RESTART_BLOCK` (`root:root 644 1`); enrollment
present; platform inactive with no pending job and no active `jarvis-halt-alert@*` instance; source hashes compared to the
review record before copying and installed hashes after; no symlink or unexpected residue at any target (no existing
interlock file, drop-in, record or marker directory, unless it is the same reviewed install being re-verified); helpers
installed `root:root 0755` in `/usr/local/libexec`, units and drop-in `root:root 0644`, (r3.4) shared parent
`/var/lib/jarvis-interlock-v2` `root:root 0755` with exactly `records` `root:root 0700` and `clean-exit` `jarvis:jarvis 0700`, both empty,
no legacy residue (C8(d)) and no release record; `systemctl daemon-reload`; `systemd-analyze verify`; effective configuration and
all drop-ins inspected (`systemctl cat`, `systemctl show`): the unit's HALT `ExecStartPre` first, then exactly the three
Condition 1 precommands in order, `OnFailure=jarvis-halt-alert@%n.service`, the marker setting, `Restart=no`; both
environment files checked for the reserved and refused variables (Condition 1). Any mismatch: STOP (no partial
installation is left in force without HALT and `RESTART_BLOCK`). Nothing is enabled or started; activation settings and
both flags stay. Uninstall is the Stage 12 text (§8.8).

(r3.4, `COUNCIL-b6r1-interlock-v2-r6` §4, Stage 9 / 9i text, exact; it supersedes the r3.0 paragraph above wherever they
differ):

> Install the revised platform unit of record at Stage 9. Its base configuration needs no interlock write exception. Stage 9i provisions `/var/lib/jarvis-interlock-v2` as `root:root 0755`, `records` as `root:root 0700`, and `clean-exit` as `jarvis:jarvis 0700`, under verified HALT and `RESTART_BLOCK` with the platform and callbacks quiescent. Verify existing objects before reuse and create only missing directories. Require both children empty, exact custody, no symlinks, no extended POSIX ACLs, and the expected host mount IDs. Reject legacy residue under C8(d). Verify the base fragment against its independent review pin and verify exact reviewed source and installed interlock bytes. After reload, require the full reviewed platform write-path list, the sole interlock write exception `/var/lib/jarvis-interlock-v2`, and the exact drop-in assignment `JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit`. Preserve the existing environment, command-order, alert-property, flag, and activation checks. On any mismatch, STOP with both flags held and preserve the evidence.

> Use these live directory assignments in the Stage 9i and Stage 12 blocks:

```bash
ILROOT=/var/lib/jarvis-interlock-v2
RECDIR=$ILROOT/records
MARKDIR=$ILROOT/clean-exit
```

(r3.1, `COUNCIL-b6r1-interlock-v2-r2`) Stage 9i also carries: the alert sandbox text (Condition 1, exact):
> The root alert service uses the service settings below. Its effective `ProtectSystem` is `no` and its effective `ReadWritePaths` is empty. Reject any additional namespace setting that introduces a mount boundary rejected by the protected binding or record pin. Preserve the existing writer dependency, TRIP child, incident recovery and transport requirements of Condition 4. Stage 15 requires a separately confined and reviewed transport.

and verifies the alert instance's effective properties (the Condition 1 `[Service]` settings, effective `ProtectSystem`
`no`, empty `ReadWritePaths`, no other namespace path setting, no drop-ins) and the absence of writer activation
dependencies (`Wants`, `Requires`, `Requisite`, `BindsTo`, `Upholds` name no `jarvis-state-writer` unit); the inventory
text (r3.4: the `COUNCIL-b6r1-interlock-v2-r6` inventory text quoted in §6 WP-I, which replaced the r2 Condition 2 text);

and the incident status text (Condition 7, exact):
> After any interlock incident, run `jarvis-death-check --status` within the bounded handler window and after the handler becomes quiescent. Account for every incident ID, including one with no terminal handler record. Under authorized recovery, replay only unfinished legs by incident ID. Reconcile an indeterminate TRIP against authenticated writer evidence before retrying. A durably confirmed TRIP must never be replayed.

and the alias guidance (r3.5, `COUNCIL-b6r1-interlock-v2-r7` item 2, confirmed, exact operator text; alias refusal stays in
replay, admission, post-stop and alert, and `--status` stays a read-only census that does not call
`check_process_environment`):
> `--status` ignores inherited marker settings and aliases. For authorized `--replay`, remove inherited `JARVIS_CLEAN_EXIT*` aliases from the operator environment before invoking the helper. Admission and post-stop require exactly one `JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit` assignment and refuse aliases. Alert and replay refuse aliases without requiring the canonical setting.

### 8.7 Stage 9b

In the sweep unit (`:1084-1120` and `deploy/systemd/jarvis-reconciliation-sweep.service`) replace
`After=network-online.target` with the two lines `Wants=jarvis-state-writer.socket` and
`After=network-online.target jarvis-state-writer.socket`. Nothing else in the unit changes (confinement unchanged).
Replace the F-094 STOP box `:1073-1079` with: "> **STOP — [F-094](../04-reports-and-reviews/FINDINGS.md) remains OPEN.**
The remedy is built on branches: role-scoped preflight (`reconciliation_sweep` role observes but does not require
workspace writability; Owner Decision 48) and, in R1 mode, the heartbeat is written by the state writer only for a
`SWEEP_PASS` from this unit's own cgroup after this unit's preflight passed. Until reviewed, merged and verified (VM
V7/V9 evidence and target-host proof), do not enable or start these units." Replace `:1181-1185` with: "HALT prevents
startup via both `ExecStartPre` and preflight. With R1 and P1 in place, a heartbeat is expected only after an
authorized HALT release (Stage 15); loading unit files does not establish it."

### 8.8 Stage 12

Edit instructions: (1) the inhibit loop (`:1479`, `:1494-1497`) also covers `jarvis-state-writer.socket` and
`jarvis-state-writer.service`; stop order: timer, platform, sweep, writer socket, writer service. (2) Before any
snapshot, after the `pgrep -u jarvis` check, capture the writer's `ControlGroup` before stopping it and, after stopping the socket and service, run
(r2.9, Council `COUNCIL-b6r1-a14-apparmor-r2` F-A22, exact invocation)
`sudo /usr/bin/python3 -I -B /srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service "$writer_cg"`
(the Stage 12 runbook's existing idle-cgroup handling is kept); also refuse if
`pgrep -u jarvis-state` finds a process. Never infer stop from `Result=`. (3) `jarvis-backup` copies
`/srv/jarvis/state` and `/srv/jarvis/safety` **as root** into `/srv/jarvis/backups-protected/<utc>/` (root 0700, outside
every `jarvis` `ReadWritePaths`), records SHA-256 of every file, and the operator archives the hash list off the
machine; `/srv/jarvis/data` backup may stay as today.
(r2.4: instruction (4) replaced verbatim per Council N-2.)
(4) Restore requires the applicable HP authorization. Keep verified HALT asserted and the maintenance inhibit in force. Before copying back, record the existing unit activation settings, apply the stop order and stopped-writer checks in (1)–(2), and satisfy every C8 (B0) condition. Stop all C8-listed units. Where their unit-file state would fail C8, disable or mask them to an accepted state. Stop the writer socket before the writer service and keep socket activation inhibited. Resolve all remaining C8 findings before proceeding.

Restore files with their exact owner and mode (`jarvis-state:jarvis-state 0600` for state files, and the B6 store as specified in Stage 5b Step 5). Compare hashes with the off-host list. With HALT and full B0 quiescence still in force, run Stage 5b Step 4 and stream its evidence off-host. Require exit 0 and `VERIFIED`, then require Stage 5b Step 5 to pass. On any failure, STOP, retain HALT and the inhibit, preserve evidence, and obtain an HP recovery decision.

Run Stage 6 only after the offline checks pass and the operator explicitly authorizes a separate writer-only validation window. Keep HALT, `RESTART_BLOCK`, and the inhibit for all other units in force. Lift only the writer-specific inhibition needed to start `jarvis-state-writer.socket` without enabling it. Run Stage 6 as `jarvis` and require its HALT-asserted PASS result. At the end of the window, stop the socket before the service, verify the writer has stopped, and reapply the writer-specific inhibit. Any later restoration of recorded activation settings or release of the maintenance inhibit requires separate authorization.

(r3.4, WP-I) Interlock in Stage 12 (`COUNCIL-b6r1-interlock-v2-r6` §4, Stage 12 text, exact; it replaces the r3.0
`COUNCIL-b6r1-interlock-v2-r1` Condition 5 Stage 12 text; the runbook places it in the restore procedure before Stage 5b
Step 4 `verify` and gives the uninstall, absence check, archive and reinstall commands with the §8.6a assignments):
> Keep verified HALT and the maintenance inhibit in force. Drain platform, alert and transport work, preserve the writer stop order and cgroup checks, and establish full B0 quiescence. Archive the top-level entries of `/var/lib/jarvis-interlock-v2/records`, `/var/lib/jarvis-interlock-v2/clean-exit`, `/var/lib/jarvis-interlock`, and `/var/lib/jarvis-clean-exit` into distinct source-labelled directories under a fresh collision-safe `root:root 0700` archive in `/var/lib/jarvis-interlock-archive`. Verify source and destination custody before moving entries. Move entries as objects without following links or falling back to copying across mounts. Inventory and hash eligible top-level artifacts, preserve unexpected directories without descending into them, and stop on any failed move or scan. Remove the emptied legacy marker directory. A verified empty legacy W8 record directory may remain. Remove the interlock install artifacts, reload, and prove the expanded C8(d) absence and empty-directory checks before offline `verify`. Require the restored enrollment’s exact `RESTART_BLOCK`, exit 0 with `VERIFIED`, and Stage 5b Step 5. Reinstall the same reviewed bytes through Stage 9i with empty live children and no release record. Keep the maintenance inhibit in force.

> Retain the r2 `IN_STAGE12=no` exceptions for partial Stage 9i rollback and reviewed disposable A27i-9 teardown. Keep A27i-9’s **post-A27 `verify` exit 4** expectation. Apply both new-layout and legacy residual-file controls in D-IL-S12. Include direct C8 regression controls for residue with the drop-in and installed helpers already absent.

(r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 4, Stage 12 uninstall instructions, exact):
> `IN_STAGE12=no` is permitted for partial Stage 9i rollback and the reviewed A27i-9 teardown on the named disposable Clone A. The teardown path requires verified H0/R0, drained jobs, removal of proof overrides, and the same custody, archive and C8 absence checks. A production restore requires the maintenance inhibit. Archive directory entries by top-level no-follow moves. Inventory and hash eligible top-level artifacts without descending into a refused claim that is itself a directory.

(r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 7, Stage 12, exact):
> An admitted platform run that observes Stage 12 HALT exits 1 under Q-6 and opens an incident. Keep the writer available while the platform stops and the handler resolves or records its TRIP outcome. Capture and archive the correlated incident before offline restore. A platform already quiescent creates no new stop incident. Preserve the halt, inhibit, writer stop and offline verification requirements.

### 8.9 Stage 13 (add after the existing tests)

"**R1 validation tests (HALT asserted; R1-1..R1-3 follow CONTRACT-B6-R1 A19(a)-(c) as amended by
COUNCIL-b6r1-a14-apparmor-r2 condition 4):** R1-1 Record the original mode of `/srv/jarvis/state/jarvis_autonomy.db`, then set `o+w` under HALT. In the unchanged A17 confinement, verify that the file remains effectively nonwritable as `jarvis`. For the DAC negative control only, add `/srv/jarvis/state/jarvis_autonomy.db` to `ReadWritePaths` in a separate disposable A17 transient unit. As `jarvis`, verify effective writability without writing the file, require preflight to refuse with `scope_guard_os_enforced = False` and `scope guard is advisory`, and record the exact file in ScopeGuard’s `writable_governance_targets`. Restore and verify the original mode even on failure. Rerun the unchanged A17 and require its HALT-only result.
R1-2 Stop `jarvis-state-writer.socket` and `jarvis-state-writer.service`. Require both socket entries to be absent and A17 preflight to refuse with a blocker containing `state writer unavailable: SOCKET_PATH`. Restart the socket unit and verify `PING` on both sockets.
R1-3 For every existing state DB and the enrolled safety DB, as `jarvis`, require `open(path, 'r+')` to fail with `PermissionError` and `errno=EACCES`. Require `sqlite3.connect(path)` itself to fail with `sqlite3.OperationalError` and `SQLITE_CANTOPEN` (`unable to open database file` on the proof image). Check each path and each operation individually. A successful connection fails the control.
R1-4 forged writer requests
(unknown verbs, upward `AUTONOMY_LOWER`, oversize frame, repeated id, `SWEEP_PASS` from a shell) are refused and change
no store. R1-5 `nobody` cannot connect. R1-6 `jarvis-verify-stopped` positive and negative controls. R1-7 (last) trip via
the client: `TRIPPED` confirmed; `enroll verify` then exits 4."

(r3.1, `COUNCIL-b6r1-interlock-v2-r2` Condition 2; r3.4, `COUNCIL-b6r1-interlock-v2-r6` §4) Stage 13 test 1 with the
interlock installed judges the shared-tree record and marker inventory by the r6 inventory text (§6 WP-I); the runbook
gives the snapshot and comparison commands. Stage 13 test 1 (r3.4, exact):

> For Stage 13 test 1, capture the revised inventory before the HALT-held start attempt and after its correlated handler terminal. Require HALT precedence, no admission or main execution, no new incident or writer TRIP, and a stopped unit with no queued job. The existing Stage 15 HP-only release writes `/var/lib/jarvis-interlock-v2/records/last-invocation`. This ruling supplies no release command.

### 8.10 Stage 15 (replace the numbered list `:1946-1961`; the STOP paragraph `:1937-1941` and `:1963-1968` stay)

(r3.0, WP-I) Interlock in Stages 13 and 15 (`COUNCIL-b6r1-interlock-v2-r1` Condition 5, Stage 13 / 15 text, exact; the runbook adds it to
Stage 13 test 1 (HALT precedence on the production unit) and to the Stage 15 procedure):
> With HALT asserted, verify HALT precedence on the production unit. Before arming, require accepted candidate and target proof, the reviewed receipt path, and explicit owner authorization. Under quiescence and while HALT is still asserted, archive incident and marker evidence, verify writer recovery and flag custody at the applicable Stage 15 gates, and durably publish a fresh `RELEASED` record as part of the HP-only procedure. Keep `RESTART_BLOCK` until the separately authorized release, after the applicable safety, preflight, and sweep gates. A failed release retains or reasserts the safety barriers. This revision supplies no HP release command.

```
1. Confirm deployed confinement unchanged or separately approved; explicitly authorize releasing any Stage 12
   inhibit; run Stage 13A-2 (test 1) with HALT asserted; stop the unit and verify inactive, dead, no pending job.
2. AppArmor: the writer label reads `jarvis-state (enforce)` from outside and the tripwire timer is active with no
   `JARVIS-TRIPWIRE-ALERT` since the last HALT review. If AppArmor is ABSENT, arming is not allowed without a
   separately reviewed and owner-approved configuration (Council O-5); the tripwire prints NOT APPLICABLE, never PASS.
3. Set OBSERVE explicitly: `sudo runuser -u jarvis-state -- /usr/bin/python3 -I -B -c` with `AutonomyDial(<state>/jarvis_autonomy.db).set_level(OBSERVE, by="operator", operator=True)`.
4. The owner removes HALT himself (Decision 50: only the named V9 clone was an exception). Then restart the writer so no
   process carries an old latch: `sudo systemctl restart jarvis-state-writer.service`; confirm `SAFETY_STATUS`
   `writer_latched false` from a `jarvis` client. `RESTART_BLOCK` removal is the separate HP-only release.
5. Run Stage 6 as jarvis: exit 0, every check `[ok]`, no blockers. On failure reassert HALT and stop.
6. Start the sweep unit once; require `swept: true` and a fresh heartbeat (writer journal `SWEEP_PASS` from the sweep
   cgroup) before starting the daemon. Reassert HALT and stop on any failure.
7. Enable `jarvis-state-writer.socket` and the tripwire timer before enabling any JARVIS service.
8. Run Stage 13B at OBSERVE (13C only if separately authorized; test 3 last).
```

---

## 9. Items for Council confirmation and residual risks

### 9.1 Council questions

**Ruled in `COUNCIL-b6r1-contract-r1-RULING.md` (r1 questions; applied in r2):** CQ-1 APPROVE 01771 (conditions: 7.2
A12/A17, 4.6 child #2); CQ-2 AMEND (3.2 exact text, A16, C-T9); CQ-3 AMEND (3.2/3.8 exact text, B-T12/12b/26/27/28,
A20b/A20c); CQ-4 APPROVE (7.3 conditions); CQ-5 AMEND (5.2 exact text; `exec_verify.py` protected); CQ-6 APPROVE
(3.4 conditions); CQ-7 APPROVE within Decision 47 subject to CQ-3 (five deviations in every draft PR, 6 preamble);
CQ-8 AMEND (6 preamble exact text: linear stacking, no merge commits); CQ-9 AMEND (2 exact text); CQ-10 AMEND (r2 must
pass the independent Opus contract review before building; streaming, custodian confirmation, A12 wording,
provisioning, no weaker SQLite fallback; WSL2 validation with HALT asserted under existing limits).

**r2 questions ruled (r2.1):** CQ-11 APPROVE (exact text in section 7: host-fetched, hash-verified wheels, Clone A only,
command-scoped `PYTHONPATH`); CQ-12 AMEND (exact text in 3.4a: typed overflow forms with the full 64-hex SHA-256 for
OUTCOME and the original 32-hex `payload_hash` fingerprint for the ledger; the r2 envelope is withdrawn). No Council
question is open in r2.1. The r2 question texts are kept below for the record only.

**r3.0 (interlock v2) ruled in `COUNCIL-b6r1-interlock-v2-r1-RULING.md` (AMEND):** G5/Q-1 `jarvis-platform.service` only; Q-2/Q-3
root-direct HALT first, `RESTART_BLOCK` second, then writer TRIP as the manifest reader and alert, F2/F3/F4 removed
(Condition 3); Q-4 marker as non-safety state plus a root receipt (Condition 2); Q-5 Option U (Condition 5); Q-7, Q-8,
Q-10 alert unit and writer (Condition 4); Q-9, Q-13 one root record, exit 4 / 0 / 1 (Condition 1); Q-11 A27i after A27
and V9-3-interlock (Condition 6); Q-12 and Q-6 were owner decisions: Decision 59 follows the Council recommendation.
No interlock question is open in r3.0; service enforcement stays UNVERIFIED until A27i and V9-3-interlock pass.

**r3.1 ruled in `COUNCIL-b6r1-interlock-v2-r2-RULING.md` (AMEND):** B1 alert sandbox (`ProtectSystem` effectively `no`, no `ReadWritePaths`),
B2 lazy-lock inventory, writer ordering edge retained with a corrected stop-order probe, Kit B-1 admission-only fixture
on Clone A and the diagnostic clone, F-3 action order, F-4 A27i-6c, review follow-ups, Linux gates. Formal proof is
blocked on `07282b1` until the revised candidate and kit pass independent review.

**r3.2 ruled in `COUNCIL-b6r1-interlock-v2-r3-RULING.md` (option (a)):** the non-root Linux interlock gate is the
reviewed inventory of 10 named `test_l_` functions and 19 pytest nodes at `1573d9c`; no additional cases are required.
Linux pass evidence is still required.

**r3.3 ruled in `COUNCIL-b6r1-interlock-v2-r5-RULING.md` (option (b)):** keep the reviewed `identical` and `norb` probe command
lists; A27i-2, A27i-3h and D-IL-V9-rb are judged by the common probe acceptance (`UNCORRELATED_STOP`, one durable incident,
exactly one correlated writer TRIP); D-IL-ARMED runs before any incident-producing diagnostic on its fixture. No product change.
The HALT-held D-IL-V9-rb rehearsal gives no formal V9 credit; production restart-block enforcement remains UNVERIFIED until
V9-3-interlock passes on the reviewed candidate.

**r3.4 ruled in `COUNCIL-b6r1-interlock-v2-r6-RULING.md` (AMEND, option (a); delegated by Aditya, G-3, Decisions 58 and 65;
second-person check pending (Javed)):** one root-owned parent `/var/lib/jarvis-interlock-v2` with `records` and
`clean-exit` children and one platform write exception (layout §1.2; texts §4.4, §6 WP-I, §7.2, §8.6-§8.9). The atomic
marker claim, flag checks and manifest mount policy are preserved; service enforcement remains UNVERIFIED. Gate
statement for §§7.2 and 9.1 (exact):

> Council r6 resolves the platform admission mount defect with a single shared interlock write path and an expanded offline residue inventory. The r3 L and LR inventories remain in force. Before formal proof, pass the r6 Linux-root platform admission and clean-exit integration gate, the existing r2 live gates, and the amended Stage 12 residual-file and reinstall rehearsal. Service enforcement remains UNVERIFIED until formal A27i and V9-3-interlock pass on the independently reviewed candidate. Target deployment and arming require their existing separate authorization and evidence.

Protected files and the enrollment boundary (r6 §2, exact):

> - **`01-CORE-ENGINE/core/interlock_marker.py` is `[P-DIR]`** under contract §6. Include the Decision 47 record, Decision 58 delegation, Decision 65 direction, this ruling, and the Decision section in the branch-only draft PR. Carry the contract’s applicable deviation disclosures.
> - **`01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` is a separately reviewed enrollment executable.** Authorize a narrow C8(d) inventory extension. This supersedes the r1 instruction to keep the enrollment executable byte-identical for that extension only. The current executable checks the old `last-invocation` pathname. A Stage 12 shell check alone would leave direct enrollment callers blind to a stranded record at the new path. Re-review enrollment and issue a new enrollment executable pin. Keep the embedded maintenance `HELPER_SHA256` and kernel pin unchanged.
> - **`deploy/systemd/jarvis-platform.service` is governed by Decision 44** and its Stage 9 synchronization requirement. **`jarvis-death-check` and `10-cp0708-interlock.conf`** are reviewed, privileged install artifacts. The runbook, contract, README, tests, and proof-kit changes are review inputs outside the §6 `[P-LIST]` and `[P-DIR]` classes.
> - No `[P-LIST]` edit is authorized. The writer, safety binding, protected-state registry, ScopeGuard, and maintenance helper require no change for this correction. The Night Shift and WSL W8 provisions can continue to use the verified empty legacy directory.

Review, pins and PR #94 credit (r6 §5, exact):

> Independently review the exact final candidate, revised contract and runbook, enrollment inventory delta, and proof kit together. Reissue the complete four-entry reviewed LF SHA-256 set in `REVIEWED-INTERLOCK-SUMS.txt` for the final candidate. `SHA_DC` and `SHA_DROPIN` necessarily change. Recompute `SHA_RBC` and `SHA_ALERT`; they retain their values if the reviewed bytes are identical. Keep r4’s committed placeholders and fill them only in the execution copy from the independent record. Pin the revised base unit and enrollment executable, regenerate and pin the admission fixture and any transient derivative, and update `kit.sha256` for every changed packaged artifact. Record candidate and installed byte checks, the exact commit, the reviewed kit identity, and the review reference with evidence from the rerun.
>
> **PR #94 at `3dd8b5b` retains its historical evidence.** The interlock lifecycle added afterward has no inherited proof credit. The r6 platform unit and C8(d) edits do affect two surfaces present at that baseline, so the old evidence cannot establish the **revised** platform namespace or the **expanded** enrollment inventory. Re-run the affected platform, confinement and enrollment gates on the revised tip, including C8 refusal and the approved enrollment and offline-verify paths. Reuse prior evidence for byte-identical components within its original scope. Require the Windows and non-root Linux suites, the Linux-root gates, the HALT-held rehearsal, formal A27i, and V9-3-interlock on the independently reviewed tip before claiming service enforcement.

**r3.5 ruled in `COUNCIL-b6r1-interlock-v2-r7-RULING.md` (AMEND items 1 and 3; confirm items 2, 4 and 5; delegated by
Aditya, G-3, Decisions 58 and 65; second-person check pending (Javed)):** item 1 negative mount control gate text and
item 3 transient-derivative kit requirement in §7.2; item 2 operator alias guidance in §8.6a. Service enforcement remains
UNVERIFIED. Items 4 and 5 are confirmations (exact):

> 4. **C8(d).** Confirm no-follow absence of `/etc/systemd/system/jarvis-halt-alert@.service` at every existing C8(d) call site. Contract r3.4 already states the requirement, and the candidate adds the path to enrollment’s inventory.
>
> 5. **Stage 9i base-unit pin.** Confirm `SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256` in the committed block and exactly one `<64-lowercase-hex>  deploy/systemd/jarvis-platform.service` entry in the independent review record. Verify that entry against the selected commit’s repository-root blob, fill the placeholder exactly once in the execution copy, and verify the installed base fragment against the same pin before interlock installation. This applies r4’s execution-copy procedure to the additional artifact required by r6 §5. Reissue all four existing deployment-artifact pins with the final review.

**r3.6 ruled in `COUNCIL-b6r1-interlock-v2-r8-RULING.md` (option (b); delegated by Aditya, G-3, Decisions 58 and 65;
second-person check pending (Javed)):** the transient admission derivative's loader may carry one independently reviewed,
read-only mount evidence emission; the r7 item 1 gate requires that evidence from the admission process itself (exact
replacement sentence and "Allowed change and kit checks" in §7.2); kit r19's separate `+` probe is supporting evidence only.
Service enforcement remains UNVERIFIED.

**r3.7 ruled in `COUNCIL-b6r1-interlock-v2-r9-RULING.md` (item 1 option C; items 2-4 amend; item 5 confirm; delegated by
Aditya, G-3, Decisions 58 and 65; second-person check pending (Javed)):** item 1 exact refusal `detail` values and items 2-4
exact A27i-7-refusing, A27i-3d and A27i-8b rows in §7.2. The ruling grants no proof PASS; service enforcement remains
UNVERIFIED. Item 5 confirmation (exact):

> 5. **Confirm the remaining kit corrections.** A27i-5f/5g require the fixture-created marker with verified custody. A27i-6c must release the actual lock holder and verify that the lock is available. Replay incident lines are judged against the requested incident ID. A27i-8c-ok requires handler exit 0 when alert delivery completes the incident. A27i-8d-second requires the incident header and both confirmed flag legs in order from each of admission and post-stop, tied to the same incident. These five corrections need no further ruling. DIAG3 item 1 is a separate repository test fix for repeated `systemctl show` properties. [DIAG3 diagnosis](/D:/jarvis-work/b6r1/DIAG3-1215.md)

- **CQ-11 (proof tools under Decision 11; RULED APPROVE).** Council CQ-10 requires provisioning "the exact interpreter and
  dependencies used by the real sweep unit and proof suites within the authorized resource limits", and O-8 applies
  Decision 11's download limit (the clone may download only `sqlite3`, `apparmor-utils`, `dpkg-dev`). The real units'
  interpreter `/srv/jarvis/venv/bin/python` can be created with `python3 -m venv --without-pip` and no download. The
  proof suites (A7: D-T23 real-kill resume, sidecar behaviour, B-T12b/B-T26, C-T9; A28) need `pytest==9.2.0`,
  `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, `pygments==2.21.0`. **Is it within the authorized limits for
  the host (not the clone) to fetch exactly these five pure-Python wheels, verify each against the SHA-256 pins in
  `deploy/wsl/requirements-jarvis-kernel.txt` (m1/host-pins), copy them by `scp` into the disposable clone and use them
  only via `PYTHONPATH` for the proof runs (nothing installed system-wide)? If not, A7/A28 are NOT RUN and the
  sidecar/interruption items stay UNVERIFIED, which under CQ-10 blocks claiming them.**
- **CQ-12 (oversize post-dispatch results; RULED AMEND, see 3.4a).** Review B-2 requires a rule for an OUTCOME or `LEDGER_COMPLETE` result
  larger than the 131072-byte cap after the tool has already run. **Is it acceptable that, in R1 mode only, the client
  records such a result as the envelope `{"oversize_result": true, "bytes": n, "sha256": idempotency.payload_hash(result)}`
  (the ledger already stores only that hash; the audit row then holds a hash instead of the value) and truncates an
  OUTCOME `error` over 16384 characters with a visible suffix — or must the write be refused instead (OUTCOME missing →
  `UNKNOWN`, ledger IN_FLIGHT, resume escalates to a human)?** The contract builds the envelope rule and C-T34 covers
  both; the fallback is one switch.

### 9.2 Residual risks (disclosed; none weakens a check)

1. K-2 makes the writer a common dependency for DB and witness evidence: writer loss halts everything (fail closed);
   writer compromise can misreport both sources. The local HALT check remains independent (O-1 dissent).
2. Writer compromise = protected-state compromise (no worse than today, where `jarvis` owns all state).
3. Any `jarvis` process (daemon, tools, rootless-docker processes sharing the uid) can append audit rows (attributed
   `jarvis-peer:`), lower autonomy, claim/complete ledger rows with today's semantics, and trip. Same-uid flooding can
   degrade `state.sock` (rate-limited) and occupy `control.sock` slots (oldest-idle eviction); the reader's local latch
   is immediate, only the durable trip may be delayed. The sandbox must never mount `/run/jarvis-state` (E-T9).
   The `jarvis-peer:` suffix is the caller's claim, never evidence of operator identity (CQ-6).
4. `01771`: any local user can stat known names in the store (size, mtime, owner), not list or read them (CQ-1).
5. (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 7, exact text:) Enrollment acknowledgement and custody are attested. B0 is a point-in-time inventory checked at the contract’s specified boundaries. Coordinated DB and witness rollback by a compromised `jarvis-state` remains B6 F6. Restart-block enforcement applies only to the guarded service and remains UNVERIFIED for each target until its applicable proof passes.
6. ACTIVE/P1 live sidecar checks bracket the helper's transaction (before BEGIN, after COMMIT) but cannot run between
   BEGIN and COMMIT without changing the reviewed helper; a mid-transaction sidecar swap is caught after commit → exit 4.
7. `SWEEP_PASS` depends on `SO_PEERPIDFD` (Linux ≥ 6.5), readable `/proc/<pid>/cgroup` (writer unit must not use
   `ProtectProc=invisible`) and YAMA `ptrace_scope` ≥ 1 (otherwise any `jarvis` process could ptrace the sweep and make
   it publish without preflight; S-7). The writer cannot verify the sweep's preflight itself; the binding rests on the
   root-owned entry point, its unit cgroup and process isolation (CQ-3). The filesystem HALT check and the heartbeat
   commit are not atomic (Council dissent): a HALT created between the final read and the commit still yields one
   heartbeat; every consumer must verify live safety independently.
8. AppArmor, S-A and tripwire evidence is kernel-specific (Ubuntu 6.8 VM); WSL2 is UNVERIFIED (7.4).
9. Machine-id is inherited by linked clones (disposable proofs only); a real host must have its own.
10. F-093/F-094 stay OPEN until reviewed, merged and verified on the target host; Stage 5b, 6, 9b, 15 STOP boxes stay.
11. Recovery and F-108 are unavailable in R1 mode (explicit refusals) until writer verbs are designed and reviewed.
12. (r2) Objection log stays outside the writer and outside the protected-state claim; processes running as `jarvis` can
    alter it; carried under F-002 (CQ-9).
13. (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 7, exact text:) The marker is a same-UID assertion. Root clean-exit evidence limits what it can authorize. An unresolved invocation blocks a later start, including after power loss. A flag published after final start admission can race process creation. This interlock cannot stop an already-running daemon. Writer unavailability can leave persistence unconfirmed, and alert failure can leave delivery unconfirmed. Preserve incident evidence and require HP recovery. Probe results establish only the exercised components. Neither clone authorizes production arming or removal of `RESTART_BLOCK`.
14. (r2.1) Oversize post-dispatch results are recorded in R1 as a typed summary (byte count + full SHA-256; the ledger
    keeps the original fingerprint, CQ-12); size and digest are client assertions and the original value is not retained
    (Council dissent); error truncation discards detail. `continuous_cycle` labels a Codex-disabled refusal as "preflight
    refused" (frozen module, disclosed mislabel).
15. (r2.1) Writer TRIP and `SAFETY_STATUS` can be delayed by at most one bounded heartbeat commit (busy timeout 0.5 s,
    F-3) while publication holds `_LATCH_LOCK`; B-T27(d) proves TRIP within 2 s; the reader's own latch is immediate.
    (r2.4, REVIEW-B2 L4 correction) The state thread (not TRIP or `SAFETY_STATUS`, which run on the control thread) is
    not bounded below 10 s: an audit append can hold the state thread up to ≈ 6 × 8 s (`AuditLog._append` retries
    `BEGIN IMMEDIATE` up to 6 times, `core/audit_log.py:423-428`, each waiting up to the 8 s `busy_timeout`) + 30 s
    checkpoint flock under external lock contention, possible only during operator maintenance; `IdempotencyLedger`
    cold open and `AutonomyDial` fresh connections still wait up to 30 s. Outcome stays fail-safe: the reply is dropped
    and the client gets `StateWriterUncertain` (writes) or `StateWriterUnavailable` (reads).
16. (r2.1, N-r2-3) The R1 preflight `ptrace_scope` blocker blocks GO on any host without YAMA ≥ 1, although only the
    sweep binding needs it; it can make WSL2 permanently no-GO until YAMA is available (accepted as a strengthening).
17. (r2.1, F-4) Read replies truncate large `payload_json`/`reason` for display (hash shown); stored rows stay complete.
18. (r2.1, N-r2-1) P1's suggested CLAUDE.md "Bootstrap" wording is deferred (instruction file; owner's call).
19. (r2.1, F-9) Large non-English INTENT payloads hit the 131072-byte cap at about 21k characters (ASCII escaping) and are
    refused pre-dispatch.
20. (r3.0, `COUNCIL-b6r1-interlock-v2-r1` Condition 2, exact text:) A forged marker cannot convert an observed nonzero exit, signal, or incomplete invocation into `CLEAN`. A compromised `jarvis` process can still arrange a matching marker and deliberately exit 0. The receipt establishes the observed exit and a daemon assertion.
21. (r3.0, `COUNCIL-b6r1-interlock-v2-r1` DISSENT/RISKS, exact text:) The proof authorization leaves the real platform’s admitted lifecycle unexercised on both clones. V9 can establish production-unit refusal, while the inert probe establishes the exercised lifecycle components. The real entry point and arming path still require separately authorized target evidence. A deliberately clean same-UID exit, a positive HALT after final admission, writer outage, and failed external delivery remain material limits. The candidate, proof kit, and installed systemd behavior were reviewed statically here. No files were changed, and no VM proof was run.
22. (r3.0) The `+` precommands, `OnFailure=` and environment semantics were reviewed against systemd 255 only; the
    alert transport is `NO_TRANSPORT` (a failed delivery leg) until a reviewed, separately confined transport exists
    (required before Stage 15, Condition 4).
23. (r3.1, `COUNCIL-b6r1-interlock-v2-r2` DISSENT/RISKS, exact text:) Removing the alert service’s filesystem write allowlist broadens its root filesystem access. The remaining hardening and verified executable, import and path custody are required. The transport gate remains a separate Stage 15 prerequisite.
24. (r3.1, `COUNCIL-b6r1-interlock-v2-r2` DISSENT/RISKS, exact text:) The admission fixture proves the record state machine and downstream production components under held real flags. The inert main supplies its own marker. A27i therefore does not establish that the production daemon emitted a marker on a live armed shutdown. V9 establishes the production unit’s restart-block refusal within its authorized window. Neither result authorizes arming.
25. (r3.1, `COUNCIL-b6r1-interlock-v2-r2` DISSENT/RISKS, exact text:) `OnFailure` can coalesce callbacks, and an interrupted TRIP can leave the writer’s commit outcome indeterminate. The acceptance claims are durable incident discovery, correlation, authenticated read-back and suppression of replay for a durably confirmed leg.

### 9.3 What stays with people

Aditya: CQ answers (via Council or overrule), HP authorization and custody sheet for every enrollment, the off-host
archive/acknowledgement, the Stage 5b lift decision, every exit-4 recovery decision, HALT removal on any real host,
`RESTART_BLOCK` release, the CQ-11 and CQ-12 answers; (r3.0) the HP-only interlock release (fresh `RELEASED` record
under HALT, then the separately authorized `RESTART_BLOCK` release; this revision supplies no HP release command) and
every interlock incident recovery. Javed: second-person checks, #83 P1-P4 proofs (Decision 22), all
merges to master (order #83 before #84, O-6). Deferred outside this build: drafting the F-093/F-094 register candidate
text (Council O-7; drafted after the VM evidence exists). Not delegable to any AI agent: `commit` on a non-disposable
host, HALT/RESTART_BLOCK removal outside clone B, recovery after exit 4, merging.

### 9.4 Sections each builder must read (r2)

All builders: header (base, pin), r2 change log, section 0, section 6 preamble (base, branch names, CQ-8 stacking,
overlap table), 9.1-9.2.
- WP-A: 1.2, 1.4 (normative paragraph), 6 WP-A; R-2, R-3, R-17.
- WP-P1: 5.1, 6 WP-P1.
- WP-X: 5.2 (incl. CQ-5 text, refusal order, BF-d decisions), 6 WP-X.
- WP-D: 1.1-1.2, 4 (all), 2 W19/W21, 6 WP-D, 7.2 A3-A13, 8.3.
- WP-B: 1.4-1.5, 3 (all, incl. 3.4a/3.4b, CQ-2/CQ-3 texts), 6 WP-B, 8.4, 7.2 A14-A16/A20b/A20c.
- WP-C: 1.4, 2 (all, incl. W21/W22 and the CQ-9 text), 3.2 client part, 3.4a, 3.4b, 3.6, 3.7, 3.9, 5.2 refusal order,
  6 WP-C, 7.2 A17/A19.
- WP-E: 6 WP-E, 8 (all), 7.2 A18/A19(i)/A22/A23, 7.3.
- VM proof agent: 7 (all), 8.1-8.4, 4.5-4.6 streaming and custodian rule, 3.8; (r3.0) 8.6a, 8.8 interlock text.
- WP-I (r3.0): 0 R-17/CQ-4/S-8 (r3.0), 1.2, 2 W21, 4.4 C8(d), 6 WP-D and WP-I, 7.2 A27i, 7.3 V9-1/V9-3-interlock/V9-8,
  8.3, 8.6, 8.6a, 8.8, 8.10, 9.2.

END OF CONTRACT revision 3.7 (complete; not PARTIAL).
