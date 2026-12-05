"""Offline single-operator witness. Can run on the Windows host or Ubuntu."""
import argparse
import ctypes
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import tempfile


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, data):
    """Commit before returning an acknowledgement."""
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix="jfx-witness-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical(data) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "nt":
            move = ctypes.WinDLL("kernel32", use_last_error=True).MoveFileExW
            move.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint32]
            if not move(temporary, str(path.resolve()), 0x1 | 0x8):
                raise ctypes.WinError(ctypes.get_last_error())
        else:
            os.replace(temporary, path)
            directory = os.open(path.parent, os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    finally:
        Path(temporary).unlink(missing_ok=True)


def sign(key, body):
    return {"body": body, "mac": hmac.new(bytes.fromhex(key), canonical(body), "sha256").hexdigest()}


def verify(key, signed):
    body = signed["body"]
    if not hmac.compare_digest(sign(key, body)["mac"], signed["mac"]):
        raise ValueError("invalid witness authentication")
    return body


def initialize(path, key_path, lineage):
    if Path(path).exists() or Path(key_path).exists():
        raise ValueError("witness or key already exists")
    key = secrets.token_hex(32)
    write(key_path, {"lineage": lineage, "key": key})
    write(path, {"lineage": lineage, "entries": []})


def inspect(state):
    attempts = {}
    head = "0" * 64
    for seq, row in enumerate(state["entries"], 1):
        body = row["event"]
        if row["seq"] != seq or row["prev"] != head or row["hash"] != digest([seq, head, body]):
            raise ValueError("witness chain broken")
        head = row["hash"]
        attempt = body["attempt"]
        if body["kind"] == "reserve" and attempt not in attempts:
            attempts[attempt] = {"reserve": body}
        elif body["kind"] == "close" and attempt in attempts and "close" not in attempts[attempt]:
            attempts[attempt]["close"] = body
        else:
            raise ValueError("invalid witness transition")
    return head, attempts


def append(path, state, event):
    head, _ = inspect(state)
    seq = len(state["entries"]) + 1
    state["entries"].append({"seq": seq, "prev": head, "event": event, "hash": digest([seq, head, event])})
    inspect(state)
    write(path, state)


def view(state, key, challenge, action):
    if challenge["lineage"] != state["lineage"]:
        raise ValueError("challenge lineage differs")
    head, _ = inspect(state)
    return sign(key, {"type": "jfx-witness-view", "challenge": challenge,
                      "action": action, "high_water": len(state["entries"]),
                      "head": head, "state": state})


def transact(mode, path, key_path, input_path, output_path=None):
    state, identity = read(path), read(key_path)
    if state["lineage"] != identity["lineage"]:
        raise ValueError("key lineage differs")
    key = identity["key"]
    _, attempts = inspect(state)
    request = read(input_path)
    if mode == "close":
        proof = verify(key, request)
        attempt = proof["attempt"]
        reservation = attempts[attempt]["reserve"]
        if (proof["type"] != "jfx-guest-admitted" or proof["challenge"] != reservation["challenge"]
                or len(proof["db_hashes"]) != 3):
            raise ValueError("admission proof differs from reservation")
        if "close" not in attempts[attempt]:
            append(path, state, {"kind": "close", "attempt": attempt, "proof": proof})
        elif attempts[attempt]["close"]["proof"] != proof:
            raise ValueError("different closure for the same attempt")
        return
    if request["lineage"] != state["lineage"]:
        raise ValueError("request lineage differs")
    if mode == "reserve":
        attempt = request["attempt"]
        if request["purpose"] != "admit":
            raise ValueError("only admission can reserve intent")
        if any(row["reserve"]["challenge"]["intent"] == request["intent"] and name != attempt
               for name, row in attempts.items()):
            raise ValueError("intent already reserved in this lineage")
        event = {"kind": "reserve", "attempt": attempt, "challenge": request}
        if attempt not in attempts:
            append(path, state, event)
        elif attempts[attempt]["reserve"] != event or "close" in attempts[attempt]:
            raise ValueError("attempt reservation differs or is already closed")
    # Reload the durable ledger before signing the current complete view.
    write(output_path, view(read(path), key, request, mode))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("init", "reserve", "close", "view", "authorize", "head"))
    parser.add_argument("ledger")
    parser.add_argument("key")
    parser.add_argument("input", help="lineage for init, challenge or proof file otherwise")
    parser.add_argument("output", nargs="?")
    args = parser.parse_args()
    if args.mode == "init":
        initialize(args.ledger, args.key, args.input)
    elif args.mode == "head":
        state = read(args.ledger)
        head, attempts = inspect(state)
        proof = verify(read(args.key)["key"], read(args.input))
        if (len(attempts) != 1 or len(state["entries"]) != 2 or
                attempts.get(proof["attempt"], {}).get("close", {}).get("proof") != proof):
            raise ValueError("durable ledger does not match the exact exported admission proof")
        print(head)
        return
    else:
        transact(args.mode, args.ledger, args.key, args.input, args.output)
    print(f"jfx-witness {args.mode} durable")


if __name__ == "__main__":
    main()
