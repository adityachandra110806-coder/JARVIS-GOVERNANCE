**DRAFT - do not merge.** This PR is stacked on `m1/nproc-linux-fix`, which is stacked on `m1/pin-sandbox-base` and "M1 Night Shift".

## Summary

This PR locks, by exact version and file hash, the two package sets the Night Shift host installs:
1. **the host venv** for the WSL2 `jarvis-kernel` distro (`deploy/wsl/requirements-jarvis-kernel.txt`): `anthropic==2.19.0`, `pytest==9.2.0` and all their transitive dependencies;
2. **the sandbox image's pytest toolchain** (`deploy/sandbox/requirements-sandbox.txt`): `pytest==8.3.4` and its three dependencies.

Both installers now run `pip install --require-hashes --only-binary=:all:`. pip therefore refuses any file whose hash is not listed, and never builds from source. Before this PR, `anthropic` was PIN-PENDING, so the Claude provider could not be installed reproducibly. The sandbox installed `pytest==8.3.4` without hash checking.

The PR also updates the stale "PIN-PENDING" text, including one line of `CLAUDE.md` (line 153), using the exact wording the Council ruled.

Head: `m1/host-pins` at `45430f1`. Base: `m1/nproc-linux-fix` (`62e6fc1`).

## Changes

3 commits, 9 files, +61 / -26 (`git diff --stat m1/nproc-linux-fix m1/host-pins`).

**`4af7547` deploy: hash-lock jarvis-kernel venv (anthropic 2.19.0, pytest 9.2.0) and sandbox pytest.** This is the restacked form of the reviewed `e5bbb9a`.
- `deploy/wsl/requirements-jarvis-kernel.txt`: 21 pinned lines, resolved for linux x86_64 / CPython 3.12. Each line lists the sha256 of **every file PyPI publishes** for that version. The local wheels matched the PyPI digests.
- `deploy/sandbox/requirements-sandbox.txt` (new): `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0` and `pytest==8.3.4`, each with all PyPI file hashes. `colorama` is omitted because it is a Windows-only dependency of pytest.
- `deploy/sandbox/Dockerfile`: `COPY requirements-sandbox.txt`, then `pip install --require-hashes -r`, then remove the file. The "Still open: no --require-hashes" note is gone.
- `01-CORE-ENGINE/tests/deploy_nightshift/test_nightshift_host_scripts.py`: the requirements grammar matches the provisioner's `check_pinned`. `pytest==9.2.0` is checked by name, and hashes must be on all lines or on none (mirroring pip's mixed-mode error).

**`66cce16` deploy: pip --require-hashes --only-binary in provisioner and sandbox image; drop stale PIN-PENDING notes (review 1211)**
- `deploy/wsl/provision-jarvis-kernel.sh:304`: `pip install ... --require-hashes --only-binary=:all: -r "$r"`. Hash mode is now explicit, not implied by the file contents.
- `deploy/sandbox/Dockerfile`: `--only-binary=:all:` added.
- `deploy/nightshift/OWNER-CHECKLIST.md` and `deploy/nightshift/README.md`: stale "anthropic is PIN-PENDING" and "pin the base image first" text replaced.
- `01-CORE-ENGINE/jarvis_platform/requirements.txt`: the `anthropic` line now points at the Night Shift host pin in `deploy/wsl/requirements-jarvis-kernel.txt`. The other PIN PENDING platform lines stay as they are; they belong to frozen features (Decision 42).

**`45430f1` CLAUDE.md: sandbox base image is digest-pinned (line 153; COUNCIL-claudemd-pin-line-r1 AMEND text).** 1 line changed in `CLAUDE.md`, the repository's Claude Code instruction file.

The phrase `built from a digest-pinned base (PIN-PENDING today)` becomes, verbatim from the ruling:

> built from a digest-pinned base (`python:3.12-slim` pinned to its image index digest and sandbox pytest and its dependencies hash-locked on 2026-12-11 on `m1/pin-sandbox-base` and `m1/host-pins`. Review of the revised branch is pending. The host build is unverified.)

The rest of line 153 is unchanged, including the requirement that `python -m pytest -q -m requires_docker tests/test_sandbox_validation_docker.py` passes, not skips, on the host. Lines 11 and 253 (platform requirements: 2 exact pins, 14 PIN PENDING) were verified as accurate and are untouched.

### Council ruling for the CLAUDE.md line
`D:\jarvis-work\council\COUNCIL-claudemd-pin-line-r1-RULING.md`, **RULING: AMEND** (exact replacement text above). The ruling's reasons:
- at `66cce16` the Dockerfile pins the base to `sha256:5b5fe805...ec15016` and installs the locked requirements with `--require-hashes --only-binary=:all:`;
- the review flagged `CLAUDE.md:153` as SHOULD-FIX;
- the sandbox README records that the image was never built on the builder host, which supports "host build is unverified".

The ruling's conditions:
- after Javed's second-person check, limit the edit to the specified phrase at line 153;
- preserve lines 11 and 253 and the existing requirement for the host's `requires_docker` tests to pass;
- include the edit in this same reviewed draft PR for `m1/host-pins` and keep it off `master`.

Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed).

The CLAUDE.md edit was made only after the owner said to verify the line, ask the Council and then change it (LOGBOOK-M1, entry 14:35). It was not made on an agent's suggestion alone.

## Evidence

**Independent review:** `D:\jarvis-work\m1\REVIEW-small-branches-1211.md` §3 (Claude Opus, read-only), **PASS-WITH-FIXES, no blocking**. It reviewed the earlier head `e5bbb9a`, whose content is `4af7547`.
- Every one of the 25 lines was checked against the PyPI JSON API, not a sample:
  - kernel lock, 21 lines: each line's hash set equals PyPI's file set exactly (missing 0, extra 0), and none is yanked; jiter 0.19.0 has 105/105 hashes and pydantic_core 2.50.5 has 140/140, each with the cp312 manylinux x86_64 wheel present;
  - sandbox lock, 4 lines: exact match, none yanked.
- The dependency closure is complete under `--require-hashes` for linux x86_64 / cp312, with no orphan pins. The `colorama` omission is correct (it is `sys_platform == "win32"` only).
- The provisioner's `check_pinned` regex accepts all 21 lines. The test grammar change is sound.
- Findings and status:
  1. SHOULD-FIX: implicit hash mode in the provisioner. **Fixed** in `66cce16` (`--require-hashes --only-binary=:all:` in the provisioner and the Dockerfile). The optional "require at least one `--hash=` per line in `check_pinned`" was not done.
  2. SHOULD-FIX: stale "anthropic is PIN-PENDING" records. **Fixed** in `66cce16`.
  3. NIT: the platform `requirements.txt` `anthropic` line. **Fixed** in `66cce16` (it now points at the host lock).
  4. NIT: record `JARVIS_SANDBOX_REQUIREMENTS_SHA256` in `build-sandbox-image.sh`. **Not done**: image provenance still records the Dockerfile hash only.
  5. NIT, UNVERIFIED-ON-HOST: Ubuntu 24.04's bundled pip 24.0 has not installed these wheels yet. The provisioning run is the proof; afterwards, compare `/srv/jarvis/venv.freeze.txt` against the lock.
  6. NIT: sandbox pytest 8.3.4 vs host pytest 9.2.0. This divergence predates the branch and is kept; it is an owner note.
- The review of `m1/pin-sandbox-base` (§1, finding 1) also flagged `CLAUDE.md:153` and `OWNER-CHECKLIST.md:99`. Both are handled here.

**Tests:**
- `tests/deploy_nightshift`: 53 passed on `e5bbb9a` (LOGBOOK-M1, entry 13:40).
- After the review fixes (`66cce16`): 237 passed (LOGBOOK-M1, entry 14:20). That logbook entry does not record the exact command or paths.
- **Full Windows chunked run on `45430f1`** (this tip): all 21 chunks rc=0, 0 failed (kernel 2,682 passed / 48 skipped / 5 xfailed; capabilities 316 / 6; all 19 platform chunks green). `D:\jarvis-work\m1\logs\stack-tip-45430f1\SUMMARY.txt`, head line `45430f13474814c97504a6170912debe1ccf3ef3` (LOGBOOK-M1, entry 15:50).
- **Full Linux on a tree that contains this tip:** `m1/review-fixes` `5d5a40d` (PR 6, stacked on this PR): 4,573 passed, 0 failed, 187 skipped (`D:\jarvis-work\linux-runs\m1-revfix-5d5a40d\out\revfix-full.txt`, sha256 `67c2234d...7a27a`). No Linux run on `45430f1` alone.

**Dry run:** `deploy/wsl/New-JarvisKernelDistro.ps1 -DryRun` on `e5bbb9a` printed all 12 steps without error. The only refusal was "no hypervisor", which is expected before the reboot (LOGBOOK-M1, entry 13:40).

## Known gaps / UNVERIFIED items
- **No clean hash-enforced install through the WSL provisioner has been run** (no running `jarvis-kernel` distro yet). Council 8e requires it.
- **No clean sandbox image build through the pinned Dockerfile has been run** (no engine). Council 8e requires it.
- **No proof yet that an incorrect hash causes refusal** through the real entry points. Council 8e requires it.
- **The revised head (`66cce16`, `45430f1`) has not had its own Opus review.** The review covered `e5bbb9a`. The Council's CLAUDE.md wording says "Review of the revised branch is pending" for this reason.
- Artifact provenance: the locks were resolved with `pip download --only-binary` for linux x86_64 / CPython 3.12 on 2026-12-11. The only supported target is linux x86_64, CPython 3.12 (Ubuntu 24.04 in WSL2 for the host venv; the pinned `python:3.12-slim` linux/amd64 manifest for the sandbox). Other targets are not covered by these locks.
- The platform `jarvis_platform/requirements.txt` still has 14 PIN PENDING lines (frozen features, Decision 42), and the file has no hashes.

## Stack / merge order
#83 -> #84 (`bundle/platform`) -> M1 Night Shift (`integrate/m1-night-shift`, `ec1c093`) -> `m1/pin-sandbox-base` (`4e2e808`) -> `m1/nproc-linux-fix` (`62e6fc1`) -> **this PR** (`m1/host-pins`, `45430f1`) -> `m1/review-fixes` (`5d5a40d`, PR 6, which carries the M1 integration review fixes). Master untouched. This PR is the "linked follow-up" for dependency hash locking named in the `m1/pin-sandbox-base` Decision record.

## Decision
Approve a draft follow-up under Decisions 39 and 45 to hash-lock `deploy/wsl/requirements-jarvis-kernel.txt` (`anthropic==2.19.0`, `pytest==9.2.0`, and transitive dependencies) and the separate sandbox pytest toolchain (`pytest==8.3.4` and transitive dependencies).
This pins the artifacts that provision the host venv and build the sandbox image.
Conditions: Record artifact provenance and supported targets. Prove a clean hash-enforced install through the WSL provisioner and a clean sandbox build through the pinned Dockerfile. Verify an incorrect hash causes refusal. Keep draft pending Opus review and target evidence.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
