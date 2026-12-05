# RUNBOOK STAGE 6, 7, 8 verbatim (HARDWARE_RUNBOOK.md:423-427, :466-468, :488-499)
echo "== STAGE 6 preflight (EXPECTED FAIL: F-093) =="
( set -euo pipefail
cd /srv/jarvis/app
sudo -u jarvis bash -c 'set -euo pipefail; set -a; source /etc/jarvis/jarvis.env; set +a; exec "$@"' bash \
  /srv/jarvis/venv/bin/python -m core.bootstrap preflight
)
echo "stage6-exit=$?"
echo "== STAGE 7 interpreter trace =="
cd /srv/jarvis/app
/srv/jarvis/venv/bin/python -m tools.interpreter_trace . > /tmp/trace.txt 2>&1
echo "exit: $?"
tail -15 /tmp/trace.txt
echo "== STAGE 8 baseline =="
( set -euo pipefail
cd /srv/jarvis/app
sudo -u jarvis env PYTHONDONTWRITEBYTECODE=1 /srv/jarvis/venv/bin/python -m pytest -q \
  -o cache_dir=/srv/jarvis/data/pytest-cache | sudo -u jarvis tee /srv/jarvis/data/baseline_hermetic.txt
# Record the width-limit fixture by test ID (Stage 13, test 13 needs it).
sudo -u jarvis env PYTHONDONTWRITEBYTECODE=1 /srv/jarvis/venv/bin/python -m pytest -q -rA \
  -o cache_dir=/srv/jarvis/data/pytest-cache \
  tests/test_steps_2_5.py::test_width_limit_stops_a_multi_service_incident |
  sudo -u jarvis tee /srv/jarvis/data/baseline_width_limit.txt
# /srv/jarvis/app is a plain copy (no .git): use the commit recorded in Stage 3.
sudo -u jarvis tee /srv/jarvis/data/baseline_commit.txt < /srv/jarvis/app.source-commit
)
echo "stage8-exit=$?"
echo "S6-8-DONE"
