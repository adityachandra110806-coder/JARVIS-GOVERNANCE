# AUDIT P1-FOUNDATION (2026-12-10)

Auditor: Claude agent (independent, read-only). Code: worktree `D:\jarvis-work\audit\wt-platform`, detached at `c888993` (origin/bundle/platform, PR #84).
Paths below: `jp/` = `01-CORE-ENGINE/jarvis_platform/`, `tp/` = `01-CORE-ENGINE/tests/platform/`, `dc/` = `deploy/compose/`.
Exit criterion under audit: "the stack comes up from one command; services healthy; memory round-trips."

## 1. Honest verdict

The P1 code is real, not hallucinated, but most of it is not connected to anything. The in-process pieces (InMemoryBus, SQLiteMemory, SQLiteGraph, WorldModel, Registry, the permissions `check()`, JSON logging, the env/keyring secrets helper) contain genuine logic, and their hermetic tests assert real behaviour. 34 passed, 1 skipped. Everything that is meant to talk to the planned backing stack has never touched a real service and is never called by the production daemon. That covers PgVectorMemory, PostgresGraph, RedisStreamsBus, the pg/redis/minio health checks, and the Prometheus metrics server. `build_daemon()` hard-wires SQLite plus InMemoryBus (`jp/__main__.py:55-59`). Not one Postgres, Redis, MinIO or Prometheus client library is installed on this laptop. The compose file looks valid by inspection, but it was "authored without Docker available; it has not been run yet" (`dc/README.md`, last line). NATS and a logging stack are missing from it. Prometheus would scrape a JARVIS endpoint that nothing ever starts. The app's env names (`JARVIS_PG_DSN`, `JARVIS_REDIS_URL`, `JARVIS_MINIO_*`) are not derived from the compose `.env` at all.

Verdict against the exit criterion:
- **"Stack comes up from one command"**: UNVERIFIABLE-HERE, and only an infra-only stack at that. The JARVIS app is not part of it.
- **"Services healthy"**: UNVERIFIABLE-HERE. `up.*` never waits for health.
- **"Memory round-trips"**: REAL for SQLite only. Postgres/pgvector is untested.

The "six memory types" are six labels on one generic table. Two of them (PROCEDURAL, PREFERENCE) are never written by production code. The "semantic" search uses a hash bag-of-words embedder that the code itself calls a "test fake". The World Model and the knowledge graph are never fed in production. Registry scopes are recorded but never enforced.

## 2. Verdict table

| Criterion / component | Verdict | Evidence |
|---|---|---|
| EXIT: one-command bring-up | UNVERIFIABLE-HERE (no Docker); infra containers only, app not included | `dc/up.ps1`, `dc/up.sh`; `dc/README.md` "has not been run yet"; `docker` not on PATH |
| EXIT: services healthy | UNVERIFIABLE-HERE; healthchecks defined, but `up.*` does not use `--wait` and never checks health | `dc/docker-compose.yml` healthchecks; `dc/up.ps1:4-5` |
| EXIT: memory round-trips | REAL (SQLite) / UNVERIFIABLE-HERE (pgvector: needs Postgres+pgvector and psycopg) | `tp/core/test_memory_graph_world_p1.py:10-18`; probe 11/13 |
| docker-compose.yml | PARTIAL: plausible and localhost-bound; NATS + logging missing; unpinned `:latest`; never run | `dc/docker-compose.yml:38,57,74` |
| .env.example / app config consistency | PARTIAL: compose vars only; no `JARVIS_PG_DSN`/`JARVIS_REDIS_URL`/`JARVIS_MINIO_*` | `dc/.env.example`; `jp/infra/config.py:28-33` |
| init SQL (pgvector) | REAL (one line; extension create) | `dc/init/01-extensions.sql:1` |
| Prometheus config | PARTIAL: `jarvis` target never served; minio scrape likely unauthorised; Linux `host.docker.internal` missing | `dc/prometheus/prometheus.yml:8-16` |
| Grafana provisioning | PARTIAL: datasource only, no dashboards | `dc/grafana/provisioning/datasources/prometheus.yml` |
| infra.config (Settings) | REAL but unused in production (no callers outside tests/health) | `jp/infra/config.py`; grep: no production importer |
| infra.health (pg/redis/minio) | SIMULATED-ONLY: tested only as UNCONFIGURED/DOWN/UNAVAILABLE via lambdas; no production caller | `jp/infra/health.py:35-63`; `tp/infra/test_infra_p1.py:33-39` |
| infra.logging_setup | REAL (JSON + correlation id, tested), but never called by the daemon | `jp/infra/logging_setup.py:48`; grep: no caller |
| infra.metrics | STUB in practice: no-op without prometheus_client (not installed); no metric defined or server started anywhere | `jp/infra/metrics.py:50`; grep `start_metrics_server`/`counter(`: no callers |
| infra.secrets / keychain | PARTIAL: real keyring-or-env logic; keyring absent here, so env-only; inconsistent secret names | `jp/infra/secrets.py:22-43`; `jp/planner/providers.py:96` vs `jp/tools/batch2/vision.py:40` |
| bus: Envelope | REAL (strict IDs, type regex, size cap, tested) | `jp/bus/envelope.py:33-53`; `tp/core/test_bus_p1.py:10-22` |
| bus: InMemoryBus | REAL (groups, retry, DLQ, dedupe; tested; probe 21) | `jp/bus/memory_bus.py`; `tp/core/test_bus_p1.py:25-49` |
| bus: RedisStreamsBus | SIMULATED-ONLY (hand-written FakeRedis); no pending-entry reclaim; not wired | `jp/bus/redis_bus.py`; `tp/core/test_bus_p1.py:52-80` |
| registry (Agent/Tool, scopes) | PARTIAL: tier floor vs kernel is REAL and tested; `required_scopes` stored but never enforced | `jp/registry/registry.py:37-41`; `jp/tools/dispatcher.py:52-79`; probe 19/20 |
| permissions | PARTIAL: real default-deny logic, but no production caller; case/whitespace bypass of permanent deny; negative/bool tier accepted | `jp/permissions/model.py:62-91`; probes 2,3,6,7 |
| memory: 6 types | PARTIAL: 6 enum labels, 1 table; types differ only in the key; PROCEDURAL/PREFERENCE unused in production | `jp/memory/base.py:14-20`; grep `MemoryType.` (4 of 6 used) |
| memory: SQLiteMemory | REAL (put/get/search/forget, upsert, expiry, persistence across reopen) | `jp/memory/sqlite_store.py`; probe 13 |
| memory: semantic search | STUB/FAKE semantics: HashEmbedder ("test fake") is the only embedder and is the production default | `jp/memory/base.py:43-55`; `jp/memory/sqlite_store.py:17`; probe 14 |
| memory: PgVectorMemory | UNVERIFIABLE-HERE (needs Postgres+pgvector+psycopg); zero tests, not wired | `jp/memory/pg_store.py:3` docstring admits it |
| graph: SQLiteGraph | REAL (tested neighbors/BFS/remove) but unused by production | `jp/graph/sqlite_graph.py`; `tp/core/...:62-74`; grep: no production importer |
| graph: PostgresGraph | UNVERIFIABLE-HERE; zero tests; not wired | `jp/graph/pg_graph.py` |
| world: WorldModel | REAL logic (tested), but in production it is never attached, pumped, persisted or fed | `jp/__main__.py:59`; grep `.attach(`/`.pump(`/`world.`: no production publisher |
| Kernel-gate bypass (P1 area) | No direct bypass found: P1 modules are data stores and do not dispatch actions. `permissions.check` is a parallel, unwired model, not a kernel gate | grep |

## 3. Candidate issues

1. **High**: the backing stack is not used by the platform. `jp/__main__.py:55-59` builds `InMemoryBus()`, `SQLiteMemory(...)` and `WorldModel()` (in-memory). PgVectorMemory, PostgresGraph, RedisStreamsBus, `infra.health`, `infra.config.Settings` and `infra.metrics` have no production caller (repo grep). The `daemon/BUILD-NOTES.md:8` gap note admits it. The exit criterion's "stack" therefore does not include the thing it is supposed to back. Confirmed by grep plus reading `build_daemon`.
2. **High**: the Postgres/Redis/MinIO code paths were never executed. `pg_store.py:3` says "Not exercised by hermetic tests". CORE-SERVICES-BUILD-NOTES says "SQL is unverified". The Redis bus is tested only against `FakeRedis` (`tp/core/test_bus_p1.py:52-69`), whose `scan_iter` ignores `match`. psycopg, redis, minio, prometheus_client, keyring, pgvector and yaml are all not installed here (find_spec probe). UNVERIFIABLE-HERE.
3. **High**: the "semantic" memory search is lexical hashing. `HashEmbedder` is documented as "a test fake and offline fallback" (`jp/memory/base.py:44`), yet it is the only embedder and the default in both stores (`sqlite_store.py:17`, `pg_store.py:21`). `memory_recall` is advertised as "Search memory by meaning" (`jp/tools/memory_recall.py:37`). Probe 14: the query "vehicle fix" against "automobile repair shop" scored 0.0. This is a doc/code mismatch.
4. **High**: the World Model is dead in production. `WorldModel()` is created at `jp/__main__.py:59` and passed to InitiativeEngine (`jp/daemon/initiative.py:91-92`), but `attach()`/`pump()` are never called, and no production code publishes `world.*` events (grep). It also has no persistence: probe 16 found no save/load. `world_alert` notices can never fire.
5. **Medium**: registry scopes are decorative. `ToolDispatcher` stores `required_scopes` (`jp/tools/dispatcher.py:52-54`) but `__call__` (`:64-79`) never checks them. Probe 19: a tool requiring `needs.admin` ran with no principal at all. `permissions.check(required_scopes=...)` exists but is not called anywhere in production.
6. **Medium**: the permanent-deny check in permissions is case- and whitespace-sensitive. `resource.startswith(PERMANENT_DENY_PREFIXES)` (`jp/permissions/model.py:67`). Probes 2 and 3: OPERATOR WRITE on `"AUDIT:log"` and on `" audit:log"` were **allowed**. Impact today is limited because `check()` has no production caller (issue 1). Must be fixed before wiring.
7. **Medium**: permissions accepts invalid risk tiers. `risk_tier=-1` and `risk_tier=True` are allowed for EXECUTE (probes 6 and 7). `risk_tier="3"` raises TypeError instead of returning a deny (probe 8). Compare `RegistryEntry`, which rejects bool and out-of-range values (`registry.py:32-34`).
8. **Medium**: RedisStreamsBus loses messages on a consumer crash. `poll` reads only `">"` (`jp/bus/redis_bus.py:78`) and never runs XPENDING/XAUTOCLAIM, so a delivered-but-unacked message is never redelivered. `nack` does XACK and then XADD non-atomically (`:104-109`), so a crash between the two drops the message. There is no dedupe, unlike InMemoryBus, and no stream MAXLEN, so streams grow without bound. The SCAN of the whole prefix runs on every poll (`:63`). Redis validates nothing on read: `from_json` does not call `validate()` (`envelope.py:71-80`), so a raw XADD by another client bypasses envelope checks. The missing XAUTOCLAIM is partly admitted in the BUILD-NOTES.
9. **Medium**: compose is not consistent with the app config. `.env.example` sets only container variables. The app reads `JARVIS_PG_DSN`, `JARVIS_REDIS_URL`, `JARVIS_MINIO_ENDPOINT/ACCESS_KEY/SECRET_KEY` (`jp/infra/config.py:28-33`), and none of these is in `.env.example`, README or the systemd env. No MinIO bucket is created, and no code uses MinIO except `check_minio`, so object storage has no consumer.
10. **Medium**: the planned stack is incomplete. No NATS (Redis only, which is acceptable as an either/or) and no logging service (no Loki/Promtail or equivalent). `logging_setup` writes JSON to stderr only and is never called by the daemon. Grafana has a datasource but zero dashboards. Confirmed from `dc/docker-compose.yml` services: postgres, redis, minio, prometheus, grafana.
11. **Medium**: the Prometheus `jarvis` scrape target can never be up. `prometheus.yml:13-16` targets `host.docker.internal:9108`. `start_metrics_server` is never called and no metric is defined anywhere (grep). It would also bind 127.0.0.1 by default (`metrics.py:50`). On Linux Docker Engine `host.docker.internal` does not resolve without `extra_hosts: host-gateway` (not set), yet the README claims Linux support. The infra BUILD-NOTES admit that "the daemon does not expose metrics yet".
12. **Medium**: `up.ps1` reports success even when compose fails. Under Windows PowerShell 5.1, `$ErrorActionPreference='Stop'` does not stop on a non-zero exit code from a native exe. `docker compose up -d` failing is followed by `docker compose ps`, and the script's exit status comes from `ps`. Neither script uses `up --wait`, so "healthy" is never asserted (`dc/up.ps1:4-5`, `dc/up.sh:5-6`). Found by reading; UNVERIFIABLE-HERE.
13. **Medium**: the systemd compose unit path is inconsistent with the documented layout. `deploy/systemd/jarvis-platform-compose.service` uses `WorkingDirectory=/srv/jarvis/app/deploy/compose`. CLAUDE.md says `/srv/jarvis/app` = contents of `01-CORE-ENGINE/`, but `deploy/` sits at the repo root, outside 01-CORE-ENGINE. The daemon unit has no `After=`/`Requires=` on the compose unit, which is consistent with issue 1. Both units are marked NOT AUTHORIZED.
14. **Low**: the MinIO scrape is probably unauthorised. `/minio/v2/metrics/cluster` needs a bearer token unless `MINIO_PROMETHEUS_AUTH_TYPE=public`, and that variable is not set (`dc/docker-compose.yml:41-44`). Based on MinIO defaults as I know them; UNVERIFIABLE-HERE.
15. **Low**: images are unpinned. `minio/minio:latest`, `prom/prometheus:latest`, `grafana/grafana:latest` (`docker-compose.yml:39,57,74`). The MinIO healthcheck relies on `mc` being inside the image, which the infra BUILD-NOTES flag as unconfirmed.
16. **Low**: the Redis password is on the container command line. `--requirepass ${REDIS_PASSWORD}` (`docker-compose.yml:24`) is visible in `docker inspect` and the process list. Prefer a config file or secret.
17. **Low**: the memory model is thin. The six types are an enum column. Behaviour does not differ by type, and `expires_at` is honoured for any type, not just WORKING (`sqlite_store.py:32-33`). Expired rows are never purged. PROCEDURAL and PREFERENCE are never written in production (grep: EPISODIC, PROJECT, WORKING and SEMANTIC are the only types used). PgVectorMemory fixes `vector(dim)` at table creation, so a later change of embedder dimension breaks inserts (`pg_store.py:28-30`).
18. **Low**: secrets handling. `get_secret` silently swallows every keyring exception (`secrets.py:29-30`). The same Anthropic key is looked up under `"ANTHROPIC_API_KEY"` (`planner/providers.py:96`) and `"anthropic_api_key"` (`tools/batch2/vision.py:40`), plus a raw-env fallback in vision. These are different keyring entries. No secrets were found committed (`.env` is git-ignored and untracked; `git ls-files deploy/compose` checked).
19. **Low**: graph inconsistencies. `SQLiteGraph.add_edge` raises KeyError for an unknown node (`sqlite_graph.py:30-31`), while `PostgresGraph.add_edge` relies on the FK and would raise a psycopg error, so the backends behave differently. Neither graph backend has a production consumer.
20. **Low**: some tests are vacuous. `test_redis_bus_lazy_import` asserts `"redis" not in sys.modules or True` (`tp/core/test_bus_p1.py:85`), which is always true. `test_pubsub_groups_and_ack` contains `assert True` (`:29`). `test_compose_yaml_parses` always skips here because PyYAML is absent (`tp/infra/test_infra_p1.py:82`). The compose "test" is a substring check, not a validation. The health test never exercises a real `check_pg`/`check_redis`/`check_minio` body.
21. **Low**: `WorldModel.pump()` before `attach()` raises AttributeError (probe 17). `world.entity.removed` with an empty payload is silently accepted (probe 18). `_applied` grows without bound. `memory_recall` opens a new SQLite connection per call and never closes it (`tools/memory_recall.py:17-21`).

Not found: shell injection, unsafe deserialization, or SQL injection in P1. The SQLite and Postgres queries are parameterised. The f-string SQL in `sqlite_graph.py:46` and `pg_graph.py:45` interpolates only a fixed dict value chosen by a `_check`-validated direction. The P1 modules do not route actions around MissionRunner.

## 4. Commands run and real results

- `git -C D:\jarvis-work\audit\wt-platform log --oneline -1` printed `c888993 fix(api): refuse JARVIS_API_BIND_LAN until the API serves HTTPS`.
- `python --version` printed Python 3.12.10.
- From `01-CORE-ENGINE`: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-p1foundation -rs tests\platform\core tests\platform\infra` gave **34 passed, 1 skipped in 0.26s**. The skip is `test_infra_p1.py:82`: could not import 'yaml'. This first run did not set PYTHONDONTWRITEBYTECODE, so pytest may have left `__pycache__` folders in the worktree. They are git-ignored, and `git status --porcelain` was clean.
- `python -c "find_spec ..."` gave psycopg, redis, minio, prometheus_client, keyring, yaml and pgvector all **False**. `Get-Command docker` gave **not found**.
- Probe script `C:\Users\DELL\AppData\Local\Temp\claude\s\664474459288\scratchpad\p1probe.py`, run with `python -I` and PYTHONDONTWRITEBYTECODE=1, cwd `D:\jarvis-work\audit\tmp-p1foundation`. Key outputs:
  - 1 `audit:log` WRITE: False (denied)
  - 2 `AUDIT:log`: **True**
  - 3 `' audit:log'`: **True**
  - 6 tier=-1: **True**
  - 7 tier=True: **True**
  - 8 tier='3': TypeError
  - 9 operator DELETE audit: False
  - 10 operator READ vault: True (by design)
  - 11 all six types round-trip
  - 12 WORKING without `expires_at` never expires
  - 13 file-backed reopen round-trip OK
  - 14 `vehicle fix` scored car 0.0, cat 0.0
  - 15 self-loop OK
  - 16 no world persistence API
  - 17 pump before attach: AttributeError
  - 19 dispatcher ran a scoped tool with no scope check: `{'ran': True}`
  - 20 scopes stored as `('needs.admin',)`
  - 21 InMemoryBus dedupe polled 1 then 0
- `git -C <wt> ls-files deploy/compose` lists 11 files, no `.env`. `git status --porcelain` is clean.
- Repo greps were run for: production callers of PgVectorMemory/PostgresGraph/RedisStreamsBus/check_all/Settings.from_env/start_metrics_server/setup_logging/permissions/graph (none outside tests); `MemoryType.<X>` usage (EPISODIC, PROJECT, WORKING, SEMANTIC only); `.attach(`/`.pump(`/`world.` (no production world feed); embedders (HashEmbedder only).
- Nothing was edited, installed, committed or pushed. No VM, Docker or network was used.
