# B6 round-4 Linux functional evidence (hermetic suite only, scratch tree, no install). 2026-12-05.
set -u
B=$HOME/gateb/jarvis-b6-58b55f8.bundle; T=$HOME/b6-linux-58b55f8; WANT=58b55f8588f1ce8e94bea96523faa7dd375f1c75
echo "== receipts =="; sha256sum "$B"; uname -a; /srv/jarvis/venv/bin/python -m pytest --version
ls -l /etc/jarvis/HALT 2>&1; systemctl is-enabled jarvis.service 2>&1; systemctl is-active jarvis.service 2>&1
git -C "$HOME/JARVIS" fetch -q "$B" '+refs/heads/*:refs/remotes/b6bundle/*'
git -C "$HOME/JARVIS" cat-file -t "$WANT"
rm -rf "$T"; mkdir -p "$T"; git -C "$HOME/JARVIS" -c core.autocrlf=false archive "$WANT" | tar -x -C "$T"
cd "$T"
echo "== full hermetic suite (repo root) =="
/srv/jarvis/venv/bin/python -m pytest -q -rs -p no:cacheprovider --basetemp "$HOME/pt-b6-linux" > "$HOME/gateb/b6-linux-suite.txt" 2>&1; echo "suite-exit=$?"
tail -3 "$HOME/gateb/b6-linux-suite.txt"; grep -E '^FAILED|^ERROR ' "$HOME/gateb/b6-linux-suite.txt"
echo "== Linux-only B6 tests (descriptor, path containment, CP-07/08) x3 =="
cd "$T/01-CORE-ENGINE"
for i in 1 2 3; do /srv/jarvis/venv/bin/python -m pytest -q -p no:cacheprovider --basetemp "$HOME/pt-b6-cp$i" tests/test_path_containment.py tests/test_cp0708_maintenance.py tests/test_cp0708_interlock.py tests/test_h0.py tests/test_bootstrap.py 2>&1 | tail -1; done
echo "== skipped Linux-only tests that ran? =="; grep -c 'test_sqlite_open_rejects_replacement_even_if_path_is_restored' "$HOME/gateb/b6-linux-suite.txt" || true
/srv/jarvis/venv/bin/python -m pytest -q -p no:cacheprovider --basetemp "$HOME/pt-b6-desc" -k sqlite_open_rejects_replacement -rs tests/ 2>&1 | tail -3
echo "== done =="
