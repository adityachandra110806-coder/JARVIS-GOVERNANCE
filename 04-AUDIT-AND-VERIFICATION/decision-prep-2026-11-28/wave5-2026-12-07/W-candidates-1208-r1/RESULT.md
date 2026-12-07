# W-candidates-1208-r1 RESULT: candidate-finding write-ups CAND-A to CAND-D

Status: COMPLETE. This replaces the earlier "PARTIAL, PAUSED" file from 2026-12-08.

The work was done read-only on the repository. All probes ran in `D:\jarvis-scratch\wave5\cand\` against a `git archive` copy of origin/master aec1c87 (`cand\src\01-CORE-ENGINE`).

Environment: Windows 11, Python 3.12.10, sqlite 3.49.1. `pragma compile_options` on that sqlite build has no URI option.

The highest register ID found is F-140, on `origin/test/f-pytest92-fstat-isolation` (F-138 to F-140). No IDs are assigned here. Nothing here is a ruling.

---

## CAND-A: `JARVIS_AUDIT_DB=":memory:"` gives an intact chain and preflight GO while audit rows do not persist (same class as F-109)

**Observed behaviour**

Linux, EMULATED (`probe_a.py mem`):
- `AuditLog(":memory:")` with a checkpoint in the working directory reports `verify_chain()` = `{"intact": true, "rows": 0}`.
- One `record_intent` succeeds. After it, verify is intact with rows=1.
- A fresh process in the same working directory (`reopen`) sees rows=0 and reports `intact: false` ("uncommitted checkpoint at seq 1: database ends at seq 0"). The witness detects the loss only if the next process shares that directory.
- A fresh process in a new working directory has no witness. That is the same state as the first run, so it reports intact again while every earlier row is gone. This is the F-109 "different working directories" case.

`thread` mode:
- A write from a non-constructing thread raises `OperationalError: no such table: audit_log`. That thread's verify reports `intact: false`.
- The main thread still reports intact with rows=0.
- Each thread has its own empty in-memory database. This fails closed for the writer.

Windows, real:
- Fails closed. `':memory:.checkpoint.lock'` is an invalid filename, so the chain is not intact and the write raises OSError.
- Source: rv109b `results2.jsonl`, case `memory`. That review ran on the F-109 fix-branch copy; bootstrap and audit_log handle a non-blank value the same way on master.

`file:` URIs (`probe_a.py uri`):
- They are NOT volatile on this build. `sqlite3.connect()` is called without `uri=True` and the library has no default URI support, so `file:x.db?mode=memory` is opened as a literal relative filename.
- On Windows it created the NTFS item `file` in the working directory (the rest of the name went into an alternate stream), and the write succeeded. `file::memory:` failed with "unable to open database file".
- On Linux the literal name is valid, so the database would persist in the working directory. That makes it the cwd-relative variant of F-109, not an in-memory database.
- UNVERIFIED for Ubuntu's system libsqlite3, which could be built with URI support on by default.

**Reproduction**

From `D:\jarvis-scratch\wave5\cand`, run in this order:
1. `python -I probe_a.py mem`
2. `python -I probe_a.py reopen`
3. `python -I probe_a.py thread`
4. `python -I probe_a.py uri "file:x.db?mode=memory"`
5. `python -I probe_a.py uri "file::memory:"`

The probe passes an explicit checkpoint path, because Windows rejects ':' in `':memory:.checkpoint'`. On Linux that name is valid, so the default path behaves the same way.

The full Runtime/preflight run is in rv109b `driver.py`/`probe_child.py`, case `memory`.

**Root cause (aec1c87)**
- `core/bootstrap.py:47` reads `JARVIS_AUDIT_DB` with `env()`. Nothing checks that the value is absolute, a real file, or not `:memory:` or URI-shaped.
- `core/bootstrap.py:75` passes it to `AuditLog(db_path=...)`.
- `core/audit_log.py:143-144`: the checkpoint path is `f"{db_path}.checkpoint"`, relative to the working directory.
- `core/audit_log.py:175`: `sqlite3.connect(self.db_path, ...)`. SQLite treats `:memory:` specially.
- `core/audit_log.py:146-150,186-188`: one connection per thread, so `:memory:` gives each thread its own empty database.
- Preflight (`core/bootstrap.py:107,130`) trusts `verify_chain()` alone.

**Impact and exploitability**
- Only the operator or root sets this value (`/etc/jarvis/jarvis.env`). A model or plan cannot reach it.
- The effect is an audit trail that is lost at process exit while the first preflight in a given working directory reports intact.
- `/route` runs every step in a fresh process (`core/route_entrypoint.py:479-481`). With a stable, writable working directory the second invocation goes NO-GO. With a varying or unwritable working directory it does not.
  - Unwritable: on Linux the lock open fails and every write raises (fail closed).
  - Varying: rows are lost silently.
- systemd `WorkingDirectory` behaviour is UNVERIFIED.

**Proposed severity**

Same as F-109 (High, operator configuration with silent audit loss). There is no separate severity, because it is the same defect with a different non-blank value.

**Relation to existing findings**
- It is a sub-case of F-109.
- `origin/fix/f109-blank-audit-path` rejects only blank and whitespace values (`AUDIT_DB_BLANK`, bootstrap.py:47-57 on that branch). `:memory:`, relative paths and `file:` strings still pass. rv109b found the same for zero-width-space, BOM, `rel_audit.db` and `NUL.db`; all constructed and wrote to the working directory.
- It is linked to F-103, because deleting the database and witness together reads as an intact empty chain.

**Remedy direction (not code)**

Widen F-109's G0 design from "nonblank" to "a valid, durable audit location". That means:
- require an absolute path;
- reject `:memory:` and anything SQLite or URI-shaped;
- optionally require the path to sit under `JARVIS_DATA`;
- tie the checkpoint location to the database's directory, not the working directory.

Add tests for the `:memory:` and `file:` values.

**Evidence**
- `D:\jarvis-scratch\wave5\cand\probe_a.py` and its output (above). Working files are in `cand\awork\`.
- rv109b `driver.py`, `probe_child.py`, `mem_emul.py`, `results.jsonl`, `results2.jsonl` (case `memory`).

**Recommendation: MERGE into F-109.** Widen its scope. Note on the PR that the blank-only fix does not cover this.

---

## CAND-B: recovery-reservation store cold-open raises a raw `OperationalError: database is locked`, so a contended first open admits zero winners

**Observed behaviour**

CI run 47880292139 (PR branch `fix/ci-env-test-preconditions`, sha 3d1842b; `guards.py` and `test_patch.py` are identical to master) failed on both the Windows and the Ubuntu job, in trial 0.

`test_processes_get_exactly_one_shared_recovery_admission` (`tests/test_patch.py:284`) produced `[('error','OperationalError: database is locked'), ('error','BrokenBarrierError'), ('error','BrokenBarrierError'), ('error','BrokenBarrierError')]`.

The test worker builds `RecoveryGuard(reservation_db_path=...)` before `barrier.wait()`:
- one worker failed in construction and never reached the barrier;
- the other three timed out after 20 s and got BrokenBarrierError.

So "zero winners" in the test comes from the test's barrier placement. The underlying defect is the cold-open exception.

**Reproduction (verified, Windows)**

`python -I probe_b.py 40 4` and `python -I probe_b.py 30 8`, from `D:\jarvis-scratch\wave5\cand`. Each trial uses a fresh database path, and the spawn workers are released by a barrier before construction.

| Run | Init errors (`OperationalError: database is locked`) | Trials with more than one winner |
|---|---|---|
| 40 trials x 4 processes | 18 of 160 | 0 |
| 30 trials x 8 processes | 23 of 240 | 0 |

Every error happened in `RecoveryReservationStore.__init__`.

Warm variant (`probe_b_warm.py`, pre-created database, 30 x 8): 0 errors and 0 multi-winner trials. Later trials were correctly denied because trial 0's 60 s lease stayed held. So the failure window is cold open only.

**Root cause (aec1c87)**
- `infrastructure/guards.py:85-89`: `RecoveryReservationStore.__init__` runs `PRAGMA journal_mode=WAL` and then `executescript(schema)` once, with no retry. Switching journal mode on a fresh file can return BUSY without waiting for the 30 s timeout.
- Sibling stores retry this exact sequence with a fresh connection each time: `core/audit_log.py:154-172`, `core/idempotency.py` `_open_with_retry`, `core/campaign_state.py` (F-054 fix), and the authorizer path `core/route_entrypoint.py:400-406`, which wraps it as `RecoveryAuthorizerUnavailable`. The guard store has no such retry.
- Production call sites:
  - `RecoveryGuard.__post_init__` / `use_reservation_store` (`guards.py:192-200`);
  - `MissionRunner._guard_for()` (`core/mission_runner.py:1651-1661`, called at `:1075`);
  - `core/reconciliation_sweep.py:142`.
- `MissionRunner` catches only `RecoveryInFlight` around `begin_attempt()` (`mission_runner.py:1291-1298`). `route_entrypoint.run_one_step` re-raises (`:539-551`), and `main()` has no handler for `sqlite3.OperationalError` (`:582-646`).
- So production callers can see the raw exception. The `/route` process exits 1 with a traceback and no structured JSON. Both raise points come before `record_intent` (`mission_runner.py:1379`), so no audit row is written.

**Can it produce two winners?**

No.
- Admission is one conditional UPSERT ... RETURNING statement (`guards.py:94-112`). An error before or inside it means `begin_attempt()` raises, the caller never sets `_locked`, and nothing is dispatched.
- Theoretical residual (code read only): if the implicit commit lands and then `cursor.close()` raises, the lease could be left stranded with no owner until it expires. That gives zero winners for one lease period, never two.
- No trial had more than one winner: 70 cold trials and 30 warm trials.

**Impact and exploitability**
- Availability only, and it fails closed.
- It is triggered by timing: concurrent first-ever creation of `jarvis_recovery_guard.db` (or creation after the file is deleted) by two or more processes, such as `/route` steps and the sweep.
- No model or attacker control beyond causing concurrency. A local attacker who can delete the database is already past F-103-class protections.
- Secondary effects: an uncaught exception in place of a structured refusal, and a flaky hermetic test that blocks CI.

**Proposed severity: Low.** It is comparable to F-054 (Medium-Low, not reproduced), but this one is reproduced, safety-neutral, and limited to the cold-open window. The CI-blocking flake adds weight; it does not raise the severity.

**Relation to existing findings**
- Same class as F-054 (CampaignStateStore cold-open retry; FIXED f29ae15) and F-076 (duplicated cold-open retry helpers). This is a new, uncovered site.
- Not related to F-132/F-134, which are about double dispatch.

**Remedy direction**
- Give `RecoveryReservationStore` the shared bounded fresh-connection cold-open retry, ideally the single helper F-076 calls for.
- Map exhaustion to a typed refusal that `/route` reports as structured JSON.
- Move the test's barrier so that construction errors are counted as errors, not as missing winners.

**Evidence**
- `gh run view 47880292139 --log-failed`, saved at `D:\jarvis-scratch\wave5\cand\run47880292139.log`.
- `probe_b.py`, `probe_b_warm.py` and their output (above).

**Recommendation: REGISTER as a new finding (Low).** Cross-reference F-054 and F-076.

---

## CAND-C: LocalDispatcher does not refuse a workdir that contains `JARVIS_DATA`, the governance databases or the HALT file

**Observed behaviour (verified, Windows, Python layer only)**

Setup: `JARVIS_DATA=<ws>\data`, governance database environment variables pointing into it, and `JARVIS_HALT_FILE=<ws>\HALT`.

- `LocalDispatcher(workdir=<ws>, app_root=<separate app>)` constructs without error.
- `delete_file data/jarvis_audit.db` deleted the database.
- `write_file data/jarvis_safety.db` overwrote it with "overwritten".
- `delete_file HALT` deleted the halt file.

The audit checkpoint `data/jarvis_audit.db.checkpoint` lies in the same reachable tree.

**Reproduction**

`python -I probe_c.py`, from `D:\jarvis-scratch\wave5\cand` (working files in `cand\cwork\`).

**Root cause (aec1c87)**
- `capabilities/local_dispatcher.py:301-311`: refuses only a workdir that is, or contains, `app_root`.
- `:334-350`: compares only `db_path` (the memory database) against governance paths (`_GOVERNANCE_DB_ENV_VARS` and `_GOVERNANCE_DATA_FILENAMES`, `:209-217`).
- `_confine()` (`:418-441`) checks containment in the workdir only.
- Preflight checks that the workspace is nested under app (`core/bootstrap.py:92-101`). It does not check that the data directory, governance databases or halt file are outside the workspace.
- ScopeGuard checks a step's declared `write_paths`, not `args.path` (re-triage R1).

**Impact and exploitability**
- It needs an operator misconfiguration: `JARVIS_DATA` or `JARVIS_HALT_FILE` under the workspace.
- `LocalDispatcher` is dev/demo only. Its only constructors are `capabilities/demo_harness.py:88-90` (workdir=`rt.workspace`) and `memory_documents_integration_harness.py:85`. Production `/route` does not build it.
- Inside that configuration a plan can reach the files: file-action tiers are self-declared (F-030), so a plan can claim a low tier and run unattended at the ACT levels.
- Effects:
  - deleting the audit database and checkpoint gives an intact empty chain (F-103);
  - deleting the HALT file clears one of three halt sources;
  - overwriting the safety database corrupts it.
- OS ownership protects only root-owned files. Audit and safety databases are written by the daemon, so they are daemon-writable. The real-Linux layer is UNVERIFIED.

**Proposed severity: Low** (configuration hardening). It is comparable to F-131 (deferred, dev-only LocalDispatcher, reopen before non-dev use). The impact would be High if it were reachable without a misconfiguration.

**Relation to existing findings**
- Distinct from F-131 (path-swap race), F-030 (self-declared tiers) and F-103 (empty-chain reading). It amplifies all three.
- Not a duplicate of any LocalDispatcher row; the register search found only F-030, F-074 and F-131.

**Remedy direction**
- At construction, refuse a workdir that is or contains `JARVIS_DATA`, any governance database, the audit checkpoint/lock, or the HALT file. The protected-state registry already lists these.
- Optionally add a preflight blocker: the data directory and halt file must not be inside the workspace.

**Evidence**
- `probe_c.py` output (above).
- Re-triage `R-trace-high-retriage-1207-r1/RESULT.md`, CAND-R1.

**Recommendation: REGISTER as a new finding (Low).** Add it to F-131's reopen trigger (non-dev use of LocalDispatcher).

---

## CAND-D: a `voice.py` argument starting with '-' binds to a named parameter of the `powershell -File` script

**Observed behaviour (verified, Windows PowerShell 5.1)**

| Call | Result |
|---|---|
| `synthesize_speech("hello", expected.wav)` (control) | Writes `expected.wav` (56 KB). |
| `synthesize_speech("-OutPath:<dwork>\elsewhere.wav", expected.wav)` | Writes `elsewhere.wav` (368 KB; the speech is the `expected.wav` path string, now bound positionally as `$Text`), then raises VoiceError because `expected.wav` is missing. The redirected write has already happened, so the post-check does not undo it. |
| `synthesize_speech("-OutPath", expected.wav)` | `$Text` is empty and returns "ok" with a 46-byte header-only WAV. That is a silent wrong success, because the post-check tests only size 0. |

The issue is real argument injection into the `-File` script's parameters. It gives write redirection and overwrite of any path the process can write, filled with WAV content. It is not command execution: `-File` passes arguments literally, the script body is constant, and `shell=False`.

**Reproduction**

`python -I probe_d.py`, from `D:\jarvis-scratch\wave5\cand` (all paths in `cand\dwork\`).

**Root cause (aec1c87)**
- `capabilities/voice.py:66-70` passes caller strings as raw argv after `-File script`, with no `--` end-of-parameters marker and no named binding (`-Text`/`-OutPath`).
- `voice.py:31-38`: the param block is `param([string]$Text, [string]$OutPath)`.
- `voice.py:83-88`: the check is only that the text is non-empty.
- For STT (`:91-94`), `os.path.exists(wav_path)` must pass first. That blocks the colon form on Windows, so STT is mostly not exposed.

**Reachability**

None today.
- No non-test caller (repo grep: only `tests/test_voice.py`).
- Not a LocalDispatcher action (`local_dispatcher.py:180-196`).
- Not in the tool registry.
- No model or plan path. Only a future caller that passes untrusted text could trigger it.

**Proposed severity: Low** (latent). It is below F-027 (Medium, gate-bypass disclosure), because there is no caller.

**Relation to existing findings**
- Same module as F-027, but a distinct mechanism. F-027 is about bypassing the H0 gates; this is argument injection.
- Open since the 10-20 triage (`codex-free-2026-10-20/INTERPRETER-TRACE-HIGH-TRIAGE-2026-10-20.md`, row 7) and re-triage R2. It is now verified.

**Remedy direction**
- Bind arguments by name (`-Text <v> -OutPath <v>`), or pass values through stdin or the environment.
- Reject a leading '-'.
- Make the post-check verify real audio length.
- Gate this before giving voice any caller.

**Evidence**
- `probe_d.py` output (above).
- Re-triage R2; the 10-20 triage, row 7.

**Recommendation: REGISTER as a new finding (Low, latent).** If the owner prefers fewer rows, MERGE into F-027 as a sub-item.

---

## Summary

| CAND | Title | Proposed severity | Verified? | Relation | Recommendation |
|---|---|---|---|---|---|
| A | `:memory:` / `file:` audit path passes, rows not durable | as F-109 (High) | Win real: fails closed; Linux: EMULATED; `file:` is a literal relative file (Ubuntu libsqlite3 UNVERIFIED) | sub-case of F-109; blank-only PR does not cover it | MERGE into F-109 |
| B | Reservation store cold-open "database is locked" escapes raw; zero winners, never two | Low | YES (CI on Win and Linux; local 41/400 init errors, 0 multi-winner) | F-054 class, F-076 | REGISTER |
| C | LocalDispatcher workdir may contain data dir, governance DBs, HALT | Low | YES (Windows, Python layer) | amplifies F-030, F-103, F-131 | REGISTER |
| D | voice `-File` argument binding redirects WAV write | Low (latent) | YES (Windows) | same module as F-027 | REGISTER (or MERGE into F-027) |
