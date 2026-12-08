nft -f - <<'EOF'
table inet b6proof {
  chain out {
    type filter hook output priority 0; policy drop;
    oif "lo" accept
    ct state established,related accept
  }
}
EOF
nft list table inet b6proof
timeout 5 bash -c 'exec 3<>/dev/tcp/1.1.1.1/443' 2>/dev/null && echo REACHABLE || echo BLOCKED
