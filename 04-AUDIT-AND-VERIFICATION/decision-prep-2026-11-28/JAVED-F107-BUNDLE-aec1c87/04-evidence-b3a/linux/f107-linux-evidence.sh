# F-107 B3-a evidence at aec1c87, Linux (Gate B VM). NON-INDEPENDENT. Scratch trees under ~/f107 only; no git repo, no commit.
set -u
B=$HOME/f107; rm -rf "$B"; mkdir -p "$B/unpatched" "$B/patched" "$B/linux"
sha256sum ~/gateb/src-aec1c87.tar ~/gateb/F-107-D1-PROPOSED.patch | tee "$B/linux/inputs.txt"
tar -xf ~/gateb/src-aec1c87.tar -C "$B/unpatched"; tar -xf ~/gateb/src-aec1c87.tar -C "$B/patched"
( cd "$B/patched" && git apply --check --directory=01-CORE-ENGINE ~/gateb/F-107-D1-PROPOSED.patch && git apply --directory=01-CORE-ENGINE ~/gateb/F-107-D1-PROPOSED.patch ); echo "apply-exit=$?" | tee -a "$B/linux/inputs.txt"
test -d "$B/patched/.git" && echo "UNEXPECTED .git" || echo "no git repo in patched tree" | tee -a "$B/linux/inputs.txt"
sha256sum "$B/patched/01-CORE-ENGINE/core/audit_log.py" "$B/patched/01-CORE-ENGINE/tests/test_f107_writer_order.py" | tee -a "$B/linux/inputs.txt"
{ uname -a; cat /etc/os-release | head -2; /srv/jarvis/venv/bin/python --version; /srv/jarvis/venv/bin/python -m pytest --version; /srv/jarvis/venv/bin/python -c 'import sqlite3;print("sqlite",sqlite3.sqlite_version)'; id; sudo ufw status | head -1; } > "$B/linux/versions.txt" 2>&1
for t in unpatched patched; do
  ( cd "$B/$t" && /srv/jarvis/venv/bin/python -m pytest -q -rs -p no:cacheprovider --basetemp "/tmp/f107-$t" > "$B/linux/linux-$t.txt" 2>&1; echo "exit=$?" >> "$B/linux/linux-$t.txt" )
done
for i in 1 2 3; do
  ( cd "$B/patched/01-CORE-ENGINE" && /srv/jarvis/venv/bin/python -m pytest -v -p no:cacheprovider --basetemp "/tmp/f107-wo$i" tests/test_f107_writer_order.py > "$B/linux/linux-patched-writer-order-run$i.txt" 2>&1; echo "exit=$?" >> "$B/linux/linux-patched-writer-order-run$i.txt" )
done
grep -h -E 'passed|failed' "$B"/linux/linux-*.txt | tail -8
echo "F107-LINUX-DONE"
