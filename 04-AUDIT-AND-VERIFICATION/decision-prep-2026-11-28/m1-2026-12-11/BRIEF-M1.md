# SHARED BRIEF — Roadmap M0 + M1 build (Owner Decisions 39–42, 2026-12-10)

Read first:
- `C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\audit-2026-12-11\ROADMAP-TO-VISION-2026-12-11.md` (your WP section).
- `FINDINGS-AUD-1211.md` in the same folder (the AUD IDs your WP fixes).
- Owner decisions 39–42 at the end of `C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md`.
- Root `CLAUDE.md` of the repo.

All code paths below are relative to `01-CORE-ENGINE/` in your worktree.

## Hard rules
1. Work ONLY in your own worktree (path given in your prompt). Commit ONLY on your own branch.
   - Never touch master or any other branch or worktree.
   - Never push, merge, rebase or force-anything.
   - Never run `git checkout -- .`, `git reset --hard` or `git stash` without first checking `git status`.
2. Use the PowerShell tool only, never Bash. Never pipe strings into git, ssh or python. For commit messages, write them to a file and use `git commit -F <file>`.
3. No Codex. No network. No pip install. Stdlib only in the kernel (`core/`, `security/`, `infrastructure/`). The platform may use what is already in its requirements.
4. **RAM is tight (about 2–3 GB free; 10 agents run at once).**
   - Run ONLY the targeted test files you touch or add: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\<your-wp> <files>`.
   - Never run the full suite; the lead does that at integration.
   - Set `$env:TMP` and `$env:TEMP` to `D:\jarvis-work\m1\pt\<your-wp>`.
5. Only WP-00a may use the Linux clone runner (`D:\jarvis-work\scripts\Invoke-CloneTests-UserSite.ps1`, one run at a time, `-Memory 2048`, unique label). Never touch the jarvis-gateb2 or jarvis-cleanbase VMs directly.
6. Safety first (vision principle):
   - Never weaken a gate, the fail-closed behaviour or "absence is not consent".
   - No bypass flags.
   - No production use of TEST-ONLY waivers.
   - Do not craft sandbox escapes. Containment work is defensive: allowlist review plus regression tests.
   - Label honestly: the app-level guard is "best-effort, not a boundary"; the container is "sandbox-enforced (tested config)"; never claim "OS-enforced" without evidence.
7. Protected/governance files (`core/*`, `security/*`, `infrastructure/*`, gate code): change only what your WP needs, minimal and well tested. Your commit message must cite the Decision number (39, plus 41 for test-run policy) and the AUD IDs.
8. **Shared hot files: keep edits small and confined to clearly marked hook points.** The lead merges all branches and resolves conflicts. Ownership:
   - `jarvis_platform/__main__.py`:
     - CLI verbs: owned by WP-02. Others add NO new verbs (expose a `main(argv)` in your own module instead, e.g. `python -m jarvis_platform.report`).
     - `build_daemon()`: WP-05, WP-06 and WP-04 may each add ONE clearly commented wiring block.
   - `jarvis_platform/mission/engine.py`: WP-07 owns step-record changes. WP-05 and WP-06 add ONE hook call each (halt watcher / budget check) at step boundaries.
   - `jarvis_platform/tools/_common.py` `run_cmd`: WP-04 owns the sandbox routing hook. WP-05 owns process registration. WP-03 owns workspace resolution. Each change is one small function call into your own new module.
   - `jarvis_platform/daemon/queue.py` schema: owned by WP-02.
   - `api/server.py`: task routes = WP-02; halt/autonomy 500 fixes = WP-00c.
9. Every new behaviour gets tests. Every WP's acceptance test from the roadmap must exist as an automated test, or a test marked `@pytest.mark.requires_docker` / `requires_linux_host` that skips cleanly when the prerequisite is absent, with a one-line reason.
10. When done:
    - Commit (one or a few commits).
    - Write `D:\jarvis-work\m1\RESULT-<your-wp>.md` covering: branch, commit SHAs, files changed, tests run (exact command, pass/fail counts), the acceptance-test status, anything not done and why, and the risks.
    - Final message: 10 lines max plus that path.
11. Watch your context; if it runs low, commit what is green, write the RESULT file marked PARTIAL, and stop.

## Interface contracts (implement your side exactly; code against the others' side even if they don't exist yet in your worktree: guard with try/except ImportError and a clear fallback)

**Sandbox (owner: WP-04)**: `jarvis_platform/sandbox/__init__.py`
```python
@dataclass(frozen=True)
class SandboxResult: ok: bool; returncode: int; stdout: str; stderr: str; timed_out: bool; sandboxed: bool; label: str
class SandboxRunner(Protocol):
    def run(self, argv: list[str], *, workdir: str, timeout_s: float, network: bool = False,
            env: dict | None = None, task_id: str | None = None) -> SandboxResult: ...
    def stop_task(self, task_id: str) -> int: ...   # kill every container of that task; returns count
def get_runner() -> SandboxRunner | None   # DockerRunner when docker/podman is usable, else None (never a fake)
SANDBOX_LABEL = "sandbox-enforced (tested config)"
```

**Task workspace (owner: WP-03)**: `jarvis_platform/workspace/isolation.py`
```python
@dataclass(frozen=True)
class TaskWorkspace: task_id: str; path: str; branch: str; base_commit: str; original_repo: str
def prepare_task_worktree(repo_path: str, task_id: str, root: str) -> TaskWorkspace   # branch jarvis/night/<task_id>
def capture_diff(ws: TaskWorkspace) -> dict   # {"stat": str, "patch_path": str, "head": str}
def release(ws: TaskWorkspace) -> None
def hardened_git_args() -> list[str]   # -c core.hooksPath=<empty dir> -c core.fsmonitor= -c core.pager=cat ...
def original_fingerprint(repo_path: str) -> dict   # HEAD, index hash, worktree file hashes (for AC3 tests)
```

**Budget (owner: WP-06)**: `jarvis_platform/budget/guard.py`
```python
@dataclass(frozen=True)
class Budget: wall_clock_s: float; max_retries: int; max_steps: int; max_tokens: int; max_cost_usd: float
class BudgetExceeded(Exception): limit: str
class BudgetGuard:   # durable (SQLite in JARVIS_DATA), external to the model
    def start(self, task_id: str, budget: Budget) -> None
    def check(self, task_id: str, kind: str) -> None      # kind in {"step","retry","model_call"}; raises BudgetExceeded
    def record_usage(self, task_id: str, provider: str, model: str, input_tokens: int, output_tokens: int, cost_usd: float | None) -> None
    def usage(self, task_id: str) -> dict
def default_budget() -> Budget
```

**Process registry + halt watcher (owner: WP-05)**: `jarvis_platform/daemon/procs.py`
```python
def register(task_id: str, *, pid: int | None = None, container_task: bool = False) -> None
def kill_task(task_id: str) -> int     # kills process trees (Job Object / killpg) and calls sandbox stop_task
def kill_all() -> int
class HaltWatcher:   # thread polling kill_switch.status() every <= 1 s; on halt -> kill_all() + audit row
    def __init__(self, rt, interval_s: float = 1.0): ...
    def start(self) -> None; def stop(self) -> None
```

**Evidence + report (owner: WP-07/08)**:
- `mission_steps` gains `correlation_id, returncode, stdout_tail, stderr_tail, evidence_json` (migration-safe).
- `jarvis_platform/evidence/store.py`: `record_step_evidence(...)`, `task_evidence(task_id) -> dict`.
- `jarvis_platform/report/morning.py`: `render(task_id) -> str` (Markdown, VERIFIED vs MODEL-EXPLAINED) and `verify(task_id) -> list[str]` (mismatches).
- Entry point: `python -m jarvis_platform.report <task_id>`.

**Task intake (owner: WP-02)**:
- The queue row gains `repo TEXT, budget_json TEXT, actor TEXT`.
- `python -m jarvis_platform submit "<goal>" --repo <path> [--max-minutes N --max-cost X]` / `list` / `cancel <id>` / `report <id>` (calls `jarvis_platform.report.morning.render` if importable, else a clear message).
- API: POST `/api/tasks`, GET `/api/tasks`, GET `/api/tasks/<id>`, POST `/api/tasks/<id>/cancel`, all token-protected and audited with actor.

**Sandboxed test-run class (owner: WP-09; Decision 41)**:
- `core/tool_registry.py` or a platform policy module defines `SANDBOXED_TEST_COMMANDS` (allowlist: `python -m pytest`, `pytest`, `npm test`, `npm run test`, `go test`, `cargo test`) and a function `is_sandboxed_test_run(step, sandbox_result_or_runner) -> bool`.
- A step qualifies ONLY when its argv matches the allowlist exactly by prefix, the command executes through `get_runner()` (not None) with `network=False`, and the workdir is the task worktree.
- Such a step is pre-authorized at APPROVE_TO_ACT and above. Everything else in tier 3 is unchanged ("absence is not consent").
- Required test: the same argv with no sandbox runner available is DENIED.
