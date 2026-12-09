STATUS: FINAL

# Scanner audit of the 8 combined PR heads (2026-12-10)

Method: detached worktree per head under D:\jarvis-scratch\audit8\<N>, `python -m tools.interpreter_trace .` run from 01-CORE-ENGINE. All worktrees removed afterwards. Counts are the tool's own summary line. The tool exits 0 on every head (no incomplete scans, no CRITICAL).

| Head | PR | Exit | CRITICAL | HIGH | total |
|---|---|---|---|---|---|
| master aec1c87 | - | 0 | 0 | 10 | 15 |
| ccb1f40 | #79 F-146 | 0 | 0 | 10 | 15 |
| 6285d57 | #80 docs | 0 | 0 | 10 | 15 |
| 1f18c10 | #81 path safety | 0 | 0 | 10 | 15 |
| 1d5df91 | #82 recovery lock | 0 | 0 | 10 | 15 |
| b4a6a1e | #83 B6 | 0 | 0 | 12 | 17 |
| 2bdd8a3 | #84 platform | 0 | 0 | 14 | 25 |
| 6087fc1 | #85 scanner | 0 | 0 | 9 | 14 |
| ed3db74 | #86 tests/CI | 0 | 0 | 10 | 15 |

Note: #81 head is 1f18c10 (the F-144 tip); the F-115 commits (58f2f60 + c0a143e) named in its body were not in the head at audit time. Re-run if the head moves.

## NEW HIGH sites relative to master (matched by file + function + sink; line numbers shift)

Master baseline (10 HIGH): capabilities/local_dispatcher.py (5 sites + 1), capabilities/scheduling.py:128, capabilities/voice.py:66, core/executor.py:165/209/313 (indirect). Unchanged on #79, #80, #81, #82, #86.

#83 (B6), 2 new HIGH:
- core/safety_binding.py:379 pin_directory() `os.open(path.anchor, flags)` and :397 `os.open(part, flags, dir_fd=fd)`. FALSE POSITIVE. The parameter is the operator-configured safety-store directory (from the root-controlled environment), not model-chosen. The function is the path-hardening code itself: O_NOFOLLOW | O_DIRECTORY, per-component ownership/mode/mount checks, fail-closed. Nothing model-derived reaches it.

#84 (platform), 4 new HIGH:
- jarvis_platform/daemon/state.py:74 write() `open(tmp, "w")`. FALSE POSITIVE (low risk). `path` is the daemon's own status-file path set by deployment configuration; content is the daemon's snapshot JSON; the temp-and-replace write is atomic. A model cannot choose `path`. Worth Javed confirming the caller passes a configured constant.
- jarvis_platform/tools/app_builder.py:54 and :56 scaffold() `open(.../app.py)` and `open(.../test_app.py)`. LIKELY FALSE POSITIVE, review recommended. The directory comes from `_dir(params)` = `confine(workspace(params), name)` with `name` matched against a lowercase/digit/underscore regex, and `check_tree(d)` runs before the write (rejects symlinks resolving outside the workspace). Content is a fixed template with `desc[:500]` formatted in; no path escape visible. Residual: `str.format` of model text into a template that is later run as app code is a code-generation feature (the app is a deliberate "build an app" tool), not a path issue.
- jarvis_platform/tools/documents.py:27 make_pdf() `open(path, "wb")`. FALSE POSITIVE. `path = _out(params, ".pdf")` goes through `confine(workspace(params), name)` (root-contained, realpath-based via security.path_containment) and creates only the parent directory inside it.

New true positives: none. No new CRITICAL anywhere.

## Reductions
#85 (scanner): 9 HIGH vs master 10. The `os.remove(script_path)` HIGH at capabilities/local_dispatcher.py:812 (cleanup of a temp script the function itself created) is no longer reported, and the MEDIUM at interpreter_trace.py:499 became :777 (BOM-aware reader). The dropped HIGH is a self-created temp path, so dropping it is consistent with the PR's "fewer false positives without hiding true ones" claim; the sibling `subprocess.run` at :788 (same script, tainted by `args.get('code')`) is still reported, which is the true risk. I did not run the scanner's own test suite here.

## Limits
Scanner output is evidence, not proof (the tool says so). Triage above is by reading the cited code on the PR heads, not by execution.
