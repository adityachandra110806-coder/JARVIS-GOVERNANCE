"""A5 timing trace (Council COUNCIL-f092-a5-diagnosis-1204-r1b: RUN TRACE). Test-side observation only.

Run from a tree's 01-CORE-ENGINE directory:  python3 a5_trace.py <runs> <label> > out.jsonl
It imports the real test module, wraps the TEST helpers (CountingReader.read1, ObservedConnection.settimeout,
the test Handler's _authorized/send_response via the records), never production code, and replays the exact A5
body with the same client pacing. Every timestamp is time.monotonic(). One JSON line per run.
The production handler, DRAIN_DEADLINE (1.0 s) and the 1.0-1.2 s A5 bound are unchanged; the A5 assertions are
evaluated and recorded (not raised) so all runs complete.
"""
import json
import sys
import threading
import time

sys.path.insert(0, ".")
import tests.test_f092_unauth_drain as t  # noqa: E402

EVENTS = threading.local()
LOG = {}
LOCK = threading.Lock()


def ev(name, rec, **kw):
    with LOCK:
        LOG.setdefault(id(rec), []).append(dict(t=time.monotonic(), ev=name, thread=threading.get_ident(), **kw))


_orig_read1 = t.CountingReader.read1
_orig_settimeout = t.ObservedConnection.settimeout


def read1(self, size):
    rec = self.handler.record
    ev("read1_enter", rec, size=size, sock_timeout=self.handler.connection.raw.gettimeout())
    try:
        chunk = _orig_read1(self, size)
    except BaseException as exc:
        ev("read1_exit", rec, exc=type(exc).__name__)
        raise
    ev("read1_exit", rec, nbytes=len(chunk))
    return chunk


def settimeout(self, value):
    rec = self.handler.record
    ev("settimeout", rec, value=value)
    return _orig_settimeout(self, value)


t.CountingReader.read1 = read1
t.ObservedConnection.settimeout = settimeout


def one_run():
    out = {}
    with t.running_server() as env:
        t0 = time.monotonic()
        client, record = t.connect(env, "a5", [("Content-Length", "65536")], b"x")
        sends = [time.monotonic()]
        entered = record.entered.wait(1)
        send_err = None
        for _ in range(3):
            time.sleep(0.2)
            try:
                client.sendall(b"x")
                sends.append(time.monotonic())
            except OSError as exc:
                send_err = type(exc).__name__
                sends.append(("err", time.monotonic(), send_err))
                break
        recv_err = None
        try:
            t.receive(client, record)
        except BaseException as exc:  # recorded, not raised
            recv_err = f"{type(exc).__name__}: {exc}"
        t1 = time.monotonic()
    elapsed = record.sent - record.started
    events = LOG.pop(id(record), [])
    first_budget = next((e for e in events if e["ev"] == "settimeout" and e["value"] != record.prior), None)
    out.update(
        t_connect=t0, t_end=t1, client_sends=sends, entered_within_1s=entered, send_error=send_err,
        receive_error=recv_err, started=record.started, sent=record.sent, elapsed=elapsed,
        consumed=record.consumed, timed_out=record.timed_out, reads_after_timeout=record.reads_after_timeout,
        statuses=record.statuses, prior_timeout=record.prior, restored_timeout=record.restored,
        deadline_est=(first_budget["t"] + first_budget["value"]) if first_budget else None,
        events=events,
        pass_elapsed=1.0 <= elapsed <= 1.2, pass_consumed=record.consumed == 4,
        pass_timed_out=bool(record.timed_out), pass_no_reads_after=record.reads_after_timeout == 0,
    )
    out["pass_all"] = all(out[k] for k in ("pass_elapsed", "pass_consumed", "pass_timed_out",
                                            "pass_no_reads_after")) and recv_err is None and send_err is None
    return out



# --- Extra probes for COUNCIL-f092-a5-trace-result-1204-r1b (test-side only; production code unchanged) ---
import capabilities.cross_device_sync as _cds  # noqa: E402

_real_time = _cds.time


class _TimeProxy:
    """Logs every time.monotonic() call made by the handler module (deadline set, each remaining-budget sample)."""

    def __getattr__(self, name):
        return getattr(_real_time, name)

    def monotonic(self):
        v = _real_time.monotonic()
        with LOCK:
            LOG.setdefault("_mono", []).append((v, threading.get_ident()))
        return v


class _LoggedSemaphore:
    def __init__(self, n):
        self._s = threading.BoundedSemaphore(n)

    def acquire(self, *a, **k):
        ok = self._s.acquire(*a, **k)
        with LOCK:
            LOG.setdefault("_slots", []).append(("acquire", _real_time.monotonic(), ok, threading.get_ident()))
        return ok

    def release(self):
        with LOCK:
            LOG.setdefault("_slots", []).append(("release", _real_time.monotonic(), None, threading.get_ident()))
        return self._s.release()


_cds.time = _TimeProxy()
_cds.threading = type("T", (), {"BoundedSemaphore": _LoggedSemaphore, "__getattr__": lambda s, n: getattr(threading, n)})()


def settimeout2(self, value):
    rec = self.handler.record
    r = _orig_settimeout(self, value)
    ev("settimeout", rec, value=value, effective=self.raw.gettimeout())
    return r


t.ObservedConnection.settimeout = settimeout2
_one_run_base = one_run


def one_run():
    with LOCK:
        LOG.pop("_mono", None); LOG.pop("_slots", None)
    out = _one_run_base()
    with LOCK:
        mono = LOG.pop("_mono", []); slots = LOG.pop("_slots", [])
    out["handler_monotonic"] = mono
    out["slot_events"] = slots
    return out

def main():
    runs, label = int(sys.argv[1]), sys.argv[2]
    for i in range(runs):
        try:
            r = one_run()
        except BaseException as exc:
            r = {"harness_error": f"{type(exc).__name__}: {exc}"}
        r.update(label=label, run=i + 1)
        print(json.dumps(r, default=str), flush=True)


if __name__ == "__main__":
    main()

