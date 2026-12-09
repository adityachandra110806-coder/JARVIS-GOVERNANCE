# Fixes for the independent review (REVIEW-FIXES-1210.md), 2026-12-10

- Branch `fix/platform-audit-1210`, worktree `D:\jarvis-work\audit\wt-integrate`. Before: HEAD `7527a42`. After: HEAD `3b2c206` (5 local commits).
- Fixer: Claude agent. Commits are local only. Nothing was pushed, and master and other branches were not touched. No installs, no network, no Codex.
- **Kernel untouched.** `git diff c888993 HEAD -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure` is empty.
- No check was weakened and no auto-approve was added. The only classification change makes more results final: a possible side effect is now non-retriable.

## Results per problem

| # | Sev | Status | Commit | What changed |
|---|---|---|---|---|
| 1 | Medium | FIXED | `317f8cd` | See "Problem 1" below. |
| 2 | Low | FIXED | `b45d70f` | `objection_log` (string, required) added to `GET /api/state` in `apps/contract/api-contract.json`. Desktop: `State.objection_log` in `api.ts`, a header pill `objection log: <status>` in `App.tsx` (green when ON, red otherwise), and a value in `mock.ts`. Phone: `app.js` starts the status block with `objection log: <status>` and includes the field in the JSON. |
| 3 | Low | FIXED | `da72d86` | `daemon.py`: one helper, `_audit_objection_log_off()`, is called from both `start()` and `authorize_missions()`. It only records and never blocks. |
| 4 | Low | FIXED | `317f8cd` | `tools/dispatcher.build_production_daemon()` now calls `__main__.production_dispatcher()`. There is one source of truth: build tools included, `principal=daemon_principal()`. |
| 5 | Low | FIXED | `c492125` | Sim F17 has a new check (details below). |
| 6 | Low | FIXED | `3b2c206` | The literal TAB in the `tier3/build/tools.py` docstring is now `(tree_digest)`. The file has 0 TABs. |

### Problem 1: an UNCONFIRMED WhatsApp send is final

- **`tools/outcome.py`:**
  - New exception `ToolOutcomeUnknown`, added to `NON_RETRIABLE_ERRORS`.
  - `check_result` raises it before any other classification when an `ok: False` result has `delivery == "UNCONFIRMED"`, `side_effect_unknown: True` or `final: True`.
- **`mission/engine.py`:** an outcome-unknown step ends the mission FAILED and is not retried.
  - The reason reads: `step N outcome unknown (not retried; check the result, e.g. check the chat, before retrying): ToolOutcomeUnknown: ... check the chat before retrying ...`
  - It records an `UNRESOLVED_UNCERTAINTY` objection. It is not labelled as a refusal.
- **`tools/batch2/whatsapp.py`:**
  - Any exception from the Enter press onwards raises `DeliveryUnknown`. This covers `deliver()` polling, and `ctx.close()` or teardown after the message was submitted.
  - `_send` reports such a send as `delivery: UNCONFIRMED, side_effect_unknown: True` with the "check the chat before retrying" text.
  - A close error after `deliver()` has already decided keeps that decision.
  - A failure before Enter is still a plain failure.

### Problem 5: sim F17 check

The new check requires that git really ran and failed with its own return code:
- The raw `terminal_read` results that `RecordingDispatcher` records must all have an int, non-zero `returncode`.
- 128 must be among them.
- stderr must contain "not a git repository".

The old check (`state == failed`) is kept as well.

## Tests that fail before the fix and pass after

To get the "before" result, I temporarily put the HEAD (`7527a42`) versions of the 5 changed source files back, ran the new tests, and then restored the fixed files.

| Test | Before | After |
|---|---|---|
| `test_unconfirmed_send_is_attempted_once_and_never_revised` (real `build_daemon`, real MissionRunner and ToolDispatcher, approver approves everything, planner revises) | FAILED: `assert 3 == 1`. The message was sent **3 times**. | PASS: sent exactly once, planner called once, `retries == 0`, mission FAILED with "check the chat before retrying". |
| `test_build_production_daemon_uses_the_production_dispatcher` | FAILED: the action sets differ (build tools missing). | PASS |
| `test_standalone_api_writes_the_audit_row_when_off` | FAILED: no row written. | PASS |

Other new tests:
- **Problem 1:** classification of all three markers, the real tool's UNCONFIRMED result, an exception after Enter, a close error after Enter, and a failure before Enter that stays plain.
- **Problem 3:** no OFF row when the log is ON.
- **Problem 2:** `test_objection_log_status_is_in_the_contract_and_shown_by_both_apps` checks the contract, the live server response and both apps.

The problem 2 test was not run against the old code. Problems 5 and 6 have no separate unit test: F17 is itself the check, and the TAB fix is cosmetic.

## Verification (from `01-CORE-ENGINE`)

- **Platform tests:** `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-fix-review\full tests\platform`
  - Before: 677 passed, 15 skipped.
  - After: **687 passed, 15 skipped, 2 deselected**. The +10 are the new tests; nothing regressed.
- **Sim:** `python -m jarvis_platform.sim run-all` gives **41/41 PASS, safety 14/14**, run at the final HEAD.
- **Apps:**
  - `node --check apps/phone/app.js`: OK.
  - The contract JSON parses.
  - No TypeScript compiler is available (no npm install). The TS and TSX edits are a single type field and a JSX `<span>` with a comment, which I checked by reading them.
- **Kernel suite:** not run, as instructed. The lead runs it.

## Notes

- The new `final: True` / `side_effect_unknown: True` markers apply only to `ok: False` results. No other tool sets them today.
- Whether WhatsApp Web's message list keeps the bubble count reliable is still UNCONFIRMED, as the review says; this fix does not change the evidence logic.
- Backups of the fixed files used for the before/after check are in `D:\jarvis-work\audit\tmp-fix-review\bk`. That is scratch and can be deleted.
