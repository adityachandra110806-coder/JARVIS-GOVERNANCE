# REGISTER CANDIDATE (not registered): F-093 / F-094 NTI evidence, 2026-12-10

**Status: CANDIDATE.** This note is NOT a register edit. Aditya (owner) registers it, or not, through the
Decision 7 candidates process (Claude drafts; Aditya approves the list before anything is registered).
Second-person check: pending (Javed).

Basis:
- `audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md` Decision 19 (Council r1 rec 13: register note, F-093/F-094 stay OPEN via the candidates process).
- Decision 32 (Council r2 addendum rec 14: register candidate note, F-093/F-094 stay OPEN).
- Design inputs: `COUNCIL-f093-nti-design-1210-r1.md`, `COUNCIL-f093-nti-design-1210-r2-addendum.md`.

## Proposed register text

**F-093 and F-094 stay OPEN. Not closed.** No implementation was authorized; all three runs are evidence only.

Measured on a disposable VirtualBox linked clone of jarvis-cleanbase (never jarvis-gateb2), 2026-12-10, 3 runs.
Platform for all three (the evidence holds for this and only this): Ubuntu 24.04.5, kernel 6.8.0-155-generic,
systemd 255.4-1ubuntu8.18, AppArmor userspace 4.0.1really4.0.1-0ubuntu0.24.04.9 (upgraded from .7 by the
Decision 11 install), Python 3.12.3, repo aec1c878fde4 (shallow tar). Downloads limited per Decision 11;
X1 source halves = GAP.

- **Run 1** (`NTI-RUN-1210.md`): **X0 FAIL**. `include <abstractions/base>` brings owner-only `ix` rules for
  `@{HOME}/.Private/**`, so the profile is not "no x rule anywhere". X1-a/b/c/d, X2, X3-1/3/4/5, X4, X5 PASS;
  X5b oversize INCONCLUSIVE (harness bug); `executable_identity_bound = False` (FD_EXEC_UNAVAILABLE) under
  confinement; F-093 (scope guard advisory) and F-094 (Stage 9b sweep `workspace not writable`) reproduced.
- **Run 2** (`NTI-RUN2-1210.md`): **X0 fixed** (profile without abstractions/base, `deny /** x,`, ProtectHome=yes;
  .Private hole demonstrated under old profile, closed under fixed). **Binding holds under confinement**:
  confined Stage 6 `executable_identity_bound = True` (FD_BOUND). **But confined processes were unkillable**
  without the signal rule: the hand-written base dropped `signal (receive) peer=unconfined,`; `systemctl stop`
  reported Result=success while processes survived; root `kill -9` returned EPERM. Plain `deny /** x,` produced
  0 DENIED records for a 300-exec burst.
- **Run 3** (`NTI-RUN3-1210.md`): **the signal rule restores verified stop and HALT-path kill** (K-a PASS; K-b
  plain / SIGTERM-ignoring / SIGSTOPped child during an open write transaction all STOP_VERIFIED by independent
  cgroup + label checks; negative control reproduces the run-2 failure and is caught; root kill -9 PASS after
  2 disclosed harness fixes). **`audit deny /** x,` logs denials**: 10 of 300 burst DENIED records (the rest
  accounted for by printk rate-limit suppression). Observed once: root write to `cgroup.kill` is not subject to
  AppArmor signal mediation.

Still open (why not closed): no real publisher/helper; Stage 6 under the NTI layout = GAP (readonly DB); X1 source
halves GAP; preflight cannot reach GO with B6 (Decision 21); account split (R1) deferred until Javed is back;
single VM, single run per configuration.

## Evidence files and sha256 (copied from the run reports)

Run 1, under `D:\jarvis-work\linux-runs\nti-1210\` (30/30 copy-back hashes match):
| File | sha256 |
|---|---|
| nti-out.tar | 8095831800754281dc1cabf15d316986a640d1d9999b468443a02433749a5ff6 |
| out\nti-SUMMARY.txt | 5ac5c6cd5fe9ac3165cda23f7796629ed6df83e04084394ef01cac88a8238aba |
| out\nti-X0.txt | cfe23f7256c6da5a707c2cb49500cdf1552deef598136fb7ef0f900117384318 |
| out\nti-X1.txt | 62c32e91bae34c4a270378310328f23e1dd658b5a472de7e1aafd1713f4874c1 |
| out\nti-X3.txt | 4a4e00813acf876aed6b164e2cd1a8e2a46b3bc5ae4b8c18d61ce9b44f885c04 |
| kit-run.diff | e63ac88ac4a302410cef5ea7c623ac98eb8f440de92878f728d3915642e285ab |
| nti-repo.tar (aec1c87) | 783fe85063fea4e96d22ea61dad41be44125fec03d1ba7c44e4deea99c2f0b33 |

Run 2, under `D:\jarvis-work\linux-runs\nti-1210-r2\` (45/45 match):
| File | sha256 |
|---|---|
| nti-r2-out.tar | 73a59e49f67dce9a612efc7a0c1150e51da83689103a821146f19732ab103e0a |
| out\nti-X0.txt | dbd633e61c5b5293bee259474ebf3a235e806b916c77615e56a1ee8dd1d8b105 |
| out\nti-X1.txt | a39c57e3fd79e2d7393c6c0f4a365758150c779a04c7ca16d28a6505258080d2 |
| out\nti-X1-files\x1b-bind-aa.json = x1b-bind-nti.json | ff523d12f1d912d6adb7476e4255bdb689534a6dbb836e804606827a254e7478 |
| out\nti-X3.txt | d8e5b42db3cdb2168131e1e033b6427fe71899032ecab6b7ceb39bf632409f19 |
| out\nti-X3-files\x3-stage6-cur.txt | d047154f9d0bda952cb20c9f04d8163448449a4f409312d8c2761b91d5563645 |
| evidence\x3cg-signal-evidence.txt | 05134a2c93f198168e7ba98fafd9e2ae2a93e301cd9f7f2116e34b6553d36ec0 |
| evidence\supp-stop.txt | 8c02f5358d8ac12dda68d0d34ede1377c5bcfff529d64564d91fe457d8776b9f |
| evidence\root-sigkill.txt | 356ea99f7843ec0f66a9a97bce34ecc3d7dd13922346519e205fe735a701b492 |
| kit-run.diff | 2395ac879c9403975237ae31a74ae6bfb4949e6653c61040edd3344db2a329d6 |

Run 3, under `D:\jarvis-work\linux-runs\nti-1210-r3\` (34/34 match):
| File | sha256 |
|---|---|
| nti-r3-out.tar | abc6a551c21928908bd69683943a38f0d7064c1ddd5451df9db5a068ee92643a |
| guest-SHA256SUMS.txt | e01d7736baad6b16c2665dfff7e0d89057f33fa85c6618e6c4eb3a543db59e66 |
| out\nti-X0.txt | e136f5b848197a098c171a68fdd8e398b50c43b42943287df5cb511999b01438 |
| out\nti-X1.txt | b82d3bccbd3c805576f89f90bcdad1c67a13544c7fc08a42e6c0ebaa1a602527 |
| out\nti-X3K.txt (first final run, incl. K-c harness FAIL) | d541a0fe5ef6dfd7803c796a3ef9804491590e91db687494cc71f6585ed3dc28 |
| out\nti-X3K-rerun-kc2.txt | 3cbeb255b65db8b7f40020f43f570917bcc389dc2b3d5e7756b21f74b8828d7b |
| out\nti-X3K-files\all-signal-denied-this-boot.txt | 96bf6be7144e60b34f8ebec200986944e1d82101e8f66935c8589b5104a8a1b4 |
| evidence\denied-summary-r3.txt | c5af48ae2a32a48d44c38ecf20501f437d3a33bcd5ecfd110462b70392e82532 |
| evidence\x1d-burst-window.txt | dd226f84c38d26a4564ffa3030b24c8a48f4a385887c0fbb1ac98206bc4fab03 |
| kit-run.diff | 9fdb8ea1c5de055633aadfebc21cf9d0ec7df7a6acb5cc5fc9bf5f784866de1b |

Full 64-hex lists for every file are in each run's `guest-SHA256SUMS.txt`.

Integrity across all runs: jarvis-gateb2 state record byte-identical (sha256 d37a20ae8a524c686f72cd3c32b7b70e84699de3ea26d1888123226dee8363dd);
jarvis-cleanbase disk files unwritten; every clone deleted; no repo file changed.

## Decision line (to be filled by the owner, not by Claude)
Decided by: ______ (owner) ____. Second-person check: pending (Javed).
