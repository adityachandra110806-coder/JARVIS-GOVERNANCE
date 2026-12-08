cat > /root/b6m/pins.txt <<'EOF'
core/bootstrap.py 0142e4ab95985b19d8ede9619150b1e1c08f67d3
core/safety.py a9e8e5c1f3209672944179c7fa2a3b250ceb7a8b
core/safety_binding.py 103195aeabcb64bc8283d1f2b06d764dc867596f
deploy/cp0708/10-cp0708-interlock.conf b7804a35584fe632135c3a81e16c718327a7cb76
deploy/cp0708/README.md 881a5b64ee8595ac77cce5ad0ac34f890161409b
deploy/cp0708/jarvis-death-check 713041b5a13af3238b0f1b7e0319f23f3b4b6483
deploy/cp0708/jarvis-halt-alert@.service 0ee3dd645f3d0613232b466fc18dae019de17679
deploy/cp0708/jarvis-restart-block-check 0be9d8a7b8e3e6ed7035974db12bbfe70012c5c1
deploy/cp0708/jarvis-safety-maintenance f2cf6249ae19046e4051308aff978fbaf1735610
tests/_cp0708_service_worker.py 03918c9e3309efd503a627acfd90174be92a3a8a
EOF
row S1-COMMIT bash -c 'git -C /root/b6m/src rev-parse --verify "$PINNED^{commit}"; while read -r rel blob; do got=$(git -C /root/b6m/src rev-parse "$PINNED:01-CORE-ENGINE/$rel"); [ "$got" = "$blob" ] && echo "OK $rel" || echo "MISMATCH $rel $got"; done < /root/b6m/pins.txt'
row S1-LF python3 -I -c 'import pathlib; d=pathlib.Path("/srv/jarvis/app/deploy/cp0708"); bad=[n for n in ("jarvis-safety-maintenance","jarvis-restart-block-check","jarvis-death-check") if not (d/n).read_bytes().startswith(b"#!/usr/bin/python3 -I\n")]+[p.name for p in d.iterdir() if b"\r" in p.read_bytes()]; print(bad or "all LF")'
