# P4 voice-phone build (2026-12-10)

Branch `feat/p4-voice-phone` (worktree `D:\jarvis-work\p4\voice-phone`, from bundle/platform `3b2c206`).
One local commit: **`2e5deb9`** "feat(p4): wire voice.turn + self_improve into build_daemon; phone sync API + PWA panel".
Not pushed. Master and other branches were not touched. No kernel files (core, security, infrastructure) were edited.
Closes AUDIT-P4-CAPABILITIES-2 issues **9** (phone side missing) and **10** (voice.turn / self_improve not wired). Issue **17** (no microphone capture code) is **not** fixed, see the limits below.

## What was built

1. **voice.turn wired into production `build_daemon`.** `tools/batch2/voice.py` gets `production_voice_loop()`. It uses the real `FasterWhisperSTT` when `faster_whisper` and `numpy` can be imported, and the real `Pyttsx3TTS` when `pyttsx3` can be imported. A turn speaks its reply, so without TTS the loop is marked unavailable. In that case `voice.turn` returns `{"ok": False, "error": "voice unavailable: faster-whisper (speech-to-text) not installed; pyttsx3 (text-to-speech) not installed"}`, and the responder is never called. On this laptop that is what happens; a test confirms it with the real import check. The responder is a real `ExecutiveAgent` over the daemon's MissionEngine and memory (its own instance, so it cannot deadlock on the API executive's lock). A voice turn started inside another voice turn is refused, to stop unbounded recursion. The tier is unchanged (voice.turn 1, voice.say 1).
2. **self_improve.* wired into production `build_daemon`.** `SelfImprover` runs over the daemon's own `ReflectionEngine`. Tiers are unchanged: propose 0, apply 3, revert 3. Production wires no approver (F-102), so apply and revert are denied ("no approver configured").
   Both pieces are configured by `jarvis_platform/batch2_wiring.py::configure_voice_and_self_improve`, which `build_daemon` calls in one place (3 lines in `__main__.py`).
3. **Phone side of sync.**
   - **API** (`api/server.py`): two new endpoints over the desktop `SyncStore`, which is the same `sync._s()` store the sync.* tools use.
     - `GET /api/sync/changes?since=N` returns `{device, changes, last_seq}`, at most 200 changes per call.
     - `POST /api/sync/changes` takes `{"changes": [...]}`, 1 to 200 changes.
   - **Rules for both endpoints:**
     - API token required, like every route (401 otherwise).
     - The per-change HMAC is checked with the existing `sync.verify`. One bad signature refuses the whole batch (400, nothing applied, a deny row written to the audit log).
     - POST is refused while halted (503).
     - One AuditLog AUTHORIZATION row is written before anything is applied. If that row cannot be written, the write is refused.
     - A change with a whole-number ts is refused, because SQLite stores ts as REAL and the signature would no longer verify at the next peer.
     - Changes dated in the future are still rejected by SyncStore.
     - With no store, or no `sync_key` secret, both endpoints answer 503 "sync unavailable: ...".
     - CORS follows the same rules as every route.
     - The LAN refusal is unchanged (it is tested).
   - **SyncStore** gains `changes_page()` and `last_seq()`.
   - **Contract:** `apps/contract/api-contract.json` gains a `SyncChange` definition and both routes. `test_api_contract_p7.py::test_sync_routes_match_contract` covers them.
   - **PWA:** a new `apps/phone/sync.js` file has no DOM code. It signs and verifies changes with Web Crypto, using the same canonical JSON as `sync.py` (sorted keys, no spaces, non-ASCII escaped as `\uXXXX`, a whole-number float written as `x.0`). `app.js` and `index.html` get a Sync panel: sync key (kept in sessionStorage only), device name, key/value, Save + push, Delete, Pull, Push outbox. Pulled changes whose signature fails are counted and never applied. `sw.js` now caches `sync.js` (cache v2).

## Tests (real counts)
- New file `tests/platform/tools2/test_voice_phone_p4.py`: **24 tests, all passing**. They cover:
  - build_daemon configures both modules;
  - voice.turn without backends returns the honest error and no mission is created (forced by a probe override, plus one run with the real import check);
  - the reply comes from the real Executive, which records the turn in memory;
  - a nested voice turn is refused;
  - self_improve.apply through MissionRunner: approver says no gives denied, no approver gives denied, approver says yes gives dispatched and the strategy changes;
  - tiers are pinned;
  - sync: round trip, bad or tampered signature or wrong key, no token or wrong token, halted, input checks, no store, CORS, build_api_context bound to the desktop store, LAN still refused;
  - `node --check` passes on app.js, sync.js and sw.js;
  - a node cross-check: signatures made by the phone verify in Python and the reverse, including non-ASCII text, a whole-number ts and a delete.
- Contract test: +1 test.
- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\p4\tmp-voicephone tests\platform`: **712 passed, 15 skipped, 2 deselected**. The baseline was 687 passed and 15 skipped; the difference is the 25 new tests.
- `node --check apps\phone\app.js` and `sync.js`: exit code 0 (node is at `C:\Program Files\nodejs\node.exe`).
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**. No scenario changed. The sim still calls build_daemon and then installs its own voice loop, self-improver and sync store.
- I did not re-run the new tests against base `3b2c206`. They import `batch2_wiring` and `ApiContext.sync_store` and call the new routes, none of which exist at base. `test_before_wiring_the_tools_say_not_configured` keeps the old "not configured" result as an explicit baseline.

## Honest limits
- **No real voice has run.** faster-whisper and pyttsx3 are not installed (no pip, as instructed). The success path is tested only with a recording fake TTS (SIMULATED). There is still no microphone capture code (issue 17): callers must supply text or audio. Interruption still happens only between sentences.
- **self_improve proposals are kept in memory** and lost on restart. Applied changes persist in the ReflectionEngine's strategy_log. Apply and revert cannot succeed in production until an approver exists (F-102).
- **Phone sync works only on this host.** The API is loopback-only until it has HTTPS (owner decision, unchanged), so a real phone on Wi-Fi cannot reach it yet. No browser test was run: the panel's JS is checked by `node --check`, and the signing code is checked through node, not in a real browser.
- **The desktop store is in-memory** (`sync._s()` uses `:memory:`), so synced changes are lost when the daemon restarts. Making it persistent is a separate decision.
- **Phone-side verification has a known gap.** A synced *value* that is a whole-number float on the desktop (for example `5.0`) reaches JS as `5`, so the phone cannot rebuild its signature: it counts the change as failed and does not apply it. Text values, which are what the phone writes, are not affected.
- The phone's outbox is kept until a push succeeds. A batch the server refuses (for example signed with the wrong key) stays in the outbox until the user clears site data. There is no clear button.
- The sync write endpoint is a data write, not a tool action, so it does not go through MissionRunner. It is guarded by the token, the HMAC, the halt check and the audit row.
