# COMMAND LOG — Audit 2026-12-11 (started 2026-12-10)
Host: Windows 11 Home 10.0.26300, Python 3.12.10 (13 pip pkgs; no ruff/mypy/pip-audit/pytest-cov/bandit; playwright present), RAM 15.7 GB (2.9 GB free at start), C: 8.8 GB free, D: 169 GB free. Docker: absent. WSL2 distros: Ubuntu, Ubuntu-24.04, jarvis-f090-test, jarvis-f107-proof (all stopped; jarvis-kernel absent).
Scratch: D:\jarvis-work\audit-1211\ (logs\, data\, pt\, merge8\). Raw logs referenced below live in D:\jarvis-work\audit-1211\logs\.

## Phase 0 — baseline
| # | Command (cwd) | Exit | Output |
|---|---|---|---|
| 0.1 | git rev-parse of 15 refs; git status --porcelain; git ls-files -s; Get-FileHash rel.db (repo root) | 0 | phase0-refs.txt, phase0-status.txt (only `?? rel.db`), phase0-index.txt, phase0-reldb.txt |
| 0.2 | gh pr list → PR heads: #80 bundle/docs 7d966cb, #81 bundle/path-safety 7bada3f, #82 bundle/recovery-lock 1d5df91, #83 bundle/killswitch-b6 9174a46, #84 bundle/platform 3b2c206, #85 bundle/scanner 6087fc1, #86 bundle/tests-ci ed3db74, #87 bundle/kernel-safety 10de2ce | 0 | (console) |
| 0.3 | git worktree add --detach D:\jarvis-work\audit-1211\merge8 aec1c87; git merge --no-ff (detached) in order #82,#86,#81,#87,#85,#80,#83,#84 | 0 ×8 | HEAD a1b85e5, detached, no conflicts |
Note: git warns "could not open directory UsersDELL*... Permission denied" — the 6 CodexSandboxOffline-owned leftover dirs in repo root (known owner item).

## Phase 2 — automated verification
| # | Command (cwd) | Exit | Result | Log |
|---|---|---|---|---|
| 2.1 | python -m pytest -q -p no:cacheprovider --basetemp D:\...\pt\master (master 01-CORE-ENGINE) | 1 | 3 failed, 2022 passed, 16 skipped, 21 deselected, 26 xfailed; 244 s | p2-master-pytest.txt |
|   | failures: test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:] and [sub/AUX:] — XPASS(strict) F-122 (known master-red); test_path_containment.py::test_is_within_filesystem_root — environmental (tmp on D:, cwd drive C:) | | | |
| 2.2 | same single test, default temp | 1 | ERROR PermissionError (host temp dir permission) | console |
| 2.3 | same single test, --basetemp on C: scratchpad | 0 | 1 passed → test is drive-dependent (portability defect, not product bug) | console |
| 2.4 | git status --porcelain after master run | 0 | unchanged (`?? rel.db`) | console |
| 2.5 | python -m tools.interpreter_trace . (master 01-CORE-ENGINE) | 0 | CRITICAL 0, HIGH 10 (local_dispatcher.py ×5, scheduling.py:128, voice.py:66, executor.py:165/209/313), total 15 | p2-master-trace.txt |
| 2.6 | python -m pytest -q -p no:cacheprovider -rfE --basetemp ...\pt\merge8 (merge8 a1b85e5) | 1 | 80 failed, 3252 passed, 43 skipped, 24 deselected, 5 xfailed, 29 errors; 571 s | p2-merge8-pytest.txt |
|   | dominant cause: SafetyStatus(halted=True, PROCESS_LATCH+FAIL_CLOSED, "Linux descriptor and mount checks unavailable; cannot verify protected HALT") — PR #83 B6 KillSwitch fail-closes on non-Linux hosts → platform/sim tests halt. Files: sim/test_sim_runall_p7 (42), tier3build (15E), brain/test_audit_fixes_p2 (13), api (14), approval (5E), tier3ops (5E), test_deploy_runbook_sync (3, runbook/mirror drift), capabilities mission integration (2), others | | | |
| 2.7 | git worktree add --detach merge12 a1b85e5 + merge feat/p4-integrate 3c9dc1f, fix/p4-containment3 2f12eeb, fix/p4-b6-test-fixture ed1e487, fix/p4-wsl-deploy d795003 | 0 ×4 | HEAD b74ce9a detached, no conflicts | console |

## Phase 3/4 — runtime + user-path probes (merge8 tree, scratch env under D:\jarvis-work\audit-1211\data\<rN>, JARVIS_PLANNER_PROVIDER=fake)
| # | Probe | Exit | Result |
|---|---|---|---|
| R1a | `python -m jarvis_platform once` provider unset | 78 | clear config error — PASS |
| R1b | provider 'deterministic' | 78 | clear config error — PASS |
| R1c | bogus verb | 64 | usage — PASS |
| R1d | `daemon --no-strict` | 64 | "refused: --no-strict was removed" — PASS |
| R1e | `status` no snapshot | 1 | {"phase":"not running"} — PASS |
| R2a | `python -m core.bootstrap preflight` (Windows, scratch env) | 1 | 299 ms; halted=True, autonomy UNAVAILABLE, binding verified False; 7 BLOCKERS: autonomy store not opened, FD_EXEC_UNAVAILABLE, kill switch halted (Linux descriptor/mount checks unavailable), binding unverified, KillSwitch ADVISORY, ScopeGuard ADVISORY, audit store unopened |
| R2b | `python -m jarvis_platform once` | 3 | "refused: kill switch is halted; operator action required" (~1.0 s) — production daemon CANNOT start on Windows |
| R2c | `status` | 3 | snapshot phase halted; preflight_blockers [] (empty although 7 blockers exist — UX inconsistency) |
| R3 | `python -m jarvis_platform api` standalone | (killed) | up in 1.4 s; RSS 4.7 MB; binds 127.0.0.1:8765; "serving status and halt only; /api/chat REFUSED" |
| R3.1 | GET /api/state no token / bad 40-char token | 401/401 | PASS |
| R3.2 | GET / (no token) | 404 | no UI served from standalone API |
| R3.3 | GET /api/state with token | 200 | daemon halted, autonomy OBSERVE, preflight_blockers [] |
| R3.4 | POST /api/chat valid / malformed JSON / 100 KB body | 503/400/400 | PASS (fail-closed, size cap) |
| R3.5 | POST /api/autonomy raise to ACT_AND_REPORT | 500 | expected 403; autonomy store unavailable on Windows → unhandled exception (FAIL: wrong error) |
| R3.6 | POST /api/tasks | 404 | no task-submission route (confirms no intake API) |
| R3.7 | POST /api/approvals/x | 409 | approvals cannot be recorded over HTTP — PASS |
| R3.8 | GET /api/state ×100 | — | p50 2.2 ms, p95 3.7 ms, max 6.4 ms |
| R3.9 | POST /api/halt | 500 | {"error":"TripPersistenceError"}; stderr NO_DURABLE_HALT_CONFIRMED — user HALT button errors on Windows (process already latched halted) |
| R3.10 | `once` after | 3 | refused halted |
| W1 | `wsl -d Ubuntu-24.04 -- uname` | -1 | "WSL2 is unable to start since virtualization is not enabled" (HCS_E_HYPERV_NOT_INSTALLED) → no Linux runtime host available; production-daemon runtime on Linux = NOT TESTED (needs provisioned host: root-owned HALT/app, JARVIS_CODEX_BIN/SYSTEMCTL_BIN; only jarvis-gateb2 qualifies and is off-limits) |
| R4 | [TEST-WAIVER] in-process chain (D:\jarvis-work\audit-1211\data\r4.py) | 1 | build_daemon 0.24 s; KillSwitch halted at build=True; rt.autonomy is None (set_level AttributeError); dmn.start() → DaemonHaltedAtStart. Even with sim preflight waiver, chain cannot run on Windows with #83 merged | 

## Phase 6 — agent-claim spot checks (read-only, merge8 = P, master = S)
| # | Claim (agent) | Check | Verdict |
|---|---|---|---|
| V1 | P deploy/systemd/jarvis.service:25 runs `python -m main` (a3, a6) | line 25 = `ExecStart=/srv/jarvis/venv/bin/python -m main` | CONFIRMED |
| V2 | tools/_common.py says "NOT A FULL SANDBOX" (a2, a6) | _common.py:97 | CONFIRMED |
| V3 | MissionQueue.enqueue has no production caller (a2, a6) | only jarvis_platform/sim/scenarios.py:511 | CONFIRMED |
| V4 | ClaudeProvider records no usage (a6) | 0 occurrences of "usage" in planner/providers.py | CONFIRMED |
| V5 | f108_launcher.py:183 `contained = lambda _: False` (a1) | S core/f108_launcher.py:183 | CONFIRMED |
| V6 | exec_verify refuses non-POSIX (a1, a2) | S security/exec_verify.py:46-48 raises FD_EXEC_UNAVAILABLE | CONFIRMED (and reproduced at runtime R2) |
| V7 | API constant-time token + 64 KiB cap (a4) | server.py:229 compare_digest; :20 MAX_BODY 64*1024; :240 | CONFIRMED (and R3: 100 KB → 400) |
| V8 | no BudgetGuard / Morning Report / policy.yaml / worktree code (a6) | 0 .py files match in P | CONFIRMED |
| V9 | env template still has old SAFETY_DB path (a3, a5) | deploy/env/jarvis.env.template: /srv/jarvis/data/jarvis_safety.db | CONFIRMED (and test_deploy_runbook_sync fails in merge8) |
| P6.1 | malformed plans → core.plan_safety.validate_plan_graph (master; data\p6_plan.py) | 0 | 9/10 rejected cleanly (empty, 26 steps, self-loop, cycle, out-of-range, bool/str target, 4 high-risk, None); **non-dict steps → CRASH AttributeError** (not PlanRejected); valid plan accepted | logs\p6-plan.txt |
| P6.2 | AuditLog 400 appends + verify (master; scratch db) | 0 | 11.47 s / 400 appends (≈29 ms each); verify intact True | logs\p6-corrupt.txt |
| P6.3 | SQL UPDATE payload of seq 5 | 0 | verify → intact False, broken_at_seq 5 "row contents altered" — PASS (tamper-evident) |
| P6.4 | DELETE last row | 0 | verify → "row count 399 does not match watermark 400" — PASS |
| P6.5 | byte-corrupted DB copy | 0 | AuditLog raises DatabaseError "malformed" — fails loudly (PASS) |
| P6.6 | KillSwitch with garbage safety DB | 0 | halted=True, sources PROCESS_LATCH+FAIL_CLOSED — fail-closed PASS |
| 2.8 | python -m pytest -q -p no:cacheprovider -rfE --basetemp ...\pt\merge12 (merge12 b74ce9a) | 0 | **3663 passed, 0 failed**, 47 skipped, 25 deselected, 5 xfailed, 8 warnings; 635 s (prior-session claim 3595/0 on a different composition: E0 → now E2 green on Windows) | p2-merge12-pytest.txt |

## Phase 4/5 — merge12 probes ([TEST-WAIVER] = TEST-ONLY emulated B6 binding via tests/platform/_b6_test_binding.enroll_test_binding + sim_preflight; NOT production evidence). Script D:\jarvis-work\audit-1211\data\r4b.py
| # | Probe | Result | Log |
|---|---|---|---|
| M12-R4 | queue→planner(Fake plan)→MissionRunner→real `git status`→tier-3 `python -m pytest` | build 0.59 s, tick 0.36 s; s0 dispatched, audit OUTCOME has returncode 0 + stdout; s1 DENIED "no approver configured; absence is not consent"; mission FAILED; queue FAILED. Audit row 1 says "strict preflight passed" although preflight was waived (audit does not record the waiver) | p4-m12-r4.txt |
| M12-R5a | same at OBSERVE | s0 blocked "OBSERVE forbids tool calls" — PASS | p4-m12-r5a.txt |
| M12-R5b | default FakeProvider plan | step-0 tier-3 denied (no approver); mission does NOT end "planning failed" (contradicts env example text) | p4-m12-r5b.txt |
| M12-AC3a | tier-2 `touch planted.txt` | FileNotFoundError [WinError 2] — POSIX-only allowlist on Windows; mission escalated (outcome-unknown, never re-run) | p5-m12-ac3.txt |
| M12-AC3b | tier-2 `git commit --allow-empty -m "jarvis wrote this"` at ACT_AND_REPORT | **mission DONE; workspace repo master moved c51323a → f279d7f** — JARVIS commits directly on the original repo's branch; no isolation → AC3 FAIL (E2) | p5-m12-ac3b.txt |
| M12-R6 | [SIMULATED approver SimOperator] app_scaffold + app_run port 8799, then trip | mission DONE; result says "containment: best-effort, NOT a security sandbox"; TRIP CONFIRMED (witness+db) | p5-m12-r6.txt |
| M12-R6b | port check inside process | child listening BEFORE trip True; **AFTER trip + tick (daemon still running) True**; after daemon exit False (Job Object closed). → halt does not stop running children; only daemon exit does (Windows, containment3) → AC6 PARTIAL (E2) | p5-m12-r6b.txt |
| M12-R7a | `python -m jarvis_platform.sim run-all` | exit 0, 109 s, [SIMULATED] 41/41 PASS; safety 14/14 | p4-m12-sim.txt, data\sim-m12.md |
| M12-R7b | `python -m jarvis_platform.eval --providers fake` | exit 0; validity 1.00, tool correctness 0.00 (3 toy tasks) | data\eval\eval-report.md |
| M12-R7c | eval --providers fake,claude | exit 3 "NOT SCORED: claude is UNAVAILABLE" (no SDK/key) — NOT TESTED | data\eval2 |
| 2.9 | interpreter_trace on merge12 | CRITICAL 0, HIGH 16, total 28 (new HIGH: safety_binding.py ×2, daemon/state.py, app_builder.py ×3, documents.py) | p2-merge12-trace.txt |
| P6.7 | merge12 standalone API: 10 concurrent GET /api/state; 10 concurrent POST /api/chat | 10×200 (111–162 ms incl. PS job overhead); 10×503 (halted); API stayed up | console |
| L1 | Linux clone (label audit1211, 2 GB, Python 3.12.3, pytest 9.1.1) master/merge8/merge12 full | all exit 2: 9 collection errors — ModuleNotFoundError PIL (×8) / playwright: capabilities tests need non-stdlib deps absent on clean host (confirms a3 D-6). Clone deleted, base untouched | D:\jarvis-work\linux-runs\audit1211\out |
| L2 | Linux clone (label audit1211b, 2 GB, Ubuntu Py 3.12.3, pytest 9.1.1), full suite with `--continue-on-collection-errors` | 1/1/1 | **master**: 1741 passed, 3 failed, 59 skipped, 12 deselected, 23 xfailed, 9 errors (254 s). The 3 failures and 9 errors all stem from missing PIL/cv2/playwright (local_dispatcher imports). **merge8**: 2975 passed, 82 failed, 76 skipped, 15 deselected, 2 xfailed, 38 errors (595 s); dominant: `AttributeError: 'NoneType' object has no attribute 'set_level'` (45×): the B6 binding is unverifiable for a non-root user on a clean Linux host too, so platform/sim tests fail without the B6 test fixture. **merge12**: 3312 passed, **40 failed**, 116 skipped, 16 deselected, 2 xfailed, 9 errors (791 s); dominant: `[JARVIS-CONTAINMENT] denied object introspection: cpython.PyInterpreterState_Clear` / "denied native extension load": the #84 containment audit hook (fix/p4-containment3) breaks contained child processes on Linux (sim F02/F03/F04/F17/F19/F25, tier3build ×8, containment_p4 ×4, review2-5, build_tools ×2). Also merge12-only: test_f108_proposal ×6, test_bootstrap F-109 ×2, test_spawn_boundary ×1 (focused rerun L3 pending); test_computer_p4 Win32 struct test runs on Linux (should be skipped). Clone deleted, base untouched | D:\jarvis-work\linux-runs\audit1211b\out |
| L3 | Linux clone (label audit1211c, 2 GB) focused: tests/test_f108_proposal.py tests/test_bootstrap.py tests/test_spawn_boundary_integration.py | 1/1/1 | merge8: 264 passed / 1 failed (spawn_boundary handoff_codes[7]); merge12 run 1: 263 / 2 (bootstrap F-109 deadline_first, spawn_boundary cycle_uncertainty); merge12 run 2: 264 / 1 (spawn_boundary handoff_codes[7]). test_f108_proposal passed in every focused run. → these are **timing-sensitive flaky tests on a slow host** (failures vary run to run, also occur on merge8), not regressions from the #84 fixes | D:\jarvis-work\linux-runs\audit1211c\out |

## Phase 9: cleanup and integrity
| # | Command | Result |
|---|---|---|
| 9.1 | git worktree remove --force merge8, merge12; git worktree prune | exit 0 ×3; both gone; b6fix-probe3 still listed |
| 9.2 | rev-parse 15 refs vs phase0-refs.txt; status; ls-files -s hash; rel.db SHA-256 | all identical |
| 9.3 | scratch cleanup (pt\, probe data dirs) | 146.1 MB → 0.3 MB; logs, scripts and eval/sim reports kept |
| 9.4 | ports 8765/8799; VBoxManage list vms (jarvis-lnx-audit*) | not listening; 0 clones |
