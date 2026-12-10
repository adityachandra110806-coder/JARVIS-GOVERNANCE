# REVIEW-B6-FIX-074eaab

Independent read-only review (Claude, Opus 5.5), 2026-12-10.
Subject: `git diff 0bf5eda 074eaab` on fix/b6-rebase-1210 (worktree D:\jarvis-work\pr-ready\b6).
Inputs: REVIEW-B6-REBASE-1210-A.md / -B.md fixes, owner Decision 13 (OWNER-DECISIONS-2026-12-10.md).
Scratch: detached worktree D:\jarvis-work\scratch\rev-074eaab (removed after; `git worktree list` clean).

## Verdict: PASS-WITH-NITS

No finding changes a verdict, a blocker count or a fail-closed outcome. Nits are a test gap,
runbook wording, and the fact that the Decision-13 symlink tests cannot run on this Windows host.

## 1. core/bootstrap.py (PROTECTED): wording-only claim, verified

Reasoning against core/bootstrap.py:327-352 (074eaab):

- **Same blocker count.** The refusal set is still decided only by `_resolve_state_path` raising,
  deduplicated by name (first occurrence wins, as before). Each refused name still produces exactly
  one blocker; only the text chosen per entry differs. `checks["state_paths_absolute"] = not
  state_path_refusals` is unchanged in meaning (list of tuples instead of names, same emptiness).
- **Same GO/NO-GO.** The relabel only changes a string; `go` is derived from blockers/checks as
  at 0bf5eda. Every state that was NO-GO is still NO-GO (the "unavailable" cases also carry
  `kill switch halted` and `safety binding ... unverified` blockers, asserted by the new test).
- **A real bad value is never hidden.** The "unavailable" label requires BOTH `value is None`
  (line 344) AND the per-row condition. A relative, blank, whitespace or NUL-bearing string is not
  None, so it always gets "state path not absolute". Only JARVIS_SAFETY_DB and JARVIS_AUTONOMY_DB
  rows can carry a label; DATA and both HALT rows are hard-wired to None.
- **Conditions:** `safety_unbound` is True only when `KillSwitch.bound_paths is None`, which
  (core/safety.py:326-335) happens only when `binding.load_binding()` raises (root-owned fixed
  manifest under /etc/jarvis). An env override that differs from the manifest does NOT make it
  None: `bound_paths` is assigned at safety.py:329 before `_check_overrides` raises, so the
  switch keeps the absolute manifest db_path (no state-path refusal at all; halts via binding).
  `autonomy_unopened` needs `self.autonomy is None` plus a constructor-set `_store_blocker`.
  Env values are validated absolute at Runtime construction (bootstrap.py:191-199) before
  anything else, and the env is root-controlled anyway. No attacker-controlled env value can
  turn a bad value into an "unavailable" label, and even if it could, the verdict is unchanged.

## 2. tests/test_halt_parent.py

`_halt_cause()` (lines ~139-146) asserts fail-closed, extracts exactly one
`cannot verify protected HALT: <cause>` segment (`len(causes) == 1`) and returns it. Callers
compare to exact emulated-pin texts or require path-specific content. These do pin the cause:
I traced each expected text to its source (tests/_cp0708_service_worker.py:37-40 `check_file`,
:62-67 `test_pin`; core/safety_binding.py:293-300 `checked_open` lstat-checks before opening,
so a HALT symlink yields "test path is not a unique regular file", not an ENOENT). Missing-anchor
and permission tests now require the anchor path and forbid the `anchor/HALT` path in the cause:
stronger than before. No test was weakened; renames match Decision 13; the symlink-to-file test
also asserts `HaltSource.HALT_FILE not in st.sources`.

## 3. test_bootstrap_state_paths.py

- The restored `/etc/jarvis/HALT` assertion spies `_resolve_state_path` and checks the literal
  tuple `("JARVIS_HALT_FILE", "/etc/jarvis/HALT", "HALT_FILE")` was validated: real coverage, not
  tautological (it would fail if the default changed or validation were skipped).
- The runpy test runs `core.bootstrap` as `__main__` in a child (asserting it was not pre-imported),
  so `if __name__ == "__main__": raise SystemExit(main())` (bootstrap.py:449-450) is actually
  executed; it checks armed output, then halted output after the operator creates HALT. Real
  coverage of the entry point under the emulated enrollment (not a literal `python -m` child,
  which the docstring states honestly).
- New unbound-switch tests assert NO-GO, `state_paths_absolute is False`, exact state blockers,
  and that a relative value still reads "not absolute". Good.

## 4. HARDWARE_RUNBOOK.md (lines 155-160)

Accurate in substance: `pin_directory` walks every component with O_NOFOLLOW
(safety_binding.py:373-383), so a symlinked /etc or /etc/jarvis fails closed, and a HALT symlink
fails the regular-file check. See nit F-2 on "permanently".

## Findings

| # | Severity | Location | Scenario |
|---|---|---|---|
| F-1 | Low (test gap, verdict-neutral) | tests/test_bootstrap_state_paths.py:421-424 | Mutation `safety_unbound = True` (label any None safety db_path as "unavailable", even on a BOUND switch) SURVIVES all 309 tests in test_bootstrap*.py. The missing-attribute parametrization covers `halt_file` and `autonomy.db_path` but not `kill_switch.db_path`, so the "bound switch, db_path None -> not absolute" branch is untested. The equivalent autonomy mutation is caught. Suggest adding `("kill_switch.db_path", "JARVIS_SAFETY_DB")` to that parametrize. |
| F-2 | Nit (docs) | 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md:158-160 | "halt permanently" overstates: the process latch (safety.py:402-411) lasts for the process; after restart the condition is re-checked and it halts again only while the symlink remains. Suggest "halts FAIL_CLOSED and stays halted until the symlink is replaced by a real directory/file and the service is restarted". Optionally mention that the flag must also be a single-link root:root 0644 file (a hardlinked or wrong-mode HALT also fails closed). |
| F-3 | Info (coverage on this host) | tests/test_halt_parent.py (4 tests) | `test_dangling_halt_symlink_fails_closed`, `test_dangling_parent_symlink_fails_closed`, and both renamed Decision-13 tests skip on this Windows host (WinError 1314, no symlink privilege). Their new cause assertions are verified here by code tracing only; they should be confirmed on Linux (Gate B VM / CI) before merge. |
| F-4 | Nit | tests/test_halt_parent.py `_halt_cause` | Splits detail on "; ". An OS error text containing "; " would truncate the cause; that makes an exact-match test fail (not pass falsely), so it is safe. |

## Mutation results

1. Requested mutation: line 344 `(name, unavailable if value is None else None)` -> `(name, unavailable)`
   (relative value labelled "unavailable"): **KILLED** by
   `test_preflight_unbound_switch_still_refuses_relative_path[kill_switch.db_path-JARVIS_SAFETY_DB]`
   (1 failed, 308 passed).
2. Extra: `safety_unbound = True; autonomy_unopened = True`: **KILLED** by
   `test_preflight_state_paths_check_refuses_missing_attribute[autonomy.db_path-JARVIS_AUTONOMY_DB]`.
3. Extra: `safety_unbound = True` only: **SURVIVED** (309 passed) -> F-1.
Mutations were applied in the scratch worktree only and reverted before removing it.

## Counts

From 01-CORE-ENGINE, `python -m pytest -q tests/test_halt_parent.py tests/test_bootstrap.py
tests/test_bootstrap_state_paths.py tests/test_h0.py --basetemp <scratch>`:
**412 passed, 8 skipped, 0 failed** (33 s). Skips: 4 symlink-privilege (test_halt_parent),
2 F-115 R4 Linux-gated, 1 Linux special file, 1 test_h0 symlink privilege.
