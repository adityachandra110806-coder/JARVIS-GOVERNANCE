# R-trace-high-retriage-1207-r1: independent re-triage of interpreter_trace HIGH findings

Reviewer: independent Claude subagent (did not write the scanner or the 10-20 triage). Read-only.
Tree: detached worktree of `origin/fix/interpreter-trace-blind-spots` @ 6bf2b4b (PR #55 on master aec1c87).
Command: `python -m tools.interpreter_trace .` from `01-CORE-ENGINE` -> CRITICAL 0 / HIGH 10 / total 15 (matches expectation). Only `--json` / `--include-tests` options exist. No tests run, no code changed. Nothing here is a ruling; new items are candidates only.

## Common facts (verified by reading)

- **Production path does not reach any flagged file.** `core/route_entrypoint.py:183,317-331,531` builds only `CodexCliDispatcher` (+ `RecoveryExecutor`). `LocalDispatcher` is constructed only in `capabilities/demo_harness.py:88` and `capabilities/memory_documents_integration_harness.py:85` (dev/demo). `core/executor.py` has no non-test caller; F-042 isolation (`core/executor.py:84-89`, `tests/test_a3_isolation_boundary.py`). `capabilities/voice.py` has no non-test caller and is not a LocalDispatcher action (`local_dispatcher.py:180-196`).
- **LocalDispatcher guards:** action allowlist (`:478`); `run_python`/`schedule_task` off unless `JARVIS_ENABLE_LOCAL_EXECUTION=1` at construction (`:286-289,483`, F-008); `_confine()` = reserved-device-name check + `path_containment.resolve`/`is_within` against workdir (`:419-441`); workdir may not be/contain app_root (`:305`); st_nlink checks (`:860-878,929-949,1025-1039`).
- **MissionRunner guards (when used):** `validate_step()` first (`core/mission_runner.py:876`) rejects tier conflicts with `core/tool_registry.py` (`:490-505`); undeclared tier -> 3 (`:149,1804-1809`); Tier 3 needs approver at every autonomy level (Gate 3/4). Registry tiers: `run_python` 3, `schedule_task` 3; file actions `None` (`tool_registry.py:29-46`), so their tier is the plan's self-claim (F-030). ScopeGuard checks declared `write_paths`, not `args.path`; workdir containment is the real boundary.

## The 10 HIGH

| # | Sink | Source -> path | Guards | Reach | Verdict | Finding |
|---|---|---|---|---|---|---|
| 1 | `local_dispatcher.py:788` subprocess.run `[sys.executable, script_path]` | `step.args.code` (:777) written verbatim to script (:785-786), executed | F-008 opt-in (:483); registry Tier 3 (`tool_registry.py:29`) + validate_step conflict check; Gate 3/4 approval; timeout; shell=False. Process is NOT confined (docstring :39-63) | demo/dev only | **REAL-GATED** (Tier 3, human approval, opt-in). Arbitrary code exec by design; standing "no autonomous generated Python until sandbox" boundary (:65-85) | F-008 |
| 2 | `:812` os.remove(script_path) | scanner propagates *content* taint to the path; path is `workdir + .step_<ms>_<pid>.py` (:782-784) | n/a | demo | **FALSE POSITIVE** (path not model-chosen) | F-081 (cleanup test, FIXED); CAND-12 name collision |
| 3 | `:901` os.unlink(tmp_path) | `args.path` -> `_confine` -> dirname -> `mkstemp` name (:879-892) | `_confine`; random mkstemp name | demo | **FALSE POSITIVE** (deletes its own temp file; only the directory derives from a confined value) | (F-131 race applies to dir, not to this unlink's choice) |
| 4 | `:930` os.open(target) read_file | `args.path` (:823) -> `_confine` (:826) | containment; fd-bound st_nlink + size cap (:937-960); tier self-declared | demo | **CONSTRAINED** (workdir containment); residual = component-swap race | F-131, F-030 |
| 5 | `:1006` os.remove(target) delete_file | `args.path` (:1001) -> `_confine` (:1004) | containment; tier self-declared, so a plan can claim Tier 0/1 and run unattended at ACT levels | demo | **CONSTRAINED** (inside workdir only); residuals F-131 race (reproduced in Director scratch, unreviewed) and F-030 | F-131, F-030 |
| 6 | `scheduling.py:128` subprocess.run schtasks `/tr command` | `step.args.command` (`local_dispatcher.py:688`) -> `create_one_shot_task` (:711) -> `/tr` | F-008 opt-in; Tier 3 + approval; length cap 8000 (`scheduling.py:58,112`); future-time check; wildcard/ownership checks (`local_dispatcher.py:705-710`); shell=False | demo | **REAL-GATED** (Tier 3). `/tr` is a command line the OS scheduler later runs outside every H0 gate (disclosed `scheduling.py:36-49`); content unvalidated by design | F-008, F-130 |
| 7 | `voice.py:66` powershell -File | params `text`/`wav_path`; script body is a constant (`:31-53`); args separate argv items | no gates (F-027); no caller | none | **CONSTRAINED / not model-reachable**. Residual: an arg starting with `-` (e.g. text `-OutPath`) could bind as a named script parameter; caller-only, Low | F-027 |
| 8 | `executor.py:165` os.open(temp_path) | `plan.steps[0].scope_target` -> one-entry map `{"sandbox_slot_a":"payload.bin"}` (:94,128) -> containment (:132-135) -> random O_EXCL temp (:159-165) | allowlist + containment; payload constant (:97) | none (F-042) | **FALSE POSITIVE in practice / CONSTRAINED** (plan can only pick the single allowlisted slot; `_bypass_layer1_for_test` still contained) | F-042 |
| 9 | `executor.py:209` os.unlink(temp_path) | same | same | none | **FALSE POSITIVE** (own random temp) | F-042 |
| 10 | `executor.py:313` indirect -> `_write_chunks` | label `plan['0']` = `plan.steps[0]` | same as 8 | none | **CONSTRAINED** (same as 8) | F-042 |

## The 5 MEDIUM (brief)

- `image_understanding.py:160` Image.open(path): only caller `local_dispatcher.py:740` passes `_confine`d + nlink-checked target (:737-738). CONSTRAINED (pathname TOCTOU disclosed :454-459; F-131 class).
- `research.py:521` opener.open(url): via `web_fetch` (:579-621); scheme http/https only (`research.py:207`), SSRF block on every hop, `allow_private_networks=False` forced, connection pinning (F-009). CONSTRAINED.
- `executor.py:217` open(path): same fixed sandbox target as #8. FALSE POSITIVE.
- `objective_selector.py:47` open(path): path from operator config via `a5_gate.py:181` / `objective_selector.py:271`, not model. FALSE POSITIVE.
- `tools/interpreter_trace.py:678` open(path): the scanner reading its own scan targets. FALSE POSITIVE.

## Comparison with the 10-20 Director triage (read after my analysis)

| # | 10-20 verdict | Mine | Agree? |
|---|---|---|---|
| 1 run_python | REAL, by design, Tier-3 gated | REAL-GATED | Agree; I add the F-008 opt-in (landed after 10-20) as a second gate |
| 2 os.remove script | FP | FP | Agree |
| 3 os.unlink tmp | FP | FP | Agree |
| 4 read_file | CONSTRAINED | CONSTRAINED | Agree; candidate B is now F-131 |
| 5 delete_file | CONSTRAINED + residuals | CONSTRAINED + F-131/F-030 | Agree |
| 6 schtasks | REAL, by design, gated | REAL-GATED | Agree; candidate A is now F-130 |
| 7 voice | CONSTRAINED | CONSTRAINED / not reachable | Agree; same `-`-prefix caveat, still unverified |
| 8 executor os.open | CONSTRAINED (effectively FP) | FP in practice / CONSTRAINED | Agree |
| 9 executor unlink | FP | FP | Agree |
| 10 indirect | CONSTRAINED | CONSTRAINED | Agree |

Line numbers shifted (e.g. 767->788, 123->128) but every sink maps 1:1; totals unchanged (2 real-gated, 5 constrained, 3 FP). No disagreement on verdicts. One correction to the 10-20 wording "no model value reaches an interpreter outside a Tier-3-gated action": true for the scanner's sinks, but the production `CodexCliDispatcher` hands step `action`/`args` to an agent CLI that can run commands (inside Codex's own `workspace-write` sandbox, `codex_cli_dispatcher.py:20-34,221-233`); the scanner does not model that as an interpreter sink (see patterns below). This is disclosed design, not a new finding.

## New candidate findings (not registered)

- **CAND-R1 (Low, config hardening):** `LocalDispatcher.__post_init__` refuses a workdir that is/contains `app_root` (:305) and a `db_path` equal to a governance DB (:334-350), but never checks that workdir does not contain `JARVIS_DATA`, the safety/audit DBs, or the HALT file. A mis-set workdir that is an ancestor of the data dir would let `delete_file`/`write_file`/`move_file` reach governance DBs through `_confine` (OS ownership remains the real layer). Operator-controlled, not plan-reachable; demo layout keeps them separate (`demo_harness.py:55-70`). Evidence: code read only.
- **CAND-R2 (Low, voice):** the `-`-prefixed argument binding in `voice.py:66-70` remains unverified since 10-20; worth one scratch reproduction or a `--`-style guard if voice ever gets a caller. Covered in spirit by F-027.
- No REAL-EXPLOITABLE path found.

## Scanner false-positive / severity patterns worth fixing

1. **Content-to-path taint bleed:** writing tainted *content* to a file marks the *path* tainted (#2). Track content and path taint separately.
2. **Generated temp names:** names from `mkstemp` / `secrets.token_hex` inherit taint from a containing directory (#3, #9). Treat these as fresh, untainted names.
3. **No sanitizer model:** `_confine`, `path_containment.is_within`, and constant-dict allowlist lookups (`executor.py:128`) do not clear or downgrade taint (#4, #5, #8, #10, image MEDIUM). Add a "contained" downgrade (e.g. report as INFO with the guard named).
4. **Parameter-as-source over-approximation:** any parameter named `path`/`args`/`command` is a source even with zero callers or only operator callers (voice, objective_selector, the scanner itself). Use caller reachability, or exclude `tools/interpreter_trace.py`.
5. **Label rendering:** `plan.steps[0]` is printed as `plan['0']`.
6. **Severity under-rating (false-negative side):** write-then-execute (`sys.executable script`) and `schtasks /tr`, `powershell -Command`, `cmd /c` argv elements are effectively interpreter sinks but are rated "subprocess (CRITICAL if shell=True)". Agent-CLI prompts (`codex exec -- <prompt>`) are not modelled at all.

## Worktree

Removed after writing this file (see return report for the result).
