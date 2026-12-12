# COUNCIL-b6r1-a14-apparmor-r2 — question sheet (prepared by Claude, 2026-12-12)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner (Aditya) is asleep and delegated (G-3)
and, by Decision 54, asked that further real defects get fixer + independent review + a Council ruling per fix, then
continue (product code included). Second-person check: pending (Javed).

The diagnostic clone required by COUNCIL-b6r1-a14-apparmor-r1 ran (DIAGNOSTIC - not proof evidence; custody
AI-attested, Decision 53) and hit the r1 STOP condition (need beyond path-specific r). Read the full write-up:
D:\jarvis-work\b6r1\RESULT-a14-apparmor.md; run root D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-diag-261212-20261211T225854Z;
diagnostic profile X2 at D:\jarvis-work\b6r1\diag-profiles\ (sha256 4317780c...e763d); code worktree
D:\jarvis-work\b6r1\final (9025f87 + uncommitted `/usr/lib/python3.12/ r,`); contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md r2.8;
prior rulings D:\jarvis-work\council\COUNCIL-b6r1-a14-apparmor-r1-RULING.md, COUNCIL-b6r1-diag-custody-r1-RULING.md.

Findings to rule on (each: approve a fix, exact text where the contract/runbook/profile changes):
1. Disconnected socket path (fatal even in complain mode): getsockname on the systemd-passed listener
   "Failed name lookup - disconnected path" -> EACCES in listeners_from_env. Profile flag `attach_disconnected` fixed it
   (PING both sockets, SAFETY_STATUS, A15/A16 on two cold starts). Approve `flags=(enforce, attach_disconnected)` or
   another fix (e.g. attach_disconnected.path=, ProtectSystem/PrivateTmp/RuntimeDirectory change)?
2. glibc NSS (getpwnam/getgrnam; nsswitch `files systemd`) creates an AF_UNIX stream socket -> class=net DENIED on every
   writer start -> tripwire ALERT (A23 saw 12 `unix socket create denied`); on a real host without HALT the tripwire
   would assert HALT at every writer start. Lookups still succeed via `files`. Options: quiet `deny network unix stream,`
   (and does the tripwire then ignore it? check deploy/state/jarvis-state-tripwire classifier), an allow rule, avoid NSS
   in the writer (code: resolve uids/gids once from /etc/passwd|group parsing or at enrollment), tripwire classifier
   change, or other. Which, with exact text?
3. The 9 further path-specific `r` rules from the census (python3.12 dir, locale-archive, gconv-modules.cache,
   zoneinfo Etc/UTC, dist-packages dirs, two .pth files, _distutils_hack and apport_python_hook pyc) vs running the
   writer with `-S` (no site) so the site-packages/.pth/apport reads vanish. Which, exact rules/ExecStart?
4. F-A18 `/var/lib/jarvis-interlock` required but never created (platform unit 226/NAMESPACE); F-A19a scope guard cannot
   see o+w inside A17 confinement (state read-only) so no "advisory"; F-A19b blocker says SOCKET_PATH not CONNECT
   (RemoveOnStop); F-A19c sqlite OperationalError not PermissionError (still refused); F-A22 deploy/state/* are git mode
   100644 but §8.8 runs jarvis-verify-stopped directly (exit 126). For each: product fix, contract-expectation fix, or kit fix?
5. Kit fixes already made by the fixer (g18, g19, g22, g23, g20, g20bc; .bak-r4) — acceptable subject to independent review?
6. After the fixes: is a second diagnostic enforce pass (A14-A27 with zero jarvis-state DENIED except the intentional A23
   exec) required before formal Clone A from A0, or may formal Clone A go directly after independent review + Windows
   and Linux full suites on the final tip?
Output: RULING, REASONS, CONDITIONS (exact text per item), DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
