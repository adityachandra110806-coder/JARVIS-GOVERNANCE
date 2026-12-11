**RULING: AMEND**

Replace the specified phrase at `CLAUDE.md:153` with:

> the `jarvis-sandbox:py312` image built from a digest-pinned base (`python:3.12-slim` pinned to its image index digest and sandbox pytest and its dependencies hash-locked on 2026-12-11 on `m1/pin-sandbox-base` and `m1/host-pins`. Review of the revised branch is pending. The host build is unverified.)

**REASONS**

- At `m1/host-pins` (`66cce16`), the Dockerfile pins `python:3.12-slim` to `sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` and installs the locked requirements with `--require-hashes --only-binary=:all:`. The lockfile includes `pytest==8.3.4` and its three dependencies. [Dockerfile](D:/jarvis-work/m1/nproc/deploy/sandbox/Dockerfile) · [Sandbox lockfile](D:/jarvis-work/m1/nproc/deploy/sandbox/requirements-sandbox.txt)
- Item 1 of the review explicitly flags `CLAUDE.md:153` as **SHOULD-FIX**. The review covered an earlier `m1/host-pins` head, `e5bbb9a`. The sandbox README records that the image was never built or run on the builder host. That evidence supports “host build is unverified.” [Review](D:/jarvis-work/m1/REVIEW-small-branches-1211.md) · [Sandbox README](D:/jarvis-work/m1/nproc/deploy/sandbox/README.md:7)
- The platform requirements file still has 16 dependencies, with 2 exact pins and 14 marked `PIN PENDING`, as stated on lines 11 and 253. The proposed edit is documentation only in the repository’s Claude Code instruction file. Local Git confirms `m1/host-pins` as the target branch. Draft PR status remains unverified. [Platform requirements](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/requirements.txt) · [Claude Code documentation](https://code.claude.com/docs/en/overview)

**CONDITIONS**

- After Javed’s second-person check, limit the edit to the specified phrase at line 153. Preserve lines 11 and 253 and the existing requirement for the host’s `requires_docker` tests to pass.
- Include the edit in the same reviewed draft PR for `m1/host-pins`. Keep it off `master`.

Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed).