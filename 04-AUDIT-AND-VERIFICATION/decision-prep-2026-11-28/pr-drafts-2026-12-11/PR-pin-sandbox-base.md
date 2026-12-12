**DRAFT - do not merge.** This PR is stacked on "M1 Night Shift" (`integrate/m1-night-shift`).

## Summary

This PR pins the sandbox base image `python:3.12-slim` to a registry digest, so every build of the Night Shift sandbox image starts from the same bytes. Without the pin, a rebuild could silently pull a different base. With the pin, `deploy/nightshift/build-sandbox-image.sh` (which refuses an unpinned base) accepts the Dockerfile. The PR answers REVIEW-wp04 finding F12.

Head: `m1/pin-sandbox-base` at `4e2e808`. Base: `integrate/m1-night-shift` (`ec1c093`).

## Changes

One commit, `4e2e808` "sandbox: digest-pin python:3.12-slim base image (REVIEW-wp04 F12)". 2 files, +9 / -13.

**Deploy (sandbox image)**
- `deploy/sandbox/Dockerfile`:
  - `FROM python:3.12-slim` becomes `FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016`;
  - the PIN-PENDING comment block is replaced by a record of the digest: it is the multi-arch **index** digest read from `registry-1.docker.io` on 2026-12-11, and its linux/amd64 manifest is `sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217`.
- `deploy/sandbox/README.md`: the base image is described as digest-pinned since 2026-12-11.

The "Still open: no `--require-hashes`" line stays in the Dockerfile at this commit. The stacked `m1/host-pins` PR removes it.

## Evidence

**Independent review:** `D:\jarvis-work\m1\REVIEW-small-branches-1211.md` §1 (Claude Opus, read-only), verdict **PASS-WITH-FIXES (docs only)**.
- **Registry check, done independently** (anonymous token, `auth.docker.io` then `registry-1.docker.io`, 2026-12-11):
  - `HEAD /v2/library/python/manifests/3.12-slim` returned `Docker-Content-Digest: sha256:5b5fe805...ec15016`, the same as the FROM line;
  - `GET .../manifests/sha256:5b5fe805...` returned 200 with `application/vnd.oci.image.index.v1+json`: a multi-arch index (linux/amd64, arm x2, arm64, 386, ppc64le, riscv64, s390x, plus attestations);
  - the index's linux/amd64 entry is `sha256:4a68d316...288217`, as the Dockerfile comment records.
- Hermetic test `tests/test_sandbox_runner.py::test_dockerfile_base_image_is_pinned_or_visibly_pin_pending`: one FROM line, the digest regex matches, and the PIN-PENDING marker is gone, so the "pin and marker removed together" invariant holds.
- `deploy/nightshift/build-sandbox-image.sh:74`: the pin regex accepts the new FROM value, and the PIN-PENDING warning no longer fires.
- Host-side gate `tests/test_sandbox_validation_docker.py::test_sandbox_base_image_is_digest_pinned` (`requires_docker`) should now pass on an engine host. **It has not run anywhere yet.**

**Full Linux suite on a tree that contains this commit:** `m1/nproc-linux-fix` tree `2be407b` is stacked on `4e2e808`. On a clean Ubuntu 24.04.5 clone it gave **4,497 passed, 0 failed, 187 skipped** (plus 2 xfailed and 25 deselected). Log: `D:\jarvis-work\linux-runs\p6-linux-nproc-fix3\out\fix2-full.txt`, sha256 `ea951606...c6e70f`. The hermetic Dockerfile tests are part of that run; the `requires_docker` tests are skipped there.

**Later runs on trees that contain this commit:** full Windows chunked run on `m1/host-pins` `45430f1`, all 21 chunks rc=0, 0 failed (`D:\jarvis-work\m1\logs\stack-tip-45430f1\SUMMARY.txt`); full Linux on `m1/review-fixes` `5d5a40d` (top of the stack), 4,573 passed, 0 failed, 187 skipped (`D:\jarvis-work\linux-runs\m1-revfix-5d5a40d\out\revfix-full.txt`, sha256 `67c2234d...7a27a`).

Review findings and where they were handled:
1. SHOULD-FIX: stale "PIN-PENDING" text in `CLAUDE.md:153` and `deploy/nightshift/OWNER-CHECKLIST.md`. Both are handled in the stacked `m1/host-pins` PR (`66cce16`, `45430f1`), not on this branch. The `CLAUDE.md` wording follows the Council ruling `COUNCIL-claudemd-pin-line-r1`.
2. NIT: the docstrings of `tests/test_sandbox_validation_docker.py` (lines 14-15 and 619-621) still describe the old state. Optional; not changed.
3. NIT: "Still open: no --require-hashes". Removed in `m1/host-pins`.

## Known gaps / UNVERIFIED items
- **No clean image build has been done on a supported Linux engine.** No engine exists on the builder host yet. Council 8c requires a clean build on the supported Linux engine.
- The pin is the multi-arch index digest. Which platform manifest gets used depends on the engine's platform; the target is linux/amd64 (`sha256:4a68d316...`).
- Dependency hash locking (pytest inside the image) is **not** in this PR. It is the linked follow-up `m1/host-pins`.
- The image holds Python and pytest only. A repository whose tests need other packages fails inside it (known gap).

## Stack / merge order
#83 -> #84 (`bundle/platform`) -> M1 Night Shift (`integrate/m1-night-shift`, `ec1c093`) -> **this PR** (`m1/pin-sandbox-base`, `4e2e808`) -> `m1/nproc-linux-fix` (`62e6fc1`) -> `m1/host-pins` (`45430f1`, the linked dependency hash-lock follow-up) -> `m1/review-fixes` (`5d5a40d`, PR 6, which carries the M1 integration review fixes). Master untouched.

## Decision
Approve `m1/pin-sandbox-base` (`4e2e808`) as a draft follow-up under Decisions 40 and 45. Pin `python:3.12-slim` by digest in `deploy/sandbox/Dockerfile` to make the base image reproducible.
Conditions: Independently verify the registry index and target Linux manifest, record the resolved digest, and prove a clean build on the supported Linux engine. Keep dependency hash locking in its linked follow-up. Keep draft.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
