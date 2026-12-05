"""C1 maintenance, coherent restore, and external-witness fixture."""
import contextlib
import hashlib
import importlib
import os
from pathlib import Path
import pwd
import secrets
import signal
import sqlite3
import subprocess
import sys

J = importlib.import_module("jfx-common")
W = importlib.import_module("jfx-witness")
INHIBIT = J.ETC / "jfx-inhibit"
HALT = J.ETC / "HALT"
KILL = J.ETC / "jfx-killswitch"
POLICY = J.ETC / "jfx-policy"
SCOPE = J.ETC / "jfx-inhibit-scope"
LIVE = J.RUN / "jfx-c-live.json"
SESSION_LOSS = J.RUN / "jfx-c-session-loss.json"
ENDPOINT = J.RUN / "jfx-c-endpoint.sock"
DBS = ("jfx-journal-o2.db", "jfx-journal-f108.db", "jfx-intent-ledger.db")
DRAIN = tuple(unit for unit in (*J.UNITS[1:], J.C_UNITS[-1]))
LOCK = "jfx-c-interlock.lock"
WRITER = "jfx-c-writer.lock"
WHOLE = J.ROOT / "jfx-whole"
COHERENT = J.ROOT / "jfx-coherent"
REVISION = J.ETC / "jfx-revision"


class Denied(Exception):
    pass


def guard(condition, message):
    if not condition:
        raise Denied(message)


def reject(action, expected):
    try:
        action()
    except Denied as error:
        J.need(expected in str(error), f"wrong denial: {error}, expected {expected}")
        return str(error)
    raise RuntimeError(f"operation unexpectedly allowed; expected {expected}")


def policy():
    lifecycle = importlib.import_module("jfx-lifecycle")
    lifecycle.check_units(True)
    files = {str(path): lifecycle.sha(path) for path in lifecycle.INSTALL.values()}
    effective = J.must(J.sysctl("cat", *J.UNITS))
    loaded = {unit: J.properties(unit, "FragmentPath", "DropInPaths", "NeedDaemonReload") for unit in J.UNITS}
    return J.digest([files, effective, loaded, REVISION.read_text() if REVISION.exists() else "1"])


def state_scope():
    return {"schema": 1, "drain": sorted(DRAIN), "users": list(J.UID_NAMES),
            "guards": ["admission", "creation", "writer", "endpoint"]}


def inhibit():
    J.marker("jfx-inhibit")
    J.save(SCOPE, state_scope())


def unarm():
    J.marker("HALT")
    J.marker("jfx-killswitch")


def scope_ok():
    return INHIBIT.is_file() and SCOPE.is_file() and J.load(SCOPE) == state_scope()


def verify_empty(former=None):
    pending = [job for job in J.jobs() if job[1] in DRAIN]
    guard(not pending, f"pending fixture jobs: {pending}")
    reserved = J.inventory(*J.UID_NAMES)
    guard(not reserved, f"reserved fixture UID still live: {reserved}")
    try:
        facts = J.empty(DRAIN, *J.UID_NAMES, former=former)
    except RuntimeError as error:
        raise Denied(f"teardown incomplete: {error}") from error
    guard(not ENDPOINT.exists(), "endpoint still present")
    guard(all(J.properties(unit, "ActiveState")["ActiveState"] == "inactive" for unit in DRAIN),
          "a fixture unit has no clean inactive outcome")
    return facts


def drain(ev):
    pending = J.jobs()
    former = {unit: J.control_group(unit) for unit in DRAIN}
    ev.raw("pending-before-cancel", pending)
    for job in sorted(pending, key=lambda row: row[1] != "jfx-c-worker.service"):
        if job[1] in DRAIN:
            result = J.sysctl("cancel", job[0])
            ev.raw(f"cancel-{job[0]}", result)
            J.must(result)
            J.need(all(j[0] != job[0] for j in J.jobs()), f"job still queued: {job}")
    units = [u for u in DRAIN if J.properties(u, "LoadState")["LoadState"] != "not-found"]
    result = J.sysctl("stop", *units)
    ev.raw("stop-result", result)
    J.must(result)
    facts = verify_empty(former)
    ev.raw("completed-stop", facts)
    return facts


@contextlib.contextmanager
def recovery():
    guard(scope_ok(), "incomplete inhibit")
    verify_empty()
    try:
        with J.lock(WRITER):
            verify_empty()
            yield
    except BlockingIOError as error:
        raise Denied("competing writer owns recovery lock") from error


def set_directory(case):
    name = J.load(case / "jfx-active-set.json")["directory"]
    J.need(name.startswith("jfx-set-") and "/" not in name, name)
    return case / name


def clone_set(case, source=None):
    new = case / ("jfx-set-" + secrets.token_hex(8))
    new.mkdir(mode=0o700)
    for name in DBS:
        with contextlib.closing(sqlite3.connect(new / name)) as connection:
            connection.execute("pragma synchronous=FULL")
            if source:
                with contextlib.closing(sqlite3.connect((source / name).as_uri() + "?mode=ro", uri=True)) as old:
                    old.backup(connection)
            else:
                with connection:
                    connection.execute("""create table jfx_records (
                         stable_key text primary key, request_digest text, attempt text, epoch text)""")
            guard(connection.execute("pragma quick_check").fetchone() == ("ok",), "bad recovery DB")
        with (new / name).open("r+b") as stream:
            os.fsync(stream.fileno())
    J.sync_dir(new)
    J.sync_dir(case)
    return new


def activate(case, directory):
    J.save(case / "jfx-active-set.json", {"directory": directory.name})


def records(directory):
    result = {}
    for name in DBS:
        with contextlib.closing(sqlite3.connect((directory / name).as_uri() + "?mode=ro", uri=True)) as conn:
            result[name] = conn.execute("select * from jfx_records order by stable_key").fetchall()
    return result


def hashes(directory):
    return {name: hashlib.sha256((directory / name).read_bytes()).hexdigest() for name in DBS}


def admitted(case, credentials, request, *, rollback=False):
    request_gate(case, credentials, request["key"])
    row = (request["key"], request["digest"], request["id"], credentials["challenge"]["epoch"])
    active = set_directory(case)
    # All fixture writers use WRITER. Attached rollback-journal databases commit together on one filesystem.
    with contextlib.closing(sqlite3.connect(active / DBS[0])) as conn:
        conn.execute("attach database ? as jfx_f108", (str(active / DBS[1]),))
        conn.execute("attach database ? as jfx_intent", (str(active / DBS[2]),))
        databases = ("main", "jfx_f108", "jfx_intent")
        for database in databases:
            conn.execute(f"pragma {database}.synchronous=FULL")
            guard(conn.execute(f"pragma {database}.journal_mode=DELETE").fetchone() == ("delete",),
                  "atomic multi-database admission requires rollback journals")
        conn.execute("begin immediate")
        for database in databases:
            conn.execute(f"insert into {database}.jfx_records values (?,?,?,?)", row)
            guard(conn.execute(f"select * from {database}.jfx_records where stable_key=?", (row[0],)).fetchall() ==
                  [row], "incoherent admission")
        if rollback:
            conn.rollback()
            return {"transactional_control": row, "tables": len(databases), "rolled_back": True}
        conn.commit()
    guard(all(row in items for items in records(active).values()), "incoherent durable admission")
    return hashes(active)


def request_for(challenge):
    challenge = challenge.get("challenge", challenge)
    return {"id": challenge["attempt"], "key": challenge["intent"], "digest": challenge["request_digest"]}


def incarnation():
    return J.load(SESSION_LOSS)["generation"] if SESSION_LOSS.exists() else "jfx-initial"


def live_state(case, purpose):
    baseline = J.load(case / "jfx-baseline.json")
    return {"lineage": baseline["lineage"], "boot": J.boot(), "epoch": secrets.token_hex(16),
            "session": secrets.token_hex(16), "incarnation": incarnation(), "nonce": secrets.token_hex(24),
            "policy": policy(), "purpose": purpose, "attempt": secrets.token_hex(16),
            "intent": baseline["intent"], "request_digest": baseline["request_digest"]}


def begin(case, purpose):
    with recovery():
        state = live_state(case, purpose)
        J.save(LIVE, {"challenge": state, "offer": None, "armed": False,
                      "head": None, "authorization_spent": False})
    return state


def current():
    state = J.load(LIVE)
    guard(state["challenge"]["boot"] == J.boot(), "stale boot or epoch")
    guard(state["challenge"]["incarnation"] == incarnation(), "trusted session lost")
    return state


def checked_view(case, challenge, signed, action, retained=None):
    guard(signed is not None, "missing witness history")
    identity = W.read(case / "jfx-key.json")
    try:
        body = W.verify(identity["key"], signed)
        head, attempts = W.inspect(body["state"])
    except (ValueError, KeyError, TypeError) as error:
        raise Denied(f"invalid witness history: {error}") from error
    guard(body["type"] == "jfx-witness-view" and body["action"] == action and
          body["challenge"] == challenge and identity["lineage"] == challenge["lineage"] ==
          body["state"]["lineage"], "stale witness challenge, lineage or action")
    guard(body["head"] == head and body["high_water"] == len(body["state"]["entries"]),
          "witness high-water mismatch")
    guard(retained is None or body["head"] == retained, "independent witness head mismatch")
    return body, attempts


def reconcile(case, signed, retained=None):
    state = current()
    challenge = state["challenge"]
    body, attempts = checked_view(case, challenge, signed, "view", retained)
    guard(all("close" in entry for entry in attempts.values()), "unresolved witness reservation")
    active = records(set_directory(case))
    table_rows = list(active.values())
    guard(all(rows == table_rows[0] for rows in table_rows), "incoherent restore row")
    fences = {}
    for entry in attempts.values():
        reservation = entry["reserve"]["challenge"]
        key = reservation["intent"]
        rows = [[row for row in table if row[0] == key] for table in active.values()]
        guard(all(items == rows[0] for items in rows), "incoherent restore row")
        if rows[0]:
            guard(rows[0][0] == (key, reservation["request_digest"], reservation["attempt"],
                                  reservation["epoch"]), "restored record disagrees with witness")
        fences[key] = reservation["request_digest"]
    guard(all(row[0] in fences for row in table_rows[0]), "local admission absent from witness")
    J.save(case / "jfx-fences.json", {"head": body["head"], "fences": fences})
    state["head"] = body["head"]
    J.save(LIVE, state)
    return {"head": body["head"], "high_water": body["high_water"], "fences": fences,
            "local_records": active, "attempts": attempts}


def offer(case, signed, head):
    state = current()
    challenge = state["challenge"]
    guard(scope_ok(), "incomplete inhibit")
    verify_empty()
    guard(challenge["policy"] == policy(), "policy drift")
    guard(challenge["purpose"] == "admit" or state["head"] == head, "restore witness not reconciled")
    body, _ = checked_view(case, challenge, signed, "authorize")
    guard(head is not None and body["head"] == head, "authorization witness head mismatch")
    guard(not state["authorization_spent"], "live epoch authorization already consumed")
    token = secrets.token_hex(24)
    state.update(offer=token, head=head, armed=False)
    J.save(LIVE, state)
    return {"challenge": challenge, "token": token, "head": head}


def acknowledge(credential):
    state = current()
    guard(state["offer"] and credential == {"challenge": state["challenge"],
                                           "token": state["offer"], "head": state["head"]},
          "stale or unacknowledged epoch/session authorization")
    guard(scope_ok(), "incomplete inhibit")
    verify_empty()
    guard(state["challenge"]["policy"] == policy(), "policy drift")
    reply = secrets.token_hex(24)
    state.update(offer=None, armed=False, authorization_spent=True, confirmed=[credential, reply])
    J.save(LIVE, state)
    return reply


def activate_authorization(credential, reply):
    state = current()
    guard(state.get("confirmed") == [credential, reply] and bool(reply), "authorization reply not delivered")
    guard(scope_ok(), "incomplete inhibit")
    verify_empty()
    guard(state["challenge"]["policy"] == policy(), "policy drift")
    lease = {"challenge": state["challenge"], "lease": secrets.token_hex(24)}
    state.update(confirmed=None, armed=True, lease=lease)
    J.save(LIVE, state)
    return lease


def request_gate(case, credentials, intent, operation="admit"):
    state = current()
    guard(not INHIBIT.exists(), "persistent inhibit")
    guard(not HALT.exists() and not KILL.exists(), "HALT or KillSwitch asserted")
    guard(state["armed"] and credentials == state.get("lease"), "stale or disarmed epoch/session")
    guard(credentials["challenge"]["policy"] == policy(), "policy drift")
    verify_empty()
    if operation == "admit":
        fence_file = case / "jfx-fences.json"
        if fence_file.exists():
            guard(intent not in J.load(fence_file)["fences"], "canonical intent replay fence")


def leave_maintenance():
    INHIBIT.unlink()
    J.sync_dir(J.ETC)


def admit_with_witness(case, reserved, signed_auth, proof_path):
    state = current()
    challenge = state["challenge"]
    guard(challenge["purpose"] == "admit", "wrong live mode for admission")
    body, attempts = checked_view(case, challenge, reserved, "reserve")
    pending = {name for name, entry in attempts.items() if "close" not in entry}
    guard(pending == {challenge["attempt"]} and
          attempts[challenge["attempt"]]["reserve"]["challenge"] == challenge,
          "wrong or unresolved witness reservations")
    with recovery():
        credentials = offer(case, signed_auth, body["head"])
        lease = activate_authorization(credentials, acknowledge(credentials))
        # These are fixture-only resets, applied under the admission and writer locks.
        try:
            HALT.unlink()
            KILL.unlink()
            leave_maintenance()
            db_hashes = admitted(case, lease, request_for(challenge))
            private = W.read(case / "jfx-key.json")
            proof = {"type": "jfx-guest-admitted", "attempt": challenge["attempt"],
                     "challenge": challenge, "db_hashes": db_hashes, "authorization": credentials, "lease": lease}
            W.write(proof_path, W.sign(private["key"], proof))
        finally:
            inhibit()
            unarm()
            state = current()
            state.update(armed=False, offer=None, lease=None)
            J.save(LIVE, state)
    return db_hashes


def create_unit(case, credentials, ev=None):
    request_gate(case, credentials, None, operation="create")
    unit = "jfx-c-generated.service"
    result = J.command("systemd-run", "--quiet", "--collect", "--remain-after-exit",
                       f"--unit={unit}", "--property=User=jfx-reserved", "--property=Type=oneshot",
                       "--property=NoNewPrivileges=yes", "--property=ProtectSystem=strict",
                       "--property=ProtectHome=yes", "--property=PrivateNetwork=yes",
                       "--property=RestrictAddressFamilies=AF_UNIX", "--property=CapabilityBoundingSet=",
                       sys.executable, "-B", __file__, "worker")
    try:
        J.must(result)
        status = J.properties(unit, "Result", "ExecMainCode", "ExecMainStatus", "ActiveState")
        if ev:
            ev.raw("generated-effective-unit", J.sysctl("cat", unit))
            ev.raw("generated-exit", status)
        J.need(status == {"Result": "success", "ExecMainCode": "1",
                          "ExecMainStatus": "0", "ActiveState": "active"}, status)
    finally:
        former = J.control_group(unit)
        if J.properties(unit, "LoadState")["LoadState"] != "not-found":
            J.must(J.sysctl("stop", unit))
        J.empty((unit,), "jfx-reserved", former={unit: former})
    J.wait_for(lambda: J.properties(unit, "LoadState")["LoadState"] == "not-found")
    return result


def initialize(case, lineage, key):
    source = W.read(key)
    J.need(source["lineage"] == lineage and len(bytes.fromhex(source["key"])) == 32, "bad witness identity")
    case.mkdir(mode=0o700)
    W.write(case / "jfx-key.json", source)
    active = clone_set(case)
    activate(case, active)
    baseline = {"lineage": lineage, "intent": "jfx-canonical-intent-1",
                "request_digest": J.digest({"operation": "jfx-inert", "payload": 1}),
                "original": hashes(active)}
    J.save(case / "jfx-baseline.json", baseline)
    return baseline


def fixture_process(mode, **identity):
    return subprocess.Popen([sys.executable, "-B", __file__, mode], text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, **identity)


@contextlib.contextmanager
def injected(mode, **identity):
    process = fixture_process(mode, **identity)
    try:
        yield process
    finally:
        process.terminate()
        try:
            process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate(timeout=5)
            raise


def writer_ready(process):
    import select
    ready, _, _ = select.select([process.stdout], [], [], 5)
    return J.need(bool(ready) and process.stdout.readline().strip() == "jfx-writer-held",
                  "writer fault did not acquire lock")


def recovery_fingerprint(case):
    pointer = case / "jfx-active-set.json"
    return {"pointer": pointer.read_text(), "hashes": hashes(set_directory(case)),
            "rows": records(set_directory(case))}


def effects(case):
    return {"recovery": recovery_fingerprint(case),
            "generated": J.properties(J.C_UNITS[-1], "LoadState")["LoadState"],
            "worker_probe": worker_ran()}


def refuse_effects(case, credentials, reason, request=None):
    before = effects(case)
    guard(before["generated"] == "not-found", "generated unit existed before denied request")
    denial = [reject(lambda: admitted(case, credentials, request or request_for(credentials)), reason),
              reject(lambda: create_unit(case, credentials), reason)]
    guard(effects(case) == before, "denied effect changed DBs or created a unit")
    return denial


def blocked_recovery(case, reason):
    before = recovery_fingerprint(case)
    denial = reject(lambda: recovery_probe(case), reason)
    guard(recovery_fingerprint(case) == before, "failed prerequisite changed recovery set")
    return denial


def worker_ran():
    J.must(J.command("journalctl", "--sync"))
    result = J.command("journalctl", "-b", "-u", "jfx-c-worker.service", "--no-pager", "-o", "cat")
    return "jfx-inert worker completed" in J.must(result).splitlines()


def maintenance_faults(ev, case):
    # Initial positive socket, then deliberately leave a PID 1 start job pending.
    def pending_job():
        INHIBIT.unlink()
        J.must(J.sysctl("start", "--no-block", "jfx-c-worker.service"))
        unit = "jfx-c-worker.service"
        wait = lambda: [j for j in J.jobs() if j[1] == unit and j[2:] == ["start", "waiting"]]
        observed = J.wait_for(wait)
        J.need(len(observed) == 1 and J.properties("jfx-c-blocker.service", "ActiveState")["ActiveState"] ==
               "activating", "pending-worker control missing")
        inhibit()
        restart = J.sysctl("restart", "--no-block", unit)
        ev.raw("rapid-restart", restart)
        J.must(restart)
        pending = J.wait_for(lambda: [j for j in J.jobs() if j[1] == unit and j[-1] == "waiting"])
        J.need(len(pending) == 1, pending)
        guard(not J.inventory("jfx-reserved") and not worker_ran(),
              "blocked worker acquired UID or ran")
        denial = blocked_recovery(case, "pending fixture jobs")
        group = J.control_group("jfx-c-blocker.service")
        facts = drain(ev)
        guard(bool(group) and not any(j[0] in {observed[0][0], pending[0][0]} for j in J.jobs())
              and not worker_ran(), "pending job survived or ran")
        return {"before": observed, "after_restart": pending, "denial": denial,
                "terminal": "observed job IDs no longer queued and no worker completion at sampled checks", "facts": facts}

    def outside_uid():
        uid = pwd.getpwnam("jfx-reserved")
        with injected("idle", user=uid.pw_uid, group=uid.pw_gid, extra_groups=[]) as proc:
            evidence = J.wait_for(lambda: next((x for x in J.inventory("jfx-reserved")
                                                if x[0] == proc.pid), None))
            groups = [J.control_group(unit) for unit in DRAIN]
            J.need(not any(group and evidence[2].removeprefix("0::").startswith(group) for group in groups), evidence)
            denial = blocked_recovery(case, "reserved fixture UID still live")
            guard(J.inventory("jfx-reserved") == [evidence], "UID acquired before drain")
        return {"outside": evidence, "denial": denial, "released": verify_empty()}

    def competing_writer():
        with injected("hold-writer") as proc:
            writer_ready(proc)
            denial = blocked_recovery(case, "competing writer")
        return {"denial": denial, "after": recovery_probe(case)}

    def incomplete():
        J.save(SCOPE, {"schema": 1, "drain": ["jfx-c-worker.service"]})
        try:
            return blocked_recovery(case, "incomplete inhibit")
        finally:
            inhibit()

    def persistent():
        results = {}
        units = ("jfx-c-endpoint.socket", "jfx-c-endpoint.service")
        INHIBIT.unlink()
        try:
            ev.capture("socket-positive-start", lambda: J.sysctl("start", units[0]))
            guard(ENDPOINT.is_socket(), "socket positive control missing")
            ev.capture("service-positive-start", lambda: J.sysctl("start", units[1]))
            guard(int(J.properties(units[1], "MainPID")["MainPID"]) > 0, "service positive control missing")
        finally:
            inhibit()
            drain(ev)
        state = begin(case, "restore")
        for phase in ("backup", "update", "restart", "restore"):
            with recovery():
                if phase == "backup":
                    backup = clone_set(case, set_directory(case))
                    ev.raw("maintenance-backup", {"hashes": hashes(backup), "directory": backup.name})
                if phase == "update":
                    previous = policy()
                    revision = int(REVISION.read_text()) if REVISION.exists() else 1
                    REVISION.write_text(str(revision + 1) + "\n")
                    # Manager-wide reload: production holds and the reviewed effective production
                    # baseline must be identical before and after it.
                    ev.raw("update-daemon-reload",
                           importlib.import_module("jfx-lifecycle").reload_checked())
                    guard(policy() != previous, "fixture revision-file policy did not change")
                if phase == "restore":
                    replacement = clone_set(case, backup)
                    guard(records(replacement) == records(backup), "incoherent maintenance restore")
                    activate(case, replacement)
                results[phase] = [refuse_effects(case, state, "persistent inhibit"),
                                  reject(lambda: manual_writer(case, state), "persistent inhibit"), verify_empty()]
                results[phase] += [J.condition_refusal(ev, unit, "restart", INHIBIT) for unit in units]
        return results

    for check, fn in (("C1-PENDING", pending_job), ("C1-UID", outside_uid),
                      ("C1-WRITER", competing_writer), ("C1-INCOMPLETE", incomplete),
                      ("C1-INHIBIT", persistent)):
        passed = ev.check(check, fn)
        inhibit()
        drain(ev)
        if not passed:
            raise RuntimeError(f"stopped after failed {check}")


def manual_writer(case, credentials):
    guard(not INHIBIT.exists(), "persistent inhibit")
    with J.lock(WRITER):
        return admitted(case, credentials, request_for(credentials), rollback=True)


def recovery_probe(case):
    with recovery():
        return {"active": set_directory(case).name, "empty": verify_empty()}


def disarm_state():
    state = J.load(LIVE)
    state.update(armed=False, offer=None, confirmed=None, lease=None, authorization_spent=False)
    J.save(LIVE, state)


@contextlib.contextmanager
def marker_window():
    try:
        HALT.unlink()
        KILL.unlink()
        leave_maintenance()
        yield
    finally:
        inhibit()
        unarm()


def reset_orders(ev, case, signed_auth, head, old, restored, old_authorization, old_lease):
    def policy_drift():
        prior = POLICY.read_bytes()
        observations = []
        try:
            POLICY.write_bytes(prior + b"\njfx-policy-drift\n")
            observations.append(reject(lambda: offer(case, signed_auth, head), "policy drift"))
            POLICY.write_bytes(prior)
            permit = offer(case, signed_auth, head)
            POLICY.write_bytes(prior + b"\njfx-policy-drift\n")
            observations.append(reject(lambda: acknowledge(permit), "policy drift"))
            POLICY.write_bytes(prior)
            reply = acknowledge(permit)
            POLICY.write_bytes(prior + b"\njfx-policy-drift\n")
            observations.append(reject(lambda: activate_authorization(permit, reply), "policy drift"))
            POLICY.write_bytes(prior)
            lease = activate_authorization(permit, reply)
            with marker_window():
                POLICY.write_bytes(prior + b"\njfx-policy-drift\n")
                observations.extend(refuse_effects(case, lease, "policy drift"))
            return observations
        finally:
            POLICY.write_bytes(prior)
            disarm_state()

    def lost_ack():
        permit = offer(case, signed_auth, head)

        def lost_transport():
            acknowledge(permit)
            raise TimeoutError("fixture dropped reply after durable acknowledgement")

        try:
            lost_transport()
        except TimeoutError as error:
            ev.raw("ack-drop", str(error))
        state = current()
        guard(state["authorization_spent"] and state["confirmed"][0] == permit and
              bool(state["confirmed"][1]) and not state["armed"], "ack lost before reaching durable boundary")
        try:
            lost = reject(lambda: activate_authorization(permit, None), "authorization reply not delivered")
            with marker_window():
                return [lost, *refuse_effects(case, restored, "stale or disarmed")]
        finally:
            disarm_state()

    def order(first, second):
        disarm_state()
        try:
            leave_maintenance()
            first.unlink()
            denial1 = refuse_effects(case, restored, "HALT or KillSwitch")
            second.unlink()
            denial2 = refuse_effects(case, restored, "stale or disarmed")
            return [first.name, second.name, *denial1, *denial2]
        finally:
            inhibit()
            unarm()

    loss = {}

    def finish_auth():
        permit = offer(case, signed_auth, head)
        lease = activate_authorization(permit, acknowledge(permit))
        try:
            with marker_window():
                old_result = refuse_effects(case, old_lease, "stale or disarmed")
                old_ack = reject(lambda: acknowledge(old_authorization), "stale or unacknowledged")
                submissions = [request_for(old), {"id": secrets.token_hex(16), "key": old["intent"],
                               "digest": J.digest({"operation": "jfx-inert", "payload": 2})}]
                before = effects(case)
                for submission in submissions:
                    submission["denial"] = reject(lambda: admitted(case, lease, submission),
                                                  "canonical intent replay fence")
                guard(effects(case) == before, "denied resubmissions changed a DB or unit")
                fresh = {"id": secrets.token_hex(16), "key": "jfx-fresh-control",
                         "digest": J.digest({"operation": "jfx-inert", "payload": "control"})}
                account = pwd.getpwnam("jfx-reserved")
                with injected("idle", user=account.pw_uid, group=account.pw_gid, extra_groups=[]) as process:
                    rows = J.wait_for(lambda: J.inventory("jfx-reserved"))
                    guard(len(rows) == 1 and rows[0][0] == process.pid, "reserved UID control was ambiguous")
                    uid_denials = refuse_effects(case, lease, "reserved fixture UID still live", fresh)
                    guard(J.inventory("jfx-reserved") == rows, "reserved UID was reacquired before drain")
                verify_empty()
                positive = admitted(case, lease, fresh, rollback=True)
                guard(effects(case) == before, "transactional control failed to roll back")
                result = create_unit(case, lease, ev)
                ev.raw("fresh-generated-unit", result)
                verify_empty()
                unit = "jfx-c-endpoint.service"
                ev.capture("coordinator-start", lambda: J.sysctl("start", unit))
                facts = J.properties(unit, "MainPID", "InvocationID", "ControlGroup")
                J.need(int(facts["MainPID"]) > 0 and all(facts.values()), "coordinator did not start")
                ev.capture("coordinator-stop", lambda: J.sysctl("stop", unit))
                known = J.load(SESSION_LOSS)
                loss.update({"unit": facts, "event": known, "denials":
                             refuse_effects(case, lease, "trusted session lost")})
                guard(known["generation"] != restored["incarnation"] and known["boot"] == J.boot(),
                      "coordinator loss did not rotate incarnation")
                return {"old_request": old_result, "old_ack": old_ack, "resubmissions": submissions,
                        "fresh_admission": positive, "generated_exit": result.returncode, "uid_denials": uid_denials}
        finally:
            disarm_state()

    def session_loss():
        guard(bool(loss), "coordinator loss not observed")
        new = begin(case, "restore")
        guard(new["epoch"] != restored["epoch"] and not current()["armed"],
              "replacement epoch did not start disarmed")
        return {**loss, "replacement_epoch": new["epoch"]}

    for check, fn in (("C1-POLICY", policy_drift), ("C1-ACK", lost_ack),
                      ("C1-HALT-FIRST", lambda: order(HALT, KILL)),
                      ("C1-KILL-FIRST", lambda: order(KILL, HALT)), ("C1-REARM", finish_auth)):
        with J.lock(WRITER):
            if not ev.check(check, fn):
                return
    ev.check("C1-SESSION-LOSS", session_loss)


def emit_challenge(ev, case, purpose):
    guard(scope_ok() and HALT.exists() and KILL.exists(), "maintenance markers missing")
    baseline = J.load(case / "jfx-baseline.json")
    guard((case != WHOLE or hashes(set_directory(case)) == baseline["original"]) and
          all(not rows for rows in records(set_directory(case)).values()), "empty baseline not present")
    challenge = begin(case, purpose)
    J.save(ev.path / "jfx-challenge.json", challenge)
    return {"challenge": str(ev.path / "jfx-challenge.json"), "boot": J.boot(), "purpose": purpose}


def prepare(ev, case, key):
    inhibit()
    unarm()
    drain(ev)
    identity = W.read(key)
    clone = J.load(importlib.import_module("jfx-lifecycle").SEAL)["target"][0]
    guard(identity["lineage"] == f"jfx-{case.name.removeprefix('jfx-')}-{clone}", "wrong witness clone lineage")
    with recovery():
        baseline = initialize(case, identity["lineage"], key)
    if case == COHERENT:
        maintenance_faults(ev, case)
        with recovery():
            prior = clone_set(case, set_directory(case))
            J.save(case / "jfx-snapshot.json", {"directory": prior.name, "fingerprint": hashes(prior)})
        return emit_challenge(ev, case, "admit")
    return {"baseline": baseline, "boot": J.boot()}


def admit_phase(ev, case, reserved_path, auth_path):
    prior = recovery_fingerprint(case)
    challenge = current()["challenge"]
    reject(lambda: checked_view(case, challenge, None, "reserve"), "missing witness history")
    guard(recovery_fingerprint(case) == prior, "missing witness mutated the recovery set")
    proof = ev.path / "jfx-admission-proof.json"
    stored = admit_with_witness(case, W.read(reserved_path), W.read(auth_path), proof)
    guard(all(stored[name] != prior["hashes"][name] for name in DBS), "admission did not change all three DBs")
    return {"proof": str(proof), "boot": J.boot(), "admitted_db_hashes": stored}


def coherent_restore(ev):
    with recovery():
        tag = J.load(COHERENT / "jfx-snapshot.json")
        snapshot = COHERENT / tag["directory"]
        previous = set_directory(COHERENT)
        pre_restore = records(previous)
        guard(snapshot.parent == COHERENT and not snapshot.is_symlink() and
              hashes(snapshot) == tag["fingerprint"] and previous != snapshot and
              all(len(table) == 1 for table in pre_restore.values()), "coherent snapshot or admitted generation invalid")
        restored = clone_set(COHERENT, snapshot)
        guard(records(restored) == records(snapshot), "coherent candidate mismatch")
        activate(COHERENT, restored)
        for name in DBS:
            (previous / name).unlink()
        previous.rmdir()
        J.sync_dir(COHERENT)
        ev.raw("restore-sets", {"old": pre_restore, "active": restored.name,
                               "hashes": hashes(restored), "retired_removed": not previous.exists()})
    return emit_challenge(ev, COHERENT, "restore")


def verify_rollback(ev, case, pending, stale, view, auth, retained):
    challenge = current()["challenge"]
    guard(challenge["purpose"] == "restore", "restore challenge missing")

    def witness_failure():
        trials = [(None, "missing witness history"),
                  (W.read(pending), "unresolved witness reservation"),
                  (W.read(stale), "stale witness challenge"),
                  (W.read(view), "independent witness head mismatch")]
        results = []
        for signed, reason in trials:
            with recovery():
                wrong_head = "0" * 64 if reason == "independent witness head mismatch" else None
                denial = reject(lambda: reconcile(case, signed, wrong_head), reason)
                guard(not current()["armed"] and current()["head"] is None, "witness fault changed authorization")
                with marker_window():
                    results.append([denial, *refuse_effects(case, challenge, "stale or disarmed")])
        return results

    if not ev.check("C1-WITNESS-FAIL", witness_failure):
        return
    found = {}

    def verify():
        with recovery():
            result = reconcile(case, W.read(view), retained)
        guard(len(result["attempts"]) == 1 and all(not items for items in result["local_records"].values()),
              "expected one witnessed admission and zero restored rows")
        proof = next(iter(result["attempts"].values()))["close"]["proof"]
        old = proof["challenge"]
        guard((old["boot"] != J.boot()) == (case == WHOLE) and old["epoch"] != challenge["epoch"] and
              result["fences"].get(old["intent"]) == old["request_digest"] and
              set(proof["db_hashes"]) == set(DBS) and
              all(proof["db_hashes"][name] != J.load(case / "jfx-baseline.json")["original"][name] for name in DBS),
              "rollback boot, DB or intent evidence did not match")
        ev.raw("reconciled-history", result)
        key = W.read(case / "jfx-key.json")["key"]
        proof_sha = hashlib.sha256(W.canonical(W.sign(key, proof)) + b"\n").hexdigest()
        J.save(ev.path / "jfx-rollback-link.json", {
            "lineage": challenge["lineage"], "admission_boot": old["boot"], "restored_boot": challenge["boot"],
            "witness_head": result["head"], "proof_sha256": proof_sha,
            "restore_challenge_sha256": hashlib.sha256(J.canonical(challenge) + b"\n").hexdigest(),
        })
        found.update(old=old, prior=proof["authorization"], lease=proof["lease"])
        return {"old_boot": old["boot"], "restored_boot": challenge["boot"], "head": result["head"],
                "erased": list(DBS), "fenced": old["intent"]}

    check_id = "C1-WHOLE-ROLLBACK" if case == WHOLE else "C1-COHERENT"
    if ev.check(check_id, verify):
        reset_orders(ev, case, W.read(auth), retained, found["old"], challenge, found["prior"], found["lease"])


FAULTS = ("C1-PENDING", "C1-UID", "C1-WRITER", "C1-INCOMPLETE", "C1-INHIBIT")
REARM = ("C1-POLICY", "C1-ACK", "C1-HALT-FIRST", "C1-KILL-FIRST", "C1-REARM", "C1-SESSION-LOSS")


def main():
    mode, *args = sys.argv[1:]
    if mode == "worker":
        print("jfx-inert worker completed", flush=True)
        return 0
    if mode == "idle":
        signal.pause()
        return 0
    if mode == "session-loss":
        J.save(SESSION_LOSS, {"boot": J.boot(), "generation": secrets.token_hex(16),
                              "source": "jfx-c-endpoint ExecStopPost"})
        return 0
    if mode == "hold-writer":
        with J.lock(WRITER):
            print("jfx-writer-held", flush=True)
            signal.pause()
        return 0
    modes = {
        "run": (1, ("C1-COHERENT-BASELINE", *FAULTS), lambda: prepare(ev, COHERENT, *args)),
        "coherent-admit": (2, ("C1-POST-SNAPSHOT",), lambda: admit_phase(ev, COHERENT, *args)),
        "coherent-restore": (0, ("C1-COHERENT-RESTORE",), lambda: coherent_restore(ev)),
        "coherent-verify": (5, ("C1-COHERENT", "C1-WITNESS-FAIL", *REARM),
                            lambda: verify_rollback(ev, COHERENT, *args)),
        "whole-prepare": (1, ("C1-WHOLE-BASELINE",), lambda: prepare(ev, WHOLE, *args)),
        "whole-request": (0, ("C1-WHOLE-PREBOOT",), lambda: emit_challenge(ev, WHOLE, "admit")),
        "whole-admit": (2, ("C1-WHOLE-ADMIT",), lambda: admit_phase(ev, WHOLE, *args)),
        "whole-recover-request": (0, ("C1-WHOLE-POSTBOOT",), lambda: emit_challenge(ev, WHOLE, "restore")),
        "whole-verify": (5, ("C1-WHOLE-ROLLBACK", "C1-WITNESS-FAIL", *REARM),
                         lambda: verify_rollback(ev, WHOLE, *args)),
    }
    if mode not in modes or len(args) != modes[mode][0]:
        raise SystemExit("usage: see README.md for the c1 bootstrap modes and arguments")
    _, ids, action = modes[mode]
    ev = J.Evidence("c1-" + mode)
    try:
        with J.lock("jfx-runner.lock"), J.lock(LOCK):
            if ev.check("JFX-BOUNDARY", ev.context):
                try:
                    if mode.endswith("-verify"):
                        action()
                    else:
                        ev.check(ids[0], action)
                finally:
                    def safe_finish():
                        inhibit()
                        unarm()
                        return drain(ev)
                    ev.check("C1-FINAL-DRAIN", safe_finish)
    except Exception:
        ev.raw("unexpected-error", __import__("traceback").format_exc())
        ev.report("FAIL", "C1-RUNNER", "fixture runner interrupted; see raw exception")
    finally:
        if mode == "run":
            ev.limit("C1-PENDING", "PID 1 terminal result per job ID was not collected.")
            ev.limit("C1-UID", "Process and reserved UID observations are sampled, with no continuous drain-window trace.")
            ev.limit("C1-WRITER", "Recovery-write refusal and a successful manual-writer control were not exercised.")
            ev.limit("C1-INCOMPLETE", "The inhibit fault exercises a read-only recovery probe.")
            ev.limit("C1-INHIBIT", "The update changes the fixture revision file; an effective-unit update was not exercised.")
        if mode.endswith("-admit"):
            ev.limit(ids[0], "Missing witness history exercises checked_view directly; live admission refusal is unproved.")
        if mode.endswith("-verify"):
            ev.limit("C1-WITNESS-FAIL", "Fault probes use an already disarmed epoch and a challenge; live admission and previously valid lease rejection under witness faults are unproved.")
            ev.limit("C1-REARM", "Replay probes hold the supplied intent key fixed; regenerated keys were not exercised.")
            ev.limit("C1-SESSION-LOSS", "The endpoint is stopped; distinct launcher and supervisor loss were not exercised.")

        def final_logs():
            J.must(J.command("journalctl", "--sync"))
            if mode == "run":
                ev.capture("fixture-journal", lambda: J.command(
                    "journalctl", "-b", "--no-pager", "-o", "json", "_PID=1",
                    "UNIT=jfx-c-endpoint.service", "JOB_TYPE=start", "JOB_RESULT=done"),
                    observe=lambda output: J.start_job_observed(
                        output, "jfx-c-endpoint.service", "(ConditionPathExists=!/etc/jfx/jfx-inhibit)"))
            else:
                ev.capture("fixture-journal-context", lambda: J.command(
                    "journalctl", "-b", "--no-pager", "-u", "jfx-c-*"))
            ev.capture("final-jobs", lambda: J.sysctl("list-jobs", "--no-pager"), observe=bool)
            return "captured final job listing and journal; maintenance run requires PID 1 inhibit skip"
        ev.check("C1-EVIDENCE", final_logs)
        ev.fill(ids)
    return ev.finish()


if __name__ == "__main__":
    sys.exit(main())
