# RESULT a14-apparmor (fixer + diagnostic runner, Council COUNCIL-b6r1-a14-apparmor-r1)

Status: IN PROGRESS (started 2026-12-12). This file is updated as work proceeds.

Ruled by: Council (delegated by Aditya, 2026-12-12, G-3): COUNCIL-b6r1-a14-apparmor-r1. Second-person check: pending (Javed).

## 0. Startup analysis

- `core/state_writer.py` `main()` -> `startup_checks()` calls `binding.load_binding()` and refuses (exit 78) unless a
  protocol-2 manifest is enrolled, `require_daemon()` holds and the store pins. So the writer CANNOT reach its serving
  loop without enrollment commit. Enrollment commit (A8-A13 of the kit) is needed on the diagnostic clone, which needs
  the owner custodian confirmation (human step) before commit.

All VM results below are labelled: **DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53)**. (Owner Decision 53: the director, not this agent, writes custodian-confirmation.txt.)

## 0b. Current step (updated 2026-12-12 04:46 IST): DONE - STOPPED at the ruling's STOP condition (needs a new Council ruling); clone deleted; nothing committed

- Built: `D:\jarvis-work\b6r1\vmproof\Invoke-B6R1-Diag.ps1` (new diag driver; Clone A plan A0-A13 minus A7, then a
  whitelisted command loop), guest `gd-census.sh`, `gd-enforce.sh`, `census.py`; helper `Wait-DiagEvent.ps1`.
  Custodian wait 600 min (Council COUNCIL-b6r1-diag-custody-r1, director note); driver never writes
  custodian-confirmation.txt; it writes `D:\jarvis-work\b6r1\DIAG-NEEDS-CUSTODIAN.txt` at A8.
- BLOCKED on host RAM: rule "free RAM >= 3 GB" before starting the clone (VM memory 2048 MB). Available memory has
  hovered 2.6-2.8 GB since ~03:00 (one brief 3.2 GB reading; the first launch failed on a driver parse error, fixed,
  no VM created). A background launcher waits up to 60 min for >= 3150 MB available, then starts the driver.
  No clone exists yet; protected VMs untouched (list vms: gateb, gateb2, cleanbase only, none running).
- Worktree (uncommitted): `/usr/lib/python3.12/ r,` added before `/usr/lib/python3.12/** r,` in the profile and in
  B-T22's expected list; Windows `test_apparmor_profile_static.py` + `test_deploy_runbook_sync.py`: 44 passed.

## 1. Census (complain mode) -- DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53)

Clone jarvis-b6r1-diag-261212 (run root D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-diag-261212-20261211T225854Z),
commit 9025f87 archive, A0-A13 PASS (FAIL count 0; A7 skipped), boot_id 8392aab4-ae1a-4abe-bc42-f1e0d6c9890b.
Complain load: `apparmor_parser -r -W -C` (aa-complain NOT used); loaded mode verified `jarvis-state (complain)`.
No auditd/auditctl on the clone; `kernel.printk_ratelimit` set 5 -> 0 for the boot (audit records reach the journal via
kauditd printk). Capture windows had zero loss notices; the only loss notice of the boot is at early boot
(`kauditd_printk_skb: 108 callbacks suppressed`, before any jarvis-state activity).
All kit scripts syntax-checked ON THE CLONE first (gd-syntax.sh: bash -n / py_compile to a /root tmp dir): all PASS.

c1 (committed 9025f87 profile, complain): the writer STILL DIES at startup, not from encodings but from
`socket.socket(fileno=fd)` in `listeners_from_env` -> `PermissionError: [Errno 13]` (NRestarts 17), although complain
mode logged the access as ALLOWED: `operation="getsockname" class="file" name="run/jarvis-state/control.sock"
info="Failed name lookup - disconnected path"`. The socket path is disconnected in the unit's mount namespace;
AppArmor returns EACCES for the failed name lookup even in complain mode. PING/SAFETY_STATUS: timeout.
(c1 also logged ~60 apport/apt reads from the crash hook - failure path only, not rules.)

x1 (= c1 + `/usr/lib/python3.12/ r,` + profile flag `attach_disconnected`, complain) -- EXPERIMENT: the writer serves.
Both cold starts: PING control+state ok, SAFETY_STATUS ok, A15 probes (uid/gid 996/987, NoNewPrivs 1, caps 0, state
files jarvis-state 600), A16 creds = one record pid=MainPID uid/gid jarvis-state on both sockets. Complain-mode
accesses (unique; each start):

| op | class | name | req | needed by |
|---|---|---|---|---|
| open | file | /usr/lib/python3.12/ | r | interpreter init (encodings) - fatal if denied (Run 5) |
| open | file | /usr/lib/locale/locale-archive | r | setlocale(LC_CTYPE) for LANG=C.UTF-8 |
| open | file | /usr/lib/x86_64-linux-gnu/gconv/gconv-modules.cache | r | glibc iconv/locale init |
| open | file | /usr/share/zoneinfo/Etc/UTC | r | localtime (/etc/localtime symlink target) |
| open | file | /usr/lib/python3/dist-packages/ | r | site.py system site dir |
| open | file | /usr/local/lib/python3.12/dist-packages/ | r | site.py system site dir |
| open | file | /usr/lib/python3/dist-packages/distutils-precedence.pth | r | site .pth |
| open | file | /usr/lib/python3/dist-packages/zope.interface-6.1-nspkg.pth | r | site .pth |
| open | file | /usr/lib/python3/dist-packages/_distutils_hack/__pycache__/__init__.cpython-312.pyc | r | .pth import |
| open | file | /usr/lib/python3/dist-packages/__pycache__/apport_python_hook.cpython-312.pyc | r | Ubuntu sitecustomize |
| create | net | family=unix sock_type=stream (info "failed type and protocol match") | - | glibc NSS getpwnam/getgrnam (nsswitch `files systemd`: userdb varlink) |

x2 (= x1 + path-specific r rules for the 9 file rows above) complain census: only the unix-stream `create` remains.

## 2. Final rules -- NOT FINAL: STOP condition reached (needs a new Council ruling)

Two needs are beyond path-specific `r` (brief + ruling: STOP and report):
1. **Disconnected socket path**: without the profile flag `attach_disconnected` (or an equivalent the Council picks)
   the writer cannot adopt its socket-activated listeners - fatal, independent of the read rules.
2. **NSS unix stream socket**: glibc getpwnam/getgrnam (proved by confined throwaway probes: `grp.getgrnam` and
   `pwd.getpwnam` each produce the denial, `import socket` / `pass` do not; nsswitch `passwd/group: files systemd`;
   lookups still succeed via `files`) creates an AF_UNIX SOCK_STREAM socket. Under enforce this is a DENIED
   `class="net"` record on every writer start, which the tripwire classifies as an ALERT (HALT). Options for the
   Council: a quiet `deny network unix stream,` (no audit record), an allow rule, or an NSS/tripwire change.

## 3. Enforce retest A14-A16 (DIAGNOSTIC profile X2; NOT a committable candidate)

X2 = `D:\jarvis-work\b6r1\diag-profiles\X2-attach_disconnected-plus-r.profile`, sha256
4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d (installed /etc/apparmor.d/jarvis-state hash equal).
Diff vs committed 9025f87: flags `(enforce)` -> `(enforce, attach_disconnected)` plus the 10 path-specific `r` lines of
the x1 table (`/usr/lib/python3.12/ r,` immediately before `/usr/lib/python3.12/** r,`). No abstractions; B-T22
invariants intact. `gd-enforce.sh retest x2` (g14-writer.sh verbatim, profile loaded ENFORCE): A14 all PASS, A15 all PASS
(label `jarvis-state (enforce)`, NoNewPrivs 1, caps 0, uid/gid 996/987, state files 600), A16 PASS on both sockets
(SO_PEERCRED [1,0]; reply creds one record pid=MainPID uid/gid jarvis-state), SAFETY_STATUS ok, both PINGs ok, no loss
notice. **FAIL: 1 DENIED row** - `create class=net family=unix sock_type=stream` (glibc NSS), 2 records per writer start.
So the ruling's "zero jarvis-state denials" cannot be met with path-specific `r` rules alone.

## 4. A17-A27 rehearsal under enforce (profile X2) -- DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53)

Order run: A17, A20b/A20c (before A18), A18, A19, A20/A21, A22, A23, A24, A25-A27 + host A27 block. printk ratelimit 0.

| Step | Result | Notes |
|---|---|---|
| A17 | PASS | GO-READY shape, scope_guard_os_enforced True |
| A20b | PASS | transient peer `refused: HALTED`, heartbeat unchanged (null/null), shell + raw `ERR_SWEEP_PEER`, exactly one `STATE-WRITER-SWEEP ... refused=HALTED`, refusal line for shell peer |
| A20c | PASS | (1) cgroup.procs EACCES (2) ptrace EPERM (3) /proc/mem PermissionError (4) start refused; unit removed; no SWEEP_PASS/STATE-WRITER-SWEEP; (5) python -c sys.path + ancestors root-owned, covers check PASS |
| A18 | FAIL (env) | sweep unit: start fails, JARVIS-HALT-REFUSAL, status 3 PASS. platform unit: fails 226/NAMESPACE before ExecStartPre: `/srv/jarvis-repos` and `/var/lib/jarvis-interlock` absent. Kit now creates /srv/jarvis-repos per runbook :1145; **nothing in the runbook/kit creates /var/lib/jarvis-interlock** (runbook :1106 only says it "must exist") -> finding F-A18 |
| A19 | 3 FAIL (expectation) | (d) all PASS incl. DB unchanged after kit fix; (e)(f)(h)(i) PASS; (g) NOT-RUN by contract. **A19a**: o+w on jarvis_autonomy.db -> no advisory blocker (the A17 confinement mounts /srv/jarvis/state read-only, so the scope guard cannot see the o+w) -> F-A19a. **A19b**: blocker is `state writer unavailable: SOCKET_PATH` (RemoveOnStop=yes deletes the sockets), not `CONNECT` -> F-A19b. **A19c**: open r+ -> PermissionError, but sqlite3.connect -> `OperationalError: unable to open database file` (still refused) -> F-A19c |
| A20/A21 | PASS | exit 2, role, workspace_writable false, only HALT blocker, no SWEEP_PASS/STATE-WRITER-SWEEP; A21 ping ok, workspace EROFS, data ok |
| A22 | PASS (after kit fixes) | positive exit 0, negative exit 1 naming survivor, HALT untouched |
| A23 | PASS | exec EACCES; alert tied: `JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched)`; dry run with `--since-boot` prints would-create and writes nothing; flag alone exit 2. **Also 12 alerts `unix socket create denied`** (the NSS denials) + 1 early-boot audit-loss alert: on a real host without HALT the tripwire would HALT on every writer start |
| A24 | PASS | raise PROPOSE, upward ERR_AUTONOMY_RAISE, OBSERVE restored, modes 600 |
| A25/A26 | PASS | HALT == H0; sources [halt_file] |
| A27 | PASS | TRIPPED; sources database/witness/halt_file/process_latch; SAFETY_STATUS TRIPPED; updated_by jarvis-peer:proof; one STATE-WRITER-TRIP from uid 999; enroll verify exit 4; commit exit 1 `REFUSED: B0 writer/activation-route inventory:` naming `unit jarvis-state-writer.socket: ActiveState=active` (+ writer pids 18289/18290); a27 pre/post inventories unchanged |

Journal windows (census.py): A17-A22 and A24-A27 windows: only the NSS unix-stream DENIED rows, zero loss. A23
window: the intentional exec denial + apport reads by the crashing throwaway probe (failure path, notes only).

## 5. Kit changes

Backups `.bak-r4` of each changed file in `D:\jarvis-work\b6r1\vmproof\guest\`.
- `g23-tripwire.sh`: dry run now `--dry-run --assume-halt-absent --since-boot` (7.2); new `A23-alert-exec` (alert
  must read `JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched)`), `A23-alert-reasons`
  (every alert reason recorded, e.g. audit-loss notices), `A23-allowlist` now records its evidence source (live
  getattr DENIED count from a boot census + hermetic tests/test_tripwire.py ALLOWED, E-T5).
- `g20bc-sweep-peers.sh`: `A20c-no-sweep` also rejects `STATE-WRITER-SWEEP`; A20c(5) now checks the sys.path of an
  actual `python -c` invocation from /srv/jarvis/app (helpers code exec'd via -c) plus `A20c-5-covers` (every printed
  sys.path entry is in the checked set).
- `g20-f094.sh`: `A20-no-sweep-pass` also rejects `STATE-WRITER-SWEEP`.
- `g18-units-halt.sh` (r4): records then creates `/srv/jarvis-repos` (jarvis:jarvis 0750, runbook :1145) before
  starting the platform unit; new check A18-rwpaths (still FAILs: /var/lib/jarvis-interlock has no creator, F-A18).
- `g19-negatives.sh` (r4): A19d compares main DB/witness/lock hashes; -wal/-shm sidecars created by reads are recorded
  separately (7.2 "unchanged except refusal-free reads"). A19a/b/c expectations NOT changed (contract text; findings).
- `g22-stopverify.sh` (r4): runs `jarvis-verify-stopped` via `/usr/bin/python3 -I -B` (deploy/state/* is git mode
  100644 at 9025f87 -> direct exec 126; contract 8.8 :1929 invokes it directly -> finding F-A22); PINGs the writer first
  so the captured ControlGroup is live (after A19b the socket-activated writer is idle -> empty ControlGroup).
- `g23-tripwire.sh` (r4, second change): tripwire invoked via `/usr/bin/python3 -I -B` (same mode issue).
- New: `gd-syntax.sh` (bash -n / py_compile on the clone), `gd-enforce.sh` modes `show`, `nssprobe`.
- Unchanged: Invoke-B6R1-CloneA.ps1 (A27 block already per ruling), lib\B6R1-Common.ps1. Note: the formal Clone A
  driver's $kitNames does not include census.py/gd-*.sh (not needed there).

## 6. Code commit, tests, contract

NOT COMMITTED and contract NOT bumped to r2.9: the census + enforce retest show needs beyond path-specific `r`
(profile flag `attach_disconnected`; unix stream socket from glibc NSS), which the ruling reserves for a separate
Council ruling. The worktree `D:\jarvis-work\b6r1\final` keeps an UNCOMMITTED edit: `/usr/lib/python3.12/ r,` in the
profile and the B-T22 expected list (Windows: test_apparmor_profile_static.py + test_deploy_runbook_sync.py 44 passed).
Ready for the next ruling: `D:\jarvis-work\b6r1\ruling-8.4-text.txt` (exact §8.4 text, 3 paragraphs) and the X2 rule
list above. No enroll/helper blob changed.

Questions for the Council (new ruling needed):
1. Disconnected socket path: approve `flags=(enforce, attach_disconnected)` (proved sufficient: x1/x2) or another fix
   (e.g. unit namespace change)? Note the tripwire allowlist already assumes disconnected getattr records.
2. NSS unix stream create on getpwnam/getgrnam: quiet `deny network unix stream,` / allow / nsswitch or code change /
   tripwire classifier change? Today it would make the tripwire HALT on every writer start.
3. The 9 further path-specific `r` rules (locale-archive, gconv cache, zoneinfo Etc/UTC, two site dirs, two .pth, the
   _distutils_hack and apport_python_hook pyc): needed for zero denials; alternatively `-S` (no site) on the writer
   ExecStart would remove the site-package ones (unit change -> also a ruling).
4. Findings F-A18 (/var/lib/jarvis-interlock creator), F-A19a/b/c (contract expectations vs product), F-A22
   (deploy/state scripts mode 100644 vs contract 8.8 direct invocation).

## 7. Protected-VM state, clone deletion

Clone jarvis-b6r1-diag-261212 DELETED (A29-deleted PASS, `list vms` = gateb, gateb2, cleanbase; none running).
gateb2 record byte-identical pre/post (PASS); cleanbase diff 4 lines = .vbox/.vbox-prev timestamps (linked-clone churn).
HALT == H0 at every step and at collection. Guest log tar sha256 ae26ffc1779de081cb040fb917fa6822cdbcec956d38b65b9c9597768bcd06ff
verified. Run root: D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-diag-261212-20261211T225854Z (RESULTS.md FAIL count 40
includes the expected c1 census failures, the pre-fix A18/A19/A22 runs and the scan FAILs listed above).

## 8. (SUPERSEDED) earlier hand-back 2026-12-12 04:27 IST - the director lowered the RAM gate to 2.3 GB and the run resumed at 04:29

STOPPED before creating any clone: host Available memory stayed 2.5-2.9 GB from ~03:00 to 04:27 IST (need >= 3 GB; VM is 2048 MB). The RAM-gated launcher was stopped by this agent so no unattended run can start. No VM created; list vms = jarvis-gateb, jarvis-gateb2, jarvis-cleanbase (none running); protected VMs never touched. Census, enforce retest, A17-A27 rehearsal, commit and contract r2.9: NOT RUN.

To resume (once Available >= 3 GB):
    Set-Location D:\jarvis-work\b6r1\vmproof
    .\Invoke-B6R1-Diag.ps1 -Commit 9025f8702aa7cf1590f536c656a9194af8593ab7 -ReviewedEnrollSha256 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1 -CustodySheet D:\jarvis-work\b6r1\vmproof\hp-records\CUSTODY-SHEET-B6R1-VM-261212.txt -Authorization 'Owner Decision 47 HP-AUTH-B6R1-A-261212 DIAG COUNCIL-b6r1-a14-apparmor-r1'
then command files in <run root>\cmd (NNN.cmd): step gd-census.sh c1 app; profile <candidate>; step gd-census.sh c2 cand; step gd-enforce.sh retest e1; mark/scan + g17, g20bc, g18, g19, g20-f094, g22, (scan), mark a23, g23, scan a23, g24, g25, a27, summary, done.
