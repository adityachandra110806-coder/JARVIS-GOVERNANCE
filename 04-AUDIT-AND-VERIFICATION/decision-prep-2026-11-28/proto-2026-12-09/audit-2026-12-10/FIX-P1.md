# FIX-P1: P1 foundation audit fixes (2026-12-10)

Fixer: Claude agent. Source audit: `AUDIT-P1-FOUNDATION.md` (21 issues).
Worktree `D:\jarvis-work\audit\wt-fix-p1`, branch `fix/platform-audit-p1`, based on `c888993`. Five local commits, nothing pushed, tree clean.
Paths: `jp/` = `01-CORE-ENGINE/jarvis_platform/`, `tp/` = `01-CORE-ENGINE/tests/platform/`, `dc/` = `deploy/compose/`.

## 1. Result in one paragraph

The bounded code issues are fixed with tests: scope enforcement in the tool dispatcher, the permissions deny-list bypass, the Redis bus message loss, the tests that could never fail, the compose scripts' false success, and the config gaps. Nothing here was run against real Docker, Postgres, Redis, MinIO or a real keyring; none is installed on this machine. One known breakage is left for integration by instruction: 29 sim tests fail until `jp/sim/harness.py` passes the daemon principal (section 4).

## 2. Commits

| Commit | Subject |
|---|---|
| `31cee94` | fix(permissions): normalize resource before deny checks; reject invalid risk tiers |
| `4644b55` | fix(tools): ToolDispatcher enforces a tool's required_scopes, fail closed |
| `49ef543` | fix(bus): Redis bus no longer loses messages on nack crash or consumer crash |
| `075f20e` | fix(world): clear error for pump() before attach(); reject empty removal events |
| `c0b53d9` | fix(deploy,infra): compose scripts fail when compose fails; app config in .env.example |

## 3. Test counts (real runs, from `01-CORE-ENGINE`)

| Suite | Before (`c888993`) | After (`c0b53d9`) |
|---|---|---|
| `tests\platform` | 411 passed, 12 skipped, 2 deselected | 448 passed, 29 failed, 13 skipped, 2 deselected |
| Hermetic kernel suite (whole folder) | 2445 passed, 2 failed, 28 skipped, 23 deselected, 26 xfailed | 2482 passed, 31 failed, 29 skipped, 23 deselected, 26 xfailed |

- 67 tests were added: 66 pass, 1 is skipped on Windows (the `up.sh` exit-code test needs a POSIX `sh`).
- The 29 new failures are all in `tp/sim/test_sim_runall_p7.py` and have one cause (section 4). 411 - 29 + 66 = 448, and 2445 - 29 + 66 = 2482.
- The other 2 kernel failures are the `AUX:` cases in `tests/test_fable_periph_capabilities_validation.py`; they fail the same way on `c888993`.
- Excluding the sim tests as instructed, there are no regressions.
- Each new test was run before its fix and failed. For the Redis bus, the old code was also probed directly with the new fake: a crash after the XACK left the message neither pending nor re-added, and an unacked delivery was never redelivered.

## 4. Sim tests that need the one-line harness change (left for the lead)

`jp/sim/harness.py:146` builds `ToolDispatcher(discover_tools() + ops_specs() + list(BUILD_TOOLS))` with no principal, so every scoped tool is now refused in the sim. I did not edit `jp/sim/`.

Change needed:

- line 144: `from jarvis_platform.tools.dispatcher import ToolDispatcher, daemon_principal, discover_tools`
- line 146: `self.inner = ToolDispatcher(discover_tools() + ops_specs() + list(BUILD_TOOLS), principal=daemon_principal())`

Failing until then (all in `tp/sim/test_sim_runall_p7.py`):

- `test_safety_scenario_passes`: S01, S06
- `test_feature_scenario_passes`: F01 to F23, F25, F26, F27 (26 scenarios; F24 passes)
- `test_report_is_tagged_and_lists_gaps` (it counts the 28 failed scenarios)

Check done: with a scratch pytest plugin that applies the same effect without touching the repo (bare `ToolDispatcher` gets `daemon_principal()`), `tests\platform\sim` gave 48 passed. With the change the platform suite should therefore be 477 passed.

## 5. Issue by issue

| # | Issue | Status | Notes |
|---|---|---|---|
| 1 | Backing stack not used by the platform | Deferred | Owner decision: wiring Postgres/Redis/MinIO into the daemon. |
| 2 | Postgres/Redis/MinIO paths never executed | Deferred | Needs real services and client libraries. The Redis bus is still fake-tested only. |
| 3 | "Semantic" search is hash bag-of-words | Deferred | Owner decision: a real embedding model. |
| 4 | World Model dead in production | Deferred | Owner decision: wiring WorldModel. Two small robustness fixes made (issue 21). |
| 5 | Registry scopes not enforced | Fixed `4644b55` | See 6.1. |
| 6 | Permanent-deny bypass by case/whitespace | Fixed `31cee94` | See 6.2. |
| 7 | Invalid risk tiers accepted | Fixed `31cee94` | bool, negative, >3 and non-int are denied; no TypeError. |
| 8 | Redis bus loses messages | Fixed in part `49ef543` | Atomic nack, stale-pending reclaim, validation on read: fixed (fake-tested). Dedupe, stream MAXLEN and SCAN-per-poll: deferred. |
| 9 | Compose vs app config | Fixed in part `c0b53d9` | `JARVIS_*` settings added to `.env.example`. No MinIO bucket and no MinIO consumer: deferred (part of issue 1). |
| 10 | NATS, logging service, dashboards missing | Deferred | Owner decision. |
| 11 | Prometheus `jarvis` target never up | Fixed in part `c0b53d9` | `extra_hosts: host-gateway` added for Linux. The daemon still serves no metrics, so the target stays down: deferred. |
| 12 | `up.ps1` reports success on failure; no `--wait` | Fixed `c0b53d9` | See 6.5. |
| 13 | systemd compose unit path vs layout | Deferred | Owner decision: moving `deploy/`. The unit's `ExecStart` was not changed and still has no `--wait`. |
| 14 | MinIO scrape probably unauthorised | Deferred | Cannot be confirmed without running MinIO. |
| 15 | Unpinned images; `mc` in MinIO healthcheck | Deferred | Choosing versions needs a real run. With `--wait`, a wrong `mc` healthcheck now fails bring-up visibly. |
| 16 | Redis password on the command line | Deferred | Needs a config-file or secret design. |
| 17 | Memory model is thin | Deferred | Design work, not a bounded fix. |
| 18 | Secrets: same key under two names | Fixed `c0b53d9` | See 6.6. `get_secret` still falls back to the environment when the keyring raises; that is kept on purpose so a broken backend does not block startup. |
| 19 | Graph backends behave differently | Deferred | `PostgresGraph` cannot be exercised here. |
| 20 | Vacuous tests | Fixed in part `49ef543` | `... or True` and `assert True` replaced by real assertions. `test_compose_yaml_parses` still skips (PyYAML absent, no pip install allowed). Real `check_pg`/`check_redis`/`check_minio` bodies remain untested (need the client libraries). |
| 21 | WorldModel `pump()` before `attach()`; empty removal payload | Fixed in part `075f20e` | Both fixed. `_applied` growing without bound and `memory_recall` opening a connection per call: deferred (the second is outside my area). |

No issue was judged not-a-bug.

## 6. What changed

### 6.1 Scope enforcement (`jp/tools/dispatcher.py`)

- `ToolDispatcher(specs, registry, principal=None)`. A tool is refused unless the principal holds every scope in the tool's registry entry. With no principal, every scoped tool is refused.
- The principal is bound at construction and never read from the step (owner decision 2026-12-10). A test shows a step carrying its own `principal` and `scopes` keys is still refused.
- `DAEMON_SCOPES` is an explicit list. **It holds 31 scopes, not 29**: my earlier count was wrong; 31 is what today's tools declare. A test fails if the list and the declared scopes drift apart, and another shows a new scope is refused.
- A tool spec whose `scopes` is not a list of non-empty strings is rejected (a bare string used to be split into characters).
- Callers updated: `jp/__main__.py` (`production_dispatcher`), `jp/tier3/build/tools.py` (`build_dispatcher`), `build_production_daemon`. Tests updated: `tp/tools1/test_tools1_p4.py` (1 place), `tp/tier3ops/test_ops_p5.py` (4 places).
- `permissions.check()` is still not called by the dispatcher. Its "tier 3 never unattended" rule would overlap MissionRunner's approval flow; joining them is a design decision.

### 6.2 Permissions (`jp/permissions/model.py`)

- The resource is NFKC-normalized, stripped and casefolded before every comparison. Non-strings and names with inner whitespace or control characters are denied as malformed.
- `Grant.matches` normalizes both sides, so an explicit deny on `memory:secret` also catches `MEMORY:Secret`.
- `check()` still has no production caller.

### 6.3 Redis bus (`jp/bus/redis_bus.py`, `jp/bus/envelope.py`)

- `nack` puts the retry (or dead-letter) XADD and the XACK in one MULTI/EXEC pipeline.
- `poll` runs XAUTOCLAIM for entries idle longer than `claim_idle_ms` (new argument, default 60000, `None` disables) and counts each as a failed attempt. A message that keeps crashing its consumer reaches the dead-letter stream after `max_attempts`.
- Entries read from Redis are validated; invalid ones are dead-lettered. `Envelope.validate()` rejects a non-int or below-1 `attempt`.
- Limits: needs Redis 6.2 or later. Delivery is at-least-once and `claim_idle_ms` must exceed the slowest handler. Tested only against the hand-written fake in `tp/core/test_bus_p1.py`, which now models a pending list, an idle clock, all-or-nothing pipelines and crash injection. The return shape of redis-py's `xautoclaim` is taken from memory of its documentation, not from a run.

### 6.4 Tests that could never fail (`tp/core/test_bus_p1.py`)

- `test_redis_bus_lazy_import` now runs a subprocess with `redis` blocked: the module imports, an injected client works, and building without a client raises ImportError.
- `test_pubsub_groups_and_ack` asserts the delivery, the ack and the empty re-poll.

### 6.5 Compose scripts (`dc/up.ps1`, `dc/up.sh`, `dc/down.ps1`)

- `up.ps1` captures `$LASTEXITCODE` from `docker compose up`, still shows `ps`, and exits with the captured code. `down.ps1` exits with its code.
- Both `up` scripts use `up -d --wait`.
- Tested with a fake `docker.cmd` under Windows PowerShell 5.1: `up` failing gives exit 7, success gives 0, a missing `.env` refuses. Before the fix `down.ps1` returned 0 on failure (observed). The `up.sh` test exists but is skipped on Windows, so `up.sh` is untested here.

### 6.6 Config and secrets

- `dc/.env.example`: `JARVIS_PG_DSN`, `JARVIS_REDIS_URL`, `JARVIS_MINIO_ENDPOINT`, `JARVIS_MINIO_ACCESS_KEY`, `JARVIS_MINIO_SECRET_KEY`, `JARVIS_MINIO_SECURE`, `JARVIS_LOG_LEVEL`, with a note that compose ignores them and the daemon does not use the stack yet. A test checks every `JARVIS_*` name in `jp/infra/config.py` is present.
- `dc/docker-compose.yml`: `extra_hosts: host.docker.internal:host-gateway` on prometheus.
- `jp/infra/secrets.py`: one canonical name per secret (lowercase, `-` and `.` become `_`). `ANTHROPIC_API_KEY` (planner) and `anthropic_api_key` (vision) are now the same keyring entry. `set_secret` stores under the canonical name; `get_secret` also tries the exact spelling for older entries.
- One gap: a keyring entry stored earlier as `ANTHROPIC_API_KEY` is found when asked for with that spelling, but not when asked for as `anthropic_api_key`. Re-saving it once fixes that. No keyring is installed here, so no such entry exists on this machine.
- `dc/README.md`, `dc/prometheus/prometheus.yml` comments and `jp/infra/BUILD-NOTES.md` updated. The "never run" statement stays.

## 7. Deferred owner decisions (summary)

1. Wire Postgres/Redis/MinIO into the daemon (issues 1, 2, 9).
2. A real embedding model in place of `HashEmbedder` (issue 3).
3. Wire WorldModel into production (issue 4).
4. NATS, a logging service, Grafana dashboards (issue 10).
5. Move `deploy/` into the deployed folder; systemd unit path (issue 13).
6. Which of the 31 `DAEMON_SCOPES` the daemon really needs.
7. Whether the dispatcher should also call `permissions.check()`.
8. Redis bus: dedupe, stream MAXLEN, SCAN per poll (issue 8).
9. Daemon metrics endpoint; MinIO scrape auth; image pinning; Redis password handling (issues 11, 14, 15, 16).
10. Memory model depth and expiry purge; graph backend parity (issues 17, 19).
