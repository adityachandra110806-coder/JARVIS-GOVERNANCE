# COUNCIL-halt-path-1208-r1 -- FINAL

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only; no Codex. Registration needs Aditya's Decision; Aditya may overrule.

## Checks (origin/master aec1c87)
- `core/bootstrap.py:33-34` `env()` returns any set value, including blank; `:47` `self.halt_file = env("JARVIS_HALT_FILE", "/etc/jarvis/HALT")` with no validation (F-144 / fix 9 do not cover it).
- `core/safety.py:127-139` `os.stat(self.halt_file)`: FileNotFoundError = absent (armed); other OSError = fail closed. Relative paths resolve against the cwd.
- `core/safety.py:202` `halt_dir = os.path.dirname(self.halt_file) or "/"`: for a blank or bare relative name the ENFORCED check tests `/`, not the real location.
- Runbook Stage 5 sets an absolute value (`HARDWARE_RUNBOOK.md:364`); systemd `WorkingDirectory=/srv/jarvis/app` (528, 612) pins the daemon only. Nothing in code or preflight enforces absolute.

## Probe (D:\jarvis-scratch\wave5\haltcouncil, Windows, safety.py from aec1c87)
- `HALT` relative, file created in cwdA: cwdA `halted=True`; cwdB `halted=False | armed`. REPRODUCED: an operator halt is invisible to a process in another cwd.
- `' '`: armed (relative name, same hazard). `:memory:`: fail closed on Windows (WinError 123); on Linux it is a valid relative name (same hazard), UNVERIFIED.
- Blank: cannot be set on Windows. `os.stat('')` raises FileNotFoundError (confirmed on Windows; same errno on Linux), so a blank value disables the halt-file source permanently (no file can ever match), and the ENFORCED check tests `/`, which is not writable for the unprivileged Linux daemon, so preflight would report `kill_switch_os_enforced` True. Code-path derived; Linux UNVERIFIED.

## Ruling: HAZARD

| F-1xx (next free after F-144) | **`JARVIS_HALT_FILE` accepts blank and relative values: a blank value silently disables the operator halt file and a relative one makes it cwd-dependent, while preflight can still report the kill switch ENFORCED.** `env()` (`core/bootstrap.py:33-34,47`) does no validation; `KillSwitch.status()` uses `os.stat(halt_file)` (`core/safety.py:127-139`), where `''` gives FileNotFoundError, read as "armed"; `enforcement_report()` falls back to `/` for an empty dirname (`safety.py:202`). The DB and latch sources are unaffected. Precondition: root-set misconfiguration (runbook sets an absolute value). Sibling of F-109/F-144. | High (proposed, same as F-144) | `REPRODUCED` (relative, two cwds, Windows, Python layer, aec1c87, `followups/wave5-2026-12-07/COUNCIL-halt-path-1208-r1/RESULT.md`); blank: code-path; Linux UNVERIFIED | `OPEN` -- remedy direction: refuse blank/whitespace/non-absolute `JARVIS_HALT_FILE` at bootstrap, plus a preflight blocker. No implementation authorized. |

## Fix scope (when Aditya decides)
- Files: `01-CORE-ENGINE/core/bootstrap.py` (PROTECTED: FORBIDDEN_RELATIVE and protected_state_registry) plus a new test file. `core/safety.py` (PROTECTED) is NOT in scope; it stays unchanged.
- Change: validate `JARVIS_HALT_FILE` with the same helper the F-144 fix uses (absolute after no stripping, non-blank, no NUL, no `file:`); on refusal Runtime construction fails, which `status` already reports as `halted: True` (bootstrap.py:172-177); preflight reports NO-GO. The default `/etc/jarvis/HALT` is unchanged.
- Tests: blank, `' '`, `HALT`, `./HALT`, `:memory:` are refused; an absolute path is accepted; status/preflight are fail-closed on refusal.
- Base: stack on the F-144 fix branch (not yet created; build F-144 first, or fold this in with F-144's scope under one protected-file Decision).
