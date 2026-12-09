# FIX-P4B: fixes for AUDIT-P4-CAPABILITIES-2 (batch2 tools)

Fixer: Claude agent, 2026-12-10. Worktree `D:\jarvis-work\audit\wt-fix-p4b`, branch `fix/platform-audit-p4b` (base `c888993`).
Commit: **`8b9b4f6`** (one local commit; not pushed; no other branch or worktree touched).
Owner decisions applied: `OWNER-DECISIONS-2026-12-10.md` (tier-2 allowlist, UNCONFIRMED = ok False, legacy bad rows marked failed, no sim edits by the fixer).
Paths are relative to `01-CORE-ENGINE/`.

## 1. Result in one paragraph

All seven requested fixes are in and tested with fakes. The kernel suite is unchanged against the baseline. The platform suite has 2 failures, both caused by sim scenario F12, which needs a sim edit the lead will make (section 4). Nothing here was run against a real backend: no real WhatsApp, Home Assistant, Anthropic API, camera or phone.

## 2. Test counts (real runs, from `01-CORE-ENGINE`)

| Suite | Before (c888993) | After (8b9b4f6) |
|---|---|---|
| `tests\platform` | 411 passed, 12 skipped, 2 deselected | 459 passed, **2 failed**, 12 skipped, 2 deselected |
| Kernel (`--ignore=tests\platform`) | 2034 passed, 2 failed, 16 skipped, 21 deselected, 26 xfailed | 2034 passed, 2 failed, 16 skipped, 21 deselected, 26 xfailed |
| New file `tests\platform\tools2\test_tools2_audit_p4b.py` | 49 failed, 1 passed (against unfixed code) | 50 passed |

- The 2 platform failures are `test_sim_runall_p7.py::test_feature_scenario_passes[F12]` and `::test_report_is_tagged_and_lists_gaps` (fails only because F12 fails). Both go away with the F12 sim edit in section 4.
- The 2 kernel failures are the pre-existing F-122 `XPASS(strict)` cases (`test_write_file_wraps_every_os_error[AUX:]`, `[sub/AUX:]`), the same before and after.
- Commands: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-fix-p4b tests\platform` and `... --basetemp D:\jarvis-work\audit\tmp-fix-p4bb --ignore=tests\platform`. Logs: `D:\jarvis-work\audit\fix-p4b-*.log`.
- Old tests changed (`test_tools2_p4.py`, 2 tests): the fake WhatsApp sender now returns `whatsapp.SENT`; the sync transport test configures `peer_url="https://p"`. Both follow the new contracts.

Auditor's probe re-run on the fixed code:

| Probe | Before | After |
|---|---|---|
| `hang` | child still alive after 10 s | returns in 0.2 s; `repeat_s=1e-9` refused at creation |
| `poison` | both reminders stuck pending, TypeError each call | bad add refused; good reminder fires |
| `smarthome` | 6/6 tier-3 calls went through `smarthome.control` | 6/6 refused ("requires tier 3"), 0 POSTs |
| `sync` | future ts applied and pinned the value; empty key accepted | future ts `rejected`, later real edit `applied`; empty key raises ValueError |

## 3. Issue by issue

| # | Audit issue | Status | What changed |
|---|---|---|---|
| 1 | Scheduler infinite loop | **Fixed** | `scheduling.py`: `repeat_s` validated in `Scheduler.add` (a number, finite, 60 s to 10 years; numeric strings accepted). `next_due()` computes the next time arithmetically; there is no loop. `due` and text are validated too. |
| 2 | One bad row blocks all reminders; error swallowed | **Fixed** | `check_due` handles each row in its own try/except. A bad row is marked `failed`, not fired (owner decision), listed in `Scheduler.last_errors`, and published as `schedule.error`; other rows still fire. `daemon.py` tick: errors go into `res["scheduler_error"]`; a `check_due` exception is published as `schedule.error` once per distinct error; the tick stays alive. `scheduling.check_due` tool returns `errors`. |
| 3 | Smart-home tier bypass | **Fixed** | `smarthome.py`: `required_tier()` looks at the service domain, the service and every target (`entity_id` str or list, `data.entity_id`, `data.target`). Tier 2 only for light, switch, fan, media_player, input_boolean. Tier 3 for generic domains (homeassistant, script, button, scene, automation, group), area/device/floor/label targets, unknown `target` keys and unknown domains. No target or a malformed target is refused. Entity ids use `fullmatch`, so `all` and comma lists are refused. |
| 4 | WhatsApp headless default | **Fixed (fake-tested only)** | `whatsapp.py`: headed by default. Headless aimed at `*.whatsapp.com` is refused before any browser launch with "headless browser is rejected by WhatsApp Web ... run the daemon under Xvfb". Headed on Linux without DISPLAY is refused with an Xvfb message. Headless stays allowed only for a non-WhatsApp `base_url` (local test page). |
| 6 | WhatsApp reports ok without evidence | **Fixed (fake-tested only)** | `deliver()` focuses the box, checks the text was prefilled (else raises, Enter never pressed), presses Enter, then needs a new `div.message-out` bubble, no pending clock icon and an empty compose box. Otherwise `UNCONFIRMED`, returned as ok False with "check the chat before retrying". An injected sender must return `whatsapp.SENT`. The selectors have never been checked against live WhatsApp Web. |
| 7 | `sync.push` to any URL | **Fixed** | `sync.py`: push and pull go only to the one configured peer (`JARVIS_SYNC_PEER_URL`, `SyncStore(peer_url=...)`, `set_peer()`). A step may omit `url` or repeat the configured one. https required; http only for a loopback host with `allow_loopback_http=True`. URLs with credentials are refused. |
| 8 | Future timestamp wins forever | **Fixed** | A change more than 300 s ahead of the local clock is `rejected` (reject, not clamp: clamping would break the signature). Non-numeric, NaN or infinite `ts` is rejected. |
| 12 | `vision.look` at tier 2 | **Fixed** | Tier 3. `describe_image` / `describe_video` stay tier 0. |
| 14 | Stale BUILD-NOTES | **Fixed for batch2** | `batch2/BUILD-NOTES.md` rewritten to match the code. `tools/BUILD-NOTES.md:5` is **deferred**: outside batch2 and likely edited by the P4-A fixer. |
| 15 | Empty HMAC key; unsigned extra fields; push returns only a count | **Partly fixed** | Empty key refused in `SyncStore`; production secret must be at least 16 bytes. Extra fields: **not a bug** (only the signed fields are stored; extras are dropped). Returning the last seq from push: **deferred** (feature). |
| -- | Raw exceptions (item 7 of the brief) | **Fixed** | `_common.safe`: a missing parameter now reads "missing required parameter: X" instead of `KeyError: 'X'`. `sync.apply` returns `rejected` for malformed input instead of raising. `sync.apply` tool refuses a non-list `changes`. `sync.pull` tolerates a non-dict response body. ICS import uses "event" for an empty SUMMARY. |

Deferred, as instructed or out of scope:

| # | Issue | Why |
|---|---|---|
| 5 | No batch2 capability has completed a real task | Needs real backends and accounts; unchanged. |
| 9 | No phone-side app | Deferred by the brief. |
| 10 | `voice.turn` / `self_improve.*` not wired in `build_daemon` | Deferred by the brief (`__main__.py` is off limits). |
| 11 | Batch2 tiers not in `core/tool_registry.py` | Deferred by the brief (kernel file). `vision.look` = 3 is therefore still self-declared. |
| 13 | A fired reminder only reaches the bus / SSE | Feature work. |
| 16 | Home Assistant default URL is plain http | Changing the default could break a working LAN setup; noted in BUILD-NOTES. Owner decision needed. |
| 17 | No microphone capture | Deferred by the brief. |
| 8 (part) | Equal-timestamp ties broken by device name | Unchanged; any deterministic tie-break has a winner. |
| -- | Duplicate `capabilities\` modules, GUI control | Deferred by the brief. |

## 4. Sim edits the lead needs to make (not made here)

| Scenario | State now | Why the new behaviour is correct | Exact edit |
|---|---|---|---|
| **F12** sync | **FAIL** (push/pull refused: "no sync peer configured") | A step must not choose where the whole synced store is sent; the destination is operator config. | `sim/harness.py`, right after `self.phone = self._svc("phone", ...)`: add `sync._S.set_peer(self.phone.url + "/sync", allow_loopback_http=True)`. |
| **F10** WhatsApp | PASS, but misleading and about 15 s slower | The sim page shows no outgoing bubble, so `whatsapp.send` now returns ok False / `UNCONFIRMED`. The scenario only checks mission state and the simulator's inbox, so it still passes. | `sim/services.py` `_WA_PAGE`: after the `log` line inside the Enter handler add `const b = document.createElement('div'); b.className = 'message-out'; b.textContent = text; document.body.insertBefore(b, document.querySelector('footer'));`. In `http_fallback_sender`, `return "SENT"` after the POST succeeds. Optionally add to F10: `c.expect(result_of(s, "whatsapp.send").get("delivery") == "SENT", ...)`. |
| **F04** webcam | PASS; evidence text is stale | `vision.look` is tier 3 now; the sim operator approves both captures. | `sim/scenarios.py` F04: change `"mission done (tier 2 steps)"` to `"mission done (tier 3 steps, SIMULATED operator approved)"`; optionally add `c.expect(len(s.operator.asked) == 2, ...)`. |
| `test_report_is_tagged_and_lists_gaps` | FAIL | Fails only because F12 fails. | None beyond the F12 edit. |

F07, F08, S06, S07, S11 were re-run and pass unchanged.

## 5. New observation (not fixed, outside my scope)

A mission step is marked done even when the tool returns `{"ok": False}`. Evidence: with the push refused, F12 still records "ok: push mission done"; F10 reports the mission done while `whatsapp.send` returned `UNCONFIRMED`. The refusals in this fix set are honest in the tool result, but the mission state will not show them. This lives in the mission engine / dispatcher path, which I was told not to modify. Candidate issue for the lead.

## 6. Behaviour changes callers should know

- `whatsapp.configure(sender)`: the sender must return `whatsapp.SENT` to get ok True. A sender returning None now yields ok False / `UNCONFIRMED`.
- `SyncStore.push(url=None, ...)` / `pull(url=None, ...)`: need a configured peer. Production reads `JARVIS_SYNC_PEER_URL` (a new environment variable; not yet in `jarvis.env` documentation).
- `smarthome.control` refuses anything outside the five allowlisted domains; planners must use `smarthome.secure` (tier 3) for climate, vacuum, scripts, scenes, areas and devices.
- `Scheduler.add` raises ValueError for `repeat_s` under 60 s. Rows can now have state `failed`.
- Daemon tick result may carry `scheduler_error`; new bus event type `schedule.error`.
