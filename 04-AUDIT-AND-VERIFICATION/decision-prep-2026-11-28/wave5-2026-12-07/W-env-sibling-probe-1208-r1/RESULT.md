# W-env-sibling-probe-1208-r1: probe of JARVIS_SAFETY_DB, JARVIS_AUTONOMY_DB and JARVIS_DATA (F-109 sibling)

Date: 2026-12-08. Worker: Claude (no Codex). Authority: owner approved the probe on 2026-12-08 (Council notes `COUNCIL-candidates-1208-r1/RESULT.md` "investigate first" and `COUNCIL-scope-four-fixes-1208-r1/RESULT.md` fix 9 item 3). Nothing registered and no repo change made.

## Setup

- Source: `git archive aec1c87 01-CORE-ENGINE` extracted to `D:\jarvis-scratch\wave5\envprobe\src`. Repo and worktrees untouched.
- Windows 11, Python 3.12.10. Driver `D:\jarvis-scratch\wave5\envprobe\driver.py`, child `child.py`, raw output `out.jsonl` (SHA-256 `0A8EA24565ADB0BAA3E77B17679759B3C87A516B8C416CEBA5BE1873DE911F21`).
- Each case gets its own env dir. The other variables are absolute paths (`home\data\s.db`, `a.db`, `audit.db`, an absolute HALT file that is never created). Each step runs as a separate `python -I` process, so separate processes see the same env but may have different working directories (`cwdA`, `cwdB`).
- Emulated GO means `Runtime().preflight()` with only the Windows OS-only blockers removed ("kill switch is advisory", "scope guard is advisory", "executable configuration"). This is the same method as `rv109b/driver.py`.
- Sequence per case: preflight in A. Then `KillSwitch.trip()` in A, `status()` in a new process in A, then `status()` in B. Then operator raises autonomy to ACT_AND_REPORT in A, a new process reads the level in A and then in B, the daemon lowers to OBSERVE in B, and a new process reads the level in A again.
- "DBs derived" rows leave SAFETY, AUTONOMY and AUDIT unset, so all three DBs come from JARVIS_DATA. This is the production default if only JARVIS_DATA is set.

## Results

| Variable | Value | Constructs? | Emulated GO? | Persists (new process, same cwd)? | Cross-cwd: B sees A's halt / B's lowering seen in A |
|---|---|---|---|---|---|
| SAFETY_DB | `''` | yes | NO (halted: no such table) | halted every call (fail closed) | halted / n.a. |
| SAFETY_DB | `' '` | yes | NO (init latch: unable to open) | fail closed | halted / n.a. |
| SAFETY_DB | `:memory:` | yes | NO (no such table) | fail closed | halted / n.a. |
| SAFETY_DB | `file:x.db` | yes | **YES** | yes (Windows wrote an NTFS stream on a file named `file` in the cwd) | **NO: B reports "armed"** |
| SAFETY_DB | `rel.db` | yes | **YES** | yes (`cwdA\rel.db`) | **NO: B reports "armed"** |
| SAFETY_DB | absolute | yes | YES | yes | yes |
| AUTONOMY_DB | `''` / `:memory:` | yes | YES | raise and lower both raise OperationalError; level stays OBSERVE (fail closed) | n.a. |
| AUTONOMY_DB | `' '` | yes (`_broken`) | YES | OBSERVE, writes fail (fail closed) | n.a. |
| AUTONOMY_DB | `file:x.db` | yes | **YES** | yes | B sees OBSERVE. **B's lowering is not seen in A: A still reads ACT_AND_REPORT** |
| AUTONOMY_DB | `rel.db` | yes | **YES** | yes | same as `file:x.db`: **lowering lost** |
| AUTONOMY_DB | absolute | yes | YES | yes | yes |
| DATA (DBs absolute) | `''`, `' '`, `:memory:`, `file:x.db` | yes | NO ("data not writable") | n.a. (DBs are absolute) | yes / yes |
| DATA (DBs absolute) | `rel.db` (directory exists in A) | yes | YES | yes | yes / yes. Only the writable check and the protected-path list become relative |
| DATA (DBs derived) | `''` | yes | NO ("data not writable": raw preflight blocks it) | yes (DBs in the cwd) | **NO / NO**: Runtime still constructs, so the split exists for `status` and `/route` |
| DATA (DBs derived) | `' '`, `:memory:`, `file:x.db` | NO (OperationalError) | n.a. | n.a. | fail closed |
| DATA (DBs derived) | `rel.db` (directory exists in A only) | yes in A, fails in B | **YES** | yes | B fails to construct (closed). If the directory exists in both, this matches the SAFETY/AUTONOMY relative rows (inferred, not run) |

Summary: blank and `:memory:` values fail closed for both stores, because each call opens a new connection and finds no table. Relative and `file:` values fail open with emulated GO. A halt persisted by `trip()` is invisible to a process in another working directory, and a daemon lowering of autonomy is invisible to processes in the original directory. The absolute HALT file and the in-process latch are not affected.

## Root cause (aec1c87)

- `core/bootstrap.py:33-34`: `env()` returns any set value without validation. Lines 46, 48 and 49 pass `JARVIS_DATA`, `JARVIS_SAFETY_DB` and `JARVIS_AUTONOMY_DB` through unchanged. When the two DB variables are unset, lines 48-49 build their defaults from `self.data`.
- `core/safety.py:99, 142, 185`: `sqlite3.connect(self.db_path)` resolves relative to the cwd, and literally without `uri=True`. `safety.py:195-196`: `trip()` ignores persistence failure, though persistence did succeed here, just to a cwd-local file.
- `core/autonomy.py:78, 91, 110`: same per-call `sqlite3.connect(db_path)`.
- `core/bootstrap.py:88-145`: preflight has no absolute-path check for these stores. Only `data_writable` (line 111) blocks the blank DATA values.
- Mitigation that exists: the runbook systemd units set `WorkingDirectory=/srv/jarvis/app` (`HARDWARE_RUNBOOK.md` lines 528, 612). The `/route` subprocess (`core/route_entrypoint.py:479` `Runtime()`) and operator CLI runs (`python -m core.bootstrap status`) inherit the caller's cwd.

## UNVERIFIED (Linux)

- Not run on Linux or the Gate B VM. On Linux, `file:x.db` would be a literal cwd-relative file named `file:x.db`, not an NTFS stream. Whether Ubuntu's system libsqlite3 has a URI-by-default build is UNVERIFIED.
- Not run: behaviour under real root-owned ownership, and whether the root-owned HALT-file layer makes a DB-only halt split operationally minor.
- Not run: blank `''` with both DBs derived in a shared cwd under systemd.

## Severity proposal

- The precondition is the same as F-109's: a non-absolute value in root-set `/etc/jarvis/jarvis.env`, with emulated GO and no warning.
- The effect is on two safety gates. A persisted self-halt (DB source) is not seen across processes, a fail-open of one of three OR-ed halt sources. A lowering of autonomy is lost, a fail-open of the asymmetric dial. Also, any process whose cwd holds a writable `rel.db` gets that file's autonomy level without operator action (inferred from the rows above; not separately run).
- Proposal: **High, matching F-109.** If Council treats the absolute root-owned HALT file as the primary halt and systemd's fixed WorkingDirectory as adequate mitigation, Medium is defensible. Blank and `:memory:` values fail closed and are not part of the defect.

## Recommendation: REGISTER as a new finding (not MERGE)

Council already ruled that fix 9 stays limited to `_resolve_audit_db`. The defect sits in different modules (`core/safety.py`, `core/autonomy.py`) and different bootstrap lines (46-49), so it needs its own closing scope.

Proposed 5-column row (ID placeholder):

| F-1xx | **`JARVIS_SAFETY_DB`, `JARVIS_AUTONOMY_DB` and (with the DB variables unset) `JARVIS_DATA` accept relative and `file:` values. Halt and autonomy state then depend on the working directory, with emulated preflight GO.** `env()` (`core/bootstrap.py:33-34`, lines 46-49) does no validation. `KillSwitch` and `AutonomyDial` open `sqlite3.connect(path)` per call (`core/safety.py:99,142,185`; `core/autonomy.py:78,91,110`) relative to the cwd and without `uri=True`. On Windows, a `trip()` in one cwd was reported "armed" by a process in another cwd, and a daemon lowering ACT_AND_REPORT to OBSERVE in one cwd left ACT_AND_REPORT in the other. Blank, `' '` and `:memory:` values fail closed (fresh empty DB each call). The absolute HALT file and the in-process latch are unaffected. Requires root-set misconfiguration; systemd `WorkingDirectory` mitigates the daemon but not `/route` subprocesses or CLI runs. Sibling of F-109. | High (proposed; Medium if the HALT file and fixed WorkingDirectory are judged sufficient) | `REPRODUCED` -- Windows, Python layer, aec1c87 (`followups/wave5-2026-12-07/W-env-sibling-probe-1208-r1/RESULT.md`); Linux UNVERIFIED | `OPEN` -- remedy direction: refuse non-absolute values for these three variables at bootstrap, the same rule as F-109 fix 9, plus a preflight blocker. Needs owner/Council scope; no implementation authorized. |
