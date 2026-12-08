# COUNCIL-env-sibling-1208-r1 -- FINAL

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only; no Codex. Registration needs Aditya's Decision; Aditya may overrule.

## Checks
- Citations at aec1c87 confirmed: bootstrap.py:33-34 `env()` returns any set value; 46-49 pass DATA/SAFETY/AUTONOMY through (defaults derived from `self.data`); safety.py:99,142,185 and autonomy.py:78,91,110 call `sqlite3.connect(path)` per call, no `uri=True`, so relative paths resolve against the cwd.
- Probe not re-run (credits). The mechanism follows directly from the code; the probe's raw output (out.jsonl) is accepted as REPRODUCED, Windows only.
- Duplicates (origin/master, #58, #62): F-109 = `JARVIS_AUDIT_DB` only. F-058/F-095 = shared default/template. F-098/F-099 = corruption and failed persistence. F-006 = overclaimed OS enforcement. F-093 = writability. None covers this. Next free ID after F-143 (#62) = F-144.
- HALT file bound: partial only. `trip()` writes the DB and the latch, never the root-owned HALT file, so a daemon self-halt reaches other processes only through the DB. The HALT file covers operator halts, not daemon self-trips. Autonomy has no second source.
- Runbook cwd: not enough. It pins the daemon (and /route children it starts) but nothing in code enforces it, preflight does not check it, and operator CLI `status` and autonomy changes from another cwd read or write a different DB.

## Ruling: REGISTER (High, same as F-109)

| F-144 | **`JARVIS_SAFETY_DB`, `JARVIS_AUTONOMY_DB` and (with both DB variables unset) `JARVIS_DATA` accept relative and `file:` values, so halt and autonomy state depend on the working directory while emulated preflight reports GO.** `env()` (`core/bootstrap.py:33-34,46-49`) does no validation; `KillSwitch`/`AutonomyDial` call `sqlite3.connect(path)` per call (`core/safety.py:99,142,185`; `core/autonomy.py:78,91,110`), resolved against the cwd, without `uri=True`. On Windows, a `trip()` in one cwd showed "armed" in another, and a daemon lowering to OBSERVE in one cwd left ACT_AND_REPORT in the other. Blank, `' '` and `:memory:` fail closed. The absolute HALT file and the in-process latch are unaffected, but `trip()` never writes the HALT file. Precondition: a root-set misconfiguration. systemd `WorkingDirectory` mitigates the daemon only. Sibling of F-109. | High | `REPRODUCED` -- Windows, Python layer, aec1c87 (`followups/wave5-2026-12-07/W-env-sibling-probe-1208-r1/RESULT.md`); Linux UNVERIFIED | `OPEN` -- remedy direction: refuse non-absolute values for these three variables at bootstrap plus a preflight blocker. Same family as fix 9, but a separate protected-file scope (`core/bootstrap.py`; tests) is needed, since fix 9 stays limited to `_resolve_audit_db`. No implementation authorized. |
