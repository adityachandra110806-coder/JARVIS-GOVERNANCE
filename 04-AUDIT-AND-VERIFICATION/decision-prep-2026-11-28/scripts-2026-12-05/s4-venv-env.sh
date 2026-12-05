# RUNBOOK STAGE 4 + STAGE 5 verbatim (HARDWARE_RUNBOOK.md:323-336, :358-384, :412)
echo "== STAGE 4 =="
( set -euo pipefail
# Root creates and maintains the venv: it is executable code, not runtime data.
sudo -H python3 -I -m venv /srv/jarvis/venv
sudo -H /srv/jarvis/venv/bin/python -I -m pip install --upgrade pip
sudo -H /srv/jarvis/venv/bin/python -I -m pip install pytest pytest-cov
# MANDATORY for the full hermetic baseline, alongside pytest and pytest-cov:
sudo -H /srv/jarvis/venv/bin/python -I -m pip install -r /srv/jarvis/app/capabilities/requirements.txt

# Repeat after every dependency update; only the trusted venv is traversed.
sudo chown -hR root:root /srv/jarvis/venv
sudo find /srv/jarvis/venv -type d -exec chmod 0755 {} +
sudo find /srv/jarvis/venv -type f -exec chmod u=rwX,go=rX {} +
)
echo "stage4-exit=$?"
echo "== STAGE 5 =="
sudo tee /etc/jarvis/jarvis.env >/dev/null <<'EOF'
JARVIS_HOME=/srv/jarvis
JARVIS_APP=/srv/jarvis/app
JARVIS_WORKSPACE=/srv/jarvis/app/workspace
JARVIS_DATA=/srv/jarvis/data

JARVIS_HALT_FILE=/etc/jarvis/HALT
JARVIS_SAFETY_DB=/srv/jarvis/data/jarvis_safety.db
JARVIS_AUTONOMY_DB=/srv/jarvis/data/jarvis_autonomy.db
JARVIS_AUDIT_DB=/srv/jarvis/data/jarvis_audit.db

# Recovery: empty means nothing is auto-recoverable. Leave empty until Stage 13.
JARVIS_AUTORECOVER_SERVICES=
JARVIS_BLAST_WIDTH=2
JARVIS_BLAST_TOTAL=4

# Planner: deterministic until the evaluation harness exists.
JARVIS_PLANNER_PROVIDER=deterministic

PYTHONDONTWRITEBYTECODE=1
PYTHONUNBUFFERED=1
EOF
sudo chown root:root /etc/jarvis/jarvis.env
sudo chmod 644 /etc/jarvis/jarvis.env
stat -c '%U:%G %a %n' /etc/jarvis/jarvis.env
echo "== STAGE 5 env-read check =="
grep -rn "os.environ\|getenv" /srv/jarvis/app --include=*.py | grep -v test | wc -l
echo "STAGE4-5-DONE"
