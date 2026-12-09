# JARVIS platform audit, 2026-12-10: all issues by severity

- Code: PR #84, commit c888993.
- Sources: all 8 audits (AUDIT-P1..P6 plus AUDIT-CROSSCUT).
- Duplicates found by more than one auditor are merged; the source tags show where each came from (for example P2-4 means AUDIT-P2-BRAIN issue 4).
- All are CANDIDATES. None is registered.
- No auditor rated anything Critical.

## HIGH (25)
H0. **Failed or refused tools are recorded as SUCCESS.** Tools return ok:false without raising, so the mission ends `done` and the kernel audit log records `ok`. Confirmed: infra.heal "refused" was logged as ok. Because of this, the revision path never fires. [CROSSCUT-1]
H1. **No approver is wired in production.** No Tier-3 flow can complete, and the "approval pop-up blocks until approved" claim is false: Tier-3 steps are refused instantly. This is safe (fail-closed), but the feature does not exist. [P2-4, P5-1, P6-2]
H2. **The platform's F-102 BrokerApprover never works through the kernel.** Its call signature doesn't match, so it never contacts the broker. [P5-2]
H3. **The API approval hooks use the wrong broker socket.** A failed LIST shows an empty list with broker:true. [P6-3]
H4. **The kernel gates trust the risk tier the planner claims.** No platform tool is in core/tool_registry. A tier-3 step labelled tier 0 passed autonomy, scope and approval; with a stand-in dispatcher, a tier-3 email was sent unattended. [P2-2, P5-3, P4a-5, P4b-11]
H5. **The production planner gets no tool list** ("ALLOWED TOOLS: (none)"), so no English request can succeed. [P2-1, P3-7]
H6. **Production plans skip the allowed-tools check.** The made-up action `rm_rf_everything` was accepted at planning. [P2-3]
H7. **Approving app_test doesn't show or bind the code it runs.** deploy_local binds only the folder name. [P5-4]
H8. **`python -m jarvis_platform api` runs missions with no preflight**, which brings back the removed --no-strict bypass by another route. `daemon --api` has a short window of the same problem. [P3-1, P6-1]
H9. **Tier-2 terminal_exec allows `python -m pip install`**, a tier-3 bypass. [P4a-1]
H10. **Tier-2 `python -m pytest` runs workspace conftest.py with the daemon's full environment.** Confirmed: it read a secret and wrote it outside the workspace. [P4a-2]
H11. **No sandbox for code_run, code_fix_loop or app_run.** Confirmed: reads and writes outside the workspace, plus a socket. [P4a-3]
H12. **Tier-2 smarthome.control can operate locks and covers** (homeassistant.toggle/turn_off, area_id, device_id). [P4b-3]
H13. **The scheduler can loop forever** (tiny repeat_s) and hang the daemon tick. [P4b-1]
H14. **One bad reminder blocks every reminder**, and the error is swallowed silently. [P4b-2]
H15. **The WhatsApp sender defaults to headless**, which the repo's own experiment says WhatsApp Web rejects. [P4b-4]
H16. **Planner set to `deterministic`, which doesn't exist,** in jarvis.env.template:27 and HARDWARE_RUNBOOK.md:376. The service would crash and restart every 5 s. [P3-2, P2-11]
H17. **The systemd unit makes the workspace read-only**, so preflight always fails on a server. [P3-3]
H18. **enforcement_check can never report ENFORCED**, and it wrongly accepts the text "NOT ENFORCED". [P3-4]
H19. **JARVIS_CODEX_BIN and JARVIS_SYSTEMCTL_BIN are set nowhere**, so even a correct server fails preflight. This may already be a known kernel item. [P3-5]
H20. **"Both providers scored" has never happened.** Provider outages are reported as score 0.00 with exit 0. [P2-5]
H21. **The Postgres/Redis/MinIO/metrics code is not used by the daemon** and has never run against a real service. [P1-1, P1-2]
H22. **"Semantic" memory search is word hashing**, using a helper the code itself calls a "test fake". "vehicle fix" vs "automobile repair shop" scored 0. [P1-3]
H23. **The World Model is dead in production**, so world_alert initiative can never fire. [P1-4]
H24. **No batch2 capability has done a real task.** Every pass is fake-injected or SIMULATED, and 5 backend packages are missing. [P4b-5]

## MEDIUM (45)
- M44. Sim scenario F17 is a false PASS: both commands failed (rc=1 no pytest, rc=128 not a git repo), but the substring checks passed. [CROSSCUT-4]
- M45. The sim wiring differs from production. The sim adds the build tools and a scripted approver, so 10 Tier-3 scenarios and F19/F25 cannot happen in the shipped daemon. Also absent at runtime: DecisionLedger records, an email backend (none exists anywhere), an LLM answerer and the permissions model. [CROSSCUT-5]
- M1. Registry scopes are never enforced. [P1-5]
- M2. The permissions deny list can be bypassed with case or whitespace ("AUDIT:log"). [P1-6]
- M3. Permissions accept invalid risk tiers (-1, True); "3" crashes. [P1-7]
- M4. The Redis bus loses messages on a consumer crash: no reclaim, and nack is not atomic. [P1-8]
- M5. The compose .env doesn't define the variables the app reads. [P1-9]
- M6. The planned stack is incomplete: no NATS, no logging service. [P1-10]
- M7. The Prometheus jarvis target can never be up; no metrics are defined. [P1-11]
- M8. up.ps1 reports success when docker compose fails. [P1-12]
- M9. The compose systemd unit path is outside the deployed folder. [P1-13]
- M10. The objection log is a no-op in production. [P2-6]
- M11. Reflection lessons never reach the planner. [P2-7]
- M12. Revision drops the original context and retries safety refusals (3 paid planner calls). [P2-8]
- M13. The 3-high-risk-step cap is never enforced. [P2-9]
- M14. The SWE and Research agents call actions that don't exist. [P2-10]
- M15. Per-gate results are inferred after the fact and can mislead (all 5 shown "pass" on failure). [P2-12, P6-13]
- M16. Initiative is mostly dead in production, and cooldowns are lost on restart. [P3-6]
- M17. Ambient presence is connected to nothing. [P3-8]
- M18. Preflight refusal causes a restart loop, and daemon lifecycle events are never written to the AuditLog. [P3-9]
- M19. WSL2 caveat missing from the docs: any Windows process can `wsl -u root` and remove HALT. [P3-10]
- M20. bootstrap-in-wsl.sh differs from the runbook: doesn't start halted, no HALT-removal check. [P3-11]
- M21. ScopeGuard never sees tool writes; no tool declares write_paths. [P4a-4]
- M22. project_run (autonomous projects) always refuses in production. [P4a-6]
- M23. code_fix_loop has no fixer in production; it runs once. [P4a-7]
- M24. Research "synthesis" is excerpts joined together; no summarizer. [P4a-8]
- M25. app_write_files and the build flow are not in the production dispatcher. [P4a-9, P5-10]
- M26. security_scan false negatives: single file returns 0; GITHUB_TOKEN missed. [P4a-10]
- M27. whatsapp.send reports ok without checking delivery. [P4b-6]
- M28. sync.push sends the whole store to any URL over plain http. [P4b-7]
- M29. A sync change dated in the future wins forever. [P4b-8]
- M30. No phone side for phone sync (F-010/F-092 half-built). [P4b-9]
- M31. voice.turn and self_improve are not wired in production. [P4b-10]
- M32. vision.look captures the webcam and uploads to an API at tier 2. [P4b-12]
- M33. A coordinator timeout doesn't stop the agent, which acts after "timeout". [P5-5]
- M34. infra.heal "reviewed_by" is self-asserted by the planner. [P5-6]
- M35. learning.apply approval shows only proposal_id; proposals live in memory only. [P5-7]
- M36. The build flow works only at ACT_AND_REPORT and fails at APPROVE_TO_ACT without asking. [P5-8]
- M37. The broker store binds no peer to a challenge; any local user can connect. [P5-9]
- M38. The UI Approve/Deny buttons do nothing but report success. [P6-4]
- M39. The kill switch doesn't stop a step that is already running; it finishes first. [P6-5]
- M40. Halt shuts down the API in daemon --api mode, so the UI shows OFFLINE instead of HALTED. [P6-6]
- M41. The installer can't produce a working install: no backend bundled, missing icon, never run, unsigned. [P6-7]
- M42. The production systemd unit runs without --api, so the apps have nothing to connect to. [P6-8]
- M43. /api/chat runs whole missions inside the HTTP request, outside the daemon queue. [P6-9]

## LOW (43)
- The tier backstop fires only after the kernel has already authorized the step. [CROSSCUT]

**P1 foundation:**
- MinIO scrape unauthorised. [P1-14]
- Images unpinned (:latest). [P1-15]
- Redis password on the command line. [P1-16]
- Memory "6 types" are just labels; expired rows never purged. [P1-17]
- keyring errors swallowed; same API key looked up under two names. [P1-18]
- Graph backends behave differently. [P1-19]
- Vacuous tests (`or True`, `assert True`). [P1-20]
- WorldModel edge bugs. [P1-21]

**P2 brain:**
- The Executive always answers "JARVIS: At your service." [P2-13]
- ClaudeProvider ignores stop_reason; max_tokens 2048 may truncate. [P2-14]
- Decomposer dead code and a vacuous test. [P2-15]
- Weak eval test. [P2-16]
- No end-to-end test of provider → engine → runner → dispatcher. [P2-17]

**P3 body:**
- Startup greeting recalls "daemon ran N ticks". [P3-12]
- `status` returns 0 when the daemon was refused. [P3-13]
- Test quality (an ambient `or True`, fakes). [P3-14]
- Stale docs. [P3-15]
- The sim preflight waiver ships in the production package. [P3-16]

**P4 capabilities:**
- Default workspace is shared temp. [P4a-11]
- Raw exceptions instead of refusals. [P4a-12]
- Assumes `python`/`pip` on PATH (Ubuntu has python3). [P4a-13]
- memory_recall uses a different DB path. [P4a-14]
- Tests use fake runners only. [P4a-15]
- code_write writes nothing. [P4a-16]
- A fired reminder is only a bus event. [P4b-13]
- Stale docs. [P4b-14]
- Empty HMAC key accepted. [P4b-15]
- Home Assistant default URL is plain http. [P4b-16]
- No microphone capture code. [P4b-17]

**P5 Tier-3:**
- Vacuous test. [P5-11]
- Misnamed deadline test. [P5-12]
- Stale docs. [P5-13]
- No MissionRunner tests for the ops tools. [P5-14]
- decide.py authentication is a terminal-check stand-in. [P5-15]

**P6 product:**
- A halted system still creates missions and calls the planner. [P6-10]
- The API can't start without JARVIS_PLANNER_PROVIDER. [P6-11]
- The contract test only greps words. [P6-12]
- CORS allows any localhost port. [P6-14]
- Tauri read_token reads any path. [P6-15]
- Stale docs (LAN bind 0.0.0.0). [P6-16]
- Phone PWA has no icons; token kept in localStorage. [P6-17]

## Cross-check facts (not issues)
- Sim 41/41 PASS and tests 411 passed / 12 skipped both reproduce exactly. No PASS is hard-coded.
- Of the 41 scenarios: 21 are genuine end-to-end; 2 are genuine but caveated; 9 check the scripted stand-in's own output; 4 check only against a stand-in or recording fake; F17 is a false pass; F08's third check and S05 are weak.
- Kernel files are unchanged versus master, and the kernel is still stdlib-only.
- interpreter_trace: 0 CRITICAL, 4 HIGH (3 false positives, 1 operator-set path). It cannot see subprocess calls that go through an injected runner.
