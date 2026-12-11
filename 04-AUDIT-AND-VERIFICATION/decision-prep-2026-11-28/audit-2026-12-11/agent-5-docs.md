# Agent 5: documentation vs implementation (audit 2026-12-11)

Auditor: Claude (Opus), read-only. Trees: master `C:\Users\DELL\Downloads\jarvis-h0` @ aec1c87 ("M");
merged 8-PR trial `D:\jarvis-work\audit-1211\merge8` @ a1b85e5 ("M8"; PR #84 merged at 3b2c206).
Paths below are relative to the tree root unless shown absolute; `CE/` = `01-CORE-ENGINE/`, `DOC/` = `02-DOCUMENTATION/`.
Evidence tags: CONFIRMED (read in source/doc), SUSPECTED (inferred, not traced end to end), UNVERIFIED (not checked).
Nothing was executed: no tests, no sim. Status: complete except GOVERNANCE_MAP, VERIFICATION*, A5_CONTRACT and the C*-1.0 specs,
which got only a quick look (UNVERIFIED, see the last section).

## 1. Summary

1. **Master's top-level docs are mostly accurate for master.** The CLAUDE.md commands exist with the documented arguments,
   and env vars match the code. The main master gap: preflight *requires* `JARVIS_CODEX_BIN` and `JARVIS_SYSTEMCTL_BIN`,
   but neither CLAUDE.md nor the runbook's env file sets or documents them, so a correctly built host fails preflight.
2. **The merged 8-PR state (M8) contradicts its own CLAUDE.md in at least 6 places.** The CLAUDE.md text came from one PR
   (records), and the code came from others (#84 platform, B6 kernel). M8 CLAUDE.md says:
   - "No daemon entry point exists", but `python -m jarvis_platform daemon --api` exists and has a unit;
   - "`JARVIS_PLANNER_PROVIDER` is read nowhere", but it is read at `CE/jarvis_platform/planner/factory.py:19` and `__main__.py:157`;
   - "Systemd unit, environment and install files exist only as text inside the runbook", but `CE/deploy/**`, `deploy/**` and `deploy/installer/` all exist;
   - "Three independent halt sources", but B6 adds a witness plus fail-closed sources;
   - World Model, Event Bus, local inference and memory types are "absent", but `jarvis_platform` has code for each (unwired or partial).
   None of CLAUDE.md, README.md or the runbook mentions `jarvis_platform/`, `apps/` or root `deploy/` at all.
3. **The deploy-sync mirror is broken in M8 (CONFIRMED by text compare).** In the runbook's DEPLOY-SYNC blocks, Stage 5 has
   `JARVIS_SAFETY_DB=/srv/jarvis/safety/...` and `PLANNER_PROVIDER=fake`, and Stage 9 has
   `ReadWritePaths` += `/srv/jarvis/safety /var/lib/jarvis-interlock`. The extracted `CE/deploy/env/jarvis.env.template` and
   `CE/deploy/systemd/jarvis.service` still carry the old text. `tests/test_deploy_runbook_sync.py` should therefore fail
   on M8 (not run).
4. **The platform unit `deploy/systemd/jarvis-platform.service` will not work under B6 as written (SUSPECTED, high confidence).**
   - Its `ReadWritePaths` omits `/srv/jarvis/safety`, which the B6 store needs for witness/WAL writes under `ProtectSystem=strict`.
   - It has no `MemoryMax`/`CPUQuota`/`TasksMax`.
   - The compose unit points at `/srv/jarvis/app/deploy/compose`, a path that is never deployed (12-10 M9, deferred).
   - Runbook Stage 4 never installs `CE/jarvis_platform/requirements.txt`. That file is unpinned and misses Pillow and numpy, which `services.py` imports.
5. **FINDINGS.md open counts, computed from the file:**
   - M: 137 rows, 81 open: 2 P0, 19 High, 30 Medium, 15 Low, 15 unrated/proposed.
   - M8: 146 rows, 70 open: 2 P0, 18 High, 24 Medium, 19 Low, 7 unrated.
   - In M8 the register lags its own code: F-109, F-144, F-145 and F-146 are still `OPEN` although M8's bootstrap and safety code fix them.
6. **12-10 audit: 113 candidate issues (25 High, 45 Medium, 43 Low).** All claimed fixes are on PR #84 @ 3b2c206 except
   about 13 deferred items. I spot-checked 10 claimed fixes in M8: 9 are present in code. M9 (compose path) is admitted deferred and is
   still broken. H16 (`deterministic`) is fixed in the runbook but not in the extracted template.
7. **Milestones:**
   - "A5 PARTIALLY AUTHORIZED (§6 only)" is accurate (`CE/core/continuous_cycle.py:6-8`).
   - "H0 cert FROZEN / CERT_STATE rev6" exists only off-repo. In-repo records say "NOT CERTIFIED" (HANDOVER.md:9674).
   - HANDOVER.md's last substantive entry is SS389 (2026-10-04), yet CLAUDE.md still sends readers to it for "the full governance record".
   - `jarvis_platform/sim/LAST-RUN-REPORT.md` is dated 2026-12-09 and predates the 12-10 fixes, including the F17 false PASS.

## 2. Command / instruction discrepancy table

| # | Documented (where) | Code reality | Tree | Tag |
|---|---|---|---|---|
| C1 | `python -m core.bootstrap preflight` / `status` (CLAUDE.md, runbook S6, "five commands") | Exists, `CE/core/bootstrap.py` main() (M:163-204). Only `status` is special-cased; any other word, including typos, silently runs preflight; no usage error | M, M8 | CONFIRMED (minor) |
| C2 | `python -m tools.interpreter_trace .` (CLAUDE.md) | argparse `root`, `--json`, `--include-tests` (M `CE/tools/interpreter_trace.py:576-613`). M exits 0/1/2; M8 adds exit 3 (incomplete) and documents it in CLAUDE.md. Matches | both | CONFIRMED OK |
| C3 | `pytest -q` from root; `python -m pytest -q` in CE (CLAUDE.md, README) | Root `pytest.ini` testpaths `CE/tests CE/capabilities/tests`, pythonpath CE, addopts `-m "not live"`. Matches. In M8, `tests/platform/**` (687 tests per FIXES-SUMMARY) is collected by the root run. Its third-party deps (`CE/jarvis_platform/requirements.txt`) are not in the README Quick start, which installs only capabilities reqs | M8 | CONFIRMED (doc gap) |
| C4 | `python -m pytest --cov=core` (CLAUDE.md) | Needs pytest-cov (stated). OK | both | CONFIRMED OK |
| C5 | Runbook S9 `ExecStart=... python -m main` | No `main` module (runbook S9 note at M8:882 admits it is a placeholder). M8 adds a real entry point, `python -m jarvis_platform daemon --api` (`CE/jarvis_platform/__main__.py:181-239`, commands daemon/status/once/api, exit codes 0/1/2/3/64/78), with its own unit in `deploy/systemd/`. The runbook never mentions it | M8 | CONFIRMED |
| C6 | `python -m core.reconciliation_sweep` (runbook S9b) | Module exists in both | both | CONFIRMED OK |
| C7 | `deploy/installer/build-installer.ps1 -CheckOnly` (installer README:27) | `[switch]$CheckOnly` at :17 | M8 | CONFIRMED OK |
| C8 | `deploy/compose/README` "./up.ps1 / ./up.sh ... `--wait`" | Scripts exist. The compose systemd unit's ExecStart has no `--wait` and its WorkingDirectory is outside the deployed tree (FIX-P1.md:67 "Deferred") | M8 | CONFIRMED |
| C9 | Header of extracted deploy files: "No installer exists, by design" (`CE/deploy/**`:9, also baked into `tests/test_deploy_runbook_sync.py:66`) | `deploy/installer/build-installer.ps1` exists (UI-only Tauri installer) | M8 | CONFIRMED |
| C10 | `deploy/env/jarvis-platform.env.example` header: "the runbook's Stage 5 jarvis.env sets deterministic" | M8 runbook S5 (line 447-448) now says `fake`. The comment is stale; the extracted template still says `deterministic` | M8 | CONFIRMED |
| C11 | CLAUDE.md layout table (5 sections; DOC subfolders 01-05) | M8 adds root `deploy/`, `apps/`, `.github/`, `README.md`, `CONTRIBUTING.md`, `DOC/06-volume-i-specs/`, `CE/jarvis_platform/`, `CE/deploy/`. None appear in the table | M8 | CONFIRMED |

## 3. Env var table

"Documented" = the CLAUDE.md Environment list (13 vars) or the runbook S5 env block. Reader file:line from Grep (non-test code).

| Var | Documented? | Read in code (example) | Tree | Note |
|---|---|---|---|---|
| JARVIS_HOME/APP/WORKSPACE/DATA | yes | `CE/core/bootstrap.py` M:43-46, M8:186-204 | both | **Default mismatch:** bootstrap's WORKSPACE default is `$HOME/workspace` (`/srv/jarvis/workspace`); runbook S3/S5 and the units use `/srv/jarvis/app/workspace`. Harmless while the env is set; CLAUDE.md gives no values |
| JARVIS_HALT_FILE | yes | bootstrap; M8 `core/safety.py` uses the B6 manifest anchor | both | M8: an override that differs from the manifest latches (bootstrap.py M8:206-209). Not documented in CLAUDE.md |
| JARVIS_SAFETY_DB | yes | bootstrap | both | M8 runbook moves it to `/srv/jarvis/safety/jarvis_safety.db` (B6). CLAUDE.md "Databases are SQLite3 at /srv/jarvis/data/jarvis_*.db" is now wrong for the safety DB; the bootstrap default is still data/ |
| JARVIS_AUTONOMY_DB, JARVIS_AUDIT_DB | yes | bootstrap | both | M8 adds validation (`_resolve_audit_db`, `_resolve_state_path`, bootstrap.py M8:101-170) |
| JARVIS_AUTORECOVER_SERVICES, BLAST_WIDTH, BLAST_TOTAL | yes | bootstrap M8:273-277; route_entrypoint | both | OK |
| JARVIS_PLANNER_PROVIDER | yes, "read nowhere" | M: no reader (CONFIRMED). M8: `jarvis_platform/planner/factory.py:19`, `__main__.py:157` (values claude/ollama/fake; anything else exits 78) | M8 | CLAUDE.md, NOT_DONE_YET F-2 and REGISTER-ADDITIONS-2026-12-09:26 are wrong for M8. The extracted template's `deterministic` gives exit 78 |
| **JARVIS_CODEX_BIN, JARVIS_SYSTEMCTL_BIN** | **no** | bootstrap M:41-42, verified in preflight M:116-123 ("executable configuration" blocker) | both | **Preflight blocker, set nowhere** (no runbook S5 line, no unit). `deploy/systemd/README.md:32` admits it. 12-10 H19, deferred |
| JARVIS_F108_WORKER/ATTEMPT/DATA/DIGEST | no | `core/f108_worker.py:71-74`, `f108_supervision.py:226-235`, `mission_runner.py:1401` | both | Internal parent-to-child handoff; fine undocumented, but worth one line |
| JARVIS_ENABLE_LOCAL_EXECUTION | no (in CLAUDE.md) | `CE/capabilities/local_dispatcher.py:288` | both | Opt-in gate for real execution; should be listed |
| JARVIS_SYNC_TOKEN, JARVIS_SYNC_HOST | no | `capabilities/cross_device_sync.py:59`, `_server.py:9` | both | Capabilities layer |
| JARVIS_API_PORT, JARVIS_API_BIND_LAN, JARVIS_APPROVAL_SOCKET, JARVIS_APPROVAL_OPERATOR_SOCKET | no | `jarvis_platform/api/server.py:161-162,568-572` | M8 | Platform; documented only in BUILD-NOTES |
| JARVIS_OBJECTION_LOG | env.example only | `jarvis_platform/__main__.py:61-74` | M8 | ON by default (owner decision 6) |
| JARVIS_CLAUDE_MODEL, JARVIS_OLLAMA_MODEL, JARVIS_OLLAMA_URL, ANTHROPIC_API_KEY | no | `planner/providers.py:123-167` | M8 | Model default `claude-sonnet-5-5` is hard-coded |
| JARVIS_PG_DSN, REDIS_URL, MINIO_* (4), LOG_LEVEL | compose `.env.example` | `jarvis_platform/infra/config.py:21-33` | M8 | Read only by infra code the daemon does not use (12-10 H21) |
| JARVIS_SECRET_<NAME> | no | `infra/secrets.py:45` | M8 | Secret fallback namespace |
| JARVIS_HA_URL, JARVIS_AMBIENT_LIGHT_ENTITY, JARVIS_SECRET_NTFY_URL, JARVIS_WHATSAPP_PROFILE, JARVIS_SYNC_PEER_URL, JARVIS_SECURITY_AUTHORIZED, JARVIS_OPS_DOCKER/SYSTEMD | no | `tools/batch2/smarthome.py:90`, `ambient/backends.py:94`, `whatsapp.py:48`, `sync.py:251`, `tools/security.py:37`, `ops_wiring.py` | M8 | Undocumented capability switches; JARVIS_SECURITY_AUTHORIZED is an authorization root and should be documented as such |
| JARVIS_SIGN_CERT_THUMBPRINT | installer README | `deploy/installer/build-installer.ps1` | M8 | OK |

There are no documented-but-unused vars on M except JARVIS_PLANNER_PROVIDER, which is disclosed as unused.

## 4. Claimed-vs-real feature table

| Claim (doc:line) | Reality | Tree | Tag |
|---|---|---|---|
| KillSwitch "Three independent halt sources OR-ed: halt file, safety DB, process latch" (CLAUDE.md Five Gates §1) | M: true. M8: `core/safety.py:356-405` reads latch + DB + **witness** + HALT, plus FAIL_CLOSED for enrollment/epoch/binding; adds `core/safety_binding.py` (523 lines); `trip()` now returns TripResult or raises TripPersistenceError (:423-443) | M8 | CONFIRMED stale |
| "Requires root-owned /etc/jarvis/HALT" | M8: HALT is pinned via the B6 manifest anchor, every ancestor is walked, POSIX ACLs are refused (runbook M8:88-99). Much stricter than documented | M8 | CONFIRMED |
| "No daemon entry point exists" (M8 CLAUDE.md:164) | `CE/jarvis_platform/__main__.py` daemon/once/api/status + `deploy/systemd/jarvis-platform.service` | M8 | CONFIRMED contradiction |
| "Systemd unit, environment and install files exist only as text inside the runbook" (M8 CLAUDE.md:164) | `CE/deploy/{env,systemd,cp0708}/*`, `deploy/{systemd,env,compose,wsl,installer,check}/*` | M8 | CONFIRMED contradiction |
| C-4 objection log "not wired into the production Runtime" (CLAUDE.md, F-002) | Still true for `core.bootstrap.Runtime`. But the M8 platform daemon builds a real `core.objection.ObjectionLog`, ON by default (`__main__.py:56-74`; FIX-P2-P4A item 8 notes it "may need an owner decision") | M8 | CONFIRMED: doc and F-002 need updating |
| B-6 World Model "absent"; B-1 "no Event Bus"; F-2 local inference "read nowhere"; H-1 "short of six memory types" (M8 CLAUDE.md:150-162) | Platform has a WorldModel (dead in production, 12-10 H23), `redis_bus.py` (unwired, H21), `OllamaProvider` (`planner/providers.py:166`), and "6 types" memory labels (12-10 L P1-17) | M8 | CONFIRMED: "absent" should become "code exists, not wired or validated" |
| B-2 "no per-tool permission scopes and no agent registry" | Platform tool registry has scopes (never enforced, 12-10 M1); `jarvis_platform/agents/` exists | M8 | SUSPECTED |
| Kernel "standard library only" | 12-10 cross-check says the kernel is still stdlib-only. M8 kernel imports were not fully re-scanned by me | M8 | UNVERIFIED (likely true) |
| `RecoveryAuthorizer.from_config()` has no production caller | Only definitions at `core/recovery_authorization.py:36,109`; `CE/configs/` has no services.yaml | M8 | CONFIRMED OK |
| "Tier 3 never runs unattended" | Platform: no approver is wired, so tier 3 ends "awaiting approval: no approver configured (F-102 pending)" (FIX-P2-P4A item 5; `api/BUILD-NOTES.md:7`) | M8 | CONFIRMED (fail-closed) |
| `INTEGRATION-P7.md:3` "COMPLETE for the Windows host" | Honest qualifier (nothing ran on Linux or against real services) | M8 | CONFIRMED OK |
| `sim/LAST-RUN-REPORT.md` "41 PASS, Generated 2026-12-09 07:34" | Predates PR #84's 12-10 fixes. F17 is shown PASS, but the 12-10 audit found it a false pass (fixed in c492125). The report was not regenerated | M8 | CONFIRMED stale |
| VERIFY-FIXES-P7 item 3 "code_run/app_test best-effort isolation: done" | FIXES-SUMMARY:25 confirms code_run still writes outside the workspace (sandbox deferred). The doc says "best-effort", so it is honest, but it falls short of Vision L3 | M8 | CONFIRMED |
| approval/BUILD-NOTES "BrokerApprover now works with the kernel's real call ... Still not wired into production" | Consistent with 12-10 H1/H2 | M8 | CONFIRMED OK |
| Undocumented in any top-level doc: the whole platform layer (`jarvis_platform/` ~20 packages, desktop/phone apps, API contract, WSL bootstrap, enforcement check, installer) | Only BUILD-NOTES and FIX reports describe them | M8 | CONFIRMED |

## 5. Runbook vs deploy files

| # | Item | Runbook (M8 `DOC/03-governance/HARDWARE_RUNBOOK.md`) | Deploy file (M8) | Tag |
|---|---|---|---|---|
| R1 | Stage 5 env | :438 `JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db`; :447-448 `PLANNER_PROVIDER=fake` | `CE/deploy/env/jarvis.env.template`: `/srv/jarvis/data/jarvis_safety.db`, `deterministic` | CONFIRMED drift; sync test should fail |
| R2 | Stage 9 jarvis.service | :860 `ReadWritePaths=... /srv/jarvis/safety /var/lib/jarvis-interlock` | `CE/deploy/systemd/jarvis.service`: no safety, no interlock | CONFIRMED drift |
| R3 | Platform daemon unit | Not in the runbook (no stage, no mention of jarvis_platform) | `deploy/systemd/jarvis-platform.service`: `ReadWritePaths` lacks `/srv/jarvis/safety`, so B6 witness/WAL writes are blocked by ProtectSystem=strict. It has no MemoryMax/CPUQuota/TasksMax, which runbook S9 has. It adds RestrictNamespaces/PrivateDevices/RestrictAddressFamilies | SUSPECTED (fail-closed at start or trip; not run) |
| R4 | Deployed tree | S3 installs only the contents of CE into `/srv/jarvis/app` | Root `deploy/` (compose, platform unit, env example, WSL, installer, check) is outside CE. The compose unit's `WorkingDirectory=/srv/jarvis/app/deploy/compose` will not exist (12-10 M9, deferred) | CONFIRMED |
| R5 | Python deps | S4 installs pytest==9.2.0, pytest-cov, `capabilities/requirements.txt` | `CE/jarvis_platform/requirements.txt` (unpinned: psycopg, redis, minio, prometheus_client, keyring, pgvector, anthropic, reportlab, python-pptx, openpyxl, playwright, opencv, faster-whisper, pyttsx3, requests, icalendar) is never installed. Pillow (`services.py` `from PIL import Image`) and numpy are not listed there | CONFIRMED |
| R6 | Executable bindings | No `JARVIS_CODEX_BIN` / `JARVIS_SYSTEMCTL_BIN` anywhere | preflight blocker (bootstrap M:116-123); `deploy/systemd/README.md:32` admits it | CONFIRMED |
| R7 | Users/paths | `jarvis` system user; `/srv/jarvis/{app,data,backups,safety,venv}`; `/etc/jarvis` root | Both units use User/Group=jarvis, `/srv/jarvis/venv/bin/python`, WorkingDirectory `/srv/jarvis/app` | CONFIRMED consistent |
| R8 | Reconciliation sweep | S9b `ReadWritePaths=/srv/jarvis/data` only (:947) | Same in the extracted file. Under B6, `KillSwitch.status()` opens the safety DB in `/srv/jarvis/safety`, and WAL reads may need the -shm write | SUSPECTED (sweep may fail closed) |
| R9 | WSL path | Runbook starts HALTED and checks HALT removal | `deploy/wsl/bootstrap-in-wsl.sh` differs (12-10 M20), and the WSL `wsl -u root` caveat is missing (M19). Fix status UNVERIFIED | UNVERIFIED |
| R10 | Stage 14 local inference | Mentions `ollama` + `JARVIS_OLLAMA_MODEL` (M:1419) | Var read in M8 `providers.py:166`; nothing in M | CONFIRMED (M doc ahead of code) |

## 6. FINDINGS.md open counts and top open items

Method: parsed every `### F-nnn` block (Severity/Current disposition) and every `| F-nnn |` table row (severity column 3,
disposition column 5). "Open" = disposition starting OPEN, WAITING_FOR_COUNCIL or PARTIALLY.

| Tree | Rows | Open total | P0 | High | Medium | Low | Unrated/proposed |
|---|---|---|---|---|---|---|---|
| M (aec1c87) | 137 | 81 | 2 | 19 | 30 | 15 | 15 |
| M8 (a1b85e5) | 146 | 70 | 2 | 18 | 24 | 19 | 7 |

Disposition mix on M: OPEN 77, FIXED 49, CLOSED 3, N/A 2, PARTIALLY 2, WAITING 2, ACCEPTED 1, ACKNOWLEDGED 1.
On M8: OPEN 68, FIXED 66, ACCEPTED 7, N/A 3, WAITING 2. This matches the 12-06 state memo "81/137 open, 2 P0/19 High".

Open P0/High (M8 list; M also has F-008 and F-010, and lacks F-144..F-146):
F-002 (P0, objection not in Runtime), F-006 (P0, enforcement overclaim), F-015, F-017, F-018, F-030, F-093, F-096, F-098, F-099,
F-102, F-103, F-105, F-107, F-109, F-118, F-132, F-144, F-145, F-146.

Current-code spot-checks (10 highest-impact):

| ID | One line | M (aec1c87) | M8 (a1b85e5) | Tag |
|---|---|---|---|---|
| F-002 P0 | C-4 objection log not wired into Runtime | Still: bootstrap builds no ObjectionLog | Kernel Runtime still has none; the **platform daemon wires it, ON by default** (`jarvis_platform/__main__.py:56-74`). The register row needs updating | CONFIRMED |
| F-006 P0 | Enforcement report can overclaim ENFORCED | `safety.py:200-213`: `os.access(dirname or "/", W_OK)` only | `safety.py:478-536` adds the B6 binding, absolute-path and dir-exists conditions; a failed check only lowers the verdict. Open pending host proof | CONFIRMED (M), SUSPECTED improved (M8) |
| F-093 High | Preflight structurally unsatisfiable (protected state under writable data) | `bootstrap.py:143-145` requires data writable while data-resident DBs are forbidden_absolute | Same checks at M8 `bootstrap.py:308-309,375-378`. The safety DB moved to `/srv/jarvis/safety`, but audit/autonomy remain under data | CONFIRMED open (M), SUSPECTED open (M8) |
| F-098 High | Zero-byte/replaced safety DB reconstructs as armed | Open (no enrollment or witness) | B6 enrollment row + witness epoch compare (`safety.py:376-391`) gives FAIL_CLOSED on a replaced DB | CONFIRMED (M), SUSPECTED fixed (M8) |
| F-099 High | trip() persistence failure leaves halt process-local | `trip()` returns None (M `safety.py:176`) | Two sinks; raises TripPersistenceError unless both confirm (`:423-443`). If both sinks fail, a restart can still be armed | CONFIRMED (M), SUSPECTED partial (M8) |
| F-102 High | /route Tier-3 approval is caller-asserted | `core/route_entrypoint.py` FixedApprover, payload["approval"] | Unchanged (same lines 11-84). The F-102 broker exists only in the platform, unwired | CONFIRMED open both |
| F-109 High | Empty JARVIS_AUDIT_DB accepted | `env()` returns `''` unvalidated (M `bootstrap.py:33-34`) | `_resolve_audit_db` refuses blank, `:memory:`, `file:` (`:101-115`); register still OPEN | CONFIRMED (M open, M8 fixed in code) |
| F-144 High | Relative/`file:` SAFETY/AUTONOMY/DATA paths | Open (no validation) | `_resolve_state_path` (`:151-170`) + isabs (`:86-87`); register still OPEN | CONFIRMED same pattern |
| F-145 High | Blank/relative HALT_FILE | Open (M `safety.py:127-139`, dirname fallback `/`) | `_resolve_state_path("JARVIS_HALT_FILE")` at `:198-199`; register still OPEN | CONFIRMED same pattern |
| F-146 High | Missing HALT parent / dangling symlink reads armed + ENFORCED | Open (M `safety.py:127-130`, `:202-213`) | Fixed per `safety.py:1-8` docstring and `:489-500`; register still OPEN | CONFIRMED (M open), SUSPECTED fixed (M8) |

## 7. 2026-12-10 audit: 113 issues and fix spot-checks

Source: `...\audit-2026-12-10\ISSUES-BY-SEVERITY.md` (25 High H0-H24, 45 Medium M1-M45, 43 Low; none registered) and FIXES-SUMMARY.md.

**Claimed status.** Every fix is on **PR #84 (bundle/platform) @ 3b2c206**, which is merged in M8 (a1b85e5's second parent).
- Explicitly deferred (FIXES-SUMMARY:37-49):
  - High: H1 (no production approver / F-102), H11 (sandbox), H19 (CODEX/SYSTEMCTL bins), H21 (PG/Redis/MinIO unwired), H22 (lexical memory), H23 (WorldModel), H24 (batch2 real backends).
  - H4 is mitigated (tier floor at planning) but platform tools are still not in `core/tool_registry.py`.
  - H16 was moved to PR #80 (runbook). M9 is deferred (FIX-P1.md:67).
  - Also deferred: phone app, installer bundling/signing, voice/self_improve wiring, and the old duplicate `capabilities/` modules.
- Claimed fixed High: H0, H2 (callable, still unwired), H3, H5, H6, H7, H8, H9, H10 (by raising to tier 3), H12, H13, H14, H15,
  H17, H18, H20. Medium and Low were mostly fixed per the FIX-* reports (not individually verified).
- FIXES-SUMMARY verification (lead-run, Windows): platform 687 pass / 15 skip; kernel 2034 pass / 2 known F-122 fails; sim 41/41.

**Spot-checks in M8:**

| Issue | Claimed fix | Evidence in M8 | Verdict |
|---|---|---|---|
| H0 ok:false recorded as SUCCESS | CheckedDispatcher maps ok:false to FAILED | `CE/jarvis_platform/tools/outcome.py:3-6,27-31` (ToolFailed/ToolRefused; `side_effect_unknown` :44) | PRESENT |
| H5 planner gets no tool list | `_PlannerAdapter` + `plan_with_catalog` | `CE/jarvis_platform/__main__.py:28-53` | PRESENT |
| H6 made-up actions accepted | refused at planning | `CE/jarvis_platform/planner/factory.py:39,50-55` | PRESENT |
| H8 `api` runs missions without preflight | same halt check + strict preflight | `CE/jarvis_platform/api/server.py:580-610` (docstring + run_from_env) | PRESENT (logic not traced) |
| H9 tier-2 `python -m pip` | refused at every tier | `CE/jarvis_platform/tools/terminal.py:86-95` | PRESENT |
| H12 smarthome locks/covers at tier 2 | tier-3 domains/services/broad targets | `CE/jarvis_platform/tools/batch2/smarthome.py:29-33` | PRESENT |
| H13 scheduler infinite loop | MIN_REPEAT_S 60, arithmetic next-due | `.../batch2/scheduling.py:7-8,24-46` | PRESENT |
| H17 unit makes workspace read-only | workspace added to ReadWritePaths | `deploy/systemd/jarvis-platform.service` ReadWritePaths includes `/srv/jarvis/app/workspace` | PRESENT, but see R3 (safety store missing) |
| M40/M42 halt kills API; unit lacks --api | `hold_on_halt`; `daemon --api` | `__main__.py:214-220`; unit ExecStart `... daemon --api` | PRESENT |
| H16 `deterministic` provider | runbook to `fake` (PR #80) | Runbook :448 `fake`, but `CE/deploy/env/jarvis.env.template` still `deterministic`. The unit papers over it with `/etc/jarvis/jarvis-platform.env` (`fake`) | PARTIAL (drift, R1) |
| M9 compose unit path | deferred | `deploy/systemd/jarvis-platform-compose.service` WorkingDirectory still `/srv/jarvis/app/deploy/compose` | NOT FIXED (as disclosed) |

## 8. Milestones claimed vs achieved

| Claim | Where | Reality | Tag |
|---|---|---|---|
| A5 overall PARTIALLY AUTHORIZED, §6 only; pipeline "not an active autonomous system" | CLAUDE.md; `CE/core/continuous_cycle.py:6-8` | Matches. continuous_cycle is imported by nothing outside tests (M8 CLAUDE.md:164) | CONFIRMED |
| H0 cert FROZEN (CERT_STATE rev6) | Memory only | Not in repo. CERT_STATE.yaml is "kept provisionally in the external directory" (HANDOVER.md:19498). In-repo: "H0 OVERALL: NOT CERTIFIED" (HANDOVER.md:9674), CAMPAIGN_CLOSURE_2026-08-22:23 "NOT CERTIFIED, 0/8" | CONFIRMED (no in-repo cert record) |
| HANDOVER as the governance record | CLAUDE.md ("See HANDOVER.md ... before modifying") | HANDOVER.md (20,961 lines) last substantive entry SS389, 2026-10-04; SS390 (2026-11-28) is a continuity pointer. Since 10-18, rulings live off-repo (JARVIS-GOVERNANCE, followups/) | CONFIRMED stale pointer |
| "Not deployed, not certified" | README | True; deployment is blocked by F-093/F-094 (runbook banner) | CONFIRMED |
| Platform P1-P6 exit criteria | FIXES-SUMMARY:27-35 | Self-reported honestly as not met for real services, LLM, sandbox, approver and host ENFORCED | CONFIRMED honest |
| "Sim 41/41" | LAST-RUN-REPORT, FIXES-SUMMARY | Every row SIMULATED. Of the 41, 21 are genuine end-to-end, 9 check stand-in output, 4 check against fakes, and F17 was a false pass (now fixed). The report file is stale (12-09) | CONFIRMED |
| NOT_DONE_YET reconciled (all 30 items, 12-08) | M8 CLAUDE.md, NOT_DONE_YET | Reconciled against aec1c87, i.e. **before** PR #84's platform code. B-1, B-6, F-2 and H-1 verdicts are stale for M8 | CONFIRMED |

## 9. Recommended doc fixes (roadmap items, not edits)

Priority order. "Owner" = needs Aditya's decision or a Javed check; the rest is mechanical doc work in a PR.

| # | Roadmap item | Why | Vision link |
|---|---|---|---|
| D1 | **Post-merge doc reconciliation PR** (land last, after the 8 PRs merge). Rewrite M8 CLAUDE.md "Status and Known Gaps" for platform reality: daemon entry point exists (`python -m jarvis_platform`); JARVIS_PLANNER_PROVIDER is read; deploy files exist; World Model / Event Bus / Ollama / memory are "code present, unwired/unvalidated"; objection log wired in the platform daemon (update F-002). Add `jarvis_platform/`, `apps/`, `deploy/`, `DOC/06-volume-i-specs/` to the layout table and README | 6 direct contradictions (§1.2) | P11 honest reporting; S1 |
| D2 | **Regenerate the extracted deploy mirrors from the runbook** (`CE/deploy/env/jarvis.env.template`, `CE/deploy/systemd/jarvis.service`). Fix the header "No installer exists" text and its copy in `tests/test_deploy_runbook_sync.py:66`. Then run the sync test | Sync test should be red on M8 (R1/R2, C9) | AC1, L1 |
| D3 | **Add a runbook stage for the platform daemon** (or a decision that the platform unit supersedes `python -m main`). Owner + Council: G5 hold. Covers: jarvis-platform.service, jarvis-platform.env, installing `jarvis_platform/requirements.txt` (pinned), and where root `deploy/` goes on the host (fix the compose WorkingDirectory) | R3, R4, R5 | L1, PH1.1 |
| D4 | **Fix jarvis-platform.service confinement:** add `/srv/jarvis/safety` (and interlock if used) to ReadWritePaths, and add MemoryMax/CPUQuota/TasksMax to match runbook S9. Verify on the Gate-B VM | B6 store unwritable; no resource limits | L3, L5, AC6 |
| D5 | **Document and provision `JARVIS_CODEX_BIN` / `JARVIS_SYSTEMCTL_BIN`** in CLAUDE.md Environment and runbook S5, or have the owner decide they are optional for the platform daemon | Preflight blocker set nowhere (H19) | AC1 |
| D6 | **Complete the CLAUDE.md env list:** JARVIS_ENABLE_LOCAL_EXECUTION, JARVIS_SYNC_*, JARVIS_F108_* (internal), and a platform sub-table (API_*, APPROVAL_*, OBJECTION_LOG, CLAUDE/OLLAMA_*, PG/REDIS/MINIO, SECRET_*, HA_URL, SECURITY_AUTHORIZED, WHATSAPP_PROFILE, OPS_*). Fix the "Databases at /srv/jarvis/data" line (safety DB moves under B6) and give the JARVIS_WORKSPACE value (`/srv/jarvis/app/workspace`); consider changing bootstrap's default to match | §3 | PO1 (declarative policy groundwork) |
| D7 | **Update the KillSwitch description** in CLAUDE.md for B6 (witness, enrollment, pinned anchor, TripPersistenceError, HALT override latching) once B6 lands | §4 row 1-2 | G1, G8 |
| D8 | **Register hygiene after merge:** move F-109, F-144, F-145, F-146 (and probably F-098) to FIXED/WAITING_FOR_INDEPENDENT_REVIEW with commit refs; update F-002 for the platform wiring; register the 12-10 candidates the owner accepts (none are registered) | §6 lag | P11, E0-E4 |
| D9 | **Re-run the sim and commit a fresh `LAST-RUN-REPORT.md`** at the merged commit, keeping the per-scenario "genuine vs stand-in" classification from the 12-10 cross-check in the report itself | Stale 12-09 report shows the F17 false pass | AC7, MR5/MR6 |
| D10 | **Move the authoritative status pointer off HANDOVER:** CLAUDE.md should name the current records home (JARVIS-GOVERNANCE / records branch) and state that HANDOVER stopped at SS390. Put the H0 certification state (CERT_STATE) in-repo or link it | §8 | P11 |
| D11 | **Re-reconcile NOT_DONE_YET** against the merged tree (B-1, B-6, F-2, H-1, C-4) | 12-08 pass predates the platform code | S1 |
| D12 | **`core.bootstrap` CLI:** reject unknown subcommands (usage + exit 64) instead of silently running preflight; document it | C1 | AC1 |
| D13 | **Pin `CE/jarvis_platform/requirements.txt`, add Pillow and numpy**, and split it into kernel-free tiers (core platform vs batch2 extras). Document it in README Quick start | R5, C3 | S4 install |
| D14 | **Label enforcement level per claim** (app-level / sandbox / OS) in BUILD-NOTES and VERIFY-FIXES. "best-effort isolation: done" should read "app-level only; no sandbox" | §4 | PO3, L3 |

## 10. Not covered / limits

- GOVERNANCE_MAP.md, VERIFICATION.md/VERIFICATION_2.md, A5_CONTRACT.md, ORCHESTRATION_BOUNDARY.md and the C*-1.0 capability specs
  were not checked line by line (UNVERIFIED).
- Medium and Low 12-10 fixes were not individually checked; only the 10 rows in §7 were.
- No code was run. Every "should fail" or "will not work" statement above is from reading the code, not from execution.
- The M8 kernel was not re-scanned for third-party imports.
