# COUNCIL-candidates-1208-r1 RESULT

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Date 2026-12-08. Read-only on the repository; Codex not used.

Under review: `followups/wave5-2026-12-07/W-candidates-1208-r1/RESULT.md` (CAND-A to CAND-D). Register checked: `02-DOCUMENTATION/04-reports-and-reviews/FINDINGS.md` at origin/master aec1c87 (rows F-027, F-030, F-054, F-074, F-076, F-103, F-109, F-131 read).

**Status of these rulings.** Registration is record-only. No row is written to the register until Aditya records a Decision ("Decided by: Aditya (owner) <date>. Second-person check: pending (Javed)"). Aditya may overrule any ruling here. IDs are placeholders (F-1xx); the current maximum is F-140 on open PR branches.

## Verification done by Council

- Probes read: `D:\jarvis-scratch\wave5\cand\probe_a.py`, `probe_b.py`, `probe_c.py`, `probe_d.py`; CI log `run47880292139.log`.
- Re-run in `D:\jarvis-scratch\wave5\cand-council\` (copies, working paths repointed; source still the aec1c87 archive copy):
  - probe_b 15 x 8 cold: 14 `init: OperationalError: database is locked`, 0 multi-winner, 0 zero-winner trials. Reproduced.
  - probe_c: constructed; audit DB deleted, safety DB overwritten ("overwritten"), HALT deleted. Reproduced.
  - probe_d: control 56466 B; colon form wrote `elsewhere.wav` (407426 B) then VoiceError; bare `-OutPath` returned ok with a 46-byte WAV. Reproduced.
  - CI log: both windows-latest and ubuntu-24.04 show `('error', False, 'OperationalError: database is locked')` plus three BrokenBarrierError. Confirmed.
  - probe_a not re-run (Linux part is emulated; read only). Accepted as written, with its UNVERIFIED labels.
- Citations checked at aec1c87: `core/bootstrap.py` (JARVIS_AUDIT_DB read via `env()` with no validation; the line is ~50, not 47: minor drift), `infrastructure/guards.py:85-89` (WAL + executescript once, no retry), `capabilities/voice.py:31-38,66-70,83-88` (positional argv after `-File`, size-0-only post-check), `capabilities/local_dispatcher.py:301-311` (refuses only workdir == or containing app_root). All confirmed.

## Rulings

| CAND | Ruling | Severity | Target |
|---|---|---|---|
| A | MERGE | (F-109 High, unchanged) | F-109 |
| B | REGISTER | Low | new F-1xx |
| C | REGISTER | Low | new F-1xx |
| D | REGISTER (not merge) | Low (latent) | new F-1xx |
| Sibling env vars | INVESTIGATE FIRST, do not register yet | - | candidate |

### CAND-A: MERGE into F-109

Same defect (unvalidated JARVIS_AUDIT_DB), different non-blank value. Owner-approved fix 9 (absolute path required) already covers `:memory:`, `file:` and relative values. Note text to append to F-109's status column:

> **Scope note (Council candidates-1208-r1, 2026-12-08):** the same acceptance applies to non-blank values: `:memory:` (Linux emulated: chain intact and rows lost at process exit; per-thread empty DB; Windows real fails closed on the `:memory:.checkpoint.lock` name), `file:` strings (opened as a literal cwd-relative file because `sqlite3.connect` is called without `uri=True`; Ubuntu system libsqlite3 URI default UNVERIFIED), relative paths, U+200B and BOM values. Evidence `followups/wave5-2026-12-07/W-candidates-1208-r1/RESULT.md` CAND-A. A blank-only fix does not close F-109; owner fix 9 (absolute path required, 2026-12-08) is the closing scope.

### CAND-B: REGISTER, Low

New uncovered cold-open site, distinct from F-054 (fixed, different module) and F-076 (duplication). Fix 10 (owner-approved) is the remedy; registering gives it an ID to close. Row:

| F-1xx | **`infrastructure/guards.py` `RecoveryReservationStore.__init__` (lines 85-89) runs `PRAGMA journal_mode=WAL` and the schema script once on one connection, with no fresh-connection retry; concurrent first-ever creation of the reservation DB raises a raw `sqlite3.OperationalError: database is locked`.** Production callers (`RecoveryGuard` construction via `MissionRunner._guard_for()`, `core/reconciliation_sweep.py`) do not catch it, so `/route` exits with a traceback and no structured refusal; it occurs before `record_intent`, so no audit row. Fails closed: no trial ever admitted two winners (admission stays the single conditional UPSERT). Same class as F-054 (fixed) and F-076; causes the flaky CI failure of `tests/test_patch.py::test_processes_get_exactly_one_shared_recovery_admission`. | Low | `REPRODUCED` -- CI run 47880292139 (windows-latest and ubuntu-24.04); local Windows cold trials 41/400 init errors, Council re-run 14/120, 0 multi-winner; warm DB 0 errors (`followups/wave5-2026-12-07/W-candidates-1208-r1/RESULT.md` CAND-B, `COUNCIL-candidates-1208-r1/RESULT.md`) | `OPEN` -- remedy scope = owner-approved fix 10 (2026-12-08): typed non-admission on lock error, never two winners, do not lower `timeout=30`. |

### CAND-C: REGISTER, Low

Distinct from F-131 (race), F-030 (self-declared tiers), F-103 (empty-chain reading); requires operator misconfiguration and LocalDispatcher is dev/demo only. Row:

| F-1xx | **`capabilities/local_dispatcher.py` refuses a workdir only when it is or contains `app_root` (lines 301-311); it does not refuse a workdir that contains `JARVIS_DATA`, a governance database, the audit checkpoint/lock, or `JARVIS_HALT_FILE`, and preflight does not check this either.** With such a misconfiguration, file actions (self-declared tiers, F-030) deleted the audit DB, overwrote the safety DB and deleted the HALT file; deleting the audit DB with its checkpoint gives an intact empty chain (F-103). Requires operator misconfiguration; LocalDispatcher is constructed only by `demo_harness.py` and a memory/documents harness, not by production `/route`. Linux OS-ownership layer not run. | Low (configuration hardening; High if reachable without misconfiguration) | `REPRODUCED` -- Windows, Python layer only (`W-candidates-1208-r1/RESULT.md` CAND-C; Council re-run 2026-12-08) | `OPEN` -- add to F-131's reopen trigger (any non-dev use of LocalDispatcher); remedy direction: construction-time refusal using the protected-state registry, optional preflight blocker. No implementation authorized. |

### CAND-D: REGISTER, Low (latent)

Ruling against merging into F-027: F-027 is a gate-bypass disclosure defect (Medium); this is a separate argument-injection mechanism with its own fix and test. Row:

| F-1xx | **`capabilities/voice.py` passes caller text as a positional argument after `powershell.exe -File <script>` (lines 66-70) with no named binding, so text beginning with `-` binds to the script's own parameters.** `-OutPath:<path>` redirected the WAV write to an arbitrary writable path (written before the post-check raised); bare `-OutPath` returned success with a 46-byte header-only WAV because the post-check tests only size 0. Not command execution (`shell=False`, constant script body). No non-test caller, not a LocalDispatcher action, not in the tool registry. Same module as F-027, distinct mechanism. | Low (latent) | `REPRODUCED` -- Windows PowerShell 5.1 (`W-candidates-1208-r1/RESULT.md` CAND-D; Council re-run 2026-12-08) | `OPEN` -- must be fixed before voice gets any caller: named binding or stdin/env, reject leading `-`, real audio-length check. |

### JARVIS_SAFETY_DB, JARVIS_AUTONOMY_DB, JARVIS_DATA: investigate first

Not registered now. At aec1c87 `core/safety.py` and `core/autonomy.py` open a fresh `sqlite3.connect(self.db_path)` per call, so `:memory:` probably fails closed (empty DB each call), while a relative path is cwd-dependent and could silently split state (e.g. a tripped DB halt or a lowered autonomy level not seen by a process in another working directory). That is an inference, not evidence. Required before registration: a bounded probe of each variable with `''`, `:memory:`, a relative path and `file:`, across two working directories, recording KillSwitch `is_halted`, AutonomyDial level and preflight result. Draft title if confirmed: "JARVIS_SAFETY_DB / JARVIS_AUTONOMY_DB / JARVIS_DATA accept non-absolute values; halt and autonomy state may depend on the working directory (F-109 class)". Severity to be set from the probe. Keep out of fix 9's scope (as already ruled in COUNCIL-scope-four-fixes-1208-r1).
