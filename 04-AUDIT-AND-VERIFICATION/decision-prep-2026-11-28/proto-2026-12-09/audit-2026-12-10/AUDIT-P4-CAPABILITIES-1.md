# AUDIT P4-CAPABILITIES-1 (tools/ top level) - 2026-12-10

Auditor: Claude (independent, read-only). Code: worktree D:\jarvis-work\audit\wt-platform, detached at c888993 (origin/bundle/platform, PR #84).
Scope: 01-CORE-ENGINE\jarvis_platform\tools\*.py (top level only; tools\batch2 belongs to another auditor). Paths below are relative to 01-CORE-ENGINE\ unless stated.
Exit criterion: "each capability completes a real task."
All findings are CANDIDATE issues. Nothing is registered.

## 1. Honest verdict

The top-level tool modules are real code, not hallucinated stubs. They perform real actions: real subprocesses (no shell), real file writes, real HTTP through an SSRF-guarded fetcher, and real SQLite reads. I ran code_run, app_scaffold, app_test, app_run (served HTTP and got the page back), doc_pdf (a valid %PDF-1.4 file), security_scan (found planted secrets), and deploy_local for real on this laptop. All of them did their job.

But "each capability completes a real task" is NOT met as the production daemon is wired:
- **Autonomous projects** (project_run) always refuses in production, because nothing calls `projects.configure()`.
- **Code loop** (code_fix_loop) has no fixer in production. It runs the code once and stops, so there is no fix loop.
- **Research** has no LLM in production. The "synthesis" is excerpts joined together.
- **App builder's** LLM file-writing tool (app_write_files) is not in the production dispatcher. That leaves only a fixed hello-world template.
- **Computer control** is only an allowlisted terminal. There is no GUI control anywhere.

Model-authored code runs with no sandbox. I confirmed that code_run can read and write files outside the workspace and can open sockets. Worse, the tier-2 `terminal_exec` tool lets `python -m pip install <anything>` and `python -m pytest` through. I confirmed for real that this runs workspace code with the daemon's full environment (a secret env var leaked) and writes outside the workspace. That bypasses the tier-3 human-approval gate that code_run and pip install are meant to sit behind.

The kernel gates are used, but more thinly than the docs suggest:
- Every tool runs only via MissionRunner -> ToolDispatcher. Tier = max(declared, tool floor) is consistent.
- ScopeGuard never sees tool write paths. MissionRunner checks only `step["write_paths"]`, and no tool sets it.
- None of the 19 platform actions has a kernel-recorded tier. Every tier is self-declared by the platform.

The tests are mostly meaningful for validation and containment. But subprocess and launch paths for app_test, app_run, terminal and deploy_ssh are tested only with fake runners, and nothing tests the MissionRunner end-to-end path in tools1.

## 2. Feature map (16 promised Tier-1 features)

| # | Feature | platform tools\ (top level) | platform tools\batch2 | older capabilities\ | Other |
|---|---|---|---|---|---|
| 1 | Voice | - | batch2\voice.py | capabilities\voice.py | - |
| 2 | App builder | tools\app_builder.py (app_scaffold t1, app_test t3, app_run t3) | - | - | tier3\build\tools.py (app_write_files t2, NOT in production dispatcher), tier3\build\agents.py |
| 3 | Code loop | tools\code.py (code_write t1, code_run t3, code_fix_loop t3) | - | - | - |
| 4 | Autonomous projects | tools\projects.py (project_run t2) | - | - | jarvis_platform\mission (MissionEngine) |
| 5 | WhatsApp | - | batch2\whatsapp.py | capabilities\messaging_whatsapp.py | sim\services.py (Playwright stand-in) |
| 6 | Computer control | tools\terminal.py (terminal_read t1 / exec t2 / admin t3), terminal only | - | capabilities\local_dispatcher.py, demo_harness.py (#5 "terminal/computer control") | No GUI/mouse/keyboard/screenshot control anywhere (grep for pyautogui/xdotool/screenshot/mouse in jarvis_platform and capabilities found none) |
| 7 | Research | tools\research.py (research_synthesize t1) | - | capabilities\research.py (fetch_and_extract, SSRF guard) | agents ResearchAgent (BRAIN-BUILD-NOTES) |
| 8 | Deployment | tools\deploy.py (deploy_local t3, deploy_ssh t3) | - | capabilities\deployment.py | deploy\ (infra, not a tool) |
| 9 | Memory | tools\memory_recall.py (memory_recall t0) | - | capabilities\product_memory.py | jarvis_platform\memory (SQLiteMemory) |
| 10 | Scheduling (F-130) | - | batch2\scheduling.py | capabilities\scheduling.py, scheduling_demo.py | wired in __main__.py:64-66 |
| 11 | Documents | tools\documents.py (doc_pdf/pptx/xlsx t1) | - | capabilities\documents.py (stdlib PDF fallback) | - |
| 12 | Vision | - | batch2\vision.py | capabilities\image_understanding.py, video_understanding.py | - |
| 13 | Smart home (HA + real device) | - | batch2\smarthome.py | capabilities\smart_home.py | - |
| 14 | Phone sync (F-010/F-092) | - | batch2\sync.py | capabilities\cross_device_sync.py, cross_device_sync_server.py | - |
| 15 | Security assistant | tools\security.py (security_scan t1) | - | capabilities\security_assistant.py (scanner used by the tool) | - |
| 16 | Self-improvement | - | batch2\self_improve.py | capabilities\reflection.py | jarvis_platform\reflection, tier3\ops learning.* |

## 3. Verdict table (top-level tools\ components)

| Component / criterion | Verdict | Evidence |
|---|---|---|
| ToolDispatcher (dispatcher.py) | REAL | dispatcher.py:42-82. Discovery, duplicate refusal and tier-floor refusal are tested (test_tools1_p4.py:13-46). Wired as production default (__main__.py:17-21,54). |
| Kernel tier floor for platform tools | PARTIAL (in effect absent) | RegistryEntry floors on core.tool_registry, but `known_risk_tier()` returns None for all 19 tools\ / build actions (my run). Tiers are entirely self-declared in each TOOLS list. |
| Gate path (MissionRunner -> dispatcher) | REAL but thin | Effective tier = declared or 3 (mission_runner.py:1804-1809), and the dispatcher refuses declared < floor (dispatcher.py:71-73). ScopeGuard only checks `step["write_paths"]` (mission_runner.py write_paths_of), and no tool declares one. Not tested end to end in tools1 (BUILD-NOTES.md:6 admits it). |
| research_synthesize | PARTIAL | A real fetch goes through capabilities.research (SSRF guard confirmed: loopback refused). Production has no summarizer: `_default_summarize` just joins excerpts (research.py:23-24). Real internet fetch is UNVERIFIABLE-HERE (no network permitted). Tests use fake fetchers only. |
| doc_pdf | REAL | My run: engine=capabilities fallback, file starts %PDF-1.4, 659 bytes. reportlab path UNVERIFIABLE-HERE (not installed). |
| doc_pptx / doc_xlsx | UNVERIFIABLE-HERE | Real library calls (documents.py:42-73), but python-pptx/openpyxl are not installed. The test skips (test_tools1_p4.py:80). Listed in jarvis_platform\requirements.txt. |
| code_write | REAL (misnamed) | Only an ast.parse syntax check. It writes nothing (code.py:49-55). |
| code_run | REAL, NOT SANDBOXED | My real run: env secret stripped (ENV None), but it READ a file outside the workspace, opened a socket and WROTE a file outside the workspace. Windows has no resource limits. Docstring admits "not a full sandbox" (code.py:3-7, _common.py:92-96). Tier 3. |
| code_fix_loop | PARTIAL (no fixer in production) | The loop logic is real (code.py:62-74). The fixer is injected only in tests and sim (sim\harness.py:216). Production never configures it, so it runs once and returns history length 1 (my run). |
| project_run | STUB in production / SIMULATED-ONLY | Refuses unless configure(engine_factory) was called (projects.py:18-19). Nothing in production calls it (grep: only sim\harness.py:218 and tests). Test uses a fake engine. |
| terminal_read / exec / admin | REAL, with a tier bypass | Real subprocess, no shell, metacharacter and path checks (terminal.py:47-63). BUT tier-2 exec admits `python -m pip ...` and `python -m pytest` (terminal.py:58), which run arbitrary code (see issues 1 and 2). Tests use a fake runner only. |
| deploy_local | REAL | Real copytree inside the root (deploy.py:22-37). Tested for real (test_tools1_p4.py:139-142). |
| deploy_ssh | UNVERIFIABLE-HERE | Builds a real scp argv (deploy.py:40-49). Tested only with a fake runner; needs an SSH target. |
| memory_recall | REAL | Real SQLiteMemory search (memory_recall.py:24-33). Test puts and gets on a real :memory: DB. |
| security_scan | PARTIAL | Real scan: found AKIA key + password (my run). But it MISSED `GITHUB_TOKEN="ghp_..."` (regex `\btoken\b` fails after `_`), and scanning a single FILE path returns count 0 even when the file holds secrets (my run). Secrets-only; no interpreter_trace. The test only asserts ok on a clean file (test_tools1_p4.py:174-186). |
| app_scaffold | REAL (template only) | Writes a fixed hello-world http.server app (app_builder.py:19-58). Verified by my run. |
| app_test | REAL (best-effort isolation) | My run: real pytest on a scratch copy, 1 passed. The unit tests use a fake runner (test_containment_all_p7.py:152). |
| app_run | REAL, not isolated | My run: Popen served `<h1>probeapp</h1>` on 127.0.0.1. Full daemon env, no limits, pid never tracked (app_builder.py:79-91). |
| app_write_files tier 2 + one folder | REAL in code, NOT REACHABLE in production | tier3\build\tools.py:79 tier 2; containment at :49-70 using one shared root (`_common.configure_workspace_root`). Not in `production_dispatcher()` (__main__.py:21; my run: `app_write_files_in_prod: false`). Only `build_dispatcher()` and the sim include it. |
| Exit criterion "each capability completes a real task" (top-level tools) | PARTIAL | Real tasks: documents (pdf), code_run, app scaffold/test/run, deploy_local, memory_recall, security_scan (with gaps), terminal. Not a real task in production: project_run, code_fix_loop (no fixer), research synthesis (no LLM), computer control (terminal only), LLM app building (write tool unwired). |

## 4. Candidate issues

1. **High - tier-2 `terminal_exec` allows `python -m pip install <pkg>`, a tier-3 bypass with arbitrary code and network.** terminal.py:19,58. The check is `argv[2] not in ("pytest", "pip")`, so `python -m pip install X` passes. The error text says "python -m only for pytest". Bare `pip install` is tier 3 (terminal.py:23), but this spelling is tier 2. It runs with the daemon's full inherited env (`run_cmd` gets no `env`; my run: `env_passed: null`). Confirmed with a fake runner: `{"accepted": true, "argv": ["python","-m","pip","install","some-package"]}`. Nothing was installed.
2. **High - tier-2 `terminal_exec` `python -m pytest` runs workspace code unisolated.** terminal.py:19,58-63. pytest imports conftest.py and test files from the workspace with the full daemon env and no limits. This is the very thing app_test (tier 3, isolated) and code_run (tier 3) are gated against. Confirmed for REAL: a conftest.py in the workspace read `JARVIS_FAKE_API_KEY` and wrote `sk-should-not-leak` to D:\jarvis-work\audit\tmp-p4cap1\probe\outside\conftest_ran.txt, outside the workspace. Combined with tier-2 app_write_files (writes .py files into the workspace; build dispatcher), tier-2 steps alone reach arbitrary code execution. Also `git commit` (tier 2) runs repo hooks, and `git diff` honors a workspace `.git/config` `diff.external` (by inspection, not run).
3. **High - code_run / code_fix_loop / app_run have no sandbox.** _common.py:92-166, code.py:30-39, app_builder.py:79-91. Confirmed for REAL: code_run read a file outside the workspace, created a socket and wrote outside the workspace (`code_run_wrote_outside: true`). Windows applies no limits at all (_common.py:121). app_run gets neither isolated_env nor limits, and the process is never tracked or stopped. Mitigation is only the tier-3 approval gate, which issue 2 sidesteps.
4. **Medium - ScopeGuard never checks tool writes.** mission_runner.py `write_paths_of` reads only `step["write_paths"]`. No tool (doc_*, app_scaffold, deploy_local, app_write_files) declares or derives write paths. Write protection for these tools rests only on the platform's own `_common.contained()` (workspace containment), not on the kernel gate. The CLAUDE.md "five gates" story implies more. Confirmed by code reading.
5. **Medium - no kernel-recorded tiers for any platform tool.** I ran `known_risk_tier()` on all 19 tools\ / build actions: all None. The RegistryEntry "tier floor from core/tool_registry" (BUILD-NOTES.md:2) therefore never constrains these tools. Every tier is self-declared in each module's TOOLS list.
6. **Medium - project_run never works in production.** projects.py:18-19. `projects.configure()` is called only in sim\harness.py:218 and tests. `build_daemon` (__main__.py:38-74) never configures it. "Autonomous projects" = refusal in production. SIMULATED-ONLY. If it were configured, a mission could contain project_run, which synchronously runs another mission (projects.py:20-23), with no recursion bound.
7. **Medium - code_fix_loop has no fixer in production.** code.py:20,71. Only tests and sim (sim\harness.py:216, a hard-coded `print(6*7)` fixer) inject one. My run with production state: one iteration, then stop. The "fix loop" capability is absent in production.
8. **Medium - research "synthesis" is not synthesis.** research.py:23-24,41. With no summarizer configured (production), the output is bullet excerpts joined together, despite the description "synthesize an answer with citations" (research.py:47).
9. **Medium - app_write_files is not in the production dispatcher.** __main__.py:21 vs tier3\build\tools.py:84-86. My run: absent from production actions. Its tier 2 and one-folder containment are confirmed in code (tier3\build\tools.py:49-70,79), and tested in tier3build and tools1 (test_containment_all_p7.py:327-332). Production app building therefore yields only the fixed template. The owner decision on tier 2 is still marked pending (INTEGRATION-P7.md:80).
10. **Medium - security_scan false negatives.** capabilities\security_assistant.py:30-40,56-58 via tools\security.py:56-59.
    - (a) Scanning a single file returns `count: 0`, because os.walk on a file yields nothing. My run on cfg.py, which holds 3 secrets, gave `{'ok': True, 'count': 0}`. A "clean" report is wrong.
    - (b) `GITHUB_TOKEN="ghp_..."` was missed: `\b(token)\b` does not match after `_`. My run found 2 of 3 planted secrets.
    - The test asserts only `ok` on a secret-free file (test_tools1_p4.py:178).
11. **Low - shared temp default workspace.** _common.py:41. If JARVIS_WORKSPACE is unset, the root is `<tmp>/jarvis_ws`. On Linux that is world-writable /tmp: another local user could pre-create it, or make it a symlink to their own directory, and supply content later run by app_test/app_run. The systemd unit sets no JARVIS_WORKSPACE itself; it depends on /etc/jarvis/jarvis.env (deploy\systemd\jarvis-platform.service:12).
12. **Low - parameter validation crashes with non-ToolError exceptions.**
    - terminal timeout `"5"` gives TypeError (terminal.py:62), and a negative timeout is not rejected.
    - code_fix_loop `max_iterations="abc"` gives ValueError (code.py:64). A negative value silently returns ok False without running.
    - memory_recall `limit` is int() of an unchecked value (memory_recall.py:31).
    - Confirmed by my run.
13. **Low - terminal allowlist assumes `python`/`pip`/`ls`/`cat` on PATH.** Ubuntu 24.04 ships `python3` and has no `python` unless python-is-python3 is installed. On Windows, `echo` is not an executable (my run: FileNotFoundError). Not exercised for real by any test (fake runner only, test_tools1_p4.py:120-136).
14. **Low - memory_recall default DB path.** memory_recall.py:21 uses `JARVIS_DATA` or "." (cwd), while build_daemon uses `rt.data` (__main__.py:53,56). These can diverge if the env var is unset. It also opens a fresh SQLiteMemory per call.
15. **Low - tests that only show the call path, not behaviour.** app_run, app_test, terminal and deploy_ssh tests in tools1 use fake runners (test_tools1_p4.py:122,144,196; test_containment_all_p7.py:75-77). The real subprocess paths are not tested there (I exercised app_test/app_run/code_run/terminal for real myself). Two symlink tests skip on Windows (test_containment_all_p7.py:55). The containment claims for symlinks are therefore unverified on this host.
16. **Low - code_write is misnamed.** code.py:49-55, 78-79. The action named "write" writes nothing. A planner may assume a file exists afterwards.

Docs vs code: BUILD-NOTES.md:5 says "Wiring (not done; `__main__.py` untouched)". This is stale: __main__.py:17-21 now wires ToolDispatcher by default. BUILD-NOTES.md:6 honestly states the no-sandbox and untested-gate-path gaps. VERIFY-FIXES-P7.md:22-27 is accurate on app_write_files tier/containment, but does not say it is absent from the production dispatcher.

No secrets in files, shell=True, eval/exec, or unsafe deserialization were found in the top-level tools\ modules. deploy_ssh validates host/path with anchored regexes and uses no shell.

## 5. Commands run (real output)

- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-p4cap1 tests\platform\tools1 -rs` (from 01-CORE-ENGINE): **41 passed, 3 skipped** (2 file-symlink not permitted on this host, 1 openpyxl missing), 1.17s.
- `python -c "import reportlab"` / `"import pptx"`: ModuleNotFoundError (both absent).
- Real probe script C:\Users\DELL\AppData\Local\Temp\claude\s\664474459288\scratchpad\probe_p4cap1.py (workspace pinned to D:\jarvis-work\audit\tmp-p4cap1\probe\ws). Results:
  - code_run: rc 0, `ENV None`, `READ TOPSECRET-OUTSIDE-WORKSPACE`, `SOCKET_OK`, wrote outside = true
  - code_fix_loop (no fixer): ok false, history 1. max_iterations=-1 gave history []. max_iterations="abc" gave ValueError.
  - app_scaffold: ok, 2 files. app_test: real pytest rc 0 "1 passed". app_run: pid served `<h1>probeapp</h1><p>probe</p>`, then killed.
  - doc_pdf: engine capabilities, header %PDF-1.4, 659 bytes.
  - security_scan on dir: 2 findings (aws_access_key, generic_assigned_secret), ghp_ token missed. On the single file: count 0.
  - terminal_exec `python -m pip install some-package` (fake runner): accepted, env None (inherits full env).
  - research default fetch to 127.0.0.1: refused by the SSRF guard (ok false).
  - Production dispatcher: 53 actions. app_write_files absent. A step with no risk_tier reaches the tool (dispatcher does not refuse; MissionRunner treats it as tier 3).
- Real tier-2 pytest probe (PYTHONPATH pointed at the venv site-packages so the child python could import pytest): rc 5 (no tests). conftest.py ran and wrote `sk-should-not-leak` to ...\probe\outside\conftest_ran.txt.
- `known_risk_tier()` for 19 actions: all None.
- Nothing was written inside the worktree (PYTHONDONTWRITEBYTECODE=1 set for probes). No VM, network, pip or Codex used.
