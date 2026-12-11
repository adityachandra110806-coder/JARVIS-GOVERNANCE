# FINDING CANDIDATES: Phase 4 (lane F3)

- Written by: Claude agent, lane F3, 2026-12-11. Source tree: `D:\jarvis-work\m1\p4f3` (branch `m1/kernel-deny`, from `integrate/m1-night-shift` c488431).
- Status of both items: **CANDIDATE, not registered, not fixed.** No gate or containment code was changed for either. Each needs an owner decision before it gets a FINDINGS.md number or a fix.
- Paths are relative to `01-CORE-ENGINE/`. Line numbers are from the tree above.

---

## Candidate 1: `core/f108_clock.py` two-step latch race (fail-closed, availability only)

**Location**
- `core/f108_clock.py:87-103` `_Latch.observe(tick)`: holds `_lock` only for the compare and update.
- `core/f108_clock.py:351-356` `open_now`: calls `sample()`, then `wall_now()`, then `release_open(...)`, which reaches `_latch().observe(now.tick)` at `:322`.
- `core/f108_clock.py:359-375` `parent_boot_open`: `sample()` at `:365`, `_latch().observe(now.tick)` at `:371`.
- In both paths the clock is read outside the latch lock and observed later.

**Evidence**
- `REVIEW-wp00b.md` finding 1 (independent Opus review, SHOULD-FIX, "register as a finding; do not fix in this WP"). It names the interleaving:
  1. Thread A samples t1 and is preempted.
  2. Thread B samples t2 > t1 and observes it (high-water = t2).
  3. Thread A observes t1 < high-water. `_closed = True`.
  4. The latch is per process and never re-opens.
- `SPOTCHECK-fixes.md`, wp00b row 1: DEFERRED-OK, "Needs registering as a finding plus an owner decision"; also item 5 of its "Still BLOCKING" list.
- `REVIEW-wp00b.md` focus question 3 and finding 8: the WP-00b timing-test fixes exist because in-process test threads share one latch; the old f109 test closed the process latch for every later test. So the mechanism has been seen in tests, not only reasoned about.
- I read the code at the lines above and it matches the review. I did not write a reproducer (the brief said: note only).

**Impact**
- Fail-closed. A closed latch never opens a release, so this is **not a safety bypass**.
- It is a permanent loss of availability for that process: every later `open_now` / `parent_boot_open` returns False, which surfaces as "route deadline elapsed" or "release fence closed" until the process restarts. Nothing in the error says the latch was closed by a race, so it would be hard to diagnose.
- Reachability today, per the review: none in production. No `threading` use in `core/f108_*.py`; parent, launcher and worker are separate processes; the worker calls `open_now` in its main thread only; `core/continuous_cycle.py:439` is single-threaded; no `jarvis_platform` code calls `supervise` or `run_one_continuous_cycle`. I did not re-run those greps.
- Latent risk: a threaded daemon that runs two supervisions or cycles in one process. The M1 platform daemon already has several threads (API, halt watcher), so the distance to a threaded caller is small.

**Suggested fix (not applied)**
- Option A: sample under the latch lock, e.g. `_Latch.sample_and_observe(reader)` holding `_lock` across `reader()` and the compare, used by both `open_now` and `parent_boot_open`. The lock then serialises clock reads, so samples are observed in the order they were taken.
- Option B: keep the code, and document plus assert a one-thread-per-process invariant for these two functions.
- Either way add a two-thread regression test on a `FakeClock` (each `FakeClock` has its own latch, so the test stays isolated).
- Test collision to expect: WP-00b's autouse `fresh_process_latch` fixtures patch `f108_clock._PROCESS_LATCH` by name.

**Owner decision needed**
1. Register as a kernel finding? Suggested severity: Low/Medium, availability, fail-closed.
2. Option A (protected-file change with a Decision record) or Option B (documented invariant)?
3. Must it be settled before any multi-threaded caller of F-108 is built? The reviewer recommends yes. Note Decision 42 freezes F-108 off the product path, which lowers the urgency.

---

## Candidate 2: Linux containment read roots include all of `/usr`

**Location**
- `jarvis_platform/tools/_containment_boot.py:927-932`:
  - `install_dirs = [sys.prefix, sys.base_prefix, sys.exec_prefix, sys.base_exec_prefix]`
  - `runtime = install_dirs + [dirname(sys.executable)] + absolute sys.path entries`
  - `read_roots = roots(read_cfg + runtime + [this file]) + write_roots`
- `roots()` (`:919`) drops only a whole filesystem root. `/usr` is not one, so it is kept.
- This is platform code, not a kernel gate. It is the app-level guard, which the brief labels "best-effort, not a boundary".

**Evidence**
- `RESULT-wp00a.md`, "Risks and findings for the lead": on Ubuntu `sys.prefix` is `/usr` and the hook treats the install prefix as a read root. "World-readable system files only, but wider than on Windows. Not changed here (tightening could break zoneinfo/locale reads and needs its own Linux runs). Worth a finding."
- `REVIEW-wp00a.md` finding 5 (NIT, for the lead): register it as a finding; do not fix it in that WP.
- `FIX-wp00a.md` finding 5: DEFERRED (lead).
- I confirmed the code path by reading the lines above. **I did not run anything on Linux.** That `sys.prefix == /usr` for the Ubuntu 24.04 system interpreter is taken from the WP-00a result and is standard for a distro Python; in a venv, `sys.prefix` is the venv but `sys.base_prefix` is still `/usr`, so a venv does not narrow it.

**Impact**
- A contained child (`python -I` under the audit hook) may read anything under `/usr` that the daemon user can read: `/usr/bin`, `/usr/lib`, `/usr/share`, `/usr/local` and other software installed there, not only the Python runtime.
- Read only. Write roots and the extension-module allowlist (`:941-948`, lib-dynload only) are not widened by this.
- Secrets normally live in `/etc`, `/home`, `/srv` and `/var`, which are outside `/usr`, so the direct exposure is low. The risks are (a) site-specific material an admin placed under `/usr/local`, and (b) the read set being much wider on Linux than the documentation and the Windows behaviour suggest.
- On Windows the install prefix is the Python install directory, so the same code is narrow there. The asymmetry is the finding.

**Suggested fix (not applied)**
- On POSIX, when a prefix is a shared system directory (`/usr`, `/usr/local`), replace it with the specific runtime paths: `<prefix>/lib/pythonX.Y`, `lib-dynload`, the interpreter's real path, and the named data directories that are really needed (`/usr/share/zoneinfo`, locale data), found by Linux runs.
- Prove it with regression tests on the Linux clone runner: a contained child cannot read `/usr/bin/<x>` or `/usr/local/<marker>`, while stdlib imports, `zoneinfo` and locale still work.
- Until then, state the limit in the "WHAT THIS DOES NOT DO" docstring of `_containment_boot.py`.
- With the container sandbox (WP-04) as the real boundary, the container image decides what `/usr` holds, which reduces the impact there. The host path (no sandbox, labelled best-effort) keeps the wide read set.

**Owner decision needed**
1. Register as a finding? Suggested severity: Low, confidentiality, app-level guard only.
2. Tighten now (needs Linux runs; risk of breaking zoneinfo/locale reads), or accept and document, relying on the container sandbox as the boundary?
3. If accepted: confirm the wording, so that no document says the contained child's reads are limited to "the runtime's own directories" on Linux.
