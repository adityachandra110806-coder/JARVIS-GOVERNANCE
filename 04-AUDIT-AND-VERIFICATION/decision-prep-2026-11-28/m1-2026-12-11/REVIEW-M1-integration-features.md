# REVIEW: M1 Night Shift integration tip, features, tests and docs (Opus, Council ruling 8b)

- Reviewer: Claude (Opus), independent and read-only, 2026-12-11. No edit, commit, checkout or worktree in the repo. The tree was read from a `git archive ec1c093` export in a scratch folder.
- Scope: `git diff b74ce9a ec1c093` (branch `integrate/m1-night-shift`, 137 files).
- My areas: the Morning Report and evidence; the intake CLI/API verbs; the host scripts under `deploy/wsl` and `deploy/nightshift` with their tests; test quality; and docs (CLAUDE.md Night Shift section, runbook, OWNER-CHECKLIST).
- Not mine: kernel/safety/wiring. A second reviewer covers it.
- Context read: LOGBOOK-M1.md (tail), SPOTCHECK-fixes.md, FIX-wp0708.md, and VISION-SCORECARD AC1-AC8.
- Runs: none of the test suite. I only ran two small probes, both listed under the findings: an `approved_repos.deny_reason` call and a Python stdout/stderr ordering check.

## VERDICT: PASS-WITH-FIXES

The feature code is careful. The Morning Report is built from records only. Redaction runs on every report emit site. Verify compares the whole report. The intake validation and the audit-before-write rule are sound, and the host scripts are honest about HALT, the docker group and dry runs.

Two **BLOCKING** defects sit in the host-side layer. Both would make the first real night or acceptance run fail or misreport. Neither is in the kernel, and neither needs a code-gate change.

The draft PR may open with B1 and B2 listed as open BLOCKING items in its body. It must not leave draft, and no host run (OWNER-CHECKLIST steps 7-11) should start, until both are fixed.

---

## BLOCKING

### B1. The OWNER-CHECKLIST / config-example repository location is always denied, and no document says how to approve a repository

**Evidence**
- `deploy/nightshift/OWNER-CHECKLIST.md:137-140` and `deploy/nightshift/nightshift.conf.example:7-12` put the approved clone at `/srv/jarvis/data/repos/<name>`. `CLAUDE.md:150` repeats it ("the checklist uses `/srv/jarvis/data/repos/<name>`") in the same sentence that says "never ... `JARVIS_HOME`, `JARVIS_DATA`".
- The Phase 4 approved-repo check merged at ec1c093 (`jarvis_platform/workspace/approved_repos.py:21-26`, `:95-110`, `:132-156`) always denies any path inside `JARVIS_HOME` (`/srv/jarvis`) or `JARVIS_DATA`. It runs at CLI `submit`, at `POST /api/tasks` and at `isolation.prepare_task_worktree`.
- Probe:

  ```
  deny_reason(r"C:\srv\jarvis\data\repos\approved-repo", {JARVIS_HOME: C:\srv\jarvis, JARVIS_DATA: ...\data})
    -> "it lies inside JARVIS_HOME (C:\srv\jarvis)"
  ```

- So every night and every acceptance task built from the checklist is refused at submit (exit 2):
  - AC1, AC3, AC4, AC5, AC6 and AC7 all FAIL;
  - the nightly row reads SUBMIT-REFUSED.
- Second gap: no file mentions how to approve a repository. Nothing names `JARVIS_APPROVED_REPOS` or `python -m jarvis_platform.workspace.approved_repos add`. I grepped CLAUDE.md, OWNER-CHECKLIST, the runbook, `deploy/env/jarvis-platform.env.example` and `01-CORE-ENGINE/deploy/env/jarvis.env.template`. "Absence is not consent", so even a valid path is refused until it is registered.
- Third gap, a design conflict: the daemon must write the clone's `.git` (objects plus the `jarvis/night/<id>` branch). The unit of record allows writes only under `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock` (`deploy/systemd/jarvis-platform.service:50`). Every one of those is inside `JARVIS_HOME` or is a governed directory, so with today's unit and deny list **no allowed location exists**.
- The tests pin the denied path and so pass for the wrong reason: `tests/deploy_nightshift/test_nightshift_host_scripts.py:354` and `:371` assert `/srv/jarvis/data/repos/approved-repo` appears in the dry-run plan.

**Fix** (needs an owner decision, because the unit of record changes)
1. Pick a dedicated location outside `/srv/jarvis`, for example `/srv/jarvis-repos/<name>`, owned by `jarvis`, mode 0750.
2. Add it to `ReadWritePaths=` in `deploy/systemd/jarvis-platform.service`. This is a Decision 44 unit change: keep the runbook Stage 9 block byte-identical so `tests/test_deploy_runbook_sync.py` stays green, and record the decision.
3. Update `nightshift.conf.example:7-12` and OWNER-CHECKLIST step 7 to that location. Add an explicit registration line to step 7: either `JARVIS_APPROVED_REPOS=/srv/jarvis-repos/<name>` in root-owned `/etc/jarvis/jarvis.env`, which is the stronger source per the module docstring, or `runuser -u jarvis -- /srv/jarvis/venv/bin/python -m jarvis_platform.workspace.approved_repos add <path>`. Then add a check: `... approved_repos check <path>` must print `approved:`.
4. Have `provision-jarvis-kernel.sh` (or step 7) create the directory.
5. Add a POSIX test that `approved_repos.deny_reason(<NIGHTSHIFT_REPO from the example>, {"JARVIS_HOME": "/srv/jarvis", "JARVIS_DATA": "/srv/jarvis/data"})` is `None`. Replace the pinned path at test lines 354 and 371.
6. `CLAUDE.md:150` is stale on this point; see S2. Report only: CLAUDE.md is an instruction file.

### B2. `ns_submit` reads the task id from merged stdout+stderr; with `PYTHONUNBUFFERED=1` a queued task is logged as refused

**Evidence**
- `deploy/nightshift/lib-nightshift.sh:151-153`:

  ```
  NS_SUBMIT_OUT=$(ns_jarvis_py -m jarvis_platform submit ... 2>&1) || return 1
  id=$(printf '%s\n' "$NS_SUBMIT_OUT" | tail -n 1 | tr -d ' \r')
  ```

- `jarvis_platform/daemon/intake.py:382-385` prints the id to stdout and then a "queued task N for ... started nothing." notice to **stderr**.
- Without `PYTHONUNBUFFERED`, stdout to a pipe is block-buffered and flushed at exit, so the id happens to come last. That is correct by accident.
- `01-CORE-ENGINE/deploy/env/jarvis.env.template:30` sets `PYTHONUNBUFFERED=1`. Both provisioners install that template as `/etc/jarvis/jarvis.env` (`deploy/wsl/provision-jarvis-kernel.sh:148`, `deploy/wsl/bootstrap-in-wsl.sh:180`).
- `ns_load_all_env` exports it (`lib-nightshift.sh:16,70-77`; called at `nightshift-nightly.sh:187`), and `runuser` keeps the environment. So on the real host the id is printed first and the last line is the stderr notice. `ns_submit` returns 1, **although the task is queued**.
- Probe on this laptop (same Python program, `2>&1`):
  - without the variable: `queued task 5 msg` / `5` (id last);
  - with `PYTHONUNBUFFERED=1`: `5` / `queued task 5 msg` (id not last).
- Consequences:
  - `nightshift-nightly.sh:194-197` logs `SUBMIT-REFUSED` and exits 6, while the daemon runs the task unattended with no report and no verify. The NIGHTS-LOG row is false.
  - `run-acceptance.sh:153`, `:222` and `:256` (AC1, AC5, AC6) report FAIL "submit failed" for tasks that were queued and will run.

**Fix**
- Parse stdout only:

  ```
  local err; err=$(mktemp)
  NS_SUBMIT_OUT=$(ns_jarvis_py -m jarvis_platform submit ... 2>"$err") || { NS_SUBMIT_OUT+=$'\n'"$(cat "$err")"; rm -f "$err"; return 1; }
  ```

  Take the id from the last stdout line, then append `$(cat "$err")` to `NS_SUBMIT_OUT` for the log and remove the file.
- Add a bash test with a stub `NS_PY` that prints `7` to stdout, then text to stderr, under `PYTHONUNBUFFERED=1`. Assert `NS_TASK_ID=7`.

---

## SHOULD-FIX

### S1. The integration tip is not green on Linux by itself

- Phase 6 Linux full run on **ec1c093**: 4 failed / 4485 passed / 187 skipped. All four are containment EAGAIN failures from RLIMIT_NPROC (LOGBOOK 11:50).
- Linux is green only at **2be407b** (`m1/nproc-linux-fix`: 4497 passed / 0 failed), which is stacked after `m1/pin-sandbox-base`.
- The Windows 4615/0 result is for ec1c093.

**Fix:** the PR body for `integrate/m1-night-shift` must either:
- state "Linux: 4 failed at this tip; fixed by the stacked m1/nproc-linux-fix (green at 2be407b)" and require the stack to merge together; or
- point the Linux evidence only at the stack tip.

Do not let "green on Windows and Linux" be read as describing ec1c093.

### S2. Stale or incorrect CLAUDE.md lines (report only; CLAUDE.md is an instruction file)

All four `<!-- LEAD: adjust ... -->` comments are still present: `CLAUDE.md:150`, `:155`, `:158`, `:159`.

| Line | Current claim | What the code at ec1c093 says |
|---|---|---|
| 150 | "intake accepted **any existing directory**; registry/deny list is a Phase 4 change" (LEAD comment); recommends `/srv/jarvis/data/repos/<name>` | Registry and deny list are merged (`approved_repos.py`). The recommended path is always denied (B1). No mention of `JARVIS_APPROVED_REPOS` / `approved_repos add`. |
| 155 | "At `c488431` ... preflight did not yet call it" (LEAD comment) | Still true at ec1c093: `core/bootstrap.py` is not in the diff; `daemon._sandbox_engine` (`daemon.py:226-263`) is a report only. Only the "At c488431" framing is stale. This remains a pre-deployment gate (SPOTCHECK BLOCKING #2). |
| 158 | "Wiring status ... nothing registered a task workspace ... diff not stored" (LEAD comment) | Stale. Wiring merged in f6426e5 (`task_wiring.py`); `test_night_shift_e2e_m1.py:268-329` shows routing, binding, procs and diff capture connected (with a fake runner). |
| 159 | "Task key ... that change defines the single key" (LEAD comment) | Stale. The single key exists (`jarvis_platform/task_wiring.py`; e2e asserts at `:279-283`). |
| 74 | `--verify`: "exit 0 all lines match, 1 MISMATCH, **2 no record**, 64 usage" | `verify()` never returns 2. No mission plus no saved report gives 1 (`morning.py:861`, `:927`). 2 is only the render path without `--verify` (`:938`). |
| 157 | "The POSIX paths are written, not run" | The POSIX halt-watcher tests ran in the Linux clone runs (skipped only on Windows). They have not run under systemd or on a host. |
| 146 (and `README.md:96`) | "Nothing below has run on Linux" | The hermetic suite has run on Linux (clone, venv). Nothing has run on a Linux **host**, against an engine, or under systemd. Suggest "has not run on a Linux host". |
| 148 | API operations "token-protected and audited with the actor" | True for successful submit/cancel and repo refusals. Not audited: refused cancels (running / not queued, `intake.py:186-192`) and the halted API submit (`server.py`, the `_halted()` 503). |
| 153 | base image "PIN-PENDING today" | Accurate at ec1c093 (`deploy/sandbox/Dockerfile` `FROM python:3.12-slim`). Already corrected on `m1/host-pins` 45430f1. |

### S3. The `report` verb and the module CLI disagree on data path and exit codes, and `report <id> --verify` is refused

- `python -m jarvis_platform report 5 --verify` gives usage, exit 64 (`intake.py:326-329`: exactly one argument). `--verify` exists only on `python -m jarvis_platform.report`. CLAUDE.md:72-73 does list both forms, but the verb that the brief and owner call `report <id> --verify` does not exist.
- `intake._report` returns 0 for a task with no mission yet (for example QUEUED). It prints the "no record found" report (`intake.py:407-412`). The module CLI returns 2 for the same case (`morning.py:938`).
- `intake._report` calls `morning.render(str(tid))` without the data directory it just checked. `evidence/store.py:334` falls back to `./data` when JARVIS_DATA and JARVIS_HOME are unset, but intake uses `/srv/jarvis/data` (`intake.py:212`). Bootstrap's default is also `/srv/jarvis` (`core/bootstrap.py:186`), so the store docstring "same defaults as core.bootstrap" (`store.py:332`) is wrong.
- Related: passing a data dir drops `JARVIS_AUDIT_DB` (`store.py:335`). So `--data-dir` silently moves the audit DB too.

**Fix**
- In `_report`, build `morning.Sources(data_dir=data, audit_db=<core.bootstrap._resolve_audit_db(data)>)` and return 2 when `rec["ev"]["mission"]` is empty.
- Change the `store.py:334` default to `/srv/jarvis`.
- Either accept `--verify` in the verb (delegate to `morning.main`) or say plainly in usage that `--verify` is only on `jarvis_platform.report`.

### S4. The API contract does not list the new task routes

- `apps/contract/api-contract.json` has no `/api/tasks` entry: grep "tasks" matches nothing.
- `server.py` adds `GET /api/tasks`, `GET /api/tasks/<id>`, `POST /api/tasks` (201/400/403/503) and `POST /api/tasks/<id>/cancel` (200/404/409/503).
- `tests/platform/api/test_api_contract_p7.py` only checks endpoints that are already in the contract, so the gap is invisible. The apps read the contract.

**Fix:** add the four endpoints with their status codes and the `task_view` schema. Extend `test_rest_responses_match_contract` to them. Add a guard test that every route regex in `server.py` has a contract entry.

### S5. Printed paths outside the report are not redacted

The report is redacted at every emit site I walked (`morning.py` `_clean` `:92-100`, `code`, `prose`, `_excerpt` `:116-124`, `_command_text` `:323-329` via `redact_argv`, and the verify output `:876`). These paths print stored text raw:

- `intake.task_view` (`intake.py:131-135`) returns `reason` and `goal` raw. It is used by `GET /api/tasks`, `GET /api/tasks/<id>` and the 201 body of `POST /api/tasks`.
- The queue `reason` comes from `daemon._run_item`:
  - `f"{type(exc).__name__}: {exc}"` (`daemon.py:553`), which is not redacted;
  - the mission reason, which is redacted at write in `engine._move/_finish`, except WP-06 `_stop`'s `store.update` (FIX-wp0708 note).
- `intake._report` fallback prints `item.reason` raw (`intake.py:404`). The error path prints `{exc}` raw (`:410`).
- `list` prints the goal raw (`intake.py:303`). It is the submitter's own text, but the report redacts the same goal, so the two views differ.

**Fix:** apply `evidence.redact.redact_patterns` to `reason` (and the goal) in `task_view`, `_line`, and the two `_report` prints. Redact before `queue.finish` in `daemon._run_item` (`daemon.py:561,564`) so the stored queue reason is clean too.

### S6. AC7 as run proves self-consistency, not that the report matches the night

- `nightshift-nightly.sh:213-217` and `run-acceptance.sh:203-207` render the report and then `--verify` seconds later against the **jarvis-writable** copy `<JARVIS_DATA>/reports/task-<id>.md`. That is not the root-owned copy the owner reads (`$REPORT`).
- Because both renders read the same records, a pass shows determinism, the chain status and the missions-vs-audit cross-checks. That has value, but it does not show the report matches the actual diff or exit codes (AC7: "report matches exit codes and diffs").

**Fix**
- Pass `--report "$REPORT"` (`--report "$OUT_DIR/report-$id.md"`) so the file the owner reads is the one verified.
- In `run-acceptance.sh`, add one independent check: `git -C "$REPO" diff --stat <base>..jarvis/night/<id>` must equal the report's `diff stat summary` line. The report prints the base commit.
- In OWNER-CHECKLIST step 11, have the owner re-run `python -m jarvis_platform.report <id> --verify --report <root-owned file>` in the morning. That is the check AC8's "Verify OK" should rest on.

### S7. AC4 and AC5 can pass for the wrong reason

- **AC4:** sandbox evidence counts any running container labelled `jarvis.sandbox=1` (`lib-nightshift.sh:133`, `run-acceptance.sh:108`), not one for this task. Filter on the task label the wiring sets (`label=jarvis.task=$TASK_MAIN`), and require at least one poll that saw it.
- **AC5:** passes when the report contains `BUDGET_EXCEEDED` anywhere (`run-acceptance.sh:228`). The reason, objection or step-error text could quote it. Match the structured first line instead: `grep -qx '\*\*VERIFIED\*\* AUDIT CHAIN: INTACT | FINAL MISSION STATE: BUDGET_EXCEEDED'`, or at minimum `FINAL MISSION STATE: BUDGET_EXCEEDED`. Also require the budget-record line `budget limit that stopped the task, from the budget record: \`wall_clock\``.

### S8. The host-script tests never exercise the two places that broke

`tests/deploy_nightshift/test_nightshift_host_scripts.py` covers dry runs, refusals, static rules and the streak count, which is good. But:
- it pins the denied repo path (B1);
- it has no test of `ns_submit` parsing (B2).

**Fix:** add the two tests named under B1 and B2. Both run under Git Bash on Windows and natively on Linux.

---

## NIT

- **N1.** `deploy/nightshift/build-sandbox-image.sh:66,68` still says the Dockerfile "does not exist on this branch (it arrives with the M1 integration branch, WP-04)". At ec1c093 it exists. The message is now only reachable with a wrong `--source-dir`, and test `:341` pins that stale wording. Reword to "not found under --source-dir".
- **N2.** Silent budget clamp.
  - `submit --max-cost 50` is accepted (`intake.py:124`, up to 100000) and stored as 50 in `budget_json`. The report prints that as the queue row's budget.
  - The guard clamps it to the ceiling, default $20 (`budget/guard.py:132-137,176`).
  - CLAUDE.md:152 says "within those ceilings".
  - Either refuse values above the configured ceiling at intake, or print the effective limits in the submit notice.
- **N3.** `morning.py:596`: "tests passed" is printed when the parsed counts show no failure and `returncode is None`. Treat None as "exit code not recorded", not as passed.
- **N4.** Test counts come from text the sandboxed test process printed (`evidence/testparse.py:48-71`). A test can print a fake summary and choose its exit code. The line is tagged VERIFIED (meaning "a rendering of a stored value"), and its tail already says "pytest summary as printed by the test run". Consider moving "as reported by the test run" to the front of the line so VERIFIED is not read as "the tests really passed".
- **N5.** `morning.main`: a failing `--out` write raises an uncaught OSError (`morning.py:932-934`), giving a traceback and exit 1. `--verify` silently ignores `--out`.
- **N6.** Not audited, unlike repo refusals:
  - refused cancels (running / not_queued, `intake.py:186-192`);
  - the halted `POST /api/tasks` 503;
  - CLI submit refused while halted (`intake.py:357-361`).

  Repo refusals do get `deny` rows. Add `deny` rows for consistency.
- **N7.** `requires_docker` skips silently whenever `get_runner()` is None, including on a host that has an engine but no image (`test_sandbox_validation_docker.py:44-50`). AC2 already treats a skip as FAIL. Also consider `JARVIS_REQUIRE_DOCKER=1`, which turns the skip into a failure for host runs.
- **N8.** `queue.interrupt_running` does not cap `reason` at 500 characters (`daemon/queue.py:170-171`); `finish` does (`:157`).

---

## Checked and OK (no finding)

- **Report built from records only.** `collect()` (`morning.py:283-310`) reads the missions DB, queue row, audit rows by correlation id plus `verify_chain()`, the objection log and the WP-06 budget record (read-only via `read_budget_record`, `:257-280`).
- **Report labels.**
  - Model text appears only in the `MODEL-EXPLAINED` blockquote, escaped by `prose()` (`:501-507`).
  - `NOT RECORDED` is used for an absent audit log, objections and usage (`:607`, `:637`, `:678`), and in the budget-limit line when no budget record holds the limit.
  - The first line carries the chain status and final state. FAILED, BUDGET_EXCEEDED and CANCELLED get a plain banner, and BUDGET_EXCEEDED is chosen from structured values only (`:339-355`).
- **Forgery resistance.** Every untrusted value is a single-line code span with backticks stripped, and excerpts are prefixed `    | `. The test fixture `t_forge` covers this (`tests/platform/report/conftest.py:88-89`).
- **Verify.**
  - It compares every non-blank line except the exact footer shape, plus line order, the missions-DB vs audit-log pairing and the chain status (`:834-876`).
  - Exit codes: 0, 1, 64 (`:884-927`).
  - The read-only audit view refuses appends; the checkpoint-lock write is disclosed (`:181-208`).
- **Redaction.** `redact_argv` handles secret flags, `name=value`, `-u user:pass`, `-H` headers and `mysql -p`, and withholds the command on error (`redact.py:122-171`). Redaction fails closed (`:84-86`).
- **Intake.**
  - Strict parser.
  - The goal is length/NUL checked, and the repo is realpath'd and must exist.
  - Budget numbers must be finite, typed and within bounds.
  - The audit row comes before every write (`submit_task`, `cancel_task`); with no audit log there is no write (503 / exit 1).
  - Only a QUEUED task can be cancelled, the claim race is handled (`intake.py:183-205`), and a RUNNING task is pointed at the halt.
  - The CLI halt check uses the real `KillSwitch.status()` and fails closed (`:222-248`).
  - API codes: 400 / 403 (repo refused) / 404 / 409 / 503 (halted, queue, audit) / 201.
- **Host scripts.**
  - No script removes HALT. Only `run-acceptance.sh --include-halt-test` creates it, last, and leaves the host HALTED.
  - The docker group is never granted. `install-docker-in-wsl.sh:136` refuses a docker group with members, and `ns_jarvis_no_extra_groups` is checked. The only `usermod` adds subuid/subgid.
  - The rootful engine is reported as ADVISORY (exit 5).
  - Every script has a `--dry-run` / `-DryRun` that changes nothing.
  - CR and BOM are refused (`ns_refuse_cr_bom`), and `.gitattributes` forces LF for `*.sh`, `*.service`, `*.timer`, `*.conf` and `*.example`.
  - Config values are never evaluated by a shell (tested: `test_nightly_plan_and_config`).
  - The nightly unit is `ProtectSystem=strict` with `ReadOnlyPaths=/etc/jarvis`. The timer is not enabled by any script. The owner verdict is never written by a script.
- **OWNER-CHECKLIST honesty.** All 11 steps carry `[UNVERIFIED-ON-HOST]`; the B6 and F-093/F-094 blockers are stated; "Never OS-enforced" is stated. The only problem is B1 (step 7).
- **Tests.**
  - The report tests use a real Runtime, MissionRunner, CheckedDispatcher and AuditLog (`tests/platform/report/conftest.py`).
  - The e2e test (`test_night_shift_e2e_m1.py`) runs the real daemon, API, queue, gates, git, procs, BudgetGuard, evidence and report. Its waivers (emulated B6, sim preflight, fake sandbox runner, scripted planner) are stated in a `[TEST-WAIVER]` block.
  - The timing asserts I sampled are generous (for example `< 5.0 s`, `>= 0.4 s`).
  - The 26 `requires_docker` tests and the WP-09 e2e docker test have only ever skipped. That is disclosed everywhere, and AC2 counts a skip as FAIL.

---

## Summary for the caller

- File: `D:\jarvis-work\m1\REVIEW-M1-integration-features.md`
- VERDICT: **PASS-WITH-FIXES**. The draft PR may open, listing B1 and B2 as open BLOCKING items. It must not leave draft, and no host run should start, before both are fixed.
- BLOCKING:
  1. **B1:** OWNER-CHECKLIST step 7, `nightshift.conf.example` and `CLAUDE.md:150` put the repository at `/srv/jarvis/data/repos/<name>`, which `approved_repos` always denies (inside JARVIS_HOME/JARVIS_DATA; probe confirmed). Nothing documents `JARVIS_APPROVED_REPOS` / `approved_repos add`. The unit's ReadWritePaths leave no allowed writable location. Needs an owner decision: a new location plus a unit-of-record ReadWritePaths change.
  2. **B2:** `lib-nightshift.sh:151-153` reads the task id from the last line of merged stdout+stderr. With `PYTHONUNBUFFERED=1` (set in `jarvis.env.template:30` and exported by the scripts) a queued task is logged SUBMIT-REFUSED and runs untracked; AC1/AC5/AC6 report false FAILs. Ordering reproduced.
