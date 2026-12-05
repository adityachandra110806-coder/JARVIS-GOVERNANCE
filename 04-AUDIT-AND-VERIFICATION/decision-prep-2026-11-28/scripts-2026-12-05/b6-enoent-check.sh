cd ~/b6-linux-58b55f8/01-CORE-ENGINE || exit 1
grep -n 'rror 2' tests/test_cp0708_maintenance.py
/srv/jarvis/venv/bin/python -m pytest -q -p no:cacheprovider --basetemp ~/pt-b6-enoent9 tests/test_cp0708_maintenance.py > ~/gateb/b6-enoent-check.txt 2>&1
grep -E '^(E  |FAILED|_{3,} )' ~/gateb/b6-enoent-check.txt | head -12
tail -1 ~/gateb/b6-enoent-check.txt
