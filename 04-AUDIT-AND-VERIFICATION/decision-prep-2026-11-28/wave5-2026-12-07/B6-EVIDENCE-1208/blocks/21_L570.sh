systemctl daemon-reload
systemctl cat jarvis.service jarvis-halt-alert@.service | tee "$EV/rows/S2-UNIT-cat.txt"
systemctl show jarvis.service -p User,Group,Restart,RestartUSec,RestartPreventExitStatus,StartLimitBurst,StartLimitIntervalUSec,OnFailure,ProtectSystem,ReadWritePaths,UnitFileState,NoNewPrivileges,CapabilityBoundingSet | tee "$EV/rows/S2-UNIT-show.txt"
systemctl show jarvis.service -p ExecStart,ExecStartPre | tee -a "$EV/rows/S2-UNIT-show.txt"
systemctl show jarvis-halt-alert@jarvis.service.service -p Type,TimeoutStartUSec,ExecStart,Restart | tee -a "$EV/rows/S2-UNIT-show.txt"
row S2-UNIT R verify-units
