# Independent review: m1 small branches (2026-12-11)

Reviewer: Claude (Opus), read-only, independent of the authors. Nothing in the repo was changed.
Base: integrate/m1-night-shift = ec1c093. Method: `git -C C:\Users\DELL\Downloads\jarvis-h0 diff/show/grep`,
anonymous Docker Hub registry queries, PyPI JSON API (every pinned package, not a sample), and the
Linux run artifacts under D:\jarvis-work\linux-runs\.

| Branch | Head | Verdict |
|---|---|---|
| m1/pin-sandbox-base | 4e2e808 | **PASS-WITH-FIXES** (docs only) |
| m1/nproc-linux-fix | 2be407b | **PASS-WITH-FIXES** (1 BLOCKING evidence gate, not a code defect) |
| m1/host-pins | e5bbb9a | **PASS-WITH-FIXES** (no blocking) |

---

## 1. m1/pin-sandbox-base (4e2e808): VERDICT PASS-WITH-FIXES

### Verified
- Registry check (anonymous token, `auth.docker.io` -> `registry-1.docker.io`, 2026-12-11):
  - `HEAD /v2/library/python/manifests/3.12-slim` -> `Docker-Content-Digest: sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`, the same as the FROM line.
  - `GET .../manifests/sha256:5b5fe805...` -> 200, `Content-Type: application/vnd.oci.image.index.v1+json`. It is the multi-arch **index** digest: linux/amd64, arm (2 variants), arm64, 386, ppc64le, riscv64, s390x, plus attestation entries.
  - The index's linux/amd64 entry is `sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217`, as the Dockerfile comment records.
  - The comment's claim is correct: after a pull by tag, `docker image inspect` RepoDigests reports the index digest.
- Hermetic test `tests/test_sandbox_runner.py:996-1008` (`test_dockerfile_base_image_is_pinned_or_visibly_pin_pending`): one FROM, `@sha256:[a-f0-9]{64}$` matches, and "PIN-PENDING" is gone from the Dockerfile, so `pinned != ("PIN-PENDING" in text)` holds. The test still makes sense: it keeps "pin and marker removed together" as an invariant.
- `tests/test_sandbox_validation_docker.py:618-634` (`test_sandbox_base_image_is_digest_pinned`, requires_docker): it now passes on an engine host. The test still makes sense as the host-side gate.
- `deploy/nightshift/build-sandbox-image.sh:74` regex `^[a-z0-9][a-z0-9._/:-]*@sha256:[0-9a-f]{64}$` accepts `python:3.12-slim@sha256:...`. The PIN-PENDING warning at :83 no longer fires.

### Findings
1. **SHOULD-FIX: stale "PIN-PENDING" claims elsewhere in the tree.**
   - `CLAUDE.md:153` says "built from a digest-pinned base (PIN-PENDING today)".
   - `deploy/nightshift/OWNER-CHECKLIST.md:99` says "First pin the base image in `deploy/sandbox/Dockerfile` as its PIN-PENDING block says".

   Fix: in CLAUDE.md replace "(PIN-PENDING today)" with "(pinned 2026-12-11 to the python:3.12-slim index digest; review pending)". In OWNER-CHECKLIST step 5 replace the sentence with "The base image is digest-pinned (2026-12-11); the script still refuses an unpinned base." Under the user's rules, the CLAUDE.md edit goes in the same reviewed PR, not as a separate push.
2. **NIT: test docstrings describe the old state.** `tests/test_sandbox_validation_docker.py:14-15` ("F12: FAILS while deploy/sandbox/Dockerfile is PIN-PENDING") and `:619-621`.

   Fix: change them to "F12: fails if the base image is not digest-pinned (pinned since 2026-12-11)". Optional.
3. **NIT: the Dockerfile comment "Still open: no --require-hashes"** is correct at 4e2e808 and is removed by e5bbb9a. No action if the branches merge together.

---

## 2. m1/nproc-linux-fix (5eeaab0, 03e20b3, 2be407b): VERDICT PASS-WITH-FIXES

### Correctness: verified, no code defect found
- **/proc parsing** (`containment.py:260-291`):
  - It lists only numeric entries, which are TGIDs, and sums `Threads:`. That equals the uid's task count, so threads are not double-counted.
  - `Uid:` field index 1 is the real uid (the order is real, effective, saved, fs). Correct.
  - `os.getuid()` is the real uid. Correct.
  - `encoding="ascii", errors="replace"` means no UnicodeDecodeError can occur. `(OSError, ValueError, IndexError)` covers a vanished pid (FileNotFoundError, ProcessLookupError on read), EACCES, IsADirectoryError, malformed lines and empty lines.
  - `threads` of 0 or None is skipped.
  - A listdir failure returns None, which falls back to the bare value.
- **Computed in the parent before fork**: `posix_preexec()` calls `posix_nproc_limit()` at :318, outside `apply()`. No file I/O runs in the post-fork child. This is right for the documented multi-threaded `preexec_fn` hazard.
- **Hard-limit clamp** is preserved (:329-331: `min(val, hard)` unless the hard limit is infinite; soft = hard = v).
- **Non-Linux POSIX** returns the bare `max_processes`, which is the previous behaviour.
- **Fail-closed path is unchanged**:
  - A setrlimit failure inside `apply()` still raises, Popen raises `SubprocessError`, and `_spawn` turns that into `ContainmentUnavailable` (:398-400).
  - `posix_nproc_limit` itself cannot raise on Linux: all I/O errors are caught, and `os.getuid` exists.
- **No caller passes `user=`/`group=`** to Popen (grep over containment/_common/code/terminal), so the parent's real uid is the child's real uid.
- **Fallback direction is conservative**: a failed count gives the strict ceiling. The child may then be unable to create tasks, but the run is not unbounded. This matches Council reason 3.

### Council COUNCIL-nproc-linux-r1 conditions
| Condition | Status |
|---|---|
| C1: helper docstrings describe a real-uid ceiling from a pre-fork estimate; listdir failure vs skipped status files; reported max_processes = configured allowance; drop "at most that many more tasks" | **Met for the helpers** (`_uid_task_count` :261-269, `posix_nproc_limit` :295-304, `Limits` comment :67-68; the "MORE tasks" claim was removed in 03e20b3). **Not met for the module docstring**: see finding 2. |
| C2a: unprivileged Linux regression test through the normal spawn path under same-uid pressure | **Met**: `test_contained_child_can_thread_and_fork_under_same_uid_task_pressure` (40 same-uid threads, `cm.run` with `Limits()` [max_processes=8], child starts a thread and a subprocess; uid 0 skipped). Under the old bare ceiling of 8 this fails, so it is a real regression test. |
| C2b: real-/proc smoke test independent of the order of two live snapshots | **Met**: `test_real_proc_counts_this_process` makes each assertion from one call. |
| C2c: full Linux suite passes on the revised commit | **NOT YET EVIDENCED**: see finding 1. |

### Findings
1. **BLOCKING (evidence gate, before push/PR per Council C2): no full Linux run result exists for the revised code.**
   - `p6-linux-ec1c093-b/out/integ-full.txt`: 4 failed / 4485 passed (before the fix).
   - `p6-linux-nproc-fix/out/fix-full.txt` (5eeaab0): 1 failed / 4495 passed. The failure is the old `test_posix_rlimits_applied` assertion `assert (129 <= 32)`.
   - The pressure test (03e20b3) and the rewritten `test_posix_rlimits_applied` (2be407b) have **never run on Linux** in any available artifact.
   - `p6-linux-nproc-fix3` (tree 2be407b, per runner.log "tree fix2: ... @ 2be407b884be...") was launched at 12:21. Its `out\` holds only `venv-setup.txt`: no `fix2-full.txt`, no ALLDONE.

   Fix: collect `fix2-full.txt` from the fix3 VM. It must show 0 failed, with both new tests PASSED (not skipped; the run user is `jarvisadmin`, not root). Then record it.
2. **SHOULD-FIX (Council C1 says "module and helper docstrings"): the module docstring still describes RLIMIT_NPROC as a per-tree limit.** `containment.py:12` says "OS resource limits on the child process TREE (fail closed)", and :18-19 lists RLIMIT_NPROC with no qualifier.

   Fix: append to the POSIX bullet at :18-20: "On Linux RLIMIT_NPROC is a ceiling on the REAL UID's total task count (pre-fork estimate + max_processes, see posix_nproc_limit), not a per-tree limit; the per-tree cap on a Night Shift host is the container --pids-limit (WP-04)."
3. **NIT: `test_posix_rlimits_applied` (test_containment_p4.py:177-188) has two fragile edges.**
   - (a) If the inherited hard limit is below estimate + MAX_PROCS, the code clamps to `hard`, and `abs((got[2]-32) - now) <= 64` can fail even though behaviour is correct.
   - (b) The ±64 window between two live snapshots is fine for the serial suite (no xdist configured in `01-CORE-ENGINE/pytest.ini`), but it would be marginal under parallel same-uid load. For example, a concurrent pressure test alone adds 40 threads.

   Fix: take `before = _uid_task_count(uid)` before `run(...)` and `after` after it. Then assert `got[2] == hard or min(before, after) - 16 <= got[2] - MAX_PROCS <= max(before, after) + 16`, where `hard = resource.getrlimit(resource.RLIMIT_NPROC)[1]` is read in the parent (skip the clamp branch when it is RLIM_INFINITY).
4. **NIT: the pressure test's headroom under concurrent same-uid load.** The child needs 3 tasks (itself, one thread, one grandchild) out of a headroom of 8. Only more than 5 same-uid task arrivals inside the about 20 s window would make it flaky. That is acceptable for the serial suite. Note it in the test docstring if xdist is ever enabled.
5. **NIT: non-Linux POSIX.** macOS and FreeBSD also count RLIMIT_NPROC per real uid (processes rather than threads), so the same starvation can occur there with the bare value. The target is Linux, so no code change is needed.

   Fix: add a clause to `posix_nproc_limit`'s docstring: "(macOS/BSD also count per uid; not addressed, not a target)".
6. **NIT: cost.** Every contained spawn now scans all of /proc, which is O(processes). That is negligible at Night Shift scale. No action.

---

## 3. m1/host-pins (e5bbb9a): VERDICT PASS-WITH-FIXES

### Verified against PyPI (all 25 lines, not a sample)
A script (`pypi.org/pypi/<name>/<version>/json`, packaging 26.3 markers, env linux / x86_64 / CPython 3.12) compared the hash set on each line with every file PyPI publishes for that version.

- `deploy/wsl/requirements-jarvis-kernel.txt` (21 lines): **every line's hash set equals PyPI's file set exactly** (missing = 0, extra = 0), and none is yanked.
  - jiter 0.19.0: 105/105 hashes; cp312 manylinux2014_x86_64 and musllinux x86_64 wheels present.
  - pydantic_core 2.50.5: 140/140 hashes; cp312 manylinux2014_x86_64 wheel present.
  - The other 19 packages: 2/2 each (sdist + py3-none-any wheel).
- `deploy/sandbox/requirements-sandbox.txt` (4 lines: iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pytest 8.3.4): exact match, none yanked.
- **Dependency closure is complete under --require-hashes** for linux x86_64 / cp312. Every marker-applicable Requires-Dist is pinned and satisfies its specifier:
  - anthropic 2.19.0 -> anyio>=4.1, docstring-parser>=0.15, httpx2>=2, jiter>=0.4, opentelemetry-api>=1.1, pydantic>=1.10, sniffio>=1, typing-extensions>=4.14.
  - httpx2 2.18.1 -> anyio>=4.10, httpcore2==2.18.1, idna>=3.18, truststore>=0.10, typing-extensions>=4.5 (py<3.13).
  - httpcore2 -> h11>=0.16, truststore>=0.10.
  - anyio 4.16.0 -> idna>=2.8, typing_extensions>=4.16.0 (py<3.15).
  - pydantic 2.14.4 -> annotated-types>=0.6, pydantic-core==2.50.5, typing-extensions>=4.16.0, typing-inspection>=0.4.4.
  - pydantic_core -> typing-extensions>=4.16.0.
  - typing-inspection -> typing-extensions>=4.15.
  - opentelemetry-api -> typing-extensions>=4.5.
  - pytest 9.2.0 -> iniconfig>=2, packaging>=24, pluggy>=1.6,<2, pygments>=2.15.
  - pytest 8.3.4 -> iniconfig, packaging, pluggy>=1.5,<2.
- **No orphan pins**: all 21 kernel lines are reachable from {anthropic, pytest}.
- **colorama omission is correct**: pytest 9.2.0 and 8.3.4 declare colorama only under `sys_platform == "win32"`, which evaluates false on Linux.
- **check_pinned accepts every line**: `provision-jarvis-kernel.sh:110` regex `^[A-Za-z0-9][A-Za-z0-9._-]*(\[...\])?==[A-Za-z0-9][A-Za-z0-9.!+_-]*( --hash=sha256:[0-9a-f]{64})*$` is a superset of the test regex. All 21 lines match the stricter test regex (checked programmatically). `${line%%#*}` cannot truncate a line because hashes contain no `#`.
- Test change (`test_nightshift_host_scripts.py:158-167`): the grammar now matches the script, `pytest==9.2.0` is checked by name, and the all-or-none hash rule mirrors pip's mixed-mode error. Sound.
- Sandbox Dockerfile: `COPY requirements-sandbox.txt` + `pip install --require-hashes -r`, then `rm`. The build context (`build-sandbox-image.sh` copies `deploy/sandbox/.`) includes the file.

### Findings
1. **SHOULD-FIX: provisioning relies on implicit hash mode.** `provision-jarvis-kernel.sh:304` runs `pip install --disable-pip-version-check --no-input -r "$r"` without `--require-hashes` or `--only-binary=:all:`, and `check_pinned` accepts lines without hashes. A future edit that drops every hash, or an extra `--requirements` file without hashes, would install unverified packages, and every check would stay green.

   Fix:
   - Line 304: `"$VENV/bin/python" -I -m pip install --disable-pip-version-check --no-input --require-hashes --only-binary=:all: -r "$r"`.
   - Optionally make check_pinned require at least one `--hash=` per line.
   - Add `--only-binary=:all:` to the Dockerfile `pip install` as well. Every pinned package has a wheel for the target, so nothing breaks.
2. **SHOULD-FIX: stale "anthropic is PIN-PENDING" records.**
   - `deploy/nightshift/OWNER-CHECKLIST.md:78-80` says "Before the first real task, add the `anthropic` pin ... (it is PIN-PENDING)".
   - `deploy/nightshift/README.md:17` says "Exact pins for the venv (`anthropic` is PIN-PENDING)."

   Fix: OWNER-CHECKLIST: "anthropic 2.19.0 is pinned and hash-locked (2026-12-11, review pending); provisioning installs it." README row: "Exact, hash-locked pins for the venv (anthropic 2.19.0, pytest 9.2.0 + deps)."
3. **NIT:** `01-CORE-ENGINE/jarvis_platform/requirements.txt:13` still lists `anthropic  # PIN PENDING`. Point it at the kernel lock ("pinned for the daemon venv in deploy/wsl/requirements-jarvis-kernel.txt: 2.19.0") so the two files do not disagree.
4. **NIT: image provenance.** `build-sandbox-image.sh` records `JARVIS_SANDBOX_DOCKERFILE_SHA256` only, but image content now also depends on `requirements-sandbox.txt`. Also record `JARVIS_SANDBOX_REQUIREMENTS_SHA256` (sha256sum of the file).
5. **NIT, UNVERIFIED-ON-HOST (already stated in the file):** the venv's pip is Ubuntu 24.04's bundled pip (24.0 via ensurepip). That pip supports hash mode, but installing these recent wheels with it has not been run. The provisioning run on jarvis-kernel is the proof. Check `/srv/jarvis/venv.freeze.txt` against the lock afterwards.
6. **NIT:** sandbox pytest 8.3.4 vs host pytest 9.2.0. This divergence predates the branch and the branch keeps it. Worth an owner note; no change required here.

---

## BLOCKING items (all branches)
- Branch 2, finding 1: the full Linux suite result on 2be407b (p6-linux-nproc-fix3 `fix2-full.txt`) is missing. Council C2 requires a passing run before push. Collect it and confirm 0 failed, with the pressure test and `test_posix_rlimits_applied` PASSED.

No code defects at BLOCKING level were found on any branch.
