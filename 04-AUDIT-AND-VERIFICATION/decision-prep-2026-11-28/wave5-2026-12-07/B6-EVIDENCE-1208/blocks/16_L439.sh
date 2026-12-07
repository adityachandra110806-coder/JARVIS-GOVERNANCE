cat > /root/b6m/pins.txt <<'EOF'
core/bootstrap.py 0142e4ab95985b19d8ede9619150b1e1c08f67d3
core/safety.py a9e8e5c1f3209672944179c7fa2a3b250ceb7a8b
core/safety_binding.py 4b8e5646b020ae51c64d1c7f42bc12086e501ac8
deploy/cp0708/10-cp0708-interlock.conf b7804a35584fe632135c3a81e16c718327a7cb76
deploy/cp0708/README.md 2352feadf104843733276118fa5fdfb6fb91479a
deploy/cp0708/jarvis-death-check b010c407413e87fae031e77b1d1d609919a4b327
deploy/cp0708/jarvis-halt-alert@.service 0ee3dd645f3d0613232b466fc18dae019de17679
deploy/cp0708/jarvis-restart-block-check bde590e03789a0b02ed9901834190ab86945bc96
deploy/cp0708/jarvis-safety-maintenance 79b9d3f2af763800377ee8762d73dcecaf71711d
tests/_cp0708_service_worker.py ade166ebd360fe2f19258c70ec03b1e3b8355cad
EOF
row S1-COMMIT bash -c 'git -C /root/b6m/src rev-parse --verify "$PINNED^{commit}"; while read -r rel blob; do got=$(git -C /root/b6m/src rev-parse "$PINNED:01-CORE-ENGINE/$rel"); [ "$got" = "$blob" ] && echo "OK $rel" || echo "MISMATCH $rel $got"; done < /root/b6m/pins.txt'
row S1-LF python3 -I -c 'import pathlib; d=pathlib.Path("/srv/jarvis/app/deploy/cp0708"); bad=[n for n in ("jarvis-safety-maintenance","jarvis-restart-block-check","jarvis-death-check") if not (d/n).read_bytes().startswith(b"#!/usr/bin/python3 -I\n")]+[p.name for p in d.iterdir() if b"\r" in p.read_bytes()]; print(bad or "all LF")'
