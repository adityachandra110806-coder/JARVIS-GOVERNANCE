# COUNCIL-claudemd-m1fix-r1 — Ruling

Verified by read-only code inspection at `4c1ad15` against the earlier host-fix ruling. Line numbers refer to `CLAUDE.md` at that commit. Each block is the complete replacement for the numbered line. I changed no files and ran no tests. A working-tree modification to `deploy/nightshift/run-acceptance.sh` appeared during the review. The rulings below use the committed version. [Council sheet](D:/jarvis-work/council/COUNCIL-claudemd-m1fix-r1-SHEET.md) · [Independent review](D:/jarvis-work/m1/REVIEW-M1-fixes.md) · [Earlier Council ruling](D:/jarvis-work/council/COUNCIL-m1-hostfix-r1-RULING.md)

### Line 72 — RULING: AMEND

Exit 2 applies to rendering. The platform verb can also return 78 when the data directory is missing. [Intake](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/daemon/intake.py:359)

```text
python -m jarvis_platform report <id> [--out FILE | --verify [--report FILE]]
                                         # exit 0 ok, 1 mismatch or failure (including unknown task), 2 render with no mission record, 64 usage or report file I/O error, 78 missing data directory
```

### Line 74 — RULING: APPROVE

The standalone verifier returns the documented codes for a match, mismatch, usage error, or failure to open or read the supplied report. [Report CLI](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/report/morning.py:924)

```text
                                         # exit 0 match, 1 MISMATCH (including a missing saved report), 64 usage (including --out with --verify) or unreadable --report file
```

### Line 148 — RULING: AMEND

The platform verb delegates after opening the queue and finding the task. Intake stores the requested budget, prints the ceiling note on stderr, and exposes it in `budget_notes`. The guard applies the ceiling when the task runs. [Intake](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/daemon/intake.py:407) · [Budget guard](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/budget/guard.py:157)

```markdown
- **Commands** (`jarvis_platform/daemon/intake.py`, see ‘Commands’). The CLI verbs are `submit`, `list`, `cancel` and `report`. General platform exit codes are 0 ok, 1 failed, 2 refused, 3 halted, 64 usage and 78 configuration. `report` uses exit 2 when rendering a task with no mission record, exit 1 for a verification mismatch, unknown task or other failure, and exit 78 if the data directory is missing. See Morning Report for its flags. `submit` prints the task id on its last stdout line, is refused while JARVIS is halted (exit 3), and changes nothing when the audit row cannot be written. If a valid submitted limit exceeds the configured ceiling, the guard clamps it when the task runs. `submit` prints a note on stderr and the API task view shows the note in `budget_notes`. `cancel` removes only a queued task. Use the halt to stop running work. The token-protected task API exposes `POST /api/tasks`, `GET /api/tasks`, `GET /api/tasks/<id>` and `POST /api/tasks/<id>/cancel`. Successful submits and cancels require an audit row with actor `api`. Repository-policy refusals attempt a denial audit row. GET requests, submits refused because of HALT, and cancels refused because the task is unknown, running or otherwise ineligible at the initial state check are unaudited. A cancel that loses the race after the authorization row attempts a follow-up audit row.
```

### Line 149 — RULING: AMEND

`--report FILE` supplies input to verification. The explicit read and write error handlers catch `OSError`. The intake verb resolves both the data directory and audit database before delegating. [Report CLI](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/report/morning.py:904) · [Report delegation](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/daemon/intake.py:432)

```markdown
- **Morning Report** (`jarvis_platform/report/morning.py`). Run `python -m jarvis_platform.report <id> [--data-dir DIR] [--out FILE | --verify [--report FILE]]`. It reads the mission, queue and audit databases read-only. Every factual line is tagged `VERIFIED` (a rendering of a stored value) or `NOT RECORDED` (no record holds it). Text the model wrote is confined to a `MODEL-EXPLAINED` block. `--verify` re-derives the report and compares it with the saved copy or the file supplied with `--report FILE`. It exits 0 on a match and prints one `MISMATCH:` line per difference on exit 1. A missing saved copy is itself a mismatch when no `--report FILE` is supplied. Rendering exits 2 if there is no mission record. Combining `--out FILE` with `--verify`, an OS error reading `--report FILE` during verification, or an OS error writing `--out FILE` during rendering returns 64. The `python -m jarvis_platform report <id>` verb takes the same report options except `--data-dir`. It uses `JARVIS_DATA` (default `${JARVIS_HOME:-/srv/jarvis}/data`) and the audit database path resolved by `core.bootstrap`. Secrets are pattern-redacted at write time and again at render time. Redaction is best-effort.
```

### Line 150 — RULING: AMEND

The POSIX file and environment approvals are combined. The file and its parent chain must pass the trust checks. `list` displays registry problems even if an environment entry still permits the requested path. [Registry trust checks](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/approved_repos.py:239) · [Registry CLI](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/approved_repos.py:509)

```markdown
- **Approved repositories.** Give JARVIS a dedicated clone at `/srv/jarvis-repos/<name>` and set `JARVIS_APPROVED_REPOS=/srv/jarvis-repos/<name>` in root-owned `/etc/jarvis/jarvis.env`. Run the approval check in `deploy/nightshift/OWNER-CHECKLIST.md` step 7 before submitting. Name the clone with `--repo`. The nightly script reads the same path from `NIGHTSHIFT_REPO` in root-owned `/etc/jarvis/nightshift.conf`. The registry approves exact resolved paths, and the deny list takes precedence, including for JARVIS’s own trees. Worktree preparation repeats the approval check and fails closed. Keep a separate copy of the repository. On POSIX the only other approval source is the operator-maintained `/etc/jarvis/approved_repos.json` (`{"repos": ["/abs/path"]}`). It must be a regular file owned by `root:root`, mode `0644`, with one hard link. The path must pass the checks for real, root-owned directories, group and daemon writability, and extended POSIX ACLs. The opened file's identity and metadata are checked again before reading. An unsafe or invalid registry file supplies zero approvals. Use `python -m jarvis_platform.workspace.approved_repos list` to see registry problems. POSIX ignores `<JARVIS_DATA>/approved_repos.json` and the `add` and `remove` commands refuse with exit 2. On Windows the data file remains the ADVISORY development registry. `python -m jarvis_platform.workspace.approved_repos check <path>` prints `approved: <resolved path>` on exit 0 or the refusal reason on exit 2.
```

### Line 151 — RULING: AMEND

The code checks HALT before capture, before release, and immediately before each Git launch. Registration lets the watcher stop in-flight Git. If HALT interrupts release after removal has begun, the worktree may already be gone. [Guarded Git](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/isolation.py:244) · [Scope close](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/isolation.py:760)

```markdown
- **Repository isolation** (`jarvis_platform/workspace/isolation.py`). The task works in a linked git worktree under `JARVIS_DATA/task_worktrees/` on a new branch `jarvis/night/<task id>`. Objects and that branch are written into the clone's `.git`. Its HEAD, index, working files, config and hooks must stay unchanged (checked by `original_fingerprint`, AC3). Inside a task, git is limited to status/log/diff/add/commit. `push` is refused at every tier. Scope close checks HALT before diff capture, before release and immediately before each git launch. Each launched git process is registered so the halt watcher can stop it. If HALT blocks or interrupts capture, the record says `not captured: system halted`. If capture finished first, the evidence is kept and a release blocked or interrupted by HALT is recorded as skipped or interrupted. Any remaining worktree is left for operator cleanup. After clearing HALT, run `git -C <repo> worktree remove --force <path>` for a remaining linked worktree, then `git -C <repo> worktree prune`.
```

### Line 152 — RULING: AMEND

The owner check refuses a mismatch against a recorded owner. An ownerless legacy row can adopt its first supplied owner and retain its existing budget. [Budget owner check](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/budget/guard.py:339) · [Queue owner wiring](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/budget/hook.py:76)

```markdown
- **Budgets** (`jarvis_platform/budget/guard.py`) are durable (SQLite in `JARVIS_DATA`) and enforced outside the model, which never sees the limits. The five limits are wall-clock minutes, retries, steps, tokens and cost in USD. Built-in defaults are 45 min / 2 retries / 50 steps / 100,000 tokens / $2.00 and can be set through `JARVIS_BUDGET_{MINUTES,RETRIES,STEPS,TOKENS,COST_USD}`. Each is clamped to a ceiling from `JARVIS_BUDGET_MAX_*` (built-in 480 min / 10 / 200 / 2,000,000 / $20.00). `submit --max-minutes/--max-cost/--max-steps` request per-task limits. The guard clamps valid overrides to the ceilings when it starts a new budget row. An existing row retains its limits and counters. For queued work, the budget owner is the queue row's `created_at`. A reused id with a different recorded owner fails closed before the mission runs. An ownerless legacy row adopts the supplied owner and retains its existing budget. A limit hit ends the task FAILED with `BUDGET_EXCEEDED:<limit>`. A guard error also ends it FAILED. Skipped steps count toward the step budget. Token and cost figures come from what the provider reports. Set a spend cap on the API key as well, because that cap holds even if JARVIS is wrong.
```

### Line 154 — RULING: AMEND

The tool requires both `status == "ROOTLESS"` and `ok is True` before launching a test container. Engine discovery and verification can run probes before that point. [Test-run gate](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/tools/sandbox_test.py:128) · [Rootless verification and cache](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/sandbox/__init__.py:175)

```markdown
- **Sandboxed test-run class** (Decision 41 and Council COUNCIL-m1-safety-r1 S2, `jarvis_platform/permissions/sandboxed_test_run.py`). The tier-1 `sandbox_test_run` action is pre-authorized at `APPROVE_TO_ACT` and above for an allowlisted argv prefix (`python -m pytest`, `pytest`, `npm test`, `npm run test`, `go test` or `cargo test`) through the no-network container runner in the bound task worktree. The action refuses when the runner is unavailable. Before starting a test container, it requires `jarvis_platform.sandbox.verify_runner_rootless` to return `status="ROOTLESS"` and `ok=True` for the endpoint that runner will use. `ADVISORY`, `UNVERIFIED`, `NO_ENGINE` and failed checks all refuse. A positive result is cached for the same runner and endpoint fingerprint for at most 300 seconds. Tier-3 steps still require a human approver. No approver is wired, so they are denied.
```

### Line 155 — RULING: AMEND

The startup diagnostic and the test-run gate call separate functions. The earlier Council’s preflight condition still applies. [Startup diagnostic](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/daemon/daemon.py:232) · [Separate platform gate](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/sandbox/__init__.py:149)

```markdown
- **Rootful engine = ADVISORY.** The container confines model-written code. A daemon account that can reach a rootful engine (through the `docker` group or a rootful socket) is root-equivalent on that host and could remove the root-owned HALT. Treat the kill switch and ScopeGuard as ADVISORY on such a host regardless of their ownership checks. The daemon reports engine enforcement at startup through `jarvis_platform.sandbox.engine_enforcement_report()`, which returns `ROOTLESS`, `ADVISORY`, `UNVERIFIED` (treated as rootful) or `NO_ENGINE`. The separate `verify_runner_rootless()` check gates tier-1 `sandbox_test_run`. Both operate at the platform layer and leave the kernel's `ENFORCED` and `ADVISORY` labels as reported by `core.bootstrap`. Kernel preflight still omits the engine check, so its labels can miss a rootful or unverifiable engine. Wiring the engine check and its label downgrades into preflight remains a deployment gate.
```

### Line 157 — RULING: AMEND

Startup container reaping is best-effort and filters on both labels. The standalone API runs a HALT watcher with the persistent ledger disabled. [Daemon startup](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/daemon/daemon.py:364) · [Container filters](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/sandbox/docker.py:487) · [Standalone API](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/api/server.py:900)

```markdown
- **Halt** (`jarvis_platform/daemon/procs.py`). The halt watcher polls at a one-second interval. On HALT it attempts to kill tracked process trees (Windows Job Objects or POSIX process groups) and tracked task containers, marks running queue items interrupted and attempts to write one audit row. It reads the switch and fails closed. If it cannot start, the daemon refuses to run. The queue-owning daemon configures the persistent process ledger in `JarvisDaemon.start()`. At startup it attempts to reap its leftover sandbox containers, filtering for both `jarvis.sandbox=1` and `jarvis.controller=daemon`. A standalone `api` runs its own halt watcher with the ledger disabled and performs no startup reaping. Process cleanup is best-effort. A POSIX child that leaves its process group can escape the watcher. After a daemon crash, systemd control-group cleanup or the next daemon start's ledger-based reaper can clean up surviving tracked groups. The POSIX halt-watcher tests ran in the Linux clone. Host and systemd validation remains pending.
```

### Line 159 — RULING: AMEND

The review missed this line. An attempt suffix also appears in the isolation patch and result filenames. Scope-close Git registers under the attempt id plus `.scope-close`. [Patch naming](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/isolation.py:435) · [Scope-close key and result](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/isolation.py:780)

```markdown
- **Task key.** For queued work, the shared key is the queue task id as a decimal string. For missions without a queue task, it is the mission id. The key links the worktree, budget, task-step processes and containers, step evidence and report. The container label is `jarvis.task=<task id>` for queued work. On a name collision, isolation adds an attempt suffix such as `-r2` to the worktree directory, branch, and isolation patch and result filenames. Scope-close git processes register under `<attempt id>.scope-close`. Mission records can also carry a separate mission id.
```

## DISSENT / RISKS

- The committed AC7 cross-check requires a live worktree for the reported branch. Normal scope close removes that worktree after capturing the diff, so AC7 fails for that completed-task path at `4c1ad15`. [AC7](D:/jarvis-work/m1/revfix/deploy/nightshift/run-acceptance.sh:126) · [Scope close](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/workspace/isolation.py:797)
- The review record contains no Linux execution evidence for the new POSIX registry trust tests or the documented repository-path test at this pin. Real rootless-engine and systemd validation also remain pending. [Independent review](D:/jarvis-work/m1/REVIEW-M1-fixes.md)
- Startup reaping assumes one queue-owning daemon per engine. The `daemon` controller label is shared across daemon starts, so two queue-owning daemons on the same engine would match each other’s sandbox containers. [Controller identity](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/sandbox/__init__.py:324) · [Reaper filters](D:/jarvis-work/m1/revfix/01-CORE-ENGINE/jarvis_platform/sandbox/docker.py:487)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).