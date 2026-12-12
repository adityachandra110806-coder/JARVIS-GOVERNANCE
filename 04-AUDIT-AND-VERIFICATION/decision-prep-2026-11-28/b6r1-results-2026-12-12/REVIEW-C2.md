# REVIEW-C2: WP-C remaining commits, branch `b6r1/c-client` (tip fa0957c)

Reviewer: independent, read-only (Claude Opus 5.5 agent). Nothing was changed in any repository, worktree or record. I used only `git show` / `git diff` / `git grep` against `C:\Users\DELL\Downloads\jarvis-h0`. No tests were run by me; the counts below are the builders'.

**Scope.** These commits:
- 1ff2730: core R1 wiring (bootstrap, mission_runner, route_entrypoint, reconciliation_sweep, f108_supervision), P1-T11 per Council Q2, `tests/test_r1_runtime.py`.
- 197a389: REVIEW-C1 fixes F-1..F-8.
- 7b14287: sweep via `rt.state_client`, conftest seam fix.
- e30c7fa: platform wiring and capability harnesses.
- 7265d84: C-T24 and L/LR tests.
- fa0957c: allowlist after stacking.

Line numbers are at fa0957c, relative to `01-CORE-ENGINE/`.

**Spec.**
- CONTRACT-B6-R1 r2.6: sections 1.4, 2 (W1-W22), 3.2, 3.4/3.4a/3.4b, 3.6-3.9, 5.1, 5.2, 6 WP-C (C-T1..C-T38).
- Council: contract-r1 (CQ-2/3/5/9); trip-sweeprole-r1 (Q1, and the Q2 ruling text read in the RULING file); contract-r2 (CQ-12, as pasted in contract 3.4a).

**Builder reports.** RESULT-C.md (D-C1..D-C6), RESULT-C-platform.md, RESULT-C-tests.md, and the earlier review REVIEW-C1.md.

## VERDICT: PASS-WITH-FIXES

The R1 wiring is fail-closed on every path I traced:
- No jarvis-side R1 path opens a protected store.
- No legacy behaviour changed.
- The protected core files are byte-identical to e955839. `git diff --stat e955839 fa0957c` is empty for audit_log, autonomy, idempotency, safety, safety_binding and infrastructure/.
- I verified all eight REVIEW-C1 fixes and their tests.

One finding must be fixed before A28 or merge: **M-1**, the F-5 test seam does not cover `capabilities/tests`. The remaining findings are LOW or INFO.

## Checks and results

### (1) W-row writers / no local protected-store open in R1
I grepped for `AuditLog(`, `AutonomyDial(`, `IdempotencyLedger(`, `KillSwitch(`, `sqlite3.connect`, `RecoveryReservationStore(`, `PersistentRecoveryGuard(`, `_open_campaign_state_with_retry(` and `.conn` across core/, jarvis_platform/ and capabilities/ (non-test). Every hit is in one of these places:
- the legacy branch: `bootstrap.py:330,385,386,404`, `intake.py:263`, `morning.py:209,228-245`, `server.py:514`, `__main__.py:139`;
- a path refused first in R1:
  - route recovery `route_entrypoint.py:424,456` sits behind RECOVERY_NOT_AVAILABLE_IN_R1 at `:558`;
  - the sweep body `reconciliation_sweep.py:188,190` is reached only on the legacy branch;
  - `mission_runner.py:706` runs only when there is no factory;
  - the sim and both harnesses refuse first;
- the writer process: `state_writer.py`;
- store-class internals;
- explicitly UNRESOLVED stores: objection.py and decision_ledger (CQ-9);
- non-protected platform DBs.

The table maps each W row to its R1 route:

| Row | Writer | R1 route |
|---|---|---|
| W1 | MissionRunner audit rows | `rt.audit` = RemoteAuditLog |
| W2 | daemon, api, budget, procs audit rows | same `rt.audit` |
| W3/W22 | intake | `open_audit()` / refusal |
| W5/W6 | verify and read paths | AUDIT_VERIFY / AUDIT_READ_* (morning, api); the sim is legacy-only |
| W8 | api autonomy lowering | RemoteAutonomyDial.set_level → AUTONOMY_LOWER |
| W9 | operator raise | refused (StateWriterRefused); sim and harnesses refuse in R1 |
| W10 | ledger opens | `rt.ledger_factory()` in route, mission_runner and `__main__.runner_ledger`; sim and harnesses refuse |
| W11-W13 | recovery stores | refused before any store (`route_entrypoint.py:558-560`, before build_recovery_authorizer, guard provider, ledger and MissionRunner) |
| W14 | sweep | SWEEP_PASS |
| W15 | trip | SafetyReader.trip |
| W16 | safety switch for intake and computer | `switch_for_environment` with explicit overrides only (the `<data>` default is removed) |
| W17 | F-108 supervision | F108_NOT_AVAILABLE_IN_R1 at `f108_supervision.py:290` (before `_connect(rt.data)` at `:304`) |
| W18 | A5 continuous cycle | through run_one_step |

Dynamic evidence: C-T28 forbids `__init__` of the four local classes across R1 Runtime construction, preflight, ledger_factory and MissionRunner construction. C-T12 hermetic and C-T34 show rows written only by the writer, with no `jarvis_intent.db` or `jarvis_audit.db` under the client's state.

### (2) R1 selection
- `Runtime.__init__` calls `_r1_selected()` before any resource (F-109 order). The F-5 order in `state_client.r1_required` is correct.
- `R1_STATE_MISSING` and `R1_UNDETERMINED` are `StateConfigurationError` (a subclass of AuditConfigurationError), so `bootstrap.main` and `reconciliation_sweep.main` print STARTUP BLOCKED or exit 2, and `f108_supervision` returns a refusal.
- Every entry point I traced refuses:
  - intake: halt check is halted, `_open_audit` raises, the CLI prints "audit log not available";
  - morning report: exit 78;
  - `jarvis_platform` once, daemon and api: exit 78, and `build_daemon` raises R1Refused before importing Runtime;
  - standalone api: `standalone_context` → `build_daemon` raises;
  - computer control: halted;
  - sim and harnesses: typed refusal;
  - route and f108: Runtime raises.
- No production caller passes an environ to `r1_required`.
- C-T31 (runtime and platform) asserts that `data/` stays empty and that no `jarvis_audit.db` or sidecar is created.
- Downstream "R1 mode" in route, sweep and f108 is `rt.state` set. It agrees with Runtime selection, because Runtime sets `state` only in R1.

### (3) Preflight in R1
- Preflight uses the SafetyReader status, binding_report and enforcement_report.
- HALT is checked locally, last (REVIEW-C1 verified this; C-T8 pins the single form).
- ScopeGuard: `forbidden_absolute` is the audit and autonomy DBs plus the checkpoint and the full registry resolved under state. C-T2/C-T3 show the same basename multiset as legacy and nothing under data. `safety_paths` relocates the default name to state. No check was removed.
- The new R1-only blockers are ptrace and legacy safety artifacts (lstat, any type, dangling symlink tested). They are appended before `unknown preflight role`, so the role blocker stays last (5.1).
- The P1 role logic is unchanged.
- Codex-disabled interplay:
  - route order is preflight → F-105 → `validate(mission_id)` → RECOVERY_NOT_AVAILABLE_IN_R1 → CODEX_DISABLED, as in 5.2 (C-T14 order test);
  - f108 order is preflight → F-105 → F108_NOT_AVAILABLE_IN_R1 → F108_CODEX_DISABLED (C-T15 pinned);
  - `executable_security.codex` is reported unchanged.
- The startup blockers ("state writer unavailable: <CODE>", "R1 mode requires safety manifest protocol 2", binding) latch and leave audit and autonomy as None, exactly as in legacy.

### (4) Sweep
- `run_one_sweep` makes exactly one preflight call, `rt.preflight(role="reconciliation_sweep")`. Only on `go` and in R1 does it call `rt.state_client.sweep_pass(report_sha256=sha256(canonical(normalized preflight)))`.
- `sweep_pass` has no role parameter and sends `sp.SWEEP_ROLE` with `preflight_go: true`. Its exact reply keys are checked, so the writer cannot inject a `preflight` key.
- Errors give `swept: false, refused: "STATE_WRITER:<CODE>"` with no retry, and the exit code is 2.
- Census per Council Q2: P1-T11 (`test_preflight_roles.py`) keeps both AST checks and admits exactly one exempt module-level `SWEEP_ROLE = "reconciliation_sweep"` (`exempt_seen == 1`). Parse errors still fail. `PREFLIGHT_ROLE*` names stay confined to bootstrap. The SWEEP_ROLE uses are `<module>`, `_role` and `StateClient.sweep_pass` only, and the sole `sweep_pass` caller is `run_one_sweep`. The allowlist test duplicates these checks and also pins the receiver, the keyword and the position after the GO check.
- `git grep` shows the writer never calls `run_one_sweep` or `_sweep_pass_body` (it calls `reconcile_service` and `write_heartbeat` directly).
- `_sweep_pass_body` has no preflight call (REVIEW-P1 F3).

### (5) MissionRunner over the client
- The ledger comes from `rt.ledger_factory` (with no `getattr`, which keeps the dispatch-boundary test). The reservation and ledger paths are under `rt.state`.
- 3.4b enum rebuild: IntentState, ResumeAction and LeaseOutcome are real enum members, and AutonomyLevel is rebuilt by name. Exact key lists are checked on every reply shape.
- Oversize forms are chosen by measured size only. C-T34 runs through MissionRunner at 131072 and 131073 bytes and checks the actor prefix `jarvis-peer-oversize:`, the full SHA-256 and the ledger `result_hash`.
- 3.9 uncertain writes: no retry. After F-1, an unauthenticated or EOF reply to a write is StateWriterUncertain. CONNECT and SOCKET_PATH are raised only before send (D-C2). C-T13 shows an uncertain INTENT dispatches nothing.

### (6) Platform
- Morning report:
  - In R1 it opens only `open_audit()` (no ReadOnlyAuditLog, no file, no lock; `_no_local_audit_db` is tested) and reads AUDIT_READ_BY_CORRELATION one id per call.
  - Read-side truncation objects are rendered with bytes and SHA-256. A `rows_truncated` id gets a NOT RECORDED line plus an Unresolved line and is excluded from cross_checks.
  - A "state writer unavailable" verify result is UNAVAILABLE; a real `intact: false` from the writer is BROKEN.
- api `/api/audit`: in R1 it uses AUDIT_READ_RECENT, clamps the limit to 200, returns `rows_truncated` and `limit`, and returns 503 on error. It never touches `.conn`. The legacy response is byte-identical.
- The extra "JARVIS_STATE protected for task repos" (`approved_repos.py:110-112`): **ACCEPT**. It only adds a refusal and never relaxes one; record it as a deviation (see I-4).
- `r1_audit.py` calling `client.call` directly: **ACCEPT**. It uses read-only verbs, the same shape checks (stricter: rows must be dicts) and no retry. Now that `AuditRows` exists, switching is recommended (L-5).

### (7) Tests are real
- C-T12 hermetic and C-T34 use a real in-process StateWriter.
- C-T28/C-T29 use spies that raise.
- C-T5 checks "before any resource" (`from_environment` is never called).
- C-T31 checks the directory listing.
- The allowlist scanner proves it is not vacuous and refuses aliased imports.
- The platform tests drive the intake CLI and `__main__.main` for once, daemon and api.
- I found no other indirect constructor references (bare-name passes) in production.
- Weak spots: L-3 and L-1 below.

### (8) Interpreter-trace HIGH at `state_client._OsOps.open_dir`: ACCEPT as disclosed (D-C6)
The only production construction is `SocketTransport(daemon_uid, store_gid)` (`state_client.py:401`), so `run_dir` is always the constant `sp.RUN_DIR` and the parent is `/run`. No payload, environment or model value reaches it. It is the same class as the existing `pin_directory` findings.

### (9) Weakening
None found. ScopeGuard, HALT, P1, F-105, CR-3 and the legacy paths are unchanged. The protected core files are byte-identical.

### REVIEW-C1 fixes (197a389): all verified
- F-1: the EOF check comes before authentication. A write with PEER raises Uncertain. The test covers both.
- F-2: `sp.ensure_buffers` raises OSError, which maps to CONNECT, with nothing sent. A fake `getsockopt` test exists.
- F-3: `normalize` uses `allow_nan=False` and raises UNNORMALIZABLE (tested).
- F-4: `AuditRows` carries `rows_truncated`, type-checked in both readers (tested).
- F-5: an lstat of the absolute run dir at pin time and after connect, with "renamed" and "symlink" cases.
- F-6: closed value sets, plus phase must be a str (three MALFORMED cases).
- F-7: real `chr(0xD83D)+chr(0xDE80)` in both test files.
- F-8: CONNECT/SOCKET_PATH TRIP gives FAILED (tested).

### Deviations
- D-C1 (conftest deletes JARVIS_STATE): ACCEPT, but see M-1 for its scope.
- D-C2 (CONNECT/SOCKET_PATH are Unavailable for writes): ACCEPT. Still true after F-5: the new SOCKET_PATH checks run before `send_message`.
- D-C3 (TRIP mapping): ACCEPT.
- D-C4 (AuditRows): ACCEPT.
- D-C5 (no manifest identity means every reply is unauthenticated): ACCEPT.
- D-C6: ACCEPT.
- Stricter layout guard (the store's parent must be state): ACCEPT.

## Findings

### M-1 [MEDIUM, BLOCKING] The F-5 seam does not cover `capabilities/tests`, so the hermetic suite depends on the host manifest
- `pytest.ini` has `testpaths = tests capabilities/tests`. The seam and the `real_manifest_probe` marker live only in `tests/conftest.py`, and there is no conftest above `capabilities/tests`.
- The capability tests call `demo_harness.build_throwaway_runtime` and `run_development_integration_harness`. Both now call `r1_required()` first (`capabilities/demo_harness.py:64`).
- Two hosts are affected:
  - On an enrolled protocol-2 Linux host, such as the A28 run on Clone A, those tests raise `HarnessRefusedInR1`.
  - In any shell with `JARVIS_STATE` set, they flip to R1 the same way.
- This is the exact host dependence that contract WP-C (r2.1 F-5) forbids: "so the hermetic suite (and A28) does not depend on the host's `/etc/jarvis`". Windows V-1 cannot show it, because `_is_linux()` is False there.
- It fails closed, so it is not a safety issue, but it breaks the normative hermetic and A28 requirement.
- **Fix:** add `01-CORE-ENGINE/capabilities/tests/conftest.py` containing `from tests.conftest import _absent_manifest_probe, _r1_manifest_probe_seam, pytest_configure  # noqa: F401` (or move the seam into a new `01-CORE-ENGINE/conftest.py`). Add one capability test proving the seam is active there, for example `assert state_client.MANIFEST_PROBE != "/etc/jarvis/safety-manifest.json"` and `"JARVIS_STATE" not in os.environ`.

### L-1 [LOW] C-T24: the `Runtime` prefix entries also tolerate local stores inside `Runtime._init_r1`
- `tests/test_r1_constructor_allowlist.py:97-105` allowlists KillSwitch, AutonomyDial, AuditLog and IdempotencyLedger anywhere under `Runtime.*`, which includes the R1 method `_init_r1`.
- A local `AuditLog(` added to the R1 branch would pass the static gate. Only C-T28 (dynamic) would catch it.
- **Fix:** make these entries non-prefix:
  - `Runtime.__init__` for KillSwitch, AutonomyDial and AuditLog;
  - `Runtime._legacy_ledger` for IdempotencyLedger;
  - `stable=True` now that the wiring is final.
- Also flip the remaining `stable=False` entries (route `run_one_step`, server `_Handler._audit`, morning `_audit_rows`) to `stable=True`.

### L-2 [LOW] Local-ledger fallback when `rt.state` is set but there is no `ledger_factory`
- `core/mission_runner.py:700-706` and `core/route_entrypoint.py:599-600` fall back to `IdempotencyLedger(ledger_path(rt))`, which in that case is `<state>/jarvis_intent.db`.
- Runtime always sets the factory, so this is unreachable in production. `jarvis_platform/__main__.runner_ledger` refuses the same case, so the behaviour is inconsistent.
- **Fix:** in both places, when there is no callable factory and `rt.state` is a non-empty str, raise. Use a typed refusal, for example `StateWriterRefused("R1_LEDGER_FACTORY_MISSING")`. In mission_runner, keep the try/except attribute access (no `getattr`). Add a test with `SimpleNamespace(state="/s", data="/d")`.

### L-3 [LOW, test] C-T30 does not pin the HALT detail form
- `tests/test_r1_runtime.py:143-146` compares a **set** of the `"; "`-split detail parts, so both the single and the doubled form pass.
- Contract 3.6 (r2.5 F-ALIGN-8) asks WP-C to recheck C-T30 against the built SafetyReader, because A17/A20 assert the doubled form.
- **Fix:** assert `report["blockers"][0] == f"kill switch halted: {halt_detail}; {halt_detail}"`. If the built reader gives the single form, record that, and the contract text must change before A17/A20.

### L-4 [LOW] Morning report in R1: a failed id read is shown as "the audit log has no row"
- `jarvis_platform/report/morning.py:197-205` skips an id whose AUDIT_READ_BY_CORRELATION raises. The renderer then prints the VERIFIED line "...the audit log has no row for it".
- In R1 a transient writer outage (TIMEOUT, RATE) is far more likely than a legacy SQL error. The contract sanctions skipping (F-4, "as today"), but the wording then states something false.
- **Fix:** collect the failed ids (like `audit_rows_truncated`). Render a `NOT RECORDED ... could not be read from the state writer` line plus an Unresolved line, and exclude those ids from `cross_checks`.

### L-5 [LOW] `jarvis_platform/r1_audit.py` duplicates the client's reply validation
Now that `RemoteAuditLog.read_recent` and `read_by_correlation` return `AuditRows` with `.rows_truncated`, call them instead of `audit.client.call`, keeping the extra row-is-dict check. This gives one validation path. Non-blocking.

### L-6 [LOW] `sweep_pass` does not type-check `heartbeat_at` or `refused`
- At `core/state_client.py:473-478`, a reply of `swept: true` with a non-null `refused` or a non-float `heartbeat_at` is accepted. It is diagnostic only: nothing client-side consumes the heartbeat.
- **Fix:** require `heartbeat_at` to be float or None and `refused` to be str or None. Also require that `swept is True` implies `refused is None` and a float `heartbeat_at`, and `swept is False` implies `heartbeat_at is None`. Otherwise raise `StateWriterUncertain(MALFORMED)`.

### INFO
- **I-1:** In R1, `python -m core.route_entrypoint` refuses **every** step. `main()` always goes through `supervise()`, which returns F108_NOT_AVAILABLE_IN_R1. The R1 recovery refusal in `run_one_step` is reached only by in-process callers such as `continuous_cycle`. This is consistent with W17. Disclose it in the PR and the WP-E runbook (the `/route` skill does not work in R1).
- **I-2:** On a protocol-2 host without `JARVIS_STATE`, intake `submit` refuses as "halted" (EXIT_HALTED) before reaching "audit unavailable". C-T31 text says "audit unavailable". Both refuse and write nothing. Accept, or align the C-T31 wording.
- **I-3:** `core/f108_launcher.py:96,104` has no R1 guard of its own. The opens are unreachable because `contained = lambda _: False` returns before them, and the launcher only receives attempts that `supervise` admits. Frozen (Decision 42). The allowlist reason "R1 → F108_NOT_AVAILABLE_IN_R1 before any open" overstates this slightly: the refusal is in supervise, not in the launcher.
- **I-4:** Two files outside the WP-C file list: `jarvis_platform/r1_audit.py` (new) and `jarvis_platform/workspace/approved_repos.py`. The PASS line says "listed files only". Record them as deviations D-C7 and D-C8 in the PR Decision section. Both are accepted on substance.
- **I-5:** Linux and LR were NOT RUN:
  - C-T9 LR, C-T12 L, C-T22 L, C-T31 L, the CQ-1 LR test and the buffer sizes on a real kernel;
  - SO_RCVBUF/SNDBUF ≥ 393216 depends on `rmem_max`/`wmem_max`.
  Writer authentication (CQ-2) stays UNVERIFIED until A7/A16.
- **I-6:** `open_audit()` takes `db_path` from an unvalidated `JARVIS_AUDIT_DB` (`state_client.py:763-764`). The path is only a display attribute (the writer chooses the real store), so there is no effect on safety.

## Summary
- Path: `D:\jarvis-work\b6r1\REVIEW-C2.md`
- Verdict: **PASS-WITH-FIXES**
- BLOCKING: **M-1** (the F-5 seam must also cover `capabilities/tests`, so the hermetic suite and A28 do not depend on the host's `/etc/jarvis` or `JARVIS_STATE`).
- Non-blocking: L-1 (narrow the C-T24 Runtime prefix entries), L-2 (refuse the local-ledger fallback when `rt.state` is set), L-3 (pin the C-T30 HALT detail form), L-4 (failed morning reads shown as "no row"), L-5, L-6; I-1..I-6.
- Accepted: D-C1..D-C6, the JARVIS_STATE task-repo strengthening, `r1_audit` direct `client.call`, and the interpreter-trace HIGH (D-C6).
