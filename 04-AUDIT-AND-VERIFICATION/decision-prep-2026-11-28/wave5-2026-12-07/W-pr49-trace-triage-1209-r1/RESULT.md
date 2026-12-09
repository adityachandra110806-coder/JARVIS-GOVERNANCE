STATUS: FINAL

# PR #49 (B6, commit 80c9f5c): triage of the 2 new HIGH interpreter_trace findings

Reviewer: Claude (independent read-only triage agent), 2026-12-09. No repo files edited, nothing committed.

## Reproduction

- PR #49 tree: D:\jarvis-work\b6 at 80c9f5c (status clean). From 01-CORE-ENGINE:
  `python -m tools.interpreter_trace .` -> exit 0, `CRITICAL: 0   HIGH: 12   total: 17`.
- Master tree: C:\Users\DELL\Downloads\jarvis-h0 at aec1c87 -> exit 0, `CRITICAL: 0   HIGH: 10   total: 15`.
- This matches the clean-clone numbers (12 vs 10). Outputs: D:\jarvis-scratch\triage49\pr49.txt, master.txt.
- A line diff of the two outputs shows the only differences are the two findings below plus the totals line.
  All 10 master HIGH findings (local_dispatcher x5, scheduling, voice, executor x3) are unchanged in #49.

## The 2 new findings

Both are in `core/safety_binding.py`, a file that #49 adds (it does not exist on master), inside
`pin_directory(path, *, writable_group=None, private=False, mount_policy=SAME_AS_ROOT)`:

| # | file:line | sink | source / taint reason |
|---|---|---|---|
| N1 | core/safety_binding.py:379 | `open` (os.open, "arbitrary file access") | `fd = os.open(path.anchor, flags)`; tainted: parameter `path` |
| N2 | core/safety_binding.py:397 | `open` (os.open, "arbitrary file access") | `child = os.open(part, flags, dir_fd=fd)`; tainted: parameter `path` (iteration over `path.parts`) |

Why they fire: the scanner is name-based. `path` is in `TAINT_NAMES` (tools/interpreter_trace.py:71-77),
so any function parameter named `path` that reaches `open`/`os.open` is reported HIGH, whatever its real origin.
There is no inter-file caller analysis.

## Code-path analysis (applies to both findings)

What the sink does: `flags = O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. Both calls open
directories read-only, one component at a time, refusing symlinks. Nothing is written, created, read
as content, or deleted at these lines. Each step then requires: owner uid 0, no group/other write
bit, not writable by a non-root caller, mount admitted by `MountWalk`, no POSIX ACL xattrs, and the
store/private mode checks. This function is the fail-closed validation primitive of the B6 fix.
It is not a model-facing file API.

Every caller of `pin_directory` in #49, with where its `path` comes from:

- `load_binding()` (safety_binding.py:506): `ANCHOR`, the hard-coded constant `Path("/etc/jarvis")`.
- `KillSwitch` HALT check (core/safety.py:387): `binding.ANCHOR` (constant).
- `SafetyBinding.anchor()` (:435): `self.manifest.parent` = `ANCHOR / MANIFEST` parent = `/etc/jarvis` (constant).
- `SafetyBinding.store()` (:438): `self.db.parent`. `db` comes from the root-owned manifest
  `/etc/jarvis/safety-manifest.json`, which is read only after `/etc/jarvis` itself is pinned and
  the file is checked as uid 0 / gid 0 / mode 0644 (:506-507). It is then canonicalised by `_absolute()`
  (string type, absolute, no `..`, no `//` prefix, no NUL) and layout-checked (:517-520: not under
  `/etc/jarvis`, not the filesystem root, witness and halt names fixed).
  This is operator/root configuration, not a model-chosen or daemon-chosen value.
- deploy/cp0708/jarvis-death-check (:58, 74, 77, 167): constants `/srv/jarvis/data`,
  `/var/lib/jarvis-interlock`, `binding.ANCHOR`.
- deploy/cp0708/jarvis-restart-block-check (:23): `binding.ANCHOR`.
- deploy/cp0708/jarvis-safety-maintenance (:59 ANCHOR; :111-112, :192 `backup`/`work` parameters):
  `fold_backup()`/`classify()` are not reachable from `main()`, which only offers offline
  `prepublication` (:326-335) and does not call `pin_directory`. They are root operator-tool helpers in any case.
- tests (test_cp0708_interlock.py:290, :405) use fixed paths or `tmp_path`. Other tests monkeypatch the function.

No caller passes a value derived from a plan, step, tool input, LLM output, or network input.
The only non-constant input (`db.parent`) is root-controlled and validated before use. Even a
hostile value would only give read-only `O_DIRECTORY|O_NOFOLLOW` opens, and those fail closed
(BindingError, then a HALT source in KillSwitch.status()) unless every component is root-owned
and not replaceable.

## Verdicts

N1 (safety_binding.py:379, os.open(path.anchor)): FALSE POSITIVE.
- Evidence: `path.anchor` is "/" for every caller (all paths are absolute constants or `_absolute()`-validated
  manifest values). The call opens the filesystem root read-only as a directory. Reported only because the
  parameter is named `path`.
- Recommendation: no action in #49. Record this triage as the disposition in the PR evidence.

N2 (safety_binding.py:397, os.open(part, dir_fd=fd)): FALSE POSITIVE.
- Evidence: `part` iterates over components of the same root-controlled path. Each open is
  descriptor-relative, read-only, `O_DIRECTORY|O_NOFOLLOW`, and comes after the ownership/mode/mount/ACL
  checks on the parent. No model- or attacker-chosen value reaches it.
- Recommendation: no action in #49.

Optional hardening (not required to clear the trace, and not a taint issue): `pin_directory` does not
reject `..` components itself. It relies on callers (`_absolute()` or constants). A one-line guard
(`if not path.is_absolute() or ".." in path.parts: raise BindingError(...)`) at function entry would make
the primitive self-contained, which matters most for the not-yet-wired maintenance helpers. Note also that
renaming the parameter to avoid the scanner's name list would hide the finding without changing the code.
I do NOT recommend that.

Scanner-side option (separate from #49): the scanner has no suppression or allowlist mechanism. A future
scanner change could recognise read-only `O_DIRECTORY` opens, or support a reviewed per-site disposition
list, so these two do not reappear in every run. That change would modify a governed tool and needs its own
review. It is not a condition for #49.

## Under PR #67's scanner (fix/interpreter-trace-readback-taint, wt-scan18 at 380a910)

I copied the scanner to D:\jarvis-scratch\triage49\scan67\interpreter_trace_pr67.py (worktree not modified)
and ran it with `python -I` from each tree's 01-CORE-ENGINE:
- PR #49 tree: `CRITICAL: 0   HIGH: 11   total: 16`; master: `CRITICAL: 0   HIGH: 9   total: 14`.
- The same two findings persist, unchanged (safety_binding.py:379 and :397, sink `open`). The only
  difference is that N2's label now also reads "iteration over path.parts[...]". The delta is still exactly
  +2 HIGH. #67 drops one master HIGH, and that drop is the same in both trees. The verdicts above
  apply unchanged. Outputs: D:\jarvis-scratch\triage49\pr49_scan67.txt, master_scan67.txt.
- Control: a copy of #49's own scanner run by file path gives the same 12 HIGH (pr49_scanb6copy.txt).

## Bottom line

The clean-clone trace on #49 has no CRITICAL findings. Its 2 new HIGH findings are name-heuristic false
positives on a read-only, fail-closed directory-pinning primitive, and their inputs are only constants
or root-owned, validated manifest values. In my assessment this meets the owner's "trace is clean" condition
once the triage is recorded. The decision is Aditya's, with the second-person check by Javed pending.
