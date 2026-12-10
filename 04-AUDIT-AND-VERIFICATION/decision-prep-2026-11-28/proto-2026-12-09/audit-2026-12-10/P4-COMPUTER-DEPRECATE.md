# P4: computer control + deprecation of capabilities duplicates + scope review

Builder: Claude (subagent), 2026-12-10. Owner decisions 9, 8 and 3 (OWNER-DECISIONS-2026-12-10.md).
Worktree: D:\jarvis-work\p4\computer-deprecate, branch `feat/p4-computer-deprecate`, from bundle/platform 3b2c206.
Commits are local only and **not pushed**. Second-person check: pending (Javed).

## Commits

| Commit | What |
|---|---|
| 1b483c9 | feat(tools): computer.screenshot/move/click/type via Windows ctypes, all tier 3 (decision 9) |
| 387dddc | chore(capabilities): mark old voice/scheduling/sync/vision/smart-home modules DEPRECATED (decision 8) |

## 1. Computer control (decision 9)

New file `01-CORE-ENGINE/jarvis_platform/tools/computer.py`. It is found by `discover_tools()` like the other tools. Actions: `computer.screenshot`, `computer.move`, `computer.click`, `computer.type`.

- **Windows built-ins only, through ctypes.**
  - user32: `GetSystemMetrics`, `SetCursorPos`, and `SendInput` with MOUSEINPUT and KEYBDINPUT. Text is sent as KEYEVENTF_UNICODE events, one down/up pair per UTF-16 unit; tab and newline are sent as VK_TAB and VK_RETURN.
  - gdi32: `CreateCompatibleDC`, `CreateCompatibleBitmap`, `BitBlt` and `GetDIBits` (32-bit top-down capture).
  - Real DLL functions get explicit argtypes/restype, so handles are never cut down to a 32-bit int.
  - The PNG is written with stdlib `zlib` and `struct` (no Pillow) into the one configured workspace root. The path is checked for containment.
- **Every action is tier 3.** MissionRunner asks for human approval. Production has no approver (F-102), so the actions are blocked there, as decision 9 intends.
- **Kill switch.**
  - Each action checks it immediately before touching the desktop.
  - click checks again before each button press.
  - type checks before every 32-character chunk. A halt part-way through returns ok False with the number of characters already typed.
  - Any exception, or any status other than `halted is False`, counts as halted (fail closed).
- **Scope** `desktop.control` was added to `DAEMON_SCOPES` with a comment citing decision 9. This was the only edit to dispatcher.py. The drift test still passes.
- **Input checks.**
  - x and y must be real ints (bool refused) inside the primary screen.
  - button must be left, right or middle; double must be a bool.
  - Text is limited to 2000 characters. Control characters (Cc) other than tab and newline are refused, as are lone surrogates.
  - The screenshot path must end in .png and stay inside the workspace.
- **Non-Windows:** every action returns `{"ok": False, "error": "computer control is Windows-only for now"}`.
- No API route was added, so the apps contract is unchanged.

### Honest limits
- **Primary monitor only.** Multi-monitor virtual desktops are not covered.
- **No DPI awareness.** The process is not made DPI-aware, because that changes the whole process. On a scaled display, coordinates and screenshots are in logical (DPI-virtualised) pixels.
- **Windows can silently block input.** Under UIPI, input from a non-elevated process into an elevated window is dropped, which shows up as a SendInput count mismatch and becomes ok False. A locked or secure desktop cannot be captured or driven.
- **The runtime kill switch is not bound yet.** The tool does not get the Runtime's own `rt.kill_switch` passed in, because that needs one line in `__main__.py build_daemon` (`computer.configure(kill_switch=rt.kill_switch)`), and another builder owns that file.
  - Until then the tool builds a `core.safety.KillSwitch` from the same environment variables the Runtime uses (JARVIS_HALT_FILE, JARVIS_SAFETY_DB, JARVIS_DATA). It therefore sees the halt file and the persisted DB flag. A trip through the API writes that DB flag, and a test covers this.
  - It does not see another KillSwitch object's in-memory-only latch. This is a **follow-up for the __main__ owner**.
  - MissionRunner's own kill-switch gate still runs before every dispatch.
- **The real tests cover screenshot only.** Real clicks and typing were never exercised, on purpose; all input tests use a fake user32.

### Tests: `tests/platform/tools1/test_computer_p4.py` (39 tests)
- Fake user32/gdi32: click sends SetCursorPos and then LEFTDOWN/LEFTUP (correct INPUT size); right double-click; unicode, tab/newline and emoji surrogate-pair key events; move.
- INPUT struct size equals the Win32 value (40 bytes on x64).
- A halted kill switch, or one that cannot be read, blocks all four actions before any call to user32 (log empty).
- type re-checks between chunks and stops after 2 chunks.
- Out-of-bounds or wrongly typed coordinates are refused; bad text, bad button and a screenshot path escaping the workspace are refused.
- On non-Windows the honest message is returned.
- In the real ToolDispatcher all four are tier 3 with scope desktop.control, and a step marked tier 2 is refused.
- Through the real `core.mission_runner.MissionRunner` with **no approver**, all four steps are **denied** and nothing is sent.
- A real `Runtime.kill_switch.trip()` blocks a click.
- **One real test:** `test_REAL_screenshot_writes_valid_png` captures the real screen. It checks the PNG signature and that the IHDR width and height equal GetSystemMetrics. It is skipped when there is no interactive desktop (OpenInputDesktop fails). It **ran and passed** on this laptop.

## 2. Deprecated capabilities duplicates (decision 8)

Each file below gets a DEPRECATED first docstring line and `warnings.warn(..., DeprecationWarning, stacklevel=2)` at import, naming its replacement. Files, tests and behaviour are otherwise unchanged; CRLF line endings are kept.

| Old module | Replacement |
|---|---|
| capabilities/voice.py | jarvis_platform.tools.batch2.voice |
| capabilities/scheduling.py | jarvis_platform.tools.batch2.scheduling |
| capabilities/scheduling_demo.py (in-memory demo of scheduling) | jarvis_platform.tools.batch2.scheduling |
| capabilities/cross_device_sync.py | jarvis_platform.tools.batch2.sync |
| capabilities/cross_device_sync_server.py (entry point for the above) | jarvis_platform.tools.batch2.sync |
| capabilities/image_understanding.py | jarvis_platform.tools.batch2.vision |
| capabilities/video_understanding.py | jarvis_platform.tools.batch2.vision |
| capabilities/smart_home.py | jarvis_platform.tools.batch2.smarthome |

Not deprecated: messaging_whatsapp (reused by whatsapp.probe), documents, research, security_assistant, deployment, product_memory, reflection, local_dispatcher, demo_harness.

- `capabilities/local_dispatcher.py` and `demo_harness.py` are capabilities-layer code, not jarvis_platform. They still import the deprecated modules, so they now raise the warning. That is expected and was left alone.
- No test needed a warning filter. pytest only lists the warnings in its summary.

New test file `tests/platform/core/test_deprecated_capabilities_p4.py` (9 tests):
- An AST scan of every jarvis_platform .py file finds no import of a deprecated module. It checks static imports and `capabilities.*` string literals.
- The scan must also find the known `whatsapp.py -> capabilities.messaging_whatsapp` reuse, which proves the scan works.
- Each deprecated module warns on a fresh import and names its replacement. The original module object is put back afterwards.

## 3. Scope review (decision 3 follow-up)

`SCOPE-REVIEW-31.md`, in this folder, has a table of every scope, the tools that need it, what it allows, and a keep/trim/split/merge suggestion for Aditya. No code was changed for this item.
- Decision 3's "29 scopes" is out of date: base 3b2c206 already had 31, and this branch makes it 32.
- **Notable:** `vision.describe_*` sends workspace files to a remote API at tier 0 under the scope `fs.read`.

## Verification (real counts, run from 01-CORE-ENGINE)

- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\p4\tmp-computer tests\platform`: **735 passed, 15 skipped**, 2 deselected. Base was 687 passed, 15 skipped; the +48 are 39 computer tests and 9 deprecation tests.
- Affected capabilities tests: `capabilities\tests tests\test_f092_unauth_drain.py tests\test_fable_periph_capabilities_validation.py tests\test_review_regressions.py`. Result: **442 passed, 6 skipped, 2 failed**.
  - Both failures are `test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`, reported as **XPASS(strict)** for the known F-122 xfail in capabilities/local_dispatcher.py. That is the known master-red item ("master red (F-122 xfail)").
  - This branch does not touch local_dispatcher.py. The failure is not caused by it, and it was left alone. Re-running it on unmodified 3b2c206 was not done here.
- `python -m jarvis_platform.sim run-all`: **[SIMULATED] 41/41 PASS; safety 14/14**.
