# Agent 3: capabilities/, platform Tier-1/2 features, deploy/install

Auditor: agent-3 (read-only). Date: 2026-12-10/11.
Tree audited: `D:\jarvis-work\audit-1211\merge8` (detached 8-PR trial merge `a1b85e5` = master `aec1c87` + PRs #82, #86, #81, #87, #85, #80, #83, #84).
Also compared: master `C:\Users\DELL\Downloads\jarvis-h0` and local branch `feat/p4-integrate` @ `3c9dc1f` (worktree `D:\jarvis-work\p4\integrate`) plus `fix/p4-wsl-deploy` @ `d795003`.
Evidence level: all findings are **E1** (I read the code). Nothing was run. Records, docstrings and BUILD-NOTES count only as E0 claims unless the code confirms them.
Paths below are relative to `01-CORE-ENGINE/` unless they start with `deploy/`, `apps/` or `02-DOCUMENTATION/`, which sit at the repository root.

---

## 1. Summary

1. **The 8-PR merge does NOT contain the P4 work.** These items are only on local branches (`feat/p4-integrate`, `feat/p4-computer-deprecate`, `fix/p4-wsl-deploy`), which are not merged into `bundle/platform` (#84) yet:
   - the owner-decision-8 DEPRECATED markers (commit `387dddc`)
   - wiring for `voice.turn` and `self_improve`
   - the persistent World Model and ambient presence
   - the phone sync API and PWA panel
   - computer control
   - the deploy/runbook path sync (`3c9dc1f`)
   - the WSL W8/W9 deploy fixes

   `git merge-base --is-ancestor 387dddc a1b85e5` gives exit 1. Master has no `jarvis_platform/`, `deploy/` or `apps/` at all.
2. **The merge has a deploy/runbook mismatch (CONFIRMED by reading the files; I did not run the test).** PR #83 changed the runbook. It now has `JARVIS_SAFETY_DB=/srv/jarvis/safety/...`, `JARVIS_PLANNER_PROVIDER=fake`, and a `ReadWritePaths` list that includes `/srv/jarvis/safety` and `/var/lib/jarvis-interlock`. The extracted copies in `deploy/env/jarvis.env.template` and `deploy/systemd/jarvis.service` under 01-CORE-ENGINE still carry the old values. So `tests/test_deploy_runbook_sync.py` should fail on a1b85e5. The fix is commit `3c9dc1f` on `feat/p4-integrate`. See D-1.
3. **capabilities/ is demo/proof code, not product.** None of the ~16 modules sits on a production path except as a helper library:
   - `capabilities.research.fetch_and_extract` (the SSRF-guarded fetch) is used by `jarvis_platform/tools/research.py`.
   - `capabilities.documents.generate_pdf` is the PDF fallback.
   - `security_assistant._SECRET_PATTERNS` is reused by the platform security scan.
   - The WhatsApp login probe is reused.

   `LocalDispatcher` and `demo_harness` reach real `MissionRunner` gates, but only from demos and tests. Nothing in `core/` or `jarvis_platform/` constructs them.
4. **The honesty of capabilities/ is good overall.** Every module names its missing dependency (no mic, no hub, no vision key, no WhatsApp session, Task Scheduler never fires). Two exceptions:
   - `reflection.py` measures a *synthetic* random scenario.
   - `scheduling_demo.py` is a pure in-memory simulation (it says so, labelled "[simulation]").
5. **The platform's Tier-1/2 features are code-complete libraries.** They are tested only with fakes or the sim, and in the merge most are unconfigured in `build_daemon`:
   - voice, vision, smart-home, WhatsApp and sync are configured **only** in `sim/harness.py`.
   - In the merge, `voice.turn` returns "voice loop not configured" and `self_improve.*` returns "self-improver not configured".
   - Ambient presence is a library that nothing calls.
   - The World Model is in-memory only.

   `feat/p4-integrate` wires voice, self_improve, world and presence. But there is still **no microphone capture loop** that calls `voice.mic_turn()` (grep: only `sim/scenarios.py:135` calls it), so voice is still not user-operable.
6. **Conversation (T1.1) is effectively not implemented for chat.** `ExecutiveAgent` is built with no `answerer` (`api/server.py:540`). Every message the heuristic classifies as "answer" gets the fixed reply `"JARVIS: At your service."` (`executive/agent.py:120-121`).
7. **The phone features cannot reach a real phone.** The API binds 127.0.0.1 only, and LAN binding is refused (`api/server.py:564-572`). In a deployed layout the PWA static directory resolves to `/srv/jarvis/apps/phone`, which nothing installs (D-4).
8. **Deploy and install are not usable by a user.**
   - There is no backend installer. The Windows installer builds only the Tauri UI; it has never been built, has no icon, and is unsigned.
   - The runbook's `jarvis.service` launches `python -m main`, which does not exist.
   - The real launcher (`deploy/systemd/jarvis-platform.service`) is not in the runbook.
   - The WSL scripts have never been run.
   - Requirements are unpinned.
   - There is no upgrade or uninstall path and no secrets provisioning.
   - There is no container sandbox (Night Shift L3).

---

## 2. Capability inventory (`capabilities/`, merge a1b85e5)

Levels: L-a code exists, L-b implemented, L-c tested, L-d wired into a production path, L-e user-operable, L-f deployable.
"DEPRECATED?" means: is the owner-decision-8 marker present in the merge? In every case it is **not**. Where it applies, the marker exists only on `feat/p4-computer-deprecate` / `feat/p4-integrate`.

| Module | Vision IDs | Claim (E0) | Reality (E1, file:line) | External dependency / behaviour without it | Level | Status | Called by (non-test) | DEPRECATED? |
|---|---|---|---|---|---|---|---|---|
| `voice.py` | T1.1, A1, PH2 | Real Windows System.Speech TTS/STT | Real: writes a .ps1 to temp and runs `powershell.exe -File` (`voice.py:60-80`). TTS goes to a WAV file. STT works from a WAV file only, not a live mic. Runs outside the H0 gates (`:19-22`). | Windows + System.Speech. Without them: VoiceError. Without a mic: no live conversation (disclosed). | L-c (live test) | PARTIAL | none | no (p4 branch only) |
| `smart_home.py` | T1.9, PH3, S5 | SSDP discovery boundary | Real UDP multicast M-SEARCH, read-only (`:45-66`). No control at all. | LAN with devices. Without: an empty list, honestly reported. | L-c (live) | PARTIAL (discovery only) | none | no (p4 only) |
| `messaging_whatsapp.py` | T1.9, T3.4, PH3 | Playwright reaches the WhatsApp Web login page | Real headed Chromium, stops at the QR page (`:105-115`). No sending. | playwright + chromium + display + network. Without: MessagingError. | L-c (live) | PARTIAL (probe only) | `jarvis_platform/tools/batch2/whatsapp.py:161` (`probe()` helper) | not on list |
| `image_understanding.py` | T1.9 | Deterministic CV (colours/shapes) | Real Pillow flood-fill with exact RGB equality. It has only ever seen synthetic images and degenerates on real photos (disclosed `:19-29`). | Pillow. Without: ImportError at import time. | L-c | SIMULATED-input / PARTIAL | `local_dispatcher.py:124` (demo only) | no (p4 only) |
| `video_understanding.py` | T1.9 | Multi-frame motion via OpenCV | Real frame-differencing; tested only on synthetic video (`:17-30`). | opencv + numpy. | L-c | PARTIAL | `local_dispatcher.py:125` (demo only) | no (p4 only) |
| `scheduling.py` | T1.7, T2.5, PH3 | Real `schtasks` scheduling | Create/query/delete are real. The task **never fired** (Last Result 267011, `:23-34`). Firing is outside all H0 gates by construction (`:36-49`). | Windows Task Scheduler + an interactive logon. | L-c (live) | PARTIAL (never fires) | `local_dispatcher.py:118-123` (demo only) | no (p4 only) |
| `scheduling_demo.py` | T1.7 | Demo | Pure in-memory simulation that prints "[simulation]" (`:9-21`). | none | L-b | SIMULATED | none | no (p4 only) |
| `cross_device_sync.py` (+`_server.py`) | T1.9, T2.10, S4 | Bearer-token HTTP state sync (WSL2 as "second device") | Real stdlib server with hmac token compare and drain hardening (`:65-171`). State is a flat dict with `update()` (last write wins, no conflict handling). | JARVIS_SYNC_TOKEN of at least 32 characters, or SyncError. | L-c | PARTIAL | none | no (p4 only) |
| `documents.py` | T1.7, PH3 | Hand-built valid PDF + structural validator | Real (`:28-88`). Latin-1 only, single page: text past about 43 lines runs off the page (y keeps dropping below 0, `:44-47`). | none (stdlib) | L-d (as fallback) | PASS-candidate (narrow) | `jarvis_platform/tools/documents.py:25` (when reportlab is missing), `local_dispatcher.py:115` | n/a |
| `research.py` | T1.6, PH2 | SSRF-safe fetch + text extraction | Real: DNS pinning, re-checks on every redirect, deadline budget (`:1-31`, `:428+`). | network. Without: ResearchError. | L-d (via platform tool) | PASS-candidate (primitive) | `jarvis_platform/tools/research.py:18` | n/a |
| `product_memory.py` | T1.8, A3 | Namespaced persistent KV | Real SQLite KV (`:21-73`). No search, provenance or TTL. | none | L-c | PARTIAL (superseded by `jarvis_platform/memory`) | `local_dispatcher.py:116` (demo only) | n/a |
| `security_assistant.py` | T1.9 (authorized security testing), NS use-case "repo review" | Defensive secret scan + interpreter trace | Real regex scan (`:54-81`). `run_interpreter_trace` returns stdout only and runs `-m tools.interpreter_trace` with `cwd=root` (`:84-94`). | none | L-d (patterns only) | PARTIAL | `jarvis_platform/tools/security.py:94` (pattern reuse) | n/a |
| `deployment.py` | T1.9 deploy-assist, T1.2 | Build/start/verify/teardown | A toy: it writes a fixed health-check script and Popens it on 127.0.0.1 (`:30-96`). Not a generic deploy. | none | L-c | PARTIAL (toy) | none | n/a |
| `reflection.py` | T2.7, T3.7, T3.8 | Closed reflection loop via real MissionRunner | The plumbing is real (RuleEvidence, then sanitize_lessons, then render). The **scenario is synthetic**: content correctness is `rng.random() >= 0.30` (`:49`). | none | L-c | SIMULATED scenario | none | n/a |
| `local_dispatcher.py` | T1.3, T1.5, NS2/NS6 (closest analogue) | Safe non-Codex Dispatcher with 15 actions | Real `_confine()` realpath containment, rejection of multiply-linked files, reserved Windows name checks. `run_python` is **not contained** (documented `:39-61`). run_python and schedule_task are off unless `JARVIS_ENABLE_LOCAL_EXECUTION=1` (`:483-487`). | Imports Pillow and cv2 at module level (`:124-125`). | L-c | PARTIAL (not production) | none outside capabilities/tests | n/a |
| `demo_harness.py` | demo of T1.3/T1.4/T1.5 | Real gated demos | Real Runtime + MissionRunner, ADVISORY on Windows; bypasses `route_entrypoint` preflight (`:14-23`). | none | L-c | demo | `reflection.py`, `memory_documents_integration_harness.py` | n/a |
| `memory_documents_integration_harness.py` | T1.8 + T1.7 demo | Dev harness | Self-declared "not a production caller" (`:1-10`). | none | L-c | demo | none | n/a |
| `requirements.txt` | n/a | Pins for Pillow/opencv/numpy/playwright | Pinned. But it claims `local_dispatcher.py` is "stdlib only" (`:8-9`), which is false (see D-6). | n/a | n/a | n/a | n/a | n/a |

---

## 3. Platform Tier-1/2 features (`jarvis_platform/`)

Production wiring is `jarvis_platform/__main__.py:build_daemon` (merge) and `production_dispatcher()` (`:17-25`). All batch2 tools are auto-discovered (`tools/dispatcher.py:46-60`), and the daemon principal holds every scope they declare (`dispatcher.py:19-26`). So the planner *can* select them. Whether they work depends on `configure()`, which in the merge is called only by `sim/harness.py:189-245`, and on optional packages.

| Feature | Vision IDs | Code | In merge a1b85e5 | In `feat/p4-integrate` | Real or simulated | User-reachable? | Level / Status |
|---|---|---|---|---|---|---|---|
| Voice loop (`voice.turn`, `voice.say`) | T1.1, A1, PH2, S3 | `tools/batch2/voice.py` (faster-whisper STT, pyttsx3 TTS, energy VAD) | `voice.turn` returns fail "voice loop not configured" (`voice.py:142-143`). `voice.say` would construct pyttsx3 directly (`:136`). | `voice.turn` tool **always refused** (Decision 15). `mic_turn()` exists and the production loop uses real backends when importable (`batch2_wiring.py`). **No mic capture code calls `mic_turn`** (only `sim/scenarios.py:135`). | Backends real but untested on hardware. Sim only. | No | L-b/L-c (fakes). PARTIAL. Not user-operable. |
| Self-improve | T2.7, T3.7, T3.8 | `tools/batch2/self_improve.py` | Unconfigured: every action fails. | Wired to the daemon's ReflectionEngine. apply/revert are tier 3 and stay denied (no approver; F-102). Proposals live in memory only. | Real logic | propose only (via a mission) | L-c. PARTIAL. |
| World model | T2.2, T2.10, A3 | `world/model.py` (+ `world/feed.py` in p4) | In-memory `WorldModel()` (`__main__.py:124`), fed to InitiativeEngine. Nothing publishes `world.*` in production. | Persistent `world_state.json`, fed from mission/scheduler/daemon-health signals. "NO device/environment sensors wired" (`world/feed.py:14`). | Real but thin | API state only | L-c. PARTIAL. |
| Ambient presence | T2.1, T2.4, T2.10 | `ambient/presence.py`, `ambient/backends.py` (console, pyttsx3 TTS, Home Assistant light, ntfy) | Library only. Nothing builds it (`deploy/BUILD-NOTES-P3.md:13-15` confirmed by grep). | Built by default. Unconfigured backends report "UNAVAILABLE" (honest). TTS needs `JARVIS_AMBIENT_TTS=1`. | Real backends, unconfigured | No (needs secrets) | L-c. PARTIAL. |
| Phone sync API + PWA panel | T1.9, T2.10, S4, PH2 | `apps/phone/*`, `tools/batch2/sync.py` (HMAC change log); p4 adds `/api/sync/changes` + `apps/phone/sync.js` | PWA has state, approvals (view-only), chat and HALT. No sync endpoint. | Endpoint with token + per-change HMAC, audit row before apply, refused while halted. | Real code | **No real phone**: the API is loopback-only (`api/server.py:564-572`). Static files are not deployed (D-4). | L-c. PARTIAL. |
| Cross-device sync tools | T1.9, S4 | `tools/batch2/sync.py` | `_s()` builds a store from the `sync_key` secret and the `JARVIS_SYNC_PEER_URL` env var, else fail (`:242-252`). | Same. | Real, never run against a peer | No | L-c. PARTIAL. |
| Research | T1.6, PH2 | `tools/research.py` (`research_synthesize`, tier 1); `agents/research.py` | Fetch is real (capabilities SSRF guard). The "synthesis" just concatenates 300-character excerpts (`tools/research.py:23-24`); no LLM summarizer is wired. `ResearchAgent` names `web_fetch`/`memory_write`, which are **not** ToolDispatcher actions, so it is always refused (`agents/research.py:13-22`). | same | Fetch real; synthesis is a stub | Via a planner mission only (needs claude/ollama) | L-d (tool). PARTIAL. |
| Documents | T1.7, PH3 | `tools/documents.py` (`doc_pdf`/`doc_pptx`/`doc_xlsx`, tier 1, workspace-confined) | Real (reportlab, python-pptx, openpyxl), with the capabilities PDF fallback. | same | Real | Via a mission only | L-d. PASS-candidate (narrow). |
| Vision | T1.9 | `tools/batch2/vision.py` (Anthropic vision API, webcam) | Default `Vision()` calls the real Anthropic API if a key exists (`:38-43`). describe_image and describe_video are **tier 0** (no approval) yet send workspace files off-machine (`:139-140`). `vision.look` is tier 3. | same | Real if key, else fail | Via a mission only | L-c. PARTIAL. See S-1. |
| Smart home | T1.9, PH3 | `tools/batch2/smarthome.py` (Home Assistant REST, tier 2/3 split) | Default `HomeAssistant()` from secrets. Fails without them. | same | Real code, HA never contacted | No hub | L-c. PARTIAL. |
| WhatsApp send | T1.9, T3.4 | `tools/batch2/whatsapp.py` (tier 3) | Tier 3 with no approver, so it is always denied in production. Selectors are explicitly "UNVERIFIED AGAINST LIVE WHATSAPP WEB". | same | Unverified | No | L-c. PARTIAL. |
| Scheduling (platform) | T1.7, T2.5 | `tools/batch2/scheduling.py` (SQLite + daemon `check_due`) | **Configured in production** (`__main__.py:132-134`). Fires inside the daemon tick, which fixes the F-130 never-fires gap. | same | Real | Via a mission or API only | L-d. PASS-candidate (reminders only; no calendar sync or notifications). |
| Chat / Executive | T1.1, T2.9 | `executive/agent.py` + `/api/chat` | No answerer and no LLM classifier: "answer" replies are always the persona greeting (`agent.py:120-121`; `server.py:540`). Action words open a mission. | same | Stub for Q&A | Yes (desktop/phone, localhost) | L-e for missions; NOT IMPLEMENTED for conversation. |

The simulated end-to-end check (`sim/LAST-RUN-REPORT.md`) is honestly headed "Every row below is SIMULATED". It is not evidence that any real device or service works.

---

## 4. Deploy / install assessment

### 4.1 What exists (merge a1b85e5)

| Artifact | What it does | Status |
|---|---|---|
| `deploy/systemd/jarvis.service` + `deploy/env/jarvis.env.template` (both under 01-CORE-ENGINE) | Byte-mirror of runbook Stage 9/5 blocks (sync test) | **Out of sync with the runbook in this merge** (D-1). ExecStart `python -m main` is a placeholder; `main.py` does not exist (checked). |
| `deploy/systemd/jarvis-reconciliation-sweep.{service,timer}` (under 01-CORE-ENGINE) | Runbook Stage 9b mirror | Present |
| `deploy/cp0708/*` (under 01-CORE-ENGINE) | Halt interlock and death-check scripts | Not reviewed here (kernel area) |
| `deploy/systemd/jarvis-platform.service` (root) | **The real launcher**: `python -m jarvis_platform daemon --api`, User=jarvis, ProtectSystem=strict, PrivateDevices, halt ExecStartPre, RestartPreventExitStatus 2/3/64/78 | Never run. **Not in HARDWARE_RUNBOOK** (grep for `jarvis_platform|jarvis-platform|WSL` finds 0 hits). ReadWritePaths lacks `/srv/jarvis/safety` (D-2). |
| `deploy/systemd/jarvis-platform-compose.service` + `deploy/compose/*` | Postgres/pgvector, Redis, MinIO, Prometheus, Grafana, bound to loopback | **Unused by the daemon**, which runs on SQLite and InMemoryBus (`__main__.py:120-123`; `compose/.env.example:12-13` admits it). Images are `:latest`. WorkingDirectory `/srv/jarvis/app/deploy/compose` does not exist if JARVIS_APP = 01-CORE-ENGINE contents (D-5). |
| `deploy/env/jarvis-platform.env.example` | Overrides the planner provider to `fake` | Needed in the merge (the runbook mirror still says `deterministic`) |
| `deploy/wsl/setup-wsl.ps1`, `bootstrap-in-wsl.sh` | WSL2 Ubuntu layout per runbook Stages 1-5, starts HALTED, checks that jarvis cannot remove HALT | Never run. In the merge version: no app copy, no workspace directory, no `/srv/jarvis/safety`, unpinned `pip install`. The p4 branch `fix/p4-wsl-deploy` adds app copy via `git archive`, the safety store, `wsl.conf` (interop off) and `copy-api-token.ps1`. That work is not merged. |
| `deploy/check/enforcement_check.py` + `.sh` | Parses `core.bootstrap` output into ENFORCED/ADVISORY | Has a test (`tests/platform/deploy/test_enforcement_check_fix.py`). ENFORCED has never been observed on a real host (BUILD-NOTES). |
| `deploy/installer/build-installer.ps1` | UI-only Tauri NSIS installer, optional signtool | Never executed. Icon missing, no Rust on the host. **Backend not bundled** (README `:8-11`). No Windows paths, no service or autostart. Signing is a placeholder thumbprint. |
| `apps/desktop` (Tauri + React) | Desktop UI over `127.0.0.1:8765`; `?mock=1` is clearly labelled MOCK | `main.rs` is "NOT COMPILED" (`:3`). |
| `apps/phone` (PWA) | Static page, token stored in localStorage | No icons. LAN refused. Not deployed (D-4). |

### 4.2 Users, permissions and launch

- The account is a system user `jarvis` with nologin (WSL bootstrap `:17-20`). `/etc/jarvis` is root 755, HALT is `root:root`, and `/srv/jarvis/data` is `jarvis 0750`. The venv is root-owned. This matches the runbook layout as far as Stage 5.
- The daemon is launched by `jarvis-platform.service` as `jarvis`. The API token is written to `$JARVIS_DATA/api_token`, and the API binds 127.0.0.1:8765.
- Env files: `/etc/jarvis/jarvis.env` (root 0644), then `/etc/jarvis/jarvis-platform.env`. Secrets come from `keyring` or `JARVIS_SECRET_*` env vars (`infra/secrets.py:30-44`). On a headless systemd host keyring usually has no backend, so in practice API keys would end up in a world-readable 0644 env file (S-3).
- **HARDWARE_RUNBOOK mismatch:** the runbook's only daemon unit is the placeholder `jarvis.service`. The platform unit, the compose unit, the platform env override, the API token handling and the WSL path appear nowhere in the runbook.

### 4.3 Missing before a user can install JARVIS on a laptop

1. A backend package: pinned Python plus a lockfile (both requirements files except capabilities' are unpinned; `bootstrap-in-wsl.sh:69` admits it), and a Windows or WSL installer that installs it.
2. Windows-native paths, or an officially chosen WSL2 path. Kernel defaults are `/srv/jarvis` and `/etc/jarvis/HALT`, and native Windows is always ADVISORY, so strict preflight refuses missions.
3. A runbook stage for `jarvis-platform.service` (or making the runbook `jarvis.service` launch `jarvis_platform`).
4. Secrets provisioning (Anthropic key, sync_key, HA token, ntfy URL) with correct permissions.
5. A container sandbox runtime for task execution (Night Shift L3 / AC2). Nothing in deploy provides one. p4's `containment.py` is a best-effort Python audit hook, not isolation.
6. An upgrade path (versioning, migration of the SQLite stores, rollback), and uninstall. None exists.
7. Code signing (certificate), an icon, a built desktop app, an API token handoff (p4 `copy-api-token.ps1`), and HTTPS before any phone or LAN use.
8. Merging `fix/p4-wsl-deploy` (still under review) and clearing F-093/F-094, which every unit header names as the deployment blocker.

---

## 5. Defects

### CONFIRMED (E1, read in code)

| ID | Location | Defect | Impact | Fix |
|---|---|---|---|---|
| D-1 | `deploy/env/jarvis.env.template:17,27` and `deploy/systemd/jarvis.service:35` (under 01-CORE-ENGINE) vs `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:438,448,860` | The merge pairs the PR #83 runbook (safety DB in `/srv/jarvis/safety`, planner `fake`, extra ReadWritePaths) with the old extracted copies (`/srv/jarvis/data/jarvis_safety.db`, `deterministic`, short ReadWritePaths). | `tests/test_deploy_runbook_sync.py::test_mirrored_file_matches_runbook_block` should fail on the merge, so the merge is red. A host built from the mirrors would put the safety DB in the wrong place. | Merge `3c9dc1f` (`feat/p4-integrate`) into #84 before the trial, or regenerate the mirrors from the runbook. |
| D-2 | `deploy/systemd/jarvis-platform.service:36` (merge and `feat/p4-integrate`) | ReadWritePaths lacks `/srv/jarvis/safety` and `/var/lib/jarvis-interlock`, which the runbook unit (`:860`) now has. Under `ProtectSystem=strict` the daemon cannot write the B6 safety store. | A trip cannot be persisted in the safety DB (only the in-process latch), and preflight may fail. | Fixed only on `fix/p4-wsl-deploy` (`d795003`). Merge it. |
| D-3 | `api/server.py:540`; `executive/agent.py:120-121` | Production ExecutiveAgent has no answerer, so every non-action chat gets the canned "JARVIS: At your service." | T1.1 conversation is not implemented. In a demo this looks like a working chat but it is a stub. | Wire an LLM answerer behind the provider layer, or label the reply "no answerer configured". |
| D-4 | `api/server.py:553` | The static phone directory is `server.py/../../../apps/phone`. Deployed under `/srv/jarvis/app/jarvis_platform/api`, that resolves to `/srv/jarvis/apps/phone`, which nothing installs (`apps/` is outside 01-CORE-ENGINE). | `/phone/` gives 404 on a deployed host. Combined with loopback-only binding, the PWA is unreachable from a phone. | Ship `apps/phone` inside JARVIS_APP or make the directory configurable. Add HTTPS before LAN. |
| D-5 | `deploy/systemd/jarvis-platform-compose.service:10` | WorkingDirectory `/srv/jarvis/app/deploy/compose`, but compose lives in the root `deploy/compose`, not in `01-CORE-ENGINE/deploy`. | The unit cannot start on the documented layout. The stack is unused anyway. | Remove the compose unit from the laptop path, or fix the path. |
| D-6 | `capabilities/requirements.txt:8-9` vs `capabilities/local_dispatcher.py:124-125` | The file claims local_dispatcher is stdlib-only, but it hard-imports Pillow and cv2 at module load. | Importing `LocalDispatcher` fails without them. Platform requirements do not list Pillow. | Lazy-import in the describe_image/analyze_video branches, or correct the doc. |
| D-7 | `agents/research.py:13-22` (also SWE agent, per BRAIN-BUILD-NOTES:22) | The agents call `web_fetch`/`memory_write`, which are not ToolDispatcher actions. | Every agent step is refused ("unknown action"), so the research agent is dead code in production. | Map them to `research_synthesize`/`memory_recall`, or remove the agents. |
| D-8 | `tools/research.py:23-24` | The default "synthesis" is excerpt concatenation, while the tool description says "synthesize an answer with citations". | The tool overclaims (P11). | Rename, or wire a summarizer and say which. |
| D-9 | `capabilities/image_understanding.py:104-106` | `find_regions` runs `img.convert("RGB")` *before* the max_pixels check (the F-129 fix was applied only to `dominant_colors`). | The size guard does not protect the convert step. Low (PIL's own decompression-bomb limit still applies). | Check `img.size` before converting. |
| D-10 | `capabilities/documents.py:44-47` | Single page with y decreasing without bound; more than about 43 lines are drawn off-page silently. | Silent content loss (the LocalDispatcher caps lines at 40, so the demo path is safe; the platform fallback is not capped). | Paginate, or refuse more than N lines. |
| D-11 | Deprecation status | The owner-decision-8 DEPRECATED markers and `tests/platform/core/test_deprecated_capabilities_p4.py` exist only on `feat/p4-computer-deprecate` / `feat/p4-integrate`, not in the merge. | Decision 8 is not delivered by the 8 PRs. | Merge p4-integrate into #84 (planned per `JARVIS-RESUME-2026-12-11.md:57`). |
| D-12 | `jarvis_platform/requirements.txt` | Unpinned and includes psycopg, redis, minio, pgvector, faster-whisper and playwright, all of which the daemon does not need on its default path. | Not reproducible, with a large install and supply-chain surface for Night Shift. | Split it into core and optional extras, then pin and hash. |

### SUSPECTED (needs confirmation)

| ID | Location | Concern | Impact | Suggested check / fix |
|---|---|---|---|---|
| S-1 | `tools/batch2/vision.py:139-140` | describe_image and describe_video are tier 0 (no approval) but send workspace file contents to a remote API. | Data egress without approval. Conflicts with P4/P6/PO1 (network policy). | Raise them to tier 2 or 3, or gate them on policy. |
| S-2 | `tools/research.py:46` | `research_synthesize` is tier 1 and fetches up to 10 planner-chosen URLs. A URL query string is an exfiltration channel. | Prompt-injection exfiltration. | Domain allowlist from policy, or a higher tier for unattended runs. |
| S-3 | `infra/secrets.py:30-44` + bootstrap env 0644 | With no keyring backend under systemd, secrets fall back to `JARVIS_SECRET_*` env vars, most likely placed in the 0644 `/etc/jarvis/*.env`. | API keys readable by any local user. | A dedicated 0600/0640 secrets file or systemd `LoadCredential=`. |
| S-4 | `deploy/systemd/jarvis-platform.service:43` (`PrivateDevices=true`) vs voice, webcam and headed WhatsApp | The hardened unit denies audio and camera devices and has no DISPLAY. | The Tier-1/2 hardware features cannot work under the shipped unit. Not a safety bug, but the features and the deploy target contradict each other. | Decide: a laptop user-session agent for UI/voice and a system daemon for governed work. |
| S-5 | `capabilities/security_assistant.py:84-94` | `run_interpreter_trace` with `cwd=root` on a non-JARVIS repo cannot find `tools.interpreter_trace` and returns empty stdout. | A caller might read that as "clean". The docstring warns, but there is no guard. | Return or raise on a non-zero exit. |
| S-6 | `capabilities/cross_device_sync_server.py:8` default port 8765 = API `DEFAULT_PORT` (`api/server.py:18`) | Port collision if both run. | Low (the capability is deprecated). | Remove with the deprecated modules. |
| S-7 | `tools/batch2/vision.py:13` `DEFAULT_MODEL = "claude-sonnet-5-5"` | The model id was not verified against the provider. | Vision fails at runtime if the id is invalid. | Make it configurable and verify. |

### UNVERIFIED

- That any batch2 backend works on real hardware or services: faster-whisper, pyttsx3, HA REST, live WhatsApp Web, the Anthropic vision API, ntfy. All are tested with fakes or the sim only.
- That the WSL scripts, the systemd units, the installer or the Tauri app run at all. Every one of them states it has never been run.

---

## 6. Recommendations (Night-Shift-first, vision §7.1/§7.3)

Night Shift needs L1-L6: a daemon, a protected repo copy, a container sandbox, BudgetGuard, KillSwitch and a Morning Report. **No capabilities/ module and none of the batch2 features is on that critical path.** §7.3 explicitly defers voice, smart-home, messaging, the full assistant and multi-device.

| Module / feature | Recommendation | Reason |
|---|---|---|
| `capabilities/research.py` | **KEEP** (library) | The SSRF/pinning primitive behind the platform research tool. Useful for NS "dependency review". |
| `capabilities/documents.py` | **KEEP** (library) | Stdlib PDF fallback, a possible Morning Report export. Fix D-10. |
| `capabilities/security_assistant.py` | **KEEP** (patterns) | Reused by `security_scan`. NS "repo review" use-case. Fix S-5. |
| `capabilities/local_dispatcher.py` | **FREEZE** | Its containment helpers are reference material for NS L2. Do not extend `run_python`: the Night Shift executor must be the container sandbox, not this. Fix D-6 or leave it frozen. |
| `capabilities/demo_harness.py`, `memory_documents_integration_harness.py` | **FREEZE** (dev only) | Demos. Keep their tests as regression coverage of the gates. |
| `capabilities/reflection.py` | **FREEZE** and label "synthetic scenario" | Plumbing proof only. Superseded by `jarvis_platform/reflection`. |
| `capabilities/product_memory.py` | **FREEZE**, then remove | Superseded by `jarvis_platform/memory`. Only LocalDispatcher uses it. |
| `capabilities/messaging_whatsapp.py` | **FREEZE** | The probe is reused by the platform. Messaging is deferred (§7.3). |
| `capabilities/voice.py`, `scheduling.py`, `scheduling_demo.py`, `cross_device_sync*.py`, `image_understanding.py`, `video_understanding.py`, `smart_home.py` | **DEPRECATE now (merge decision 8), REMOVE later** | Duplicated by batch2. Scheduling never fires. They pull Pillow/opencv into the LocalDispatcher import. |
| `capabilities/deployment.py` | **REMOVE** (or freeze) | A toy health server. Not a deployment capability. |
| Platform voice, vision, smart-home, WhatsApp, sync, phone sync, ambient | **DEFER** (code stays, off by default) | §7.3 deferred. For Night Shift, **remove their scopes from the daemon principal** (`tools/dispatcher.py:19-26`) or run the Night Shift daemon with a minimal principal (`fs.read`, `fs.workspace.write`, `code.check`, `proc.spawn` in the sandbox). That shrinks the planner's reachable surface. |
| Platform documents, scheduling | **KEEP**, low priority | Scheduling is the only fully wired Tier-2 feature. Documents could export the Morning Report. |
| Platform research tool / agents | **KEEP the tool** (fix D-8, S-2); **REMOVE or FIX the agents** (D-7) | |
| Executive chat | **DEFER** the LLM answerer to PH2. Until then make the stub reply honest (D-3). | |
| `deploy/compose/*`, compose unit | **DEFER/REMOVE from the laptop path** | Unused by the daemon. Adds Docker and five services. |
| `deploy/installer/*`, `apps/desktop` | **DEFER** until the backend can be packaged | A UI-only installer is misleading for the S4 "install" goal. |
| `deploy/wsl/*` + `jarvis-platform.service` | **KEEP and PRIORITISE** | The likeliest laptop path for Night Shift L1. Merge `fix/p4-wsl-deploy`, add a runbook stage, pin requirements, add a container runtime (podman or docker rootless inside WSL) for L3. |

---

## 7. Runtime checks the lead can run safely offline

Run these from `D:\jarvis-work\audit-1211\merge8\01-CORE-ENGINE`. They make no network, mic or camera calls and change no OS state. The default addopts already exclude `live` tests.

1. **D-1 confirmation (expected to FAIL on the merge):** `python -m pytest -q tests/test_deploy_runbook_sync.py`. Repeat in `D:\jarvis-work\p4\integrate\01-CORE-ENGINE`, where it is expected to pass.
2. **Hermetic capability tests:** `python -m pytest -q capabilities/tests/test_documents.py capabilities/tests/test_product_memory.py capabilities/tests/test_security_assistant.py capabilities/tests/test_reflection.py`. These need no extra packages except what core needs. Note that test_reflection runs real MissionRunner missions in a temp directory.
3. **Fake-backed platform tool tests:** `python -m pytest -q tests/platform/tools2 tests/platform/ambient tests/platform/api/test_lan_bind_refused_p7.py`.
4. **D-6 import check, in a venv without Pillow:** `python -c "import capabilities.local_dispatcher"`. ImportError is expected. Skip this if Pillow is installed globally.
5. **D-3 stub check, static:** `python -c "from jarvis_platform.executive.agent import heuristic_classifier as h; print(h('hello there', []))"`. A classification of "answer" means the production reply is the persona greeting. Read only, no daemon.
6. **CLI config refusal:** `python -m jarvis_platform once` with `JARVIS_PLANNER_PROVIDER` unset. It should print the config error and exit 78 without building a Runtime (`__main__.py:202-205`). Run it in a throwaway shell. It does not start the daemon.
7. **Installer prerequisite check (no build, no network):** `powershell -File D:\jarvis-work\audit-1211\merge8\deploy\installer\build-installer.ps1 -CheckOnly`. Expect REFUSED with the list of missing items.

Do NOT run these, because they touch the network, OS scheduler, browser or audio:
- anything with `-m live`
- `capabilities/tests/test_scheduling.py` live cases (schtasks)
- `test_smart_home` (multicast)
- `test_voice` live (System.Speech)
- WhatsApp probe tests
- `deploy/wsl/*` and `setup-wsl.ps1` without `-CheckOnly`
- the compose scripts
- `python -m capabilities.demo_harness` (it runs `schtasks` and a real web fetch)

---
End of report (agent 3).
