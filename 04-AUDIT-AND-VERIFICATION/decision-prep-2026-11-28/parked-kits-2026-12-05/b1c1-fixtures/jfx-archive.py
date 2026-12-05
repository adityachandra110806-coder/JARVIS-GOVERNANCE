"""Read a fixture tarball as data. Run only on the Windows evidence host."""
import hashlib
import json
import re
import sys
import tarfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def object_pairs(pairs):
    result = {}
    seen = set()
    for name, value in pairs:
        if name.casefold() in seen:
            raise ValueError(f"duplicate JSON property: {name}")
        seen.add(name.casefold())
        result[name] = value
    return result


def read_json(data):
    result = json.loads(data, object_pairs_hook=object_pairs)
    if not isinstance(result, dict):
        raise ValueError("expected a JSON object")
    return result


def inspect(path):
    directories = set()
    files = {}
    seen = set()
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            name = member.name
            depth = name.count("/")
            if not re.fullmatch(r"jfx-evidence(?:/jfx-[A-Za-z0-9.-]+(?:/jfx-[A-Za-z0-9_.-]+)?)?", name):
                raise ValueError(f"unexpected archive member: {name}")
            if name.casefold() in seen:
                raise ValueError(f"duplicate archive member: {name}")
            seen.add(name.casefold())
            if depth < 2 and member.isdir():
                directories.add(name)
            elif depth == 2 and member.isfile() and member.size <= 64 * 1024 * 1024:
                parent, leaf = name.rsplit("/", 1)
                with archive.extractfile(member) as stream:
                    files.setdefault(parent, {})[leaf] = stream.read()
            else:
                raise ValueError(f"unsupported archive member type or size: {name}")
    if "jfx-evidence" not in directories or files.keys() - directories:
        raise ValueError("archive directory inventory is incomplete")
    verified = {}
    incomplete = {}
    for directory in sorted(directories - {"jfx-evidence"}):
        leaf = directory.split("/")[1]
        members = files.get(directory, {})
        try:
            index = members["jfx-members.json"]
            digests = read_json(index)
            # JSON member names and real paths must match exactly, even on Windows.
            if {k: sha(v) for k, v in members.items() if k != "jfx-members.json"} != digests:
                raise ValueError("member inventory or SHA-256 differs from index")
            identity = read_json(members["jfx-0001-phase-identity.txt"])
            if "jfx-results.txt" not in digests:
                raise ValueError("phase results missing")
            entry = {"index": sha(index), "identity": identity, "members": digests}
            if "jfx-admission-proof.json" in members:
                proof = read_json(members["jfx-admission-proof.json"])["body"]
                if proof["type"] != "jfx-guest-admitted":
                    raise ValueError("unexpected admission proof type")
                challenge = json.dumps(proof["challenge"], sort_keys=True, separators=(",", ":"), ensure_ascii=True)
                entry["proof_challenge_sha256"] = sha((challenge + "\n").encode())
            if "jfx-challenge.json" in members:
                entry["challenge"] = read_json(members["jfx-challenge.json"])
            if "jfx-rollback-link.json" in members:
                entry["rollback"] = read_json(members["jfx-rollback-link.json"])
            verified[leaf] = entry
        except (KeyError, TypeError, ValueError) as error:
            incomplete[leaf] = str(error)
    return {"verified": verified, "incomplete": incomplete}


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--hold"]:
            record = read_json(sys.stdin.buffer.read())
            if "review" in record["holds"]:
                review = json.dumps(record["holds"]["review"], sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=True).encode()
                if sha(review) != record["holds"]["production_sha256"]:
                    raise ValueError("captured production review does not match the policy digest")
            print(json.dumps(record))
        else:
            print(json.dumps(inspect(sys.argv[1])))
    except (OSError, KeyError, TypeError, ValueError, tarfile.TarError, EOFError) as error:
        sys.exit(f"archive inspection failed: {error}")
