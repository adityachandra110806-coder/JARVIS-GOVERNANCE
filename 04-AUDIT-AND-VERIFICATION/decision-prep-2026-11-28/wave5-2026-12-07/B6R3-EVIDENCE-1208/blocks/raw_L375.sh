cat > /etc/jarvis/jarvis.env <<'EOF'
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
chown root:root /etc/jarvis/jarvis.env && chmod 644 /etc/jarvis/jarvis.env

cat > /etc/systemd/system/jarvis.service <<'EOF'
[Unit]
Description=JARVIS
After=network-online.target

[Service]
Type=simple
User=jarvis
Group=jarvis
EnvironmentFile=/etc/jarvis/jarvis.env
WorkingDirectory=/srv/jarvis/app

# Refuse to start if the halt file is present. Belt to the code's braces.
# The message and exit status 3 make the refusal attributable (Stage 13, test 1).
ExecStartPre=/bin/sh -c 'if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi'
ExecStart=/srv/jarvis/venv/bin/python -m main

Restart=on-failure
RestartSec=10

# --- OS-level confinement. These do the enforcing, not the Python. ---
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true
RestrictSUIDSGID=true
LockPersonality=true
CapabilityBoundingSet=
MemoryMax=4G
CPUQuota=200%
TasksMax=256

[Install]
WantedBy=multi-user.target
EOF
chown root:root /etc/systemd/system/jarvis.service && chmod 0644 /etc/systemd/system/jarvis.service
systemctl daemon-reload
